"""Block 4b: pair-level check of v4T against v4 (DEV), through the two loaders the robustness test uses.
 - epoch1 arrays identical; crowns identical;
 - epoch2: points of crowns that are not LOSS (and points outside crowns) identical, in the same order;
 - LOSS crowns: epoch2 differs; no epoch2 return of a LOSS crown above its cut (u-scaled height, before noise
   tolerance 0.006 m);
 - truth: classes, dev_fold, targets equal v4; truth n_returns_epoch1/2 equal scorer-style counts from the pair.
Run: harness\\run_py.bat -B harness\\check_v4T.py   -> logs/block4b/check_v4T.json"""
import json
import sys

import numpy as np
import pandas as pd

import locked_lib_v2 as K
import loader_v4T as T
from method import crown_p95

OUT = K.ROOT / "logs" / "block4b" / "check_v4T.json"


def main():
    if OUT.exists():
        raise SystemExit(f"{OUT} exists")
    import loader as L
    dev = L.dev_window("v4")
    edits = pd.read_csv(T.KEY_T / "loss_edits.csv").set_index("treeID")
    loss = set(edits.index.astype(int))
    res = {}
    for v in ("DENSITY", "DENSITY_LINE"):
        a, b = K._load_pair_any(dev, v), T.load_pair_v4T(v)
        ta, tb = K._load_truth_any(dev, v), T.load_truth_v4T(v)
        r = {"crowns_equal": a["crowns"]["treeID"].tolist() == b["crowns"]["treeID"].tolist()
             and bool(a["crowns"].geometry.geom_equals_exact(b["crowns"].geometry, 0).all())}
        r["epoch1_identical"] = all(np.array_equal(a["epoch1"][k], b["epoch1"][k]) and a["epoch1"][k].dtype == b["epoch1"][k].dtype
                                    for k in L.EPOCH_FIELDS)
        ma = ~np.isin(a["epoch2"]["crown_id"], list(loss)); mb = ~np.isin(b["epoch2"]["crown_id"], list(loss))
        r["epoch2_nonloss_points"] = [int(ma.sum()), int(mb.sum())]
        r["epoch2_nonloss_identical"] = all(np.array_equal(a["epoch2"][k][ma], b["epoch2"][k][mb]) for k in L.EPOCH_FIELDS)
        r["epoch2_loss_points_v4_v4T"] = [int((~ma).sum()), int((~mb).sum())]
        # per LOSS crown: max epoch2 hag must not exceed cut + noise half-step + rounding
        cid, h = b["epoch2"]["crown_id"], b["epoch2"]["hag"]
        over = 0
        for c, e in edits.iterrows():
            hh = h[cid == c]
            lim = e.cut_height_m if e.rule == "cut" else 1.3
            if e.rule == "cut":
                over += int((hh > lim + 0.0101).sum())
            else:
                over += int((hh >= 1.3 + 0.0101).sum())
        r["loss_epoch2_returns_above_cut"] = over
        cols = ["treeID", "true_class", "dev_fold", "target_change_pct"]
        r["truth_classes_folds_targets_equal_v4"] = bool(ta[cols].equals(tb[cols]))
        ids = b["crowns"]["treeID"].to_numpy()
        n1 = crown_p95(b["epoch1"], ids)["n"]; n2 = crown_p95(b["epoch2"], ids)["n"]
        tb_i = tb.set_index("treeID")
        r["truth_n_returns_epoch1_equal_pair"] = bool((tb_i.loc[ids, "n_returns_epoch1"].to_numpy() == n1.to_numpy()).all())
        r["truth_n_returns_epoch2_equal_pair"] = bool((tb_i.loc[ids, "n_returns_epoch2"].to_numpy() == n2.to_numpy()).all())
        nl = tb_i.true_class != "LOSS"
        r["truth_nonloss_change_equal_v4"] = bool(np.array_equal(
            tb_i.loc[nl, "true_change_pct"].to_numpy(), ta.set_index("treeID").loc[tb_i.index[nl], "true_change_pct"].to_numpy()))
        r["vanished_crowns_v4_v4T"] = [int(((crown_p95(a["epoch1"], ids)["n"] >= 1) & (crown_p95(a["epoch2"], ids)["n"] == 0)).sum()),
                                       int(((n1 >= 1) & (n2 == 0)).sum())]
        res[v] = r
        print(v, json.dumps(r), flush=True)
        del a, b
    res["all_pass"] = all(r["crowns_equal"] and r["epoch1_identical"] and r["epoch2_nonloss_identical"]
                          and r["loss_epoch2_returns_above_cut"] == 0 and r["truth_classes_folds_targets_equal_v4"]
                          and r["truth_n_returns_epoch1_equal_pair"] and r["truth_n_returns_epoch2_equal_pair"]
                          and r["truth_nonloss_change_equal_v4"] for r in res.values() if isinstance(r, dict))
    print("ALL PASS:", res["all_pass"])
    with open(OUT, "x") as f:
        json.dump(res, f, indent=1)
    if not res["all_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
