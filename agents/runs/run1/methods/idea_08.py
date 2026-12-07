"""Idea 08: idea 07's classifier with a recall-tuned decision rule.
Idea 07's classifier called GROWTH too rarely (NONE recall 0.966, GROWTH 0.857): the argmax of its probabilities is
not the rule that maximises the mean of the three recalls. Inside fit(), out-of-fold class probabilities are produced
for the training crowns by an inner cross-validation over their dev_fold values (3 inner folds); multiplicative
weights for LOSS and GROWTH (grid 0.25 .. 8, log-spaced) are chosen to maximise the mean recall on those out-of-fold
probabilities. The final model is refit on all training crowns and predicts argmax(weight * probability). Features,
model settings and removal rule as in idea 07."""
from __future__ import annotations
import numpy as np
from methods.idea_07 import feats
from method import Method, CLASSES

W_GRID = np.exp(np.linspace(np.log(0.25), np.log(8.0), 21))


def make_model():
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(random_state=0, class_weight="balanced", max_depth=3,
                                          max_iter=200, learning_rate=0.05)


def mean_recall(y, p):
    return np.mean([np.mean(p[y == c] == c) for c in CLASSES])


class Idea08(Method):
    name = "idea_08_gb_recall_tuned"

    def fit(self, pairs, truth):
        pair = pairs[0]
        ids, X, forced = feats(pair)
        t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
        pos = {int(i): k for k, i in enumerate(ids)}
        k = np.array([pos[int(i)] for i in t.index])
        Xt, y, ft, folds = X[k], t["true_class"].to_numpy(), forced[k], t["dev_fold"].to_numpy()
        P = np.zeros((len(y), 3))
        for f in np.unique(folds):
            tr, te = folds != f, folds == f
            m = make_model().fit(Xt[tr], y[tr])
            P[te] = m.predict_proba(Xt[te])[:, [list(m.classes_).index(c) for c in CLASSES]]
        best = (-1, 1.0, 1.0)
        for wl in W_GRID:
            for wg in W_GRID:
                pred = np.array(CLASSES, dtype=object)[np.argmax(P * np.array([1.0, wl, wg]), axis=1)]
                for j, fv in enumerate(ft):
                    if fv is not None:
                        pred[j] = fv
                s = mean_recall(y, pred)
                if s > best[0] + 1e-12:
                    best = (s, wl, wg)
        self.train_score, self.w_loss, self.w_growth = best
        self.model = make_model().fit(Xt, y)
        return self

    def predict(self, pair):
        ids, X, forced = feats(pair)
        P = self.model.predict_proba(X)[:, [list(self.model.classes_).index(c) for c in CLASSES]]
        p = np.array(CLASSES, dtype=object)[np.argmax(P * np.array([1.0, self.w_loss, self.w_growth]), axis=1)]
        for j, f in enumerate(forced):
            if f is not None:
                p[j] = f
        return dict(zip(ids.astype(int), p))


METHOD = Idea08
