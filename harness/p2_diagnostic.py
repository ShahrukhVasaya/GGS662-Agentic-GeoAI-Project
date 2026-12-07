"""Diagnostic after P2 > 0.40 (block-2 stop). Checks the scorer and cross-validation only; no new method.
(a) label-free random predictions (class shares of the training folds, numpy default_rng(seed), seeds 0..20)
    through scorer.cross_validate: a correct scorer gives about 1/3;
(b) train and test crowns are disjoint in every fold, and every crown is tested exactly once;
(c) B1 (no fitting at all) for reference: the threshold rule's form alone, with no labels.
Run:  python -B harness/p2_diagnostic.py   -> results/p2_diagnostic.json"""
import json

import numpy as np

import loader as L
import scorer as S
from method import Method, CLASSES
from baselines import B1


class RandomShares(Method):
    name = "random"

    def __init__(self, seed):
        self.seed = seed

    def fit(self, pairs, truth):
        self.p = [float((truth["true_class"] == c).mean()) for c in CLASSES]
        self.train_ids = set(truth["treeID"])
        return self

    def predict(self, pair):
        ids = pair["crowns"]["treeID"].astype(int).to_numpy()
        rng = np.random.default_rng(self.seed)
        return dict(zip(ids, rng.choice(CLASSES, size=len(ids), p=self.p)))


def main():
    wid = L.dev_window()
    pair = L.load_pair(wid, "DENSITY")
    t = L.load_truth(wid, "DENSITY")[["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]]
    res = {}
    scores = []
    disjoint = []
    for s in range(21):
        made = []
        cv = S.cross_validate(lambda: made.append(RandomShares(s)) or made[-1], pair, t)
        scores.append(cv["mean"])
        for k, m in zip(S.FOLDS, made):
            test = set(t.loc[t["dev_fold"] == k, "treeID"])
            disjoint.append(len(m.train_ids & test) == 0 and len(m.train_ids | test) == len(t))
        if s == 0:
            res["tested_once"] = bool(cv["oof"]["treeID"].is_unique and len(cv["oof"]) == len(t))
    res["random_scores"] = scores
    res["random_mean"] = float(np.mean(scores)); res["random_min"] = float(np.min(scores)); res["random_max"] = float(np.max(scores))
    res["train_test_disjoint_all_folds"] = bool(all(disjoint))
    b1 = S.cross_validate(B1, pair, t)
    res["B1_no_fit"] = {"mean": b1["mean"], "folds": b1["fold_scores"]}
    print(json.dumps(res, indent=1))
    json.dump(res, open(L.ROOT / "results" / "p2_diagnostic.json", "w"), indent=1)


if __name__ == "__main__":
    main()
