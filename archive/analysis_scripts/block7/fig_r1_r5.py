"""r5 (Block 7, colour rule A5): copy of logs/block5/fig_r1_r4.py; KEEP markers and the B2+ line no longer use the GROWTH blue / LOSS orange. Output _r5.
r4 (Block 5): copy of fig_r1_r2.py. r2 and r3 failed (annotation boxes are not placed before drawing); labels
are now plain ax.text objects at a pixel offset converted to data coordinates, with a leader line drawn by ax.plot.
Outputs renamed _r4. Same sources and numbers.
r2 (Block 5): figure R1 only. Run 1 of R1 (R1_fig_ideas_redrawn.png) still had labels touching neighbouring
markers, because markers were tested as points. Here every marker is a box (radius 11 px) and labels get a thin
leader line. Same sources and numbers: results/ideas_all_runs.csv, results/dev_final_table.csv (B2, B2+).
Writes results/figs_final/R1_fig_ideas_redrawn_r5.png and logs/block7/fig_r1_r5_numbers.json.
Run: harness\\run_py.bat -B logs\\block5\\fig_r1_r2.py"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.transforms import Bbox

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "block5"))
import fig_charts as F                                   # noqa: E402  (style and helpers; its main() is not run)
import matplotlib.pyplot as plt                          # noqa: E402
from matplotlib.lines import Line2D                      # noqa: E402


def main():
    dev = pd.read_csv(F.RES / "dev_final_table.csv")
    ideas = pd.read_csv(F.RES / "ideas_all_runs.csv")
    b2 = float(F.one(dev, method="B2", variant="DENSITY", subset="all", metric="primary_cv_mean")["value"])
    b2p = float(F.one(dev, method="B2+", variant="DENSITY", subset="all", metric="primary_cv_mean")["value"])
    ideas["pred"] = pd.to_numeric(ideas["predicted_score"]); ideas["act"] = pd.to_numeric(ideas["actual_score"])
    lo = min(ideas["pred"].min(), ideas["act"].min(), b2) - 0.01; hi = max(ideas["pred"].max(), ideas["act"].max()) + 0.01
    fig, axs = plt.subplots(1, 3, figsize=(21, 8.2), sharey=True)
    for ax, run in zip(axs, (1, 2, 3)):
        s = ideas[ideas["run"] == run]
        ax.plot([lo, hi], [lo, hi], color=F.AXIS, lw=1, zorder=1)
        ax.axhline(b2, color=F.INK2, lw=1.4, ls="--", zorder=1); ax.axhline(b2p, color="#666666", lw=1.4, ls=":", zorder=1)
        k = s["decision"].str.upper().str.startswith("KEEP")
        ax.scatter(s.loc[k, "pred"], s.loc[k, "act"], s=90, color="#191919", edgecolor="white", linewidth=1, zorder=3)
        ax.scatter(s.loc[~k, "pred"], s.loc[~k, "act"], s=80, marker="x", color=F.INK2, linewidth=2, zorder=3)
        ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
        ax.set_title(f"Run {run}", loc="left"); ax.set_xlabel("predicted DEV score")
        ax.grid(color=F.GRID); ax.set_axisbelow(True)
    fig.tight_layout(rect=(0, 0.1, 1, 0.93))
    fig.canvas.draw(); rend = fig.canvas.get_renderer()
    R = 11
    cand = [(a * np.cos(t), a * np.sin(t)) for a in (16, 26, 38, 52) for t in np.deg2rad(np.arange(30, 390, 30))]
    for ax, run in zip(axs, (1, 2, 3)):
        s = ideas[ideas["run"] == run].sort_values(["act", "pred"], ascending=False)
        pts = ax.transData.transform(np.c_[s["pred"], s["act"]])
        blocked = [Bbox.from_extents(px - R, py - R, px + R, py + R) for px, py in pts]
        axbb = ax.get_window_extent(rend)
        for (_, r), (px, py) in zip(s.iterrows(), pts):
            inv = ax.transData.inverted()
            for dx, dy in cand:
                tx, ty = inv.transform((px + dx, py + dy))
                t = ax.text(tx, ty, str(r["idea"]), fontsize=15, color=F.INK, ha="center", va="center", zorder=4)
                bb = t.get_window_extent(rend).expanded(1.15, 1.15)
                inside = axbb.x0 < bb.x0 and bb.x1 < axbb.x1 and axbb.y0 < bb.y0 and bb.y1 < axbb.y1
                if inside and not any(bb.overlaps(o) for o in blocked):
                    blocked.append(bb)
                    if np.hypot(dx, dy) > 20:
                        ex, ey = inv.transform((px + dx * 0.55, py + dy * 0.55))
                        ax.plot([r["pred"], ex], [r["act"], ey], color=F.INK2, lw=0.8, zorder=2)
                    break
                t.remove()
            else:
                raise SystemExit(f"no free place for idea {r['idea']} in run {run}")
    axs[0].set_ylabel("actual DEV score (4-fold CV, DENSITY)")
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color="#191919", ms=11, label="KEEP"),
                        Line2D([], [], marker="x", ls="", color=F.INK2, ms=11, mew=2, label="DROP"),
                        Line2D([], [], color=F.INK2, ls="--", lw=1.6, label=f"B2 {b2:.4f}"),
                        Line2D([], [], color="#666666", ls=":", lw=1.6, label=f"B2+ {b2p:.4f}"),
                        Line2D([], [], color=F.AXIS, lw=1.2, label="predicted = actual")],
               loc="lower center", ncol=5, frameon=False, fontsize=15)
    fig.suptitle("All 24 ideas: predicted against actual score (numbers = idea number)", fontsize=20,
                 fontweight="bold", x=0.01, ha="left")
    F.save(fig, "R1_fig_ideas_redrawn_r5.png")
    with open(Path(__file__).resolve().parent / "fig_r1_r5_numbers.json", "x") as f:
        json.dump({"B2": b2, "B2+": b2p, "ideas": ideas[["run", "idea", "pred", "act", "decision"]].to_dict("records")}, f, indent=1)


if __name__ == "__main__":
    main()
