"""Block 4a step 1: score B2+ on DEV version 4, both variants, with every breakdown the scorer gives.
Run:  run_py.bat -B harness/run_b2plus.py
Writes results/b2plus_dev_v4.csv (same long format as baselines_dev_v4.csv), results/b2plus_dev_v4.json,
results/oof_predictions_b2plus_dev_v4.csv. Also checks that the B2+ fold thresholds equal the B2 fold thresholds."""
import json

import numpy as np
import pandas as pd

import loader as L
import scorer as S
from b2plus import B2Plus, vanished

VERSION = "v4"
OUT = L.ROOT / "results"
TRUTH_COLS = ["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]


def main():
    wid = L.dev_window(VERSION)
    b2 = json.load(open(OUT / "baselines_dev_v4.json"))
    rows, summ, oofs = [], {}, []
    for v in ("DENSITY", "DENSITY_LINE"):
        p = L.load_pair(wid, v, VERSION)
        t = L.load_truth(wid, v, VERSION)[TRUTH_COLS]
        info = S.crown_info(p)
        ev = S.evaluate(B2Plus, p, t, info)
        for sub, cv, br in (("all", ev["cv"], ev["breakdown"]), ("covered", ev["cv_covered"], ev["breakdown_covered"])):
            for k, f in zip(S.FOLDS, cv["fold_scores"]):
                rows.append(dict(method="B2+", variant=v, subset=sub, metric="primary_fold", group=f"fold{k}",
                                 **{"class": "mean3"}, hits=np.nan, n=int((cv["oof"]["dev_fold"] == k).sum()), value=f))
            rows.append(dict(method="B2+", variant=v, subset=sub, metric="primary_cv_mean", group="mean_of_4_folds",
                             **{"class": "mean3"}, hits=np.nan, n=int(len(cv["oof"])), value=cv["mean"]))
            b = br.copy(); b.insert(0, "subset", sub); b.insert(0, "variant", v); b.insert(0, "method", "B2+")
            rows.extend(b.to_dict("records"))
            o = cv["oof"].copy(); o.insert(0, "subset", sub); o.insert(0, "variant", v); o.insert(0, "method", "B2+")
            oofs.append(o)
        rows.append(dict(method="B2+", variant=v, subset="all", metric="coverage", group="epoch1>=1 return>=1.3m",
                         **{"class": "-"}, hits=ev["n_covered"], n=ev["n_crowns"], value=ev["coverage"]))
        vn = vanished(p)
        tt = t.set_index("treeID").loc[vn.index]
        rule = {"n_rule_crowns": int(vn.sum()),
                "rule_crowns_by_true_class": tt.loc[vn.to_numpy(), "true_class"].value_counts().to_dict()}
        thr_b2 = [(d["loss_thr"], d["growth_thr"]) for d in b2[f"B2/{v}"]["fold_params"]]
        thr_p = [(d["loss_thr"], d["growth_thr"]) for d in ev["cv"]["fold_params"]]
        summ[f"B2+/{v}"] = {"mean": ev["cv"]["mean"], "folds": ev["cv"]["fold_scores"],
                            "covered_mean": ev["cv_covered"]["mean"], "covered_folds": ev["cv_covered"]["fold_scores"],
                            "coverage": ev["coverage"], "n_covered": ev["n_covered"], "n_crowns": ev["n_crowns"],
                            "fold_params": ev["cv"]["fold_params"], "fold_params_covered": ev["cv_covered"]["fold_params"],
                            "rule": rule, "thresholds_equal_B2": thr_b2 == thr_p}
        print(f"B2+ {v:13s} primary {ev['cv']['mean']:.4f} folds {np.round(ev['cv']['fold_scores'], 4)} | covered "
              f"{ev['cv_covered']['mean']:.4f} | rule {rule} | thresholds equal B2: {thr_b2 == thr_p}")
        del p
    df = pd.DataFrame(rows)[["method", "variant", "subset", "metric", "group", "class", "hits", "n", "value"]]
    df.to_csv(OUT / "b2plus_dev_v4.csv", index=False)
    pd.concat(oofs, ignore_index=True).to_csv(OUT / "oof_predictions_b2plus_dev_v4.csv", index=False)
    json.dump(summ, open(OUT / "b2plus_dev_v4.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
