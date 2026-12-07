"""Idea 01: B2 plus a removal rule.
A crown with epoch1 returns >= 1.3 m but no epoch2 return >= 1.3 m is called LOSS (the crown is gone); B2 called
these NONE because the P95 change is undefined. Thresholds on the P95 change are tuned inside fit() as in B2."""
from __future__ import annotations
import numpy as np
from methods._common import tune_thresholds, apply_thresholds
from method import Method, crown_p95

LOSS_GRID = np.arange(-90.0, 0.0, 1.0)
GROWTH_GRID = np.arange(0.5, 50.0 + 1e-9, 0.5)


def features(pair):
    ids = pair["crowns"]["treeID"].astype(int).to_numpy()
    a = crown_p95(pair["epoch1"], ids); b = crown_p95(pair["epoch2"], ids)
    pct = 100.0 * (b["P95"] - a["P95"]) / a["P95"]
    forced = np.array(["LOSS" if (n1 > 0 and n2 == 0) else None for n1, n2 in zip(a["n"], b["n"])], dtype=object)
    return a.index.to_numpy(), pct.to_numpy(), forced


class Idea01(Method):
    name = "idea_01_removal_rule"

    def fit(self, pairs, truth):
        pair = pairs[0]
        ids, stat, forced = features(pair)
        t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
        pos = {int(i): k for k, i in enumerate(ids)}
        k = np.array([pos[int(i)] for i in t.index])
        self.loss_thr, self.growth_thr, self.train_score = tune_thresholds(
            stat[k], t["true_class"].to_numpy(), forced[k], LOSS_GRID, GROWTH_GRID)
        return self

    def predict(self, pair):
        ids, stat, forced = features(pair)
        return dict(zip(ids.astype(int), apply_thresholds(stat, forced, self.loss_thr, self.growth_thr)))


METHOD = Idea01
