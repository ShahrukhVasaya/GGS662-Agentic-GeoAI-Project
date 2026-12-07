"""Block 4b Part B: build the DEV-only robustness pair set "v4T" (final/ROBUSTNESS_PLAN.md, written before this file).

v4T = v4 with only the LOSS edit changed: instead of scaling every return of the crown (v2 LOSS edit), the top of
the crown is removed: every return of the crown above a per-crown cut height is deleted, so that the full-density crown
P95 falls by the same target (20, 40, 60 %). Everything else is v4: same DEV window, crowns, edited crown set, classes,
targets, dev_fold, GROWTH edits, epoch1 files, epoch2 point draw, nuisance scale u, 0.5 m floor and noise.

How (all inputs are DEV-window files; key files are read line by line keeping DEV lines only):
 1. Full density: key_v2/fulldensity/<DEV>/full_before.laz (unedited) and full_after.laz (v2 edits; v2 deleted
    nothing, so it is the same points in the same order). Heights on the truth scale of v3/v4: normalise (DTM cell)
    then nuisance_v3.scale_hag with key_v3 u. Crown assignment: benchmark_v2 crowns.gpkg label grid (as v3/v4 truth).
 2. Per LOSS crown (class and target from key_v4/truth.csv): H = full-density P95 (returns >= 1.3 m) before.
    Target T = (1 + target/100) * H.
    - T >= 1.3 m: sort the crown's heights >= 1.3 m; keep the k lowest, k chosen among cuts between distinct heights
      so the P95 of what remains (type 7, build_benchmark_v2.p95_prefix) is closest to T (ties: larger k, i.e. less
      deleted). Cut height = the k-th height; every return of the crown with height > cut is deleted.
    - T < 1.3 m: no cut can leave a P95 below the 1.3 m floor; every return >= 1.3 m is deleted (P95 undefined,
      true_change_pct -100, below_floor_after True: the v2/v3 convention for LOSS crowns below the floor).
    The cut is chosen on the u-scaled heights; scale_hag is monotone, so the deleted set is also "every return above
    a height" in unscaled metres.
 3. Full-density after (v4T) = full_after with LOSS-crown points back at their unedited Z, minus the deleted points.
    Truth (P95 after, change, below floor, target_missed with the 1 percentage point rule) is recomputed from it.
    Checks: NONE and GROWTH crowns have exactly the v4 truth P95 before/after and point counts.
 4. Epochs per variant: epoch1.laz, crowns.gpkg, dtm.tif are byte copies of benchmark_v2. epoch2.laz = the v2
    epoch2 records (key_v2/indices/<DEV>/<variant>_epoch2.npy into full density), LOSS-crown points at unedited Z,
    deleted points removed, file order kept.
 5. Noise (version 4 step, per point): every v4T epoch2 point that v4 kept (hag >= 0.5 m) gets exactly its v4 noise
    value; LOSS-crown points kept in v4T but not in v4 (now above 0.5 m because they are no longer scaled down) get
    noise from a new seed (SEEDS_V4T, file order). Stored as key_v4T/noise/<variant>_epoch2_noise.npy (NaN where
    not kept); harness/loader_v4T.py applies it. epoch1 noise is noise_v4.apply_v4, unchanged.
 6. n_returns columns of the truth recomputed from the v4T epochs (as build_truth_v4.py).
Outputs (new folders; refuses if any exists): benchmark_v4T/<DEV>/<variant>/{epoch1.laz, epoch2.laz, crowns.gpkg,
dtm.tif}; key_v4T/{truth.csv, loss_edits.csv, full_deleted_index.npy, indices/, noise/};
logs/build_v4T/{seeds.csv, build_v4T_summary.json}.
Run:  harness\\run_py.bat -B scripts\\build_v4T.py"""
import configparser
import csv
import io
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import laspy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crown_p95 as cp                                   # noqa: E402
import pilot_lib as PL                                   # noqa: E402
from nuisance_v3 import scale_hag                        # noqa: E402
from noise_v4 import apply_v4, SEEDS as SEEDS_V4, MIN_HAG, NOISE_HALF, STEP   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WID = "W328100_7280750"
B2 = ROOT / "benchmark_v2"; K2 = ROOT / "key_v2"; K3 = ROOT / "key_v3"; K4 = ROOT / "key_v4"
BT = ROOT / "benchmark_v4T"; KT = ROOT / "key_v4T"; LT = ROOT / "logs" / "build_v4T"
VARIANTS = ("DENSITY", "DENSITY_LINE")
MINPH = 1.3; FLAG_N = 10; MISS_TOL_PP = 1.0
SEEDS_V4T = {(WID, "DENSITY", "epoch2"): 662941, (WID, "DENSITY_LINE", "epoch2"): 662942}   # new, Block 4b
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


def window_csv(path, window):
    keep = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        keep.append(f.readline())
        assert keep[0].split(",", 1)[0].strip() == "window_id", path
        for line in f:
            if line.split(",", 1)[0] == window:
                keep.append(line)
    return pd.read_csv(io.StringIO("".join(keep)))


def p95_prefix(zz):
    """P95 (type 7) of zz[:i] for every i = 1..n, zz sorted ascending (from build_benchmark_v2.py)."""
    i = np.arange(1, len(zz) + 1)
    h = (i - 1) * 0.95; lo = np.floor(h).astype(np.int64); hi = np.minimum(lo + 1, i - 1)
    return zz[lo] + (h - lo) * (zz[hi] - zz[lo])


def recs_equal(a, b):
    if a.dtype != b.dtype or len(a) != len(b):
        return False
    va = np.ascontiguousarray(a).view(np.dtype((np.void, a.dtype.itemsize))).ravel()
    vb = np.ascontiguousarray(b).view(np.dtype((np.void, b.dtype.itemsize))).ravel()
    return bool(np.array_equal(va, vb))


def main():
    for d in (BT, KT, LT):
        if d.exists():
            raise SystemExit(f"{d} exists; refusing to overwrite")
    plan = ROOT / "final" / "ROBUSTNESS_PLAN.md"
    if not plan.exists():
        raise SystemExit("final/ROBUSTNESS_PLAN.md missing; the plan must be written first")
    c = configparser.ConfigParser(inline_comment_prefixes=None); c.optionxform = str
    c.read(ROOT / "config_v2.ini", encoding="utf-8")
    w = c[f"window:{WID}"]
    if w["role"] != "DEV":
        raise SystemExit("not the DEV window")
    x0, y0, s = float(w["x0"]), float(w["y0"]), float(w["size"]); BUF = float(c["params"]["buffer_m"])
    bbox = (x0 - BUF, y0 - BUF, x0 + s + BUF, y0 + s + BUF)
    for d in (KT / "indices", KT / "noise", LT):
        d.mkdir(parents=True)
    with open(LT / "seeds.csv", "w", newline="") as fh:               # before any draw
        wr = csv.writer(fh); wr.writerow(["window_id", "variant", "epoch", "seed", "rng", "use"])
        for (wid, v, e), sd in SEEDS_V4.items():
            if wid == WID:
                wr.writerow([wid, v, e, sd, "numpy.random.default_rng", "v4 noise (reused unchanged)"])
        for (wid, v, e), sd in SEEDS_V4T.items():
            wr.writerow([wid, v, e, sd, "numpy.random.default_rng",
                         "v4T only: noise of LOSS-crown epoch2 points kept in v4T but not in v4, file order"])
    summary = {"plan_file": "final/ROBUSTNESS_PLAN.md", "window": WID, "started": time.strftime("%Y-%m-%d %H:%M:%S %z")}

    t4 = window_csv(K4 / "truth.csv", WID)
    nu = window_csv(K3 / "nuisance.csv", WID)
    assert (t4.window_id == WID).all() and (nu.window_id == WID).all()
    umap = dict(zip(nu["treeID"].astype(int), nu["u"].astype(float)))
    ids = np.array(sorted(umap))
    dens = t4[t4.variant == "DENSITY"].set_index("crown_id")
    for v in VARIANTS:
        tv = t4[t4.variant == v].set_index("crown_id")
        assert tv["true_class"].equals(dens["true_class"]) and tv["target_change_pct"].equals(dens["target_change_pct"])
    loss = {int(k): float(p) for k, p in dens.loc[dens.true_class == "LOSS", "target_change_pct"].items()}
    grow = set(int(k) for k in dens.index[dens.true_class == "GROWTH"])
    log("DEV crowns", len(ids), "LOSS", len(loss), "GROWTH", len(grow))

    crowns = cp.gpd.read_file(B2 / WID / "DENSITY" / "crowns.gpkg", layer="crowns")
    lab, tr = cp.label_grid(crowns)
    dtm = str(B2 / WID / "DENSITY" / "dtm.tif")

    # ---- 1. full density
    kd = K2 / "fulldensity" / WID
    lb = laspy.read(kd / "full_before.laz"); la = laspy.read(kd / "full_after.laz")
    Fb = lb.points.array; Fa = la.points.array; N = len(Fb)
    idx_after = np.load(kd / "full_after_index_into_before.npy")
    assert len(Fa) == N and np.array_equal(idx_after, np.arange(N)), "v2 full_after is not the same points"
    assert np.array_equal(Fb["X"], Fa["X"]) and np.array_equal(Fb["Y"], Fa["Y"])
    x, y = np.asarray(lb.x), np.asarray(lb.y); zb, za2 = np.asarray(lb.z), np.asarray(la.z)
    zs = float(lb.header.scales[2]); rn = np.asarray(lb.return_number)
    tid = cp.assign(x, y, lab, tr)
    hb = scale_hag(cp.normalise(x, y, zb, dtm, zs), tid, umap, zs)
    before = cp.crown_p95(tid, hb, rn, ids).set_index("treeID")
    chk_b = np.allclose(before.loc[dens.index, "P95"].round(6).to_numpy(), dens["p95_full_before_m"].to_numpy(),
                        rtol=0, atol=5e-7, equal_nan=True) and (before.loc[dens.index, "n_points"].to_numpy()
                                                                == dens["n_full_before"].to_numpy()).all()
    log("full density points", N, "P95 before equals v4 truth:", chk_b)
    if not chk_b:
        raise SystemExit("full-density P95 before does not reproduce the v4 truth; stop")
    changed = Fb["Z"] != Fa["Z"]
    inloss = np.isin(tid, list(loss))
    viol = int((changed & ~np.isin(tid, list(loss) + list(grow))).sum())
    log("points changed by v2 edits", int(changed.sum()), "outside LOSS/GROWTH crowns (must be 0):", viol)
    if viol:
        raise SystemExit("v2 edits touched points outside the edited crowns; stop")
    za = np.where(inloss, zb, za2)

    # ---- 2. LOSS cut per crown
    order = np.argsort(tid, kind="stable"); ts = tid[order]
    deleted = np.zeros(N, bool); edits = {}
    for cid, p in sorted(loss.items()):
        a, b = np.searchsorted(ts, [cid, cid + 1]); idx = order[a:b]
        hv = hb[idx]; v = np.sort(hv[hv >= MINPH]); H = float(before.at[cid, "P95"])
        assert np.isclose(H, np.percentile(v, 95, method="linear"), rtol=0, atol=1e-12)
        T = (1 + p / 100) * H
        if T < MINPH:
            dele = hv >= MINPH; cut = MINPH; rule = "target below 1.3 m: every return >= 1.3 m deleted"; pred_after = np.nan
        else:
            n = len(v); pp = p95_prefix(v); k = np.arange(1, n + 1)
            allowed = np.ones(n, bool); allowed[:-1] = v[:-1] < v[1:]      # cut between distinct heights (or keep all)
            err = np.abs(pp - T); err[~allowed] = np.inf
            r = int(np.argmin(err[::-1])); kb = n - r                         # ties: largest k
            cut = float(v[kb - 1]); dele = hv > cut; pred_after = float(pp[kb - 1]); rule = "cut"
        deleted[idx[dele]] = True
        edits[cid] = dict(treeID=cid, target_change_pct=p, p95_before_m=H, target_p95_m=T, cut_height_m=cut, rule=rule,
                          n_points_crown=int(len(idx)), n_ge13_before=int(len(v)), n_deleted=int(dele.sum()),
                          p95_after_from_cut_m=pred_after)
    alive = ~deleted
    log("LOSS crowns", len(edits), "points deleted", int(deleted.sum()),
        "below-floor rule", sum(e["rule"] != "cut" for e in edits.values()))

    # ---- 3. full-density after and truth P95
    ha = scale_hag(cp.normalise(x[alive], y[alive], za[alive], dtm, zs), tid[alive], umap, zs)
    after = cp.crown_p95(tid[alive], ha, rn[alive], ids).set_index("treeID")
    other = np.array([i for i in dens.index if int(i) not in loss])
    chk_o = (np.allclose(after.loc[other, "P95"].round(6).to_numpy(), dens.loc[other, "p95_full_after_m"].to_numpy(),
                         rtol=0, atol=5e-7, equal_nan=True)
             and (after.loc[other, "n_points"].to_numpy() == dens.loc[other, "n_full_after"].to_numpy()).all())
    pa = np.array([after.at[cid, "P95"] for cid in edits]); pp_ = np.array([e["p95_after_from_cut_m"] for e in edits.values()])
    chk_l = bool(np.allclose(pa, pp_, rtol=0, atol=1e-9, equal_nan=True))
    log("NONE/GROWTH P95 and counts after equal v4 truth:", chk_o, "| LOSS P95 after equals the cut calculation:", chk_l)
    if not (chk_o and chk_l):
        raise SystemExit("truth check failed; stop")
    np.save(KT / "full_deleted_index.npy", np.flatnonzero(deleted))

    # ---- 4./5./6. epochs, noise, counts
    counts = {}
    summary["variants"] = {}
    for v in VARIANTS:
        src, dst = B2 / WID / v, BT / WID / v
        dst.mkdir(parents=True)
        for f in ("epoch1.laz", "crowns.gpkg", "dtm.tif"):
            shutil.copyfile(src / f, dst / f)
            assert PL.sha256(src / f) == PL.sha256(dst / f)
        e2 = np.load(K2 / "indices" / WID / f"{v}_epoch2.npy")
        l2 = laspy.read(src / "epoch2.laz"); A2 = l2.points.array
        same = recs_equal(A2, Fa[e2])
        if not same:
            raise SystemExit(f"{v}: v2 epoch2 records are not full_after[indices]; stop")
        R = A2.copy(); inl = inloss[e2]
        R["Z"][inl] = Fb["Z"][e2][inl]
        keep2 = alive[e2]; pos = np.flatnonzero(keep2)
        sh = PL.write_laz(R[keep2], l2.header, dst / "epoch2.laz")
        np.save(KT / "indices" / f"{v}_epoch2_pos_in_v2.npy", pos)
        # v4 noise of the v2 epoch2 file, per point
        p4 = cp.read_points([str(src / "epoch2.laz")], bbox, fields=("return_number",))
        assert len(p4["x"]) == len(A2)
        tid4 = cp.assign(p4["x"], p4["y"], lab, tr)
        h34 = scale_hag(cp.normalise(p4["x"], p4["y"], p4["z"], dtm, p4["z_scale"]), tid4, umap, p4["z_scale"])
        keep4 = h34 >= MIN_HAG
        n4 = np.full(len(h34), np.nan)
        n4[keep4] = np.random.default_rng(SEEDS_V4[(WID, v, "epoch2")]).uniform(-NOISE_HALF, NOISE_HALF, int(keep4.sum()))
        kchk, hchk = apply_v4(h34, WID, v, "epoch2")
        assert np.array_equal(kchk, keep4) and np.array_equal(np.round((h34[keep4] + n4[keep4]) / STEP) * STEP, hchk)
        # v4T epoch2, as the loader will see it
        pT = cp.read_points([str(dst / "epoch2.laz")], bbox, fields=("return_number",))
        assert len(pT["x"]) == len(pos)
        tidT = cp.assign(pT["x"], pT["y"], lab, tr)
        h3T = scale_hag(cp.normalise(pT["x"], pT["y"], pT["z"], dtm, pT["z_scale"]), tidT, umap, pT["z_scale"])
        keepT = h3T >= MIN_HAG
        noiseT = np.full(len(h3T), np.nan)
        reuse = keepT & keep4[pos]; new = keepT & ~keep4[pos]; dropped = ~keepT & keep4[pos]
        noiseT[reuse] = n4[pos][reuse]
        noiseT[new] = np.random.default_rng(SEEDS_V4T[(WID, v, "epoch2")]).uniform(-NOISE_HALF, NOISE_HALF, int(new.sum()))
        notloss = ~np.isin(tidT, list(loss))
        bad_new = int((new & notloss).sum()); bad_drop = int((dropped & notloss).sum())
        same_h = bool(np.array_equal(h3T[notloss], h34[pos][notloss]))
        if bad_new or bad_drop or not same_h:
            raise SystemExit(f"{v}: points outside LOSS crowns changed (new {bad_new}, dropped {bad_drop}, same hag {same_h}); stop")
        np.save(KT / "noise" / f"{v}_epoch2_noise.npy", noiseT)
        h4T = np.round((h3T[keepT] + noiseT[keepT]) / STEP) * STEP
        tk = tidT[keepT]
        counts[(v, "epoch2")] = (cp.crown_p95(tk, h4T, pT["return_number"][keepT], ids).set_index("treeID")["n_points"],
                                 pd.Series(tk).value_counts().reindex(ids).fillna(0).astype(int))
        p1 = cp.read_points([str(dst / "epoch1.laz")], bbox, fields=("return_number",))
        tid1 = cp.assign(p1["x"], p1["y"], lab, tr)
        h31 = scale_hag(cp.normalise(p1["x"], p1["y"], p1["z"], dtm, p1["z_scale"]), tid1, umap, p1["z_scale"])
        k1, h41 = apply_v4(h31, WID, v, "epoch1"); t1 = tid1[k1]
        counts[(v, "epoch1")] = (cp.crown_p95(t1, h41, p1["return_number"][k1], ids).set_index("treeID")["n_points"],
                                 pd.Series(t1).value_counts().reindex(ids).fillna(0).astype(int))
        summary["variants"][v] = dict(epoch2_points_v2=int(len(A2)), epoch2_points_v4T=int(len(pos)),
                                      epoch2_deleted=int((~keep2).sum()), epoch2_loss_points_restored_z=int(inl.sum()),
                                      kept_v4=int(keep4.sum()), kept_v4T=int(keepT.sum()), noise_reused=int(reuse.sum()),
                                      noise_new_seed=int(new.sum()), v4_kept_now_below_floor=int(dropped.sum()),
                                      epoch2_sha256=sh, epoch1_sha256=PL.sha256(dst / "epoch1.laz"))
        log(v, json.dumps(summary["variants"][v]))

    # ---- truth rows
    rows = []
    for _, r in t4.iterrows():
        d = r.to_dict(); cid = int(r.crown_id); v = r.variant
        if r.true_class == "LOSS":
            b0, a0 = float(before.at[cid, "P95"]), float(after.at[cid, "P95"])
            ch = a0 - b0; pct = 100 * ch / b0; below = bool(np.isnan(a0))
            if below:
                pct = -100.0
            d.update(true_change_m=round(float(ch), 6), true_change_pct=round(float(pct), 4),
                     target_missed=bool(abs(pct - r.target_change_pct) > MISS_TOL_PP),
                     p95_full_after_m=round(float(a0), 6), n_full_after=int(after.at[cid, "n_points"]),
                     edit_parameter=f"cut_height_m={edits[cid]['cut_height_m']:.6f}", below_floor_after=below)
        n1 = int(counts[(v, "epoch1")][0].at[cid]); n2 = int(counts[(v, "epoch2")][0].at[cid])
        d.update(n_returns_epoch1=n1, n_returns_epoch2=n2, flag_lt10_returns_epoch1=n1 < FLAG_N,
                 n_returns_any_epoch1=int(counts[(v, "epoch1")][1].at[cid]),
                 n_returns_any_epoch2=int(counts[(v, "epoch2")][1].at[cid]))
        rows.append(d)
    tT = pd.DataFrame(rows)[list(t4.columns)]
    tT.to_csv(KT / "truth.csv", index=False)
    ed = pd.DataFrame(list(edits.values()))
    ed = ed.merge(tT[tT.variant == "DENSITY"][["crown_id", "true_change_pct", "target_missed", "below_floor_after"]]
                  .rename(columns={"crown_id": "treeID", "true_change_pct": "realised_change_pct"}), on="treeID")
    ed.to_csv(KT / "loss_edits.csv", index=False)

    # ---- summary
    nonloss = tT.true_class != "LOSS"
    cols_same = [c for c in t4.columns if not c.startswith("n_returns") and c != "flag_lt10_returns_epoch1"]
    summary.update(
        full_density_points=int(N), points_deleted_full=int(deleted.sum()),
        p95_before_equals_v4=bool(chk_b), none_growth_after_equal_v4=bool(chk_o), loss_after_equals_cut=chk_l,
        rows=int(len(tT)), classes_equal_v4=bool((tT.true_class.values == t4.true_class.values).all()),
        dev_fold_equal_v4=bool((tT.dev_fold.values == t4.dev_fold.values).all()),
        nonloss_rows_equal_v4_except_counts=bool(tT.loc[nonloss, cols_same].reset_index(drop=True)
                                                 .equals(t4.loc[nonloss, cols_same].reset_index(drop=True))),
        n_returns_epoch1_equal_v4=bool((tT.n_returns_epoch1.values == t4.n_returns_epoch1.values).all()),
        n_returns_epoch2_changed_rows_nonloss=int((tT.n_returns_epoch2.values != t4.n_returns_epoch2.values)[nonloss.values].sum()),
        loss={"n": len(edits),
              "below_floor_rule": int(sum(e["rule"] != "cut" for e in edits.values())),
              "below_floor_after": int(ed.below_floor_after.sum()),
              "target_missed_gt_1pp": int(ed.target_missed.sum()),
              "target_missed_gt_1pp_by_target": {str(k): int(g.target_missed.sum()) for k, g in ed.groupby("target_change_pct")},
              "v4_target_missed_gt_1pp": int(dens.loc[dens.true_class == "LOSS", "target_missed"].sum()),
              "v4_below_floor_after": int(dens.loc[dens.true_class == "LOSS", "below_floor_after"].sum()),
              "realised_change_pct_by_target": {str(k): {"mean": float(g.realised_change_pct.mean()),
                                                         "min": float(g.realised_change_pct.min()),
                                                         "max": float(g.realised_change_pct.max())}
                                                for k, g in ed.groupby("target_change_pct")}},
        finished=time.strftime("%Y-%m-%d %H:%M:%S %z"), seconds=time.time() - T0)
    (LT / "build_v4T_summary.json").write_text(json.dumps(summary, indent=1, default=str))
    log(json.dumps({k: v for k, v in summary.items() if k != "variants"}, indent=1, default=str))


if __name__ == "__main__":
    main()
