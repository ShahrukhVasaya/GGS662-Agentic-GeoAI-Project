"""Idea 01: B2 plus a 'vanished crown' rule.
A crown that has epoch1 returns >= 1.3 m but no epoch2 returns >= 1.3 m (P95 undefined in epoch2) is called LOSS.
B2 sends every crown with undefined P95 to NONE, but epoch2 is ~10x denser, so an empty epoch2 crown means the
canopy above 1.3 m is gone. Thresholds are tuned exactly as in B2 (inside each CV fold)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from method import crown_p95
from baselines import B2, classify


class Idea(B2):
    name = "idea_01"

    def predict(self, pair):
        ids = pair["crowns"]["treeID"].to_numpy()
        a = crown_p95(pair["epoch1"], ids); b = crown_p95(pair["epoch2"], ids)
        pct = 100.0 * (b["P95"] - a["P95"]) / a["P95"]
        out = classify(pct.to_numpy(), self.loss_thr, self.growth_thr)
        out[(a["n"].to_numpy() > 0) & (b["n"].to_numpy() == 0)] = "LOSS"
        return dict(zip(pct.index.astype(int), out))
