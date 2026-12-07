"""Idea 02: spatially matched height ratio instead of P95.
For every epoch1 first return >= 1.3 m in a crown, take the 5 nearest epoch2 first returns (x, y) and form
log(median epoch2 height) - log(epoch1 height); the crown change is exp(median of these) - 1. This compares heights
at the same place, so it removes the crown-shape sampling noise of comparing sparse and dense height distributions.
Thresholds tuned on the training folds (B2 grid); the vanished-crown rule of idea 01 is kept."""
import numpy as np
from method import Method
from common import spatial_change_pct, crown_counts, tune_thresholds, classify, cached


class Idea02(Method):
    name = "idea_02"

    def _pct(self, pair):
        return cached("sp5first", pair, lambda p: spatial_change_pct(p, 5, True))

    def fit(self, pairs, truth):
        pair = pairs[0]; pct = self._pct(pair)
        t = truth[truth["variant"] == pair["variant"]]
        self.loss_thr, self.growth_thr, self.train_score = tune_thresholds(pct.loc[t["treeID"]].to_numpy(),
                                                                           t["true_class"].to_numpy())
        return self

    def predict(self, pair):
        ids = pair["crowns"]["treeID"].astype(int).to_numpy()
        pct = self._pct(pair).loc[ids]
        out = dict(zip(ids, classify(pct.to_numpy(), self.loss_thr, self.growth_thr)))
        n1 = crown_counts(pair["epoch1"], ids); n2 = crown_counts(pair["epoch2"], ids)
        for t in n1.index[(n1 >= 1) & (n2 == 0)]:
            out[int(t)] = "LOSS"
        return out


METHOD = Idea02
