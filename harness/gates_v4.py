"""Gates X1 and X2 for benchmark version 4 (DEV only).
X1  true_class of key_v4/truth.csv identical to key_v3/truth.csv in every row.
X2  harness P95 (method.crown_p95 on loader output) on DEV v4 within 0.02 m of the v3 harness P95 for >= 99 % of crowns
    with a defined P95 (defined in both versions), per variant and epoch; the count outside is reported, and crowns
    defined in only one version are counted separately.
Run:  run_py.bat -B harness/gates_v4.py   -> results/gates_v4.json"""
import json

import numpy as np
import pandas as pd

import loader as L
from method import crown_p95

TOL = 0.02


def main():
    res = {}
    t3 = pd.read_csv(L.KEY_V3 / "truth.csv"); t4 = pd.read_csv(L.KEY_V4 / "truth.csv")
    k = ["window_id", "variant", "crown_id"]
    m = t3[k + ["true_class"]].merge(t4[k + ["true_class"]], on=k, how="outer", suffixes=("_v3", "_v4"))
    res["X1"] = {"rows_v3": int(len(t3)), "rows_v4": int(len(t4)),
                 "mismatches": int((m.true_class_v3 != m.true_class_v4).sum())}
    res["X1"]["pass"] = res["X1"]["rows_v3"] == res["X1"]["rows_v4"] == len(m) and res["X1"]["mismatches"] == 0
    wid = L.dev_window("v4")
    x2 = {}
    for v in ("DENSITY", "DENSITY_LINE"):
        p3 = L.load_pair(wid, v, "v3"); p4 = L.load_pair(wid, v, "v4")
        ids = p3["crowns"]["treeID"].to_numpy()
        for ep in ("epoch1", "epoch2"):
            a = crown_p95(p3[ep], ids)["P95"]; b = crown_p95(p4[ep], ids)["P95"]
            both = a.notna() & b.notna()
            d = (b[both] - a[both]).abs()
            outside = int((d > TOL + 1e-9).sum())
            x2[f"{v}/{ep}"] = {"defined_both": int(both.sum()), "within_0.02": int(both.sum()) - outside, "outside": outside,
                               "share_within": float(1 - outside / both.sum()), "max_abs_diff": float(d.max()),
                               "median_abs_diff": float(d.median()),
                               "defined_v3_only": int((a.notna() & b.isna()).sum()), "defined_v4_only": int((a.isna() & b.notna()).sum()),
                               "pass": bool(1 - outside / both.sum() >= 0.99)}
            print(v, ep, x2[f"{v}/{ep}"], flush=True)
        del p3, p4
    res["X2"] = {"by_pair": x2, "pass": all(x["pass"] for x in x2.values())}
    print("X1", res["X1"]); print("X2 pass", res["X2"]["pass"])
    json.dump(res, open(L.ROOT / "results" / "gates_v4.json", "w"), indent=1)


if __name__ == "__main__":
    main()
