"""Gates H1-H3 and baseline scoring on the DEV window (DENSITY and DENSITY_LINE). Nothing touches LOCKED.
Run:  python -B harness/run_baselines.py [v1|v2|v3]   (default v1; v2/v3 outputs carry a _v2/_v3 suffix; v3 scores B0-B4)
Writes results/gates_block2.json, results/baselines_dev.csv, results/baselines_dev.json, results/oof_predictions_dev.csv
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction

import numpy as np
import pandas as pd

import loader as L
import scorer as S
from method import Method, crown_p95
from baselines import METHODS as METHODS_V12, METHODS_V3
from probes import p3_check

CP = L.CP
OUT = L.ROOT / "results"
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v1"
SUF = "" if VERSION == "v1" else f"_{VERSION}"
METHODS = METHODS_V3 if VERSION in ("v3", "v4") else METHODS_V12
TRUTH_COLS = ["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]


class Oracle(Method):
    """Test-only: returns the true class (used for gate H3)."""
    name = "oracle"

    def __init__(self, full_truth):
        self.t = full_truth.set_index("treeID")["true_class"]

    def predict(self, pair):
        return self.t.to_dict()


def gate_h2(wid, pair, truth_full):
    """P95 and counts from the harness vs crown_p95.run on the same files; counts vs truth.csv."""
    d = L.pair_dir(wid, pair["variant"], VERSION)
    w = L.window_info(wid, VERSION)
    buf = float(L.cfg(VERSION)["params"]["buffer_m"])
    out = {}
    ids = pair["crowns"]["treeID"].to_numpy()
    tt = truth_full.set_index("treeID")
    for ep, col in (("epoch1", "n_returns_epoch1"), ("epoch2", "n_returns_epoch2")):
        ref, info = CP.run([str(d / f"{ep}.laz")], str(d / "crowns.gpkg"), str(d / "dtm.tif"),
                           (w["x0"], w["y0"], w["size"]), buf)
        if VERSION in ("v3", "v4"):   # reference = crown_p95 pipeline + the same per-crown scale (scripts/nuisance_v3.py)
            from nuisance_v3 import scale_hag
            zs = float(info["points"]["z_scale"])
            hs = scale_hag(info["zn"], info["tid"], L.nuisance(wid), zs)
            tids, rns = info["tid"], info["points"]["return_number"]
            if VERSION == "v4":       # + floor and noise (scripts/noise_v4.py)
                from noise_v4 import apply_v4
                keep, hs = apply_v4(hs, wid, pair["variant"], ep)
                tids, rns = tids[keep], rns[keep]
            ref = CP.crown_p95(tids, hs, rns, ids)
        ref = ref.set_index("treeID").sort_index()
        mine = crown_p95(pair[ep], ids)
        same_ids = list(ref.index) == list(mine.index)
        nan_same = bool((ref["P95"].isna() == mine["P95"].isna()).all())
        both = ref["P95"].notna()
        p95_equal = bool(same_ids and nan_same and (ref.loc[both, "P95"].to_numpy() == mine.loc[both, "P95"].to_numpy()).all())
        maxdiff = float(np.nanmax(np.abs(ref["P95"].to_numpy() - mine["P95"].to_numpy())))
        n_ref_equal = bool((ref["n_points"].to_numpy() == mine["n"].to_numpy()).all())
        n_truth_mism = int((tt.loc[mine.index, col].to_numpy() != mine["n"].to_numpy()).sum())
        out[ep] = {"crowns": int(len(mine)), "same_crown_ids": same_ids, "undefined_p95": int(mine["P95"].isna().sum()),
                   "p95_exactly_equal": p95_equal, "p95_max_abs_diff": maxdiff,
                   "counts_equal_crown_p95": n_ref_equal, f"count_mismatches_vs_truth_{col}": n_truth_mism}
    out["pass"] = all(out[e]["p95_exactly_equal"] and out[e]["counts_equal_crown_p95"] and
                      list(v for k, v in out[e].items() if k.startswith("count_mismatches"))[0] == 0
                      for e in ("epoch1", "epoch2"))
    return out


def gate_h3(pair, truth):
    t = truth[TRUTH_COLS]
    b0 = S.cross_validate(METHODS["B0"], pair, t, exact=True)
    orc = S.cross_validate(lambda: Oracle(t), pair, t, exact=True)
    return {"B0_folds": [str(f) for f in b0["fold_scores"]], "B0_mean": str(b0["mean"]),
            "B0_exactly_one_third": all(f == Fraction(1, 3) for f in b0["fold_scores"]) and b0["mean"] == Fraction(1, 3),
            "oracle_folds": [str(f) for f in orc["fold_scores"]], "oracle_mean": str(orc["mean"]),
            "oracle_exactly_one": orc["mean"] == 1 and all(f == 1 for f in orc["fold_scores"]),
            "pass": None}


def main():
    wid = L.dev_window(VERSION)
    print("version", VERSION, "window", wid)
    gates = {}
    pairs = {v: L.load_pair(wid, v, VERSION) for v in ("DENSITY", "DENSITY_LINE")}
    truths = {v: L.load_truth(wid, v, VERSION) for v in pairs}
    # H1 = P3
    h1 = {}
    for v, p in pairs.items():
        try:
            h1[v] = p3_check(p)
        except AssertionError as e:
            h1[v] = f"FAIL {e}"
    gates["H1"] = {"detail": h1, "pass": all(x is True for x in h1.values())}
    print("H1", gates["H1"])
    gates["H2"] = {"DENSITY": gate_h2(wid, pairs["DENSITY"], truths["DENSITY"])}
    gates["H2_extra_DENSITY_LINE"] = gate_h2(wid, pairs["DENSITY_LINE"], truths["DENSITY_LINE"])
    gates["H2"]["pass"] = gates["H2"]["DENSITY"]["pass"]
    print("H2", json.dumps(gates["H2"], indent=1))
    print("H2 extra DENSITY_LINE pass", gates["H2_extra_DENSITY_LINE"]["pass"])
    h3 = gate_h3(pairs["DENSITY"], truths["DENSITY"])
    h3["pass"] = h3["B0_exactly_one_third"] and h3["oracle_exactly_one"]
    gates["H3"] = h3
    print("H3", h3)
    json.dump(gates, open(OUT / f"gates_block2{SUF}.json", "w"), indent=1)
    if not (gates["H1"]["pass"] and gates["H2"]["pass"] and gates["H3"]["pass"]):
        raise SystemExit("gate failed; baselines not scored")

    rows, summ, oofs = [], {}, []
    for v, p in pairs.items():
        info = S.crown_info(p)
        tt = truths[v].set_index("treeID")
        assert (info["n_epoch1"] == tt.loc[info.index, "n_returns_epoch1"]).all()
        t = truths[v][TRUTH_COLS]
        for name, M in METHODS.items():
            ev = S.evaluate(M, p, t, info)
            for sub, cv, br in (("all", ev["cv"], ev["breakdown"]), ("covered", ev["cv_covered"], ev["breakdown_covered"])):
                for k, f in zip(S.FOLDS, cv["fold_scores"]):
                    rows.append(dict(method=name, variant=v, subset=sub, metric="primary_fold", group=f"fold{k}",
                                     **{"class": "mean3"}, hits=np.nan,
                                     n=int((cv["oof"]["dev_fold"] == k).sum()), value=f))
                rows.append(dict(method=name, variant=v, subset=sub, metric="primary_cv_mean", group="mean_of_4_folds",
                                 **{"class": "mean3"}, hits=np.nan, n=int(len(cv["oof"])), value=cv["mean"]))
                b = br.copy(); b.insert(0, "subset", sub); b.insert(0, "variant", v); b.insert(0, "method", name)
                rows.extend(b.to_dict("records"))
                o = cv["oof"].copy(); o.insert(0, "subset", sub); o.insert(0, "variant", v); o.insert(0, "method", name)
                oofs.append(o)
            rows.append(dict(method=name, variant=v, subset="all", metric="coverage", group="epoch1>=1 return>=1.3m",
                             **{"class": "-"}, hits=ev["n_covered"], n=ev["n_crowns"], value=ev["coverage"]))
            summ[f"{name}/{v}"] = {"mean": ev["cv"]["mean"], "folds": ev["cv"]["fold_scores"],
                                   "covered_mean": ev["cv_covered"]["mean"], "covered_folds": ev["cv_covered"]["fold_scores"],
                                   "coverage": ev["coverage"], "n_covered": ev["n_covered"], "n_crowns": ev["n_crowns"],
                                   "fold_params": ev["cv"]["fold_params"], "fold_params_covered": ev["cv_covered"]["fold_params"]}
            print(f"{name:3s} {v:13s} primary {ev['cv']['mean']:.4f} folds {np.round(ev['cv']['fold_scores'], 4)} "
                  f"| covered {ev['cv_covered']['mean']:.4f} (coverage {ev['coverage']:.4f}) params {ev['cv']['fold_params']}")
    df = pd.DataFrame(rows)[["method", "variant", "subset", "metric", "group", "class", "hits", "n", "value"]]
    df.to_csv(OUT / f"baselines_dev{SUF}.csv", index=False)
    pd.concat(oofs, ignore_index=True).to_csv(OUT / f"oof_predictions_dev{SUF}.csv", index=False)
    json.dump(summ, open(OUT / f"baselines_dev{SUF}.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
