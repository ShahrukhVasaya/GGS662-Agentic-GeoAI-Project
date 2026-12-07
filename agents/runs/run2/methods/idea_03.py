"""Idea 03: noise-aware gate on the idea 02 measurement.
Per crown: m = median spatially matched log ratio, se = robust standard error of that median (MAD-based, / sqrt(n)).
A crown is called changed only when the percent change passes the tuned threshold AND |m - b| / se >= z, where b is
the median m of the training NONE crowns (the estimator's bias). L, G and z are tuned on the training folds by grid
search on the mean of the three recalls. Vanished-crown rule kept."""
import numpy as np
from method import Method
from common import spatial_stats, crown_counts, tune_thresholds, classify, cached

Z_GRID = np.arange(0.0, 6.01, 0.25)


class Idea03(Method):
    name = "idea_03"

    def _st(self, pair):
        return cached("spstats5", pair, lambda p: spatial_stats(p, 5))

    def _pct(self, st, b, z):
        pct = 100.0 * (np.exp(st["m"]) - 1.0)
        gate = (np.abs(st["m"] - b) / st["se"]) >= z
        return pct.where(gate | pct.isna(), 0.0)   # not significant -> treated as no change

    def fit(self, pairs, truth):
        pair = pairs[0]; st = self._st(pair)
        t = truth[truth["variant"] == pair["variant"]]
        s = st.loc[t["treeID"]]; y = t["true_class"].to_numpy()
        self.bias = float(s["m"][y == "NONE"].median())
        best = None
        for z in Z_GRID:
            L, G, sc = tune_thresholds(self._pct(s, self.bias, z).to_numpy(), y)
            if best is None or sc > best[3] + 1e-12:
                best = (L, G, z, sc)
        self.loss_thr, self.growth_thr, self.z, self.train_score = best
        return self

    def predict(self, pair):
        ids = pair["crowns"]["treeID"].astype(int).to_numpy()
        pct = self._pct(self._st(pair).loc[ids], self.bias, self.z)
        out = dict(zip(ids, classify(pct.to_numpy(), self.loss_thr, self.growth_thr)))
        n1 = crown_counts(pair["epoch1"], ids); n2 = crown_counts(pair["epoch2"], ids)
        for t in n1.index[(n1 >= 1) & (n2 == 0)]:
            out[int(t)] = "LOSS"
        return out


METHOD = Idea03
