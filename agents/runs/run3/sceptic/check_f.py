"""Check (f): split the pooled out-of-fold gain of idea_08 over B2 by epoch1 returns bin (scorer RET_BINS).
Pooled primary = (1/3) sum_c hits_c / n_c, so the gain splits exactly over crowns and therefore over bins.
Needs sceptic/out/idea_08_oof.csv and B2_oof.csv from check_abc.py."""
import json
from common import *

truth = load_truth()
pair = load_pair("DENSITY")
info = S.crown_info(pair)
a = pd.read_csv(os.path.join(OUT, "idea_08_oof.csv")).set_index("treeID")
b = pd.read_csv(os.path.join(OUT, "B2_oof.csv")).set_index("treeID")
d = a[["true_class", "pred"]].join(b["pred"].rename("pred_b2")).join(info[["returns_bin", "n_epoch1"]])
nc = d["true_class"].value_counts()
d["w"] = 1.0 / (3 * d["true_class"].map(nc))
d["gain"] = d["w"] * ((d.pred == d.true_class).astype(int) - (d.pred_b2 == d.true_class).astype(int))
d["vanished"] = False
tab = idea_08.local_table(pair)
d.loc[:, "vanished"] = ((tab["n1"] > 0) & (tab["n2"] == 0)).reindex(d.index).to_numpy()
tot = d["gain"].sum()
rows = []
for _, _, lab in S.RET_BINS:
    s = d[d.returns_bin == lab]
    g = s["gain"].sum()
    rows.append({"bin": lab, "n": len(s), "n_by_class": s.true_class.value_counts().to_dict(),
                 "gain_points": g, "share_of_gain": g / tot,
                 "fixed": int(((s.pred == s.true_class) & (s.pred_b2 != s.true_class)).sum()),
                 "broken": int(((s.pred != s.true_class) & (s.pred_b2 == s.true_class)).sum()),
                 "gain_from_vanished_rule": s.loc[s.vanished, "gain"].sum(),
                 "acc_idea08": float((s.pred == s.true_class).mean()), "acc_B2": float((s.pred_b2 == s.true_class).mean())})
by_class = d.groupby("true_class")["gain"].sum().to_dict()
res = {"total_pooled_gain": tot, "vanished_rule_gain": d.loc[d.vanished, "gain"].sum(), "by_bin": rows,
       "by_class": by_class}
print(json.dumps(res, indent=1, default=str))
json.dump(res, open(os.path.join(OUT, "f.json"), "w"), indent=1, default=str)
