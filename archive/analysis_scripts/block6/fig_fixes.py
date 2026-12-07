"""Block 6 Part D: re-draw C1, C2, L1 (scores) and S3 with new file names (originals kept):
  - LOSS orange (#f47230) and GROWTH blue (#257de0) are used for nothing else: methods and series get greys and purples;
  - C2 y axes start at 0;
  - C2 and S3 both use the POOLED v4T score (mean of the 3 class recalls over all out-of-fold crowns), labelled so.
Sources: results/probes*.json (C1); results/dev_final_table.csv and results/robustness_v4T_table.csv metric
"pooled_primary" and "recall" (C2); results/locked_v4_table.csv (L1); results/figs_final/stats_table.csv (S3 and the
C2 difference check). Numbers drawn -> logs/block6/fig_fixes_numbers.json.
Run: harness\\run_py.bat -B logs\\block6\\fig_fixes.py"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"; OUT = RES / "figs_final"; LOG = ROOT / "logs" / "block6"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
PURPLE, LILAC, DGREY, MGREY, LGREY = "#5e3c99", "#b2abd2", "#4d4d4d", "#9c9c9c", "#d0d0d0"
FORBIDDEN = {"#f47230", "#257de0"}
P, S = "method_frozen (PRIMARY)", "method_secondary_frozen (SECONDARY)"
SHORT = {P: "PRIMARY", S: "SECONDARY"}
plt.rcParams.update({"font.size": 16, "axes.titlesize": 18, "axes.labelsize": 16, "xtick.labelsize": 14,
                     "ytick.labelsize": 14, "legend.fontsize": 14, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False})
NUM = {}
USED = set()


def c(x):
    USED.add(x.lower()); return x


def save(fig, name):
    p = OUT / name
    if p.exists():
        raise SystemExit(f"{p} exists")
    fig.savefig(p, dpi=300, bbox_inches="tight"); plt.close(fig); print("written", name, flush=True)


def one(df, **kw):
    s = df
    for k, v in kw.items():
        s = s[s[k] == v]
    if len(s) != 1:
        raise SystemExit(f"{kw}: {len(s)} rows")
    return float(s.iloc[0]["value"])


def lab(ax, xs, vals, dy, fs=14):
    for x, v in zip(xs, vals):
        ax.text(x, v + dy, f"{v:.3f}", ha="center", va="bottom", fontsize=fs)


def c1():
    vals = [float(json.load(open(RES / f))["P1"]["mean"]) for f in ("probes.json", "probes_v2.json", "probes_v3.json", "probes_v4.json")]
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.bar(range(4), vals, color=[c(DGREY) if v > 0.6 else c(LGREY) for v in vals], width=0.6, edgecolor=INK, linewidth=0.8)
    lab(ax, range(4), vals, 0.012, 16)
    ax.axhline(1 / 3, color=INK, lw=1.8, ls="--"); ax.text(3.45, 1 / 3 + 0.01, "chance 0.333", ha="right", va="bottom", fontsize=14)
    ax.set_xticks(range(4)); ax.set_xticklabels(["v1\nLOSS: top deleted", "v2\nLOSS: heights scaled",
                                                 "v3\n+ hidden per-crown\nscale u", "v4\n+ 0.5 m floor,\nnoise"])
    ax.set_ylim(0, 0.9); ax.set_ylabel("score of a classifier that sees epoch2 only\n(mean of 3 class recalls, DEV CV)")
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.set_title("Closing the leak: how well can epoch2 ALONE predict the class?", loc="left")
    save(fig, "C1_leak_history_v2.png"); NUM["C1"] = vals


def c2():
    dev = pd.read_csv(RES / "dev_final_table.csv"); rob = pd.read_csv(RES / "robustness_v4T_table.csv")
    st = pd.read_csv(OUT / "stats_table.csv")
    ms = ["B2+", P, S]
    d = {}
    for m in ms:
        d[(m, "v4", "p")] = one(dev, method=m, variant="DENSITY", subset="all", metric="pooled_primary")
        d[(m, "v4T", "p")] = one(rob, method=m, variant="DENSITY", test="transfer", subset="all", metric="pooled_primary")
        d[(m, "v4", "l")] = one(dev, method=m, variant="DENSITY", subset="all", metric="recall", group="all", **{"class": "LOSS"})
        d[(m, "v4T", "l")] = one(rob, method=m, variant="DENSITY", test="transfer", subset="all", metric="recall", group="all", **{"class": "LOSS"})
    diff = {SHORT[m]: d[(m, "v4T", "p")] - d[("B2+", "v4T", "p")] for m in (P, S)}
    for k, v in diff.items():          # same pooled difference as S3 / stats_table.csv
        ref = float(st[(st.case == "v4T Test 1 DENSITY") & (st.comparison == f"{k} - B2+")]["point_estimate"].iloc[0])
        if abs(ref - v) > 1e-12:
            raise SystemExit(f"C2 pooled difference {k} {v} differs from stats_table {ref}")
    fig, axs = plt.subplots(1, 2, figsize=(18, 7.8))
    w = 0.38; x = np.arange(3)
    for ax, k, title in ((axs[0], "p", "Primary score, pooled over all out-of-fold crowns"), (axs[1], "l", "LOSS recall (pooled)")):
        a = [d[(m, "v4", k)] for m in ms]; b = [d[(m, "v4T", k)] for m in ms]
        ax.bar(x - w / 2, a, w, color=c(LGREY), edgecolor=INK, linewidth=0.8, label="LOSS by scaling (v4, DEV CV)")
        ax.bar(x + w / 2, b, w, color=c(DGREY), edgecolor=INK, linewidth=0.8, hatch="//", label="LOSS by top removal (v4T, Test 1)")
        lab(ax, x - w / 2, a, 0.012); lab(ax, x + w / 2, b, 0.012)
        ax.set_xticks(x); ax.set_xticklabels([SHORT.get(m, m) for m in ms], fontsize=15)
        ax.set_ylim(0, 1.12); ax.set_title(title, loc="left", fontsize=16); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    axs[0].set_ylabel("DEV, DENSITY, all crowns")
    axs[0].text(0.02, 0.04, f"pooled v4T difference to B2+:\nPRIMARY {diff['PRIMARY']:+.3f}, SECONDARY {diff['SECONDARY']:+.3f}\n"
                "(same as figure S3)", transform=axs[0].transAxes, fontsize=13, color=INK,
                bbox=dict(facecolor="white", edgecolor=LGREY))
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False, fontsize=15)
    fig.suptitle("Robustness: the same LOSS sizes made a different way (fit on v4, predict v4T)", fontsize=20,
                 fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 1)); save(fig, "C2_robustness_v4_vs_v4T_v2.png")
    NUM["C2"] = {f"{SHORT.get(m, m)}/{v}/{'pooled_primary' if k == 'p' else 'loss_recall'}": val for (m, v, k), val in d.items()}
    NUM["C2"]["pooled_v4T_difference"] = diff


def l1():
    lt = pd.read_csv(RES / "locked_v4_table.csv")
    M = ["B0", "B1", "B2", "B2+", "B3", "B4", P, S]
    allv = [one(lt, method=m, variant="DENSITY", subset="all", metric="primary") for m in M]
    cov = [one(lt, method=m, variant="DENSITY_LINE", subset="covered", metric="primary") for m in M]
    cr = lt[(lt.method == "B2+") & (lt.variant == "DENSITY_LINE") & (lt.metric == "coverage")].iloc[0]
    n_cov, n_all = int(cr["hits"]), int(cr["n"])
    cols = [c(PURPLE) if m == P else c(LILAC) if m == S else c(MGREY) for m in M]
    names = [SHORT.get(m, m) for m in M]
    fig, axs = plt.subplots(1, 2, figsize=(20, 7.8), sharey=True)
    x = np.arange(len(M))
    for ax, v, t in ((axs[0], allv, f"DENSITY, all {n_all} crowns"), (axs[1], cov, f"DENSITY_LINE, covered crowns ({n_cov} of {n_all})")):
        ax.bar(x, v, color=cols, edgecolor=INK, linewidth=0.6); lab(ax, x, v, 0.01, 13)
        ax.axhline(1 / 3, color=INK2, lw=1.2, ls=":")
        ax.set_xticks(x); ax.set_xticklabels(names, rotation=35, ha="right"); ax.set_ylim(0, 1.05)
        ax.set_title(t, loc="left"); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    axs[1].text(0.02, 0.97, f"{n_all - n_cov} crowns have no epoch1 return ≥ 1.3 m\nin DENSITY_LINE and are left out here",
                transform=axs[1].transAxes, va="top", fontsize=14, color=INK2)
    axs[0].text(len(M) - 0.5, 1 / 3 + 0.01, "chance", ha="right", fontsize=12, color=INK2)
    axs[0].set_ylabel("LOCKED primary score\n(mean of 3 class recalls)")
    fig.suptitle("LOCKED test (scored once): all 8 methods, fitted on DEV", fontsize=20, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(); save(fig, "L1_locked_scores_v2.png")
    NUM["L1"] = {"DENSITY_all": dict(zip(names, allv)), "DENSITY_LINE_covered": dict(zip(names, cov)),
                 "covered": n_cov, "all": n_all}


def s3():
    st = pd.read_csv(OUT / "stats_table.csv")
    fig, ax = plt.subplots(figsize=(14, 7.5))
    y = np.arange(len(st))[::-1]
    col = {"PRIMARY - B2+": c(PURPLE), "SECONDARY - B2+": c(LILAC)}
    for yi, (_, r) in zip(y, st.iterrows()):
        ax.plot([r.ci95_low, r.ci95_high], [yi, yi], color=col[r.comparison], lw=6, solid_capstyle="butt")
        ax.plot(r.point_estimate, yi, "o", color=INK, ms=11, zorder=3)
        ax.text(st.ci95_high.max() + 0.012, yi, f"{r.point_estimate:+.3f}  [{r.ci95_low:+.3f}, {r.ci95_high:+.3f}]",
                va="center", fontsize=15)
    ax.axvline(0, color=INK, lw=1.5)
    ax.set_yticks(y); ax.set_yticklabels([f"{r.case}\n{r.comparison}" for _, r in st.iterrows()], fontsize=15)
    ax.set_xlabel("difference in primary score, pooled over the crowns of each case; 95 % interval", fontsize=16)
    ax.set_xlim(min(st.ci95_low.min(), 0) - 0.02, st.ci95_high.max() + 0.12)
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.set_title(f"Paired spatial block bootstrap (50 m blocks, {int(st.resamples[0])} resamples, seed {int(st.seed[0])})",
                 loc="left", fontsize=18, fontweight="bold")
    ax.text(0.0, -0.17, "v4T rows use the pooled score, as figure C2_v2 (the Block 4b report quotes the fold mean, -0.071).",
            transform=ax.transAxes, fontsize=13, color=INK2)
    save(fig, "S3_differences_intervals_v2.png")
    NUM["S3"] = st[["case", "comparison", "point_estimate", "ci95_low", "ci95_high"]].to_dict("records")


def main():
    if (LOG / "fig_fixes_numbers.json").exists():
        raise SystemExit("exists")
    c1(); c2(); l1(); s3()
    bad = USED & FORBIDDEN
    NUM["colours_used"] = sorted(USED); NUM["class_colours_reused"] = sorted(bad)
    if bad:
        raise SystemExit(f"class colour reused: {bad}")
    with open(LOG / "fig_fixes_numbers.json", "x") as f:
        json.dump(NUM, f, indent=1)


if __name__ == "__main__":
    main()
