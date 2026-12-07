"""Block 5 decision-rule check: numbers on the new figures and statistics against results/BLOCK4A_REPORT.md,
results/BLOCK4B_REPORT.md and results/locked_v4_table.csv (and, where these do not hold a value, against the named
result file it was read from). Compared at the precision the reference prints (report: 4 decimals for scores, 3 for
recalls; locked table: full precision). Writes logs/block5/check_numbers.json; exits 1 on any disagreement.
Run: harness\\run_py.bat -B logs\\block5\\check_numbers.py"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"; FF = RES / "figs_final"; LOG = ROOT / "logs" / "block5"
P, S = "method_frozen (PRIMARY)", "method_secondary_frozen (SECONDARY)"
checks = []


def chk(what, got, ref, dp, ref_src):
    ok = (round(float(got), dp) == round(float(ref), dp)) if dp is not None else (float(got) == float(ref))
    checks.append(dict(item=what, figure_value=float(got), reference=float(ref), decimals=dp, reference_source=ref_src, ok=bool(ok)))


def md_rows(path, header_start):
    """rows of the first markdown table after a line starting with header_start."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith(header_start))
    out = []
    for l in lines[i + 1:]:
        if not l.startswith("|"):
            if out:
                break
            continue
        if set(l.replace("|", "").strip()) <= set("-: "):
            continue
        out.append([c.strip().strip("*") for c in l.strip().strip("|").split("|")])
    return out


def main():
    out = LOG / "check_numbers.json"
    if out.exists():
        raise SystemExit("exists")
    ch = json.load(open(LOG / "fig_charts_numbers.json"))
    lt = pd.read_csv(RES / "locked_v4_table.csv")
    st = pd.read_csv(FF / "stats_table.csv")
    cm = pd.read_csv(FF / "confusion_matrices.csv")
    # ---- BLOCK4A_REPORT DENSITY table: method | primary | folds | covered | recall NONE | recall LOSS | recall GROWTH | ...
    a = {r[0]: r for r in md_rows(RES / "BLOCK4A_REPORT.md", "### DENSITY") if r and r[0] not in ("method",)}
    a_rows = {"B2+": a["B2+"], "PRIMARY": a["method_frozen (PRIMARY)"], "SECONDARY": a["method_secondary_frozen (SECONDARY)"]}
    for m, r in a_rows.items():
        chk(f"C2 {m} v4 primary", ch["C2"][f"{m}/v4/primary"], r[1], 4, "BLOCK4A_REPORT.md DENSITY table")
        chk(f"C2 {m} v4 LOSS recall", ch["C2"][f"{m}/v4/loss"], r[5], 3, "BLOCK4A_REPORT.md DENSITY table")
        chk(f"L2 {m} DEV", ch["L2"][f"{m}/DEV"], r[1], 4, "BLOCK4A_REPORT.md DENSITY table")
    chk("R1 B2 line", ch["R1"]["B2"], a["B2"][1], 4, "BLOCK4A_REPORT.md DENSITY table")
    chk("R1 B2+ line", ch["R1"]["B2+"], a["B2+"][1], 4, "BLOCK4A_REPORT.md DENSITY table")
    chk("C1 v4 epoch2-only (B3)", ch["C1"]["v4"], a["B3 (epoch2 only)"][1], 4, "BLOCK4A_REPORT.md DENSITY table")
    # ---- BLOCK4B_REPORT score table: method | DENSITY T1 | ...
    b = {r[0]: r for r in md_rows(RES / "BLOCK4B_REPORT.md", "| method | DENSITY T1") if r and r[0] != "method"}
    b = {r[0]: r for r in [["method"] + []] + list(b.values())} if False else b
    for m in ("B2+", "PRIMARY", "SECONDARY"):
        chk(f"C2 {m} v4T Test 1 primary", ch["C2"][f"{m}/v4T/primary"], b[m][1], 4, "BLOCK4B_REPORT.md section 3 table")
    rb = md_rows(RES / "ROBUSTNESS_REPORT.md", "| method | test | NONE")
    rl = {(r[0], r[1]): r for r in rb if r[0] != "method"}
    chk("C2 PRIMARY v4T LOSS recall", ch["C2"]["PRIMARY/v4T/loss"], rl[("PRIMARY, DENSITY", "Test 1")][3], 3,
        "ROBUSTNESS_REPORT.md section 2 (part of Block 4b)")
    chk("C2 B2+ v4T LOSS recall", ch["C2"]["B2+/v4T/loss"], rl[("B2+, DENSITY", "Test 1")][3], 3,
        "ROBUSTNESS_REPORT.md section 2 (part of Block 4b)")
    rob = pd.read_csv(RES / "robustness_v4T_table.csv")
    s_l = rob[(rob.method == S) & (rob.variant == "DENSITY") & (rob.test == "transfer") & (rob.subset == "all") &
              (rob.metric == "recall") & (rob["class"] == "LOSS")]["value"].iloc[0]
    chk("C2 SECONDARY v4T LOSS recall", ch["C2"]["SECONDARY/v4T/loss"], s_l, None, "results/robustness_v4T_table.csv")
    # ---- locked table, full precision
    names = {"PRIMARY": P, "SECONDARY": S}
    for k, v in ch["L1_scores"]["DENSITY_all"].items():
        ref = lt[(lt.method == names.get(k, k)) & (lt.variant == "DENSITY") & (lt.subset == "all") & (lt.metric == "primary")]["value"].iloc[0]
        chk(f"L1 {k} DENSITY all", v, ref, None, "results/locked_v4_table.csv")
    for k, v in ch["L1_scores"]["DENSITY_LINE_covered"].items():
        ref = lt[(lt.method == names.get(k, k)) & (lt.variant == "DENSITY_LINE") & (lt.subset == "covered") & (lt.metric == "primary")]["value"].iloc[0]
        chk(f"L1 {k} DENSITY_LINE covered", v, ref, None, "results/locked_v4_table.csv")
    for k in ("B2+", "PRIMARY", "SECONDARY"):
        ref = lt[(lt.method == names.get(k, k)) & (lt.variant == "DENSITY") & (lt.subset == "all") & (lt.metric == "primary")]["value"].iloc[0]
        chk(f"L2 {k} LOCKED", ch["L2"][f"{k}/LOCKED"], ref, None, "results/locked_v4_table.csv")
        nc = lt[(lt.method == names.get(k, k)) & (lt.variant == "DENSITY") & (lt.subset == "all") &
                (lt.metric == "none_called_changed") & (lt.group == "all")]["hits"].iloc[0]
        chk(f"L1 map {k} wrong true NONE", ch["L1_map"][k]["wrong_true_NONE"], nc, None, "results/locked_v4_table.csv none_called_changed hits")
    cov = lt[(lt.method == "B2+") & (lt.variant == "DENSITY_LINE") & (lt.metric == "coverage")].iloc[0]
    chk("L1 DENSITY_LINE covered n", ch["L1_scores"]["DENSITY_LINE_covered_n"], cov["hits"], None, "results/locked_v4_table.csv coverage")
    chk("L1 DENSITY_LINE uncovered n", ch["L1_scores"]["DENSITY_LINE_uncovered_n"], cov["n"] - cov["hits"], None, "results/locked_v4_table.csv coverage")
    # ---- S2 point estimates (LOCKED) and S1 recalls against the locked table
    for _, r in st[st.case.str.startswith("LOCKED")].iterrows():
        v = "DENSITY" if "DENSITY all" in r.case else "DENSITY_LINE"; sub = "all" if r.case.endswith("all") else "covered"
        m = names[r.comparison.split(" - ")[0]]
        pm = lt[(lt.method == m) & (lt.variant == v) & (lt.subset == sub) & (lt.metric == "primary")]["value"].iloc[0]
        pb = lt[(lt.method == "B2+") & (lt.variant == v) & (lt.subset == sub) & (lt.metric == "primary")]["value"].iloc[0]
        chk(f"S2 {r.case} {r.comparison} point", r.point_estimate, pm - pb, 12, "results/locked_v4_table.csv")
    for (case, meth), g in cm[cm.case.str.startswith("LOCKED")].groupby(["case", "method"]):
        v = case.split()[1]; sub = case.split()[2]
        for c in ("NONE", "LOSS", "GROWTH"):
            row = g[g.true_class == c]; rec = row[row.predicted_class == c]["n"].iloc[0] / row["n"].sum()
            ref = lt[(lt.method == names.get(meth, meth)) & (lt.variant == v) & (lt.subset == sub) & (lt.metric == "recall")
                     & (lt.group == "all") & (lt["class"] == c)]["value"].iloc[0]
            chk(f"S1 {case} {meth} recall {c}", rec, ref, 12, "results/locked_v4_table.csv")
    # ---- S2 v4T point estimate vs Block 4b pooled recalls (ROBUSTNESS_REPORT recalls, 3 dp)
    for m, key in (("PRIMARY", "PRIMARY, DENSITY"), ("B2+", "B2+, DENSITY")):
        g = cm[(cm.case == "v4T Test 1 DENSITY") & (cm.method == m)]
        for j, c in enumerate(("NONE", "LOSS", "GROWTH")):
            row = g[g.true_class == c]; rec = row[row.predicted_class == c]["n"].iloc[0] / row["n"].sum()
            chk(f"S1 v4T Test 1 {m} recall {c}", rec, rl[(key, "Test 1")][2 + j], 3, "ROBUSTNESS_REPORT.md section 2")
    ok = all(c["ok"] for c in checks)
    with open(out, "x") as f:
        json.dump({"all_ok": ok, "n_checks": len(checks), "checks": checks}, f, indent=1)
    bad = [c for c in checks if not c["ok"]]
    print(f"{len(checks)} checks, {len(bad)} disagree")
    for c in bad:
        print("DISAGREE:", c)
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
