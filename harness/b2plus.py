"""Block 4a baseline B2+: B2 with one extra rule applied before the thresholds.
Rule: a crown with at least one epoch1 return >= 1.3 m and no epoch2 return >= 1.3 m is LOSS.
Every other crown is classified by the B2 P95-change thresholds, tuned inside each training fold exactly as for B2.

Tuning note: every rule crown has an undefined P95 change (no epoch2 return >= 1.3 m), so in the B2 grid score it is
never counted by any (L, G) pair; calling it LOSS adds the same constant to every grid cell. The argmax, and therefore
the thresholds, are the same as B2's. fit() therefore calls B2.fit and then records the training score with the rule
applied (train_score), and the B2 training score (train_score_b2)."""
from __future__ import annotations

import numpy as np

from baselines import B2
from method import CLASSES, MIN_POINT_HAG, crown_p95, p95_change_pct


def vanished(pair, ids=None):
    """Boolean Series by treeID: >= 1 epoch1 return >= 1.3 m and 0 epoch2 returns >= 1.3 m."""
    ids = pair["crowns"]["treeID"].to_numpy() if ids is None else ids
    n1 = crown_p95(pair["epoch1"], ids, MIN_POINT_HAG)["n"]
    n2 = crown_p95(pair["epoch2"], ids, MIN_POINT_HAG)["n"]
    return (n1 >= 1) & (n2 == 0)


class B2Plus(B2):
    name = "B2+"

    def fit(self, pairs, truth):
        super().fit(pairs, truth)
        self.train_score_b2 = self.train_score
        hits = {c: 0 for c in CLASSES}; n = {c: 0 for c in CLASSES}
        for pair in pairs:
            t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
            pred = self._predict_ids(pair, t.index.to_numpy())
            for c in CLASSES:
                yc = t.index[t["true_class"] == c]
                n[c] += len(yc); hits[c] += sum(pred[int(i)] == c for i in yc)
        self.train_score = float(np.mean([hits[c] / n[c] for c in CLASSES]))
        return self

    def _predict_ids(self, pair, ids):
        pct = p95_change_pct(pair)
        out = B2.predict(self, pair)
        v = vanished(pair)
        for i in v.index[v.to_numpy()]:
            out[int(i)] = "LOSS"
        return {int(i): out[int(i)] for i in ids}

    def predict(self, pair):
        return self._predict_ids(pair, pair["crowns"]["treeID"].astype(int).to_numpy())
