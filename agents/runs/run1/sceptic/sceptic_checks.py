"""Sceptic checks (a)-(f) for methods/idea_08.py. Run: run_py.bat -B sceptic\\sceptic_checks.py"""
import sys, json, builtins, warnings
from pathlib import Path
LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import scorer as S
from lab_data import load_pair, load_truth
from baselines import B2
from method import CLASSES
import methods.idea_02 as I2, methods.idea_05 as I5, methods.idea_07 as I7
from methods.idea_08 import Idea08

OUT = LAB / "sceptic"
res = {}


def clear():
    I2._cache.clear(); I5._cache.clear(); I7._cache.clear()


truth = load_truth()
pair = load_pair("DENSITY")
info = S.crown_info(pair)

# ---------------- (a) predict reads nothing but the pair: block file I/O during predict
clear()
t_d = truth[truth.variant == "DENSITY"]
m = Idea08().fit([pair], t_d[t_d.dev_fold != 1].copy())
pred_ref = m.predict(pair)
clear()
calls = []
_open, _rcsv, _npl = builtins.open, pd.read_csv, np.load
def _block(name):
    def f(*a, **k):
        calls.append((name, str(a[0]) if a else ""))
        raise RuntimeError("blocked " + name)
    return f
builtins.open = _block("open"); pd.read_csv = _block("read_csv"); np.load = _block("np.load")
try:
    pred_blocked = m.predict(pair); ok_a = True
except Exception as e:
    pred_blocked = None; ok_a = False; calls.append(("exception", repr(e)))
finally:
    builtins.open, pd.read_csv, np.load = _open, _rcsv, _npl
# predict on a pair with all truth columns absent and labels shuffled in memory is irrelevant: predict gets no truth arg
same = pred_blocked is not None and all(pred_blocked[k] == pred_ref[k] for k in pred_ref)
res["a"] = {"predict_ran_with_file_io_blocked": ok_a, "file_io_calls": calls, "identical_to_unblocked": same}
print("(a)", res["a"])

# ---------------- (b) fit only sees training-fold rows: run CV, record what fit() receives
seen = []
class Spy(Idea08):
    def fit(self, pairs, truth_):
        seen.append(sorted(set(truth_["dev_fold"])))
        return super().fit(pairs, truth_)
clear()
cv = S.cross_validate(Spy, pair, truth)
res["b"] = {"folds_seen_by_fit": seen}
# (c) score
res["c"] = {"mean": cv["mean"], "folds": cv["fold_scores"],
            "recall": {c: v[2] for c, v in S.recalls(cv["oof"].true_class, cv["oof"].pred).items()}}
print("(b)", res["b"]); print("(c)", res["c"])
oof8 = cv["oof"].set_index("treeID")

# deterministic rerun (same score twice?)
clear()
cv_again = S.cross_validate(Idea08, pair, truth)
res["c"]["rerun_mean"] = cv_again["mean"]

# ---------------- (d) common-scale test
def scaled_pair(p, seed, rnd=True):
    rng = np.random.default_rng(seed)
    ids = p["crowns"]["treeID"].astype(int).to_numpy()
    fac = dict(zip(ids, rng.uniform(0.7, 1.4, len(ids))))
    q = {"window": p["window"], "variant": p["variant"], "crowns": p["crowns"]}
    for ep in ("epoch1", "epoch2"):
        e = dict(p[ep])
        cid = e["crown_id"]
        u, inv = np.unique(cid, return_inverse=True)
        f = np.array([1.0 if c == 0 else fac.get(int(c), 1.0) for c in u])[inv]
        h = e["hag"] * f
        e["hag"] = np.round(h, 2) if rnd else h
        q[ep] = e
    return q

res["d"] = {}
for seed, rnd in ((12345, True), (12345, False), (777, True)):
    clear()
    sp = scaled_pair(pair, seed, rnd)
    cvs = S.cross_validate(Idea08, sp, truth)
    o = cvs["oof"].set_index("treeID").loc[oof8.index]
    changed = float((o.pred != oof8.pred).mean())
    cvb = S.cross_validate(B2, sp, truth)
    key = f"seed{seed}_round{rnd}"
    res["d"][key] = {"share_pred_changed": changed, "n_changed": int((o.pred != oof8.pred).sum()),
                     "mean": cvs["mean"], "folds": cvs["fold_scores"], "B2_mean_scaled": cvb["mean"],
                     "recall": {c: v[2] for c, v in S.recalls(o.true_class, o.pred).items()}}
    print("(d)", key, res["d"][key])
    del sp
clear()

# ---------------- (e) DENSITY_LINE covered crowns
pl = load_pair("DENSITY_LINE")
il = S.crown_info(pl)
covered = set(il.index[il["covered"]])
clear()
cvl = S.cross_validate(Idea08, pl, truth, subset=covered)
clear()
cvl_all = S.cross_validate(Idea08, pl, truth)
cvb_l = S.cross_validate(B2, pl, truth, subset=covered)
res["e"] = {"coverage": float(il["covered"].mean()), "n_covered": len(covered), "mean_covered": cvl["mean"],
            "folds_covered": cvl["fold_scores"], "mean_all_crowns": cvl_all["mean"], "B2_covered": cvb_l["mean"]}
print("(e)", res["e"])
clear(); del pl

# ---------------- (f) gain over B2 by epoch1 returns bin (pooled OOF decomposition)
cvb = S.cross_validate(B2, pair, truth)
ob = cvb["oof"].set_index("treeID").loc[oof8.index]
d = oof8.join(info[["returns_bin"]]).assign(pred_b2=ob.pred)
n_c = d.true_class.value_counts()
d["contrib"] = ((d.pred == d.true_class).astype(int) - (d.pred_b2 == d.true_class).astype(int)) / \
    d.true_class.map(n_c) / 3.0
tot = d.contrib.sum()
rows = []
for _, _, lab in S.RET_BINS:
    s = d[d.returns_bin == lab]
    r8 = S.recalls(s.true_class, s.pred); rb = S.recalls(s.true_class, s.pred_b2)
    rows.append({"bin": lab, "n": len(s), "gain_points": float(s.contrib.sum()),
                 "share_of_gain": float(s.contrib.sum() / tot),
                 "mean3_idea08": float(np.nanmean([r8[c][2] for c in CLASSES])),
                 "mean3_B2": float(np.nanmean([rb[c][2] for c in CLASSES])),
                 "by_class_gain": {c: float(s[s.true_class == c].contrib.sum()) for c in CLASSES}})
res["f"] = {"pooled_idea08": S.primary(d.true_class, d.pred), "pooled_B2": S.primary(d.true_class, d.pred_b2),
            "B2_cv_mean": cvb["mean"], "total_gain_pooled": float(tot), "bins": rows}
# how much of the gain is the removal rule (forced LOSS crowns)?
_, _, forced = I7.feats(pair)
ids = I7.feats(pair)[0]
fz = pd.Series([f is not None for f in forced], index=ids).loc[d.index]
res["f"]["gain_from_forced_removal_crowns"] = float(d[fz.values].contrib.sum())
print("(f)", json.dumps(res["f"], indent=1))

# ---------------- extra: exact-xy coincidence between epochs (simulation artefact?)
from scipy.spatial import cKDTree
e1, e2 = pair["epoch1"], pair["epoch2"]
dd, ii = cKDTree(np.c_[e2["x"], e2["y"]]).query(np.c_[e1["x"], e1["y"]])
inc = e1["crown_id"] > 0
res["extra_xy"] = {"share_e1_with_exact_xy_in_e2": float((dd < 1e-6).mean()),
                   "share_e1_within_0.15m": float((dd <= 0.15).mean()),
                   "median_nn_dist": float(np.median(dd))}
print("extra", res["extra_xy"])

json.dump(res, open(OUT / "results.json", "w"), indent=1, default=str)
print("done")
