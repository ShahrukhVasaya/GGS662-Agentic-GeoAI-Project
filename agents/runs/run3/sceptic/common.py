"""Shared helpers for the sceptic checks (does not modify any method file)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "methods"))
OUT = os.path.join(ROOT, "sceptic", "out")
os.makedirs(OUT, exist_ok=True)

import numpy as np
import pandas as pd
import scorer as S
from lab_data import load_pair, load_truth
from baselines import B2
import idea_08, idea_05, idea_04, idea_03, idea_02

ALL_CACHES = [idea_08._CACHE, idea_05._CACHE, idea_04._CACHE, idea_03._CACHE, idea_02._CACHE]


def clear_caches():
    for c in ALL_CACHES:
        c.clear()


def scaled_pair(pair, seed=20261130, lo=0.7, hi=1.4, reapply_floor=False):
    """Copy of pair with hag of every crown multiplied by one random factor in [lo, hi), the same factor on both
    epochs. Points outside crowns (crown_id 0) keep factor 1. Optionally re-apply the 0.5 m data floor."""
    rng = np.random.default_rng(seed)
    ids = np.sort(pair["crowns"]["treeID"].astype(int).to_numpy())
    fac = rng.uniform(lo, hi, size=len(ids))
    out = {"window": pair["window"], "variant": pair["variant"], "crowns": pair["crowns"].copy()}
    for ep in ("epoch1", "epoch2"):
        e = {k: v.copy() for k, v in pair[ep].items()}
        cid = e["crown_id"]
        f = np.ones(len(cid))
        m = cid > 0
        pos = np.searchsorted(ids, cid[m])
        ok = (pos < len(ids)) & (ids[np.minimum(pos, len(ids) - 1)] == cid[m])
        fm = np.ones(m.sum()); fm[ok] = fac[pos[ok]]
        f[m] = fm
        e["hag"] = e["hag"] * f
        if reapply_floor:
            keep = e["hag"] >= 0.5
            e = {k: v[keep] for k, v in e.items()}
        out[ep] = e
    return out, pd.Series(fac, index=ids)
