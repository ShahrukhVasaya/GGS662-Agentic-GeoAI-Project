"""Idea 01: B2 plus a 'vanished crown' rule.
A crown with epoch1 returns >= 1.3 m but no epoch2 returns >= 1.3 m is called LOSS (B2 calls it NONE because its
P95 change is undefined). Thresholds are tuned exactly as in B2, on the training folds only."""
import numpy as np
from baselines import B2
from method import crown_p95


class Idea01(B2):
    name = "idea_01"

    def predict(self, pair):
        out = super().predict(pair)
        ids = pair["crowns"]["treeID"].to_numpy()
        n1 = crown_p95(pair["epoch1"], ids)["n"]; n2 = crown_p95(pair["epoch2"], ids)["n"]
        for t in n1.index[(n1 >= 1) & (n2 == 0)]:
            out[int(t)] = "LOSS"
        return out


METHOD = Idea01
