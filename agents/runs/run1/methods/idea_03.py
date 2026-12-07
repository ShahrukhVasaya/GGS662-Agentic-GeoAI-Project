"""Idea 03: significance gate on the density-matched change.
Idea 02's percent change is noisy for crowns with few epoch1 returns. The bootstrap sd of the size-n1 epoch2 P95
(s2) estimates that noise, so z = (m2 - p1) / s2 measures how many noise units the change is. A crown is called
changed only if the percent change passes the tuned L/G thresholds AND |z| >= k; k is tuned with L and G in fit()."""
from __future__ import annotations
import numpy as np
from methods._common import tune_thresholds, apply_thresholds
from methods.idea_02 import matched_stats, forced_removal, LOSS_GRID, GROWTH_GRID
from method import Method

K_GRID = np.arange(0.0, 4.0 + 1e-9, 0.25)


def base(pair):
    st = matched_stats(pair)
    pct = 100.0 * (st["m2"] - st["p1"]) / st["p1"]
    with np.errstate(divide="ignore", invalid="ignore"):
        z = (st["m2"] - st["p1"]) / st["s2"]
    z = np.where(st["s2"] > 0, z, np.where(st["m2"] == st["p1"], 0.0, np.sign(st["m2"] - st["p1"]) * np.inf))
    return st["ids"], pct, z, forced_removal(st)


def gated(pct, z, k):
    return np.where(np.abs(z) >= k, pct, np.nan)


class Idea03(Method):
    name = "idea_03_z_gate"

    def fit(self, pairs, truth):
        pair = pairs[0]
        ids, pct, z, forced = base(pair)
        t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
        pos = {int(i): k for k, i in enumerate(ids)}
        k = np.array([pos[int(i)] for i in t.index])
        y = t["true_class"].to_numpy()
        best = None
        for kk in K_GRID:
            L, G, s = tune_thresholds(gated(pct[k], z[k], kk), y, forced[k], LOSS_GRID, GROWTH_GRID)
            if best is None or s > best[3] + 1e-12:
                best = (L, G, kk, s)
        self.loss_thr, self.growth_thr, self.k, self.train_score = best
        return self

    def predict(self, pair):
        ids, pct, z, forced = base(pair)
        return dict(zip(ids.astype(int), apply_thresholds(gated(pct, z, self.k), forced, self.loss_thr, self.growth_thr)))


METHOD = Idea03
