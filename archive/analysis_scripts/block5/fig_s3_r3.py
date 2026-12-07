"""r3 (Block 5): copy of fig_s3_r2.py; r2 put labels above their rows into the title. Labels now in one column
right of all intervals, centred on the row. Output _r3.
r2 (Block 5): figure S3 only, redrawn from results/figs_final/stats_table.csv (no recomputation). Run 1
(S3_differences_intervals.png) had the zero line crossing one label; labels now sit on a white box.
Run: harness\\run_py.bat -B logs\\block5\\fig_s3_r2.py"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "figs_final"


def main():
    p = OUT / "S3_differences_intervals_r3.png"
    if p.exists():
        raise SystemExit("exists")
    st = pd.read_csv(OUT / "stats_table.csv")
    fig, ax = plt.subplots(figsize=(14, 7.5))
    y = np.arange(len(st))[::-1]
    col = {"PRIMARY - B2+": "#257de0", "SECONDARY - B2+": "#7fb2ec"}
    for yi, (_, r) in zip(y, st.iterrows()):
        ax.plot([r.ci95_low, r.ci95_high], [yi, yi], color=col[r.comparison], lw=5, solid_capstyle="butt")
        ax.plot(r.point_estimate, yi, "o", color="#191919", ms=11, zorder=3)
        ax.text(st.ci95_high.max() + 0.012, yi, f"{r.point_estimate:+.3f}  [{r.ci95_low:+.3f}, {r.ci95_high:+.3f}]",
                va="center", fontsize=15, zorder=5, bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    ax.axvline(0, color="#191919", lw=1.5, zorder=1)
    ax.set_yticks(y); ax.set_yticklabels([f"{r.case}\n{r.comparison}" for _, r in st.iterrows()], fontsize=15)
    ax.set_xlabel("difference in primary score (mean of 3 class recalls), 95 % interval", fontsize=16)
    ax.tick_params(axis="x", labelsize=14)
    ax.set_xlim(min(st.ci95_low.min(), 0) - 0.02, st.ci95_high.max() + 0.12)
    ax.grid(axis="x", color="#e7e7e7"); ax.set_axisbelow(True)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.set_title(f"Paired spatial block bootstrap (50 m blocks, {int(st.resamples[0])} resamples, seed {int(st.seed[0])})",
                 loc="left", fontsize=18, fontweight="bold")
    fig.savefig(p, dpi=300, bbox_inches="tight"); plt.close(fig)
    print("written", p.name)


if __name__ == "__main__":
    main()
