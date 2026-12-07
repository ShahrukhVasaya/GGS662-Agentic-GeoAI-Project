"""Block 6 Part A: score the post hoc baselines B2F+ and B5+ (exploratory; final/POSTHOC_BASELINE_PLAN.md), plus B2+
as the reproduction check. DEV only.
  cv:       4-fold CV by dev_fold on DEV v4 (scorer.evaluate), both variants;
  transfer: v4T Test 1, fit on v4 folds != k, predict v4T, score fold k (robustness_v4T.transfer), both variants.
Data: v4 through locked_lib_v2._load_pair_any / _load_truth_any (DEV; key files read as DEV lines), v4T through
loader_v4T. One child process per method.
Run:  harness\\run_py.bat -B harness\\posthoc_score.py all
Child output: logs/block6/posthoc_parts/KEY.{csv,oof.csv,json}.
Decision rule (Block 6 brief): B2+ must reproduce results/dev_final_table.csv (cv) and results/robustness_v4T_table.csv
(transfer) exactly, every row; otherwise nothing is written to results/ and the driver exits 1.
Driver output (exclusive create): results/posthoc_baselines_table.csv, results/posthoc_predictions.csv,
logs/block6/posthoc_summary.json."""
import json
import subprocess
import sys
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
ROOT = HARNESS.parent
PARTS = ROOT / "logs" / "block6" / "posthoc_parts"
KEYS = ["B2+", "B2F+", "B5+"]
VARIANTS = ("DENSITY", "DENSITY_LINE")
TRUTH_COLS = ["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]


def make(key):
    if key == "B2+":
        from b2plus import B2Plus
        return B2Plus
    if key == "B2F+":
        from b2fplus import B2FPlus
        return B2FPlus
    from b5plus import B5Plus
    return B5Plus


def one(key):
    import numpy as np
    import pandas as pd
    sys.path.insert(0, str(HARNESS))
    M = make(key)
    import loader as L
    import locked_lib_v2 as K
    import loader_v4T as T
    import scorer as S
    from robustness_v4T import transfer, confusion_rows
    dev = L.dev_window("v4")
    p4 = {v: K._load_pair_any(dev, v) for v in VARIANTS}           # all pairs kept alive (id(pair) caches)
    pT = {v: T.load_pair_v4T(v) for v in VARIANTS}
    rows, oofs, summ = [], [], {"key": key}
    for v in VARIANTS:
        t4 = K._load_truth_any(dev, v)[TRUTH_COLS]
        tT = T.load_truth_v4T(v)[TRUTH_COLS]
        info4, infoT = S.crown_info(p4[v]), S.crown_info(pT[v])
        ev = S.evaluate(M, p4[v], t4, info4)
        covT = set(infoT.index[infoT["covered"]])
        res = {("cv", "all"): (ev["cv"], info4), ("cv", "covered"): (ev["cv_covered"], info4),
               ("transfer", "all"): (transfer(S, M, p4[v], t4, pT[v], tT), infoT),
               ("transfer", "covered"): (transfer(S, M, p4[v], t4, pT[v], tT, subset=covT), infoT)}
        for (test, sub), (cv, info) in res.items():
            base = dict(method=key, variant=v, test=test, subset=sub)
            for k, f in zip(S.FOLDS, cv["fold_scores"]):
                rows.append(dict(base, metric="primary_fold", group=f"fold{k}", **{"class": "mean3"}, hits=np.nan,
                                 n=int((cv["oof"]["dev_fold"] == k).sum()), value=f))
            rows.append(dict(base, metric="primary_cv_mean", group="mean_of_4_folds", **{"class": "mean3"}, hits=np.nan,
                             n=int(len(cv["oof"])), value=float(np.mean(cv["fold_scores"]))))
            for r in S.breakdown_rows(cv["oof"], info).to_dict("records") + confusion_rows(cv["oof"]):
                rows.append(dict(base, **r))
            o = cv["oof"].copy()
            for c, val in (("subset", sub), ("test", test), ("variant", v), ("method", key)):
                o.insert(0, c, val)
            oofs.append(o)
            summ[f"{v}/{test}/{sub}/mean"] = float(np.mean(cv["fold_scores"]))
            summ[f"{v}/{test}/{sub}/folds"] = [float(x) for x in cv["fold_scores"]]
            summ[f"{v}/{test}/{sub}/fold_params"] = cv["fold_params"]
        print(f"{key:6s} {v:13s} cv {summ[f'{v}/cv/all/mean']:.6f}  transfer {summ[f'{v}/transfer/all/mean']:.6f}", flush=True)
    PARTS.mkdir(parents=True, exist_ok=True)
    fn = key.replace("+", "plus")
    for suf in (".csv", ".oof.csv", ".json"):
        if (PARTS / f"{fn}{suf}").exists():
            raise SystemExit(f"{fn}{suf} exists")
    pd.DataFrame(rows).to_csv(PARTS / f"{fn}.csv", index=False)
    pd.concat(oofs, ignore_index=True).to_csv(PARTS / f"{fn}.oof.csv", index=False)
    json.dump(summ, open(PARTS / f"{fn}.json", "w"), indent=1, default=float)


def reproduce_b2plus(tab):
    """Every B2+ cv row against dev_final_table.csv and every transfer row against robustness_v4T_table.csv."""
    import numpy as np
    import pandas as pd
    key = ["variant", "subset", "metric", "group", "class"]
    b = tab[tab.method == "B2+"]
    out = {}
    for test, ref_file, extra in (("cv", "dev_final_table.csv", {}), ("transfer", "robustness_v4T_table.csv", {"test": "transfer"})):
        ref = pd.read_csv(ROOT / "results" / ref_file)
        ref = ref[ref.method == "B2+"]
        for k_, v_ in extra.items():
            ref = ref[ref[k_] == v_]
        mine = b[(b.test == test) & (b.metric != "confusion")]
        if test == "cv":
            mine = mine[mine.metric != "coverage"]
            ref = ref[ref.metric != "coverage"]
        else:
            ref = ref[ref.metric != "confusion"]
        m = mine.merge(ref, on=key, how="outer", suffixes=("_new", "_ref"), indicator=True)
        both = m[m._merge == "both"]
        same = (both.value_new == both.value_ref) | (both.value_new.isna() & both.value_ref.isna())
        out[test] = {"rows_new": int(len(mine)), "rows_ref": int(len(ref)), "unmatched": int((m._merge != "both").sum()),
                     "values_not_identical": int((~same).sum())}
    dens = float(b[(b.test == "cv") & (b.variant == "DENSITY") & (b.subset == "all") & (b.metric == "primary_cv_mean")].value.iloc[0])
    ok = all(o["unmatched"] == 0 and o["values_not_identical"] == 0 for o in out.values())
    return ok, dens, out


def driver():
    import pandas as pd
    outs = [ROOT / "results" / "posthoc_baselines_table.csv", ROOT / "results" / "posthoc_predictions.csv",
            ROOT / "logs" / "block6" / "posthoc_summary.json"]
    for p in outs:
        if p.exists():
            raise SystemExit(f"{p} exists")
    summ = {}
    for key in KEYS:
        r = subprocess.run([sys.executable, "-B", str(Path(__file__)), "one", key], cwd=str(HARNESS))
        if r.returncode != 0:
            raise SystemExit(f"{key} failed (exit {r.returncode})")
        summ[key] = json.load(open(PARTS / f"{key.replace('+', 'plus')}.json"))
    cols = ["method", "variant", "test", "subset", "metric", "group", "class", "hits", "n", "value"]
    tab = pd.concat([pd.read_csv(PARTS / f"{k.replace('+', 'plus')}.csv") for k in KEYS], ignore_index=True)[cols]
    ok, dens, rep = reproduce_b2plus(tab)
    print(f"B2+ DEV DENSITY cv mean {dens!r}; reproduction {rep}; exact: {ok}")
    with open(outs[2], "x") as f:
        json.dump({"b2plus_reproduces_exactly": ok, "b2plus_dev_density_cv_mean": dens, "b2plus_reproduction": rep,
                   "scores": summ}, f, indent=1, default=float)
    if not ok:
        raise SystemExit("DECISION RULE: B2+ does not reproduce exactly; nothing written to results/. Stop.")
    pred = pd.concat([pd.read_csv(PARTS / f"{k.replace('+', 'plus')}.oof.csv") for k in KEYS], ignore_index=True)
    with open(outs[0], "x", newline="") as f:
        tab.to_csv(f, index=False)
    with open(outs[1], "x", newline="") as f:
        pred.to_csv(f, index=False)
    print("written", outs[0].name, outs[1].name)


if __name__ == "__main__":
    if sys.argv[1] == "one":
        one(sys.argv[2])
    else:
        driver()
