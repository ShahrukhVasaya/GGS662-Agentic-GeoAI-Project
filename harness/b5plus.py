"""Block 6 post hoc baseline B5+ (exploratory; final/POSTHOC_BASELINE_PLAN.md). DEV only.
B5+: first returns only (return_number == 1).
  epoch1 crown height h1 = P95 of epoch1 first returns >= 1.3 m (no thinning).
  epoch2: the pair's epoch2 first returns are thinned at random, window-wide, to the epoch1 first-return density:
    both epochs cover the same buffered window, so the target count is k = number of epoch1 first returns in the pair;
    k of the n2 epoch2 first returns are drawn without replacement (numpy default_rng(seed).choice), for each of
    10 fixed seeds (SEEDS). Per replicate: crown P95 of the kept first returns >= 1.3 m.
  epoch2 crown height h2 = median of the crown P95 over the replicates that hold at least one such return
    (NaN if none does).
  percent change = 100 * (h2 - h1) / h1; then the B2 grid search and the B2+ vanished-crown rule, unchanged
  (b2fplus.PctPlus).
Replicate P95s are kept in REPLICATES[id(pair)] for checking."""
from __future__ import annotations

import numpy as np
import pandas as pd

from b2fplus import PctPlus, first_returns
from method import MIN_POINT_HAG, crown_p95

SEEDS = tuple(663001 + r for r in range(10))       # fixed before scoring (Block 6)
_CACHE = {}
REPLICATES = {}


def b5_heights(pair):
    """(h1 Series, h2 Series, replicate P95 DataFrame [treeID x seed], k, n2_first)."""
    ids = pair["crowns"]["treeID"].to_numpy()
    e1, e2 = first_returns(pair["epoch1"]), first_returns(pair["epoch2"])
    k, n2 = len(e1["hag"]), len(e2["hag"])
    if k > n2:
        raise ValueError(f"epoch1 has more first returns ({k}) than epoch2 ({n2})")
    h1 = crown_p95(e1, ids, MIN_POINT_HAG)["P95"]
    reps = {}
    for s in SEEDS:
        keep = np.sort(np.random.default_rng(s).choice(n2, size=k, replace=False))
        sub = {f: v[keep] for f, v in e2.items()}
        reps[s] = crown_p95(sub, ids, MIN_POINT_HAG)["P95"]      # NaN where the replicate holds no return >= 1.3 m
    rep = pd.DataFrame(reps)
    h2 = rep.median(axis=1, skipna=True)                       # median over replicates holding >= 1 return
    return h1, h2, rep, k, n2


class B5Plus(PctPlus):
    name = "B5+"

    def pct(self, pair):
        key = id(pair)
        if key not in _CACHE:
            h1, h2, rep, k, n2 = b5_heights(pair)
            REPLICATES[key] = dict(rep=rep, k=k, n2=n2)
            _CACHE[key] = 100.0 * (h2 - h1) / h1
        return _CACHE[key]


METHOD = B5Plus
