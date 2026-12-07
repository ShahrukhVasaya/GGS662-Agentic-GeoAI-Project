"""Idea 02: density-matched epoch2 P95.
The epoch1 P95 comes from few returns and is biased low against the dense epoch2 P95. Instead of the full epoch2
P95, compare epoch1 to the mean P95 of B random epoch2 subsamples of the same size as epoch1 (n1 returns >= 1.3 m,
fixed seed), so both sides carry the same small-sample bias. Removal rule and tuned thresholds as in idea 01."""
from __future__ import annotations
import numpy as np
from methods._common import tune_thresholds, apply_thresholds, crown_groups
from method import Method

LOSS_GRID = np.arange(-90.0, 0.0, 1.0)
GROWTH_GRID = np.arange(0.5, 50.0 + 1e-9, 0.5)
B = 200
_cache = {}


def matched_stats(pair, q=95, B=B, seed=0):
    """Per crown: n1, n2, P95 epoch1, mean and sd of P95 over B size-n1 subsamples of epoch2."""
    key = (id(pair), q, B, seed)
    if key in _cache:
        return _cache[key]
    ids = pair["crowns"]["treeID"].astype(int).to_numpy()
    g1 = crown_groups(pair["epoch1"]); g2 = crown_groups(pair["epoch2"])
    rng = np.random.default_rng(seed)
    out = {k: np.full(len(ids), np.nan) for k in ("p1", "m2", "s2", "full2")}
    n1 = np.zeros(len(ids), int); n2 = np.zeros(len(ids), int)
    for k, i in enumerate(ids):
        a = g1.get(int(i)); b = g2.get(int(i))
        n1[k] = 0 if a is None else len(a); n2[k] = 0 if b is None else len(b)
        if a is None or b is None:
            continue
        out["p1"][k] = np.percentile(a, q)
        out["full2"][k] = np.percentile(b, q)
        m = len(a)
        if len(b) >= m:
            idx = np.argsort(rng.random((B, len(b))), axis=1)[:, :m]
        else:
            idx = rng.integers(0, len(b), (B, m))
        p = np.percentile(b[idx], q, axis=1)
        out["m2"][k] = p.mean(); out["s2"][k] = p.std(ddof=1) if m > 0 else np.nan
    out["n1"] = n1; out["n2"] = n2; out["ids"] = ids
    _cache[key] = out
    return out


def forced_removal(st):
    return np.array(["LOSS" if (a > 0 and b == 0) else None for a, b in zip(st["n1"], st["n2"])], dtype=object)


class ThresholdMethod(Method):
    loss_grid = LOSS_GRID
    growth_grid = GROWTH_GRID

    def stat(self, pair):
        raise NotImplementedError  # returns ids, stat, forced

    def fit(self, pairs, truth):
        pair = pairs[0]
        ids, stat, forced = self.stat(pair)
        t = truth[truth["variant"] == pair["variant"]].set_index("treeID")
        pos = {int(i): k for k, i in enumerate(ids)}
        k = np.array([pos[int(i)] for i in t.index])
        self.loss_thr, self.growth_thr, self.train_score = tune_thresholds(
            stat[k], t["true_class"].to_numpy(), forced[k], self.loss_grid, self.growth_grid)
        return self

    def predict(self, pair):
        ids, stat, forced = self.stat(pair)
        return dict(zip(ids.astype(int), apply_thresholds(stat, forced, self.loss_thr, self.growth_thr)))


class Idea02(ThresholdMethod):
    name = "idea_02_density_matched_p95"

    def stat(self, pair):
        st = matched_stats(pair)
        return st["ids"], 100.0 * (st["m2"] - st["p1"]) / st["p1"], forced_removal(st)


METHOD = Idea02
