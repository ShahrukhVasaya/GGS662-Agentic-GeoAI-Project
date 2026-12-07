"""Method interface for the Plan A crown-change benchmark.

A method is a class with
    fit(pairs, truth)   pairs: list of pair dicts (loader output); truth: DataFrame of training crowns with columns
                        treeID, variant, true_class, true_change_pct, dev_fold
    predict(pair)       returns a mapping treeID -> one of "NONE", "LOSS", "GROWTH" for every crown in pair["crowns"]

A pair dict holds "window", "variant", "epoch1", "epoch2" (dicts of per-point arrays x, y, hag, return_number,
number_of_returns, crown_id) and "crowns" (GeoDataFrame: treeID, geometry). Methods see data only through it.

Shared helper: per-crown P95 of hag over returns >= 1.3 m (numpy percentile 'linear', all returns).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CLASSES = ("NONE", "LOSS", "GROWTH")
MIN_POINT_HAG = 1.3


class Method:
    name = "base"

    def fit(self, pairs, truth):
        return self

    def predict(self, pair):
        raise NotImplementedError


def crown_p95(epoch, tree_ids, min_hag=MIN_POINT_HAG):
    """Per-crown n (returns >= min_hag in the crown) and P95 of hag (NaN when n == 0)."""
    tid = epoch["crown_id"]; hv = epoch["hag"]
    m = (tid > 0) & (hv >= min_hag)
    t, zz = tid[m], hv[m]
    o = np.lexsort((zz, t)); t, zz = t[o], zz[o]
    ids, start, cnt = np.unique(t, return_index=True, return_counts=True)
    rows = {int(i): (int(n), float(np.percentile(zz[s:s + n], 95, method="linear")))
            for i, s, n in zip(ids, start, cnt)}
    sel = sorted(int(i) for i in tree_ids)
    return pd.DataFrame({"treeID": sel,
                         "n": [rows.get(i, (0, np.nan))[0] for i in sel],
                         "P95": [rows.get(i, (0, np.nan))[1] for i in sel]}).set_index("treeID")


def p95_change_pct(pair):
    """Percent change of per-crown P95 from epoch1 to epoch2; NaN where either P95 is undefined."""
    ids = pair["crowns"]["treeID"].to_numpy()
    a = crown_p95(pair["epoch1"], ids); b = crown_p95(pair["epoch2"], ids)
    return 100.0 * (b["P95"] - a["P95"]) / a["P95"]
