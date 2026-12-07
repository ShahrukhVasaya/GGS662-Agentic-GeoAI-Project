"""Block 4b Part B: robustness check on v4T (final/ROBUSTNESS_PLAN.md). DEV only.
Test 1 (main, "transfer"): for each dev_fold k, fit on the other three folds of v4, predict the v4T pair, score the
       v4T truth of fold k. Mean of the 4 fold scores.
Test 2 (secondary, "refit"): 4-fold CV by dev_fold entirely within v4T (scorer.evaluate).
Methods: B1, B2, B2+, B3, PRIMARY, SECONDARY; both variants; primary score = mean of the three class recalls.
Nothing is tuned: the frozen files and harness baselines are used as they are.
Run:  harness\\run_py.bat -B harness\\robustness_v4T.py all          (driver: one child process per method)
      harness\\run_py.bat -B harness\\robustness_v4T.py one KEY
Child output: logs/block4b/robustness_parts/KEY.{csv,oof.csv,json}. Driver output (exclusive create):
results/robustness_v4T_table.csv (method, variant, test, subset, metric, group, class, hits, n, value),
results/robustness_v4T_predictions.csv (method, variant, test, subset, treeID, dev_fold, true_class, true_change_pct,
pred), logs/block4b/robustness_summary.json (fold means and the pre-declared reading)."""
import json
import subprocess
import sys
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
ROOT = HARNESS.parent
PARTS = ROOT / "logs" / "block4b" / "robustness_parts"
KEYS = ["B1", "B2", "B2+", "B3", "PRIMARY", "SECONDARY"]
VARIANTS = ("DENSITY", "DENSITY_LINE")
CLASSES = ("NONE", "LOSS", "GROWTH")
TRUTH_COLS = ["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]


def transfer(S, M, fit_pair, fit_truth, tgt_pair, tgt_truth, subset=None):
    """Fit on v4 folds != k, predict v4T, score v4T fold k (mirrors scorer.cross_validate)."""
    import numpy as np
    import pandas as pd
    ft = fit_truth[TRUTH_COLS].copy(); tt = tgt_truth[TRUTH_COLS].copy()
    ids_all = tgt_pair["crowns"]["treeID"].astype(int).to_numpy()
    if set(tt["treeID"]) != set(ids_all) or set(ft["treeID"]) != set(ids_all):
        raise ValueError("truth crowns differ from pair crowns")
    fold_scores, oof, params = [], [], []
    for k in S.FOLDS:
        train = ft[ft["dev_fold"] != k].reset_index(drop=True)
        test = tt[tt["dev_fold"] == k]
        m = M()
        m.fit([fit_pair], train.copy())
        pred = S._check_pred(m.predict(tgt_pair), ids_all)
        if subset is not None:
            test = test[test["treeID"].isin(subset)]
        yp = pred.loc[test["treeID"]].to_numpy()
        fold_scores.append(S.primary(test["true_class"].to_numpy(), yp))
        oof.append(pd.DataFrame({"treeID": test["treeID"].to_numpy(), "dev_fold": k,
                                 "true_class": test["true_class"].to_numpy(),
                                 "true_change_pct": test["true_change_pct"].to_numpy(), "pred": yp}))
        params.append({a: getattr(m, a) for a in ("loss_thr", "growth_thr", "train_score") if hasattr(m, a)})
    return {"fold_scores": fold_scores, "mean": float(np.mean(fold_scores)),
            "oof": pd.concat(oof, ignore_index=True), "fold_params": params}


def confusion_rows(oof):
    rows = []
    for t in CLASSES:
        for p in CLASSES:
            rows.append(dict(metric="confusion", group=f"true {t}", **{"class": f"pred {p}"}, hits=float("nan"),
                             n=int(((oof["true_class"] == t) & (oof["pred"] == p)).sum()), value=float("nan")))
    return rows


def one(key):
    import numpy as np
    import pandas as pd
    sys.path.insert(0, str(HARNESS))
    import rescore_dev_final as R
    M, prov = R.make(key)                    # frozen / run methods imported before the harness scorer, as in Block 4a
    import loader as L
    import locked_lib_v2 as K
    import loader_v4T as T
    import scorer as S
    name = R.LABEL.get(key, key)
    dev = L.dev_window("v4")
    p4 = {v: K._load_pair_any(dev, v) for v in VARIANTS}           # all four pairs kept alive (id(pair) caches)
    pT = {v: T.load_pair_v4T(v) for v in VARIANTS}
    rows, oofs, summ = [], [], {"key": key, "method": name, "provenance": prov}
    for v in VARIANTS:
        t4 = K._load_truth_any(dev, v)[TRUTH_COLS]
        tT = T.load_truth_v4T(v)[TRUTH_COLS]
        info = S.crown_info(pT[v])
        covered = set(info.index[info["covered"]])
        res = {("transfer", "all"): transfer(S, M, p4[v], t4, pT[v], tT),
               ("transfer", "covered"): transfer(S, M, p4[v], t4, pT[v], tT, subset=covered)}
        ev = S.evaluate(M, pT[v], tT, info)
        res[("refit", "all")] = ev["cv"]; res[("refit", "covered")] = ev["cv_covered"]
        for (test, sub), cv in res.items():
            base = dict(method=name, variant=v, test=test, subset=sub)
            for k, f in zip(S.FOLDS, cv["fold_scores"]):
                rows.append(dict(base, metric="primary_fold", group=f"fold{k}", **{"class": "mean3"}, hits=np.nan,
                                 n=int((cv["oof"]["dev_fold"] == k).sum()), value=f))
            rows.append(dict(base, metric="primary_cv_mean", group="mean_of_4_folds", **{"class": "mean3"}, hits=np.nan,
                             n=int(len(cv["oof"])), value=float(np.mean(cv["fold_scores"]))))
            for r in S.breakdown_rows(cv["oof"], info).to_dict("records") + confusion_rows(cv["oof"]):
                rows.append(dict(base, **r))
            o = cv["oof"].copy()
            for c, val in (("subset", sub), ("test", test), ("variant", v), ("method", name)):
                o.insert(0, c, val)
            oofs.append(o)
            summ[f"{v}/{test}/{sub}/mean"] = float(np.mean(cv["fold_scores"]))
            summ[f"{v}/{test}/{sub}/folds"] = [float(x) for x in cv["fold_scores"]]
        print(f"{name:38s} {v:13s} transfer {summ[f'{v}/transfer/all/mean']:.6f}  refit {summ[f'{v}/refit/all/mean']:.6f}",
              flush=True)
    PARTS.mkdir(parents=True, exist_ok=True)
    fn = key.replace("+", "plus")
    for suf in (".csv", ".oof.csv", ".json"):
        if (PARTS / f"{fn}{suf}").exists():
            raise SystemExit(f"{fn}{suf} exists; refusing to overwrite")
    pd.DataFrame(rows).to_csv(PARTS / f"{fn}.csv", index=False)
    pd.concat(oofs, ignore_index=True).to_csv(PARTS / f"{fn}.oof.csv", index=False)
    json.dump(summ, open(PARTS / f"{fn}.json", "w"), indent=1)


def driver():
    import pandas as pd
    outs = [ROOT / "results" / "robustness_v4T_table.csv", ROOT / "results" / "robustness_v4T_predictions.csv",
            ROOT / "logs" / "block4b" / "robustness_summary.json"]
    for p in outs:
        if p.exists():
            raise SystemExit(f"{p} exists; refusing to overwrite")
    summ = {}
    for key in KEYS:
        r = subprocess.run([sys.executable, "-B", str(Path(__file__)), "one", key], cwd=str(HARNESS))
        if r.returncode != 0:
            raise SystemExit(f"{key} failed (exit {r.returncode})")
        summ[key] = json.load(open(PARTS / f"{key.replace('+', 'plus')}.json"))
    cols = ["method", "variant", "test", "subset", "metric", "group", "class", "hits", "n", "value"]
    tab = pd.concat([pd.read_csv(PARTS / f"{k.replace('+', 'plus')}.csv") for k in KEYS], ignore_index=True)[cols]
    pred = pd.concat([pd.read_csv(PARTS / f"{k.replace('+', 'plus')}.oof.csv") for k in KEYS], ignore_index=True)
    d = summ["PRIMARY"]["DENSITY/transfer/all/mean"] - summ["B2+"]["DENSITY/transfer/all/mean"]
    reading = ("advantage holds" if d >= 0.02 else "advantage does not hold" if d < 0 else "inconclusive")
    out = {"scores": summ, "reading_rule": "DENSITY, Test 1 (transfer), all crowns: PRIMARY - B2+ >= +0.02 holds; < 0 does not hold; else inconclusive",
           "PRIMARY_DENSITY_transfer": summ["PRIMARY"]["DENSITY/transfer/all/mean"],
           "B2plus_DENSITY_transfer": summ["B2+"]["DENSITY/transfer/all/mean"],
           "difference": d, "reading": reading}
    with open(outs[0], "x", newline="") as f:
        tab.to_csv(f, index=False)
    with open(outs[1], "x", newline="") as f:
        pred.to_csv(f, index=False)
    with open(outs[2], "x") as f:
        json.dump(out, f, indent=1)
    print(f"PRIMARY {out['PRIMARY_DENSITY_transfer']:.6f}  B2+ {out['B2plus_DENSITY_transfer']:.6f}  difference {d:+.6f}  -> {reading}")


if __name__ == "__main__":
    if sys.argv[1] == "one":
        one(sys.argv[2])
    else:
        driver()
