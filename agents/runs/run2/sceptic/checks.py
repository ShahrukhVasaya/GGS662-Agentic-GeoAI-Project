"""Sceptic checks (a)-(f) for idea_04. Run: run_py.bat -B sceptic\checks.py"""
import sys, builtins, json, copy
from pathlib import Path
LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB)); sys.path.insert(0, str(LAB / "methods"))
import numpy as np, pandas as pd
import scipy.spatial  # pre-import so the blocked-file test in (a) does not trip on module loading
import scorer as S
from lab_data import load_pair, load_truth
from baselines import B2
import common
from idea_04 import Idea04

OUT = {}
truth = load_truth()
pair = load_pair("DENSITY")
info = S.crown_info(pair)

# ---------------- (a) predict reads nothing but the pair: block file access during predict
m = Idea04().fit([pair], truth[(truth.variant == "DENSITY") & (truth.dev_fold != 1)].reset_index(drop=True))
p_ref = m.predict(pair)
common._CACHE.clear()          # force recomputation from the pair inside predict
_open, _rc, _load = builtins.open, pd.read_csv, np.load
def _blocked(*a, **k):
    raise RuntimeError(f"file access during predict: {a[:1]}")
builtins.open = _blocked; pd.read_csv = _blocked; np.load = _blocked
try:
    p_blk = m.predict(pair); a_ok = True; a_err = ""
except Exception as e:
    p_blk = None; a_ok = False; a_err = repr(e)
finally:
    builtins.open, pd.read_csv, np.load = _open, _rc, _load
same = p_blk is not None and all(p_ref[k] == p_blk[k] for k in p_ref)
# also: predict on a pair copy whose crowns are shuffled -> same labels per crown
pair_sh = dict(pair); pair_sh["crowns"] = pair["crowns"].sample(frac=1, random_state=1).reset_index(drop=True)
p_sh = m.predict(pair_sh)
OUT["a"] = {"predict_ran_with_file_access_blocked": a_ok, "err": a_err, "same_preds": same,
            "same_preds_shuffled_crowns": all(p_ref[k] == p_sh[k] for k in p_ref)}
print("(a)", OUT["a"])

# ---------------- (c) rerun the score
res = S.cross_validate(Idea04, pair, truth)
b2 = S.cross_validate(B2, pair, truth)
r = S.recalls(res["oof"]["true_class"], res["oof"]["pred"])
OUT["c"] = {"mean": res["mean"], "folds": res["fold_scores"], "recall": {c: r[c][2] for c in r},
            "B2_mean": b2["mean"], "B2_folds": b2["fold_scores"]}
print("(c)", OUT["c"])

# ---------------- (b) what is tuned per fold; does anything depend on the test fold labels?
fold_sel = []
for k in S.FOLDS:
    mm = Idea04().fit([pair], truth[(truth.variant == "DENSITY") & (truth.dev_fold != k)].reset_index(drop=True))
    fold_sel.append({"fold": k, "K": mm.K, "bw": mm.bw, "L": mm.loss_thr, "G": mm.growth_thr, "train": mm.train_score})
# label-shuffle test: shuffle test-fold labels only; train params must not move
k = 3
tr = truth[(truth.variant == "DENSITY") & (truth.dev_fold != k)].reset_index(drop=True)
m1 = Idea04().fit([pair], tr.copy())
t2 = truth.copy(); msk = (t2.variant == "DENSITY") & (t2.dev_fold == k)
t2.loc[msk, "true_class"] = np.random.default_rng(0).permutation(t2.loc[msk, "true_class"].to_numpy())
m2 = Idea04().fit([pair], t2[(t2.variant == "DENSITY") & (t2.dev_fold != k)].reset_index(drop=True))
indep = (m1.K, m1.bw, m1.loss_thr, m1.growth_thr) == (m2.K, m2.bw, m2.loss_thr, m2.growth_thr)
# fixed-setting scores (how much the 4-setting choice matters)
fixed = {}
for K_, bw_ in [(5, 0.02), (5, 0.05), (10, 0.02), (10, 0.05)]:
    class Fx(Idea04):
        pass
    Fx.__name__ = f"Fx{K_}_{bw_}"
    def _fit(self, pairs, truth, K_=K_, bw_=bw_):
        p = pairs[0]; t = truth[truth["variant"] == p["variant"]]
        L, G, sc = common.tune_thresholds(self._pct(p, K_, bw_).loc[t["treeID"]].to_numpy(), t["true_class"].to_numpy())
        self.K, self.bw, self.loss_thr, self.growth_thr, self.train_score = K_, bw_, L, G, sc
        return self
    Fx.fit = _fit
    fixed[f"K{K_}_bw{bw_}"] = S.cross_validate(Fx, pair, truth)["mean"]
OUT["b"] = {"fold_selection": fold_sel, "test_labels_shuffled_params_unchanged": indep, "fixed_setting_scores": fixed}
print("(b)", json.dumps(OUT["b"], default=float, indent=1))

# ---------------- (d) common-scale test
rng = np.random.default_rng(662)
ids = pair["crowns"]["treeID"].astype(int).to_numpy()
fac = dict(zip(ids, rng.uniform(0.7, 1.4, len(ids))))
def scaled(ep):
    e = dict(ep); cid = e["crown_id"]
    f = np.ones(len(cid)); inc = cid > 0
    f[inc] = pd.Series(cid[inc]).map(fac).fillna(1.0).to_numpy()
    e["hag"] = np.round(e["hag"] * f, 2)   # keep the 0.01 m rounding of the data
    return e
pair_s = dict(pair); pair_s["epoch1"] = scaled(pair["epoch1"]); pair_s["epoch2"] = scaled(pair["epoch2"])
res_s = S.cross_validate(Idea04, pair_s, truth)
o0 = res["oof"].set_index("treeID")["pred"]; o1 = res_s["oof"].set_index("treeID")["pred"].reindex(o0.index)
chg = float((o0 != o1).mean())
# same fitted model (fold-1 params), predictions on scaled vs original pair
m_fix = Idea04().fit([pair], truth[(truth.variant == "DENSITY") & (truth.dev_fold != 1)].reset_index(drop=True))
pa = pd.Series(m_fix.predict(pair)); pb = pd.Series(m_fix.predict(pair_s)).reindex(pa.index)
# measurement shift
pct0 = m_fix._pct(pair, m_fix.K, m_fix.bw); pct1 = m_fix._pct(pair_s, m_fix.K, m_fix.bw)
dif = (pct1 - pct0).abs().dropna()
b2s = S.cross_validate(B2, pair_s, truth)
rs = S.recalls(res_s["oof"]["true_class"], res_s["oof"]["pred"])
OUT["d"] = {"share_oof_preds_changed": chg, "n_changed": int((o0 != o1).sum()),
            "share_changed_same_fitted_model": float((pa != pb).mean()),
            "new_mean": res_s["mean"], "new_folds": res_s["fold_scores"], "recall": {c: rs[c][2] for c in rs},
            "abs_pct_shift_median": float(dif.median()), "abs_pct_shift_p95": float(dif.quantile(.95)),
            "abs_pct_shift_max": float(dif.max()), "B2_scaled_mean": b2s["mean"]}
print("(d)", OUT["d"])

# ---------------- (e) DENSITY_LINE covered
pl = load_pair("DENSITY_LINE"); il = S.crown_info(pl); cov = set(il.index[il["covered"]])
rl = S.cross_validate(Idea04, pl, truth, subset=cov)
rb = S.cross_validate(B2, pl, truth, subset=cov)
OUT["e"] = {"mean": rl["mean"], "folds": rl["fold_scores"], "coverage": float(il["covered"].mean()),
            "n_covered": len(cov), "B2_mean": rb["mean"]}
print("(e)", OUT["e"])

# ---------------- (f) gain over B2 by epoch1 returns bin (pooled OOF, exact additive decomposition)
d = res["oof"].merge(b2["oof"][["treeID", "pred"]].rename(columns={"pred": "pred_b2"}), on="treeID")
d = d.merge(info[["returns_bin", "n_epoch1"]], left_on="treeID", right_index=True)
N = d["true_class"].value_counts()
d["w"] = 1.0 / (3 * d["true_class"].map(N))
d["g"] = d["w"] * ((d["pred"] == d["true_class"]).astype(int) - (d["pred_b2"] == d["true_class"]).astype(int))
p_i = S.primary(d["true_class"], d["pred"]); p_b = S.primary(d["true_class"], d["pred_b2"])
rows = []
for _, _, lab in S.RET_BINS:
    s = d[d.returns_bin == lab]
    row = {"bin": lab, "n": len(s), "gain": s["g"].sum()}
    for c in S.CLASSES:
        row[c] = s.loc[s.true_class == c, "g"].sum()
    rows.append(row)
fb = pd.DataFrame(rows); tot = fb["gain"].sum(); fb["share"] = fb["gain"] / tot
# vanished-crown part
van = (d["true_class"] == "LOSS") & (d["pred"] == "LOSS") & (d["pred_b2"] != "LOSS")
n2 = common.crown_counts(pair["epoch2"], d["treeID"]); nn1 = common.crown_counts(pair["epoch1"], d["treeID"])
vanished = d["treeID"].map(((nn1 >= 1) & (n2 == 0)))
g_van = d.loc[vanished.to_numpy(), "g"].sum()
OUT["f"] = {"pooled_primary_idea04": p_i, "pooled_primary_B2": p_b, "pooled_gain": p_i - p_b, "sum_bins": tot,
            "fold_mean_gain": res["mean"] - b2["mean"], "by_bin": fb.to_dict("records"),
            "gain_from_vanished_crowns": float(g_van)}
print("(f)"); print(fb.round(4).to_string(index=False))
print("pooled gain", p_i - p_b, "fold-mean gain", res["mean"] - b2["mean"], "vanished-crown part", g_van)
(LAB / "sceptic" / "results.json").write_text(json.dumps(OUT, default=float, indent=1))
