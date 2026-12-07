# Where the sources named in this folder are in the repository

`FACTS.md`, `FACTS_addendum.md` and the `source` column of the tables T1-T9 name their sources with paths relative to
the original project folder. Most of those files are in this repository under the same or a new path; working logs
are not. This table maps each one.

| source as named | in this repository |
|---|---|
| `results/dev_final_table.csv` | same path |
| `results/locked_v4_table.csv` | same path |
| `results/robustness_v4T_table.csv` | same path |
| `results/posthoc_baselines_table.csv` | same path |
| `results/locked_v4_summary.json` | `docs/locked_run/locked_v4_summary.json` (one path scrubbed; see `docs/locked_run/README.md`) |
| `results/figs_final/stats_table.csv` | `results/paper_pack/stats_table.csv` |
| `results/figs_final/confusion_matrices.csv` | `results/paper_pack/confusion_matrices.csv` |
| `results/figs_final/STATS.md`, `RUN_RECORD_v2.md`, `FIGURES.md` | `docs/STATS.md`, `docs/RUN_RECORD_v2.md`, `docs/FIGURES.md` |
| `results/figs_final/*.png` and their `*_numbers.csv`, `*_label_sources.csv` | `results/paper_pack/figures/` (final versions only; earlier drafts are listed in `docs/FIGURES.md`) |
| `results/ROBUSTNESS_REPORT.md`, `BLOCK4A_REPORT.md`, `BLOCK4B_REPORT.md`, `BASELINE_REPORT.md`, `POSTHOC_BASELINE_REPORT.md` | `docs/reports/` |
| `BENCHMARK_REPORT.md` (project root) | `docs/reports/BENCHMARK_REPORT.md` (one sentence scrubbed) |
| `results/ideas_all_runs.csv` | `agents/ideas_all_runs.csv` |
| `final/SELECTION.md`, `SELECTION_RULE.md`, `FREEZE.md`, `FREEZE_HARNESS.md`, `ROBUSTNESS_PLAN.md`, `POSTHOC_BASELINE_PLAN.md`, `LOCKED_STARTED.txt`, `LOCKED_DONE.txt` | same paths |
| `runs/runN/BEST.md`, `SCEPTIC_REPORT.md`, `methods/`, `sceptic/*.py` | `agents/runs/runN/` |
| `logs/auditor_block4a/AUDIT.md`, `logs/auditor_block4b/AUDIT.md`, `logs/block5/auditor/AUDIT.md`, `logs/block6/auditor/AUDIT.md`, `logs/block7/AUDIT.md` | `docs/audits/AUDIT_block4a.md` to `AUDIT_block7.md` (block 6 and 7 copies scrubbed of paths and names) |
| `logs/pc_migration/PC_REPRO_REPORT.md` | `docs/reports/PC_REPRO_REPORT.md` |
| `logs/block6/timing.json` | not included (working log); its values are in `T9_method_run_times.csv` |
| `logs/block2_log.md`, `logs/block7/log.md` | not included (working logs, not staged in 07_Repo) |
| `logs/block7/gate1_checks.json`, `logs/block6/posthoc_summary.json`, `logs/build_v4T/build_v4T_summary.json` | not included (working logs) |
| `runs/runN/sceptic/results.json`, `runs/run3/sceptic/out/` | not included (run records; `out/` holds per-crown predictions) |
