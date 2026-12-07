"""Idea 04: KDE mode of pooled neighbour log ratios.
For every epoch1 first return >= 1.3 m, take its K nearest epoch2 first returns and pool all K log ratios
log(h2_j / h1_i) of the crown; the crown change is the kernel-density mode of that pool. The epoch1 height should
match SOME return in the dense local profile, so correct matches pile up at log(scale) while mismatches spread out;
the mode ignores the spread, the median does not. (K, bandwidth) in {5, 10} x {0.02, 0.05} and the LOSS / GROWTH
thresholds are tuned on the training folds. Vanished-crown rule kept."""
import numpy as np
from method import Method
from common import pooled_mode_logratio, crown_counts, tune_thresholds, classify, cached

SETTINGS = [(5, 0.02), (5, 0.05), (10, 0.02), (10, 0.05)]


class Idea04(Method):
    name = "idea_04"

    def _pct(self, pair, K, bw):
        return cached(f"pmode{K}_{bw}", pair, lambda p: 100.0 * (np.exp(pooled_mode_logratio(p, K, bw)) - 1.0))

    def fit(self, pairs, truth):
        pair = pairs[0]; t = truth[truth["variant"] == pair["variant"]]; y = t["true_class"].to_numpy()
        best = None
        for K, bw in SETTINGS:
            L, G, sc = tune_thresholds(self._pct(pair, K, bw).loc[t["treeID"]].to_numpy(), y)
            if best is None or sc > best[4] + 1e-12:
                best = (K, bw, L, G, sc)
        self.K, self.bw, self.loss_thr, self.growth_thr, self.train_score = best
        return self

    def predict(self, pair):
        ids = pair["crowns"]["treeID"].astype(int).to_numpy()
        pct = self._pct(pair, self.K, self.bw).loc[ids]
        out = dict(zip(ids, classify(pct.to_numpy(), self.loss_thr, self.growth_thr)))
        n1 = crown_counts(pair["epoch1"], ids); n2 = crown_counts(pair["epoch2"], ids)
        for t in n1.index[(n1 >= 1) & (n2 == 0)]:
            out[int(t)] = "LOSS"
        return out


METHOD = Idea04
