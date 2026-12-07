"""Block 7 (colour rule A5): L2_dev_vs_locked_v2.png, a copy of L2_dev_vs_locked.png with neutral series colours (the
original drew the LOCKED bars in the GROWTH blue). Same sources and numbers: results/dev_final_table.csv (DEV, DENSITY,
all, primary_cv_mean) and results/locked_v4_table.csv (LOCKED, DENSITY, all, primary).
Run: harness\\run_py.bat -B logs\\block7\\fig_l2_v2.py"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"; OUT = RES / "figs_final" / "L2_dev_vs_locked_v2.png"
P, S = "method_frozen (PRIMARY)", "method_secondary_frozen (SECONDARY)"
plt.rcParams.update({"font.size": 16, "axes.titlesize": 18, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False})


def one(df, **kw):
    s = df
    for k, v in kw.items():
        s = s[s[k] == v]
    assert len(s) == 1, kw
    return float(s.iloc[0]["value"])


def main():
    if OUT.exists():
        raise SystemExit("exists")
    dev = pd.read_csv(RES / "dev_final_table.csv"); lt = pd.read_csv(RES / "locked_v4_table.csv")
    ms = [("B2+", "B2+\n(tuned baseline)"), (P, "PRIMARY\n(agent method 1)"), (S, "SECONDARY\n(agent method 2)")]
    a = [one(dev, method=m, variant="DENSITY", subset="all", metric="primary_cv_mean") for m, _ in ms]
    b = [one(lt, method=m, variant="DENSITY", subset="all", metric="primary") for m, _ in ms]
    fig, ax = plt.subplots(figsize=(12, 7.5)); x = np.arange(3); w = 0.38
    ax.bar(x - w / 2, a, w, color="#d0d0d0", edgecolor="#191919", linewidth=0.8, label="DEV (4-fold CV)")
    ax.bar(x + w / 2, b, w, color="#4d4d4d", edgecolor="#191919", linewidth=0.8, hatch="//", label="LOCKED (fit on all DEV, scored once)")
    for xi, v in zip(x - w / 2, a):
        ax.text(xi, v + 0.003, f"{v:.3f}", ha="center", va="bottom", fontsize=15)
    for xi, v in zip(x + w / 2, b):
        ax.text(xi, v + 0.003, f"{v:.3f}", ha="center", va="bottom", fontsize=15)
    ax.set_xticks(x); ax.set_xticklabels([l for _, l in ms], fontsize=15)
    ax.set_ylim(0.8, 1.0); ax.set_ylabel("primary score, DENSITY, all crowns")
    ax.grid(axis="y", color="#e7e7e7"); ax.set_axisbelow(True); ax.legend(loc="upper left", frameon=False)
    ax.set_title("DEV against LOCKED (y axis starts at 0.8)", loc="left")
    fig.savefig(OUT, dpi=300, bbox_inches="tight"); plt.close(fig)
    with open(Path(__file__).resolve().parent / "fig_l2_v2_numbers.json", "x") as f:
        json.dump({"DEV": dict(zip(["B2+", "PRIMARY", "SECONDARY"], a)), "LOCKED": dict(zip(["B2+", "PRIMARY", "SECONDARY"], b))}, f, indent=1)
    print("written", OUT.name)


if __name__ == "__main__":
    main()
