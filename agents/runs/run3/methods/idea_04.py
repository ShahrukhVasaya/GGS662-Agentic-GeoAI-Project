"""Idea 04: multi-quantile scale change, density matched, with noise-aware thresholds.
Growth and loss act roughly as a common scaling of the crown's height profile, so the log ratio epoch2/epoch1 is about
the same at P50, P75, P90, P95 and P99. Taking the median of the five log ratios averages away part of the sampling
noise that a single P95 carries. Per crown, epoch2 is subsampled R times to n1 returns; in each draw
stat = 100 * median_q log(Q2_q / Q1_q); the crown's change is the median over draws and its noise sd the std over
draws. Classification and tuning exactly as idea_03 (GROWTH if c >= g0 + kg*sd, LOSS if -c >= l0 + kl*sd, else NONE),
plus the vanished-crown rule."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import pandas as pd
from method import Method
from idea_02 import crown_values
from idea_03 import tune_side

R = 200
QS = np.array([50, 75, 90, 95, 99])
_CACHE = {}


def mq_stats(a, b, rng, reps=R):
    n1, n2 = len(a), len(b)
    if n1 == 0 or n2 == 0:
        return np.nan, np.nan
    q1 = np.percentile(a, QS)
    if n1 >= n2:
        return float(100 * np.median(np.log(np.percentile(b, QS) / q1))), 0.0
    idx = np.argsort(rng.random((reps, n2)), axis=1)[:, :n1]
    q2 = np.percentile(b[idx], QS, axis=1).T            # reps x len(QS)
    s = 100 * np.median(np.log(q2 / q1[None, :]), axis=1)
    return float(np.median(s)), float(np.std(s))


def mq_table(pair):
    k = id(pair)
    if k in _CACHE:
        return _CACHE[k]
    ids = sorted(int(i) for i in pair["crowns"]["treeID"])
    v1 = crown_values(pair["epoch1"]); v2 = crown_values(pair["epoch2"])
    rng = np.random.default_rng(12345)
    rows = []
    for i in ids:
        a = v1.get(i, np.empty(0)); b = v2.get(i, np.empty(0))
        c, sd = mq_stats(a, b, rng)
        rows.append((i, len(a), len(b), c, sd))
    df = pd.DataFrame(rows, columns=["treeID", "n1", "n2", "pct", "sd_pct"]).set_index("treeID")
    _CACHE[k] = df
    return df


class Idea(Method):
    name = "idea_04"
    table = staticmethod(mq_table)

    def fit(self, pairs, truth):
        P, S, Y = [], [], []
        for pair in pairs:
            d = self.table(pair)
            t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
            P.append(d.loc[t.index, "pct"].to_numpy()); S.append(d.loc[t.index, "sd_pct"].to_numpy())
            Y.append(t["true_class"].to_numpy())
        pct, sd, y = np.concatenate(P), np.concatenate(S), np.concatenate(Y)
        vg, self.g0, self.kg = tune_side((pct, sd), y, "GROWTH")
        vl, self.l0, self.kl = tune_side((-pct, sd), y, "LOSS")
        self.train_score = float((1 + vg + vl) / 3)
        self.loss_thr = (self.l0, self.kl); self.growth_thr = (self.g0, self.kg)
        return self

    def predict(self, pair):
        d = self.table(pair)
        pct = d["pct"].to_numpy(); sd = d["sd_pct"].to_numpy()
        fin = np.isfinite(pct) & np.isfinite(sd)
        out = np.full(len(d), "NONE", dtype=object)
        out[fin & (pct >= self.g0 + self.kg * sd)] = "GROWTH"
        out[fin & (-pct >= self.l0 + self.kl * sd)] = "LOSS"
        out[(d["n1"].to_numpy() > 0) & (d["n2"].to_numpy() == 0)] = "LOSS"
        return dict(zip(d.index.astype(int), out))
