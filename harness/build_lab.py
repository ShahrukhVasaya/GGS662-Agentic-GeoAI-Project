"""Block 2 step 6 (on benchmark version 3): build the clean-room lab folder ../06_Lab (sibling of 05_PlanA).
Contents: data/<variant>_epoch1.npz, <variant>_epoch2.npz (version 3 loader output of the DEV window: x, y, hag,
return_number, number_of_returns, crown_id), data/<variant>_crowns.npz (treeID, geometry_wkt), dev_truth.csv (DEV only:
treeID, variant, true_class, true_change_pct, dev_fold), verbatim copies of scorer.py, method.py, baselines.py,
lab_data.py (npz reader), run_example.py, README.md. Nothing from LOCKED, key*/, logs or reports; no LAZ.
Run:  run_py.bat -B harness/build_lab.py [v3|v4]   (v3 -> 06_Lab, v4 -> 06_Lab_v4 with run_py.bat; refuses if it exists)"""
import json
import shutil
import sys

import numpy as np
import pandas as pd

import loader as L
from probes import p3_check

VERSION = sys.argv[1] if len(sys.argv) > 1 else "v3"
LAB = L.ROOT.parent / ("06_Lab" if VERSION == "v3" else f"06_Lab_{VERSION}")
VARIANTS = ("DENSITY", "DENSITY_LINE")

LAB_DATA = '''"""Read the lab data into the pair structure the methods expect (same structure as the harness loader).
pair = {"window": "DEV", "variant": variant,
        "epoch1"/"epoch2": dict of per-point arrays x, y, hag, return_number, number_of_returns, crown_id,
        "crowns": GeoDataFrame with columns treeID, geometry (EPSG:32736)}"""
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd

LAB = Path(__file__).resolve().parent
DATA = LAB / "data"
VARIANTS = ("DENSITY", "DENSITY_LINE")


def load_pair(variant):
    if variant not in VARIANTS:
        raise ValueError(variant)
    out = {"window": "DEV", "variant": variant}
    for ep in ("epoch1", "epoch2"):
        with np.load(DATA / f"{variant}_{ep}.npz") as f:
            out[ep] = {k: f[k] for k in ("x", "y", "hag", "return_number", "number_of_returns", "crown_id")}
    with np.load(DATA / f"{variant}_crowns.npz") as f:
        tid, wkt = f["treeID"], f["geometry_wkt"]
    out["crowns"] = gpd.GeoDataFrame({"treeID": tid.astype("int64")}, geometry=gpd.GeoSeries.from_wkt(wkt),
                                     crs="EPSG:32736")
    return out


def load_truth():
    t = pd.read_csv(LAB / "dev_truth.csv")
    t["dev_fold"] = t["dev_fold"].astype(int)
    return t
'''

RUN_EXAMPLE = '''"""Score the example methods B1 and B2 on both variants with the lab scorer (4-fold CV by dev_fold).
Run from this folder:  python -B run_example.py"""
import scorer as S
from baselines import B1, B2
from lab_data import load_pair, load_truth

truth = load_truth()
for variant in ("DENSITY", "DENSITY_LINE"):
    pair = load_pair(variant)
    info = S.crown_info(pair)
    covered = set(info.index[info["covered"]])
    for M in (B1, B2):
        cv = S.cross_validate(M, pair, truth)
        cvc = S.cross_validate(M, pair, truth, subset=covered)
        r = S.recalls(cv["oof"]["true_class"], cv["oof"]["pred"])
        print(f"{M.name} {variant}: primary {cv['mean']:.4f} folds {[round(f, 4) for f in cv['fold_scores']]} "
              f"covered-only {cvc['mean']:.4f} | recall " + ", ".join(f"{c} {r[c][2]:.3f}" for c in r))
'''

README = '''# 06_Lab: crown-change lab (DEV window)

Your work folder. Classify every crown as NONE, LOSS or GROWTH between two airborne laser-scanning epochs of the same
crowns. Everything you need is in this folder; nothing outside it is needed or available.

## Files

| file | what it holds |
|---|---|
| `data/DENSITY_epoch1.npz`, `data/DENSITY_epoch2.npz` | the DENSITY pair, one array per field, one entry per return |
| `data/DENSITY_LINE_epoch1.npz`, `data/DENSITY_LINE_epoch2.npz` | the DENSITY_LINE pair (epoch1 lacks one flight line) |
| `data/DENSITY_crowns.npz`, `data/DENSITY_LINE_crowns.npz` | crown outlines: `treeID` and `geometry_wkt` (EPSG:32736) |
| `dev_truth.csv` | one row per crown and variant: `treeID`, `variant`, `true_class`, `true_change_pct`, `dev_fold` |
| `lab_data.py` | `load_pair(variant)` and `load_truth()`: read the files above into the structure the methods use |
| `method.py` | the method interface (`fit(pairs, truth)`, `predict(pair)`) and a per-crown P95 helper |
| `scorer.py` | the scorer: primary score, 4-fold cross-validation by `dev_fold`, breakdown tables, coverage |
| `baselines.py` | baseline methods B0 to B4; B1 and B2 are the worked examples |
| `run_example.py` | scores B1 and B2 on both variants with the scorer |
| `README.md` | this file |

## Point fields (`*_epoch*.npz`)

- `x`, `y`: metres, EPSG:32736.
- `hag`: metres above the ground model, quantised to 0.001 m.
- `return_number`, `number_of_returns`: per return.
- `crown_id`: `treeID` of the crown outline cell holding the return (1 m grid); 0 = outside every crown.

Returns are read over the 250 m window plus a 20 m buffer. epoch2 is about ten times denser than epoch1 (DENSITY:
708,963 and 7,089,630 returns).

## Task and score

- `predict(pair)` must return one of `NONE`, `LOSS`, `GROWTH` for every `treeID` in `pair["crowns"]`.
- Primary score: the mean of the three per-class recalls, on the DENSITY variant, cross-validated over the four
  `dev_fold` values: fit on three folds, score on the fourth; report the mean and the four fold values.
- For DENSITY_LINE also report coverage (share of crowns with at least one epoch1 return with `hag` >= 1.3 m) and the
  primary score on covered crowns only (`scorer.cross_validate(..., subset=covered)`).
- `fit` receives only the training-fold rows of `dev_truth.csv`.

## Quick start

```
python -B run_example.py
```
'''


N_PTS = {}
NAMES = {"B0": "always NONE", "B1": "P95 change, fixed thresholds -40 % / +10 %",
         "B2": "P95 change, thresholds tuned on the training folds", "B3": "classifier on epoch2 alone",
         "B4": "classifier on epoch1 alone"}
RUN_NOTE = """## Running Python

Run every Python command through `run_py.bat` in this folder, for example `run_py.bat -B run_example.py`.
It is the only way to run Python here: it starts the prepared environment with the libraries it needs.
"""


def main():
    if LAB.exists():
        raise SystemExit(f"{LAB} exists; refusing to overwrite")
    wid = L.dev_window(VERSION)
    (LAB / "data").mkdir(parents=True)
    for v in VARIANTS:
        p = L.load_pair(wid, v, VERSION)
        p3_check(p)
        for ep in ("epoch1", "epoch2"):
            np.savez_compressed(LAB / "data" / f"{v}_{ep}.npz", **{k: p[ep][k] for k in L.EPOCH_FIELDS})
        c = p["crowns"]
        wkt = np.array(c.geometry.to_wkt().tolist())
        np.savez_compressed(LAB / "data" / f"{v}_crowns.npz", treeID=c["treeID"].to_numpy(), geometry_wkt=wkt)
        N_PTS[v] = {ep: int(p[ep]["x"].size) for ep in ("epoch1", "epoch2")}
        print(v, N_PTS[v], "crowns", len(c))
        del p
    t = L.load_truth(wid, None, VERSION)[["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]]
    t.to_csv(LAB / "dev_truth.csv", index=False)
    for f in ("scorer.py", "method.py", "baselines.py"):
        shutil.copyfile(L.HARNESS / f, LAB / f)
    (LAB / "lab_data.py").write_text(LAB_DATA, encoding="utf-8")
    (LAB / "run_example.py").write_text(RUN_EXAMPLE, encoding="utf-8")
    if VERSION == "v3":
        (LAB / "README.md").write_text(README, encoding="utf-8")
    else:
        shutil.copyfile(L.HARNESS / "run_py.bat", LAB / "run_py.bat")
        js = json.load(open(L.ROOT / "results" / f"baselines_dev_{VERSION}.json"))
        NL = chr(10)
        rows = NL.join(f"| {m} | {NAMES[m]} | {js[m + '/DENSITY']['mean']:.4f} | "
                       + " / ".join(f"{x:.4f}" for x in js[m + '/DENSITY']['folds'])
                       + f" | {js[m + '/DENSITY_LINE']['covered_mean']:.4f} |" for m in NAMES)
        table = NL.join(["## Baseline scores (this data, 4-fold CV)", "",
                         "| method | what it does | primary score, DENSITY | DENSITY folds 1-4 | primary score, DENSITY_LINE covered crowns |",
                         "|---|---|---|---|---|", rows, "", ""])
        txt = README.replace("python -B run_example.py", "run_py.bat -B run_example.py")
        txt = txt.replace("## Quick start", RUN_NOTE + NL + table + "## Quick start")
        txt = txt.replace("| `run_example.py` | scores B1 and B2 on both variants with the scorer |",
                          "| `run_example.py` | scores B1 and B2 on both variants with the scorer |" + NL +
                          "| `run_py.bat` | the only way to run Python here: `run_py.bat <arguments>` |")
        txt = txt.replace("- `hag`: metres above the ground model, quantised to 0.001 m.",
                          "- `hag`: metres above the ground model, rounded to 0.01 m; only returns with `hag` >= 0.5 m are included.")
        old = "epoch2 is about ten times denser than epoch1 (DENSITY:" + NL + "708,963 and 7,089,630 returns)."
        assert old in txt
        txt = txt.replace(old, f"epoch2 is about ten times denser than epoch1 (DENSITY: {N_PTS['DENSITY']['epoch1']:,} and" + NL +
                          f"{N_PTS['DENSITY']['epoch2']:,} returns with `hag` >= 0.5 m).")
        (LAB / "README.md").write_text(txt, encoding="utf-8")
    print("lab built:", sorted(str(q.relative_to(LAB)) for q in LAB.rglob("*") if q.is_file()))


if __name__ == "__main__":
    main()
