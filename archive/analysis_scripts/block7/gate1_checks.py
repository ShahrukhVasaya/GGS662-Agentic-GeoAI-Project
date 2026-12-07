"""Block 7 Gate 1: decision-rule checks from saved files only (no scoring, no fitting).
  LOCKED DENSITY (all crowns) primary: B2+ 0.8876, PRIMARY 0.9392, SECONDARY 0.9396  <- results/locked_v4_table.csv,
      and recomputed from results/locked_v4_predictions.csv (mean of the 3 class recalls).
  DEV DENSITY (4-fold CV mean): B2+ 0.8899, B5+ 0.8999  <- recomputed from results/posthoc_predictions.csv
      (method, variant DENSITY, test cv, subset all: per-fold mean of 3 recalls, then mean of the 4 folds).
  F1 counts, LOCKED DENSITY all, true NONE called GROWTH / LOSS: B2+ 137/6, PRIMARY 88/27, SECONDARY 28/6
      <- results/figs_final/confusion_matrices.csv.
Writes logs/block7/gate1_checks.json; exits 1 if any check fails.
Run: harness\\run_py.bat -B logs\\block7\\gate1_checks.py"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUT = ROOT / "logs" / "block7" / "gate1_checks.json"
P, S = "method_frozen (PRIMARY)", "method_secondary_frozen (SECONDARY)"
CL = ("NONE", "LOSS", "GROWTH")


def prim(t, p):
    t = np.asarray(t); p = np.asarray(p)
    return float(np.mean([np.mean(p[t == c] == c) for c in CL]))


def main():
    if OUT.exists():
        raise SystemExit("exists")
    res = []
    lt = pd.read_csv(RES / "locked_v4_table.csv"); lp = pd.read_csv(RES / "locked_v4_predictions.csv")
    for m, exp in (("B2+", 0.8876), (P, 0.9392), (S, 0.9396)):
        v = float(lt[(lt.method == m) & (lt.variant == "DENSITY") & (lt.subset == "all") & (lt.metric == "primary")].value.iloc[0])
        d = lp[(lp.method == m) & (lp.variant == "DENSITY")]
        r = prim(d.true_class, d.predicted_class)
        res.append(dict(check=f"LOCKED DENSITY {m}", expected=exp, table=v, recomputed_from_predictions=r,
                        ok=round(v, 4) == exp and round(r, 4) == exp and abs(v - r) < 1e-12))
    pp = pd.read_csv(RES / "posthoc_predictions.csv")
    for m, exp in (("B2+", 0.8899), ("B5+", 0.8999)):
        d = pp[(pp.method == m) & (pp.variant == "DENSITY") & (pp.test == "cv") & (pp.subset == "all")]
        folds = [prim(g.true_class, g.pred) for _, g in d.groupby("dev_fold")]
        v = float(np.mean(folds))
        res.append(dict(check=f"DEV DENSITY {m} (posthoc_predictions.csv)", expected=exp, recomputed=v, folds=folds,
                        n_crowns=int(len(d)), ok=round(v, 4) == exp and len(folds) == 4))
    cm = pd.read_csv(RES / "figs_final" / "confusion_matrices.csv")
    for m, g_exp, l_exp in (("B2+", 137, 6), ("PRIMARY", 88, 27), ("SECONDARY", 28, 6)):
        s = cm[(cm.case == "LOCKED DENSITY all") & (cm.method == m) & (cm.true_class == "NONE")].set_index("predicted_class")["n"]
        res.append(dict(check=f"F1 {m} true NONE -> GROWTH / LOSS", expected=[g_exp, l_exp],
                        found=[int(s["GROWTH"]), int(s["LOSS"])], ok=int(s["GROWTH"]) == g_exp and int(s["LOSS"]) == l_exp))
    ok = all(r["ok"] for r in res)
    with open(OUT, "x") as f:
        json.dump({"all_ok": ok, "checks": res}, f, indent=1)
    for r in res:
        print(("OK  " if r["ok"] else "FAIL"), json.dumps(r))
    print("ALL OK:", ok)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
