"""Truth for benchmark version 4 (Part A, 2026-11-30): the version 3 truth (full density, exact scaling, no noise),
with only the n_returns columns recomputed from the version 4 epochs (v2 epoch files + u scale + noise_v4.apply_v4):
n_returns_epoch1/2 (returns >= 1.3 m in the crown) and n_returns_any_epoch1/2 (all kept returns in the crown).
flag_lt10_returns_epoch1 is a direct function of n_returns_epoch1 and is recomputed with it. LOCKED: counts only.
Writes key_v4/truth.csv and logs/build_v4/{seeds.csv, build_v4_summary.json}.
Run from 05_PlanA/scripts:  ..\\harness\\run_py.bat -B build_truth_v4.py"""
import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd

import crown_p95 as cp
from nuisance_v3 import scale_hag
from noise_v4 import apply_v4, SEEDS, MIN_HAG, NOISE_HALF, STEP

ROOT = Path(__file__).resolve().parent.parent
B2 = ROOT / "benchmark_v2"; K3 = ROOT / "key_v3"; K4 = ROOT / "key_v4"; LOGS = ROOT / "logs" / "build_v4"
WINDOWS = {"W328100_7280750": (328100.0, 7280750.0, 250.0), "W327600_7280500": (327600.0, 7280500.0, 250.0)}
VARIANTS = ("DENSITY", "DENSITY_LINE")
BUF = 20.0; FLAG_N = 10


def main():
    for d in (K4, LOGS):
        d.mkdir(parents=True, exist_ok=True)
    for f in (K4 / "truth.csv", LOGS / "seeds.csv"):
        if f.exists():
            raise SystemExit(f"{f} exists; refusing to overwrite")
    with open(LOGS / "seeds.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["window_id", "variant", "epoch", "seed", "rng", "step"])
        for (wid, v, e), s in SEEDS.items():
            w.writerow([wid, v, e, s, "numpy.random.default_rng",
                        f"keep hag >= {MIN_HAG}; uniform(-{NOISE_HALF}, {NOISE_HALF}) in file order over kept points; round to {STEP}"])
    t3 = pd.read_csv(K3 / "truth.csv"); nu = pd.read_csv(K3 / "nuisance.csv")
    summary = {"points": {}}
    counts = {}
    for wid, (x0, y0, s) in WINDOWS.items():
        umap = dict(zip(nu.loc[nu.window_id == wid, "treeID"].astype(int), nu.loc[nu.window_id == wid, "u"].astype(float)))
        crowns = cp.gpd.read_file(B2 / wid / "DENSITY" / "crowns.gpkg", layer="crowns")
        lab, tr = cp.label_grid(crowns)
        dtm = str(B2 / wid / "DENSITY" / "dtm.tif")
        ids = np.array(sorted(umap))
        bbox = (x0 - BUF, y0 - BUF, x0 + s + BUF, y0 + s + BUF)
        for v in VARIANTS:
            for e in ("epoch1", "epoch2"):
                p = cp.read_points([str(B2 / wid / v / f"{e}.laz")], bbox, fields=("return_number",))
                tid = cp.assign(p["x"], p["y"], lab, tr)
                h3 = scale_hag(cp.normalise(p["x"], p["y"], p["z"], dtm, p["z_scale"]), tid, umap, p["z_scale"])
                keep, h4 = apply_v4(h3, wid, v, e)
                tk = tid[keep]
                n13 = cp.crown_p95(tk, h4, p["return_number"][keep], ids).set_index("treeID")["n_points"]
                nany = pd.Series(tk).value_counts().reindex(ids).fillna(0).astype(int)
                counts[(wid, v, e)] = (n13, nany)
                summary["points"][f"{wid}/{v}/{e}"] = {"read": int(len(h3)), "kept": int(keep.sum()),
                                                      "min_hag_after": float(h4.min())}
                print(wid, v, e, summary["points"][f"{wid}/{v}/{e}"], flush=True)
    rows = []
    for _, r in t3.iterrows():
        d = r.to_dict(); k = (r.window_id, r.variant)
        c = int(r.crown_id)
        d["n_returns_epoch1"] = int(counts[k + ("epoch1",)][0].at[c]); d["n_returns_epoch2"] = int(counts[k + ("epoch2",)][0].at[c])
        d["n_returns_any_epoch1"] = int(counts[k + ("epoch1",)][1].at[c]); d["n_returns_any_epoch2"] = int(counts[k + ("epoch2",)][1].at[c])
        d["flag_lt10_returns_epoch1"] = d["n_returns_epoch1"] < FLAG_N
        rows.append(d)
    t4 = pd.DataFrame(rows)[list(t3.columns)]
    t4.to_csv(K4 / "truth.csv", index=False)
    keep_cols = [c for c in t3.columns if not c.startswith("n_returns") and c != "flag_lt10_returns_epoch1"]
    a, b = t3[keep_cols], t4[keep_cols]
    summary["X1_rows"] = [int(len(t3)), int(len(t4))]
    summary["X1_class_mismatches"] = int((t3.true_class != t4.true_class).sum())
    summary["other_columns_identical_to_v3"] = bool(a.equals(b))
    summary["n_returns_epoch1_changed_rows"] = int((t3.n_returns_epoch1 != t4.n_returns_epoch1).sum())
    summary["n_returns_epoch2_changed_rows"] = int((t3.n_returns_epoch2 != t4.n_returns_epoch2).sum())
    (LOGS / "build_v4_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: v for k, v in summary.items() if k != "points"}, indent=1))


if __name__ == "__main__":
    main()
