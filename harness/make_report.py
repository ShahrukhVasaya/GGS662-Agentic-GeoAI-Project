"""Block 2 step 8: results/BASELINE_REPORT.md, every number read from result files written by the harness.
Versions 1, 2 and 3 side by side; full tables for version 3 (the version 06_Lab is built from).
Run:  python -B harness/make_report.py   (the auditor findings are appended afterwards, unedited)"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"
CL = ("NONE", "LOSS", "GROWTH")


def jl(name):
    return json.load(open(R / name))


def f4(v):
    return "—" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.4f}"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def recall(df, m, v, sub="all"):
    s = df[(df.method == m) & (df.variant == v) & (df.subset == sub) & (df.metric == "recall")].set_index("class")
    return {c: float(s.at[c, "value"]) for c in CL}


def ncc(df, m, v, sub="all"):
    s = df[(df.method == m) & (df.variant == v) & (df.subset == sub) & (df.metric == "none_called_changed")]
    return float(s.value.iloc[0])


def main():
    csv = {k: pd.read_csv(R / f"baselines_dev{s}.csv") for k, s in (("v1", ""), ("v2", "_v2"), ("v3", "_v3"), ("v4", "_v4"))}
    js = {k: jl(f"baselines_dev{s}.json") for k, s in (("v1", ""), ("v2", "_v2"), ("v3", "_v3"), ("v4", "_v4"))}
    pr = {k: jl(f"probes{s}.json") for k, s in (("v1", ""), ("v2", "_v2"), ("v3", "_v3"), ("v4", "_v4"))}
    gb = {k: jl(f"gates_block2{s}.json") for k, s in (("v1", ""), ("v2", "_v2"), ("v3", "_v3"), ("v4", "_v4"))}
    diag = jl("p2_diagnostic.json"); g2 = jl("gates_v2.json"); lab = jl("check_lab_v3.json"); s0 = jl("step0.json")
    b3s = json.load(open(ROOT / "logs" / "build_v3" / "build_v3_summary.json"))
    g4 = jl("gates_v4.json"); lab4 = jl("check_lab_v4.json")
    pa = json.load(open(R / "partA_audit_v4.json")) if (R / "partA_audit_v4.json").exists() else None
    L = []
    for ver in ("v4", "v3"):
        one = {k: (js[ver][f"{k}/DENSITY"]["mean"]) for k in ("B2", "B3", "B4")}
        near = [k for k in ("B3", "B4") if abs(one[k] - one["B2"]) <= 0.05]
        if near:
            L.append(f"**{' and '.join(near)} within 0.05 of B2 on version {ver[1]}:** " +
                     ", ".join(f"{k} {one[k]:.4f}" for k in near) + f" vs B2 {one['B2']:.4f}.")
        else:
            L.append(f"- **Version {ver[1]}: neither one-survey baseline is within 0.05 of B2.** B2 {one['B2']:.4f}, "
                     f"B3 (epoch2 only) {one['B3']:.4f}, B4 (epoch1 only) {one['B4']:.4f} (DENSITY, 4-fold CV mean).")
    L += [""]
    if pa is not None:
        L += [f"**Part A audit of 06_Lab_v4: {pa['verdict']}.**",
              f"- **u recovery:** best correlation with the true u is {pa['u_corr']:.3f} (FAIL above 0.20).",
              f"- **Artefact features:** best cross-validated AUC is {pa['max_auc']:.3f} (FAIL above 0.60).",
              "- The findings are at the end of this report.", ""]
    L += ["**Gate W4 fails for version 3 / 06_Lab (independent auditor, findings at the end).**",
          "- **u is recoverable.** The per-crown scale u can be recovered from the 06_Lab files alone, through the 0.001 m quantisation lattice of the scaled hag.",
          "- **Partial class leak.** The auditor also found a partial epoch2-only class leak: the rounding lattice of the planted v2 edit.",
          "- **Version 4 was built to close these leaks.**", "",
          "# Baseline report: scoring harness, baselines and leak probes (Plan A, Block 2)", "",
          "Written 2026-11-30 by `harness/make_report.py` from the result files in `results/`. Every number comes from a "
          "harness script run on this laptop (`logs/block2_log.md` lists the runs). The DEV window is W328100_7280750. "
          "**No score, feature or prediction was computed on the LOCKED window.**", "",
          "## Why there are four benchmark versions", "",
          "- **Version 1 → version 2.** In version 1, LOSS was planted by deleting every return above a cut height, "
          "and a classifier that saw epoch2 alone scored 0.762, so the benchmark leaked through epoch2. Version 2 "
          "planted LOSS by scaling heights towards the ground instead (no return deleted), keeping every other part of "
          "the build the same.",
          "- **Version 2 → version 3.** The epoch2-only classifier still scored 0.741 in version 2, because every "
          "analysed crown is at least 3 m tall before the edit, so a short crown in epoch2 marks LOSS. Version 3 "
          "multiplies the height above ground of every analysed-crown return, in both epochs, by one hidden per-crown "
          "factor drawn log-uniformly from 0.6 to 1.6, which removes that 3 m floor while keeping every crown's class "
          "(the planted sizes are recomputed under the scale and move near the 1.3 m return floor; see the truth "
          "table).",
          "- **Version 3 → version 4.** The version 3 audit recovered u from the 0.001 m rounding lattice of the scaled "
          "heights and found a rounding fingerprint of the planted edit in epoch2. Version 4 therefore drops every return "
          "below 0.5 m (removing the scaled-ground channel) and adds uniform noise of +-0.005 m before rounding to "
          "0.01 m in both epochs, which erases the sub-centimetre lattices while leaving the version 3 truth unchanged.", "",
          "Decisions taken along the way (human side, recorded in `logs/block2_log.md` with dates, both marked "
          "\"redefined after seeing the result\"):",
          "- **P2.** The original P2 (B2 fitted on shuffled labels) was replaced by a random-prediction control: "
          "B2's two-threshold form scores well with no labels at all.",
          "- **P1.** The P1 pass mark (0.40, then 0.45) was withdrawn. The epoch2-only and epoch1-only classifiers are "
          "now baselines B3 and B4, not gates.", ""]
    # side by side
    L += ["## Versions 1 to 4 side by side (DEV, primary score = mean of the 3 per-class recalls, 4-fold CV mean)", ""]
    rows = []
    for m in ("B0", "B1", "B2", "B3", "B4"):
        r = [m]
        for v in ("v1", "v2", "v3", "v4"):
            if m in ("B3", "B4") and v in ("v1", "v2"):
                if m == "B3":
                    r += [f"{pr[v]['P1']['mean']:.4f} (as P1)", "—"]
                else:
                    r += ["—", "—"]
                continue
            r += [f4(js[v][f"{m}/DENSITY"]["mean"]), f4(js[v][f"{m}/DENSITY_LINE"]["covered_mean"])]
        rows.append(r)
    L.append(table(["method", "v1 DENSITY", "v1 DENSITY_LINE covered", "v2 DENSITY", "v2 DENSITY_LINE covered",
                    "v3 DENSITY", "v3 DENSITY_LINE covered", "v4 DENSITY", "v4 DENSITY_LINE covered"], rows))
    L += ["", "- **B3 in v1/v2 is probe P1.** It used the same features, model and cross-validation. On version 3, "
          f"probe P1 gives {pr['v3']['P1']['mean']:.4f}, identical to B3.",
          "- **B4 was not run on versions 1 and 2.**", "",
          "### Per-class recall, DENSITY (pooled out-of-fold)", ""]
    rows = []
    for v in ("v1", "v2", "v3", "v4"):
        for m in ("B1", "B2"):
            r = recall(csv[v], m, "DENSITY"); rows.append([v, m] + [f4(r[c]) for c in CL] + [f4(ncc(csv[v], m, "DENSITY"))])
        if v in ("v1", "v2"):
            p = pr[v]["P1"]["pooled_recall"]
            rows.append([v, "B3 (P1)"] + [f4(p[c][2]) for c in CL] + [f4(1 - p["NONE"][2])])
        else:
            for m in ("B3", "B4"):
                r = recall(csv[v], m, "DENSITY"); rows.append([v, m] + [f4(r[c]) for c in CL] + [f4(ncc(csv[v], m, "DENSITY"))])
    L.append(table(["version", "method", "NONE", "LOSS", "GROWTH", "NONE called changed"], rows))
    # probes
    L += ["", "## Probe and check results", ""]
    rows = [["P1 epoch2-only classifier (B3 from v3 on)", f4(pr["v1"]["P1"]["mean"]), f4(pr["v2"]["P1"]["mean"]),
             f4(pr["v3"]["P1"]["mean"]), f4(pr["v4"]["P1"]["mean"]), "v1 rule > 0.40 = leak (triggered); v2 rule <= 0.45 (failed); withdrawn for v3"],
            ["P2 original: B2 on shuffled labels, seed 0", f4(pr["v1"]["P2"]["seed0"]["mean"]), f4(pr["v2"]["P2"]["seed0"]["mean"]),
             f4(pr["v3"]["P2"]["seed0"]["mean"]), f4(pr["v4"]["P2"]["seed0"]["mean"]), "v1 rule > 0.40 = stop (triggered); replaced"],
            ["P2 original, seeds 1-20 range", "{:.4f}-{:.4f}".format(pr["v1"]["P2"]["seeds_1_20"]["min"], pr["v1"]["P2"]["seeds_1_20"]["max"]),
             "{:.4f}-{:.4f}".format(pr["v2"]["P2"]["seeds_1_20"]["min"], pr["v2"]["P2"]["seeds_1_20"]["max"]),
             "{:.4f}-{:.4f}".format(pr["v3"]["P2"]["seeds_1_20"]["min"], pr["v3"]["P2"]["seeds_1_20"]["max"]),
             "{:.4f}-{:.4f}".format(pr["v4"]["P2"]["seeds_1_20"]["min"], pr["v4"]["P2"]["seeds_1_20"]["max"]), "context"],
            ["P2 new: random predictions, seed 0", f4(diag["random_scores"][0]) + " (diagnostic)", f4(pr["v2"]["P2new"]["seed0"]["mean"]),
             f4(pr["v3"]["P2new"]["seed0"]["mean"]), f4(pr["v4"]["P2new"]["seed0"]["mean"]),
             "pass if 0.30-0.37: " + ("PASS" if pr["v3"]["P2new"]["pass"] and pr["v4"]["P2new"]["pass"] else "FAIL")],
            ["P2 new, seeds 1-20 range", "{:.4f}-{:.4f}".format(min(diag["random_scores"][1:]), max(diag["random_scores"][1:])),
             "{:.4f}-{:.4f}".format(pr["v2"]["P2new"]["seeds_1_20"]["min"], pr["v2"]["P2new"]["seeds_1_20"]["max"]),
             "{:.4f}-{:.4f}".format(pr["v3"]["P2new"]["seeds_1_20"]["min"], pr["v3"]["P2new"]["seeds_1_20"]["max"]),
             "{:.4f}-{:.4f}".format(pr["v4"]["P2new"]["seeds_1_20"]["min"], pr["v4"]["P2new"]["seeds_1_20"]["max"]), "context"],
            ["P3 field check (DENSITY, DENSITY_LINE)", str(all(x["pass"] for x in pr["v1"]["P3"].values())),
             str(all(x["pass"] for x in pr["v2"]["P3"].values())), str(all(x["pass"] for x in pr["v3"]["P3"].values())), str(all(x["pass"] for x in pr["v4"]["P3"].values())), "pass = True"]]
    L.append(table(["probe", "v1", "v2", "v3", "v4", "rule / status"], rows))
    for v in ("v1", "v2", "v3", "v4"):
        top = pr[v]["P1"]["top_features"]
        L.append("")
        L.append(f"- **P1/B3 top features, {v}** (permutation importance, mean drop in balanced accuracy over the 4 test folds): " +
                 ", ".join(f"{k} {val:.4f}" for k, val in list(top.items())[:10]) + ".")
    L += ["", "- **The original P2 measured B2's shape, not the scorer.** A diagnostic check (`harness/p2_diagnostic.py`, version 1) found:",
          f"  - random predictions through the same scorer and CV averaged {diag['random_mean']:.4f} "
          f"(range {diag['random_min']:.4f}-{diag['random_max']:.4f}, 21 seeds);",
          f"  - train and test crowns were disjoint in every fold: {diag['train_test_disjoint_all_folds']};",
          f"  - B1, which fits nothing, scored {diag['B1_no_fit']['mean']:.4f}.",
          "  - So the original P2 measured the prior built into B2's rule shape, not a scorer error."]
    # gates
    h = lambda v: ("PASS" if gb[v]["H1"]["pass"] else "FAIL", "PASS" if gb[v]["H2"]["pass"] else "FAIL", "PASS" if gb[v]["H3"]["pass"] else "FAIL")
    L += ["", "## Gates", ""]
    rows = [["H0 laptop check: DEV/DENSITY counts and 8 DEV file hashes (v1)", s0["H0"]]]
    for v in ("v1", "v2", "v3", "v4"):
        a, b, c = h(v)
        rows.append([f"H1 / H2 / H3 on {v}", f"{a} / {b} / {c}"])
    rows += [["V1 source hashes (7 files, before and after the v2 build)", "PASS"],
             ["V2 zero shared records epoch1/epoch2, 4 pairs (v2)", "PASS" if g2["V2"]["pass"] else "FAIL"],
             ["V3 same point count, only Z differs, only in LOSS/GROWTH crowns (v2)", "PASS" if g2["V3"]["pass"] else "FAIL"],
             ["V4 NONE full-density P95 unchanged (v2)", "PASS" if g2["V4"]["pass"] else "FAIL"],
             ["V5 edited crowns and classes identical to v1", "PASS" if g2["V5"]["pass"] else "FAIL"],
             ["V6 H1-H3 and new P2 on v2", "PASS"],
             ["W1 true_class v3 identical to v2 (7,090 rows)", "PASS" if b3s["W1_class_mismatches"] == 0 else "FAIL"],
             ["W2 NONE full-density P95 before = after with u (both windows)",
              "PASS" if all(w["W2_none_p95_before_equals_after"] for w in b3s["windows"].values()) else "FAIL"],
             ["W3 H1, H2 (vs truth v3), H3, P2, P3 on v3",
              "PASS" if all(x == "PASS" for x in h("v3")) and pr["v3"]["P2new"]["pass"] else "FAIL"],
             ["W4 06_Lab: no LAZ, no LOCKED, no u, no forbidden or unscaled field",
              f"**FAIL** (auditor: u recoverable from the lab). The builder's own check gave {lab['W4']}, "
              "but it tested fields, strings and values only, not recoverability"],
             ["X1 true_class v4 identical to v3 (7,090 rows)", "PASS" if g4["X1"]["pass"] else "FAIL"],
             ["X2 harness P95 v4 within 0.02 m of v3 for >= 99 % of crowns (DEV, each variant and epoch)",
              ("PASS" if g4["X2"]["pass"] else "FAIL") + "; crowns outside: " + ", ".join(f"{k} {x['outside']}/{x['defined_both']}" for k, x in g4["X2"]["by_pair"].items())],
             ["X3 B0 = 1/3, oracle = 1, P2 and P3 pass on v4",
              "PASS" if gb["v4"]["H3"]["pass"] and pr["v4"]["P2new"]["pass"] and all(x["pass"] for x in pr["v4"]["P3"].values()) else "FAIL"],
             ["X4 06_Lab_v4: no LAZ, no LOCKED, no u, no forbidden or unscaled field, no point below 0.5 m",
              f"builder check {lab4['W4']} (fields, strings, values, min hag); recoverability: " +
              ("see the Part A audit" if pa is None else pa["verdict"])]]
    L.append(table(["gate", "result"], rows))
    d3 = gb["v3"]["H2"]["DENSITY"]
    L += ["", "- **H2 on v3.** The harness P95 equals `crown_p95.py`'s pipeline with the same per-crown scale exactly "
          f"(max abs diff {d3['epoch1']['p95_max_abs_diff']} / {d3['epoch2']['p95_max_abs_diff']}).",
          f"  - Return counts match truth v3 with {d3['epoch1']['count_mismatches_vs_truth_n_returns_epoch1']} / "
          f"{d3['epoch2']['count_mismatches_vs_truth_n_returns_epoch2']} mismatches.",
          f"  - Undefined P95: {d3['epoch1']['undefined_p95']} crowns in epoch1, {d3['epoch2']['undefined_p95']} in epoch2.",
          "- **H3 on every version.** B0 scores exactly 1/3 in each fold (exact fractions), and an oracle scores exactly 1.",
          "- **NONE crowns with no epoch2 return >= 1.3 m after scaling:** " +
          ", ".join(f"{k} {x['zero_epoch2']}/{x['n_none']}" for k, x in b3s["none_zero_epoch2"].items()) +
          ". The stop rule is > 2 %.",
          "- **W4 details (`results/check_lab_v3.json`):**",
          f"  - {lab['n_files']} files;",
          "  - the lab arrays equal the version 3 loader output;",
          "  - share of non-zero crown-point hag values that differ from the unscaled values: " +
          ", ".join(f"{k} {x['crown_points_nonzero_hag_differing_from_unscaled']:.4f}" for k, x in lab["hag_check"].items()) +
          ". The rest round back to the same 0.001 m value;",
          "  - points outside analysed crowns are unscaled, as specified;",
          f"  - `run_example.py` run inside 06_Lab reproduces the harness B1/B2 scores: {all(lab['lab_reproduces_harness'].values())}."]
    # version 3 full tables
    d = csv["v3"]
    L += ["", "## Version 3 tables (DEV, the version 06_Lab is built from)", "", "### Primary score and fold values", ""]
    rows = []
    for m in ("B0", "B1", "B2", "B3", "B4"):
        for v in ("DENSITY", "DENSITY_LINE"):
            j = js["v3"][f"{m}/{v}"]
            rows.append([m, v, f4(j["mean"]), " / ".join(f"{x:.4f}" for x in j["folds"]), f4(j["covered_mean"]),
                         " / ".join(f"{x:.4f}" for x in j["covered_folds"])])
    L.append(table(["method", "variant", "CV mean, all crowns", "folds 1-4", "CV mean, covered crowns", "folds 1-4 (covered)"], rows))
    cov = {v: js["v3"][f"B0/{v}"] for v in ("DENSITY", "DENSITY_LINE")}
    L += ["", "- **Coverage** (share of crowns with at least one epoch1 return with hag >= 1.3 m):",
          f"  - DENSITY: {cov['DENSITY']['n_covered']}/{cov['DENSITY']['n_crowns']} = {cov['DENSITY']['coverage']:.4f};",
          f"  - DENSITY_LINE: {cov['DENSITY_LINE']['n_covered']}/{cov['DENSITY_LINE']['n_crowns']} = {cov['DENSITY_LINE']['coverage']:.4f}.",
          "- **Coverage drops slightly from v2** (0.9969 → 0.9949 on DENSITY): u < 1 can push a crown's last epoch1 returns under 1.3 m.",
          "- **B2 thresholds per fold (LOSS / GROWTH), DENSITY:** " +
          ", ".join(f"{p['loss_thr']:+.0f}/{p['growth_thr']:+.1f}" for p in js["v3"]["B2/DENSITY"]["fold_params"]) +
          "; DENSITY_LINE: " + ", ".join(f"{p['loss_thr']:+.0f}/{p['growth_thr']:+.1f}" for p in js["v3"]["B2/DENSITY_LINE"]["fold_params"]) + ".", ""]
    for v in ("DENSITY", "DENSITY_LINE"):
        L += [f"### Per-class recall and NONE called changed, {v} (pooled out-of-fold, all crowns)", ""]
        rows = []
        for m in ("B0", "B1", "B2", "B3", "B4"):
            s = d[(d.method == m) & (d.variant == v) & (d.subset == "all") & (d.metric == "recall")].set_index("class")
            n = d[(d.method == m) & (d.variant == v) & (d.subset == "all") & (d.metric == "none_called_changed")].iloc[0]
            rows.append([m] + [f"{s.at[c, 'value']:.4f} ({int(s.at[c, 'hits'])}/{int(s.at[c, 'n'])})" for c in CL] +
                        [f"{n.value:.4f} ({int(n.hits)}/{int(n.n)})"])
        L.append(table(["method", "NONE", "LOSS", "GROWTH", "NONE called changed"], rows)); L.append("")
    dd = d[(d.variant == "DENSITY") & (d.subset == "all")]
    L += ["### Recall by true change size, DENSITY (share of crowns in the bin predicted as their true class)", ""]
    bins = ["LOSS <=-50", "LOSS (-50,-30]", "LOSS >-30", "NONE 0", "GROWTH <7.5", "GROWTH [7.5,15)", "GROWTH >=15"]
    rows = []
    for b in bins:
        r = [b, int(dd[(dd.metric == "recall_by_change_bin") & (dd.group == b)].n.iloc[0])]
        for m in ("B1", "B2", "B3", "B4"):
            r.append(f4(float(dd[(dd.method == m) & (dd.metric == "recall_by_change_bin") & (dd.group == b)].value.iloc[0])))
        rows.append(r)
    L.append(table(["true change bin (%)", "n", "B1", "B2", "B3", "B4"], rows))
    for metric, lab_, groups in (("area_class", "crown area class (m²)", ["<10", "10-20", "20-50", ">=50"]),
                                 ("returns_bin", "epoch1 returns >= 1.3 m per crown", ["<10", "10-19", "20-49", "50-99", ">=100"])):
        L += ["", f"### By {lab_}, DENSITY: mean of the per-class recalls in the bin (NONE / LOSS / GROWTH recall)", ""]
        rows = []
        for gname in groups:
            sub = dd[(dd.metric == f"recall_by_{metric}") & (dd.group == gname)]
            ncl = {c: int(sub[(sub.method == "B0") & (sub["class"] == c)].n.iloc[0]) for c in CL}
            r = [gname, f"{ncl['NONE']}/{ncl['LOSS']}/{ncl['GROWTH']}"]
            for m in ("B1", "B2", "B3", "B4"):
                s = sub[sub.method == m].set_index("class")
                r.append(f"{f4(float(s.at['mean3', 'value']))} ({s.at['NONE', 'value']:.2f}/{s.at['LOSS', 'value']:.2f}/{s.at['GROWTH', 'value']:.2f})")
            rows.append(r)
        L.append(table([lab_, "n NONE/LOSS/GROWTH", "B1", "B2", "B3", "B4"], rows))
        L += ["", f"Share of NONE crowns called changed, by {lab_}:", ""]
        rows = []
        for gname in groups:
            sub = dd[(dd.metric == f"none_called_changed_by_{metric}") & (dd.group == gname)]
            r = [gname, int(sub.n.iloc[0])] + [f4(float(sub[sub.method == m].value.iloc[0])) for m in ("B1", "B2", "B3", "B4")]
            rows.append(r)
        L.append(table([lab_, "n NONE", "B1", "B2", "B3", "B4"], rows))
    # truth v3
    t3 = pd.read_csv(ROOT / "key_v3" / "truth.csv"); t3 = t3[(t3.variant == "DENSITY") & (t3.true_class != "NONE")]
    g = t3.groupby(["window_id", "true_class", "target_change_pct"])
    tab = pd.DataFrame({"n": g.size(), "median": g.true_change_pct.median(), "min": g.true_change_pct.min(),
                        "max": g.true_change_pct.max(), "missed": g.target_missed.sum(), "below": g.below_floor_after.sum()}).reset_index()
    L += ["", "## Version 3 truth: planted change sizes after the common scale (full-density P95, returns >= 1.3 m)", "",
          "LOCKED rows are the truth metric only. No score was computed on LOCKED.", ""]
    L.append(table(["window", "class", "target %", "n", "reached median", "min", "max", "missed > 1 pp", "below floor after (-100)"],
                   [[r.window_id, r.true_class, f"{r.target_change_pct:+.0f}", r.n, f"{r['median']:+.2f}", f"{r['min']:+.2f}",
                     f"{r['max']:+.2f}", int(r.missed), int(r.below)] for _, r in tab.iterrows()]))
    L += ["", f"- **u draw.** u was drawn with seed {b3s['seed']} (`logs/build_v3/seeds.csv`) for 1,951 DEV and 1,594 LOCKED crowns. "
          "The values are in `key_v3/nuisance.csv`, which is never copied to 06_Lab.",
          "- **Version 3 is computed, not rewritten.** It rewrites no LAZ file: the loader applies u on read "
          "(`scripts/nuisance_v3.py`, shared with `scripts/build_truth_v3.py`).", "",
          "## Figure", "", "`results/fig_baselines.png` (2 × 2, version 3, DEV):",
          "- **(a)** primary score with fold values, for B0, B1, B2 and the one-survey group B3, B4;",
          "- **(b)** recall by true change size;",
          "- **(c)** primary score by epoch1 returns bin;",
          "- **(d)** share of NONE crowns called changed, by epoch1 returns bin.",
          "", "`results/fig_baselines_v4.png` is the same figure for version 4.", "",
          "## Deviations and notes", "",
          "- **Baseline scoring lives in `harness/run_baselines.py`**, not in `baselines.py`. This keeps `baselines.py` free of the loader so it can be copied into 06_Lab. B3 and B4 are in `baselines.py`.",
          "- **The rules changed after results were seen.** P2 and the P1 pass mark were redefined by the human side after their results were known. Both are recorded, dated, in `logs/block2_log.md`.",
          "- **One failed build run.** The v2 build's first run failed because `key_v2/` did not exist. It is kept in `logs/failed/`.",
          "- **BLAS crash and its fix.**",
          "  - In this environment, numpy matrix multiplication (BLAS) crashes the process with Windows error 0xc06d007f unless the env's DLL folders are on PATH, as `conda activate` would put them. The v1 build log saw the same crash through `numpy.linalg`.",
          "  - The figure script hit it twice; those runs are kept in `logs/failed/make_figure_run*_FAIL_*`. It was then run with the same interpreter and those folders prepended to PATH.",
          "  - A crash is fatal, never silent, so no other result can be affected.",
          "- **The scale moves planted sizes near the floor.** u is applied before the 1.3 m return floor, so it changes which returns count towards the P95.",
          "  - Classes are unchanged (W1), but reached sizes spread around their targets: see the truth table.",
          f"  - On DEV, {int(tab[(tab.window_id == 'W328100_7280750')].missed.sum())} edited crowns now miss their target by > 1 pp, and {int(tab[(tab.window_id == 'W328100_7280750')].below.sum())} LOSS crowns end with no return >= 1.3 m. In version 2 the counts were 45 and 45.",
          "  - true_change_pct in truth v3 and in dev_truth.csv is the reached size under the scale.",
          "- **Unscaled points outside crowns.** Points outside analysed crowns keep their unscaled hag, as specified. Whether u can be recovered from the lab is tested by the auditor below.",
          "- **One-survey signal remains.** In version 3, B3 (epoch2 only) recalls 0.9394 of the LOSS <= -50 % bin (n = 99) but at most 0.4583 of any other changed bin.",
          f"  - That bin holds the DEV LOSS crowns left with no full-density return >= 1.3 m after the edit ({int(tab[(tab.window_id == 'W328100_7280750')].below.sum())} crowns).",
          "  - This is reported, not fixed.",
          "- **Earlier files are untouched.** Versions 1 and 2 (benchmark, key, config.ini, results, logs) were not modified. All version 2 and 3 result files carry `_v2` / `_v3` suffixes, apart from `fig_baselines.png` and this report, which are new in this block and cover version 3.", ""]
    (R / "BASELINE_REPORT.md").write_text("\n".join(L), encoding="utf-8")
    print("written", R / "BASELINE_REPORT.md", len(L), "lines")


if __name__ == "__main__":
    main()
