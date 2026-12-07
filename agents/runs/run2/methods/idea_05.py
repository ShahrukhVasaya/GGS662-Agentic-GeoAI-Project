"""Idea 05: idea 04 measurement with thresholds per epoch1 return-count bin (<10, 10-19, 20-49, >=50 returns
>= 1.3 m). The estimate's noise falls with the number of epoch1 returns, so the best NONE band is wide for sparse
crowns and narrow for dense ones. Per-bin thresholds optimise the global mean of recalls exactly (it is additive over
bins for fixed class totals). (K, bw) chosen as in idea 04 on the training folds. Vanished-crown rule kept."""
import numpy as np
from method import Method
from common import pooled_mode_logratio, crown_counts, tune_thresholds_binned, cached, n_bin

SETTINGS = [(5, 0.02), (5, 0.05), (10, 0.02), (10, 0.05)]


class Idea05(Method):
    name = "idea_05"

    def _pct(self, pair, K, bw):
        return cached(f"pmode{K}_{bw}", pair, lambda p: 100.0 * (np.exp(pooled_mode_logratio(p, K, bw)) - 1.0))

    def _bins(self, pair, ids):
        return n_bin(crown_counts(pair["epoch1"], ids).to_numpy())

    def fit(self, pairs, truth):
        pair = pairs[0]; t = truth[truth["variant"] == pair["variant"]]; y = t["true_class"].to_numpy()
        bins = self._bins(pair, t["treeID"].to_numpy())
        best = None
        for K, bw in SETTINGS:
            thr, sc = tune_thresholds_binned(self._pct(pair, K, bw).loc[t["treeID"]].to_numpy(), y, bins)
            if best is None or sc > best[3] + 1e-12:
                best = (K, bw, thr, sc)
        self.K, self.bw, self.thr, self.train_score = best
        return self

    def predict(self, pair):
        ids = pair["crowns"]["treeID"].astype(int).to_numpy()
        pct = self._pct(pair, self.K, self.bw).loc[ids].to_numpy(); bins = self._bins(pair, ids)
        out = {}
        for t, p, b in zip(ids, pct, bins):
            L, G = self.thr.get(b, (-15.0, 3.0))
            out[int(t)] = "NONE" if not np.isfinite(p) else ("LOSS" if p <= L else ("GROWTH" if p >= G else "NONE"))
        n1 = crown_counts(pair["epoch1"], ids); n2 = crown_counts(pair["epoch2"], ids)
        for t in n1.index[(n1 >= 1) & (n2 == 0)]:
            out[int(t)] = "LOSS"
        return out


METHOD = Idea05
