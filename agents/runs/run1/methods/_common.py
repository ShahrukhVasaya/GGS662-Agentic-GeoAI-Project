"""Shared helpers for the idea methods (threshold tuning on any per-crown change statistic)."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[1]
if str(LAB) not in sys.path:
    sys.path.insert(0, str(LAB))
from method import CLASSES  # noqa: E402


def tune_thresholds(stat, y, forced, loss_grid, growth_grid):
    """Pick (L, G) maximising the mean of the three recalls. stat: per-crown change statistic (NaN -> NONE unless
    forced); forced: object array with a label or None (fixed prediction, independent of thresholds).
    Rule: stat <= L -> LOSS, stat >= G -> GROWTH, else NONE. Ties: first maximum (L ascending, then G ascending)."""
    stat = np.asarray(stat, float); y = np.asarray(y, object); forced = np.asarray(forced, object)
    free = np.array([f is None for f in forced])
    fin = np.isfinite(stat) & free
    n = {c: int((y == c).sum()) for c in CLASSES}
    fixed_hits = {c: int(np.sum(~free & (y == c) & (forced == c))) for c in CLASSES}
    Lg = np.asarray(loss_grid, float); Gg = np.asarray(growth_grid, float)
    loss_rec = (np.array([np.sum(fin & (y == "LOSS") & (stat <= L)) for L in Lg]) + fixed_hits["LOSS"]) / n["LOSS"]
    grow_rec = (np.array([np.sum(fin & (y == "GROWTH") & (stat >= G)) for G in Gg]) + fixed_hits["GROWTH"]) / n["GROWTH"]
    mn = (y == "NONE")
    none_free = int(np.sum(mn & free))
    sn = stat[mn & fin]
    none_le = np.array([np.sum(sn <= L) for L in Lg]); none_ge = np.array([np.sum(sn >= G) for G in Gg])
    none_rec = (none_free - none_le[:, None] - none_ge[None, :] + fixed_hits["NONE"]) / n["NONE"]
    score = (loss_rec[:, None] + grow_rec[None, :] + none_rec) / 3.0
    # disallow overlapping thresholds
    score = np.where(Lg[:, None] < Gg[None, :], score, -1)
    i, j = np.unravel_index(int(np.argmax(score)), score.shape)
    return float(Lg[i]), float(Gg[j]), float(score[i, j])


def apply_thresholds(stat, forced, L, G):
    stat = np.asarray(stat, float)
    out = np.full(stat.shape, "NONE", dtype=object)
    ok = np.isfinite(stat)
    out[ok & (stat <= L)] = "LOSS"
    out[ok & (stat >= G)] = "GROWTH"
    for k, f in enumerate(forced):
        if f is not None:
            out[k] = f
    return out


def crown_groups(epoch, min_hag=1.3, first_only=False):
    """dict treeID -> sorted hag array of returns >= min_hag in the crown."""
    tid = epoch["crown_id"]; hv = epoch["hag"]
    m = (tid > 0) & (hv >= min_hag)
    if first_only:
        m &= epoch["return_number"] == 1
    t, z = tid[m], hv[m]
    o = np.lexsort((z, t)); t, z = t[o], z[o]
    ids, start, cnt = np.unique(t, return_index=True, return_counts=True)
    return {int(i): z[s:s + c] for i, s, c in zip(ids, start, cnt)}
