"""Block 4a step 6: DEV figures, 300 dpi, in results/. DEV only; reads no LOCKED file.
Run:  run_py.bat -B harness/make_block4a_figures.py      (after rescore_dev_final.py and merge_ideas.py)
fig_dev_results.png  2 x 2, DENSITY, all crowns, 4-fold CV by dev_fold:
    (a) primary score (bar = mean of 4 folds, dots = folds): B0 B1 B2 B2+, the three run winners, B3 B4, and the
        SECONDARY as one extra bar;
    (b) recall by true change size, (c) primary score by epoch1 returns bin, (d) share of NONE crowns called changed by
        epoch1 returns bin, each for B2, B2+ and method_frozen (PRIMARY); pooled out-of-fold predictions.
fig_ideas.png        predicted vs actual DEV score for all 24 ideas, one panel per run; KEEP / DROP; B2 and B2+ lines.
fig_map_dev.png      2 x 2 maps of the DEV window, DENSITY crown outlines: (a) true class; (b) epoch1 returns per crown;
                     (c) crowns B2+ gets wrong; (d) crowns method_frozen gets wrong. EPSG:32736, scale bar, north arrow.
Colours: the first three slots of the dataviz reference categorical palette, in fixed order (blue, orange, aqua),
plus neutral greys; every colour also has a marker, hatch or label."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

import loader as L
import scorer as S

OUT = L.ROOT / "results"
DPI = 300
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID, AXIS, LIGHT = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#d9d9d9"
plt.rcParams.update({"font.size": 8, "axes.edgecolor": AXIS, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.titlesize": 9, "axes.titleweight": "bold", "axes.titlelocation": "left",
                     "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})

PRIMARY = "method_frozen (PRIMARY)"
SECONDARY = "method_secondary_frozen (SECONDARY)"
THREE = [("B2", BLUE, "B2"), ("B2+", ORANGE, "B2+"), (PRIMARY, AQUA, "method_frozen (PRIMARY)")]


def grid(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, linewidth=0.6); ax.set_axisbelow(True)


def fig_dev_results(tab):
    d = tab[(tab["variant"] == "DENSITY") & (tab["subset"] == "all")]
    fig, axs = plt.subplots(2, 2, figsize=(10, 7.6), constrained_layout=True)
    # (a)
    ax = axs[0, 0]
    order = [("B0", "B0"), ("B1", "B1"), ("B2", "B2"), ("B2+", "B2+"), ("run1 idea_08", "run 1\nidea_08"),
             ("run2 idea_04", "run 2\nidea_04\n= PRIMARY"), ("run3 idea_08", "run 3\nidea_08"), ("B3", "B3"),
             ("B4", "B4"), (SECONDARY, "SECONDARY\n(frozen\nrun 3)")]
    for i, (m, lab) in enumerate(order):
        mean = d[(d["method"] == m) & (d["metric"] == "primary_cv_mean")]["value"].iloc[0]
        folds = d[(d["method"] == m) & (d["metric"] == "primary_fold")]["value"].to_numpy()
        winner = m.startswith("run") or m == SECONDARY
        ax.bar(i, mean, width=0.62, color=BLUE if winner else "#9c9c9c", edgecolor="white", linewidth=1,
               hatch="///" if m == SECONDARY else None)
        ax.scatter(np.full(len(folds), i) + np.linspace(-0.15, 0.15, len(folds)), folds, s=10, color=INK, zorder=3,
                   linewidths=0)
        ax.text(i, max(mean, folds.max()) + 0.015, f"{mean:.3f}", ha="center", va="bottom", fontsize=7, color=INK)
    ax.set_xticks(range(len(order))); ax.set_xticklabels([o[1] for o in order], fontsize=6.5)
    ax.set_ylim(0, 1.08); ax.set_ylabel("primary score (mean of 3 class recalls)")
    ax.set_title("(a) Primary score, DEV DENSITY, 4-fold CV")
    ax.legend(handles=[Patch(color="#9c9c9c", label="baseline"), Patch(color=BLUE, label="run winner"),
                       Patch(facecolor=BLUE, hatch="///", edgecolor="white", label="frozen SECONDARY"),
                       Line2D([], [], marker="o", ls="", color=INK, ms=3, label="fold value")],
              loc="upper left", fontsize=6.5, frameon=False, ncol=2)
    grid(ax)

    def grouped(ax, metric, groups, cls, ylabel, title, ylim):
        w = 0.26
        for j, (m, col, lab) in enumerate(THREE):
            s = d[(d["method"] == m) & (d["metric"] == metric) & (d["class"] == cls)].set_index("group")
            vals = [s["value"].get(g, np.nan) for g in groups]
            x = np.arange(len(groups)) + (j - 1) * w
            ax.bar(x, vals, width=w, color=col, edgecolor="white", linewidth=1, label=lab)
            for xi, v in zip(x, vals):
                if not np.isfinite(v):
                    ax.text(xi, 0.01, "n/a", ha="center", va="bottom", fontsize=5.5, color=INK2, rotation=90)
        ns = d[(d["method"] == "B2") & (d["metric"] == metric) & (d["class"] == cls)].set_index("group")["n"]
        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([f"{g}\nn={int(ns.get(g, 0))}" for g in groups], fontsize=6.5)
        ax.set_ylabel(ylabel); ax.set_title(title); ax.set_ylim(*ylim); grid(ax)
        ax.legend(fontsize=6.5, frameon=False, ncol=3, loc="upper center" if metric != "none_called_changed_by_returns_bin"
                  else "upper right")

    # (b) one row per change bin (its class is in the 'class' column), so select by bin only
    ax = axs[0, 1]; w = 0.26
    for j, (m, col, lab) in enumerate(THREE):
        s = d[(d["method"] == m) & (d["metric"] == "recall_by_change_bin")].set_index("group")
        vals = [s["value"].get(g, np.nan) for g in S.CHANGE_BIN_ORDER]
        ax.bar(np.arange(len(vals)) + (j - 1) * w, vals, width=w, color=col, edgecolor="white", linewidth=1, label=lab)
    ns = d[(d["method"] == "B2") & (d["metric"] == "recall_by_change_bin")].set_index("group")["n"]
    ax.set_xticks(range(len(S.CHANGE_BIN_ORDER)))
    ax.set_xticklabels([f"{g.replace(' ', chr(10), 1)}\nn={int(ns.get(g, 0))}" for g in S.CHANGE_BIN_ORDER], fontsize=6.5)
    ax.set_ylabel("recall (share of crowns in the bin called correctly)"); ax.set_ylim(0, 1.15)
    ax.set_title("(b) Recall by true change size (% change of crown height)"); grid(ax)
    ax.legend(fontsize=6.5, frameon=False, ncol=3, loc="upper center")
    rb = [b[2] for b in S.RET_BINS]
    grouped(axs[1, 0], "recall_by_returns_bin", rb, "mean3", "primary score in the bin",
            "(c) Primary score by epoch1 returns per crown (>= 1.3 m)", (0, 1.15))
    grouped(axs[1, 1], "none_called_changed_by_returns_bin", rb, "NONE", "share of NONE crowns called changed",
            "(d) NONE crowns called changed, by epoch1 returns per crown", (0, None))
    axs[1, 0].set_xlabel("epoch1 returns >= 1.3 m in the crown"); axs[1, 1].set_xlabel("epoch1 returns >= 1.3 m in the crown")
    fig.suptitle("DEV window, benchmark version 4, DENSITY variant (out-of-fold predictions; n = crowns in the bin)",
                 fontsize=9, color=INK2, x=0.01, ha="left")
    fig.savefig(OUT / "fig_dev_results.png", dpi=DPI); plt.close(fig)


def fig_ideas(ideas, tab):
    d = tab[(tab["variant"] == "DENSITY") & (tab["subset"] == "all") & (tab["metric"] == "primary_cv_mean")]
    b2 = d[d["method"] == "B2"]["value"].iloc[0]; b2p = d[d["method"] == "B2+"]["value"].iloc[0]
    ideas = ideas.copy()
    ideas["pred"] = pd.to_numeric(ideas["predicted_score"]); ideas["act"] = pd.to_numeric(ideas["actual_score"])
    lo = min(ideas["pred"].min(), ideas["act"].min(), b2) - 0.01; hi = max(ideas["pred"].max(), ideas["act"].max()) + 0.01
    fig, axs = plt.subplots(1, 3, figsize=(11, 4.9), sharey=True, constrained_layout=True)
    for ax, run in zip(axs, (1, 2, 3)):
        s = ideas[ideas["run"] == run]
        ax.plot([lo, hi], [lo, hi], color=AXIS, lw=0.8, zorder=1)
        ax.axhline(b2, color=INK2, lw=0.9, ls="--", zorder=1); ax.axhline(b2p, color=ORANGE, lw=0.9, ls=":", zorder=1)
        k = s["decision"].str.upper().str.startswith("KEEP")
        ax.scatter(s.loc[k, "pred"], s.loc[k, "act"], s=34, color=BLUE, edgecolor="white", linewidth=0.8, zorder=3)
        ax.scatter(s.loc[~k, "pred"], s.loc[~k, "act"], s=30, marker="x", color=INK2, linewidth=1.1, zorder=3)
        placed = []
        for _, r in s.iterrows():
            dy = 3 - 9 * sum(abs(r["pred"] - a) < 0.003 and abs(r["act"] - b) < 0.003 for a, b in placed)
            placed.append((r["pred"], r["act"]))
            ax.annotate(str(r["idea"]), (r["pred"], r["act"]), xytext=(4, dy), textcoords="offset points", fontsize=7,
                        color=INK)
        ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
        ax.set_title(f"Run {run}"); ax.set_xlabel("predicted DEV score (researcher, before running)")
        ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
    axs[0].set_ylabel("actual DEV score (4-fold CV, DENSITY)")
    axs[2].legend(handles=[Line2D([], [], marker="o", ls="", color=BLUE, label="KEEP"),
                           Line2D([], [], marker="x", ls="", color=INK2, label="DROP"),
                           Line2D([], [], color=INK2, ls="--", label=f"B2 {b2:.4f}"),
                           Line2D([], [], color=ORANGE, ls=":", label=f"B2+ {b2p:.4f}"),
                           Line2D([], [], color=AXIS, label="predicted = actual")],
                  loc="lower right", fontsize=7, frameon=False)
    fig.suptitle("All 24 ideas: predicted against actual score (numbers = idea number)", fontsize=9, color=INK2,
                 x=0.01, ha="left")
    fig.savefig(OUT / "fig_ideas.png", dpi=DPI); plt.close(fig)


def scalebar_north(ax, x0, y0, size):
    L_ = 50 if size >= 250 else 20
    bx, by = x0 + 0.05 * size, y0 + 0.05 * size
    ax.plot([bx, bx + L_], [by, by], color=INK, lw=3, solid_capstyle="butt", zorder=5)
    ax.plot([bx, bx + L_ / 2], [by, by], color="white", lw=1.2, solid_capstyle="butt", zorder=6)
    ax.text(bx + L_ / 2, by + 0.015 * size, f"{L_} m", ha="center", va="bottom", fontsize=7, color=INK, zorder=6)
    nx, ny = x0 + 0.93 * size, y0 + 0.86 * size
    ax.annotate("", xy=(nx, ny + 0.08 * size), xytext=(nx, ny), zorder=6,
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, mutation_scale=12))
    ax.text(nx, ny + 0.09 * size, "N", ha="center", va="bottom", fontsize=9, fontweight="bold", color=INK, zorder=6)


def fig_map(oof):
    wid = L.dev_window("v4"); w = L.window_info(wid, "v4"); x0, y0, size = w["x0"], w["y0"], w["size"]
    cr = L.load_crowns(wid, "DENSITY", "v4")
    t = L.load_truth(wid, "DENSITY", "v4").set_index("treeID")
    g = cr.set_index("treeID").join(t[["true_class", "n_returns_epoch1"]])
    o = oof[(oof["variant"] == "DENSITY") & (oof["subset"] == "all")]
    for m, col in (("B2+", "wrong_b2p"), (PRIMARY, "wrong_primary")):
        s = o[o["method"] == m].set_index("treeID")
        g[col] = (s["pred"] != s["true_class"]).reindex(g.index)
        g[col + "_pred"] = s["pred"].reindex(g.index)
    cls_col = {"NONE": "#b0b0b0", "LOSS": ORANGE, "GROWTH": BLUE}
    fig, axs = plt.subplots(2, 2, figsize=(10, 10.4), constrained_layout=True)

    def frame(ax, title):
        ax.set_xlim(x0, x0 + size); ax.set_ylim(y0, y0 + size); ax.set_aspect("equal")
        ax.set_title(title)
        ax.ticklabel_format(useOffset=False, style="plain")
        ax.tick_params(labelsize=6.5)
        ax.set_xlabel("Easting (m), EPSG:32736", fontsize=7); ax.set_ylabel("Northing (m), EPSG:32736", fontsize=7)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(True)
        scalebar_north(ax, x0, y0, size)

    # (a) true class
    ax = axs[0, 0]
    for c in ("NONE", "LOSS", "GROWTH"):
        s = g[g["true_class"] == c]
        s.plot(ax=ax, color=cls_col[c], edgecolor="white", linewidth=0.3)
    n = g["true_class"].value_counts()
    ax.legend(handles=[Patch(color=cls_col[c], label=f"{c} ({n.get(c, 0)})") for c in ("NONE", "LOSS", "GROWTH")],
              loc="upper left", fontsize=7, frameon=True, framealpha=0.9, title="true class", title_fontsize=7)
    frame(ax, "(a) True class")
    # (b) epoch1 returns
    ax = axs[0, 1]
    steps = ["#cce3fd", "#84b9f3", "#338ced", "#1757ac", "#0e3d7e"]
    labs = [b[2] for b in S.RET_BINS]
    rb = [S._bin(v, S.RET_BINS) for v in g["n_returns_epoch1"].fillna(0)]
    g["rbin"] = rb
    for lab, colr in zip(labs, steps):
        s = g[g["rbin"] == lab]
        if len(s):
            s.plot(ax=ax, color=colr, edgecolor="white", linewidth=0.3)
    cnt = pd.Series(rb).value_counts()
    ax.legend(handles=[Patch(color=c, label=f"{l} ({cnt.get(l, 0)} crowns)") for l, c in zip(labs, steps)],
              loc="upper left", fontsize=7, frameon=True, framealpha=0.9, title="epoch1 returns >= 1.3 m",
              title_fontsize=7)
    frame(ax, "(b) Epoch1 returns per crown")
    # (c), (d) wrong crowns
    for ax, col, title in ((axs[1, 0], "wrong_b2p", "(c) Crowns B2+ gets wrong"),
                           (axs[1, 1], "wrong_primary", "(d) Crowns method_frozen (PRIMARY) gets wrong")):
        g[g[col] != True].plot(ax=ax, facecolor="#f2f2f2", edgecolor=LIGHT, linewidth=0.3)
        wr = g[g[col] == True]
        hand = []
        for c, hatch in (("NONE", "////"), ("LOSS", None), ("GROWTH", None)):
            s = wr[wr["true_class"] == c]
            fc = "#474747" if c == "NONE" else cls_col[c]
            if len(s):
                s.plot(ax=ax, facecolor=fc, edgecolor="white", linewidth=0.3, hatch=hatch)
            hand.append(Patch(facecolor=fc, hatch=hatch, edgecolor="white", label=f"true {c} ({len(s)})"))
        hand.append(Patch(facecolor="#f2f2f2", edgecolor=LIGHT, label=f"correct ({int((g[col] != True).sum())})"))
        ax.legend(handles=hand, loc="upper left", fontsize=7, frameon=True, framealpha=0.9,
                  title=f"wrong: {len(wr)} of {len(g)}", title_fontsize=7)
        frame(ax, title)
    fig.suptitle(f"DEV window {wid}, DENSITY variant, version 4; (c) and (d) use out-of-fold predictions "
                 "(4-fold CV by dev_fold)", fontsize=9, color=INK2, x=0.01, ha="left")
    fig.savefig(OUT / "fig_map_dev.png", dpi=DPI); plt.close(fig)
    return {"n_crowns": len(g), "wrong_b2p": int((g["wrong_b2p"] == True).sum()),
            "wrong_primary": int((g["wrong_primary"] == True).sum())}


def main():
    tab = pd.read_csv(OUT / "dev_final_table.csv")
    ideas = pd.read_csv(OUT / "ideas_all_runs.csv")
    oof = pd.read_csv(OUT / "oof_predictions_dev_final.csv")
    fig_dev_results(tab)
    fig_ideas(ideas, tab)
    print("map:", fig_map(oof))
    print("written fig_dev_results.png, fig_ideas.png, fig_map_dev.png")


if __name__ == "__main__":
    main()
