"""Block 6 post hoc baseline B2F+ (exploratory; final/POSTHOC_BASELINE_PLAN.md). DEV only.
B2F+ = B2+ with crown height from FIRST returns only (return_number == 1), no thinning:
  crown height = P95 (numpy 'linear') of first returns >= 1.3 m in the crown, per epoch;
  percent change = 100 * (h2 - h1) / h1 (NaN where either is undefined);
  LOSS / GROWTH thresholds: the B2 grid search, unchanged (baselines.B2 code, here on this percent change);
  vanished-crown rule: b2plus.vanished, unchanged (>= 1 epoch1 return >= 1.3 m and 0 epoch2 returns >= 1.3 m, all
  returns, unthinned), applied after the thresholds, exactly as B2+.
PctPlus is the shared base class (also used by b5plus.B5Plus): subclasses define pct(pair)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from baselines import B2, LOSS_GRID, GROWTH_GRID, classify
from b2plus import vanished
from method import CLASSES, MIN_POINT_HAG, crown_p95


def first_returns(epoch):
    m = epoch["return_number"] == 1
    return {k: v[m] for k, v in epoch.items()}


def first_return_p95(epoch, ids):
    return crown_p95(first_returns(epoch), ids, MIN_POINT_HAG)


class PctPlus(B2):
    """B2 grid search and B2+ vanished rule on a subclass-defined percent change."""
    name = "PctPlus"

    def pct(self, pair):
        raise NotImplementedError

    def fit(self, pairs, truth):
        # same code as baselines.B2.fit, with self.pct in place of method.p95_change_pct
        pcts, ys = [], []
        for pair in pairs:
            pct = self.pct(pair)
            t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
            ids = [i for i in t.index if i in pct.index]
            pcts.append(pct.loc[ids].to_numpy()); ys.append(t.loc[ids, "true_class"].to_numpy())
        pct = np.concatenate(pcts); y = np.concatenate(ys)
        fin = np.isfinite(pct)
        n = {c: int((y == c).sum()) for c in CLASSES}
        loss_rec = np.array([np.sum(fin & (y == "LOSS") & (pct <= L)) for L in LOSS_GRID]) / n["LOSS"]
        grow_rec = np.array([np.sum(fin & (y == "GROWTH") & (pct >= G)) for G in GROWTH_GRID]) / n["GROWTH"]
        pn = pct[y == "NONE"]; fn = np.isfinite(pn)
        none_le = np.array([np.sum(fn & (pn <= L)) for L in LOSS_GRID])
        none_ge = np.array([np.sum(fn & (pn >= G)) for G in GROWTH_GRID])
        none_rec = (n["NONE"] - none_le[:, None] - none_ge[None, :]) / n["NONE"]
        score = (loss_rec[:, None] + grow_rec[None, :] + none_rec) / 3.0
        i, j = np.unravel_index(int(np.argmax(score)), score.shape)
        self.loss_thr = float(LOSS_GRID[i]); self.growth_thr = float(GROWTH_GRID[j])
        self.train_score_b2 = float(score[i, j])
        # training score with the vanished rule applied (as b2plus.B2Plus.fit)
        hits = {c: 0 for c in CLASSES}; nn = {c: 0 for c in CLASSES}
        for pair in pairs:
            t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
            pred = self.predict(pair)
            for c in CLASSES:
                yc = t.index[t["true_class"] == c]
                nn[c] += len(yc); hits[c] += sum(pred[int(i)] == c for i in yc)
        self.train_score = float(np.mean([hits[c] / nn[c] for c in CLASSES]))
        return self

    def predict(self, pair):
        pct = self.pct(pair)
        out = dict(zip(pct.index.astype(int), classify(pct.to_numpy(), self.loss_thr, self.growth_thr)))
        v = vanished(pair)
        for i in v.index[v.to_numpy()]:
            out[int(i)] = "LOSS"
        return out


_CACHE = {}


class B2FPlus(PctPlus):
    name = "B2F+"

    def pct(self, pair):
        k = (id(pair), "b2f")
        if k not in _CACHE:
            ids = pair["crowns"]["treeID"].to_numpy()
            a = first_return_p95(pair["epoch1"], ids); b = first_return_p95(pair["epoch2"], ids)
            _CACHE[k] = 100.0 * (b["P95"] - a["P95"]) / a["P95"]
        return _CACHE[k]


METHOD = B2FPlus
