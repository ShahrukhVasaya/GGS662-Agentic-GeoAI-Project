"""Block 7 Part A figures (new files only, in results/figs_final/). Colour rule: orange #f47230 = LOSS and blue
#257de0 = GROWTH only (as classes: true or predicted class); methods and epochs use neutral greys.
  A1  L1_locked_wrong_right_map_v2.png  (newest map was L1_locked_wrong_right_map.png): axis labels with units and the
      CRS read from the outline file, scale bar, north arrow (grid north), accuracy (% of crowns correct) per method.
      Sources: results/locked_v4_predictions.csv, LOCKED crowns outline benchmark_v2/<LOCKED>/DENSITY/crowns.gpkg
      (window id from results/locked_v4_summary.json; the outline file only).
  A2  S3_differences_intervals_v3.png (from _v2): plain row names, footnote on the 19-33 blocks.
      Source: results/figs_final/stats_table.csv.
  A3  P2_sparse_p95_three_crowns_r4.png (from _r3): labelled dashed line at 1.3 m; epochs in neutral colours.
      Source: v4 DEV DENSITY pair (harness/locked_lib_v2._load_pair_any, DEV), crowns from logs/block5/examples.json.
  A4  F1_false_growth.png: LOCKED DENSITY, true-NONE crowns called GROWTH / LOSS for B2+, PRIMARY, SECONDARY.
      Source: results/figs_final/confusion_matrices.csv.
  A5  also P1_crown_side_view_r3.png and P4_concept_summary_vs_matched_r3.png (from _r2): the _r2 versions drew
      epoch2 in light blue and the P4 match lines and difference arrow in LOSS orange; now neutral. Same data and numbers.
Numbers drawn -> logs/block7/figs_block7_numbers.json.
Run: harness\\run_py.bat -B logs\\block7\\figs_block7.py"""
import json
import sys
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
RES = ROOT / "results"; OUT = RES / "figs_final"; LOG = ROOT / "logs" / "block7"
sys.path.insert(0, str(ROOT / "harness"))
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
LOSS_C, GROW_C, NONE_C = "#f47230", "#257de0", "#b0b0b0"
E1, E2 = "#191919", "#a8a8a8"                  # epoch1 black, epoch2 mid grey
DG, MG = "#4d4d4d", "#9c9c9c"
P, S = "method_frozen (PRIMARY)", "method_secondary_frozen (SECONDARY)"
plt.rcParams.update({"font.size": 16, "axes.titlesize": 18, "axes.labelsize": 16, "xtick.labelsize": 14,
                     "ytick.labelsize": 14, "legend.fontsize": 14, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False})
NUM = {}


def save(fig, name, **kw):
    p = OUT / name
    if p.exists():
        raise SystemExit(f"{p} exists")
    fig.savefig(p, dpi=300, bbox_inches="tight", **kw); plt.close(fig); print("written", name, flush=True)


# ---------------------------------------------------------------- A1
def a1():
    summ = json.load(open(RES / "locked_v4_summary.json")); lw = summ["locked_window"]
    g = gpd.read_file(ROOT / "benchmark_v2" / lw / "DENSITY" / "crowns.gpkg", layer="crowns")
    crs_name, epsg = g.crs.name, g.crs.to_epsg()
    units = {a.unit_name for a in g.crs.axis_info}
    if units != {"metre"}:
        raise SystemExit(f"unexpected units {units}")
    g["treeID"] = g["treeID"].astype(int); g = g.set_index("treeID")
    lp = pd.read_csv(RES / "locked_v4_predictions.csv"); lp = lp[lp.variant == "DENSITY"]
    x0, y0, x1, y1 = g.total_bounds
    fig, axs = plt.subplots(1, 3, figsize=(26, 10), constrained_layout=True)
    nums = {}
    for ax, (m, lab) in zip(axs, [("B2+", "B2+ (tuned baseline)"), (P, "PRIMARY (agent method 1)"), (S, "SECONDARY (agent method 2)")]):
        s = lp[lp.method == m].set_index("treeID")
        d = g.join(s[["predicted_class", "true_class"]])
        wrong = d.predicted_class != d.true_class
        acc = 100.0 * (~wrong).sum() / len(d)
        d[~wrong].plot(ax=ax, facecolor="#eeeeee", edgecolor="#cfcfcf", linewidth=0.3)
        hand = []
        for c, fc in (("NONE", "#474747"), ("LOSS", LOSS_C), ("GROWTH", GROW_C)):
            sub = d[wrong & (d.true_class == c)]
            if len(sub):
                sub.plot(ax=ax, facecolor=fc, edgecolor="white", linewidth=0.3)
            hand.append(Patch(facecolor=fc, label=f"wrong, true {c}: {len(sub)}"))
        hand.append(Patch(facecolor="#eeeeee", edgecolor="#cfcfcf", label=f"right: {int((~wrong).sum())}"))
        ax.legend(handles=hand, loc="lower left", fontsize=13, framealpha=0.95)
        ax.set_title(f"{lab}\n{acc:.1f} % of crowns correct ({int((~wrong).sum())} of {len(d)})", loc="left", fontsize=17)
        ax.set_aspect("equal")
        ax.set_xlabel(f"Easting (m), {crs_name}", fontsize=14); ax.set_ylabel("Northing (m)", fontsize=14)
        ax.ticklabel_format(style="plain", useOffset=False); ax.tick_params(labelsize=11)
        ax.set_xlim(x0 - 5, x1 + 5); ax.set_ylim(y0 - 30, y1 + 5)
        # scale bar 50 m and north arrow (grid north of the projected CRS)
        bx, by = x1 - 70, y0 - 20
        ax.plot([bx, bx + 50], [by, by], color=INK, lw=4, solid_capstyle="butt")
        ax.plot([bx, bx + 25], [by, by], color="white", lw=1.6, solid_capstyle="butt")
        ax.text(bx + 25, by + 3, "50 m", ha="center", va="bottom", fontsize=13)
        ax.annotate("", xy=(x1 - 8, y1 - 5), xytext=(x1 - 8, y1 - 35), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
        ax.text(x1 - 8, y1 - 2, "N", ha="center", va="bottom", fontsize=15, fontweight="bold")
        nums[m] = {"correct": int((~wrong).sum()), "n": int(len(d)), "accuracy_pct": round(acc, 1),
                   **{f"wrong_true_{c}": int((wrong & (d.true_class == c)).sum()) for c in ("NONE", "LOSS", "GROWTH")}}
    fig.suptitle(f"LOCKED window (unseen), DENSITY: crowns each method gets wrong, coloured by true class. "
                 f"CRS {crs_name} (EPSG:{epsg}); arrow = grid north", fontsize=19, fontweight="bold", x=0.01, ha="left")
    save(fig, "L1_locked_wrong_right_map_v2.png")
    NUM["A1"] = dict(nums, crs=crs_name, epsg=epsg, outline=f"benchmark_v2/{lw}/DENSITY/crowns.gpkg")


# ---------------------------------------------------------------- A2
CASE = {"LOCKED DENSITY all": "unseen window, all crowns",
        "LOCKED DENSITY_LINE covered": "unseen window, one flight line removed,\ncrowns with epoch1 returns",
        "v4T Test 1 DENSITY": "development window, LOSS made by\ntop removal (v4T Test 1)"}
COMP = {"PRIMARY - B2+": "Agent method 1 minus tuned baseline", "SECONDARY - B2+": "Agent method 2 minus tuned baseline"}


def a2():
    st = pd.read_csv(OUT / "stats_table.csv")
    fig, ax = plt.subplots(figsize=(15, 8.5))
    y = np.arange(len(st))[::-1]
    col = {"PRIMARY - B2+": DG, "SECONDARY - B2+": MG}
    rows = []
    for yi, (_, r) in zip(y, st.iterrows()):
        ax.plot([r.ci95_low, r.ci95_high], [yi, yi], color=col[r.comparison], lw=6, solid_capstyle="butt")
        ax.plot(r.point_estimate, yi, "o", color=INK, ms=11, zorder=3)
        ax.text(st.ci95_high.max() + 0.012, yi, f"{r.point_estimate:+.3f}  [{r.ci95_low:+.3f}, {r.ci95_high:+.3f}]", va="center", fontsize=15)
        rows.append(f"{COMP[r.comparison]},\n{CASE[r.case]}")
    ax.axvline(0, color=INK, lw=1.5)
    ax.set_yticks(y); ax.set_yticklabels(rows, fontsize=13)
    ax.set_xlabel("difference in primary score (mean of 3 class recalls, pooled); 95 % interval", fontsize=15)
    ax.set_xlim(min(st.ci95_low.min(), 0) - 0.02, st.ci95_high.max() + 0.12)
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.set_title("How much better than the tuned baseline? Differences with 95 % intervals", loc="left", fontsize=18)
    nb = sorted(set(int(b) for b in st.n_blocks))
    ax.text(0.0, -0.2, f"Intervals: paired spatial block bootstrap, 50 m blocks, {min(nb)} to {max(nb)} blocks per case, "
            f"{int(st.resamples[0])} resamples (seed {int(st.seed[0])}).\nWith so few blocks the intervals are rough. "
            "Agent method 1 = PRIMARY, agent method 2 = SECONDARY, tuned baseline = B2+.",
            transform=ax.transAxes, fontsize=12, color=INK2, va="top")
    save(fig, "S3_differences_intervals_v3.png")
    NUM["A2"] = {"rows": st[["case", "comparison", "point_estimate", "ci95_low", "ci95_high", "n_blocks"]].to_dict("records")}


# ---------------------------------------------------------------- A3 + A5 (P figures)
def p_figs():
    import loader as L
    import locked_lib_v2 as K
    from method import crown_p95
    ex = json.load(open(ROOT / "logs" / "block5" / "examples.json"))
    dev = L.dev_window("v4")
    pair = K._load_pair_any(dev, "DENSITY")
    truth = K._load_truth_any(dev, "DENSITY").set_index("treeID")
    cx = {int(t): g.centroid.x for t, g in pair["crowns"].set_index("treeID").geometry.items()}

    def pts(ep, c):
        m = pair[ep]["crown_id"] == c
        return pair[ep]["x"][m] - cx[c], pair[ep]["hag"][m]

    def p95(h):
        v = h[h >= 1.3]
        return float(np.percentile(v, 95, method="linear")), int(len(v))
    box = dict(facecolor="white", edgecolor="none", alpha=0.9, pad=1.5)
    # ---- P2 r4
    fig, axs = plt.subplots(1, 3, figsize=(19, 7.8), sharey=True)
    ymax = 0; nums = {}
    for ax, (N, c) in zip(axs, ex["P2"].items()):
        x2, h2 = pts("epoch2", c); x1, h1 = pts("epoch1", c)
        P1_, n1 = p95(h1); P2_, n2 = p95(h2)
        if n1 != int(truth.at[c, "n_returns_epoch1"]) or n2 != int(truth.at[c, "n_returns_epoch2"]):
            raise SystemExit("count mismatch")
        ax.scatter(x2, h2, s=6, color=E2, alpha=0.7, lw=0); ax.scatter(x1, h1, s=34, color=E1, lw=0)
        ax.axhline(P2_, color=MG, lw=2.8, ls=(0, (6, 3))); ax.axhline(P1_, color=E1, lw=2.2)
        ax.axhline(1.3, color=INK2, lw=1.4, ls="--")
        ax.text(0.98, 1.3, "1.3 m: lowest height counted", transform=ax.get_yaxis_transform(), ha="right", va="bottom",
                fontsize=12, color=INK2, bbox=box)
        hi2 = P2_ >= P1_
        ax.text(0.98, P2_, f"epoch2 P95 {P2_:.2f} m", transform=ax.get_yaxis_transform(), ha="right",
                va="bottom" if hi2 else "top", fontsize=14, color=DG, bbox=box, zorder=5)
        ax.text(0.02, P1_, f"epoch1 P95 {P1_:.2f} m", transform=ax.get_yaxis_transform(), ha="left",
                va="top" if hi2 else "bottom", fontsize=14, color=E1, bbox=box, zorder=5)
        ax.set_title(f"treeID {c}\n{n1} epoch1 returns ≥ 1.3 m"); ax.grid(color=GRID); ax.set_axisbelow(True)
        ax.set_xlabel("easting offset (m)"); ymax = max(ymax, h2.max(), h1.max())
        nums[c] = {"epoch1_P95_m": round(P1_, 2), "epoch2_P95_m": round(P2_, 2), "epoch1_n": n1, "epoch2_n": n2}
    axs[0].set_ylabel("height above ground (m)"); axs[0].set_ylim(0, ymax * 1.12)
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color=E1, ms=8, label="epoch1 returns"),
                        Line2D([], [], marker="o", ls="", color=E2, ms=8, label="epoch2 returns"),
                        Line2D([], [], color=E1, lw=2.2, label="epoch1 P95"),
                        Line2D([], [], color=MG, lw=2.8, ls=(0, (6, 3)), label="epoch2 P95"),
                        Line2D([], [], color=INK2, lw=1.4, ls="--", label="1.3 m")],
               loc="lower center", ncol=5, frameon=False, fontsize=15)
    fig.suptitle("Three unchanged (NONE) DEV crowns: the sparse epoch1 P95 against the dense epoch2 P95",
                 fontsize=20, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 1)); save(fig, "P2_sparse_p95_three_crowns_r4.png")
    NUM["A3_P2"] = nums
    # ---- P1 r3
    c = ex["P1"]
    fig, axs = plt.subplots(1, 2, figsize=(14, 6.5), sharex=True, sharey=True); ymax = 0; nums = {}
    for ax, ep, col, s_, lab in ((axs[0], "epoch1", E1, 14, "epoch1 (sparse)"), (axs[1], "epoch2", E2, 5, "epoch2 (dense)")):
        x, h = pts(ep, c); P_, n = p95(h)
        ax.scatter(x, h, s=s_, color=col, alpha=0.9, lw=0)
        ax.axhline(P_, color=INK, lw=2.2); ax.axhline(1.3, color=INK2, lw=1.2, ls="--")
        ax.text(0.98, P_, f"P95 = {P_:.2f} m", transform=ax.get_yaxis_transform(), ha="right", va="bottom", fontsize=15)
        ax.text(0.98, 1.3, "1.3 m", transform=ax.get_yaxis_transform(), ha="right", va="bottom", fontsize=12, color=INK2)
        ax.set_title(f"{lab}: {n} returns ≥ 1.3 m"); ax.grid(color=GRID); ax.set_axisbelow(True)
        ax.set_xlabel("easting offset from crown centre (m)"); ymax = max(ymax, h.max())
        nums[ep] = {"P95_m": round(P_, 2), "n": n}
    axs[0].set_ylabel("height above ground (m)"); axs[0].set_ylim(0, ymax * 1.08)
    fig.suptitle(f"One DEV crown (treeID {c}, NONE), side view", fontsize=20, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(); save(fig, "P1_crown_side_view_r3.png"); NUM["A5_P1"] = nums
    # ---- P4 r3
    from scipy.spatial import cKDTree
    c = ex["P4"]; Kn = 5
    e1, e2 = pair["epoch1"], pair["epoch2"]
    m2 = e2["return_number"] == 1
    m1 = (e1["crown_id"] == c) & (e1["hag"] >= 1.3) & (e1["return_number"] == 1)
    _, nb = cKDTree(np.c_[e2["x"][m2], e2["y"][m2]]).query(np.c_[e1["x"][m1], e1["y"][m1]], k=Kn)
    X2, H2 = e2["x"][m2] - cx[c], e2["hag"][m2]; x1, h1 = e1["x"][m1] - cx[c], e1["hag"][m1]
    xA, hA = pts("epoch1", c); xB, hB = pts("epoch2", c); PA, _ = p95(hA); PB, _ = p95(hB)
    fig, axs = plt.subplots(1, 2, figsize=(18, 7.5), sharey=True)
    ax = axs[0]
    ax.scatter(xB, hB, s=6, color=E2, alpha=0.7, lw=0); ax.scatter(xA, hA, s=30, color=E1, lw=0)
    ax.axhline(PA, color=E1, lw=2.2); ax.axhline(PB, color=MG, lw=2.8, ls=(0, (6, 3)))
    ax.annotate("", xy=(0.9, PB), xytext=(0.9, PA), xycoords=("axes fraction", "data"), arrowprops=dict(arrowstyle="->", lw=2.2, color=INK))
    ax.text(0.88, (PA + PB) / 2, f"difference\n{PB - PA:+.2f} m\n({100 * (PB - PA) / PA:+.1f} %)", transform=ax.get_yaxis_transform(),
            ha="right", va="center", fontsize=15, color=INK, fontweight="bold", bbox=box)
    ax.text(0.02, PA, f"epoch1 P95 {PA:.2f} m", transform=ax.get_yaxis_transform(), va="bottom", fontsize=14, bbox=box, zorder=5)
    ax.text(0.02, PB, f"epoch2 P95 {PB:.2f} m", transform=ax.get_yaxis_transform(), va="top", fontsize=14, color=DG, bbox=box, zorder=5)
    ax.set_title("Crown summary (B2):\ncompare two P95 lines"); ax.set_xlabel("easting offset (m)")
    ax.set_ylabel("height above ground (m)"); ax.grid(color=GRID); ax.set_axisbelow(True)
    ax = axs[1]
    for i in range(len(x1)):
        for j in nb[i]:
            ax.plot([x1[i], X2[j]], [h1[i], H2[j]], color=MG, lw=0.7, alpha=0.6, zorder=1)
    u = np.unique(nb)
    ax.scatter(X2[u], H2[u], s=18, color=E2, edgecolor=DG, lw=0.5, zorder=2); ax.scatter(x1, h1, s=36, color=E1, lw=0, zorder=3)
    ax.set_title(f"Matched locations (PRIMARY):\neach epoch1 return → its {Kn} nearest epoch2 returns")
    ax.set_xlabel("easting offset (m)"); ax.grid(color=GRID); ax.set_axisbelow(True)
    ax.text(0.02, 0.02, f"{len(x1)} epoch1 first returns ≥ 1.3 m, {len(x1) * Kn} pairs;\nneighbours in x, y (first returns), "
            f"rule of final/primary_imports/common.py;\nK = {Kn} shown (K is chosen from 5 or 10 when the method is fitted)",
            transform=ax.transAxes, fontsize=12, color=INK2, va="bottom")
    axs[0].set_ylim(0, max(hA.max(), hB.max(), H2[u].max()) * 1.08)
    fig.suptitle(f"Two ways to compare surveys: one DEV LOSS crown (treeID {c}, scaled −40 %)", fontsize=20,
                 fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(); save(fig, "P4_concept_summary_vs_matched_r3.png")
    NUM["A5_P4"] = {"epoch1_P95_m": round(PA, 2), "epoch2_P95_m": round(PB, 2), "difference_m": round(PB - PA, 2),
                    "difference_pct": round(100 * (PB - PA) / PA, 1), "matched": int(len(x1)), "K": Kn}


# ---------------------------------------------------------------- A4
def a4():
    cm = pd.read_csv(OUT / "confusion_matrices.csv")
    ms = [("B2+", "B2+\n(tuned baseline)"), ("PRIMARY", "PRIMARY\n(agent method 1)"), ("SECONDARY", "SECONDARY\n(agent method 2)")]
    g, l, n = [], [], []
    for m, _ in ms:
        s = cm[(cm.case == "LOCKED DENSITY all") & (cm.method == m) & (cm.true_class == "NONE")].set_index("predicted_class")["n"]
        g.append(int(s["GROWTH"])); l.append(int(s["LOSS"])); n.append(int(s.sum()))
    if len(set(n)) != 1:
        raise SystemExit("NONE totals differ")
    fig, ax = plt.subplots(figsize=(13, 7.5))
    x = np.arange(3); w = 0.38
    ax.bar(x - w / 2, g, w, color=GROW_C, edgecolor=INK, linewidth=0.6, label="called GROWTH")
    ax.bar(x + w / 2, l, w, color=LOSS_C, edgecolor=INK, linewidth=0.6, label="called LOSS")
    for xi, v in zip(x - w / 2, g):
        ax.text(xi, v + 2, f"{v}\n({100 * v / n[0]:.1f} %)", ha="center", va="bottom", fontsize=14)
    for xi, v in zip(x + w / 2, l):
        ax.text(xi, v + 2, f"{v}\n({100 * v / n[0]:.1f} %)", ha="center", va="bottom", fontsize=14)
    ax.set_xticks(x); ax.set_xticklabels([b for _, b in ms], fontsize=15)
    ax.set_ylabel(f"unchanged crowns called changed\n(of {n[0]} true-NONE crowns)")
    ax.set_ylim(0, max(g + l) * 1.3); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.legend(loc="upper right", frameon=False, fontsize=15)
    ax.set_title("LOCKED window, DENSITY: false alarms on unchanged crowns", loc="left")
    save(fig, "F1_false_growth.png")
    NUM["A4"] = {m: {"called_GROWTH": gi, "called_LOSS": li, "n_true_NONE": n[0]} for (m, _), gi, li in zip(ms, g, l)}


def main():
    if (LOG / "figs_block7_numbers.json").exists():
        raise SystemExit("exists")
    a1(); a2(); a4(); p_figs()
    with open(LOG / "figs_block7_numbers.json", "x") as f:
        json.dump(NUM, f, indent=1, default=str)


if __name__ == "__main__":
    main()
