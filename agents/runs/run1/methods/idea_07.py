"""Idea 07: gradient-boosting classifier on scale-free change features.
Ideas 05/06 show the decision boundary should depend on how noisy each crown's change estimate is, but tuning
separate thresholds per n1 group over-fitted. A shallow gradient-boosting classifier (sklearn
HistGradientBoostingClassifier, class_weight balanced, random_state 0, max_depth 3, 200 iterations, learning rate 0.05)
gets the change estimates plus their noise indicators and can learn a smooth, noise-dependent boundary.
Features (all ratios or counts, so a common height scale on both epochs changes them little): density-matched
change at q50/q75/q90/q95/q99, paired change (r 0.15 and 0.25 m, first returns; r 0.15 all returns), idea 05's
combined statistic, the bootstrap relative sd of the matched P95, log n1, log(n2/n1), number of paired points,
crown area. The removal rule stays a fixed override."""
from __future__ import annotations
import warnings
import numpy as np
from methods.idea_02 import matched_stats, forced_removal
from methods.idea_05 import paired_change, combined
from method import Method

_cache = {}


def feats(pair):
    key = id(pair)
    if key in _cache:
        return _cache[key]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        cols = []
        for q in (50, 75, 90, 95, 99):
            s = matched_stats(pair, q=q)
            cols.append(100.0 * (s["m2"] - s["p1"]) / s["p1"])
        s = matched_stats(pair)
        cols.append(100.0 * s["s2"] / s["m2"])
        pcs = []
        for r, fo in ((0.15, True), (0.25, True), (0.15, False)):
            pc, npair = paired_change(pair, r=r, first_only=fo)
            pcs.append(pc)
        cols += pcs
        _, npair = paired_change(pair, r=0.15, first_only=True)
        ids, comb, forced = combined(pair)
        cols.append(comb)
        cols.append(np.log1p(s["n1"]))
        cols.append(np.log((s["n2"] + 1) / (s["n1"] + 1)))
        cols.append(np.log1p(npair))
        area = pair["crowns"].set_index("treeID").geometry.area.reindex(ids).to_numpy()
        cols.append(area)
        X = np.vstack(cols).T
    out = (ids, X, forced_removal(s))
    _cache[key] = out
    return out


class Idea07(Method):
    name = "idea_07_gb_change_features"

    def fit(self, pairs, truth):
        from sklearn.ensemble import HistGradientBoostingClassifier
        pair = pairs[0]
        ids, X, forced = feats(pair)
        t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
        pos = {int(i): k for k, i in enumerate(ids)}
        k = np.array([pos[int(i)] for i in t.index])
        self.model = HistGradientBoostingClassifier(random_state=0, class_weight="balanced", max_depth=3,
                                                    max_iter=200, learning_rate=0.05)
        self.model.fit(X[k], t["true_class"].to_numpy())
        return self

    def predict(self, pair):
        ids, X, forced = feats(pair)
        p = self.model.predict(X).astype(object)
        for j, f in enumerate(forced):
            if f is not None:
                p[j] = f
        return dict(zip(ids.astype(int), p))


METHOD = Idea07
