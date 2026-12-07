"""Gates V2-V5 on benchmark version 2 (Block 2b). Build checks only: no score, feature or prediction.
V2, V3 and V4 read the LOCKED pair / key files for record identity and the truth metric, as the v1 gates did.
V2  epoch1 and epoch2 share zero identical records (full raw record bytes) in all four pairs.
V3  full_before and full_after have the same number of points; only Z differs, and only inside LOSS/GROWTH crowns.
V4  NONE crowns have identical full-density P95 before and after (recomputed with crown_p95 functions).
V5  edited crowns, their classes and target sizes are identical to version 1 (key/truth.csv vs key_v2/truth.csv).
Also: LOSS/GROWTH reached-size table for the report.
Run:  python -B harness/gates_v2.py   -> results/gates_v2.json, results/edits_reached_v2.csv"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import laspy

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import crown_p95 as cp  # noqa: E402

B2 = ROOT / "benchmark_v2"; K2 = ROOT / "key_v2"; K1 = ROOT / "key"
WINDOWS = ("W328100_7280750", "W327600_7280500")
VARIANTS = ("DENSITY", "DENSITY_LINE")
OUT = ROOT / "results"


def records(path):
    a = laspy.read(path).points.array
    return np.ascontiguousarray(a).view(np.dtype((np.void, a.dtype.itemsize))).ravel(), a


def main():
    res = {}
    # V2
    v2 = {}
    for w in WINDOWS:
        for v in VARIANTS:
            r1, _ = records(B2 / w / v / "epoch1.laz"); r2, _ = records(B2 / w / v / "epoch2.laz")
            v2[f"{w}/{v}"] = {"epoch1": int(len(r1)), "epoch2": int(len(r2)),
                              "shared_records": int(len(np.intersect1d(r1, r2)))}
    res["V2"] = {"pairs": v2, "pass": all(x["shared_records"] == 0 for x in v2.values())}
    print("V2", res["V2"])
    t2 = pd.read_csv(K2 / "truth.csv"); t1 = pd.read_csv(K1 / "truth.csv")
    # V3 + V4
    v3, v4 = {}, {}
    for w in WINDOWS:
        fb = laspy.read(K2 / "fulldensity" / w / "full_before.laz"); fa = laspy.read(K2 / "fulldensity" / w / "full_after.laz")
        A, B = fb.points.array, fa.points.array
        same_n = len(A) == len(B)
        names = [n for n in A.dtype.names if n != "Z"]
        other_equal = bool(same_n and all(np.array_equal(A[n], B[n]) for n in names))
        zchg = A["Z"] != B["Z"]
        x, y = np.asarray(fb.x), np.asarray(fb.y)
        crowns = cp.gpd.read_file(B2 / w / "DENSITY" / "crowns.gpkg", layer="crowns")
        lab, tr = cp.label_grid(crowns)
        tid = cp.assign(x, y, lab, tr)
        tw = t2[(t2.window_id == w) & (t2.variant == "DENSITY")].set_index("crown_id")
        edited = set(tw.index[tw.true_class != "NONE"])
        in_edit = np.isin(tid, list(edited))
        chg_outside = int((zchg & ~in_edit).sum())
        cls_of = tw["true_class"]
        chg_ids = np.unique(tid[zchg])
        v3[w] = {"n_before": int(len(A)), "n_after": int(len(B)), "same_n": same_n,
                 "non_Z_fields_identical": other_equal, "points_Z_changed": int(zchg.sum()),
                 "Z_changed_outside_LOSS_GROWTH": chg_outside,
                 "crowns_with_Z_change_LOSS": int(sum(cls_of.get(i, "") == "LOSS" for i in chg_ids)),
                 "crowns_with_Z_change_GROWTH": int(sum(cls_of.get(i, "") == "GROWTH" for i in chg_ids))}
        v3[w]["pass"] = bool(same_n and other_equal and chg_outside == 0)
        # V4
        dtm = str(B2 / w / "DENSITY" / "dtm.tif"); zs = float(fb.header.scales[2])
        rn = np.asarray(fb.return_number)
        ids = np.array(sorted(tw.index))
        zb = cp.normalise(x, y, np.asarray(fb.z), dtm, zs); za = cp.normalise(np.asarray(fa.x), np.asarray(fa.y), np.asarray(fa.z), dtm, zs)
        pb = cp.crown_p95(tid, zb, rn, ids).set_index("treeID")
        pa = cp.crown_p95(cp.assign(np.asarray(fa.x), np.asarray(fa.y), lab, tr), za, np.asarray(fa.return_number), ids).set_index("treeID")
        none = tw.index[tw.true_class == "NONE"]
        eq = int((pb.loc[none, "P95"].to_numpy() == pa.loc[none, "P95"].to_numpy()).sum())
        ed = tw.index[tw.true_class != "NONE"]
        rec_b = float(np.nanmax(np.abs(pb["P95"].to_numpy() - tw.loc[ids, "p95_full_before_m"].to_numpy())))
        da = pa.loc[ed, "P95"].to_numpy() - tw.loc[ed, "p95_full_after_m"].to_numpy()
        nan_match = bool((np.isnan(pa.loc[ed, "P95"].to_numpy()) == tw.loc[ed, "p95_full_after_m"].isna().to_numpy()).all())
        v4[w] = {"NONE_crowns": int(len(none)), "NONE_identical_P95": eq,
                 "max_abs_diff_recorded_p95_before": rec_b,
                 "edited_max_abs_diff_recorded_p95_after": float(np.nanmax(np.abs(da))),
                 "edited_undefined_after_matches_truth": nan_match,
                 "pass": eq == len(none)}
        print("V3", w, v3[w]); print("V4", w, v4[w])
        del fb, fa, A, B
    res["V3"] = {"windows": v3, "pass": all(v["pass"] for v in v3.values())}
    res["V4"] = {"windows": v4, "pass": all(v["pass"] for v in v4.values())}
    # V5
    k = ["window_id", "variant", "crown_id"]
    m = t1[k + ["true_class", "target_change_pct", "dev_fold"]].merge(
        t2[k + ["true_class", "target_change_pct", "dev_fold"]], on=k, how="outer", suffixes=("_v1", "_v2"), indicator=True)
    v5 = {"rows_v1": int(len(t1)), "rows_v2": int(len(t2)), "rows_not_in_both": int((m["_merge"] != "both").sum()),
          "class_mismatches": int((m.true_class_v1 != m.true_class_v2).sum()),
          "target_mismatches": int((m.target_change_pct_v1 != m.target_change_pct_v2).sum()),
          "dev_fold_mismatches": int((m.dev_fold_v1.fillna(-1) != m.dev_fold_v2.fillna(-1)).sum())}
    v5["pass"] = v5["rows_v1"] == v5["rows_v2"] and v5["rows_not_in_both"] == 0 and v5["class_mismatches"] == 0 \
        and v5["target_mismatches"] == 0 and v5["dev_fold_mismatches"] == 0
    res["V5"] = v5
    print("V5", v5)
    # reached sizes (DENSITY rows; truth is the same in both variants)
    d = t2[(t2.variant == "DENSITY") & (t2.true_class != "NONE")]
    g = d.groupby(["window_id", "true_class", "target_change_pct"])
    tab = pd.DataFrame({"n": g.size(), "reached_median": g.true_change_pct.median(), "reached_min": g.true_change_pct.min(),
                        "reached_max": g.true_change_pct.max(), "missed_gt_1pp": g.target_missed.sum(),
                        "below_floor_after": g.below_floor_after.sum()}).reset_index()
    tab.to_csv(OUT / "edits_reached_v2.csv", index=False)
    print(tab.to_string())
    res["all_pass"] = all(res[g]["pass"] for g in ("V2", "V3", "V4", "V5"))
    json.dump(res, open(OUT / "gates_v2.json", "w"), indent=1, default=str)
    print("V2-V5 all pass:", res["all_pass"])


if __name__ == "__main__":
    main()
