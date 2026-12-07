"""Block 7 Part C: results/paper_pack/ (new folder). Tables are CSV with a "source" column; FACTS.md is a numbered list
of single facts (value + source file), no prose. Everything is read from saved files; nothing is scored.
Inputs: results/{dev_final_table.csv, locked_v4_table.csv, locked_v4_summary.json, robustness_v4T_table.csv,
posthoc_baselines_table.csv, posthoc_predictions.csv, BLOCK4A_REPORT.md, BLOCK4B_REPORT.md, ROBUSTNESS_REPORT.md},
results/figs_final/{stats_table.csv, confusion_matrices.csv, RUN_RECORD_v2.md}, logs/block6/timing.json,
logs/block7/gate1_checks.json, final/{SELECTION.md, FREEZE.md, POSTHOC_BASELINE_PLAN.md, ROBUSTNESS_PLAN.md,
LOCKED_DONE.txt, LOCKED_STARTED.txt}, logs/build_v4T/build_v4T_summary.json, logs/block6/posthoc_summary.json.
B2F+ and B5+ appear only in T7_posthoc_baselines.csv and confusion_dev_posthoc.csv (DEV); never in a LOCKED table.
Run: harness\\run_py.bat -B logs\\block7\\build_paper_pack.py"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"; FF = RES / "figs_final"; PP = RES / "paper_pack"
P, S = "method_frozen (PRIMARY)", "method_secondary_frozen (SECONDARY)"
SHORT = {P: "PRIMARY", S: "SECONDARY"}
CL = ("NONE", "LOSS", "GROWTH")
POSTHOC = "post hoc, exploratory, DEV only"


def write(df, name):
    p = PP / name
    with open(p, "x", newline="", encoding="utf-8") as f:
        df.to_csv(f, index=False)
    print("written", name, len(df), "rows")
    return df


def val(t, **kw):
    s = t
    for k, v in kw.items():
        s = s[s[k] == v]
    if len(s) != 1:
        raise SystemExit(f"{kw}: {len(s)} rows")
    return s.iloc[0]


def score_rows(t, m, v, src, extra=None):
    extra = extra or {}
    a = dict(subset="all", **extra); c = dict(subset="covered", **extra)
    r = dict(method=SHORT.get(m, m), variant=v,
             primary_mean_of_4_folds=float(val(t, method=m, variant=v, metric="primary_cv_mean", **a).value))
    for k in (1, 2, 3, 4):
        r[f"fold{k}"] = float(val(t, method=m, variant=v, metric="primary_fold", group=f"fold{k}", **a).value)
    r["covered_mean_of_4_folds"] = float(val(t, method=m, variant=v, metric="primary_cv_mean", **c).value)
    for cl in CL:
        r[f"recall_{cl}"] = float(val(t, method=m, variant=v, metric="recall", group="all", **{"class": cl}, **a).value)
    nc = val(t, method=m, variant=v, metric="none_called_changed", group="all", **a)
    r["none_called_changed"] = float(nc.value); r["none_called_changed_hits"] = int(nc.hits); r["none_n"] = int(nc.n)
    r["source"] = src
    return r


def main():
    PP.mkdir(parents=False, exist_ok=False)
    dev = pd.read_csv(RES / "dev_final_table.csv"); lt = pd.read_csv(RES / "locked_v4_table.csv")
    rob = pd.read_csv(RES / "robustness_v4T_table.csv"); ph = pd.read_csv(RES / "posthoc_baselines_table.csv")
    summ = json.load(open(RES / "locked_v4_summary.json"))
    dw, lw = summ["dev_window"], summ["locked_window"]
    F = []                                         # facts: (group, text, source)

    # ---- T1
    rows = []
    for win, role, t, src in ((dw, "DEV", dev, "results/dev_final_table.csv"), (lw, "LOCKED", lt, "results/locked_v4_table.csv")):
        for v in ("DENSITY", "DENSITY_LINE"):
            for cl in CL:
                n = int(val(t, method="B2+", variant=v, subset="all", metric="recall", group="all", **{"class": cl}).n)
                rows.append(dict(window=win, role=role, variant=v, item=f"crowns true {cl}", value=n, source=src))
            cov = val(t, method="B2+", variant=v, subset="all", metric="coverage")
            rows.append(dict(window=win, role=role, variant=v, item="crowns (all)", value=int(cov.n), source=src))
            rows.append(dict(window=win, role=role, variant=v, item="covered crowns (>= 1 epoch1 return >= 1.3 m)", value=int(cov.hits), source=src))
            rows.append(dict(window=win, role=role, variant=v, item="uncovered crowns", value=int(cov.n - cov.hits), source=src))
    rows.append(dict(window=dw, role="DEV", variant="-", item="window id and role", value=dw, source="results/locked_v4_summary.json"))
    rows.append(dict(window=lw, role="LOCKED", variant="-", item="window id and role", value=lw, source="results/locked_v4_summary.json"))
    t1 = write(pd.DataFrame(rows), "T1_benchmark.csv")
    for _, r in t1[t1.variant == "DENSITY"].iterrows():
        F.append(("data and benchmark", f"{r.role} window {r.window}, DENSITY: {r['item']} = {r.value}", r.source))
    for _, r in t1[(t1.variant == "DENSITY_LINE") & t1["item"].str.startswith(("covered", "uncovered"))].iterrows():
        F.append(("data and benchmark", f"{r.role} window, DENSITY_LINE: {r['item']} = {r.value}", r.source))
    F.append(("data and benchmark", "variants: DENSITY, DENSITY_LINE", "results/dev_final_table.csv"))

    # ---- T2 DEV
    order = ["B0", "B1", "B2", "B2+", "B3", "B4", P, S]
    t2 = write(pd.DataFrame([score_rows(dev, m, v, "results/dev_final_table.csv") for v in ("DENSITY", "DENSITY_LINE") for m in order]), "T2_dev_scores.csv")
    for _, r in t2.iterrows():
        if r.method in ("B2+", "PRIMARY", "SECONDARY"):
            F.append(("DEV", f"{r.method}, {r.variant}, DEV 4-fold CV primary score (mean of 4 folds) = {r.primary_mean_of_4_folds:.4f}", r.source))

    # ---- T3 LOCKED (8 methods only)
    rows = []
    for v in ("DENSITY", "DENSITY_LINE"):
        for sub in ("all", "covered"):
            for m in order:
                pr = val(lt, method=m, variant=v, subset=sub, metric="primary")
                r = dict(method=SHORT.get(m, m), role=pr.role, variant=v, subset=sub, n_crowns=int(pr.n), primary=float(pr.value))
                for cl in CL:
                    r[f"recall_{cl}"] = float(val(lt, method=m, variant=v, subset=sub, metric="recall", group="all", **{"class": cl}).value)
                nc = val(lt, method=m, variant=v, subset=sub, metric="none_called_changed", group="all")
                r["none_called_changed"] = float(nc.value); r["none_called_changed_hits"] = int(nc.hits)
                r["source"] = "results/locked_v4_table.csv"; rows.append(r)
    t3 = write(pd.DataFrame(rows), "T3_locked_scores.csv")
    assert not t3.method.isin(["B2F+", "B5+"]).any()
    for _, r in t3[t3.method.isin(["B2+", "PRIMARY", "SECONDARY"])].iterrows():
        F.append(("LOCKED", f"{r.method}, {r.variant}, {r.subset} crowns (n = {r.n_crowns}): LOCKED primary score = {r.primary:.4f}", r.source))
    F.append(("LOCKED", f"locked test {open(ROOT / 'final' / 'LOCKED_STARTED.txt').read().strip()}", "final/LOCKED_STARTED.txt"))
    F.append(("LOCKED", open(ROOT / "final" / "LOCKED_DONE.txt").read().strip(), "final/LOCKED_DONE.txt"))

    # ---- T4 robustness
    rows = []
    for test, lab in (("transfer", "Test 1 (fit v4, predict v4T)"), ("refit", "Test 2 (4-fold CV within v4T)")):
        for v in ("DENSITY", "DENSITY_LINE"):
            for m in ["B1", "B2", "B2+", "B3", P, S]:
                r = score_rows(rob, m, v, "results/robustness_v4T_table.csv", {"test": test}); r["test"] = lab; rows.append(r)
    t4 = write(pd.DataFrame(rows), "T4_robustness_v4T.csv")
    for _, r in t4[(t4.variant == "DENSITY") & t4.method.isin(["B2+", "PRIMARY", "SECONDARY"])].iterrows():
        F.append(("robustness", f"{r.method}, DENSITY, {r.test}: primary = {r.primary_mean_of_4_folds:.4f}, LOSS recall = {r.recall_LOSS:.3f}", r.source))
    rr = (ROOT / "results" / "ROBUSTNESS_REPORT.md").read_text(encoding="utf-8")
    m_ = re.search(r"\| DENSITY, Test 1 \| ([0-9.]+) \| ([0-9.]+) \| \*\*([−\-+0-9.]+)\*\* \| below 0: \*\*advantage does not hold\*\*", rr)
    F.append(("robustness", f"pre-declared reading, DENSITY Test 1, PRIMARY minus B2+ = {m_.group(3)}: advantage does not hold", "results/ROBUSTNESS_REPORT.md"))
    b4t = json.load(open(ROOT / "logs" / "build_v4T" / "build_v4T_summary.json"))
    F.append(("robustness", f"v4T LOSS crowns missing the target by more than 1 percentage point: {b4t['loss']['target_missed_gt_1pp']} of {b4t['loss']['n']} ({b4t['loss']['below_floor_after']} below the 1.3 m floor)", "logs/build_v4T/build_v4T_summary.json"))

    # ---- T5 differences
    st = pd.read_csv(FF / "stats_table.csv")
    t5 = st[["case", "comparison", "point_estimate", "ci95_low", "ci95_high", "n_crowns", "n_blocks", "resamples", "seed", "score_method", "score_B2plus"]].copy()
    t5["source"] = "results/figs_final/stats_table.csv"
    write(t5, "T5_differences_intervals.csv")
    for _, r in t5.iterrows():
        F.append(("statistics", f"{r.case}, {r.comparison}: {r.point_estimate:+.4f}, 95 % interval [{r.ci95_low:+.4f}, {r.ci95_high:+.4f}], {r.n_blocks} blocks", r.source))
    F.append(("statistics", f"bootstrap: 50 m blocks, {int(st.resamples[0])} resamples, seed {int(st.seed[0])}", "results/figs_final/stats_table.csv"))

    # ---- T6 confusion LOCKED
    cm = pd.read_csv(FF / "confusion_matrices.csv")
    t6 = cm[cm.case.str.startswith("LOCKED")].copy(); t6["source"] = "results/figs_final/confusion_matrices.csv"
    assert not t6.method.isin(["B2F+", "B5+"]).any()
    write(t6, "T6_confusion_locked.csv")
    for m in ("B2+", "PRIMARY", "SECONDARY"):
        s = t6[(t6.case == "LOCKED DENSITY all") & (t6.method == m) & (t6.true_class == "NONE")].set_index("predicted_class")["n"]
        F.append(("LOCKED", f"{m}, LOCKED DENSITY: true-NONE crowns called GROWTH = {int(s['GROWTH'])}, called LOSS = {int(s['LOSS'])}, of {int(s.sum())}", "results/figs_final/confusion_matrices.csv"))

    # ---- T7 post hoc (DEV only)
    rows = []
    for test, lab in (("cv", "DEV 4-fold CV"), ("transfer", "v4T Test 1")):
        for v in ("DENSITY", "DENSITY_LINE"):
            for m in ("B2+", "B2F+", "B5+"):
                r = score_rows(ph, m, v, "results/posthoc_baselines_table.csv", {"test": test}); r["test"] = lab
                r["status"] = POSTHOC if m in ("B2F+", "B5+") else "pre-registered baseline (re-scored, reproduces Block 4a/4b exactly)"
                rows.append(r)
    t7 = write(pd.DataFrame(rows), "T7_posthoc_baselines.csv")
    for _, r in t7[t7.method.isin(["B2F+", "B5+"])].iterrows():
        F.append(("post hoc baselines", f"{r.method} ({POSTHOC}), {r.variant}, {r.test}: primary = {r.primary_mean_of_4_folds:.4f}", r.source))
    plan_t = [l for l in (ROOT / "final" / "POSTHOC_BASELINE_PLAN.md").read_text(encoding="utf-8").splitlines() if l.startswith("Written:")][0]
    F.append(("post hoc baselines", f"post hoc plan {plan_t.lower()}; added after the LOCKED result was known", "final/POSTHOC_BASELINE_PLAN.md"))
    psum = json.load(open(ROOT / "logs" / "block6" / "posthoc_summary.json"))
    F.append(("post hoc baselines", f"B2+ re-scored in Block 6 reproduces the Block 4a/4b tables exactly: {psum['b2plus_reproduces_exactly']}", "logs/block6/posthoc_summary.json"))

    # ---- C8 confusion DEV post hoc (from posthoc_predictions.csv; no re-run)
    pp = pd.read_csv(RES / "posthoc_predictions.csv")
    rows = []
    for m in ("B2+", "B2F+", "B5+"):
        d = pp[(pp.method == m) & (pp.variant == "DENSITY") & (pp.test == "cv") & (pp.subset == "all")]
        for t in CL:
            for q in CL:
                rows.append(dict(method=m, case="DEV DENSITY, 4-fold CV, pooled out-of-fold", true_class=t, predicted_class=q,
                                 n=int(((d.true_class == t) & (d.pred == q)).sum()),
                                 status=POSTHOC if m in ("B2F+", "B5+") else "pre-registered baseline",
                                 source="results/posthoc_predictions.csv"))
    c8 = write(pd.DataFrame(rows), "confusion_dev_posthoc.csv")
    for m in ("B2+", "B2F+", "B5+"):
        if c8[c8.method == m].n.sum() != 1951:
            raise SystemExit(f"{m}: confusion total != 1951")

    # ---- T8 agent runs (from RUN_RECORD_v2.md)
    lines = (FF / "RUN_RECORD_v2.md").read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith("| run | role | harness |"))
    rows = []
    for l in lines[i + 2:]:
        if not l.startswith("|"):
            break
        c = [x.strip() for x in l.strip("|").split("|")]
        rows.append(dict(run=int(c[0]), role=c[1], harness=c[2], harness_version=c[3], model=c[4], start=c[5], end=c[6],
                         minutes=float(c[7]), tokens_completion_notice=int(c[8]), tokens_trace_sum=int(c[9]),
                         cost_usd="not recorded", source="results/figs_final/RUN_RECORD_v2.md"))
    t8 = write(pd.DataFrame(rows), "T8_agent_runs.csv")
    for _, r in t8.iterrows():
        F.append(("agent runs", f"run {r.run} {r.role}: {r.start} to {r.end} ({r.minutes} min), model {r.model}, harness version {r.harness_version}, tokens {r.tokens_completion_notice} (completion notice) / {r.tokens_trace_sum} (trace-derived sum)", r.source))
    F.append(("agent runs", "cost in USD: not recorded", "results/figs_final/RUN_RECORD_v2.md"))
    F.append(("agent runs", "Claude Code version running on 3 Dec 2026: 2.1.336 (today's version, not necessarily the 30 Nov version)", "results/figs_final/RUN_RECORD_v2.md"))

    # ---- T9 run times
    tim = json.load(open(ROOT / "logs" / "block6" / "timing.json"))
    t9 = write(pd.DataFrame([dict(method=r["key"], fit_seconds=round(r["fit_s"], 4), predict_seconds=round(r["predict_s"], 4),
                                   total_seconds=round(r["total_s"], 4), started=r["started"], runs=1,
                                   note="one run each; DEV DENSITY; data loading not timed; this PC",
                                   source="logs/block6/timing.json") for r in tim["runs"]]), "T9_method_run_times.csv")
    for _, r in t9.iterrows():
        F.append(("methods", f"{r.method}: fit {r.fit_seconds:.2f} s, predict {r.predict_seconds:.4f} s on DEV DENSITY (one run)", r.source))
    sel = (ROOT / "final" / "SELECTION.md").read_text(encoding="utf-8")
    F.append(("methods", "PRIMARY = run 2 idea_04 (KDE mode of pooled neighbour log ratios); SECONDARY = run 3 idea_08 (spatially local maximum-likelihood scaling)", "final/SELECTION.md"))
    F.append(("methods", "constants: run 2 idea_04 4 fitted + 19 fixed = 23; run 3 idea_08 4 fitted + 32 fixed = 36", "final/SELECTION.md"))
    assert "4 fitted + 19 fixed = 23" in sel and "4 fitted + 32 fixed = 36" in sel
    fr = (ROOT / "final" / "FREEZE.md").read_text(encoding="utf-8")
    F.append(("methods", f"frozen {re.search(r'Frozen: ([^,]+)', fr).group(1)}; 9 files with SHA-256 in FREEZE.md", "final/FREEZE.md"))
    g1 = json.load(open(ROOT / "logs" / "block7" / "gate1_checks.json"))
    F.append(("LOCKED", f"Block 7 Gate 1: LOCKED and DEV headline scores and F1 counts reproduce from saved files: {g1['all_ok']}", "logs/block7/gate1_checks.json"))
    with open(ROOT / "logs" / "block7" / "facts_generated.json", "x") as f:
        json.dump(F, f, indent=1)


if __name__ == "__main__":
    main()
