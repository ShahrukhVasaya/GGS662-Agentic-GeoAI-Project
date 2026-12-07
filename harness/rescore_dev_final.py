"""Block 4a step 4: re-score every method on DEV version 4 in the harness (same 4-fold CV by dev_fold).
Run:  run_py.bat -B harness/rescore_dev_final.py all        (driver: one child process per method, then merge)
      run_py.bat -B harness/rescore_dev_final.py one KEY    (child: score one method on both variants)
Methods: B0 B1 B2 B2+ B3 B4 (harness), W1 W2 W3 (run winners, imported read-only from the archived runs/runN/methods,
with -B so no bytecode is written there), PRIMARY (final/method_frozen.py), SECONDARY (final/method_secondary_frozen.py).
Each method runs in its own process: the run methods cache per-pair tables by id(pair) and share module names
(idea_04, common). Both pairs stay alive for the whole child process so no id(pair) is reused.
Child output: logs/block4a/rescore_parts/KEY.{json,csv,oof.csv}.
Driver output: results/dev_final_table.csv (long format: method, variant, subset, metric, group, class, hits, n, value),
results/dev_final_summary.json, results/oof_predictions_dev_final.csv, and the reproduction check; it exits non-zero
and writes no table if a run winner does not reproduce its archived score."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
ROOT = HARNESS.parent
FINAL = ROOT / "final"
PARTS = ROOT / "logs" / "block4a" / "rescore_parts"
KEYS = ["B0", "B1", "B2", "B2+", "B3", "B4", "W1", "W2", "W3", "PRIMARY", "SECONDARY"]
LABEL = {"W1": "run1 idea_08", "W2": "run2 idea_04", "W3": "run3 idea_08",
         "PRIMARY": "method_frozen (PRIMARY)", "SECONDARY": "method_secondary_frozen (SECONDARY)"}
TRUTH_COLS = ["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]
VERSION = "v4"

# Archived scores the re-score must reproduce (4 decimals as archived; 6 where the sceptic's results.json has them).
# Sources: runs/runN/BEST.md and ideas.csv (DENSITY mean and folds), runs/run1|2/sceptic/results.json c/mean,
# runs/run2|3/BEST.md (DENSITY_LINE covered crowns).
ARCHIVED = {
    "W1": {"DENSITY/all/mean": (0.940193, 6), "DENSITY/all/folds": ([0.9373, 0.9555, 0.9407, 0.9273], 4)},
    "W2": {"DENSITY/all/mean": (0.952251, 6), "DENSITY/all/folds": ([0.9549, 0.9693, 0.9279, 0.9569], 4),
           "DENSITY_LINE/covered/mean": (0.9353, 4)},
    "W3": {"DENSITY/all/mean": (0.9483, 4), "DENSITY/all/folds": ([0.9495, 0.9674, 0.9357, 0.9408], 4),
           "DENSITY_LINE/covered/mean": (0.9321, 4),
           "DENSITY_LINE/covered/folds": ([0.9278, 0.9314, 0.9256, 0.9435], 4)},
}


def load_file(name, path, extra_path):
    sys.path.insert(0, str(extra_path))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def make(key):
    """Returns (method class, provenance dict). Frozen and run methods are imported BEFORE the harness scorer."""
    if key == "PRIMARY":
        m = load_file("method_frozen", FINAL / "method_frozen.py", FINAL / "primary_imports")
        return m.Idea04, {"file": "final/method_frozen.py"}
    if key == "SECONDARY":
        m = load_file("method_secondary_frozen", FINAL / "method_secondary_frozen.py", FINAL / "secondary_imports")
        return m.Idea, {"file": "final/method_secondary_frozen.py"}
    if key == "W1":
        sys.path.insert(0, str(ROOT / "runs" / "run1"))
        from methods.idea_08 import Idea08
        return Idea08, {"file": "runs/run1/methods/idea_08.py"}
    if key == "W2":
        m = load_file("idea_04", ROOT / "runs/run2/methods/idea_04.py", ROOT / "runs/run2/methods")
        return m.Idea04, {"file": "runs/run2/methods/idea_04.py"}
    if key == "W3":
        m = load_file("idea_08", ROOT / "runs/run3/methods/idea_08.py", ROOT / "runs/run3/methods")
        return m.Idea, {"file": "runs/run3/methods/idea_08.py"}
    if key == "B2+":
        from b2plus import B2Plus
        return B2Plus, {"file": "harness/b2plus.py"}
    from baselines import METHODS_V3
    return METHODS_V3[key], {"file": "harness/baselines.py"}


def one(key):
    import numpy as np
    import pandas as pd
    M, prov = make(key)
    import loader as L
    import scorer as S
    prov["modules"] = {n: getattr(sys.modules.get(n), "__file__", None)
                       for n in ("method", "baselines", "common", "idea_04", "idea_03", "idea_02", "scorer")
                       if n in sys.modules}
    prov["modules"] = {k: str(Path(v).resolve().relative_to(ROOT)) if v and str(Path(v).resolve()).startswith(str(ROOT)) else v
                       for k, v in prov["modules"].items()}
    wid = L.dev_window(VERSION)
    pairs = {v: L.load_pair(wid, v, VERSION) for v in ("DENSITY", "DENSITY_LINE")}   # both kept alive
    name = LABEL.get(key, key)
    rows, oofs, summ = [], [], {"key": key, "method": name, "provenance": prov}
    for v, p in pairs.items():
        t = L.load_truth(wid, v, VERSION)[TRUTH_COLS]
        info = S.crown_info(p)
        ev = S.evaluate(M, p, t, info)
        for sub, cv, br in (("all", ev["cv"], ev["breakdown"]), ("covered", ev["cv_covered"], ev["breakdown_covered"])):
            for k, f in zip(S.FOLDS, cv["fold_scores"]):
                rows.append(dict(method=name, variant=v, subset=sub, metric="primary_fold", group=f"fold{k}",
                                 **{"class": "mean3"}, hits=np.nan, n=int((cv["oof"]["dev_fold"] == k).sum()), value=f))
            rows.append(dict(method=name, variant=v, subset=sub, metric="primary_cv_mean", group="mean_of_4_folds",
                             **{"class": "mean3"}, hits=np.nan, n=int(len(cv["oof"])), value=cv["mean"]))
            b = br.copy(); b.insert(0, "subset", sub); b.insert(0, "variant", v); b.insert(0, "method", name)
            rows.extend(b.to_dict("records"))
            o = cv["oof"].copy(); o.insert(0, "subset", sub); o.insert(0, "variant", v); o.insert(0, "method", name)
            oofs.append(o)
            summ[f"{v}/{sub}/mean"] = float(cv["mean"])
            summ[f"{v}/{sub}/folds"] = [float(x) for x in cv["fold_scores"]]
        rows.append(dict(method=name, variant=v, subset="all", metric="coverage", group="epoch1>=1 return>=1.3m",
                         **{"class": "-"}, hits=ev["n_covered"], n=ev["n_crowns"], value=ev["coverage"]))
        print(f"{name:38s} {v:13s} all {ev['cv']['mean']:.6f} folds {np.round(ev['cv']['fold_scores'], 4)} "
              f"covered {ev['cv_covered']['mean']:.6f}", flush=True)
    PARTS.mkdir(parents=True, exist_ok=True)
    fn = key.replace("+", "plus")
    pd.DataFrame(rows).to_csv(PARTS / f"{fn}.csv", index=False)
    pd.concat(oofs, ignore_index=True).to_csv(PARTS / f"{fn}.oof.csv", index=False)
    json.dump(summ, open(PARTS / f"{fn}.json", "w"), indent=1)


def check_archived(summ):
    out, ok = [], True
    for key, items in ARCHIVED.items():
        for k, (val, dp) in items.items():
            got = summ[key][k.replace("/mean", "/mean").replace("/folds", "/folds")]
            if isinstance(val, list):
                same = all(round(g, dp) == round(a, dp) for g, a in zip(got, val))
                diff = max(abs(g - a) for g, a in zip(got, val))
            else:
                same = round(got, dp) == round(val, dp)
                diff = abs(got - val)
            ok &= same
            out.append({"method": LABEL[key], "item": k, "archived": val, "rescored": got, "decimals": dp,
                        "max_abs_diff": diff, "reproduced": bool(same)})
    return ok, out


def driver():
    import pandas as pd
    summ = {}
    for key in KEYS:
        fn = key.replace("+", "plus")
        r = subprocess.run([sys.executable, "-B", str(Path(__file__)), "one", key], cwd=str(HARNESS))
        if r.returncode != 0:
            raise SystemExit(f"{key} failed (exit {r.returncode})")
        summ[key] = json.load(open(PARTS / f"{fn}.json"))
    ok, rep = check_archived(summ)
    # previously archived harness scores (B0-B4 from baselines_dev_v4.json, B2+ from b2plus_dev_v4.json)
    old = json.load(open(ROOT / "results" / "baselines_dev_v4.json"))
    old.update(json.load(open(ROOT / "results" / "b2plus_dev_v4.json")))
    harness_rep = []
    for key in ("B0", "B1", "B2", "B2+", "B3", "B4"):
        for v in ("DENSITY", "DENSITY_LINE"):
            o = old.get(f"{key}/{v}")
            if o is None:
                harness_rep.append({"method": key, "variant": v, "note": "no archived entry"}); continue
            harness_rep.append({"method": key, "variant": v, "archived_mean": o["mean"],
                                "rescored_mean": summ[key][f"{v}/all/mean"],
                                "identical": o["mean"] == summ[key][f"{v}/all/mean"] and
                                [float(x) for x in o["folds"]] == summ[key][f"{v}/all/folds"]})
    same_frozen = {"PRIMARY_vs_W2": all(summ["PRIMARY"][k] == summ["W2"][k] for k in summ["W2"] if "/" in k),
                   "SECONDARY_vs_W3": all(summ["SECONDARY"][k] == summ["W3"][k] for k in summ["W3"] if "/" in k)}
    res = {"winners_reproduce_archived": ok, "archived_check": rep, "harness_baselines_check": harness_rep,
           "frozen_equal_to_run_copy": same_frozen, "scores": summ}
    json.dump(res, open(ROOT / "results" / "dev_final_summary.json", "w"), indent=1)
    for r in rep:
        print(r)
    for r in harness_rep:
        print(r)
    print(same_frozen)
    if not ok:
        raise SystemExit("a run winner does not reproduce its archived score; dev_final_table.csv not written")
    cols = ["method", "variant", "subset", "metric", "group", "class", "hits", "n", "value"]
    pd.concat([pd.read_csv(PARTS / f"{k.replace('+', 'plus')}.csv") for k in KEYS], ignore_index=True)[cols] \
        .to_csv(ROOT / "results" / "dev_final_table.csv", index=False)
    pd.concat([pd.read_csv(PARTS / f"{k.replace('+', 'plus')}.oof.csv") for k in KEYS], ignore_index=True) \
        .to_csv(ROOT / "results" / "oof_predictions_dev_final.csv", index=False)
    print("written results/dev_final_table.csv")


if __name__ == "__main__":
    if sys.argv[1] == "one":
        one(sys.argv[2])
    else:
        driver()
