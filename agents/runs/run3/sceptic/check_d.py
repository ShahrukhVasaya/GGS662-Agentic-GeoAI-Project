"""Check (d): common-scale test. hag of each crown x one random factor U(0.7, 1.4), same factor on both epochs.
Usage: check_d.py [seed] [floor]   floor = re-apply the 0.5 m data floor after scaling."""
import json
from common import *

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20261130
floor = len(sys.argv) > 2 and sys.argv[2] == "floor"
truth = load_truth()
pair = load_pair("DENSITY")
cv8 = S.cross_validate(idea_08.Idea, pair, truth)
cvb = S.cross_validate(B2, pair, truth)
sp, fac = scaled_pair(pair, seed=seed, reapply_floor=floor)
clear_caches()   # caches are keyed by id(pair): never let a scaled pair reuse the unscaled table
cv8s = S.cross_validate(idea_08.Idea, sp, truth)
cvbs = S.cross_validate(B2, sp, truth)


def changed(a, b):
    a = a.set_index("treeID")["pred"]; b = b.set_index("treeID")["pred"].loc[a.index]
    return int((a != b).sum()), len(a)


c8, n = changed(cv8["oof"], cv8s["oof"]); cb, _ = changed(cvb["oof"], cvbs["oof"])
# where do the changes fall
o = cv8["oof"].set_index("treeID")[["true_class", "pred"]].join(cv8s["oof"].set_index("treeID")["pred"].rename("pred_s"))
o["fac"] = fac.loc[o.index]
o["fac_bin"] = pd.cut(o["fac"], [0.7, 0.85, 1.0, 1.15, 1.4])
ch = o[o.pred != o.pred_s]
by_fac = o.groupby("fac_bin", observed=True).apply(lambda s: float((s.pred != s.pred_s).mean())).to_dict()
trans = ch.groupby(["true_class", "pred", "pred_s"]).size().to_dict()
res = {"seed": seed, "floor": floor,
       "idea_08": {"orig": cv8["mean"], "scaled": cv8s["mean"], "scaled_folds": cv8s["fold_scores"],
                   "changed": c8, "n": n, "share": c8 / n,
                   "fold_params_orig": cv8["fold_params"], "fold_params_scaled": cv8s["fold_params"]},
       "B2": {"orig": cvb["mean"], "scaled": cvbs["mean"], "changed": cb, "share": cb / n},
       "change_share_by_factor_bin": {str(k): v for k, v in by_fac.items()},
       "transitions": {str(k): v for k, v in trans.items()}}
# table-level shift: how much do pct / sd move?
clear_caches(); t0 = idea_08.local_table(pair); t1 = idea_08.local_table(sp)
dp = (t1["pct"] - t0["pct"]).abs(); ds = (t1["sd_pct"] - t0["sd_pct"]).abs()
res["table_shift"] = {"pct_abs_diff_median": float(dp.median()), "pct_abs_diff_p95": float(dp.quantile(.95)),
                      "pct_abs_diff_max": float(dp.max()), "sd_abs_diff_median": float(ds.median()),
                      "n1_changed": int((t0["n1"] != t1["n1"]).sum()), "n2_changed": int((t0["n2"] != t1["n2"]).sum())}
print(json.dumps(res, indent=1, default=str))
json.dump(res, open(os.path.join(OUT, f"d_{seed}_{'floor' if floor else 'plain'}.json"), "w"), indent=1, default=str)
