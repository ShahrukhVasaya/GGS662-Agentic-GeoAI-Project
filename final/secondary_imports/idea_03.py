"""Idea 03: noise-aware thresholds on the density-matched P95 change.
For every crown, the epoch2 returns are subsampled R times to the epoch1 return count n1; the median of the
subsample P95 is the matched epoch2 height and the spread (std) of the subsample P95 estimates how noisy the epoch1
P95 itself is at that sample size (sd_pct, in percent of the epoch1 P95). A crown is called
    GROWTH if pct >= g0 + kg * sd_pct,   LOSS if pct <= -(l0 + kl * sd_pct),   else NONE,
plus the idea_01 vanished-crown rule. (g0, kg) and (l0, kl) are tuned by grid search on the training folds; the score
separates into a LOSS side and a GROWTH side, so each side is tuned on its own."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import pandas as pd
from method import Method, CLASSES
from idea_02 import crown_values

R = 200
_CACHE = {}
G0 = np.arange(0.0, 15.01, 0.5)
K = np.arange(0.0, 3.01, 0.1)


def matched_stats(v2, n1, rng, q=95, reps=R):
    n2 = len(v2)
    if n2 == 0 or n1 == 0:
        return np.nan, np.nan
    if n1 >= n2:
        return float(np.percentile(v2, q)), 0.0
    idx = np.argsort(rng.random((reps, n2)), axis=1)[:, :n1]
    p = np.percentile(v2[idx], q, axis=1)
    return float(np.median(p)), float(np.std(p))


def noise_table(pair):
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
        p2m, sd = matched_stats(b, len(a), rng)
        rows.append((i, len(a), len(b), p1, p2m, sd))
    df = pd.DataFrame(rows, columns=["treeID", "n1", "n2", "P95_1", "P95_2m", "sd"]).set_index("treeID")
    df["pct"] = 100.0 * (df["P95_2m"] - df["P95_1"]) / df["P95_1"]
    df["sd_pct"] = 100.0 * df["sd"] / df["P95_1"]
    _CACHE[k] = df
    return df


def tune_side(s, y, cls):
    """s: signed change (positive = towards cls). Returns best (a, k, value) of recall(cls) - NONE false calls / nN."""
    pct, sd = s
    fin = np.isfinite(pct) & np.isfinite(sd)
    nC = (y == cls).sum(); nN = (y == "NONE").sum()
    best = (-np.inf, 0.0, 0.0)
    for a in G0:
        for k in K:
            call = fin & (pct >= a + k * sd)
            v = np.sum(call & (y == cls)) / nC - np.sum(call & (y == "NONE")) / nN
            if v > best[0] + 1e-12:
                best = (v, float(a), float(k))
    return best


class Idea(Method):
    name = "idea_03"

    def fit(self, pairs, truth):
        P, S, Y = [], [], []
        for pair in pairs:
            d = noise_table(pair)
            t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
            P.append(d.loc[t.index, "pct"].to_numpy()); S.append(d.loc[t.index, "sd_pct"].to_numpy())
            Y.append(t["true_class"].to_numpy())
        pct, sd, y = np.concatenate(P), np.concatenate(S), np.concatenate(Y)
        vg, self.g0, self.kg = tune_side((pct, sd), y, "GROWTH")
        vl, self.l0, self.kl = tune_side((-pct, sd), y, "LOSS")
        self.train_score = (1 + vg + vl) / 3
        self.loss_thr = (self.l0, self.kl); self.growth_thr = (self.g0, self.kg)
        return self

    def predict(self, pair):
        d = noise_table(pair)
        pct = d["pct"].to_numpy(); sd = d["sd_pct"].to_numpy()
        fin = np.isfinite(pct) & np.isfinite(sd)
        out = np.full(len(d), "NONE", dtype=object)
        out[fin & (pct >= self.g0 + self.kg * sd)] = "GROWTH"
        out[fin & (-pct >= self.l0 + self.kl * sd)] = "LOSS"
        out[(d["n1"].to_numpy() > 0) & (d["n2"].to_numpy() == 0)] = "LOSS"
        return dict(zip(d.index.astype(int), out))
