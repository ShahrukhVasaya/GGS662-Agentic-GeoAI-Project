"""r3 (Block 5): figure P2 only, layout fix of P2_sparse_p95_three_crowns_r2.png (the legend anchor squeezed the panels).
Same crowns (logs/block5/examples.json), same data and same numbers as fig_points.py / fig_points_r2.py.
Writes results/figs_final/P2_sparse_p95_three_crowns_r3.png and logs/block5/fig_p2_r3_numbers.json.
Run: harness\\run_py.bat -B logs\\block5\\fig_p2_r3.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fig_points_r2 as F                                # noqa: E402  (helpers and style only; its main() is not run)
import matplotlib.pyplot as plt                          # noqa: E402
from matplotlib.lines import Line2D                      # noqa: E402

NUM = {}


def main():
    ex = json.load(open(F.LOG / "examples.json"))
    dev = F.L.dev_window("v4")
    pair = F.K._load_pair_any(dev, "DENSITY")
    truth = F.K._load_truth_any(dev, "DENSITY").set_index("treeID")
    cr = pair["crowns"].set_index("treeID")
    cx = {int(t): g.centroid.x for t, g in cr.geometry.items()}
    fig, axs = plt.subplots(1, 3, figsize=(19, 7.8), sharey=True)
    ymax = 0
    box = dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5)
    for ax, (N, c) in zip(axs, ex["P2"].items()):
        x2, _, h2, _ = F.crown_pts(pair["epoch2"], c); x1, _, h1, _ = F.crown_pts(pair["epoch1"], c)
        P1_, n1 = F.p95(h1); P2_, n2 = F.p95(h2)
        if n1 != int(truth.at[c, "n_returns_epoch1"]) or n2 != int(truth.at[c, "n_returns_epoch2"]):
            raise SystemExit(f"{c}: counts differ from key_v4 truth")
        ax.scatter(x2 - cx[c], h2, s=6, color=F.E2, alpha=0.6, lw=0)
        ax.scatter(x1 - cx[c], h1, s=34, color=F.E1, lw=0)
        ax.axhline(P2_, color=F.E2, lw=2.8, ls="--"); ax.axhline(P1_, color=F.E1, lw=2.2)
        hi2 = P2_ >= P1_
        ax.text(0.98, P2_, f"epoch2 P95 {P2_:.2f} m", transform=ax.get_yaxis_transform(), ha="right",
                va="bottom" if hi2 else "top", fontsize=14, color="#2a6db5", bbox=box, zorder=5)
        ax.text(0.02, P1_, f"epoch1 P95 {P1_:.2f} m", transform=ax.get_yaxis_transform(), ha="left",
                va="top" if hi2 else "bottom", fontsize=14, color=F.E1, bbox=box, zorder=5)
        ax.set_title(f"treeID {c}\n{n1} epoch1 returns ≥ 1.3 m"); ax.grid(color=F.GRID); ax.set_axisbelow(True)
        ax.set_xlabel("easting offset (m)")
        ymax = max(ymax, h2.max(), h1.max())
        NUM[f"P2/{c}/epoch1_P95_m"] = round(P1_, 2); NUM[f"P2/{c}/epoch2_P95_m"] = round(P2_, 2)
        NUM[f"P2/{c}/epoch1_n_ge_1.3"] = n1; NUM[f"P2/{c}/target_N"] = int(N)
    axs[0].set_ylabel("height above ground (m)"); axs[0].set_ylim(0, ymax * 1.12)
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color=F.E1, ms=8, label="epoch1 returns"),
                        Line2D([], [], marker="o", ls="", color=F.E2, ms=8, label="epoch2 returns"),
                        Line2D([], [], color=F.E1, lw=2.2, label="epoch1 P95"),
                        Line2D([], [], color=F.E2, lw=2.8, ls="--", label="epoch2 P95")],
               loc="lower center", ncol=4, frameon=False, fontsize=15)
    fig.suptitle("Three unchanged (NONE) DEV crowns: the sparse epoch1 P95 against the dense epoch2 P95",
                 fontsize=20, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    F.save(fig, "P2_sparse_p95_three_crowns_r3.png")
    with open(F.LOG / "fig_p2_r3_numbers.json", "x") as f:
        json.dump(NUM, f, indent=1)


if __name__ == "__main__":
    main()
