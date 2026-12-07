"""Block 5: choose the example crowns for figures P1-P5 by fixed rules, BEFORE any plotting script exists.
DEV only. Inputs: key_v4/truth.csv and key_v4T/truth.csv (DEV lines only, read line by line),
benchmark_v2/<DEV>/DENSITY/crowns.gpkg (crown area), config_v2.ini (DEV window origin).
Writes logs/block5/EXAMPLE_RULES.md and logs/block5/examples.json (exclusive create).

Rules (all on DENSITY rows; "area" = crown outline area in m2; "count" = n_returns_epoch1 of key_v4/truth.csv,
epoch1 returns >= 1.3 m; ties are broken by |area - median area of the candidate set|, then lowest treeID):
  P1  the NONE crown whose count is closest to the median count of all NONE crowns.
  P2  for each N in (5, 30, 150): the NONE crown whose count is closest to N.
  P3  among LOSS crowns with target -40 % that reach the target within 1 percentage point in BOTH v4 and v4T
      (target_missed False in key_v4/truth.csv and key_v4T/truth.csv), the crown whose area is closest to the
      median area of that set.
  P4  the P3 crown (so the concept figure shows a real change).
  P5  the 50 m x 50 m block at the centre of the DEV window: x0+100 .. x0+150, y0+100 .. y0+150.
"""
import configparser
import io
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
WID = "W328100_7280750"


def window_csv(path, window):
    keep = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        keep.append(f.readline())
        assert keep[0].split(",", 1)[0].strip() == "window_id"
        for line in f:
            if line.split(",", 1)[0] == window:
                keep.append(line)
    return pd.read_csv(io.StringIO("".join(keep)))


def pick(df, key, target, area_med):
    d = df.assign(_k=(df[key] - target).abs(), _a=(df["area_m2"] - area_med).abs())
    return int(d.sort_values(["_k", "_a", "treeID"]).iloc[0]["treeID"])


def main():
    for f in ("EXAMPLE_RULES.md", "examples.json"):
        if (OUT / f).exists():
            raise SystemExit(f"{f} exists")
    c = configparser.ConfigParser(inline_comment_prefixes=None); c.optionxform = str
    c.read(ROOT / "config_v2.ini", encoding="utf-8")
    w = c[f"window:{WID}"]; assert w["role"] == "DEV"
    x0, y0 = float(w["x0"]), float(w["y0"])
    t4 = window_csv(ROOT / "key_v4" / "truth.csv", WID); tT = window_csv(ROOT / "key_v4T" / "truth.csv", WID)
    t4 = t4[t4.variant == "DENSITY"].rename(columns={"crown_id": "treeID"})
    tT = tT[tT.variant == "DENSITY"].rename(columns={"crown_id": "treeID"})
    cr = gpd.read_file(ROOT / "benchmark_v2" / WID / "DENSITY" / "crowns.gpkg", layer="crowns")
    area = pd.DataFrame({"treeID": cr["treeID"].astype(int), "area_m2": cr.geometry.area})
    d = t4.merge(area, on="treeID").merge(tT[["treeID", "target_missed", "true_change_pct"]], on="treeID",
                                          suffixes=("", "_v4T"))
    none = d[d.true_class == "NONE"]
    med_n, med_a = float(none.n_returns_epoch1.median()), float(none.area_m2.median())
    ex = {"P1": pick(none, "n_returns_epoch1", med_n, med_a)}
    ex["P2"] = {str(N): pick(none, "n_returns_epoch1", N, med_a) for N in (5, 30, 150)}
    cand = d[(d.true_class == "LOSS") & (d.target_change_pct == -40) & (~d.target_missed.astype(bool))
             & (~d.target_missed_v4T.astype(bool))]
    med_a3 = float(cand.area_m2.median())
    ex["P3"] = int(cand.assign(_a=(cand.area_m2 - med_a3).abs()).sort_values(["_a", "treeID"]).iloc[0]["treeID"])
    ex["P4"] = ex["P3"]
    ex["P5_block"] = [x0 + 100, y0 + 100, x0 + 150, y0 + 150]
    rows = []
    for k, v in (("P1", ex["P1"]), *[(f"P2 N={N}", t) for N, t in ex["P2"].items()], ("P3/P4", ex["P3"])):
        r = d[d.treeID == v].iloc[0]
        rows.append(f"| {k} | {v} | {r.true_class} | {int(r.n_returns_epoch1)} | {r.area_m2:.1f} | "
                    f"{r.true_change_pct} | {r.true_change_pct_v4T} |")
    T = time.strftime("%Y-%m-%d %H:%M:%S %z")
    doc = (f"# Example crowns for figures P1-P5 (Block 5)\n\nChosen {T} by logs/block5/select_examples.py, before any "
           f"plotting script was written. DEV window {WID}, DENSITY.\n\n## Rules\n\n" + __doc__.split("Rules", 1)[1]
           + f"\n## Candidate-set statistics\n\n- NONE crowns: {len(none)}; median epoch1 count {med_n}; median area "
           f"{med_a:.2f} m2.\n- P3 candidate set (LOSS, target -40 %, within 1 pp in v4 and v4T): {len(cand)} crowns; "
           f"median area {med_a3:.2f} m2.\n\n## Chosen\n\n| figure | treeID | class | epoch1 count (key_v4) | area m2 | "
           f"true change % v4 | true change % v4T |\n|---|---|---|---|---|---|---|\n" + "\n".join(rows)
           + f"\n\nP5 block (EPSG:32736): x {ex['P5_block'][0]:.0f} to {ex['P5_block'][2]:.0f}, "
           f"y {ex['P5_block'][1]:.0f} to {ex['P5_block'][3]:.0f}.\n")
    with open(OUT / "EXAMPLE_RULES.md", "x", encoding="utf-8") as f:
        f.write(doc)
    with open(OUT / "examples.json", "x", encoding="utf-8") as f:
        json.dump(dict(ex, chosen_at=T), f, indent=1)
    print(doc)


if __name__ == "__main__":
    main()
