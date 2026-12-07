"""Block 5: chart figures C1, C2, L1 (scores + map), L2, R1. No fitting or scoring: values are read from result files.
Sources:
  C1  results/probes.json, probes_v2.json, probes_v3.json, probes_v4.json: P1 (epoch2-only classifier) "mean";
      cross-check: results/baselines_dev_v3.json / _v4.json "B3/DENSITY" mean.
  C2  results/dev_final_table.csv (v4, DEV CV) and results/robustness_v4T_table.csv (v4T Test 1 = test "transfer"),
      DENSITY, subset all: primary_cv_mean and recall LOSS.
  L1  results/locked_v4_table.csv (primary; coverage), results/locked_v4_predictions.csv (wrong/right per crown),
      LOCKED crowns outline: benchmark_v2/<LOCKED>/DENSITY/crowns.gpkg layer "crowns" (only this file and its
      DENSITY_LINE twin are opened; the window id comes from results/locked_v4_summary.json).
  L2  results/dev_final_table.csv (DEV, DENSITY, all, primary_cv_mean) and results/locked_v4_table.csv
      (LOCKED, DENSITY, all, primary).
  R1  results/ideas_all_runs.csv and results/dev_final_table.csv (B2, B2+ lines), as harness/make_block4a_figures.py.
Every number drawn goes to logs/block5/fig_charts_numbers.json.
Run: harness\\run_py.bat -B logs\\block5\\fig_charts.py"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"; OUT = RES / "figs_final"; LOG = ROOT / "logs" / "block5"
DPI = 300
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
CLS = {"NONE": "#b0b0b0", "LOSS": "#f47230", "GROWTH": "#257de0"}
BLUE, ORANGE = "#257de0", "#f47230"
GREY = "#9c9c9c"
P, S = "method_frozen (PRIMARY)", "method_secondary_frozen (SECONDARY)"
SHORT = {P: "PRIMARY", S: "SECONDARY"}
METHODS = ["B0", "B1", "B2", "B2+", "B3", "B4", P, S]
plt.rcParams.update({"font.size": 16, "axes.titlesize": 18, "axes.labelsize": 16, "xtick.labelsize": 14,
                     "ytick.labelsize": 14, "legend.fontsize": 14, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False})
NUM = {}


def save(fig, name):
    p = OUT / name
    if p.exists():
        raise SystemExit(f"{p} exists")
    fig.savefig(p, dpi=DPI, bbox_inches="tight"); plt.close(fig)
    print("written", name, flush=True)


def one(df, **kw):
    s = df
    for k, v in kw.items():
        s = s[s[k] == v]
    if len(s) != 1:
        raise SystemExit(f"expected one row for {kw}, got {len(s)}")
    return s.iloc[0]


def label_bars(ax, xs, vals, fmt="{:.3f}", dy=0.012, fs=13):
    for x, v in zip(xs, vals):
        ax.text(x, v + dy, fmt.format(v), ha="center", va="bottom", fontsize=fs)


def c1():
    vals, cross = [], {}
    for i, f in enumerate(("probes.json", "probes_v2.json", "probes_v3.json", "probes_v4.json"), 1):
        vals.append(float(json.load(open(RES / f))["P1"]["mean"]))
    for v, f in ((3, "baselines_dev_v3.json"), (4, "baselines_dev_v4.json")):
        cross[v] = float(json.load(open(RES / f))["B3/DENSITY"]["mean"])
        if abs(cross[v] - vals[v - 1]) > 1e-12:
            raise SystemExit(f"C1: probe P1 v{v} {vals[v - 1]} differs from B3 {cross[v]}")
    labels = ["v1\nLOSS: top deleted", "v2\nLOSS: heights scaled", "v3\n+ hidden per-crown\nscale u",
              "v4\n+ 0.5 m floor,\nnoise"]
    fig, ax = plt.subplots(figsize=(13, 7))
    cols = [ORANGE if v > 0.6 else GREY for v in vals]
    ax.bar(range(4), vals, color=cols, width=0.6, edgecolor="white")
    label_bars(ax, range(4), vals, "{:.3f}", 0.012, 16)
    ax.axhline(1 / 3, color=INK, lw=1.8, ls="--")
    ax.text(3.45, 1 / 3 + 0.01, "chance 0.333", ha="right", va="bottom", fontsize=14)
    ax.set_xticks(range(4)); ax.set_xticklabels(labels, fontsize=14)
    ax.set_ylim(0, 0.9); ax.set_ylabel("score of a classifier that sees epoch2 only\n(mean of 3 class recalls, DEV CV)")
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.set_title("Closing the leak: how well can epoch2 ALONE predict the class?", loc="left")
    save(fig, "C1_leak_history.png")
    NUM["C1"] = {"v1": vals[0], "v2": vals[1], "v3": vals[2], "v4": vals[3], "chance": 1 / 3,
                 "cross_check_B3": cross, "source": "results/probes*.json P1 mean"}


def c2(dev, rob):
    ms = ["B2+", P, S]
    d = {"primary": {}, "loss": {}}
    for m in ms:
        d["primary"][(m, "v4")] = float(one(dev, method=m, variant="DENSITY", subset="all", metric="primary_cv_mean")["value"])
        d["loss"][(m, "v4")] = float(one(dev, method=m, variant="DENSITY", subset="all", metric="recall", **{"class": "LOSS"})["value"])
        d["primary"][(m, "v4T")] = float(one(rob, method=m, variant="DENSITY", test="transfer", subset="all", metric="primary_cv_mean")["value"])
        d["loss"][(m, "v4T")] = float(one(rob, method=m, variant="DENSITY", test="transfer", subset="all", metric="recall", **{"class": "LOSS"})["value"])
    fig, axs = plt.subplots(1, 2, figsize=(18, 7.5))
    w = 0.38
    for ax, key, title, yl in ((axs[0], "primary", "Primary score (mean of 3 recalls)", (0.5, 1.02)),
                               (axs[1], "loss", "LOSS recall", (0, 1.1))):
        a = [d[key][(m, "v4")] for m in ms]; b = [d[key][(m, "v4T")] for m in ms]
        x = np.arange(3)
        ax.bar(x - w / 2, a, w, color=GREY, edgecolor="white", label="LOSS by scaling (v4, DEV CV)")
        ax.bar(x + w / 2, b, w, color=ORANGE, edgecolor="white", label="LOSS by top removal (v4T, Test 1)")
        label_bars(ax, x - w / 2, a, "{:.3f}", 0.008, 14); label_bars(ax, x + w / 2, b, "{:.3f}", 0.008, 14)
        ax.set_xticks(x); ax.set_xticklabels([SHORT.get(m, m) for m in ms], fontsize=15)
        ax.set_ylim(*yl); ax.set_title(title, loc="left"); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    axs[0].set_ylabel("DEV, DENSITY, all crowns")
    handles, labels = axs[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=15)
    fig.suptitle("Robustness: the same LOSS sizes made a different way (fit on v4, predict v4T)", fontsize=20,
                 fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, "C2_robustness_v4_vs_v4T.png")
    NUM["C2"] = {f"{SHORT.get(m, m)}/{v}/{k}": d[k][(m, v)] for k in d for (m, v) in d[k]}


def l1(lt, lp):
    summ = json.load(open(RES / "locked_v4_summary.json"))
    lw = summ["locked_window"]
    allv = [float(one(lt, method=m, variant="DENSITY", subset="all", metric="primary")["value"]) for m in METHODS]
    cov = [float(one(lt, method=m, variant="DENSITY_LINE", subset="covered", metric="primary")["value"]) for m in METHODS]
    crow = one(lt, method="B2+", variant="DENSITY_LINE", subset="all", metric="coverage")
    n_cov, n_all = int(crow["hits"]), int(crow["n"]); n_unc = n_all - n_cov
    crow_d = one(lt, method="B2+", variant="DENSITY", subset="all", metric="coverage")
    fig, axs = plt.subplots(1, 2, figsize=(20, 7.8), sharey=True)
    x = np.arange(len(METHODS))
    col = [BLUE if m == P else ("#7fb2ec" if m == S else GREY) for m in METHODS]
    names = [SHORT.get(m, m) for m in METHODS]
    for ax, v, t in ((axs[0], allv, f"DENSITY, all {int(crow_d['n'])} crowns"),
                     (axs[1], cov, f"DENSITY_LINE, covered crowns ({n_cov} of {n_all})")):
        ax.bar(x, v, color=col, edgecolor="white", hatch=None)
        label_bars(ax, x, v, "{:.3f}", 0.01, 13)
        ax.axhline(1 / 3, color=INK2, lw=1.2, ls=":")
        ax.set_xticks(x); ax.set_xticklabels(names, rotation=35, ha="right", fontsize=14)
        ax.set_title(t, loc="left"); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.set_ylim(0, 1.05)
    axs[1].text(0.02, 0.97, f"{n_unc} crowns have no epoch1 return ≥ 1.3 m\nin DENSITY_LINE and are left out here",
                transform=axs[1].transAxes, va="top", fontsize=14, color=INK2)
    axs[0].set_ylabel("LOCKED primary score\n(mean of 3 class recalls)")
    axs[0].text(len(METHODS) - 0.5, 1 / 3 + 0.01, "chance", ha="right", fontsize=12, color=INK2)
    fig.suptitle("LOCKED test (scored once): all 8 methods, fitted on DEV", fontsize=20, fontweight="bold",
                 x=0.01, ha="left")
    fig.tight_layout(); save(fig, "L1_locked_scores.png")
    NUM["L1_scores"] = {"DENSITY_all": dict(zip(names, allv)), "DENSITY_LINE_covered": dict(zip(names, cov)),
                        "DENSITY_LINE_covered_n": n_cov, "DENSITY_LINE_all_n": n_all, "DENSITY_LINE_uncovered_n": n_unc,
                        "DENSITY_all_n": int(crow_d["n"])}
    # ---- map
    cr = gpd.read_file(ROOT / "benchmark_v2" / lw / "DENSITY" / "crowns.gpkg", layer="crowns")
    cr2 = gpd.read_file(ROOT / "benchmark_v2" / lw / "DENSITY_LINE" / "crowns.gpkg", layer="crowns")
    same = cr["treeID"].astype(int).tolist() == cr2["treeID"].astype(int).tolist() and \
        bool(cr.geometry.geom_equals_exact(cr2.geometry, 0).all())
    cr["treeID"] = cr["treeID"].astype(int); cr = cr.set_index("treeID")
    p = lp[lp.variant == "DENSITY"]
    if set(p.treeID) != set(cr.index):
        raise SystemExit("L1 map: prediction crowns differ from the outline file")
    fig, axs = plt.subplots(1, 3, figsize=(24, 9), constrained_layout=True)
    mapnum = {}
    for ax, m in zip(axs, ["B2+", P, S]):
        s = p[p.method == m].set_index("treeID")
        g = cr.join(s[["predicted_class", "true_class"]])
        wrong = g.predicted_class != g.true_class
        g[~wrong].plot(ax=ax, facecolor="#eeeeee", edgecolor="#cfcfcf", linewidth=0.3)
        hand = []
        for c in ("NONE", "LOSS", "GROWTH"):
            sub = g[wrong & (g.true_class == c)]
            fc = "#474747" if c == "NONE" else CLS[c]
            if len(sub):
                sub.plot(ax=ax, facecolor=fc, edgecolor="white", linewidth=0.3)
            hand.append(Patch(facecolor=fc, label=f"wrong, true {c}: {len(sub)}"))
        hand.append(Patch(facecolor="#eeeeee", edgecolor="#cfcfcf", label=f"right: {int((~wrong).sum())}"))
        ax.legend(handles=hand, loc="lower left", fontsize=13, frameon=True, framealpha=0.95)
        ax.set_title(f"{SHORT.get(m, m)}: wrong on {int(wrong.sum())} of {len(g)} crowns", loc="left")
        ax.set_axis_off(); ax.set_aspect("equal")
        mapnum[SHORT.get(m, m)] = {"wrong": int(wrong.sum()), "right": int((~wrong).sum()), "n": int(len(g)),
                                   **{f"wrong_true_{c}": int((wrong & (g.true_class == c)).sum()) for c in CLS}}
    fig.suptitle("LOCKED window, DENSITY: crowns each method gets wrong (coloured by true class)", fontsize=20,
                 fontweight="bold", x=0.01, ha="left")
    save(fig, "L1_locked_wrong_right_map.png")
    NUM["L1_map"] = dict(mapnum, outline_file=f"benchmark_v2/{lw}/DENSITY/crowns.gpkg",
                         density_line_outline_identical=same)


def l2(dev, lt):
    ms = ["B2+", P, S]
    a = [float(one(dev, method=m, variant="DENSITY", subset="all", metric="primary_cv_mean")["value"]) for m in ms]
    b = [float(one(lt, method=m, variant="DENSITY", subset="all", metric="primary")["value"]) for m in ms]
    fig, ax = plt.subplots(figsize=(12, 7))
    x = np.arange(3); w = 0.38
    ax.bar(x - w / 2, a, w, color=GREY, edgecolor="white", label="DEV (4-fold CV)")
    ax.bar(x + w / 2, b, w, color=BLUE, edgecolor="white", label="LOCKED (fit on all DEV, scored once)")
    label_bars(ax, x - w / 2, a, "{:.3f}", 0.004, 15); label_bars(ax, x + w / 2, b, "{:.3f}", 0.004, 15)
    ax.set_xticks(x); ax.set_xticklabels([SHORT.get(m, m) for m in ms], fontsize=16)
    ax.set_ylim(0.8, 1.0); ax.set_ylabel("primary score, DENSITY, all crowns")
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.legend(loc="upper left", frameon=False)
    ax.set_title("DEV against LOCKED (y axis starts at 0.8)", loc="left")
    save(fig, "L2_dev_vs_locked.png")
    NUM["L2"] = {f"{SHORT.get(m, m)}/DEV": v for m, v in zip(ms, a)}
    NUM["L2"].update({f"{SHORT.get(m, m)}/LOCKED": v for m, v in zip(ms, b)})


def r1(dev):
    ideas = pd.read_csv(RES / "ideas_all_runs.csv")
    b2 = float(one(dev, method="B2", variant="DENSITY", subset="all", metric="primary_cv_mean")["value"])
    b2p = float(one(dev, method="B2+", variant="DENSITY", subset="all", metric="primary_cv_mean")["value"])
    ideas["pred"] = pd.to_numeric(ideas["predicted_score"]); ideas["act"] = pd.to_numeric(ideas["actual_score"])
    lo = min(ideas["pred"].min(), ideas["act"].min(), b2) - 0.01; hi = max(ideas["pred"].max(), ideas["act"].max()) + 0.01
    fig, axs = plt.subplots(1, 3, figsize=(21, 8.2), sharey=True)
    offsets = [(8, 6), (8, -16), (-22, 6), (-22, -16), (8, 18), (-22, 18), (8, -28), (-22, -28), (18, -6), (-32, -6)]
    for ax, run in zip(axs, (1, 2, 3)):
        s = ideas[ideas["run"] == run]
        ax.plot([lo, hi], [lo, hi], color=AXIS, lw=1, zorder=1)
        ax.axhline(b2, color=INK2, lw=1.4, ls="--", zorder=1); ax.axhline(b2p, color=ORANGE, lw=1.4, ls=":", zorder=1)
        k = s["decision"].str.upper().str.startswith("KEEP")
        ax.scatter(s.loc[k, "pred"], s.loc[k, "act"], s=90, color=BLUE, edgecolor="white", linewidth=1, zorder=3)
        ax.scatter(s.loc[~k, "pred"], s.loc[~k, "act"], s=80, marker="x", color=INK2, linewidth=2, zorder=3)
        ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
        ax.set_title(f"Run {run}", loc="left"); ax.set_xlabel("predicted DEV score")
        ax.grid(color=GRID); ax.set_axisbelow(True)
    fig.tight_layout(rect=(0, 0.1, 1, 0.93))
    fig.canvas.draw(); rend = fig.canvas.get_renderer()
    for ax, run in zip(axs, (1, 2, 3)):
        s = ideas[ideas["run"] == run].sort_values(["act", "pred"], ascending=False)
        pts = ax.transData.transform(np.c_[s["pred"], s["act"]])
        placed = []
        for (_, r), pxy in zip(s.iterrows(), pts):
            for dx, dy in offsets:
                t = ax.annotate(str(r["idea"]), (r["pred"], r["act"]), xytext=(dx, dy), textcoords="offset points",
                                fontsize=14, color=INK, zorder=4)
                bb = t.get_window_extent(rend).expanded(1.08, 1.12)
                hit = any(bb.overlaps(o) for o in placed) or any(
                    bb.contains(px, py) for px, py in pts) or not ax.get_window_extent(rend).contains(bb.x0, bb.y0)
                if not hit:
                    placed.append(bb); break
                t.remove()
            else:
                t = ax.annotate(str(r["idea"]), (r["pred"], r["act"]), xytext=(8, 6), textcoords="offset points",
                                fontsize=14, color=INK, zorder=4)
                placed.append(t.get_window_extent(rend))
    axs[0].set_ylabel("actual DEV score (4-fold CV, DENSITY)")
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color=BLUE, ms=11, label="KEEP"),
                        Line2D([], [], marker="x", ls="", color=INK2, ms=11, mew=2, label="DROP"),
                        Line2D([], [], color=INK2, ls="--", lw=1.6, label=f"B2 {b2:.4f}"),
                        Line2D([], [], color=ORANGE, ls=":", lw=1.6, label=f"B2+ {b2p:.4f}"),
                        Line2D([], [], color=AXIS, lw=1.2, label="predicted = actual")],
               loc="lower center", ncol=5, frameon=False, fontsize=15)
    fig.suptitle("All 24 ideas: predicted against actual score (numbers = idea number)", fontsize=20,
                 fontweight="bold", x=0.01, ha="left")
    save(fig, "R1_fig_ideas_redrawn.png")
    NUM["R1"] = {"B2": b2, "B2+": b2p, "ideas": ideas[["run", "idea", "pred", "act", "decision"]].to_dict("records")}


def main():
    dev = pd.read_csv(RES / "dev_final_table.csv")
    rob = pd.read_csv(RES / "robustness_v4T_table.csv")
    lt = pd.read_csv(RES / "locked_v4_table.csv")
    lp = pd.read_csv(RES / "locked_v4_predictions.csv")
    c1(); c2(dev, rob); l1(lt, lp); l2(dev, lt); r1(dev)
    with open(LOG / "fig_charts_numbers.json", "x") as f:
        json.dump(NUM, f, indent=1, default=str)


if __name__ == "__main__":
    main()
