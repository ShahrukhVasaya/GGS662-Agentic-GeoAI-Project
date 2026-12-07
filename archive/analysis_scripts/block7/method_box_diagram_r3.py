"""r3: copy of method_box_diagram_r2.py with a new layout only (r2 drew the LOCKED -> locked test arrow across other
boxes and the baselines arrow behind the researcher box, and three labels overflowed). Same labels, kinds and evidence.
Writes M1_method_box_diagram_v2.png and logs/block7/M1_label_sources_v2.csv (r2's files are kept).
r2: copy of method_box_diagram.py; run 1 stopped because the STATS.md evidence quote had a capital P. Only that quote changed.
Block 7 B1/B2: results/figs_final/M1_method_box_diagram.png (methodology box diagram).
Every label is a short fact found in ROOT/final/ or ROOT/results/. Each box below carries (file, evidence) and the
script refuses to draw unless the evidence text occurs in that file. Facts that are not in final/ or results/ are
written "not recorded in final/ or results/" (the flight year; the survey densities are left out for the same reason).
Box kinds: DATA, CODE (fixed code), AGENT (researcher / sceptic agents), HUMAN. Neutral colours only (orange and
blue are reserved for LOSS and GROWTH). Writes logs/block7/M1_label_sources.csv.
Run: harness\\run_py.bat -B logs\\block7\\method_box_diagram.py"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "figs_final" / "M1_method_box_diagram_v2.png"
SRC = ROOT / "logs" / "block7" / "M1_label_sources_v2.csv"
# r3 layout (row, col); every arrow is horizontal or vertical except the two from "plant" (down to empty space)
LAYOUT = {"flight": (0, 0), "split": (0, 1), "plant": (0, 2), "dev": (1, 1), "base": (1, 2), "locked": (1, 4),
          "research": (2, 1), "harness": (2, 2), "sceptic": (2, 3), "rule": (3, 3), "freeze": (3, 2), "robust": (3, 1),
          "go": (4, 1), "test": (4, 4), "stats": (5, 4)}
WRAP = {"split": "Two surveys:\nepoch1 (unedited)\nand epoch2", "plant": "Planted change\nin epoch2:\nNONE / LOSS / GROWTH\n(benchmark v4)",
        "locked": "LOCKED window\nW327600_7280500\n(not opened until\ngo-ahead)"}

# key: (row, col, kind, label, file, evidence)
BOXES = {
    "flight": (0, 0, "DATA", "Full-density point cloud\n(flight year: not recorded\nin final/ or results/)",
               "results/BASELINE_REPORT.md", "full-density P95"),
    "split": (0, 1, "CODE", "Two surveys:\nepoch1 (unedited) and epoch2", "results/BASELINE_REPORT.md", "since epoch1 is unedited"),
    "plant": (0, 2, "CODE", "Planted change in epoch2:\nNONE / LOSS / GROWTH\n(benchmark v4)",
              "results/BASELINE_REPORT.md", "fingerprint of the planted edit in epoch2"),
    "dev": (1, 1, "DATA", "DEV window\nW328100_7280750", "results/BLOCK4A_REPORT.md", "DEV only (window W328100_7280750)"),
    "locked": (1, 3, "DATA", "LOCKED window\nW327600_7280500\n(not opened until go-ahead)",
               "results/locked_v4_summary.json", "\"locked_window\": \"W327600_7280500\""),
    "base": (2, 0, "CODE", "Baselines\nB0-B4, B2+", "results/BLOCK4A_REPORT.md", "| B2+ | 0.8899"),
    "research": (2, 1, "AGENT", "Researcher agents:\n3 runs, 8 ideas each", "results/BLOCK4A_REPORT.md", "24 rows, 8 per run"),
    "harness": (2, 2, "CODE", "Harness scores on DEV\n(4-fold CV by dev_fold)", "results/BLOCK4A_REPORT.md", "4-fold CV by dev_fold"),
    "sceptic": (2, 3, "AGENT", "Sceptic agents\ncheck each run winner", "final/SELECTION.md", "sceptic verdict"),
    "rule": (3, 3, "HUMAN", "Selection rule\n+ Amendment 1", "results/BLOCK4A_REPORT.md", "The rule text was the human's, verbatim."),
    "freeze": (3, 2, "CODE", "Freeze with\nSHA-256 hashes", "final/FREEZE.md", "## Files and SHA-256"),
    "robust": (3, 1, "CODE", "Robustness check v4T\n(plan written first)", "final/ROBUSTNESS_PLAN.md", "Written:"),
    "go": (3, 0, "HUMAN", "Human go-ahead\n(HUMAN_GO.txt)", "final/run_locked_once_v2.py", "only after a human has created final/HUMAN_GO.txt"),
    "test": (4, 0, "CODE", "Locked test,\nrun once", "final/run_locked_once_v2.py", "Score the LOCKED window ONCE"),
    "stats": (4, 1, "CODE", "Statistics: paired spatial\nblock bootstrap", "results/figs_final/STATS.md", "paired spatial block bootstrap"),
}
ARROWS = [("flight", "split"), ("split", "plant"), ("plant", "dev"), ("plant", "locked"), ("dev", "base"), ("dev", "research"),
          ("base", "harness"), ("research", "harness"), ("harness", "sceptic"), ("sceptic", "rule"), ("rule", "freeze"),
          ("freeze", "robust"), ("robust", "go"), ("go", "test"), ("locked", "test"), ("test", "stats")]
for _k, (_r, _c) in LAYOUT.items():
    _b = BOXES[_k]
    BOXES[_k] = (_r, _c, _b[2], WRAP.get(_k, _b[3]), _b[4], _b[5])
STYLE = {"DATA": dict(fc="#f2f2f2", ec="#666666", ls="-", lw=1.5, tc="#191919"),
         "CODE": dict(fc="#ffffff", ec="#191919", ls="-", lw=2.0, tc="#191919"),
         "AGENT": dict(fc="#d9d9d9", ec="#191919", ls="--", lw=2.4, tc="#191919"),
         "HUMAN": dict(fc="#3a3a3a", ec="#191919", ls="-", lw=2.0, tc="#ffffff")}
W, H, DX, DY = 3.6, 1.75, 4.3, 2.55


def main():
    if OUT.exists() or SRC.exists():
        raise SystemExit("exists")
    rows = []
    for k, (r, c, kind, lab, f, ev) in BOXES.items():
        txt = (ROOT / f).read_text(encoding="utf-8")
        if ev not in txt:
            raise SystemExit(f"evidence for '{k}' not found in {f}: {ev!r}")
        rows.append(dict(box=k, kind=kind, label=lab.replace("\n", " "), source_file=f, evidence=ev))
    with open(SRC, "x", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    fig, ax = plt.subplots(figsize=(21, 16))
    pos = {k: (c * DX, -r * DY) for k, (r, c, *_rest) in BOXES.items()}
    for k, (r, c, kind, lab, f, ev) in BOXES.items():
        x, y = pos[k]; s = STYLE[kind]
        ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H, boxstyle="round,pad=0.05,rounding_size=0.15",
                                    fc=s["fc"], ec=s["ec"], ls=s["ls"], lw=s["lw"], zorder=2))
        ax.text(x, y, lab, ha="center", va="center", fontsize=13, color=s["tc"], zorder=3)
        ax.text(x - W / 2 + 0.08, y + H / 2 - 0.08, kind, ha="left", va="top", fontsize=9, fontweight="bold",
                color=s["tc"], zorder=3)
    for a, b in ARROWS:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        if abs(y1 - y2) < 1e-9:
            p1 = (x1 + (W / 2 if x2 > x1 else -W / 2), y1); p2 = (x2 - (W / 2 if x2 > x1 else -W / 2), y2)
        elif abs(x1 - x2) < 1e-9:
            p1 = (x1, y1 - H / 2); p2 = (x2, y2 + H / 2)
        else:
            p1 = (x1, y1 - H / 2); p2 = (x2, y2 + H / 2)
        ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#191919",
                                                         mutation_scale=18, shrinkA=2, shrinkB=2), zorder=1)
    ax.legend(handles=[Patch(fc=STYLE[k]["fc"], ec=STYLE[k]["ec"], ls=STYLE[k]["ls"], lw=STYLE[k]["lw"], label=l)
                       for k, l in (("DATA", "data"), ("CODE", "fixed code"), ("AGENT", "agent step"), ("HUMAN", "human step"))],
              loc="lower right", fontsize=14, frameon=False, ncol=4, bbox_to_anchor=(1.0, -0.02))
    ax.set_xlim(-W, 4 * DX + W); ax.set_ylim(-5 * DY - H, H); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Method overview (every label is a fact from final/ or results/; sources in logs/block7/M1_label_sources.csv)",
                 loc="left", fontsize=15, fontweight="bold")
    fig.savefig(OUT, dpi=300, bbox_inches="tight"); plt.close(fig)
    print("written", OUT.name)


if __name__ == "__main__":
    main()
