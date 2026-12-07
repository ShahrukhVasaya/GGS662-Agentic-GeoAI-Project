"""Baseline methods (method interface in method.py).

B0  always NONE.
B1  thesis thresholds on the per-crown P95 of returns >= 1.3 m: percent change <= -40 -> LOSS, >= +10 -> GROWTH,
    else NONE; a crown with undefined P95 in either epoch -> NONE. Not tuned.
B2  same metric; the LOSS and GROWTH thresholds are chosen by grid search on the training crowns given to fit()
    (inside each cross-validation fold), maximising the mean of the three per-class recalls.
    Grid: LOSS threshold -90 .. -1 step 1 (pct <= L), GROWTH threshold 0.5 .. 50 step 0.5 (pct >= G).
    Ties: the first maximum in grid order (L ascending, then G ascending).
B3  epoch2-only gradient-boosting classifier (the former probe P1); B4 the same on epoch1 alone (Block 2c).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from method import Method, CLASSES, p95_change_pct


def classify(pct, loss_thr, growth_thr):
    pct = np.asarray(pct, dtype=float)
    out = np.full(pct.shape, "NONE", dtype=object)
    ok = np.isfinite(pct)
    out[ok & (pct <= loss_thr)] = "LOSS"
    out[ok & (pct >= growth_thr)] = "GROWTH"
    return out


class B0(Method):
    name = "B0"

    def predict(self, pair):
        return {int(t): "NONE" for t in pair["crowns"]["treeID"]}


class B1(Method):
    name = "B1"
    loss_thr = -40.0
    growth_thr = 10.0

    def predict(self, pair):
        pct = p95_change_pct(pair)
        return dict(zip(pct.index.astype(int), classify(pct.to_numpy(), self.loss_thr, self.growth_thr)))


LOSS_GRID = np.arange(-90.0, 0.0, 1.0)            # -90 .. -1
GROWTH_GRID = np.arange(0.5, 50.0 + 1e-9, 0.5)    # 0.5 .. 50


class B2(Method):
    name = "B2"

    def __init__(self):
        self.loss_thr = None
        self.growth_thr = None
        self.train_score = None

    def fit(self, pairs, truth):
        pcts, ys = [], []
        for pair in pairs:
            pct = p95_change_pct(pair)
            t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
            ids = [i for i in t.index if i in pct.index]
            pcts.append(pct.loc[ids].to_numpy()); ys.append(t.loc[ids, "true_class"].to_numpy())
        pct = np.concatenate(pcts); y = np.concatenate(ys)
        fin = np.isfinite(pct)
        n = {c: int((y == c).sum()) for c in CLASSES}
        # recall of LOSS(L) = share of LOSS crowns with pct <= L; GROWTH(G) = share with pct >= G;
        # NONE(L, G) = share of NONE crowns with L < pct < G or pct undefined.
        loss_rec = np.array([np.sum(fin & (y == "LOSS") & (pct <= L)) for L in LOSS_GRID]) / n["LOSS"]
        grow_rec = np.array([np.sum(fin & (y == "GROWTH") & (pct >= G)) for G in GROWTH_GRID]) / n["GROWTH"]
        pn = pct[y == "NONE"]; fn = np.isfinite(pn)
        none_le = np.array([np.sum(fn & (pn <= L)) for L in LOSS_GRID])
        none_ge = np.array([np.sum(fn & (pn >= G)) for G in GROWTH_GRID])
        none_rec = (n["NONE"] - none_le[:, None] - none_ge[None, :]) / n["NONE"]
        score = (loss_rec[:, None] + grow_rec[None, :] + none_rec) / 3.0
        i, j = np.unravel_index(int(np.argmax(score)), score.shape)
        self.loss_thr = float(LOSS_GRID[i]); self.growth_thr = float(GROWTH_GRID[j])
        self.train_score = float(score[i, j])
        return self

    def predict(self, pair):
        pct = p95_change_pct(pair)
        return dict(zip(pct.index.astype(int), classify(pct.to_numpy(), self.loss_thr, self.growth_thr)))


METHODS = {"B0": B0, "B1": B1, "B2": B2}


# ---------------------------------------------------------------- one-survey baselines (Block 2c; the former P1)
# B3 epoch2-only and B4 epoch1-only gradient-boosting classifiers: sklearn HistGradientBoostingClassifier
# (random_state=0, class_weight="balanced", other settings default) on per-crown features of ONE epoch plus crown
# area. The features are the P1 features of probes.py (Block 2), computed here from the chosen epoch.

def epoch_features(pair, epoch):
    e = pair[epoch]
    ids = pair["crowns"]["treeID"].astype(int).to_numpy()
    df = pd.DataFrame({"crown_id": e["crown_id"], "hag": e["hag"], "rn": e["return_number"],
                       "nr": e["number_of_returns"]})
    df = df[df["crown_id"] > 0]
    g = df.groupby("crown_id")
    f = pd.DataFrame(index=pd.Index(ids, name="treeID"))
    f["n_any"] = g.size()
    f["n_first"] = df[df["rn"] == 1].groupby("crown_id").size()
    f["n_last"] = df[df["rn"] == df["nr"]].groupby("crown_id").size()
    f["n_single"] = df[df["nr"] == 1].groupby("crown_id").size()
    f = f.fillna(0)
    hi = df[df["hag"] >= 1.3]
    gh = hi.groupby("crown_id")["hag"]
    f["n_ge13"] = gh.size(); f["n_ge13"] = f["n_ge13"].fillna(0)
    for q in (10, 25, 50, 75, 90, 95, 99):
        f[f"p{q}"] = gh.quantile(q / 100, interpolation="linear")
    f["max"] = gh.max(); f["mean"] = gh.mean(); f["std"] = gh.std()
    f["max_all"] = g["hag"].max()
    f["area_m2"] = pair["crowns"].set_index("treeID").geometry.area
    with np.errstate(divide="ignore", invalid="ignore"):
        f["r_ge13_any"] = f["n_ge13"] / f["n_any"]
        f["r_first_any"] = f["n_first"] / f["n_any"]
        f["r_single_any"] = f["n_single"] / f["n_any"]
        f["r_p95_max"] = f["p95"] / f["max"]
        f["r_p50_p95"] = f["p50"] / f["p95"]
        f["r_p25_p95"] = f["p25"] / f["p95"]
        f["dens_any"] = f["n_any"] / f["area_m2"]
        f["dens_ge13"] = f["n_ge13"] / f["area_m2"]
        f["dens_first"] = f["n_first"] / f["area_m2"]
    return f.replace([np.inf, -np.inf], np.nan)


class OneEpochGB(Method):
    epoch = None
    _cache = {}

    def _feats(self, pair):
        k = (id(pair), self.epoch)
        if k not in OneEpochGB._cache:
            OneEpochGB._cache[k] = epoch_features(pair, self.epoch)
        return OneEpochGB._cache[k]

    def fit(self, pairs, truth):
        from sklearn.ensemble import HistGradientBoostingClassifier
        X, y = [], []
        for pair in pairs:
            f = self._feats(pair)
            t = truth[truth["variant"] == pair["variant"]]
            X.append(f.loc[t["treeID"]].to_numpy()); y.append(t["true_class"].to_numpy())
        self.model = HistGradientBoostingClassifier(random_state=0, class_weight="balanced")
        self.model.fit(np.vstack(X), np.concatenate(y))
        return self

    def predict(self, pair):
        f = self._feats(pair).loc[pair["crowns"]["treeID"].astype(int)]
        return dict(zip(f.index.astype(int), self.model.predict(f.to_numpy())))


class B3(OneEpochGB):
    name = "B3"
    epoch = "epoch2"


class B4(OneEpochGB):
    name = "B4"
    epoch = "epoch1"


METHODS_V3 = {"B0": B0, "B1": B1, "B2": B2, "B3": B3, "B4": B4}
