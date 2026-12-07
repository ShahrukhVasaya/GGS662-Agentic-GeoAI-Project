"""Idea 06: thresholds that depend on the epoch1 return count.
Idea 05's statistic has noise ~8 % for crowns with < 10 epoch1 returns but ~1-2 % for crowns with >= 50, so one global
pair of thresholds is too loose for dense crowns and too tight for sparse ones. The crowns are split into groups by
n1 (epoch1 returns >= 1.3 m): <10, 10-19, 20-49, >=50. The mean of the three recalls is a sum over groups of
hits / n_class (n_class over all training crowns), so each group's (L, G) pair is tuned separately to maximise its own
contribution. Statistic, removal rule and grids as in idea 05."""
from __future__ import annotations
import warnings
import numpy as np
from methods._common import apply_thresholds
from methods.idea_02 import matched_stats, LOSS_GRID, GROWTH_GRID
from methods.idea_05 import combined
from method import Method, CLASSES

EDGES = (0, 10, 20, 50, np.inf)


def group_of(n1):
    return np.searchsorted(np.asarray(EDGES[1:-1]), n1, side="right")


def tune_group(stat, y, forced, n_tot, Lg, Gg):
    """Maximise sum_c hits_c / n_tot[c] within one group (same rule as tune_thresholds)."""
    free = np.array([f is None for f in forced]); fin = np.isfinite(stat) & free
    fixed = {c: np.sum(~free & (y == c) & (forced == c)) for c in CLASSES}
    lh = (np.array([np.sum(fin & (y == "LOSS") & (stat <= L)) for L in Lg]) + fixed["LOSS"]) / n_tot["LOSS"]
    gh = (np.array([np.sum(fin & (y == "GROWTH") & (stat >= G)) for G in Gg]) + fixed["GROWTH"]) / n_tot["GROWTH"]
    sn = stat[(y == "NONE") & fin]; nfree = np.sum((y == "NONE") & free)
    le = np.array([np.sum(sn <= L) for L in Lg]); ge = np.array([np.sum(sn >= G) for G in Gg])
    nh = (nfree - le[:, None] - ge[None, :] + fixed["NONE"]) / n_tot["NONE"]
    sc = np.where(Lg[:, None] < Gg[None, :], lh[:, None] + gh[None, :] + nh, -1)
    i, j = np.unravel_index(int(np.argmax(sc)), sc.shape)
    return float(Lg[i]), float(Gg[j]), float(sc[i, j]) / 3


def base(pair):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        ids, s, forced = combined(pair)
    n1 = matched_stats(pair)["n1"]
    return ids, s, forced, group_of(n1)


class Idea06(Method):
    name = "idea_06_n1_group_thresholds"
    stat_fn = staticmethod(base)

    def fit(self, pairs, truth):
        pair = pairs[0]
        ids, s, forced, grp = self.stat_fn(pair)
        t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
        pos = {int(i): k for k, i in enumerate(ids)}
        k = np.array([pos[int(i)] for i in t.index])
        y = t["true_class"].to_numpy(); s, forced, grp = s[k], forced[k], grp[k]
        n_tot = {c: int((y == c).sum()) for c in CLASSES}
        self.thr = {}; self.train_score = 0.0
        for g in range(len(EDGES) - 1):
            m = grp == g
            L, G, sc = tune_group(s[m], y[m], forced[m], n_tot, LOSS_GRID, GROWTH_GRID)
            self.thr[g] = (L, G); self.train_score += sc
        return self

    def predict(self, pair):
        ids, s, forced, grp = self.stat_fn(pair)
        out = np.empty(len(ids), dtype=object)
        for g, (L, G) in self.thr.items():
            m = grp == g
            out[m] = apply_thresholds(s[m], forced[m], L, G)
        return dict(zip(ids.astype(int), out))


METHOD = Idea06
