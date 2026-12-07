"""Idea 02: density-matched P95 change (plus the idea_01 vanished-crown rule).
The P95 of a sparse sample is biased low relative to the P95 of a dense sample of the same canopy, and the bias grows
as the epoch1 return count falls. Here the epoch2 P95 is replaced by the median, over R random draws, of the P95 of
n1 epoch2 returns (n1 = epoch1 return count >= 1.3 m in the crown), so both epochs are measured at the same sample
size. Thresholds tuned as in B2 on the matched percent change (inside each CV fold)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import pandas as pd
from method import Method, CLASSES, MIN_POINT_HAG, crown_p95
from baselines import classify, LOSS_GRID, GROWTH_GRID

R = 64
_CACHE = {}


def crown_values(epoch, min_hag=MIN_POINT_HAG):
    tid = epoch["crown_id"]; hv = epoch["hag"]
    m = (tid > 0) & (hv >= min_hag)
    t, z = tid[m], hv[m]
    o = np.argsort(t, kind="stable"); t, z = t[o], z[o]
    ids, start, cnt = np.unique(t, return_index=True, return_counts=True)
    return {int(i): z[s:s + n] for i, s, n in zip(ids, start, cnt)}


def matched_p95(v2, n1, rng, q=95, reps=R):
    """Median over reps of the q-th percentile of n1 values drawn without replacement from v2."""
    n2 = len(v2)
    if n2 == 0 or n1 == 0:
        return np.nan
    if n1 >= n2:
        return float(np.percentile(v2, q))
    idx = np.argsort(rng.random((reps, n2)), axis=1)[:, :n1]
    return float(np.median(np.percentile(v2[idx], q, axis=1)))


def matched_table(pair):
    k = id(pair)
    if k in _CACHE:
        return _CACHE[k]
    ids = sorted(int(i) for i in pair["crowns"]["treeID"])
    v1 = crown_values(pair["epoch1"]); v2 = crown_values(pair["epoch2"])
    rng = np.random.default_rng(12345)
    rows = []
    for i in ids:
        a = v1.get(i, np.empty(0)); b = v2.get(i, np.empty(0))
        p1 = float(np.percentile(a, 95)) if len(a) else np.nan
        p2m = matched_p95(b, len(a), rng)
        rows.append((i, len(a), len(b), p1, p2m))
    df = pd.DataFrame(rows, columns=["treeID", "n1", "n2", "P95_1", "P95_2m"]).set_index("treeID")
    df["pct"] = 100.0 * (df["P95_2m"] - df["P95_1"]) / df["P95_1"]
    _CACHE[k] = df
    return df


def tune(pct, y):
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
    return float(LOSS_GRID[i]), float(GROWTH_GRID[j]), float(score[i, j])


class Idea(Method):
    name = "idea_02"

    def fit(self, pairs, truth):
        pcts, ys = [], []
        for pair in pairs:
            d = matched_table(pair)
            t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
            pcts.append(d.loc[t.index, "pct"].to_numpy()); ys.append(t["true_class"].to_numpy())
        self.loss_thr, self.growth_thr, self.train_score = tune(np.concatenate(pcts), np.concatenate(ys))
        return self

    def predict(self, pair):
        d = matched_table(pair)
        out = classify(d["pct"].to_numpy(), self.loss_thr, self.growth_thr)
        out[(d["n1"].to_numpy() > 0) & (d["n2"].to_numpy() == 0)] = "LOSS"
        return dict(zip(d.index.astype(int), out))
