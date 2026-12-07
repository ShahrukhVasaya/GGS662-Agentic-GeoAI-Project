"""Block 7 C11: results/paper_pack/FACTS.md. A numbered list of single facts (value + source file), grouped. No prose,
no interpretation. Groups 1-8 come from logs/block7/facts_generated.json (written by build_paper_pack.py from the
named files). Group 9 (limits and rule breaks, all blocks) is listed here; every item cites a file and a quote, and the
script refuses to write unless each quote occurs in that file.
Run: harness\\run_py.bat -B logs\\block7\\build_facts.py"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "paper_pack" / "FACTS.md"
GROUPS = ["data and benchmark", "methods", "DEV", "LOCKED", "robustness", "post hoc baselines", "statistics", "agent runs",
          "limits and rule breaks"]

LIMITS = [  # (fact, source file, quote that must occur in the source)
    ("one LOCKED window (W327600_7280500) and one DEV window (W328100_7280750)", "results/locked_v4_summary.json", "\"locked_window\": \"W327600_7280500\""),
    ("bootstrap intervals rest on 19 to 33 spatial blocks per case", "results/figs_final/stats_table.csv", "n_blocks"),
    ("LOCKED DENSITY_LINE: 741 of 1594 crowns have no epoch1 return >= 1.3 m (uncovered)", "results/paper_pack/T1_benchmark.csv", "uncovered crowns,741"),
    ("v4T: 44 below-floor LOSS crowns are set to -100 %, not to the nearest reachable change", "results/BLOCK4B_REPORT.md", "v4T's 44 below-floor LOSS crowns are set to -100 %"),
    ("B2F+ and B5+ were added after the LOCKED result was known; DEV only; exploratory", "final/POSTHOC_BASELINE_PLAN.md", "AFTER the LOCKED result was known"),
    ("the fitted K (5 or 10) of PRIMARY is not saved in any result file", "results/figs_final/FIGURES.md", "The fitted K (5 or 10) is not saved in any result file"),
    ("method run times are from one run each", "logs/block6/timing.json", "\"runs\""),
    ("agent-run cost in USD: not recorded", "results/figs_final/RUN_RECORD_v2.md", "Cost in USD: not recorded"),
]
SLIPS = [  # every logged slip, all blocks: (fact, source file, quote)
    ("Block 2 era: baseline scoring ran from run_baselines.py, not baselines.py (logged deviation from the brief)", "logs/block2_log.md", "Deviation from the brief.** Baseline *scoring* runs from `run_baselines.py`"),
    ("Block 2b: build_v2 run 1 failed (key_v2/ did not exist); log and partial seeds file kept", "logs/block2_log.md", "**Run 1 failed.** `key_v2/` did not exist"),
    ("Block 2 era: two figure runs crashed in numpy BLAS (Windows 0xc06d007f); logs kept", "logs/block2_log.md", "**Two failed runs.** Runs 1–2 crashed with Windows 0xc06d007f"),
    ("Block 2 era: a report sentence contradicted by the truth table was corrected after the first render", "logs/block2_log.md", "**Correction after the first render.**"),
    ("Block 2 era: flag_lt10_returns_epoch1 recomputed with the n_returns columns (small deviation from 'only the n_returns columns')", "logs/block2_log.md", "This is a small deviation from \"only the n_returns columns\""),
    ("Block 4a: SELECTION.md first write was an unquoted heredoc that left blanks; rewritten", "logs/block2_log.md", "## Deviation: SELECTION.md first write"),
    ("Block 4a 14:39: the same heredoc executed five archived files under runs/ as shell commands; all failed, none written to", "logs/block2_log.md", "## Shell slip of 14:39 that executed five archived files"),
    ("Block 4a: both candidates' code was read before the original selection rule was written (disclosed)", "results/BLOCK4A_REPORT.md", "**Code read early.**"),
    ("Block 4b 17:49:48: `ls benchmark_v2/*` listed the LOCKED window folder and its subfolder names; no file opened (found by the auditor)", "logs/block2_log.md", "17:49:48 my first listing command included `ls benchmark_v2/*`"),
    ("Block 4b 18:09:52: a bare `python3 --version` ran outside run_py.bat (found by the auditor)", "logs/block2_log.md", "18:09:52 `python3 --version` ran a bare interpreter outside run_py.bat"),
    ("Block 4b 18:27: a stray `python -` (bare interpreter) in a shell command; no code ran; killed", "logs/block2_log.md", "contained a stray \"python -\" (a bare"),
    ("Block 4b: DEV test run 2 exited 1 from a bug in the test's own pass/fail bookkeeping; corrected copy run 3 passed", "logs/block2_log.md", "failed run (logs/block4b/test_v2_run2_full*)."),
    ("Block 5: two log lines carried hand-typed wrong times; a correction was appended", "logs/block2_log.md", "the two previous lines carry times I typed by hand"),
    ("Block 5: a shell command contained a stray bare `python3`; the permission system denied it before it ran", "logs/block2_log.md", "contained a stray bare \"python3\" again"),
    ("Block 5: a `find` pruned benchmark* but not key_v2/key_v3, so it read file times there; no file content opened", "logs/block5/auditor/AUDIT.md", "Minor: key_v2/key_v3 were not pruned"),
    ("Block 6: an unpruned `find .. -maxdepth 3` listed folder names under benchmark*/key_v2, including the LOCKED window's; no file opened", "logs/block6/auditor/AUDIT.md", "one unpruned `find -maxdepth 3` listed folder names"),
    ("Block 6: two log lines carry the time the line was appended, not the file time", "logs/block2_log.md", "carries the\n  time the log line was appended"),
    ("Block 7: method_box_diagram.py run 1 stopped on an evidence quote with the wrong letter case; nothing written; r2 used", "logs/block7/log.md", "method_box_diagram.py run 1 FAILED"),
]


def main():
    if OUT.exists():
        raise SystemExit("exists")
    gen = json.load(open(ROOT / "logs" / "block7" / "facts_generated.json"))
    for fact, src, q in LIMITS + SLIPS:
        if q not in (ROOT / src).read_text(encoding="utf-8"):
            raise SystemExit(f"quote not found in {src}: {q!r}")
    items = {g: [] for g in GROUPS}
    for g, fact, src in gen:
        items[g].append((fact, src))
    items["limits and rule breaks"] = [(f, s) for f, s, _ in LIMITS] + [(f, s) for f, s, _ in SLIPS]
    out = ["# FACTS (Block 7 paper pack)", "",
           "Single facts only: value and source file. No interpretation. Generated by logs/block7/build_paper_pack.py "
           "(groups 1-8) and logs/block7/build_facts.py (group 9). The student writes the paper.", ""]
    n = 0
    for gi, g in enumerate(GROUPS, 1):
        out.append(f"## {gi}. {g}"); out.append("")
        for fact, src in items[g]:
            n += 1
            out.append(f"{n}. {fact}. Source: `{src}`")
        out.append("")
    with open(OUT, "x", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"written FACTS.md, {n} facts")


if __name__ == "__main__":
    main()
