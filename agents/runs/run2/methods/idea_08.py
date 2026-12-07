"""Idea 08: balanced gradient-boosting classifier on change measurements.
Features per crown (all relative / scale-free except the counts and area): pooled-mode change for (K, bw) in
{5, 10} x {0.02, 0.05} (idea 04), spatial-median change (idea 02), P95 change (B2), likelihood-ratio evidence D_g,
D_l and argmax scale s_hat (idea 06, bw 0.04), epoch1 returns >= 1.3 m, epoch1 first returns, crown area, and a
vanished flag. HistGradientBoostingClassifier (random_state 0, class_weight balanced, learning_rate 0.05,
max_iter 300, max_leaf_nodes 15, min_samples_leaf 20), fitted on the training folds only; no hyper-parameter search.
Vanished-crown rule kept as an override."""
import numpy as np, pandas as pd
from method import Method, p95_change_pct
from common import (pooled_mode_logratio, profile_loglik, lr_stats, spatial_change_pct, crown_counts, cached)


def features(pair):
    ids = pair["crowns"]["treeID"].astype(int).to_numpy(); idx = pd.Index(ids, name="treeID")
    f = pd.DataFrame(index=idx)
    for K, bw in ((5, 0.02), (5, 0.05), (10, 0.02), (10, 0.05)):
        f[f"mode{K}_{bw}"] = cached(f"pmode{K}_{bw}", pair,
                                    lambda p: 100.0 * (np.exp(pooled_mode_logratio(p, K, bw)) - 1.0)).reindex(idx)
    f["spmed"] = cached("sp5first", pair, lambda p: spatial_change_pct(p, 5, True)).reindex(idx)
    f["p95"] = p95_change_pct(pair).reindex(idx)
    lr = cached("lr10_0.04", pair, lambda p: lr_stats(profile_loglik(p, 10, 0.04), ids)).reindex(idx)
    f["D_g"], f["D_l"], f["s_hat"] = lr["D_g"], lr["D_l"], lr["s_hat"]
    e1 = pair["epoch1"]; first = {k: v[e1["return_number"] == 1] for k, v in e1.items()}
    f["n1"] = crown_counts(e1, ids).to_numpy(); f["n1first"] = crown_counts(first, ids).to_numpy()
    n2 = crown_counts(pair["epoch2"], ids).to_numpy()
    f["area"] = pair["crowns"].geometry.area.to_numpy()
    f["vanished"] = ((f["n1"] >= 1) & (n2 == 0)).astype(float)
    return f


class Idea08(Method):
    name = "idea_08"

    def _f(self, pair):
        return cached("feat08", pair, features)

    def fit(self, pairs, truth):
        from sklearn.ensemble import HistGradientBoostingClassifier
        pair = pairs[0]; t = truth[truth["variant"] == pair["variant"]]
        X = self._f(pair).loc[t["treeID"]].to_numpy()
        self.model = HistGradientBoostingClassifier(random_state=0, class_weight="balanced", learning_rate=0.05,
                                                    max_iter=300, max_leaf_nodes=15, min_samples_leaf=20)
        self.model.fit(X, t["true_class"].to_numpy())
        return self

    def predict(self, pair):
        f = self._f(pair).loc[pair["crowns"]["treeID"].astype(int)]
        p = self.model.predict(f.to_numpy()).astype(object)
        p[f["vanished"].to_numpy() > 0] = "LOSS"
        return dict(zip(f.index.astype(int), p))


METHOD = Idea08
