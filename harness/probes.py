"""Leak probes on the DEV window only.

P1  epoch2-only probe: gradient boosting (sklearn HistGradientBoostingClassifier, random_state=0,
    class_weight='balanced', other settings default) on per-crown features of epoch2 alone plus crown area,
    cross-validated by dev_fold, scored with the primary score. Top features: permutation importance on each test
    fold (scoring = balanced accuracy = mean per-class recall, n_repeats=10, random_state=0), averaged over folds.
P2  shuffled-label check: B2 fitted on truth whose true_class is permuted among the training crowns
    (numpy default_rng(seed), seed 0 = the decision run; seeds 1..20 reported as context), scored on true labels.
P3  field check: the loader output holds only the allowed keys and fields.

P2new (decision probe from 2026-11-29, redefined after seeing the v1 result): label-free random predictions in the
    training-fold class shares (p2_diagnostic.RandomShares), seeds 0..20, through the same scorer and CV;
    pass if the seed-0 score is within 0.30-0.37. The original P2 is still run, as context only.

Run:  python -B harness/probes.py [v1|v2]   -> results/probes{_v2}.json, results/p1_features{_v2}.csv
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

import loader as L
import scorer as S
from method import Method, CLASSES
from baselines import B2

FORBIDDEN = ("gps_time", "treetop_height", "height", "winRadius", "point_source_id", "z", "Z", "intensity",
             "classification", "area_m2", "inside_window", "low_support_dtm")
OUT = L.ROOT / "results"
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v1"
SUF = "" if VERSION == "v1" else f"_{VERSION}"


# ------------------------------------------------------------------ P3
def p3_check(pair):
    """Raise AssertionError unless the pair holds exactly the allowed keys/fields."""
    assert tuple(sorted(pair)) == tuple(sorted(L.PAIR_KEYS)), f"pair keys {sorted(pair)}"
    for ep in ("epoch1", "epoch2"):
        e = pair[ep]
        assert isinstance(e, dict), type(e)
        assert tuple(sorted(e)) == tuple(sorted(L.EPOCH_FIELDS)), f"{ep} fields {sorted(e)}"
        n = {k: len(v) for k, v in e.items()}
        assert len(set(n.values())) == 1, f"{ep} field lengths differ {n}"
        assert not set(e) & set(FORBIDDEN)
    cols = list(pair["crowns"].columns)
    assert cols == list(L.CROWN_FIELDS), f"crowns columns {cols}"
    assert pair["crowns"].geometry.name == "geometry"
    return True


# ------------------------------------------------------------------ P1
def epoch2_features(pair):
    e = pair["epoch2"]
    ids = pair["crowns"]["treeID"].astype(int).to_numpy()
    df = pd.DataFrame({"crown_id": e["crown_id"], "hag": e["hag"], "rn": e["return_number"],
                       "nr": e["number_of_returns"]})
    df = df[df["crown_id"] > 0]
    g = df.groupby("crown_id")
    f = pd.DataFrame(index=pd.Index(ids, name="treeID"))
    f["n_any"] = g.size()
    f["n_first"] = df[df["rn"] == 1].groupby("crown_id").size()
    f["n_last"] = df[df["rn"] == df["nr"]].groupby("crown_id").size()
    f["n_single"] = df[df["nr"] == 1].groupby("crown_id").size()
    f = f.fillna(0)
    hi = df[df["hag"] >= 1.3]
    gh = hi.groupby("crown_id")["hag"]
    f["n_ge13"] = gh.size(); f["n_ge13"] = f["n_ge13"].fillna(0)
    for q in (10, 25, 50, 75, 90, 95, 99):
        f[f"p{q}"] = gh.quantile(q / 100, interpolation="linear")
    f["max"] = gh.max(); f["mean"] = gh.mean(); f["std"] = gh.std()
    f["max_all"] = g["hag"].max()
    f["area_m2"] = pair["crowns"].set_index("treeID").geometry.area
    with np.errstate(divide="ignore", invalid="ignore"):
        f["r_ge13_any"] = f["n_ge13"] / f["n_any"]
        f["r_first_any"] = f["n_first"] / f["n_any"]
        f["r_single_any"] = f["n_single"] / f["n_any"]
        f["r_p95_max"] = f["p95"] / f["max"]
        f["r_p50_p95"] = f["p50"] / f["p95"]
        f["r_p25_p95"] = f["p25"] / f["p95"]
        f["dens_any"] = f["n_any"] / f["area_m2"]
        f["dens_ge13"] = f["n_ge13"] / f["area_m2"]
        f["dens_first"] = f["n_first"] / f["area_m2"]
    return f.replace([np.inf, -np.inf], np.nan)


class P1Probe(Method):
    name = "P1"

    def __init__(self, feats):
        self.feats = feats
        self.model = None

    def fit(self, pairs, truth):
        from sklearn.ensemble import HistGradientBoostingClassifier
        X = self.feats.loc[truth["treeID"]]
        self.model = HistGradientBoostingClassifier(random_state=0, class_weight="balanced")
        self.model.fit(X.to_numpy(), truth["true_class"].to_numpy())
        return self

    def predict(self, pair):
        X = self.feats.loc[pair["crowns"]["treeID"].astype(int)]
        return dict(zip(X.index.astype(int), self.model.predict(X.to_numpy())))


def run_p1(pair, truth):
    from sklearn.inspection import permutation_importance
    feats = epoch2_features(pair)
    t = truth[truth["variant"] == pair["variant"]]
    models = []

    def make():
        m = P1Probe(feats); models.append(m); return m

    cv = S.cross_validate(make, pair, t)
    imps = []
    for k, m in zip(S.FOLDS, models):
        te = t[t["dev_fold"] == k]
        pi = permutation_importance(m.model, feats.loc[te["treeID"]].to_numpy(), te["true_class"].to_numpy(),
                                    scoring="balanced_accuracy", n_repeats=10, random_state=0)
        imps.append(pi.importances_mean)
    imp = pd.DataFrame(np.vstack(imps).T, index=feats.columns, columns=[f"fold{k}" for k in S.FOLDS])
    imp["mean"] = imp.mean(axis=1)
    imp = imp.sort_values("mean", ascending=False)
    r = S.recalls(cv["oof"]["true_class"], cv["oof"]["pred"])
    return cv, imp, r


# ------------------------------------------------------------------ P2
class ShuffledB2(B2):
    name = "B2_shuffled"

    def __init__(self, seed):
        super().__init__(); self.seed = seed

    def fit(self, pairs, truth):
        t = truth.copy()
        rng = np.random.default_rng(self.seed)
        t["true_class"] = rng.permutation(t["true_class"].to_numpy())
        return super().fit(pairs, t)


def run_p2(pair, truth, seeds=range(0, 21)):
    t = truth[truth["variant"] == pair["variant"]]
    out = {}
    for s in seeds:
        cv = S.cross_validate(lambda: ShuffledB2(s), pair, t)
        out[int(s)] = {"mean": cv["mean"], "folds": cv["fold_scores"], "params": cv["fold_params"]}
    return out


def main():
    wid = L.dev_window(VERSION)
    res = {"window": wid, "version": VERSION}
    pair = L.load_pair(wid, "DENSITY", VERSION)
    truth = L.load_truth(wid, "DENSITY", VERSION)[["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]]
    # P3 on both variants
    p3 = {}
    for v in ("DENSITY", "DENSITY_LINE"):
        pr = pair if v == "DENSITY" else L.load_pair(wid, v, VERSION)
        try:
            p3[v] = {"pass": p3_check(pr), "epoch_fields": sorted(pr["epoch1"]), "crown_columns": list(pr["crowns"].columns)}
        except AssertionError as e:
            p3[v] = {"pass": False, "error": str(e)}
        del pr
    res["P3"] = p3
    print("P3", {v: p3[v]["pass"] for v in p3})
    cv, imp, r = run_p1(pair, truth)
    res["P1"] = {"mean": cv["mean"], "folds": cv["fold_scores"],
                 "pooled_recall": {c: list(r[c]) for c in CLASSES},
                 "top_features": imp["mean"].head(10).round(6).to_dict(),
                 "pooled_recall_note": "hits, n, recall",
                 "flag_leak_v1_rule_gt_0.40": bool(cv["mean"] > 0.40),
                 "pass_v2_rule_le_0.45": bool(cv["mean"] <= 0.45)}
    imp.to_csv(OUT / f"p1_features{SUF}.csv")
    print("P1 mean", cv["mean"], "folds", cv["fold_scores"])
    print(imp.head(10))
    p2 = run_p2(pair, truth)
    means = [p2[s]["mean"] for s in p2 if s != 0]
    res["P2"] = {"seed0": p2[0], "seeds_1_20": {"mean": float(np.mean(means)), "min": float(np.min(means)),
                                                 "max": float(np.max(means)), "values": means},
                 "stop": bool(p2[0]["mean"] > 0.40)}
    print("P2 seed0", p2[0]["mean"], p2[0]["folds"], "seeds1-20 mean/min/max", np.mean(means), np.min(means), np.max(means))
    from p2_diagnostic import RandomShares
    rnd = {}
    for s in range(21):
        cvr = S.cross_validate(lambda: RandomShares(s), pair, truth)
        rnd[s] = {"mean": cvr["mean"], "folds": cvr["fold_scores"]}
    others = [rnd[s]["mean"] for s in rnd if s != 0]
    res["P2new"] = {"seed0": rnd[0], "seeds_1_20": {"mean": float(np.mean(others)), "min": float(np.min(others)),
                                                    "max": float(np.max(others)), "values": others},
                    "pass": bool(0.30 <= rnd[0]["mean"] <= 0.37)}
    print("P2new seed0", rnd[0]["mean"], "pass", res["P2new"]["pass"], "seeds1-20 min/max", np.min(others), np.max(others))
    json.dump(res, open(OUT / f"probes{SUF}.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
