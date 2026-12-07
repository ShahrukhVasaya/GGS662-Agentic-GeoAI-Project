"""Benchmark version 3 (Block 2c, 2026-11-30) = version 2 files + a per-crown common height scale u.
1. For every analysed crown of both windows draw u ~ log-uniform(0.6, 1.6) with numpy default_rng(NUISANCE_SEED);
   order: windows in build order (DEV first), crowns by ascending treeID, one draw each. -> key_v3/nuisance.csv
2. Truth v3: per-crown full-density P95 (returns >= 1.3 m AFTER scaling) before and after the edit, from
   key_v2/fulldensity/<window>/full_before.laz / full_after.laz with the same u (scripts/nuisance_v3.scale_hag);
   n_returns columns from the version 2 epoch files with the same scaling. Version 2 columns, true_class unchanged,
   below_floor_after logic kept (LOSS with no return >= 1.3 m after -> true_change_pct -100, empty p95 after).
   LOCKED: truth metric only.
No LAZ file is rewritten. Writes key_v3/nuisance.csv, key_v3/truth.csv, logs/build_v3/{seeds.csv, build_v3_summary.json}.
Run from 05_PlanA/scripts:  python -B build_truth_v3.py"""
import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd
import laspy

import crown_p95 as cp
from nuisance_v3 import scale_hag

ROOT = Path(__file__).resolve().parent.parent
B2 = ROOT / "benchmark_v2"; K2 = ROOT / "key_v2"; K3 = ROOT / "key_v3"; LOGS = ROOT / "logs" / "build_v3"
NUISANCE_SEED = 662800            # new seed, Block 2c (not used by any earlier build)
U_LO, U_HI = 0.6, 1.6
WINDOWS = {"W328100_7280750": (328100.0, 7280750.0, 250.0), "W327600_7280500": (327600.0, 7280500.0, 250.0)}  # DEV first
VARIANTS = ("DENSITY", "DENSITY_LINE")
BUF = 20.0; MINPH = 1.3; FLAG_N = 10; MISS_TOL_PP = 1.0


def main():
    for d in (K3, LOGS):
        d.mkdir(parents=True, exist_ok=True)
    for f in (K3 / "nuisance.csv", K3 / "truth.csv", LOGS / "seeds.csv"):
        if f.exists():
            raise SystemExit(f"{f} exists; refusing to overwrite")
    with open(LOGS / "seeds.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["purpose", "seed", "rng", "distribution"])
        w.writerow(["nuisance_u_all_crowns", NUISANCE_SEED, "numpy.random.default_rng", f"exp(uniform(log {U_LO}, log {U_HI}))"])
    t2 = pd.read_csv(K2 / "truth.csv")
    rng = np.random.default_rng(NUISANCE_SEED)
    nu = []
    for wid in WINDOWS:
        ids = np.sort(t2.loc[(t2.window_id == wid) & (t2.variant == "DENSITY"), "crown_id"].to_numpy())
        u = np.exp(rng.uniform(np.log(U_LO), np.log(U_HI), len(ids)))
        nu.append(pd.DataFrame({"window_id": wid, "treeID": ids, "u": u}))
    nu = pd.concat(nu, ignore_index=True)
    nu.to_csv(K3 / "nuisance.csv", index=False, float_format="%.17g")
    nu = pd.read_csv(K3 / "nuisance.csv")          # use exactly what was written
    summary = {"seed": NUISANCE_SEED, "u_range": [U_LO, U_HI], "windows": {}}
    rows = []
    for wid, (x0, y0, s) in WINDOWS.items():
        umap = dict(zip(nu.loc[nu.window_id == wid, "treeID"].astype(int), nu.loc[nu.window_id == wid, "u"].astype(float)))
        crowns = cp.gpd.read_file(B2 / wid / "DENSITY" / "crowns.gpkg", layer="crowns")
        lab, tr = cp.label_grid(crowns)
        dtm = str(B2 / wid / "DENSITY" / "dtm.tif")
        ids = np.array(sorted(umap))
        full = {}
        for st in ("before", "after"):
            f = laspy.read(K2 / "fulldensity" / wid / f"full_{st}.laz")
            x, y, z = np.asarray(f.x), np.asarray(f.y), np.asarray(f.z); zs = float(f.header.scales[2])
            tid = cp.assign(x, y, lab, tr)
            h = scale_hag(cp.normalise(x, y, z, dtm, zs), tid, umap, zs)
            full[st] = cp.crown_p95(tid, h, np.asarray(f.return_number), ids).set_index("treeID")
            del f, x, y, z, tid, h
        bbox = (x0 - BUF, y0 - BUF, x0 + s + BUF, y0 + s + BUF)
        ep = {}
        for v in VARIANTS:
            for e in ("epoch1", "epoch2"):
                p = cp.read_points([str(B2 / wid / v / f"{e}.laz")], bbox, fields=("return_number",))
                tid = cp.assign(p["x"], p["y"], lab, tr)
                h = scale_hag(cp.normalise(p["x"], p["y"], p["z"], dtm, p["z_scale"]), tid, umap, p["z_scale"])
                n13 = cp.crown_p95(tid, h, p["return_number"], ids).set_index("treeID")["n_points"]
                nany = pd.Series(tid).value_counts().reindex(ids).fillna(0).astype(int)
                ep[(v, e)] = (n13, nany)
        tw = t2[t2.window_id == wid]
        for _, r in tw.iterrows():
            c = int(r.crown_id); v = r.variant; cls = r.true_class
            b0, a0 = full["before"].at[c, "P95"], full["after"].at[c, "P95"]
            ch = a0 - b0
            pct = 100 * ch / b0 if np.isfinite(b0) and b0 else np.nan
            below = bool(cls == "LOSS" and np.isnan(a0))
            if below:
                pct = -100.0
            tgt = r.target_change_pct
            n1 = int(ep[(v, "epoch1")][0].at[c]); n2 = int(ep[(v, "epoch2")][0].at[c])
            d = r.to_dict()
            d.update(true_change_m=round(float(ch), 6), true_change_pct=round(float(pct), 4),
                     n_returns_epoch1=n1, n_returns_epoch2=n2,
                     target_missed=(bool(abs(pct - tgt) > MISS_TOL_PP) if cls != "NONE" else False),
                     flag_lt10_returns_epoch1=n1 < FLAG_N,
                     p95_full_before_m=round(float(b0), 6), p95_full_after_m=round(float(a0), 6),
                     n_full_before=int(full["before"].at[c, "n_points"]), n_full_after=int(full["after"].at[c, "n_points"]),
                     n_returns_any_epoch1=int(ep[(v, "epoch1")][1].at[c]), n_returns_any_epoch2=int(ep[(v, "epoch2")][1].at[c]),
                     below_floor_after=below)
            rows.append(d)
        none = tw.loc[(tw.variant == "DENSITY") & (tw.true_class == "NONE"), "crown_id"].astype(int).to_numpy()
        w2 = bool(np.array_equal(full["before"].loc[none, "P95"].to_numpy(), full["after"].loc[none, "P95"].to_numpy(), equal_nan=True)
                  and full["before"].loc[none, "n_points"].equals(full["after"].loc[none, "n_points"]))
        summary["windows"][wid] = {"crowns": int(len(ids)), "u_min": float(min(umap.values())), "u_max": float(max(umap.values())),
                                   "undefined_p95_before": int(full["before"]["P95"].isna().sum()),
                                   "W2_none_p95_before_equals_after": w2}
        print(wid, summary["windows"][wid], flush=True)
    t3 = pd.DataFrame(rows)[list(t2.columns)]
    # W1
    k = ["window_id", "variant", "crown_id"]
    m = t2[k + ["true_class"]].merge(t3[k + ["true_class"]], on=k, how="outer", suffixes=("_v2", "_v3"))
    summary["W1_rows_v2_v3"] = [int(len(t2)), int(len(t3))]
    summary["W1_class_mismatches"] = int((m.true_class_v2 != m.true_class_v3).sum())
    # NONE crowns with no epoch2 return >= 1.3 m after scaling (stop rule: > 2 %)
    nz = {}
    for (wid, v), g in t3[t3.true_class == "NONE"].groupby(["window_id", "variant"]):
        z = int((g.n_returns_epoch2 == 0).sum()); nz[f"{wid}/{v}"] = {"zero_epoch2": z, "n_none": int(len(g)), "share": z / len(g)}
    summary["none_zero_epoch2"] = nz
    summary["below_floor_after"] = {wid: int(t3[(t3.window_id == wid) & (t3.variant == "DENSITY")].below_floor_after.sum()) for wid in WINDOWS}
    t3.to_csv(K3 / "truth.csv", index=False)
    (LOGS / "build_v3_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("W1_rows_v2_v3", "W1_class_mismatches", "none_zero_epoch2", "below_floor_after")}, indent=1))


if __name__ == "__main__":
    main()
