"""Block 5 statistics S1-S3, from saved predictions only (no fitting, no scoring of any method).
Inputs:
  results/locked_v4_predictions.csv       (LOCKED; columns treeID, variant, method, predicted_class, true_class, covered)
  results/oof_predictions_dev_final.csv   (DEV v4, 4-fold CV out-of-fold; subset "all")
  results/robustness_v4T_predictions.csv  (v4T; test "transfer" = Test 1, subset "all")
  crown outlines for block centroids: benchmark_v2/<LOCKED>/DENSITY/crowns.gpkg and benchmark_v2/<DEV>/DENSITY/crowns.gpkg
  (layer "crowns"); window ids from results/locked_v4_summary.json.
S1  3x3 confusion matrices for B2+, PRIMARY, SECONDARY: LOCKED DENSITY all/covered, LOCKED DENSITY_LINE all/covered,
    DEV DENSITY, v4T Test 1 DENSITY.
S2  Paired spatial block bootstrap of (PRIMARY - B2+) and (SECONDARY - B2+) on the primary score (mean of the three
    class recalls, pooled over the crowns of the resample). Blocks: 50 m x 50 m cells of the EPSG:32736 grid,
    block = (floor(cx / 50), floor(cy / 50)) of the crown outline centroid. Each resample draws as many blocks as there
    are, with replacement; all methods use the same draw (paired). 2000 resamples, numpy default_rng(SEED).
    Interval: 2.5 and 97.5 percentiles. Cases: LOCKED DENSITY all crowns; LOCKED DENSITY_LINE covered crowns;
    v4T Test 1 DENSITY all crowns.
Outputs (exclusive create): results/figs_final/STATS.md, stats_table.csv, confusion_matrices.csv,
S3_differences_intervals.png; logs/block5/stats_bootstrap_draws.npz.
Run: harness\\run_py.bat -B logs\\block5\\stats.py"""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"; OUT = RES / "figs_final"; LOG = ROOT / "logs" / "block5"
SEED = 20261203; NBOOT = 2000; BLOCK = 50.0
CLASSES = ("NONE", "LOSS", "GROWTH")
P, S = "method_frozen (PRIMARY)", "method_secondary_frozen (SECONDARY)"
SHORT = {P: "PRIMARY", S: "SECONDARY", "B2+": "B2+"}
M3 = ["B2+", P, S]


def xcreate(path, mode="w"):
    if Path(path).exists():
        raise SystemExit(f"{path} exists")
    return open(path, "x" + ("b" if "b" in mode else ""), **({} if "b" in mode else {"encoding": "utf-8", "newline": ""}))


def centroids(window):
    g = gpd.read_file(ROOT / "benchmark_v2" / window / "DENSITY" / "crowns.gpkg", layer="crowns")
    c = g.geometry.centroid
    return pd.DataFrame({"treeID": g["treeID"].astype(int), "cx": c.x.to_numpy(), "cy": c.y.to_numpy()})


def cases():
    summ = json.load(open(RES / "locked_v4_summary.json"))
    lw, dw = summ["locked_window"], summ["dev_window"]
    lp = pd.read_csv(RES / "locked_v4_predictions.csv").rename(columns={"predicted_class": "pred"})
    dv = pd.read_csv(RES / "oof_predictions_dev_final.csv")
    rb = pd.read_csv(RES / "robustness_v4T_predictions.csv")
    out = {}
    for v in ("DENSITY", "DENSITY_LINE"):
        d = lp[lp.variant == v]
        out[f"LOCKED {v} all"] = (d, lw)
        out[f"LOCKED {v} covered"] = (d[d.covered.astype(bool)], lw)
    out["DEV DENSITY (v4, 4-fold CV)"] = (dv[(dv.variant == "DENSITY") & (dv.subset == "all")], dw)
    out["v4T Test 1 DENSITY"] = (rb[(rb.variant == "DENSITY") & (rb.test == "transfer") & (rb.subset == "all")], dw)
    return out, lw, dw


def primary(true, pred):
    return float(np.mean([np.mean(pred[true == c] == c) for c in CLASSES]))


def main():
    for f in ("STATS.md", "stats_table.csv", "confusion_matrices.csv", "S3_differences_intervals.png"):
        if (OUT / f).exists():
            raise SystemExit(f"{f} exists")
    T0 = time.strftime("%Y-%m-%d %H:%M:%S %z")
    cs, lw, dw = cases()
    cents = {lw: centroids(lw), dw: centroids(dw)}
    # ---------------- S1
    cm_rows, cm_text = [], []
    for name, (d, w) in cs.items():
        for m in M3:
            s = d[d.method == m]
            if s.treeID.duplicated().any():
                raise SystemExit(f"{name} {m}: duplicate crowns")
            cm = pd.crosstab(pd.Categorical(s.true_class, CLASSES), pd.Categorical(s.pred, CLASSES), dropna=False)
            for t in CLASSES:
                for p in CLASSES:
                    cm_rows.append(dict(case=name, method=SHORT[m], true_class=t, predicted_class=p, n=int(cm.loc[t, p])))
            rec = {c: cm.loc[c, c] / cm.loc[c].sum() for c in CLASSES}
            cm_text.append(f"\n**{name}, {SHORT[m]}** (n = {len(s)}; recalls NONE {rec['NONE']:.4f}, LOSS {rec['LOSS']:.4f}, "
                           f"GROWTH {rec['GROWTH']:.4f}; primary {np.mean(list(rec.values())):.4f})\n\n"
                           "| true \\ predicted | NONE | LOSS | GROWTH |\n|---|---|---|---|\n" +
                           "\n".join(f"| {t} | " + " | ".join(str(int(cm.loc[t, p])) for p in CLASSES) + " |" for t in CLASSES))
    cmdf = pd.DataFrame(cm_rows)
    with xcreate(OUT / "confusion_matrices.csv") as f:
        cmdf.to_csv(f, index=False)
    # ---------------- S2
    rng = np.random.default_rng(SEED)
    boot_cases = ["LOCKED DENSITY all", "LOCKED DENSITY_LINE covered", "v4T Test 1 DENSITY"]
    rows, draws = [], {}
    for name in boot_cases:
        d, w = cs[name]
        wide = d.pivot(index="treeID", columns="method", values="pred")[M3]
        truth = d[d.method == "B2+"].set_index("treeID")["true_class"].reindex(wide.index)
        ct = cents[w].set_index("treeID").reindex(wide.index)
        if ct.cx.isna().any():
            raise SystemExit(f"{name}: crowns without outline")
        bx = np.floor(ct.cx.to_numpy() / BLOCK).astype(int); by = np.floor(ct.cy.to_numpy() / BLOCK).astype(int)
        blk, bidx = np.unique(np.c_[bx, by], axis=0, return_inverse=True); bidx = bidx.ravel(); nb = len(blk)
        tv = truth.to_numpy()
        # per block: n per class, hits per class per method
        n = np.zeros((nb, 3)); h = {m: np.zeros((nb, 3)) for m in M3}
        for j, c in enumerate(CLASSES):
            mc = tv == c
            n[:, j] = np.bincount(bidx[mc], minlength=nb)
            for m in M3:
                h[m][:, j] = np.bincount(bidx[mc & (wide[m].to_numpy() == c)], minlength=nb)
        point = {m: primary(tv, wide[m].to_numpy()) for m in M3}
        sel = rng.integers(0, nb, size=(NBOOT, nb))
        cnt = np.zeros((NBOOT, nb)); np.add.at(cnt, (np.repeat(np.arange(NBOOT), nb), sel.ravel()), 1)
        N = cnt @ n
        nan_rows = int((N == 0).any(axis=1).sum())
        sc = {m: np.nanmean((cnt @ h[m]) / np.where(N == 0, np.nan, N), axis=1) for m in M3}
        for m in (P, S):
            diff = sc[m] - sc["B2+"]; ok = np.isfinite(diff)
            lo, hi = np.percentile(diff[ok], [2.5, 97.5])
            rows.append(dict(case=name, comparison=f"{SHORT[m]} - B2+", point_estimate=point[m] - point["B2+"],
                             ci95_low=lo, ci95_high=hi, boot_mean=float(diff[ok].mean()), boot_sd=float(diff[ok].std(ddof=1)),
                             share_resamples_le_0=float((diff[ok] <= 0).mean()), n_crowns=int(len(tv)), n_blocks=nb,
                             crowns_per_block_median=float(np.median(np.bincount(bidx))), resamples=NBOOT,
                             resamples_with_empty_class=nan_rows, seed=SEED,
                             score_method=point[m], score_B2plus=point["B2+"]))
            draws[f"{name}|{SHORT[m]}-B2+"] = diff
    st = pd.DataFrame(rows)
    with xcreate(OUT / "stats_table.csv") as f:
        st.to_csv(f, index=False)
    if (LOG / "stats_bootstrap_draws.npz").exists():
        raise SystemExit("stats_bootstrap_draws.npz exists")
    np.savez(LOG / "stats_bootstrap_draws.npz", **{k.replace(" ", "_").replace("|", "__"): v for k, v in draws.items()})
    # ---------------- S3 figure
    fig, ax = plt.subplots(figsize=(14, 7.5))
    plt.rcParams.update({"font.size": 16})
    y = np.arange(len(st))[::-1]
    col = {"PRIMARY - B2+": "#257de0", "SECONDARY - B2+": "#7fb2ec"}
    for yi, (_, r) in zip(y, st.iterrows()):
        c = col[r.comparison]
        ax.plot([r.ci95_low, r.ci95_high], [yi, yi], color=c, lw=5, solid_capstyle="butt")
        ax.plot(r.point_estimate, yi, "o", color="#191919", ms=11, zorder=3)
        ax.text(r.ci95_high + 0.004, yi, f"{r.point_estimate:+.3f}  [{r.ci95_low:+.3f}, {r.ci95_high:+.3f}]",
                va="center", fontsize=15)
    ax.axvline(0, color="#191919", lw=1.5)
    ax.set_yticks(y); ax.set_yticklabels([f"{r.case}\n{r.comparison}" for _, r in st.iterrows()], fontsize=15)
    ax.set_xlabel("difference in primary score (mean of 3 class recalls), 95 % interval", fontsize=16)
    ax.tick_params(axis="x", labelsize=14)
    ax.set_xlim(min(st.ci95_low.min(), 0) - 0.02, st.ci95_high.max() + 0.11)
    ax.grid(axis="x", color="#e7e7e7"); ax.set_axisbelow(True)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.set_title(f"Paired spatial block bootstrap (50 m blocks, {NBOOT} resamples, seed {SEED})", loc="left",
                 fontsize=18, fontweight="bold")
    p = OUT / "S3_differences_intervals.png"
    fig.savefig(p, dpi=300, bbox_inches="tight"); plt.close(fig)
    # ---------------- STATS.md
    tab = "\n".join(f"| {r.case} | {r.comparison} | {r.score_method:.4f} | {r.score_B2plus:.4f} | {r.point_estimate:+.4f} | "
                    f"[{r.ci95_low:+.4f}, {r.ci95_high:+.4f}] | {r.share_resamples_le_0:.4f} | {r.n_crowns} | {r.n_blocks} |"
                    for _, r in st.iterrows())
    doc = f"""# Block 5 statistics (S1-S3)

Written {time.strftime("%Y-%m-%d %H:%M:%S %z")} by logs/block5/stats.py (started {T0}). From saved prediction files only;
nothing was fitted or scored. Seed {SEED}, {NBOOT} resamples.

## S2. 95 % intervals for the differences (paired spatial block bootstrap)

Primary score = mean of the three class recalls, pooled over the crowns of the sample. Blocks: 50 m x 50 m cells of
the EPSG:32736 grid holding each crown's outline centroid; a resample draws as many blocks as the case has, with
replacement, and every method is scored on the same draw. Interval = 2.5 and 97.5 percentiles of the {NBOOT} differences.

| case | comparison | method | B2+ | difference | 95 % interval | share of resamples <= 0 | crowns | blocks |
|---|---|---|---|---|---|---|---|---|
{tab}

Notes:
- LOCKED: one fit on all DEV crowns, so the pooled score equals results/locked_v4_table.csv "primary".
- v4T Test 1: the headline score in ROBUSTNESS_REPORT.md is the mean of the 4 fold scores (PRIMARY 0.8173, B2+ 0.8887);
  the bootstrap uses the pooled score over all out-of-fold predictions, so the point estimate here differs slightly
  from the fold-mean difference (-0.0714).
- Resamples in which a class had no crown: {int(st.resamples_with_empty_class.max())} (recalls are then averaged over the
  classes present).
- Blocks are not independent of the sampling of crowns into dev folds; the interval reflects spatial resampling of
  crowns for fixed predictions, not refitting.

## S1. Confusion matrices (rows: true class; columns: predicted class)

Also in confusion_matrices.csv (long format).
{''.join(cm_text)}
"""
    with xcreate(OUT / "STATS.md") as f:
        f.write(doc)
    print(st.to_string(index=False))


if __name__ == "__main__":
    main()
