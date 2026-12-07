"""Step 06. Rebuild the headline evidence table and two figures from the published aggregate tables. Needs no data.

Purpose   Brings the evidence together in one place: development cross-validation, the one locked test, the
          robustness set and the bootstrap intervals, for B2+, PRIMARY and SECONDARY. Before the table is built,
          the aggregate files are checked against each other, so a copying error in any of them would stop the step.
Checks    T2 equals results/dev_final_table.csv; T3 equals the scores in docs/locked_run/locked_v4_summary.json;
          T3 recalls equal the counts in T6; T5 equals results/paper_pack/stats_table.csv; the LOCKED differences in
          T5 equal the T3 score differences; B0 (always NONE, the chance baseline) scores 1/3 in T2 and T3; building
          the table twice gives identical bytes.
Inputs    results/paper_pack/T2, T3, T4, T5, T6, stats_table.csv; results/dev_final_table.csv;
          docs/locked_run/locked_v4_summary.json
Outputs   reproduce/outputs/evidence_table.csv, evidence_table.md, fig_evidence_scores.png, fig_differences.png
Runtime   a few seconds.
Run       harness\\run_py.bat -B reproduce\\06_make_tables_figures.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repro_lib as R  # noqa: E402

METHODS = R.RUN_BASELINES + R.RUN_FROZEN                    # B2+, PRIMARY, SECONDARY
LONG = {"B2+": "B2+", "PRIMARY": "method_frozen (PRIMARY)", "SECONDARY": "method_secondary_frozen (SECONDARY)"}
LOCKED_SUMMARY = R.ROOT / "docs" / "locked_run" / "locked_v4_summary.json"
TEST1 = "Test 1 (fit v4, predict v4T)"
# evidence columns: (column name, source table, how to read it)
COLUMNS = (
    ("DEV DENSITY, 4-fold CV", "T2_dev_scores.csv"),
    ("DEV DENSITY_LINE covered, 4-fold CV", "T2_dev_scores.csv"),
    ("LOCKED DENSITY all", "T3_locked_scores.csv"),
    ("LOCKED DENSITY_LINE covered", "T3_locked_scores.csv"),
    ("v4T Test 1 DENSITY (robustness)", "T4_robustness_v4T.csv"),
)
CLOSE = dict(rtol=0, atol=1e-12)


def load():
    t = {n: R.read_table(n) for n in ("T2_dev_scores.csv", "T3_locked_scores.csv", "T4_robustness_v4T.csv",
                                      "T5_differences_intervals.csv", "T6_confusion_locked.csv", "stats_table.csv")}
    t["dev_final_table.csv"] = pd.read_csv(R.ROOT / "results" / "dev_final_table.csv")
    t["summary"] = json.loads(LOCKED_SUMMARY.read_text(encoding="utf-8"))
    return t


def consistency_checks(t):
    t2, t3, t5, t6, st, dft, summ = (t["T2_dev_scores.csv"], t["T3_locked_scores.csv"],
                                     t["T5_differences_intervals.csv"], t["T6_confusion_locked.csv"],
                                     t["stats_table.csv"], t["dev_final_table.csv"], t["summary"])
    n = 0
    for _, r in t2.iterrows():                       # T2 vs dev_final_table.csv
        long = LONG.get(r.method, r.method)
        v = dft.query("method == @long and variant == @r.variant and subset == 'all' and metric == 'primary_cv_mean'")
        assert np.isclose(v["value"].iloc[0], r.primary_mean_of_4_folds, **CLOSE), (r.method, r.variant); n += 1
    for _, r in t3.iterrows():                       # T3 vs locked summary, and T3 recalls vs T6 counts
        key = f"{LONG.get(r.method, r.method)}/{r.variant}"
        s = summ["scores"][key]["primary_all" if r.subset == "all" else "primary_covered"]
        assert np.isclose(s, r.primary, **CLOSE), key; n += 1
        case = f"LOCKED {r.variant} {r.subset}"
        c = t6.query("case == @case and method == @r.method")
        if len(c):
            for k in R.harness_classes():
                rec = c.query("true_class == @k and predicted_class == @k")["n"].sum() / c.query("true_class == @k")["n"].sum()
                assert np.isclose(rec, r[f"recall_{k}"], **CLOSE), (case, r.method, k); n += 1
    cols = ["point_estimate", "ci95_low", "ci95_high", "n_crowns", "n_blocks", "resamples", "seed"]
    assert np.allclose(t5[cols].to_numpy(float), st[cols].to_numpy(float), **CLOSE); n += 1
    for _, r in t5[t5.case.str.startswith("LOCKED")].iterrows():   # LOCKED differences = T3 score differences
        variant, subset = r.case.split()[1], r.case.split()[2]
        m = r.comparison.split(" - ")[0]
        a = t3.query("method == @m and variant == @variant and subset == @subset")["primary"].iloc[0]
        b = t3.query("method == 'B2+' and variant == @variant and subset == @subset")["primary"].iloc[0]
        assert np.isclose(a - b, r.point_estimate, **CLOSE), r.case; n += 1
    chance = [t2.query("method == 'B0'")["primary_mean_of_4_folds"], t3.query("method == 'B0'")["primary"]]
    assert all(np.allclose(c, 1 / 3, **CLOSE) for c in chance), "B0 is not 1/3"; n += 1
    return n


def evidence(t):
    t2, t3, t4, t5 = (t["T2_dev_scores.csv"], t["T3_locked_scores.csv"], t["T4_robustness_v4T.csv"],
                      t["T5_differences_intervals.csv"])
    rows = []
    for m in METHODS:
        d = t2.query("method == @m").set_index("variant")
        l3 = t3.query("method == @m").set_index(["variant", "subset"])
        r4 = t4.query("method == @m and test == @TEST1 and variant == 'DENSITY'")
        vals = [d.loc["DENSITY", "primary_mean_of_4_folds"], d.loc["DENSITY_LINE", "covered_mean_of_4_folds"],
                l3.loc[("DENSITY", "all"), "primary"], l3.loc[("DENSITY_LINE", "covered"), "primary"],
                r4["primary_mean_of_4_folds"].iloc[0]]
        row = {"method": m, **{c: float(v) for (c, _), v in zip(COLUMNS, vals)}}
        for case in t5.case.unique():
            x = t5.query("case == @case and comparison == @m + ' - B2+'")
            row[f"{case}: difference vs B2+ [95 % interval]"] = (
                "-" if x.empty else f"{x.point_estimate.iloc[0]:+.4f} [{x.ci95_low.iloc[0]:+.4f}, {x.ci95_high.iloc[0]:+.4f}]")
        rows.append(row)
    df = pd.DataFrame(rows)
    src = pd.DataFrame([{"method": "source", **{c: f"results/paper_pack/{s}" for c, s in COLUMNS},
                         **{c: "results/paper_pack/T5_differences_intervals.csv" for c in df.columns[1 + len(COLUMNS):]}}])
    return df, src


def to_markdown(df, src):
    head = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    fmt = lambda v: f"{v:.4f}" if isinstance(v, float) else str(v)  # noqa: E731
    body = "".join("| " + " | ".join(fmt(v) for v in r) + " |\n" for r in df.itertuples(index=False))
    return ("Scores are the primary score (mean of the three class recalls). Generated by "
            "reproduce/06_make_tables_figures.py from the published aggregate tables.\n\n" + head + body
            + "| " + " | ".join(src.iloc[0]) + " |\n")


def figures(df, t5, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cols = [c for c, _ in COLUMNS]
    fig, ax = plt.subplots(figsize=(12, 5))
    x = np.arange(len(cols)); w = 0.26
    for i, m in enumerate(METHODS):
        v = df.set_index("method").loc[m, cols].to_numpy(float)
        ax.bar(x + (i - 1) * w, v, w, label=m, color=("#9a9a9a", "#257de0", "#7fb2ec")[i])
    ax.axhline(R.CHECK_CHANCE, color="#191919", lw=1, ls=":", label="chance (1/3)")
    ax.set_xticks(x); ax.set_xticklabels([c.replace(", ", ",\n").replace(" (", "\n(") for c in cols], fontsize=9)
    ax.set_ylim(0, 1); ax.set_ylabel("primary score (mean of 3 class recalls)")
    ax.legend(loc="lower right", fontsize=9); ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Evidence by test (source: results/paper_pack T2, T3, T4)", loc="left")
    fig.savefig(out / "fig_evidence_scores.png", dpi=150, bbox_inches="tight"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4.5))
    y = np.arange(len(t5))[::-1]
    for yi, (_, r) in zip(y, t5.iterrows()):
        ax.plot([r.ci95_low, r.ci95_high], [yi, yi], lw=5, color="#257de0" if r.comparison.startswith("PRIMARY") else "#7fb2ec")
        ax.plot(r.point_estimate, yi, "o", color="#191919")
    ax.axvline(0, color="#191919", lw=1)
    ax.set_yticks(y); ax.set_yticklabels([f"{r.case} | {r.comparison}" for _, r in t5.iterrows()], fontsize=9)
    ax.set_xlabel("difference in primary score, 95 % interval (paired spatial block bootstrap)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Differences vs B2+ (source: results/paper_pack/T5_differences_intervals.csv)", loc="left")
    fig.savefig(out / "fig_differences.png", dpi=150, bbox_inches="tight"); plt.close(fig)


def main():
    # 1. Load the published aggregate tables. Why: every number below must come from a published file.
    t = load()
    assert set(METHODS) <= set(t["T2_dev_scores.csv"]["method"]) and set(METHODS) <= set(t["T3_locked_scores.csv"]["method"])
    assert len(t["T5_differences_intervals.csv"]) == 6
    print(f"Step 1: loaded {len(t)} aggregate files")

    # 2. Cross-check the files against each other (and the chance baseline B0 = 1/3).
    n = consistency_checks(t)
    R.checks_passed(f"{n} cross-table comparisons agree")

    # 3. Build the evidence table twice and compare (repeatability).
    df, src = evidence(t)
    md = to_markdown(df, src)
    df2, src2 = evidence(t)
    assert md == to_markdown(df2, src2)
    R.checks_passed("evidence table is identical when built twice")

    # 4. Write the table and the figures.
    R.OUTPUTS.mkdir(parents=True, exist_ok=True)
    pd.concat([df.astype(object), src], ignore_index=True).to_csv(R.OUTPUTS / "evidence_table.csv", index=False)
    (R.OUTPUTS / "evidence_table.md").write_text(md, encoding="utf-8")
    figures(df, t["T5_differences_intervals.csv"], R.OUTPUTS)
    print(md)
    print("written reproduce/outputs/evidence_table.csv, evidence_table.md, fig_evidence_scores.png, fig_differences.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
