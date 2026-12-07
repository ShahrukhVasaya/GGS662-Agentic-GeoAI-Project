"""r2 (Block 5): copy of fig_points.py with layout fixes only (P2 titles/labels, P4 titles/labels, P5 title); writes *_r2.png and fig_points_r2_numbers.json. Data and numbers unchanged.
Block 5: point-cloud figures P1-P5 (DEV only). Crowns come from logs/block5/examples.json (rules in EXAMPLE_RULES.md).
Data:
  v4 DEV DENSITY pair through harness/locked_lib_v2._load_pair_any (DEV; key files read as DEV lines only) for P1, P2,
  P4, P5 (the points a method sees: u-scaled, 0.5 m floor, noise);
  full-density key files for P3: key_v2/fulldensity/<DEV>/full_before.laz (original), full_after.laz (v2 edit = the
  v4 LOSS scaling of this crown), key_v4T/full_deleted_index.npy (v4T top removal); heights normalised with the DEV DTM
  and multiplied by the crown's u (key_v3/nuisance.csv DEV lines), as in the v3/v4 truth.
Every number drawn is written to logs/block5/fig_points_numbers.json with its source.
Run: harness\\run_py.bat -B logs\\block5\\fig_points.py"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import laspy
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness")); sys.path.insert(0, str(ROOT / "scripts"))
import locked_lib_v2 as K                               # noqa: E402
import loader as L                                      # noqa: E402
import crown_p95 as cp                                  # noqa: E402
from nuisance_v3 import scale_hag                       # noqa: E402
from method import crown_p95                            # noqa: E402

OUT = ROOT / "results" / "figs_final"; LOG = ROOT / "logs" / "block5"
DPI = 300
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
CLS = {"NONE": "#b0b0b0", "LOSS": "#f47230", "GROWTH": "#257de0"}
E1, E2 = "#191919", "#8fb8e8"          # epoch1 dark, epoch2 light blue (not a class colour role)
plt.rcParams.update({"font.size": 16, "axes.titlesize": 18, "axes.labelsize": 16, "xtick.labelsize": 14,
                     "ytick.labelsize": 14, "legend.fontsize": 14, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False})
NUM = {}


def save(fig, name):
    p = OUT / name
    if p.exists():
        raise SystemExit(f"{p} exists")
    fig.savefig(p, dpi=DPI, bbox_inches="tight"); plt.close(fig)
    print("written", p.name, flush=True)


def crown_pts(ep, c):
    m = ep["crown_id"] == c
    return ep["x"][m], ep["y"][m], ep["hag"][m], ep["return_number"][m]


def p95(h):
    v = h[h >= 1.3]
    return (float(np.percentile(v, 95, method="linear")) if len(v) else np.nan), int(len(v))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ex = json.load(open(LOG / "examples.json"))
    dev = L.dev_window("v4")
    pair = K._load_pair_any(dev, "DENSITY")
    truth = K._load_truth_any(dev, "DENSITY").set_index("treeID")
    cr = pair["crowns"].set_index("treeID")
    cx = {int(t): g.centroid.x for t, g in cr.geometry.items()}
    ids = pair["crowns"]["treeID"].to_numpy()
    s1 = crown_p95(pair["epoch1"], ids); s2 = crown_p95(pair["epoch2"], ids)

    def check_counts(c):
        ok = (int(s1.at[c, "n"]) == int(truth.at[c, "n_returns_epoch1"]) and int(s2.at[c, "n"]) == int(truth.at[c, "n_returns_epoch2"]))
        if not ok:
            raise SystemExit(f"crown {c}: counts differ from key_v4 truth")

    # ---------------- P1
    c = ex["P1"]; check_counts(c)
    fig, axs = plt.subplots(1, 2, figsize=(14, 6.5), sharex=True, sharey=True)
    ymax = 0
    for ax, ep, col, lab in ((axs[0], "epoch1", E1, "epoch1 (sparse)"), (axs[1], "epoch2", E2, "epoch2 (dense)")):
        x, y, h, _ = crown_pts(pair[ep], c)
        P, n = p95(h)
        ax.scatter(x - cx[c], h, s=14 if ep == "epoch1" else 5, color=col, alpha=0.9 if ep == "epoch1" else 0.6, lw=0)
        ax.axhline(P, color=INK, lw=2.2); ax.axhline(1.3, color=INK2, lw=1, ls=":")
        ax.text(0.98, P, f"P95 = {P:.2f} m", transform=ax.get_yaxis_transform(), ha="right", va="bottom", fontsize=15)
        ax.set_title(f"{lab}: {n} returns ≥ 1.3 m"); ax.grid(color=GRID); ax.set_axisbelow(True)
        ax.set_xlabel("easting offset from crown centre (m)")
        ymax = max(ymax, h.max())
        NUM[f"P1/{ep}/P95_m"] = round(P, 2); NUM[f"P1/{ep}/n_ge_1.3"] = n
    axs[0].set_ylabel("height above ground (m)"); axs[0].set_ylim(0, ymax * 1.08)
    axs[0].text(0.01, 1.3, "1.3 m", transform=axs[0].get_yaxis_transform(), va="bottom", fontsize=12, color=INK2)
    fig.suptitle(f"One DEV crown (treeID {c}, NONE), side view", fontsize=20, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(); save(fig, "P1_crown_side_view_r2.png")

    # ---------------- P2
    fig, axs = plt.subplots(1, 3, figsize=(18, 6.5), sharey=True)
    ymax = 0
    for ax, (N, c) in zip(axs, ex["P2"].items()):
        check_counts(c)
        x2, _, h2, _ = crown_pts(pair["epoch2"], c); x1, _, h1, _ = crown_pts(pair["epoch1"], c)
        P1_, n1 = p95(h1); P2_, n2 = p95(h2)
        ax.scatter(x2 - cx[c], h2, s=5, color=E2, alpha=0.6, lw=0, label="epoch2")
        ax.scatter(x1 - cx[c], h1, s=28, color=E1, lw=0, label="epoch1")
        ax.axhline(P2_, color=E2, lw=2.6, ls="--"); ax.axhline(P1_, color=E1, lw=2.2)
        hi_is_2 = P2_ >= P1_
        box = dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5)
        ax.text(0.98, P2_, f"epoch2 P95 {P2_:.2f} m", transform=ax.get_yaxis_transform(), ha="right",
                va="bottom" if hi_is_2 else "top", fontsize=14, color="#2a6db5", bbox=box)
        ax.text(0.02, P1_, f"epoch1 P95 {P1_:.2f} m", transform=ax.get_yaxis_transform(), ha="left",
                va="top" if hi_is_2 else "bottom", fontsize=14, color=E1, bbox=box)
        ax.set_title(f"treeID {c}\n{n1} epoch1 returns ≥ 1.3 m"); ax.grid(color=GRID); ax.set_axisbelow(True)
        ax.set_xlabel("easting offset (m)")
        ymax = max(ymax, h2.max(), h1.max())
        NUM[f"P2/{c}/epoch1_P95_m"] = round(P1_, 2); NUM[f"P2/{c}/epoch2_P95_m"] = round(P2_, 2)
        NUM[f"P2/{c}/epoch1_n_ge_1.3"] = n1; NUM[f"P2/{c}/target_N"] = int(N)
    axs[0].set_ylabel("height above ground (m)"); axs[0].set_ylim(0, ymax * 1.1)
    axs[0].legend(handles=[Line2D([], [], marker="o", ls="", color=E1, ms=7, label="epoch1 returns"),
                           Line2D([], [], marker="o", ls="", color=E2, ms=7, label="epoch2 returns"),
                           Line2D([], [], color=E1, lw=2.2, label="epoch1 P95"),
                           Line2D([], [], color=E2, lw=2.6, ls="--", label="epoch2 P95")],
                  loc="upper center", bbox_to_anchor=(1.6, -0.16), ncol=4, frameon=False)
    fig.suptitle("Three unchanged (NONE) DEV crowns: the sparse epoch1 P95 against the dense epoch2 P95",
                 fontsize=20, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(); save(fig, "P2_sparse_p95_three_crowns_r2.png")

    # ---------------- P3 (full density key files)
    c = ex["P3"]
    t4 = truth.loc[c]; tT = K._window_csv(ROOT / "key_v4T" / "truth.csv", dev)
    tT = tT[(tT.variant == "DENSITY") & (tT.crown_id == c)].iloc[0]
    umap = K.nuisance_any(dev)
    lab, tr = cp.label_grid(cp.gpd.read_file(ROOT / "benchmark_v2" / dev / "DENSITY" / "crowns.gpkg", layer="crowns"))
    dtm = str(ROOT / "benchmark_v2" / dev / "DENSITY" / "dtm.tif")
    kd = ROOT / "key_v2" / "fulldensity" / dev
    lb = laspy.read(kd / "full_before.laz"); la = laspy.read(kd / "full_after.laz")
    xb, yb = np.asarray(lb.x), np.asarray(lb.y); zs = float(lb.header.scales[2])
    tid = cp.assign(xb, yb, lab, tr); sel = np.flatnonzero(tid == c)
    hb = scale_hag(cp.normalise(xb[sel], yb[sel], np.asarray(lb.z)[sel], dtm, zs), tid[sel], umap, zs)
    ha = scale_hag(cp.normalise(xb[sel], yb[sel], np.asarray(la.z)[sel], dtm, zs), tid[sel], umap, zs)
    dele = np.isin(sel, np.load(ROOT / "key_v4T" / "full_deleted_index.npy"))
    hT = hb[~dele]
    # GROWTH +10 %: illustration only, the v2 GROWTH rule (scripts/build_benchmark_v2.py L155-163) on unscaled heights
    g = cp.normalise(xb[sel], yb[sel], np.zeros(len(sel)), dtm, zs) * -1.0       # DTM value per point
    zt = np.asarray(lb.z)[sel] - g; up = zt > 0
    H0 = float(np.percentile(np.round(zt / zs)[np.round(zt / zs) * zs >= 1.3] * zs, 95, method="linear"))
    target = 1.10 * H0; sfac = 1.10
    for _ in range(60):
        zq = np.round(np.where(up, sfac * zt, zt) / zs) * zs; v = zq[zq >= 1.3]
        Pn = float(np.percentile(v, 95, method="linear"))
        if abs(Pn - target) < 0.5 * zs:
            break
        sfac *= target / Pn
    hG = scale_hag(np.round(np.where(up, sfac * zt, zt) / zs) * zs, tid[sel], umap, zs)
    pb, _ = p95(hb); pa, _ = p95(ha); pT, _ = p95(hT); pG, _ = p95(hG)
    chk = {"original_vs_key_v4_p95_full_before": (round(pb, 6), float(t4.p95_full_before_m)),
           "scaling_vs_key_v4_p95_full_after": (round(pa, 6), float(t4.p95_full_after_m)),
           "topremoval_vs_key_v4T_p95_full_after": (round(pT, 6), float(tT.p95_full_after_m))}
    for k_, (a, b) in chk.items():
        if abs(a - b) > 1e-6:
            raise SystemExit(f"P3 check failed {k_}: {a} vs {b}")
    xo = xb[sel] - cx[c]
    panels = [("original", hb, xo, pb, f"P95 {t4.p95_full_before_m:.2f} m", CLS["NONE"]),
              ("LOSS by scaling, target −40 %", ha, xo, pa,
               f"P95 {t4.p95_full_after_m:.2f} m ({t4.true_change_pct:+.1f} %)", CLS["LOSS"]),
              ("GROWTH +10 % (illustration only)", hG, xo, pG, "P95 line: illustration", CLS["GROWTH"]),
              ("LOSS by top removal (v4T), target −40 %", hT, xo[~dele], pT,
               f"P95 {tT.p95_full_after_m:.2f} m ({tT.true_change_pct:+.1f} %)", CLS["LOSS"])]
    fig, axs = plt.subplots(1, 4, figsize=(22, 7), sharex=True, sharey=True)
    for ax, (title, h, xx, P, txt, col) in zip(axs, panels):
        ax.scatter(xx, h, s=2, color=col if col != CLS["NONE"] else "#7d7d7d", alpha=0.5, lw=0)
        ax.axhline(pb, color=INK2, lw=1.4, ls=":")
        ax.axhline(P, color=INK, lw=2.2)
        ax.text(0.98, P, txt, transform=ax.get_yaxis_transform(), ha="right", va="bottom", fontsize=14)
        ax.set_title(title, fontsize=16); ax.grid(color=GRID); ax.set_axisbelow(True)
        ax.set_xlabel("easting offset (m)")
    axs[0].set_ylabel("height above ground (m), full density"); axs[0].set_ylim(0, max(hb.max(), hG.max()) * 1.08)
    axs[2].text(0.02, 0.02, "v2 GROWTH rule applied to this crown\nfor the figure; it is a LOSS crown\nin the benchmark",
                transform=axs[2].transAxes, fontsize=12, color=INK2, va="bottom")
    fig.suptitle(f"How change is planted: one DEV crown (treeID {c}), full density; dotted line = original P95",
                 fontsize=20, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(); save(fig, "P3_planted_change_four_ways_r2.png")
    NUM.update({"P3/treeID": c, "P3/original_P95_m": round(float(t4.p95_full_before_m), 2),
                "P3/scaling_P95_m": round(float(t4.p95_full_after_m), 2), "P3/scaling_change_pct": round(float(t4.true_change_pct), 1),
                "P3/topremoval_P95_m": round(float(tT.p95_full_after_m), 2), "P3/topremoval_change_pct": round(float(tT.true_change_pct), 1),
                "P3/growth_illustration_P95_m_not_shown": round(pG, 3), "P3/checks": chk,
                "P3/points_full_density": int(len(sel)), "P3/points_deleted_v4T": int(dele.sum())})
    del lb, la, xb, yb, tid

    # ---------------- P4 (concept, v4 DENSITY pair, crown = P3 crown)
    c = ex["P4"]; check_counts(c)
    from scipy.spatial import cKDTree
    Kn = 5
    e1, e2 = pair["epoch1"], pair["epoch2"]
    m2 = e2["return_number"] == 1
    m1 = (e1["crown_id"] == c) & (e1["hag"] >= 1.3) & (e1["return_number"] == 1)
    treek = cKDTree(np.c_[e2["x"][m2], e2["y"][m2]])
    _, nb = treek.query(np.c_[e1["x"][m1], e1["y"][m1]], k=Kn)
    X2, H2 = e2["x"][m2], e2["hag"][m2]
    x1, h1 = e1["x"][m1], e1["hag"][m1]
    # read-only check against the PRIMARY's own function
    sys.path.insert(0, str(ROOT / "final" / "primary_imports"))
    import common as PC
    ref = PC.pooled_neighbor_ratios(pair, K=Kn, first_only=True)[c]
    mine = (np.log(H2[nb]) - np.log(h1)[:, None]).ravel()
    if not np.array_equal(np.sort(ref), np.sort(mine)):
        raise SystemExit("P4 neighbour check against common.pooled_neighbor_ratios failed")
    xA, _, hA, _ = crown_pts(e1, c); xB, _, hB, _ = crown_pts(e2, c)
    PA, nA = p95(hA); PB, nB = p95(hB)
    fig, axs = plt.subplots(1, 2, figsize=(18, 7.5), sharey=True)
    ax = axs[0]
    ax.scatter(xB - cx[c], hB, s=6, color=E2, alpha=0.6, lw=0); ax.scatter(xA - cx[c], hA, s=30, color=E1, lw=0)
    ax.axhline(PA, color=E1, lw=2.2); ax.axhline(PB, color="#2a6db5", lw=2.6, ls="--")
    ax.annotate("", xy=(0.9, PB), xytext=(0.9, PA), xycoords=("axes fraction", "data"),
                arrowprops=dict(arrowstyle="->", lw=2.2, color=CLS["LOSS"]))
    ax.text(0.88, (PA + PB) / 2, f"difference\n{PB - PA:+.2f} m\n({100 * (PB - PA) / PA:+.1f} %)", transform=ax.get_yaxis_transform(),
            ha="right", va="center", fontsize=15, color=CLS["LOSS"], fontweight="bold")
    box = dict(facecolor="white", edgecolor="none", alpha=0.9, pad=1.5)
    ax.text(0.02, PA, f"epoch1 P95 {PA:.2f} m", transform=ax.get_yaxis_transform(), va="bottom", fontsize=14, bbox=box, zorder=5)
    ax.text(0.02, PB, f"epoch2 P95 {PB:.2f} m", transform=ax.get_yaxis_transform(), va="top", fontsize=14,
            color="#2a6db5", bbox=box, zorder=5)
    ax.set_title("Crown summary (B2):\ncompare two P95 lines"); ax.set_xlabel("easting offset (m)")
    ax.set_ylabel("height above ground (m)"); ax.grid(color=GRID); ax.set_axisbelow(True)
    ax = axs[1]
    for i in range(len(x1)):
        for j in nb[i]:
            ax.plot([x1[i] - cx[c], X2[j] - cx[c]], [h1[i], H2[j]], color=CLS["LOSS"], lw=0.7, alpha=0.45, zorder=1)
    ax.scatter(X2[np.unique(nb)] - cx[c], H2[np.unique(nb)], s=18, color=E2, edgecolor="#2a6db5", lw=0.5, zorder=2)
    ax.scatter(x1 - cx[c], h1, s=36, color=E1, lw=0, zorder=3)
    ax.set_title(f"Matched locations (PRIMARY):\neach epoch1 return → its {Kn} nearest epoch2 returns")
    ax.set_xlabel("easting offset (m)"); ax.grid(color=GRID); ax.set_axisbelow(True)
    ax.text(0.02, 0.02, f"{len(x1)} epoch1 first returns ≥ 1.3 m, {len(x1) * Kn} pairs;\nneighbours in x, y (first returns), "
            f"rule of final/primary_imports/common.py;\nK = {Kn} shown (K is chosen from 5 or 10 when the method is fitted)",
            transform=ax.transAxes, fontsize=12, color=INK2, va="bottom")
    axs[0].set_ylim(0, max(hA.max(), hB.max(), H2[np.unique(nb)].max()) * 1.08)
    fig.suptitle(f"Two ways to compare surveys: one DEV LOSS crown (treeID {c}, scaled −40 %)", fontsize=20,
                 fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(); save(fig, "P4_concept_summary_vs_matched_r2.png")
    NUM.update({"P4/treeID": c, "P4/epoch1_P95_m": round(PA, 2), "P4/epoch2_P95_m": round(PB, 2),
                "P4/difference_m": round(PB - PA, 2), "P4/difference_pct": round(100 * (PB - PA) / PA, 1),
                "P4/epoch1_first_returns_matched": int(len(x1)), "P4/K": Kn, "P4/neighbour_check_vs_common": True,
                "P4/epoch1_n_ge_1.3": nA, "P4/epoch2_n_ge_1.3": nB})

    # ---------------- P5 (3D, epoch2, centre block)
    xa, ya, xb_, yb_ = ex["P5_block"]
    m = (e2["x"] >= xa) & (e2["x"] < xb_) & (e2["y"] >= ya) & (e2["y"] < yb_)
    fig = plt.figure(figsize=(14, 10)); ax = fig.add_subplot(projection="3d")
    sc = ax.scatter(e2["x"][m] - xa, e2["y"][m] - ya, e2["hag"][m], c=e2["hag"][m], cmap="viridis", s=0.6, lw=0)
    ax.set_xlabel("x (m)", labelpad=12); ax.set_ylabel("y (m)", labelpad=12); ax.set_zlabel("height (m)", labelpad=8)
    ax.view_init(elev=28, azim=-60); ax.set_box_aspect((1, 1, 0.35))
    cb = fig.colorbar(sc, ax=ax, shrink=0.55, pad=0.08); cb.set_label("height above ground (m)")
    ax.set_title("Tree canopy in 3D: 50 m × 50 m of the DEV window (epoch2)", fontsize=20, fontweight="bold")
    save(fig, "P5_title_3d_view_r2.png")
    NUM.update({"P5/block": ex["P5_block"], "P5/points": int(m.sum())})
    p = LOG / "fig_points_r2_numbers.json"
    with open(p, "x") as f:
        json.dump(NUM, f, indent=1, default=float)


if __name__ == "__main__":
    main()
