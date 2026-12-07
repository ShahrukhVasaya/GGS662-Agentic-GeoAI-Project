# Archive

**Everything in this folder is kept for provenance only and does not run from the repository.** Each file expects
its original folder (shown below) inside the original project layout, and some read data that are not published.
No frozen or active file imports anything here. All files are byte-identical copies of the project files
(07_Repo/STAGING_REPORT.md lists their SHA-256).

Two kinds of file are kept:
- superseded script versions, which produced no reported number in their current form;
- the analysis scripts that wrote the published statistics, tables and figures, kept so each one can be traced to
  the code that made it.

## Superseded versions

| file here | original location | superseded by | why kept |
|---|---|---|---|
| `scripts/build_benchmark.py` | `scripts/` | `scripts/build_benchmark_v2.py` | version 1 benchmark build (LOSS by deleting returns above a cut height). Version 2 changed the LOSS edit to height scaling; the reported results use version 2, then the v3 and v4 truth builders. |
| `scripts/gates.py` | `scripts/` | `harness/gates_v2.py`, `harness/gates_v4.py` | gates G1-G6 of the version 1 build (reads `config.ini`). |
| `scripts/hash_inputs.py` | `scripts/` | `scripts/hash_sources_v2.py` | source-input hashes for the version 1 config. |
| `scripts/load_test.py` | `scripts/` | `harness/loader.py` | gate G6 of the version 1 build: a fresh process loads one pair through `config.ini`. |
| `harness/locked_lib.py` | `harness/` | `harness/locked_lib_v2.py` (frozen) | locked-test library of the first locked script, before the harness freeze of Block 4b. |
| `harness/test_locked_logic_dev.py` | `harness/` | `harness/test_locked_logic_v2_dev_r2.py` | DEV-only test of the first locked library. |
| `harness/test_locked_logic_v2_dev.py` | `harness/` | `harness/test_locked_logic_v2_dev_r2.py` | run 2 of this test exited 1 from a bug in the test's own pass/fail bookkeeping; the corrected copy `_r2` passed (results/paper_pack/FACTS.md, fact 101). |
| `final/run_locked_once.py` | `final/` | `final/run_locked_once_v2.py` (frozen) | first locked-run script, replaced by version 2 in Block 4b. The two share their marker files, so both refuse once either has run. When version 2 ran, neither `LOCKED_STARTED.txt` nor `LOCKED_DONE.txt` existed (its checks 2 and 3), so version 1 had not started a locked run. |

## Analysis scripts (provenance)

`analysis_scripts/block5/`, `block6/`, `block7/` hold the scripts that wrote the statistics, figures, run record and
paper pack. They ran from the project's working-log folders (`logs/block5/` and so on) and locate the project root as
two folders up, so they do not run from here. Several read per-crown prediction files or locked crown outlines that
are not published (for example `block5/stats.py` reads `results/locked_v4_predictions.csv` and the locked window's
`crowns.gpkg`). They are kept so that each published table and figure can be traced to the code that made it.
The runnable route from published files to the evidence table is `reproduce/06_make_tables_figures.py`.

| script | wrote |
|---|---|
| `block5/stats.py` | `docs/STATS.md`, `results/paper_pack/stats_table.csv`, `confusion_matrices.csv` |
| `block5/run_record.py`, `block6/run_record_v2.py` | the run record (`docs/RUN_RECORD_v2.md` is version 2) |
| `block5/fig_*.py`, `block5/select_examples.py`, `block6/fig_fixes.py`, `block7/fig_*.py`, `block7/figs_block7.py`, `block7/method_box_diagram_r3.py` | figures in `results/paper_pack/figures/` (see `docs/FIGURES.md`) |
| `block6/posthoc_report.py` | `docs/reports/POSTHOC_BASELINE_REPORT.md` |
| `block7/build_paper_pack.py`, `block7/build_facts.py` | `results/paper_pack/T1`-`T9` and `FACTS.md` |
| `block7/gate1_checks.py`, `block5/check_numbers.py` | number checks recorded in the working logs |

Figures added in Block 8 (the `_v3`, `_v4_r2` and `RQ*_panel` files) were made by scripts in the project's
`logs/block8/` (docs/FIGURES.md names `logs/block8/figs_block8_r2.py`). Those scripts were not staged in 07_Repo and
are not included here. Each of those figures has a `*_numbers.csv` or `*_label_sources.csv` file beside it that lists
every number drawn and its source.
