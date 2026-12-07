"""VERSION 2 (Block 2b, 2026-11-29). Copy of build_benchmark.py; changes, all marked "# v2":
  - reads config_v2.ini (sources in ../../GGS662_Source; outputs benchmark_v2/, key_v2/, logs/build_v2/);
  - LOSS edit: Z' = DTM + s * (Z - DTM) for every return in the crown, s < 1 iterated so the full-density P95
    (returns >= 1.3 m) drops by p percent; no return is deleted;
  - a LOSS crown left with no return >= 1.3 m gets true_change_pct = -100, empty p95_full_after_m and the new column
    below_floor_after = True;
  - epoch2 density fixed to the version 1 value per window ([params_v2]); stop if the disjoint draw cannot hold it.
Everything else (seeds, crowns, classes, sizes, GROWTH edit, epoch1 density, draws) is unchanged.

Original description (version 1), LOSS line superseded as above:
Step 4: build the truth-by-construction benchmark for every window in config.ini.

Per window (full-density points read over window + buffer, pilot rule):
  a. choose round(edit_fraction/2 * n) LOSS and the same number of GROWTH crowns at random from the analysed crowns
     (treetop in window, >= min crown height, defined full-density P95); sizes spread evenly (cyclic, shuffled).
  b. edited full-density copy (point identity = index in the full-density read, kept through the edit):
       LOSS   delete every return of the crown with normalised height > t, t = f * P95_before, f chosen so the
              full-density P95 is as close as possible to (1 - p) * P95_before;
       GROWTH Z_new = DTM + s * (Z - DTM) for the crown's returns above ground, s iterated so the full-density P95
              is (1 + p) * P95_before.
  c. truth = full-density P95 before and after (crown_p95: all returns >= 1.3 m, type 7), recomputed from the
     edited arrays through the same normalisation + label grid.
  d./e. per variant: epoch1 = thinning of UNEDITED points (DENSITY: all; DENSITY_LINE: without the flight line with
     the most points in the buffered area) to 8.43 /m2; epoch2 = thinning of EDITED points not used in that epoch1.
Outputs: benchmark/<window>/<variant>/{epoch1.laz, epoch2.laz, crowns.gpkg, dtm.tif};
         key/truth.csv, key/split.csv, key/fulldensity/<window>/..., key/indices/<window>/...; logs/seeds.csv,
         logs/build_summary.json."""
import csv
import json
import shutil
import sys
import time
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
import planA_config as C
C.CFG_FILE = C.ROOT / "config_v2.ini"   # v2
C.CFG = C.load()                         # v2
import pilot_lib as L
import crown_p95 as cp

T0 = time.time()
prm = C.CFG["params"]
BUF = float(prm["buffer_m"]); D1 = float(prm["density_epoch1"]); D2_NOM = float(prm["density_epoch2"])
FRAC = float(prm["edit_fraction"]); LOSS_P = C.floats("params", "loss_pct"); GROW_P = C.floats("params", "growth_pct")
MINPH = float(prm["min_point_height"]); MINCH = float(prm["min_crown_height"]); FLAG_N = int(prm["flag_min_returns_epoch1"])
VARIANTS = [v.strip() for v in prm["variants"].split(",")]
SEEDS = C.CFG["seeds"]
DTM = C.p("dtm"); BENCH = C.p("benchmark"); KEY = C.p("key"); LOGS = C.p("logs")
MISS_TOL_PP = 1.0          # an edit "misses" its target if |reached - target| > 1 percentage point (reported)


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


def seed(name):
    return int(SEEDS[name])


def dtm_values(x, y):
    """Same cell lookup as crown_p95.normalise (no interpolation), returning the DTM value per point."""
    with rasterio.open(DTM) as src:
        a = src.read(1, masked=True).filled(np.nan); t = src.transform
        col = np.floor((x - t.c) / t.a).astype(np.int64); row = np.floor((y - t.f) / t.e).astype(np.int64)
        ok = (row >= 0) & (row < src.height) & (col >= 0) & (col < src.width)
        g = np.full(x.shape, np.nan); g[ok] = a[row[ok], col[ok]]
    if np.isnan(g).any():
        raise ValueError("points without DTM value")
    return g


def p95_prefix(zz):
    """P95 (type 7) of zz[:i] for every i = 1..n, zz sorted ascending."""
    i = np.arange(1, len(zz) + 1)
    h = (i - 1) * 0.95; lo = np.floor(h).astype(np.int64); hi = np.minimum(lo + 1, i - 1)
    return zz[lo] + (h - lo) * (zz[hi] - zz[lo])


def q(zn, zs):
    return np.round(zn / zs) * zs


def build_window(wid, w, truth_rows, summary):
    out_w = BENCH / wid
    if out_w.exists():
        raise SystemExit(f"{out_w} exists; refusing to overwrite")
    x0, y0, s = w["x0"], w["y0"], w["size"]
    win = (x0, y0, s); bbox = L.bbox_of(x0, y0, s, BUF); area = (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])
    F, hdr = L.read_full(C.las_files(), bbox); N = len(F)
    sx, sy, sz = hdr.scales; ox, oy, oz = hdr.offsets
    x = F["X"] * sx + ox; y = F["Y"] * sy + oy; z = F["Z"] * sz + oz
    rn = (F["bit_fields"] & 0x0F).astype(np.int64)            # PF 6-10: return number in the low 4 bits
    log(wid, "full-density points", N)
    # duplicate diagnostics of the source read (full record, and XYZ only)
    vb = np.ascontiguousarray(F).view(np.dtype((np.void, F.dtype.itemsize))).ravel()
    n_dup_rec = int(N - len(np.unique(vb)))
    xyz = pd.DataFrame({"X": F["X"], "Y": F["Y"], "Z": F["Z"]})
    n_dup_xyz = int(xyz.duplicated().sum())
    log(wid, "duplicate full records", n_dup_rec, "duplicate XYZ", n_dup_xyz)

    g = dtm_values(x, y)
    zn = cp.normalise(x, y, z, DTM, sz)
    crowns_all, sel = cp.load_crowns(w["crowns"], win, MINCH)
    lab, tr = cp.label_grid(crowns_all)
    tid = cp.assign(x, y, lab, tr)
    ids = np.array(sorted(sel["treeID"].astype(int)))
    before = cp.crown_p95(tid, zn, rn, ids, "all", MINPH).set_index("treeID")
    # check: the subset crowns file (analysed crowns only) gives the same assignment / P95 as all A5 polygons
    lab_s, tr_s = cp.label_grid(sel)
    b_sub = cp.crown_p95(cp.assign(x, y, lab_s, tr_s), zn, rn, ids, "all", MINPH).set_index("treeID")
    subset_same = bool(before["n_points"].equals(b_sub["n_points"]) and
                       np.array_equal(before["P95"].to_numpy(), b_sub["P95"].to_numpy(), equal_nan=True))
    log(wid, "analysed crowns", len(ids), "undefined P95", int(before["P95"].isna().sum()), "subset file same:", subset_same)
    if not subset_same:
        raise SystemExit("subset crowns file changes point assignment; stop")

    # a. choose crowns and sizes
    elig = before.index[before["P95"].notna()].to_numpy()
    nh = int(round(FRAC / 2 * len(elig)))
    perm = np.random.default_rng(seed(f"{wid}.crown_selection")).permutation(elig)
    loss_ids, grow_ids = np.sort(perm[:nh]), np.sort(perm[nh:2 * nh])
    rs = np.random.default_rng(seed(f"{wid}.size_assignment"))
    ls = np.resize(np.array(LOSS_P), nh); rs.shuffle(ls)
    gs = np.resize(np.array(GROW_P), nh); rs.shuffle(gs)
    plan = {int(c): ("LOSS", float(p)) for c, p in zip(loss_ids, ls)}
    plan.update({int(c): ("GROWTH", float(p)) for c, p in zip(grow_ids, gs)})
    log(wid, "LOSS", nh, "GROWTH", nh, "of eligible", len(elig))

    # b. edit (in memory, on a copy)
    E = F.copy(); alive = np.ones(N, bool)
    order = np.argsort(tid, kind="stable"); ts = tid[order]
    edit_param = {}
    for c, (cls, p) in plan.items():
        a, b = np.searchsorted(ts, [c, c + 1]); idx = order[a:b]
        H = float(before.at[c, "P95"])
        if cls == "LOSS":   # v2: height scaling of every return in the crown, s < 1; nothing deleted
            zt = z[idx] - g[idx]; target = (1 - p / 100) * H; sfac = 1 - p / 100; good = 1.0
            for _ in range(60):
                zq = q(sfac * zt, sz); v = zq[zq >= MINPH]
                if len(v) == 0:
                    if target < MINPH:      # target below the 1.3 m floor: no return >= 1.3 m left
                        break
                    sfac = (sfac + good) / 2  # reachable target overshot: back off towards the last defined s
                    continue
                good = sfac
                Pn = float(np.percentile(v, 95, method="linear"))
                if abs(Pn - target) < 0.5 * sz:
                    break
                sfac *= target / Pn
            E["Z"][idx] = np.round((g[idx] + sfac * zt - oz) / sz).astype(F["Z"].dtype)
            edit_param[c] = ("scale_factor", sfac)
        else:
            zt = z[idx] - g[idx]; up = zt > 0; target = (1 + p / 100) * H; sfac = 1 + p / 100
            for _ in range(60):
                zq = q(np.where(up, sfac * zt, zt), sz); v = zq[zq >= MINPH]
                Pn = float(np.percentile(v, 95, method="linear"))
                if abs(Pn - target) < 0.5 * sz:
                    break
                sfac *= target / Pn
            newz = np.round((g[idx] + np.where(up, sfac * zt, zt) - oz) / sz).astype(F["Z"].dtype)
            E["Z"][idx] = newz
            edit_param[c] = ("stretch_factor", sfac)

    # c. truth from the edited full-density copy (same pipeline)
    zE = E["Z"] * sz + oz
    znE = cp.normalise(x[alive], y[alive], zE[alive], DTM, sz)
    after = cp.crown_p95(tid[alive], znE, rn[alive], ids, "all", MINPH).set_index("treeID")
    none_ids = [c for c in ids if c not in plan]
    g5_ok = bool(np.array_equal(before.loc[none_ids, "P95"].to_numpy(), after.loc[none_ids, "P95"].to_numpy(), equal_nan=True)
                 and before.loc[none_ids, "n_points"].equals(after.loc[none_ids, "n_points"]))
    log(wid, "points deleted", int((~alive).sum()), "NONE crowns unchanged (G5 build check):", g5_ok)
    if not g5_ok:
        raise SystemExit("G5 fails in build; stop")

    # save full-density before / after (key only; never in benchmark/)
    kd = KEY / "fulldensity" / wid; kd.mkdir(parents=True, exist_ok=True)
    sh_before = L.write_laz(F, hdr, kd / "full_before.laz")
    sh_after = L.write_laz(E[alive], hdr, kd / "full_after.laz")
    np.save(kd / "full_after_index_into_before.npy", np.flatnonzero(alive))

    # d./e. thinning per variant
    k1 = int(round(D1 * area))
    psid = F["point_source_id"]; lid, lcnt = np.unique(psid, return_counts=True); line = int(lid[np.argmax(lcnt)])
    e1 = {}
    for v in VARIANTS:
        if v == "DENSITY":
            e1[v] = L.thin_indices(N, k1, seed(f"{wid}.{v}.epoch1"))
        elif v == "DENSITY_LINE":
            cand = np.flatnonzero(psid != line)
            e1[v] = cand[L.thin_indices(len(cand), k1, seed(f"{wid}.{v}.epoch1"))]
        else:
            raise ValueError(v)
    pools = {}
    for v in VARIANTS:
        m = alive.copy(); m[e1[v]] = False; pools[v] = np.flatnonzero(m)
    min_pool = min(len(p) for p in pools.values())
    k2_nom = int(round(D2_NOM * area))
    # v2: epoch2 density fixed to the version 1 value of this window; stop if the disjoint draw cannot hold it
    d2 = float(C.CFG["params_v2"][f"{wid}.density_epoch2"]); k2 = int(round(d2 * area))
    if k2 > min_pool:
        dmax = np.floor(min_pool / area * 100) / 100
        while int(round(dmax * area)) > min_pool:
            dmax = round(dmax - 0.01, 2)
        raise SystemExit(f"{wid}: epoch2 {d2} needs k={k2} > smallest disjoint pool {min_pool}; largest fitting {dmax}; stop")
    d2_rule = "fixed to the version 1 density of this window (Block 2b)"
    log(wid, "k1", k1, "k2", k2, "d2", d2, "min pool", min_pool, d2_rule)

    gsel = gpd.read_file(w["crowns"], layer="crowns"); gtt = gpd.read_file(w["crowns"], layer="treetops")
    gsel = gsel[gsel["treeID"].astype(int).isin(ids)].drop(columns=["n_points_full"]).sort_values("treeID")
    gtt = gtt[gtt["treeID"].astype(int).isin(ids)].sort_values("treeID")
    vinfo = {}
    kidx = KEY / "indices" / wid; kidx.mkdir(parents=True, exist_ok=True)
    for v in VARIANTS:
        e2 = pools[v][L.thin_indices(len(pools[v]), k2, seed(f"{wid}.{v}.epoch2"))]
        assert len(np.intersect1d(e1[v], e2)) == 0
        d = out_w / v; d.mkdir(parents=True)
        s1 = L.write_laz(F[e1[v]], hdr, d / "epoch1.laz")
        s2 = L.write_laz(E[e2], hdr, d / "epoch2.laz")
        gsel.to_file(d / "crowns.gpkg", layer="crowns", driver="GPKG")
        gtt.to_file(d / "crowns.gpkg", layer="treetops", driver="GPKG")
        shutil.copyfile(DTM, d / "dtm.tif")
        np.save(kidx / f"{v}_epoch1.npy", e1[v]); np.save(kidx / f"{v}_epoch2.npy", e2)
        # returns per crown, as a method would see them (from the written files)
        r = {}
        for ep in ("epoch1", "epoch2"):
            df, info = cp.run([str(d / f"{ep}.laz")], str(d / "crowns.gpkg"), str(d / "dtm.tif"), win, BUF)
            df = df.set_index("treeID")
            anyc = pd.Series(info["tid"]).value_counts()
            r[ep] = (df["n_points"], anyc.reindex(ids).fillna(0).astype(int))
        e1psid = np.unique(F["point_source_id"][e1[v]], return_counts=True)
        vinfo[v] = dict(k1=int(len(e1[v])), k2=int(len(e2)), density_epoch1=D1, density_epoch2=float(d2),
                        ratio_epoch2_to_epoch1=float(d2 / D1), pool_size=int(len(pools[v])),
                        epoch1_sha256=s1, epoch2_sha256=s2, crowns_sha256=L.sha256(d / "crowns.gpkg"),
                        dtm_sha256=L.sha256(d / "dtm.tif"), removed_line=line if v == "DENSITY_LINE" else None,
                        epoch1_lines={int(a): int(b) for a, b in zip(*e1psid)},
                        crowns_zero_returns_ge1p3_epoch1=int((r["epoch1"][0] == 0).sum()),
                        crowns_zero_returns_any_epoch1=int((r["epoch1"][1] == 0).sum()),
                        crowns_lt10_epoch1=int((r["epoch1"][0] < FLAG_N).sum()))
        log(wid, v, json.dumps({k: vinfo[v][k] for k in ("k1", "k2", "density_epoch2", "crowns_zero_returns_ge1p3_epoch1",
                                                          "crowns_zero_returns_any_epoch1", "crowns_lt10_epoch1")}))
        tt = gtt.set_index(gtt["treeID"].astype(int))
        for c in ids:
            cls, p = plan.get(int(c), ("NONE", 0.0))
            b0, a0 = before.at[c, "P95"], after.at[c, "P95"]
            ch = a0 - b0
            pct = 100 * ch / b0 if b0 else np.nan
            below = bool(cls == "LOSS" and np.isnan(a0))     # v2
            if below:                                         # v2
                pct = -100.0
            if w["role"] == "DEV":
                gx, gy = tt.at[c, "geometry"].x, tt.at[c, "geometry"].y
                fold = 1 + int(gx >= x0 + s / 2) + 2 * int(gy >= y0 + s / 2)
            else:
                fold = ""
            n1, n2 = int(r["epoch1"][0].at[c]), int(r["epoch2"][0].at[c])
            truth_rows.append(dict(
                window_id=wid, variant=v, crown_id=int(c), true_class=cls, true_change_m=round(float(ch), 6),
                true_change_pct=round(float(pct), 4), n_returns_epoch1=n1, n_returns_epoch2=n2,
                dev_fold=fold, target_change_pct=(-p if cls == "LOSS" else p),
                target_missed=(bool(abs(pct - (-p if cls == "LOSS" else p)) > MISS_TOL_PP) if cls != "NONE" else False),
                flag_lt10_returns_epoch1=n1 < FLAG_N,
                p95_full_before_m=round(float(b0), 6), p95_full_after_m=round(float(a0), 6),
                n_full_before=int(before.at[c, "n_points"]), n_full_after=int(after.at[c, "n_points"]),
                n_returns_any_epoch1=int(r["epoch1"][1].at[c]), n_returns_any_epoch2=int(r["epoch2"][1].at[c]),
                edit_parameter=(f"{edit_param[c][0]}={edit_param[c][1]:.6f}" if c in edit_param else ""),
                below_floor_after=below))                     # v2
    summary[wid] = dict(site=w["site"], role=w["role"], bbox_buffered=bbox, area_buffered_m2=area, n_full=int(N),
                        duplicate_full_records_in_source=n_dup_rec, duplicate_xyz_in_source=n_dup_xyz,
                        analysed_crowns=int(len(ids)), undefined_p95_before=int(before["P95"].isna().sum()),
                        n_loss=nh, n_growth=nh, points_deleted=int((~alive).sum()),
                        points_scaled_loss=int(sum(len(order[slice(*np.searchsorted(ts, [c, c + 1]))]) for c in loss_ids)),  # v2
                        loss_below_floor_after=int(sum(1 for c in loss_ids if np.isnan(after.at[c, "P95"]))),  # v2
                        points_stretched=int(sum(len(order[slice(*np.searchsorted(ts, [c, c + 1]))]) for c in grow_ids)),
                        removed_line_DENSITY_LINE=line, lines_buffered={int(a): int(b) for a, b in zip(lid, lcnt)},
                        k2_nominal=k2_nom, min_pool=int(min_pool), epoch2_rule=d2_rule, subset_crowns_same=subset_same,
                        g5_build_check=g5_ok, full_before_sha256=sh_before, full_after_sha256=sh_after, variants=vinfo)


def main():
    for f in (KEY / "truth.csv", KEY / "split.csv", LOGS / "seeds.csv"):
        if f.exists():
            raise SystemExit(f"{f} exists; refusing to overwrite")
    wins = C.windows()
    with open(LOGS / "seeds.csv", "w", newline="") as fh:       # written BEFORE any draw
        wr = csv.writer(fh); wr.writerow(["window_id", "purpose", "variant", "seed", "rng"])
        for k, val in SEEDS.items():
            parts = k.split(".")
            wr.writerow([parts[0], ".".join(parts[1:]) if len(parts) == 2 else parts[2],
                         parts[1] if len(parts) == 3 else "", int(val), "numpy.random.default_rng"])
    with open(KEY / "split.csv", "w", newline="") as fh:
        wr = csv.writer(fh); wr.writerow(["window_id", "site", "role"])
        for wid, w in wins.items():
            wr.writerow([wid, w["site"], w["role"]])
    rows, summary = [], {}
    for wid in sorted(wins, key=lambda k: wins[k]["role"]):     # DEV first
        build_window(wid, wins[wid], rows, summary)
    pd.DataFrame(rows).to_csv(KEY / "truth.csv", index=False)
    summary["seconds"] = time.time() - T0
    (LOGS / "build_summary.json").write_text(json.dumps(summary, indent=1, default=str))
    log("done")


if __name__ == "__main__":
    main()
