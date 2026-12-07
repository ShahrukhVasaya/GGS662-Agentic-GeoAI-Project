"""Idea 05: maximum-likelihood height scaling of the sparse epoch1 against the dense epoch2 profile.
Instead of comparing one summary statistic, every epoch1 return is used: the dense epoch2 returns of the crown (all
returns >= 0.5 m) give a smoothed density of log height f2(u). If the crown changed by a factor s = exp(d)
(epoch2 = s * epoch1), the epoch1 log heights follow f2(u + d), truncated to epoch1 heights >= 1.3 m. The
log-likelihood of the epoch1 returns is evaluated on a grid of d; with a flat prior the posterior median of d is the
change estimate and the posterior sd its noise. This uses all n1 points and the shape of the whole profile, which
should help most where n1 is small. Classification and tuning as idea_03 (on pct = 100*d and sd = 100*sd_d), plus the
vanished-crown rule."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import pandas as pd
from method import Method, MIN_POINT_HAG
from idea_03 import tune_side
from idea_04 import Idea as _Idea04

DGRID = np.arange(-1.6, 0.6001, 0.005)          # d = log scale factor epoch2/epoch1
STEP = 0.005
EPS = 0.02                                       # uniform floor share
_CACHE = {}


def crown_all_values(epoch, min_hag):
    tid = epoch["crown_id"]; hv = epoch["hag"]
    m = (tid > 0) & (hv >= min_hag)
    t, z = tid[m], hv[m]
    o = np.argsort(t, kind="stable"); t, z = t[o], z[o]
    ids, start, cnt = np.unique(t, return_index=True, return_counts=True)
    return {int(i): z[s:s + n] for i, s, n in zip(ids, start, cnt)}


def ml_scale(a, b_all):
    """a: epoch1 heights >= 1.3; b_all: epoch2 heights >= 0.5. Returns (d_median, d_sd)."""
    if len(a) == 0 or len(b_all) == 0:
        return np.nan, np.nan
    ub = np.log(b_all); ua = np.log(a)
    lo = np.log(0.5) - 0.2; hi = max(ub.max(), ua.max() - DGRID[0]) + 0.2
    edges = np.arange(lo, hi + STEP, STEP); centers = 0.5 * (edges[1:] + edges[:-1])
    h, _ = np.histogram(ub, bins=edges)
    s = np.std(ub); iqr = np.subtract(*np.percentile(ub, [75, 25])) / 1.34
    bw = max(0.02, 0.9 * min(s, iqr if iqr > 0 else s) * len(ub) ** -0.2)
    kx = np.arange(-4 * bw, 4 * bw + STEP, STEP); ker = np.exp(-0.5 * (kx / bw) ** 2); ker /= ker.sum()
    dens = np.convolve(h.astype(float), ker, mode="same")
    dens = dens / (dens.sum() * STEP)
    dens = (1 - EPS) * dens + EPS / (hi - lo)
    cdf = np.concatenate([[0.0], np.cumsum(dens) * STEP])            # at edges
    cut = np.log(MIN_POINT_HAG)
    # epoch1 log height u1 -> epoch2 log height u1 + d
    U = ua[None, :] + DGRID[:, None]
    ll = np.log(np.interp(U, centers, dens, left=EPS / (hi - lo), right=EPS / (hi - lo))).sum(axis=1)
    surv = 1.0 - np.interp(cut + DGRID, edges, cdf)
    ll -= len(ua) * np.log(np.clip(surv, 1e-9, None))
    w = np.exp(ll - ll.max()); w /= w.sum()
    c = np.cumsum(w)
    med = float(np.interp(0.5, c, DGRID))
    mean = float((w * DGRID).sum()); sd = float(np.sqrt((w * (DGRID - mean) ** 2).sum()))
    return med, sd


def ml_table(pair):
    k = id(pair)
    if k in _CACHE:
        return _CACHE[k]
    ids = sorted(int(i) for i in pair["crowns"]["treeID"])
    v1 = crown_all_values(pair["epoch1"], MIN_POINT_HAG)
    v2 = crown_all_values(pair["epoch2"], MIN_POINT_HAG)
    v2all = crown_all_values(pair["epoch2"], 0.0)
    rows = []
    for i in ids:
        a = v1.get(i, np.empty(0)); b = v2all.get(i, np.empty(0))
        n2 = len(v2.get(i, np.empty(0)))
        d, sd = ml_scale(a, b) if n2 > 0 else (np.nan, np.nan)
        rows.append((i, len(a), n2, 100 * d, 100 * sd))
    df = pd.DataFrame(rows, columns=["treeID", "n1", "n2", "pct", "sd_pct"]).set_index("treeID")
    _CACHE[k] = df
    return df


class Idea(_Idea04):
    name = "idea_05"
    table = staticmethod(ml_table)
