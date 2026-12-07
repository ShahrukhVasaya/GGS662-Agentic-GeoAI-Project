"""Idea 04: average of several density-matched upper-quantile changes.
Each density-matched quantile change (idea 02 used only P95) has its own sampling noise; P90, P95 and P99 track the
true change with slope ~1 but their errors are only partly correlated. The statistic is the mean of the three
density-matched percent changes (each epoch2 quantile = mean over 200 size-n1 subsamples). Removal rule and tuned
thresholds as before."""
from __future__ import annotations
import numpy as np
from methods.idea_02 import matched_stats, forced_removal, ThresholdMethod

QS = (90, 95, 99)


def multi_q(pair):
    sts = [matched_stats(pair, q=q) for q in QS]
    pcts = np.vstack([100.0 * (s["m2"] - s["p1"]) / s["p1"] for s in sts])
    return sts[0]["ids"], pcts.mean(axis=0), forced_removal(sts[0])


class Idea04(ThresholdMethod):
    name = "idea_04_multi_quantile"

    def stat(self, pair):
        return multi_q(pair)


METHOD = Idea04
