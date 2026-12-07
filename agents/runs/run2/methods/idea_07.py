"""Idea 07: idea 04 effect size AND idea 06 evidence.
A crown is GROWTH only if its pooled-mode change (idea 04) is >= G AND the likelihood-ratio evidence for growth over
no change D_g (idea 06, bw 0.04, K 10) is >= c_g; LOSS likewise with L and c_l. The effect-size threshold controls
dense crowns (where tiny offsets give large likelihood ratios); the evidence gate controls sparse crowns (where the
mode is erratic). (K, bw) of the mode, c_g, c_l (0 .. 10 step 0.5) and L, G (B2 grid) are tuned on the training folds.
Vanished-crown rule kept."""
import numpy as np
from method import Method
from common import pooled_mode_logratio, profile_loglik, lr_stats, crown_counts, tune_thresholds, classify, cached

SETTINGS = [(5, 0.02), (5, 0.05), (10, 0.02), (10, 0.05)]
C_GRID = np.arange(0.0, 10.0 + 1e-9, 0.5)
LR_BW = 0.04


def gated(pct, Dg, Dl, cg, cl):
    p = pct.copy()
    p[(p > 0) & ~(np.nan_to_num(Dg, nan=-1) >= cg)] = 0.0
    p[(p < 0) & ~(np.nan_to_num(Dl, nan=-1) >= cl)] = 0.0
    return p


class Idea07(Method):
    name = "idea_07"

    def _pct(self, pair, K, bw):
        return cached(f"pmode{K}_{bw}", pair, lambda p: 100.0 * (np.exp(pooled_mode_logratio(p, K, bw)) - 1.0))

    def _lr(self, pair):
        ids = pair["crowns"]["treeID"].astype(int).to_numpy()
        return cached(f"lr10_{LR_BW}", pair, lambda p: lr_stats(profile_loglik(p, 10, LR_BW), ids))

    def fit(self, pairs, truth):
        pair = pairs[0]; t = truth[truth["variant"] == pair["variant"]]; y = t["true_class"].to_numpy()
        s = self._lr(pair).loc[t["treeID"]]; Dg = s["D_g"].to_numpy(); Dl = s["D_l"].to_numpy()
        best = None
        for K, bw in SETTINGS:
            pct = self._pct(pair, K, bw).loc[t["treeID"]].to_numpy()
            for cg in C_GRID:
                for cl in C_GRID:
                    L, G, sc = tune_thresholds(gated(pct, Dg, Dl, cg, cl), y)
                    if best is None or sc > best[-1] + 1e-12:
                        best = (K, bw, cg, cl, L, G, sc)
        self.K, self.bw, self.c_g, self.c_l, self.loss_thr, self.growth_thr, self.train_score = best
        return self

    def predict(self, pair):
        ids = pair["crowns"]["treeID"].astype(int).to_numpy()
        s = self._lr(pair).loc[ids]
        pct = gated(self._pct(pair, self.K, self.bw).loc[ids].to_numpy(), s["D_g"].to_numpy(), s["D_l"].to_numpy(),
                    self.c_g, self.c_l)
        out = dict(zip(ids, classify(pct, self.loss_thr, self.growth_thr)))
        n1 = crown_counts(pair["epoch1"], ids); n2 = crown_counts(pair["epoch2"], ids)
        for t in n1.index[(n1 >= 1) & (n2 == 0)]:
            out[int(t)] = "LOSS"
        return out


METHOD = Idea07
