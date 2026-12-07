"""Block 2 step 7 on version 3: results/fig_baselines.png, 2 x 2 panel, from results/baselines_dev_v3.csv.
(a) primary score (CV mean, fold values as dots) for B0, B1, B2 and the one-survey baselines B3, B4 as a fifth group;
    DENSITY (all crowns) and DENSITY_LINE (covered crowns) side by side;
(b) recall by true change size; (c) mean per-class recall by epoch1 returns bin; (d) share of NONE crowns called
    changed, by epoch1 returns bin. (b)-(d): DENSITY, pooled out-of-fold predictions.
Run:  run_py.bat -B harness/make_figure.py [v3|v4]   (v3 -> fig_baselines.png, v4 -> fig_baselines_v4.png)"""
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pathlib import Path
import scorer as S

OUT = Path(__file__).resolve().parent.parent / "results"   # no loader import: rasterio/GDAL + matplotlib bar -> 0xc06d007f here
COL = {"B0": "#8a8a8a", "B1": "#257de0", "B2": "#f47230", "B3": "#00b894", "B4": "#f2a600"}
MRK = {"B1": "o", "B2": "s", "B3": "^", "B4": "D"}
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v3"
FIG = "fig_baselines.png" if VERSION == "v3" else f"fig_baselines_{VERSION}.png"
TITLE = {"v3": "benchmark version 3 (per-crown common height scale)",
         "v4": "benchmark version 4 (common height scale, 0.5 m floor, 0.01 m dithered rounding)"}[VERSION]
INK, INK2, GRID = "#1a1a1a", "#5c5c5c", "#e4e4e4"


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8.5)
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)


def main():
    d = pd.read_csv(OUT / f"baselines_dev_{VERSION}.csv")
    fig, axs = plt.subplots(2, 2, figsize=(12.5, 9.2))
    # (a)
    ax = axs[0, 0]; style(ax)
    xs = {"B0": 0, "B1": 1, "B2": 2, "B3": 3.5, "B4": 4.5}
    w = 0.36
    for m, x0 in xs.items():
        for j, (v, sub, hatch, alpha) in enumerate((("DENSITY", "all", None, 1.0), ("DENSITY_LINE", "covered", "////", 0.55))):
            s = d[(d.method == m) & (d.variant == v) & (d.subset == sub)]
            mean = float(s[s.metric == "primary_cv_mean"].value.iloc[0])
            folds = s[s.metric == "primary_fold"].value.to_numpy()
            x = x0 + (j - 0.5) * (w + 0.03)
            ax.bar(x, mean, w, color=COL[m], alpha=alpha, hatch=hatch, edgecolor="white", lw=0)
            ax.scatter(np.full(len(folds), x), folds, s=16, color=INK, zorder=3, lw=0)
            ax.text(x, max(mean, folds.max()) + 0.015, f"{mean:.3f}", ha="center", va="bottom", fontsize=7.5, color=INK)
    ax.axhline(1 / 3, color=INK2, lw=1, ls="--"); ax.text(-0.45, 1 / 3 - 0.04, "chance 1/3", fontsize=7.5, color=INK2, ha="left")
    ax.set_xticks(list(xs.values()), ["B0\nalways\nNONE", "B1\nthesis\nthresholds", "B2\ntuned\nthresholds",
                                      "B3\nepoch2\nonly", "B4\nepoch1\nonly"])
    ax.annotate("", xy=(3.05, -0.215), xytext=(4.95, -0.215), xycoords=("data", "axes fraction"),
                arrowprops=dict(arrowstyle="-", color=INK2, lw=1))
    ax.text(4.0, -0.265, "one-survey baselines", transform=ax.get_xaxis_transform(), ha="center", fontsize=8, color=INK2)
    ax.set_ylim(0, 1.0); ax.set_ylabel("primary score (mean of 3 recalls)", color=INK, fontsize=9)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color="#8a8a8a", label="DENSITY, all crowns"),
                       Patch(facecolor="#8a8a8a", alpha=0.55, hatch="////", edgecolor="white", label="DENSITY_LINE, covered crowns"),
                       plt.Line2D([], [], marker="o", ls="", color=INK, ms=4, label="fold values (4)")],
              fontsize=7.5, frameon=False, loc="upper left")
    ax.set_title("(a) Primary score, 4-fold CV on DEV", loc="left", fontsize=10.5, color=INK)
    dd = d[(d.variant == "DENSITY") & (d.subset == "all")]
    # (b)
    ax = axs[0, 1]; style(ax)
    s = dd[dd.metric == "recall_by_change_bin"].set_index("group")
    order = S.CHANGE_BIN_ORDER
    for m in ("B1", "B2", "B3", "B4"):
        sm = dd[(dd.method == m) & (dd.metric == "recall_by_change_bin")].set_index("group").loc[order]
        ax.plot(range(len(order)), sm.value, color=COL[m], marker=MRK[m], lw=2, ms=6, label=m)
    nb = s[s.index.isin(order)].groupby(level=0).n.first().loc[order]
    ax.set_xticks(range(len(order)), [f"{g.replace(' ', chr(10), 1)}\nn={int(n)}" for g, n in zip(order, nb)], fontsize=7.5)
    ax.set_ylim(0, 1.18); ax.set_yticks(np.arange(0, 1.01, 0.2))
    ax.set_ylabel("recall of the true class", fontsize=9, color=INK)
    ax.set_xlabel("true change of full-density P95 (%)", fontsize=9, color=INK)
    ax.legend(fontsize=8, frameon=False, ncol=4, loc="upper center")
    ax.set_title("(b) Recall by true change size (DENSITY)", loc="left", fontsize=10.5, color=INK)
    # (c), (d)
    rb = [lab for _, _, lab in S.RET_BINS]
    for ax, metric, cls, ylab, title in (
            (axs[1, 0], "recall_by_returns_bin", "mean3", "mean of 3 per-class recalls", "(c) Primary score by epoch1 returns per crown (DENSITY)"),
            (axs[1, 1], "none_called_changed_by_returns_bin", "NONE", "share of NONE crowns called changed", "(d) NONE crowns called changed, by epoch1 returns (DENSITY)")):
        style(ax)
        for m in ("B1", "B2", "B3", "B4"):
            sm = dd[(dd.method == m) & (dd.metric == metric) & (dd["class"] == cls)].set_index("group").loc[rb]
            ax.plot(range(len(rb)), sm.value, color=COL[m], marker=MRK[m], lw=2, ms=6, label=m)
        nn = dd[(dd.method == "B1") & (dd.metric == metric) & (dd["class"] == cls)].set_index("group").loc[rb].n
        ax.set_xticks(range(len(rb)), [f"{g}\nn={int(n)}" for g, n in zip(rb, nn)], fontsize=8)
        ax.set_xlabel("epoch1 returns >= 1.3 m in the crown" + (" (NONE crowns)" if cls == "NONE" else " (all crowns)"),
                      fontsize=9, color=INK)
        ax.set_ylabel(ylab, fontsize=9, color=INK)
        ax.set_ylim(0, 1.0 if cls == "mean3" else max(0.4, float(dd[dd.metric == metric].value.max()) + 0.05))
        if cls == "mean3":
            ax.axhline(1 / 3, color=INK2, lw=1, ls="--")
        ax.legend(fontsize=8, frameon=False, ncol=4, loc="upper left")
        ax.set_title(title, loc="left", fontsize=10.5, color=INK)
    fig.suptitle(f"Baselines on the DEV window, {TITLE}", fontsize=12, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.subplots_adjust(hspace=0.42)
    fig.savefig(OUT / FIG, dpi=150)
    print("written", OUT / FIG)


if __name__ == "__main__":
    main()
