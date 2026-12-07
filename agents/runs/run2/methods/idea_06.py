"""Idea 06: per-crown likelihood-ratio test on the spatially matched ratios.
Each epoch1 first return gives a likelihood for the crown scale s: a Gaussian-kernel mixture over the log ratios to
its K = 10 nearest epoch2 first returns, plus an outlier floor. Summing log-likelihoods over returns gives a profile
l(s). D_g = max over s >= log 1.02 of l(s) - l(0) and D_l = max over s <= log 0.90 of l(s) - l(0) measure the
evidence for growth and loss against no change; sparse crowns give small D automatically. GROWTH if D_g >= c_g,
LOSS if D_l >= c_l (larger wins), else NONE. Bandwidth in {0.02, 0.04} and c_g, c_l are tuned on the training
folds. Vanished-crown rule kept."""
import numpy as np
from method import Method
from common import profile_loglik, lr_stats, crown_counts, cached

C_GRID = np.arange(0.0, 30.0 + 1e-9, 0.25)
BWS = (0.02, 0.04)


def _score(Dg, Dl, y, cg, cl):
    p = np.full(len(y), "NONE", dtype=object)
    g = np.nan_to_num(Dg, nan=-1) >= cg; l = np.nan_to_num(Dl, nan=-1) >= cl
    p[g] = "GROWTH"; p[l & (~g | (Dl > Dg))] = "LOSS"
    return np.mean([np.mean(p[y == c] == c) for c in ("NONE", "LOSS", "GROWTH")])


class Idea06(Method):
    name = "idea_06"

    def _st(self, pair, bw):
        ids = pair["crowns"]["treeID"].astype(int).to_numpy()
        return cached(f"lr10_{bw}", pair, lambda p: lr_stats(profile_loglik(p, 10, bw), ids))

    def fit(self, pairs, truth):
        pair = pairs[0]; t = truth[truth["variant"] == pair["variant"]]; y = t["true_class"].to_numpy()
        best = None
        for bw in BWS:
            s = self._st(pair, bw).loc[t["treeID"]]; Dg = s["D_g"].to_numpy(); Dl = s["D_l"].to_numpy()
            # coordinate search: c_l then c_g, twice
            cg, cl = 3.0, 3.0
            for _ in range(2):
                cl = max(C_GRID, key=lambda c: _score(Dg, Dl, y, cg, c))
                cg = max(C_GRID, key=lambda c: _score(Dg, Dl, y, c, cl))
            sc = _score(Dg, Dl, y, cg, cl)
            if best is None or sc > best[3] + 1e-12:
                best = (bw, cg, cl, sc)
        self.bw, self.c_g, self.c_l, self.train_score = best
        return self

    def predict(self, pair):
        ids = pair["crowns"]["treeID"].astype(int).to_numpy()
        s = self._st(pair, self.bw).loc[ids]; Dg = s["D_g"].to_numpy(); Dl = s["D_l"].to_numpy()
        g = np.nan_to_num(Dg, nan=-1) >= self.c_g; l = np.nan_to_num(Dl, nan=-1) >= self.c_l
        p = np.full(len(ids), "NONE", dtype=object); p[g] = "GROWTH"; p[l & (~g | (Dl > Dg))] = "LOSS"
        out = dict(zip(ids, p))
        n1 = crown_counts(pair["epoch1"], ids); n2 = crown_counts(pair["epoch2"], ids)
        for t in n1.index[(n1 >= 1) & (n2 == 0)]:
            out[int(t)] = "LOSS"
        return out


METHOD = Idea06
