"""Idea 06: a class-balanced gradient-boosting classifier on change features only.
The kept idea_05 thresholds one number (ML scale change) against a linear noise bound. Several weaker, partly
independent change signals exist: the density-matched P95 change (idea_02/03), the multi-quantile change (idea_04),
the ML change and its posterior sd (idea_05), and the change in return count, n2/n1 relative to the survey-wide density
ratio (vanished or thinned canopy). A small classifier can learn how to weigh them as a function of n1. Only
relative (scale-free) features are used, no absolute heights: n1, log density ratio, crown area, the three change
estimates and their noise sds. HistGradientBoostingClassifier(class_weight='balanced', max_depth=3,
learning_rate=0.05, max_iter=200, random_state=0), fitted on training folds; vanished-crown rule kept."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import pandas as pd
from method import Method
from idea_03 import noise_table
from idea_04 import mq_table
from idea_05 import ml_table

_CACHE = {}


def change_features(pair):
    k = id(pair)
    if k in _CACHE:
        return _CACHE[k]
    a = noise_table(pair); b = mq_table(pair); c = ml_table(pair)
    f = pd.DataFrame(index=a.index)
    f["n1"] = a["n1"]
    ratio = a["n2"].sum() / max(a["n1"].sum(), 1)
    f["log_dens"] = np.log((a["n2"] + 1) / (ratio * (a["n1"] + 1)))
    f["area"] = pair["crowns"].set_index("treeID").geometry.area.reindex(a.index)
    f["p95m"] = a["pct"]; f["p95m_sd"] = a["sd_pct"]
    f["mq"] = b["pct"]; f["mq_sd"] = b["sd_pct"]
    f["ml"] = c["pct"]; f["ml_sd"] = c["sd_pct"]
    f["ml_z"] = c["pct"] / c["sd_pct"].clip(lower=0.5)
    _CACHE[k] = f
    return f


class Idea(Method):
    name = "idea_06"

    def _model(self):
        from sklearn.ensemble import HistGradientBoostingClassifier
        return HistGradientBoostingClassifier(class_weight="balanced", max_depth=3, learning_rate=0.05,
                                              max_iter=200, random_state=0)

    def fit(self, pairs, truth):
        X, y = [], []
        for pair in pairs:
            f = change_features(pair)
            t = truth[truth["variant"] == pair["variant"]]
            X.append(f.loc[t["treeID"]].to_numpy()); y.append(t["true_class"].to_numpy())
        self.model = self._model().fit(np.vstack(X), np.concatenate(y))
        return self

    def predict(self, pair):
        f = change_features(pair)
        out = self.model.predict(f.to_numpy()).astype(object)
        out[(f["n1"].to_numpy() > 0) & (noise_table(pair)["n2"].to_numpy() == 0)] = "LOSS"
        return dict(zip(f.index.astype(int), out))
