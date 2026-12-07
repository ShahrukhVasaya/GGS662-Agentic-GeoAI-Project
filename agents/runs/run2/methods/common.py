"""Shared per-crown helpers for the idea methods (read only the pair data)."""
from __future__ import annotations
import numpy as np, pandas as pd

def crown_heights(epoch, min_hag=1.3):
    """dict treeID -> sorted array of hag (>= min_hag) for returns inside crowns."""
    tid = epoch["crown_id"]; hv = epoch["hag"]
    m = (tid > 0) & (hv >= min_hag)
    t, z = tid[m], hv[m]
    o = np.lexsort((z, t)); t, z = t[o], z[o]
    ids, start, cnt = np.unique(t, return_index=True, return_counts=True)
    return {int(i): z[s:s + n] for i, s, n in zip(ids, start, cnt)}


def crown_counts(epoch, ids, min_hag=1.3):
    tid = epoch["crown_id"]; m = (tid > 0) & (epoch["hag"] >= min_hag)
    c = pd.Series(tid[m]).value_counts()
    return c.reindex(pd.Index(np.asarray(ids, dtype=int))).fillna(0).astype(int)


def spatial_logratios(pair, K=5, first_only=True, min_hag=1.3):
    """Per epoch1 return (>= min_hag, inside a crown; first returns only if first_only): log of the median of the K
    nearest epoch2 heights (same return filter, hag >= 0.5) minus log of the epoch1 height.
    Returns DataFrame crown_id, r, h1."""
    from scipy.spatial import cKDTree
    e1, e2 = pair["epoch1"], pair["epoch2"]
    m2 = np.ones(len(e2["hag"]), bool)
    if first_only:
        m2 &= e2["return_number"] == 1
    tr = cKDTree(np.c_[e2["x"][m2], e2["y"][m2]]); h2 = e2["hag"][m2]
    m1 = (e1["crown_id"] > 0) & (e1["hag"] >= min_hag)
    if first_only:
        m1 &= e1["return_number"] == 1
    d, i = tr.query(np.c_[e1["x"][m1], e1["y"][m1]], k=K)
    if K == 1:
        i = i[:, None]
    ref = np.median(np.log(h2[i]), axis=1)
    return pd.DataFrame({"crown_id": e1["crown_id"][m1], "r": ref - np.log(e1["hag"][m1]), "h1": e1["hag"][m1]})


def spatial_change_pct(pair, K=5, first_only=True):
    """Per-crown percent change from the median spatially matched log ratio; falls back to all returns when a crown
    has no epoch1 first return >= 1.3 m; NaN where epoch1 has no return >= 1.3 m."""
    ids = pair["crowns"]["treeID"].astype(int).to_numpy()
    a = spatial_logratios(pair, K, first_only).groupby("crown_id")["r"].median()
    if first_only:
        b = spatial_logratios(pair, K, False).groupby("crown_id")["r"].median()
        a = a.combine_first(b)
    return 100.0 * (np.exp(a.reindex(pd.Index(ids, name="treeID"))) - 1.0)


LOSS_GRID = np.arange(-90.0, 0.0, 1.0)
GROWTH_GRID = np.arange(0.5, 50.0 + 1e-9, 0.5)


def tune_thresholds(pct, y, loss_grid=LOSS_GRID, growth_grid=GROWTH_GRID):
    """B2-style grid search (mean of three recalls; NaN pct counts as NONE). Returns (L, G, score)."""
    pct = np.asarray(pct, float); y = np.asarray(y, object); fin = np.isfinite(pct)
    n = {c: max(int((y == c).sum()), 1) for c in ("NONE", "LOSS", "GROWTH")}
    lr = np.array([np.sum(fin & (y == "LOSS") & (pct <= L)) for L in loss_grid]) / n["LOSS"]
    gr = np.array([np.sum(fin & (y == "GROWTH") & (pct >= G)) for G in growth_grid]) / n["GROWTH"]
    pn = pct[y == "NONE"]; fn = np.isfinite(pn)
    nle = np.array([np.sum(fn & (pn <= L)) for L in loss_grid]); nge = np.array([np.sum(fn & (pn >= G)) for G in growth_grid])
    nr = (int((y == "NONE").sum()) - nle[:, None] - nge[None, :]) / n["NONE"]
    sc = (lr[:, None] + gr[None, :] + nr) / 3.0
    i, j = np.unravel_index(int(np.argmax(sc)), sc.shape)
    return float(loss_grid[i]), float(growth_grid[j]), float(sc[i, j])


def classify(pct, L, G):
    pct = np.asarray(pct, float); out = np.full(pct.shape, "NONE", dtype=object); ok = np.isfinite(pct)
    out[ok & (pct <= L)] = "LOSS"; out[ok & (pct >= G)] = "GROWTH"
    return out


_CACHE = {}


def cached(key, pair, fn):
    k = (id(pair), key)
    if k not in _CACHE:
        _CACHE[k] = fn(pair)
    return _CACHE[k]


def spatial_stats(pair, K=5):
    """Per-crown median log ratio m, robust standard error se (1.2533*1.4826*MAD/sqrt(n), floored) and n, from the
    first-return spatial matching, falling back to all returns where a crown has no first return."""
    ids = pd.Index(pair["crowns"]["treeID"].astype(int).to_numpy(), name="treeID")
    def agg(df):
        g = df.groupby("crown_id")["r"]
        m = g.median(); n = g.size()
        mad = df.assign(a=(df["r"] - df["crown_id"].map(m)).abs()).groupby("crown_id")["a"].median()
        return pd.DataFrame({"m": m, "n": n, "mad": mad})
    a = agg(spatial_logratios(pair, K, True)); b = agg(spatial_logratios(pair, K, False))
    s = a.combine_first(b).reindex(ids)
    s["se"] = 1.2533 * 1.4826 * np.maximum(s["mad"], 0.01) / np.sqrt(s["n"])
    return s


MODE_GRID = np.arange(-1.6, 0.8, 0.002)   # log-ratio grid (about -80 % .. +123 %)


def kde_mode(v, bw, cap=3000):
    v = np.asarray(v, float)
    if len(v) == 0:
        return np.nan
    if len(v) > cap:
        v = np.random.default_rng(0).choice(v, cap, replace=False)
    dens = np.exp(-0.5 * ((MODE_GRID[:, None] - v[None, :]) / bw) ** 2).sum(1)
    return float(MODE_GRID[int(np.argmax(dens))])


def pooled_neighbor_ratios(pair, K=10, first_only=True, min_hag=1.3):
    """dict crown_id -> pooled array of log(h2_j) - log(h1_i) over each epoch1 return i (>= min_hag) and its K nearest
    epoch2 returns j (first returns matched to first returns when first_only)."""
    from scipy.spatial import cKDTree
    e1, e2 = pair["epoch1"], pair["epoch2"]
    m2 = (e2["return_number"] == 1) if first_only else np.ones(len(e2["hag"]), bool)
    m1 = (e1["crown_id"] > 0) & (e1["hag"] >= min_hag)
    if first_only:
        m1 &= e1["return_number"] == 1
    tr = cKDTree(np.c_[e2["x"][m2], e2["y"][m2]]); h2 = e2["hag"][m2]
    _, i = tr.query(np.c_[e1["x"][m1], e1["y"][m1]], k=K)
    L = np.log(h2[i]) - np.log(e1["hag"][m1])[:, None]
    c = e1["crown_id"][m1]; o = np.argsort(c, kind="stable"); c, L = c[o], L[o]
    ids, st, cn = np.unique(c, return_index=True, return_counts=True)
    return {int(t): L[s:s + n].ravel() for t, s, n in zip(ids, st, cn)}


def pooled_mode_logratio(pair, K=10, bw=0.05):
    """Per-crown KDE mode of the pooled neighbour log ratios (first returns; all returns as fallback)."""
    ids = pair["crowns"]["treeID"].astype(int).to_numpy()
    a = pooled_neighbor_ratios(pair, K, True); b = pooled_neighbor_ratios(pair, K, False)
    out = {}
    for t in ids:
        v = a.get(int(t))
        if v is None:
            v = b.get(int(t))
        out[int(t)] = kde_mode(v, bw) if v is not None else np.nan
    return pd.Series(out).rename_axis("treeID")


def tune_thresholds_binned(pct, y, bins, loss_grid=LOSS_GRID, growth_grid=GROWTH_GRID):
    """Per-bin (L, G). The primary score is sum over bins of sum_c hits_{c,b} / N_c with N_c the class totals over all
    bins, so each bin's thresholds can be optimised on its own share exactly. Returns {bin: (L, G)}, total score."""
    pct = np.asarray(pct, float); y = np.asarray(y, object); bins = np.asarray(bins)
    N = {c: max(int((y == c).sum()), 1) for c in ("NONE", "LOSS", "GROWTH")}
    out, total = {}, 0.0
    for b in np.unique(bins):
        m = bins == b; p, yy = pct[m], y[m]; fin = np.isfinite(p)
        lr = np.array([np.sum(fin & (yy == "LOSS") & (p <= L)) for L in loss_grid]) / N["LOSS"]
        gr = np.array([np.sum(fin & (yy == "GROWTH") & (p >= G)) for G in growth_grid]) / N["GROWTH"]
        pn = p[yy == "NONE"]; fn = np.isfinite(pn)
        nle = np.array([np.sum(fn & (pn <= L)) for L in loss_grid]); nge = np.array([np.sum(fn & (pn >= G)) for G in growth_grid])
        nr = (int((yy == "NONE").sum()) - nle[:, None] - nge[None, :]) / N["NONE"]
        sc = (lr[:, None] + gr[None, :] + nr) / 3.0
        i, j = np.unravel_index(int(np.argmax(sc)), sc.shape)
        out[b] = (float(loss_grid[i]), float(growth_grid[j])); total += float(sc[i, j])
    return out, total


def n_bin(n, edges=(10, 20, 50)):
    """0: n < 10, 1: 10-19, 2: 20-49, 3: >= 50 (epoch1 returns >= 1.3 m)."""
    return np.searchsorted(np.asarray(edges), np.asarray(n), side="right")


LL_GRID = np.round(np.arange(-1.2, 0.6 + 1e-9, 0.004), 6)   # log-scale grid


def profile_loglik(pair, K=10, bw=0.03, floor=0.02):
    """Per crown: profile log-likelihood l(s) over LL_GRID. Each epoch1 return i (first returns; all returns as
    fallback) contributes log(mean_j phi((r_ij - s) / bw) / bw + floor * peak), r_ij = log(h2_j / h1_i) over its K
    nearest epoch2 returns. Returns (dict treeID -> array over LL_GRID)."""
    a = _per_point_ratios(pair, K, True); b = _per_point_ratios(pair, K, False)
    peak = 1.0 / (bw * np.sqrt(2 * np.pi)); out = {}
    for t in pair["crowns"]["treeID"].astype(int).to_numpy():
        R = a.get(int(t))
        if R is None:
            R = b.get(int(t))
        if R is None:
            continue
        ll = np.zeros(len(LL_GRID))
        for s0 in range(0, len(R), 200):
            blk = R[s0:s0 + 200]                                   # (m, K)
            z = (blk[None, :, :] - LL_GRID[:, None, None]) / bw    # (G, m, K)
            f = np.exp(-0.5 * z * z).mean(2) * peak                # (G, m)
            ll += np.log(f + floor * peak).sum(1)
        out[int(t)] = ll
    return out


def _per_point_ratios(pair, K, first_only, min_hag=1.3):
    from scipy.spatial import cKDTree
    e1, e2 = pair["epoch1"], pair["epoch2"]
    m2 = (e2["return_number"] == 1) if first_only else np.ones(len(e2["hag"]), bool)
    m1 = (e1["crown_id"] > 0) & (e1["hag"] >= min_hag)
    if first_only:
        m1 &= e1["return_number"] == 1
    tr = cKDTree(np.c_[e2["x"][m2], e2["y"][m2]]); h2 = e2["hag"][m2]
    _, i = tr.query(np.c_[e1["x"][m1], e1["y"][m1]], k=K)
    L = np.log(h2[i]) - np.log(e1["hag"][m1])[:, None]
    c = e1["crown_id"][m1]; o = np.argsort(c, kind="stable"); c, L = c[o], L[o]
    ids, st, cn = np.unique(c, return_index=True, return_counts=True)
    return {int(t): L[s:s + n] for t, s, n in zip(ids, st, cn)}


def lr_stats(ll_dict, ids, g_lo=np.log(1.02), l_hi=np.log(0.9)):
    """Per crown: s_hat (argmax), D_g = max_{s >= g_lo} l - l(0), D_l = max_{s <= l_hi} l - l(0). NaN if no data."""
    i0 = int(np.argmin(np.abs(LL_GRID))); mg = LL_GRID >= g_lo; ml = LL_GRID <= l_hi
    rows = []
    for t in ids:
        ll = ll_dict.get(int(t))
        if ll is None:
            rows.append((int(t), np.nan, np.nan, np.nan)); continue
        rows.append((int(t), float(LL_GRID[int(np.argmax(ll))]), float(ll[mg].max() - ll[i0]), float(ll[ml].max() - ll[i0])))
    return pd.DataFrame(rows, columns=["treeID", "s_hat", "D_g", "D_l"]).set_index("treeID")
