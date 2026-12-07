"""Idea 08: spatially local maximum-likelihood scaling.
idea_05 compares each epoch1 return with the height profile of the whole crown, so the spread of heights across the
crown (a dome is low at the edge and high in the centre) is counted as noise. Here each epoch1 return is compared with
the dense epoch2 returns of the same crown within R_NB = 0.75 m horizontally (up to K_NB nearest): their log heights
give a local kernel density (bandwidth BW_LOC). The per-return density is a mixture
    0.75 * local + 0.23 * crown-wide (as idea_05) + 0.02 uniform,
truncated at 1.3 m the same way, and the crown's log-likelihood over a grid of d (epoch2 = exp(d) * epoch1) gives the
posterior median change and sd. Returns with fewer than 3 neighbours use the crown-wide density only.
Classification and tuning as idea_05 (noise-aware thresholds), plus the vanished-crown rule."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.special import ndtr
from method import MIN_POINT_HAG
from idea_04 import Idea as _Idea04

DGRID = np.arange(-1.6, 0.6001, 0.005)
STEP = 0.005
EPS = 0.02
W_LOC, W_CROWN = 0.75, 0.23
R_NB, K_NB, BW_LOC = 0.75, 48, 0.06
_CACHE = {}


def crown_points(epoch, min_hag):
    tid = epoch["crown_id"]; hv = epoch["hag"]
    m = (tid > 0) & (hv >= min_hag)
    t, x, y, z = tid[m], epoch["x"][m], epoch["y"][m], hv[m]
    o = np.argsort(t, kind="stable"); t, x, y, z = t[o], x[o], y[o], z[o]
    ids, start, cnt = np.unique(t, return_index=True, return_counts=True)
    return {int(i): (x[s:s + n], y[s:s + n], z[s:s + n]) for i, s, n in zip(ids, start, cnt)}


def crown_density(ub, lo, hi):
    edges = np.arange(lo, hi + STEP, STEP); centers = 0.5 * (edges[1:] + edges[:-1])
    h, _ = np.histogram(ub, bins=edges)
    s = np.std(ub); iqr = np.subtract(*np.percentile(ub, [75, 25])) / 1.34
    bw = max(0.02, 0.9 * min(s, iqr if iqr > 0 else s) * len(ub) ** -0.2)
    kx = np.arange(-4 * bw, 4 * bw + STEP, STEP); ker = np.exp(-0.5 * (kx / bw) ** 2); ker /= ker.sum()
    dens = np.convolve(h.astype(float), ker, mode="same"); dens = dens / (dens.sum() * STEP)
    cdf = np.concatenate([[0.0], np.cumsum(dens) * STEP])
    return edges, centers, dens, cdf


def local_ml(p1, p2):
    """p1: epoch1 (x, y, z >= 1.3); p2: epoch2 (x, y, z >= 0.5) of one crown. Returns (d_median, d_sd)."""
    x1, y1, z1 = p1; x2, y2, z2 = p2
    ua = np.log(z1); ub = np.log(z2)
    lo = np.log(0.5) - 0.2; hi = max(ub.max(), ua.max() - DGRID[0]) + 0.2
    unif = EPS / (hi - lo)
    edges, centers, dens, cdf = crown_density(ub, lo, hi)
    cut = np.log(MIN_POINT_HAG)
    U = ua[None, :] + DGRID[:, None]                                   # G x n1
    f_crown = np.interp(U, centers, dens, left=0.0, right=0.0)
    s_crown = 1.0 - np.interp(cut + DGRID, edges, cdf)                 # G
    tree = cKDTree(np.c_[x2, y2])
    k = min(K_NB, len(z2))
    dist, idx = tree.query(np.c_[x1, y1], k=k, distance_upper_bound=R_NB)
    dist = dist.reshape(len(z1), -1); idx = idx.reshape(len(z1), -1)
    ok = np.isfinite(dist)
    nnb = ok.sum(axis=1)
    V = np.where(ok, ub[np.minimum(idx, len(ub) - 1)], np.nan)        # n1 x k
    use = nnb >= 3
    f_loc = np.zeros_like(U); s_loc = np.ones_like(U)
    if use.any():
        Vu = V[use]; cnt = nnb[use]
        diff = (U[:, use, None] - Vu[None, :, :]) / BW_LOC             # G x m x k
        kern = np.where(np.isfinite(diff), np.exp(-0.5 * diff ** 2), 0.0) / (BW_LOC * np.sqrt(2 * np.pi))
        f_loc[:, use] = kern.sum(axis=2) / cnt[None, :]
        sv = np.where(np.isfinite(Vu)[None, :, :], ndtr((Vu[None, :, :] - (cut + DGRID)[:, None, None]) / BW_LOC), 0.0)
        s_loc[:, use] = sv.sum(axis=2) / cnt[None, :]
    wl = np.where(use, W_LOC, 0.0)[None, :]
    wc = np.where(use, W_CROWN, 1.0 - EPS)[None, :]
    f = wl * f_loc + wc * f_crown + unif
    s = wl * s_loc + wc * s_crown[:, None] + EPS
    ll = (np.log(f) - np.log(np.clip(s, 1e-9, None))).sum(axis=1)
    w = np.exp(ll - ll.max()); w /= w.sum()
    med = float(np.interp(0.5, np.cumsum(w), DGRID))
    mean = float((w * DGRID).sum()); sd = float(np.sqrt((w * (DGRID - mean) ** 2).sum()))
    return med, sd


def local_table(pair):
    k = id(pair)
    if k in _CACHE:
        return _CACHE[k]
    ids = sorted(int(i) for i in pair["crowns"]["treeID"])
    c1 = crown_points(pair["epoch1"], MIN_POINT_HAG)
    c2 = crown_points(pair["epoch2"], 0.0)
    rows = []
    for i in ids:
        p1 = c1.get(i); p2 = c2.get(i)
        n1 = 0 if p1 is None else len(p1[2])
        n2 = 0 if p2 is None else int((p2[2] >= MIN_POINT_HAG).sum())
        if n1 == 0 or n2 == 0:
            d, sd = np.nan, np.nan
        else:
            d, sd = local_ml(p1, p2)
        rows.append((i, n1, n2, 100 * d, 100 * sd))
    df = pd.DataFrame(rows, columns=["treeID", "n1", "n2", "pct", "sd_pct"]).set_index("treeID")
    _CACHE[k] = df
    return df


class Idea(_Idea04):
    name = "idea_08"
    table = staticmethod(local_table)
