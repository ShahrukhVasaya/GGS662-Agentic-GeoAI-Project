"""Idea 05: spatially paired change, combined with the density-matched P95 change.
For every epoch1 first return >= 1.3 m in a crown, take the median hag of epoch2 first returns within 0.15 m in xy
(same place on the canopy surface). The crown's paired change is 100*(exp(median log(h2_local/h1)) - 1). This removes
most of the "which part of the crown was sampled" noise that dominates crowns with few epoch1 returns. The statistic
is the mean of the paired change and the density-matched P95 change (idea 02); where one is undefined the other is
used. Removal rule and tuned thresholds as before."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from methods.idea_02 import matched_stats, forced_removal, ThresholdMethod

R = 0.15
_cache = {}


def paired_change(pair, r=R, first_only=True, agg="median"):
    key = (id(pair), r, first_only, agg)
    if key in _cache:
        return _cache[key]
    e1, e2 = pair["epoch1"], pair["epoch2"]
    m1 = (e1["crown_id"] > 0) & (e1["hag"] >= 1.3)
    m2 = e2["hag"] >= 0.5
    if first_only:
        m1 &= e1["return_number"] == 1
        m2 &= e2["return_number"] == 1
    h2 = e2["hag"][m2]
    tree = cKDTree(np.c_[e2["x"][m2], e2["y"][m2]])
    h1 = e1["hag"][m1]; c1 = e1["crown_id"][m1]
    nb = tree.query_ball_point(np.c_[e1["x"][m1], e1["y"][m1]], r)
    f = np.median if agg == "median" else np.max
    loc = np.array([f(h2[n]) if len(n) else np.nan for n in nb])
    df = pd.DataFrame({"c": c1, "lr": np.log(loc / h1)}).dropna()
    g = df.groupby("c")["lr"].agg(["median", "size"])
    ids = pair["crowns"]["treeID"].astype(int).to_numpy()
    pc = 100.0 * (np.exp(g["median"].reindex(ids).to_numpy()) - 1.0)
    npair = g["size"].reindex(ids).fillna(0).to_numpy()
    _cache[key] = (pc, npair)
    return pc, npair


def combined(pair):
    st = matched_stats(pair)
    p95 = 100.0 * (st["m2"] - st["p1"]) / st["p1"]
    pc, _ = paired_change(pair)
    s = np.nanmean(np.vstack([p95, pc]), axis=0) if True else None
    return st["ids"], s, forced_removal(st)


class Idea05(ThresholdMethod):
    name = "idea_05_paired_plus_matched"

    def stat(self, pair):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            return combined(pair)


METHOD = Idea05
