"""Idea 07: idea_06 classifier with decision weights tuned for the mean of the per-class recalls.
idea_06 called only 5.5 % of NONE crowns changed but missed 19 % of GROWTH: its argmax decision is tuned to
log-loss, not to the primary score. Here the training folds are split again by their dev_fold (inner CV), the
inner out-of-fold class probabilities are collected, and multiplicative class weights (w_LOSS, w_GROWTH; w_NONE = 1)
are chosen on a log grid to maximise the mean of the three recalls of argmax(w * p). The final model is refit on all
training crowns and predicts with those weights. Features, model and vanished-crown rule as idea_06."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from method import CLASSES
from idea_03 import noise_table
from idea_06 import Idea as _Idea06, change_features

LOGW = np.arange(-2.0, 2.0001, 0.1)


def mean_recall(y, pred):
    return np.mean([np.mean(pred[y == c] == c) for c in CLASSES])


class Idea(_Idea06):
    name = "idea_07"

    def fit(self, pairs, truth):
        pair = pairs[0]
        f = change_features(pair)
        t = truth[truth["variant"] == pair["variant"]]
        X = f.loc[t["treeID"]].to_numpy(); y = t["true_class"].to_numpy(); folds = t["dev_fold"].to_numpy()
        P = np.zeros((len(y), 3))
        for k in np.unique(folds):
            tr, te = folds != k, folds == k
            m = self._model().fit(X[tr], y[tr])
            pr = m.predict_proba(X[te])
            P[np.ix_(te, [CLASSES.index(c) for c in m.classes_])] = pr
        best = (-1, 0.0, 0.0)
        cls = np.array(CLASSES, dtype=object)
        for a in LOGW:
            for b in LOGW:
                w = np.exp([0.0, a, b])                      # NONE, LOSS, GROWTH
                v = mean_recall(y, cls[np.argmax(P * w, axis=1)])
                if v > best[0] + 1e-12:
                    best = (v, a, b)
        self.train_score, wl, wg = best
        self.w = np.exp([0.0, wl, wg])
        self.loss_thr, self.growth_thr = float(wl), float(wg)
        self.model = self._model().fit(X, y)
        return self

    def predict(self, pair):
        f = change_features(pair)
        pr = self.model.predict_proba(f.to_numpy())
        P = np.zeros((len(f), 3)); P[:, [CLASSES.index(c) for c in self.model.classes_]] = pr
        out = np.array(CLASSES, dtype=object)[np.argmax(P * self.w, axis=1)]
        out[(f["n1"].to_numpy() > 0) & (noise_table(pair)["n2"].to_numpy() == 0)] = "LOSS"
        return dict(zip(f.index.astype(int), out))
