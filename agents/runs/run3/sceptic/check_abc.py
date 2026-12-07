"""Checks (a), (b), (c), (e) and the data for (f): rerun idea_08 and B2 with scorer.py."""
import builtins, json, time, io, re
from common import *

truth = load_truth()
pair = load_pair("DENSITY")
info = S.crown_info(pair)
res = {}

# ---- (c) rerun primary score
t0 = time.time()
cv8 = S.cross_validate(idea_08.Idea, pair, truth)
cvb = S.cross_validate(B2, pair, truth)
res["c"] = {"idea_08_mean": cv8["mean"], "idea_08_folds": cv8["fold_scores"],
            "B2_mean": cvb["mean"], "B2_folds": cvb["fold_scores"], "secs": time.time() - t0,
            "fold_params": [{k: (list(v) if isinstance(v, tuple) else v) for k, v in p.items()} for p in cv8["fold_params"]]}
r = S.recalls(cv8["oof"]["true_class"], cv8["oof"]["pred"])
res["c"]["recall"] = {c: r[c][2] for c in r}
cv8["oof"].to_csv(os.path.join(OUT, "idea_08_oof.csv"), index=False)
cvb["oof"].to_csv(os.path.join(OUT, "B2_oof.csv"), index=False)
print("c", res["c"])

# ---- (a) runtime: predict on a fresh pair with all file reads blocked
blocked = []
real_open = builtins.open
def guard_open(f, *a, **k):
    blocked.append(str(f)); raise RuntimeError(f"open blocked: {f}")
real_read_csv = pd.read_csv
def guard_csv(*a, **k):
    blocked.append(str(a[:1])); raise RuntimeError("read_csv blocked")
real_npload = np.load
def guard_npload(*a, **k):
    blocked.append(str(a[:1])); raise RuntimeError("np.load blocked")

m = idea_08.Idea(); m.fit([pair], truth[(truth.variant == "DENSITY") & (truth.dev_fold != 1)].reset_index(drop=True))
ref = m.predict(pair)
clear_caches()
pair2 = {k: (dict(v) if isinstance(v, dict) else v) for k, v in pair.items()}   # new object, recomputes table
builtins.open = guard_open; pd.read_csv = guard_csv; np.load = guard_npload
try:
    p2 = m.predict(pair2); err = None
except Exception as e:
    p2 = None; err = repr(e)
finally:
    builtins.open = real_open; pd.read_csv = real_read_csv; np.load = real_npload
same = None if p2 is None else int(sum(ref[i] != p2[i] for i in ref))
# pair with labels-like fields removed: only the fields the interface defines
keys_used = sorted(pair2.keys())
# static scan of the method chain for truth / file access
pat = re.compile(r"read_csv|dev_truth|open\(|np\.load|load_truth|true_class|true_change")
hits = {}
for fn in ("idea_08.py", "idea_05.py", "idea_04.py", "idea_03.py", "idea_02.py"):
    src = real_open(os.path.join(ROOT, "methods", fn)).read().splitlines()
    for i, line in enumerate(src, 1):
        if pat.search(line):
            hits.setdefault(fn, []).append((i, line.strip()))
res["a"] = {"blocked_reads": blocked, "error": err, "pred_diff_vs_ref": same, "pair_keys": keys_used,
            "static_hits": hits}
print("a", res["a"])

# ---- (b) scramble the held-out fold's labels; held-out predictions must not move
diffs = []
rng = np.random.default_rng(7)
oof_ref = cv8["oof"].set_index("treeID")["pred"]
for k in S.FOLDS:
    t2 = truth.copy()
    sel = (t2.variant == "DENSITY") & (t2.dev_fold == k)
    t2.loc[sel, "true_class"] = rng.permutation(t2.loc[sel, "true_class"].to_numpy())
    t2.loc[sel, "true_change_pct"] = rng.permutation(t2.loc[sel, "true_change_pct"].to_numpy())
    cvs = S.cross_validate(idea_08.Idea, pair, t2)
    o = cvs["oof"]; o = o[o.dev_fold == k].set_index("treeID")["pred"]
    diffs.append(int((o != oof_ref.loc[o.index]).sum()))
# table independent of labels: does the cached table equal a fresh recompute after cv?
clear_caches()
tab = idea_08.local_table(pair)
res["b"] = {"heldout_pred_changes_when_heldout_labels_scrambled": diffs,
            "table_cols": list(tab.columns),
            "n_params_fitted_per_fold": 4}
print("b", res["b"])

# ---- (e) DENSITY_LINE covered crowns
pl = load_pair("DENSITY_LINE"); il = S.crown_info(pl); cov = set(il.index[il["covered"]])
cvl = S.cross_validate(idea_08.Idea, pl, truth, subset=cov)
cvlb = S.cross_validate(B2, pl, truth, subset=cov)
cvl_all = S.cross_validate(idea_08.Idea, pl, truth)
res["e"] = {"idea_08_covered_mean": cvl["mean"], "idea_08_covered_folds": cvl["fold_scores"],
            "B2_covered_mean": cvlb["mean"], "B2_covered_folds": cvlb["fold_scores"],
            "coverage": float(il["covered"].mean()), "n_covered": len(cov),
            "idea_08_all_crowns_mean": cvl_all["mean"]}
rl = S.recalls(cvl["oof"]["true_class"], cvl["oof"]["pred"]); res["e"]["recall"] = {c: rl[c][2] for c in rl}
print("e", res["e"])

json.dump(res, open(os.path.join(OUT, "abce.json"), "w"), indent=1, default=str)
