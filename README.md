# Can AI Agents Find a Better Comparison for Tree-Crown Height Change from Sparse and Dense LiDAR? A Controlled Benchmark

GGS 662 project code (George Mason University).
Repository: https://github.com/ShahrukhVasaya/GGS662-Agentic-GeoAI-Project

## Summary

Which way of measuring crown-height change between a sparse survey (epoch1) and a dense survey (epoch2) best
separates trees that lost height, gained height or did not change (LOSS, GROWTH, NONE)? To answer this with known
answers, the project built a "truth by construction" benchmark: in real LiDAR crowns, known LOSS (20, 40, 60 %) and
GROWTH (5, 10, 20 %) edits were planted, then a sparse epoch1 (8.43 returns/m²) and a dense epoch2 were drawn
(`config_template.ini [params]`, `docs/reports/BENCHMARK_REPORT.md`). There are two 250 m windows: a development (DEV)
window with 1951 crowns and a locked window with 1594 crowns that no method saw before the final test
(`results/paper_pack/T1_benchmark.csv`). Three AI research agents (Claude Code sub-agents) each tried 8 ideas on the
DEV window, and a sceptic agent reviewed each run's best method. A selection rule written before any locked score
chose two methods, which were frozen and then scored on the locked window once. The score is the mean of the three
class recalls (chance is 1/3). Both frozen agent methods beat the pre-registered tuned baseline (B2+) on the locked
window (0.9392 and 0.9396 against 0.8876, all crowns). On a robustness set where LOSS is made by removing the top of
the crown instead of scaling it, the advantage of agent method 1 (PRIMARY) did not hold (−0.0714 against B2+), while
agent method 2 (SECONDARY) kept its lead (`results/paper_pack/T3_locked_scores.csv`, `T4_robustness_v4T.csv`, `docs/reports/ROBUSTNESS_REPORT.md`).

## Headline results

Primary score = mean of the three class recalls (NONE, LOSS, GROWTH). DENSITY = both surveys complete;
DENSITY_LINE = one flight line removed from the sparse survey, scored on crowns that keep at least one epoch1 return
at or above 1.3 m ("covered").

Plain names from the paper, with the code labels used in the files: tuned baseline (B2+), agent method 1 (PRIMARY),
agent method 2 (SECONDARY).

| test | tuned baseline (B2+) | agent method 1 (PRIMARY) | agent method 2 (SECONDARY) | source |
|---|---|---|---|---|
| DEV, DENSITY, 4-fold cross-validation (mean of folds), 1951 crowns | 0.8899 | 0.9523 | 0.9483 | `results/paper_pack/T2_dev_scores.csv` |
| LOCKED, DENSITY, all crowns (n = 1594) | 0.8876 | 0.9392 | 0.9396 | `results/paper_pack/T3_locked_scores.csv` |
| LOCKED, DENSITY_LINE, covered crowns (n = 853) | 0.8888 | 0.9249 | 0.9428 | `results/paper_pack/T3_locked_scores.csv` |
| LOCKED, DENSITY_LINE, all crowns (n = 1594) | 0.6239 | 0.6446 | 0.6539 | `results/paper_pack/T3_locked_scores.csv` |
| Robustness v4T, DENSITY, Test 1 (fit v4, predict v4T; mean of folds) | 0.8887 | 0.8173 | 0.9244 | `results/paper_pack/T4_robustness_v4T.csv` |

Differences from the tuned baseline, with 95 % intervals from a paired spatial block bootstrap (50 m blocks, 2000
resamples, seed 20261203; pooled scores), source `results/paper_pack/T5_differences_intervals.csv`:

| case | agent method 1 (PRIMARY) − tuned baseline (B2+) | agent method 2 (SECONDARY) − tuned baseline (B2+) | blocks |
|---|---|---|---|
| LOCKED DENSITY all | +0.0516 [+0.0316, +0.0696] | +0.0521 [+0.0308, +0.0723] | 33 |
| LOCKED DENSITY_LINE covered | +0.0361 [+0.0095, +0.0623] | +0.0539 [+0.0317, +0.0756] | 19 |
| v4T Test 1 DENSITY | −0.0672 [−0.0934, −0.0443] | +0.0384 [+0.0185, +0.0579] | 27 |

The methods:
- **Tuned baseline, B2+** (`harness/b2plus.py`): percent change of the crown's P95 height (returns ≥ 1.3 m), LOSS and GROWTH
  thresholds tuned on the training folds, plus a rule: a crown with epoch1 returns ≥ 1.3 m and none in epoch2 is LOSS.
- **Agent method 1, PRIMARY** (`final/method_frozen.py`, run 2 idea_04): KDE mode of pooled neighbour log ratios. Each sparse return
  is compared with its nearest dense returns; the crown's change is the mode of all those height ratios.
- **Agent method 2, SECONDARY** (`final/method_secondary_frozen.py`, run 3 idea_08): spatially local maximum-likelihood scaling of the
  crown's height profile, with noise-aware thresholds.

All three keep the vanished-crown rule. `results/paper_pack/FACTS.md` lists every reported number with its source
file; `results/paper_pack/SOURCE_MAP.md` says where each source is in this repository.

## Repository map

| folder | what it holds |
|---|---|
| `harness/` | benchmark loader, scorer, baselines (B0-B4, B2+), method interface, locked-test library, robustness and post hoc scoring; `run_py.bat`. The loader, scorer, baselines, B2+, method interface and locked library are frozen. |
| `scripts/` | benchmark and truth builders (versions 2, 3, 4 and v4T) and the modules the loader imports (`planA_config`, `crown_p95`, `nuisance_v3`, `noise_v4`). The folder keeps its original name because `harness/loader.py` (frozen) imports from `scripts/`. |
| `final/` | the frozen PRIMARY and SECONDARY methods with their imports, `FREEZE.md`, `FREEZE_HARNESS.md`, the selection rule and selection, the robustness and post hoc plans, and the locked-run guard `run_locked_once_v2.py` with its done markers. |
| `agents/` | agent launchers (dry-run only), the task prompts, the idea table, and runs 1-3 (each run's idea code, `BEST.md`, sceptic report and checks). Start at `agents/AGENT_RUNS.md`. |
| `reproduce/` | numbered reproduction steps 00-06, `run_all.bat`, `settings.ini` (every setting in one place) and `repro_lib.py` (shared helpers that import the frozen code). |
| `notebooks/` | `01_walkthrough_synthetic.ipynb`: the real scorer, B2+ and both frozen methods on synthetic crowns, with saved outputs; `run_notebook.py` executes it. |
| `tests/` | pytest tests; none needs data. |
| `results/` | aggregate result tables; `results/paper_pack/` holds tables T1-T9, `FACTS.md`, the statistics tables and `figures/`. |
| `docs/` | run record, statistics, figure notes, block reports, audits, the locked-run evidence (`docs/locked_run/`) and the publishing approval. |
| `archive/` | superseded script versions and the analysis scripts that wrote the tables and figures, with a README saying why each is kept. |
| `data/` | data statement: what is withheld, why, and where the data go. |
| `config_v2.ini` | the benchmark configuration used for every reported result (frozen; relative paths only). `config_template.ini` is the same file with placeholders, kept from the first staging. |

## Quick start (no data needed)

Tested on Windows 11. `harness\run_py.bat` runs the `planA` environment's Python from
`%USERPROFILE%\miniconda3\envs\planA` with the environment's DLL folders on PATH (numpy crashed without them on the
project PC). Run every command from the repository root.

```
conda env create -f environment.yml
harness\run_py.bat -B reproduce\00_check_environment.py
harness\run_py.bat -B reproduce\01_verify_freeze.py
harness\run_py.bat -B -m pytest
harness\run_py.bat -B notebooks\run_notebook.py notebooks\01_walkthrough_synthetic.ipynb
harness\run_py.bat -B reproduce\06_make_tables_figures.py
```

These check the environment, confirm that every frozen file is byte-identical to its recorded SHA-256, run
the tests, re-run the synthetic walkthrough and rebuild the evidence table from the published aggregate tables (into
`reproduce/outputs/`).

Linux and macOS (untested): replace `harness\run_py.bat -B` with `conda run -n planA python -B`, for example
`conda run -n planA python -B reproduce/01_verify_freeze.py`, and use `/` in paths.

## Full reproduction

See [REPRODUCE.md](REPRODUCE.md). `reproduce\run_all.bat` runs every step in order.

## What can and cannot be reproduced without the data

Without the data (the LiDAR data cannot be shared publicly; see `data/README.md`):
- **Can:** check that the code is the code that was scored (freeze hashes); run the scorer, B2+ and both frozen methods
  end to end on synthetic crowns (notebook, smoke test); unit-test the scorer, crown height and bootstrap; rebuild the
  headline evidence table and two summary figures from the published aggregate tables, which `reproduce/06` also
  cross-checks against each other.
- **Cannot:** build the benchmark (`reproduce/02`), re-score the methods on the DEV window (`03`, `04`), recompute
  bootstrap intervals (`05`), or recompute anything on the locked window. With the data, steps 02-05 re-run the DEV
  work and check it against `T2_dev_scores.csv` and the DEV confusion matrices. The published locked and v4T
  intervals need per-crown predictions that are not published.

## The locked test

The locked window was scored once, by `final/run_locked_once_v2.py`, started 2026-12-03 19:24:04 -0500 and finished
2026-12-03 19:31:50 -0500 (`results/paper_pack/FACTS.md`, facts 43-44). Before opening any locked file the script
checks that a person has created `final/HUMAN_GO.txt`, that no done or started marker and no output exists, and that
every frozen file matches its hash. In this repository it refuses by design: `final/LOCKED_DONE.txt` is present,
`HUMAN_GO.txt` is absent and the locked data are not included. There is no reproduction step for it. Its outputs are
in `results/paper_pack/` (T3, T5, T6) and `docs/locked_run/`, which also explains the guard.

## Agent runs

Three research runs and their sceptic reviews were made on 30 Nov 2026 as Claude Code sub-agents (harness version
2.1.332, model claude-opus-5-5; `docs/RUN_RECORD_v2.md`). The Agent SDK launchers in `agents/` were written later and
run with `--dry-run` only. Two token counts are recorded for each agent and they differ (completion notice and
trace-derived sum); cost in USD was not recorded. Prompts, idea table, sceptic verdicts and the selection are in
`agents/AGENT_RUNS.md`.

## Limitations

- One DEV window and one locked window (`results/paper_pack/FACTS.md`, fact 82), both at the same site
  (`docs/reports/BENCHMARK_REPORT.md`). The bootstrap
  intervals rest on 19 to 33 spatial blocks per case (fact 83).
- The benchmark is synthetic in its changes: LOSS and GROWTH are planted by editing real crowns. When LOSS was made
  differently (top of the crown removed, v4T), the PRIMARY's advantage over B2+ did not hold by the pre-declared
  reading (fact 55); in v4T, 44 LOSS crowns fell below the 1.3 m floor and were set to −100 % (fact 85).
- With one flight line removed, 741 of 1594 locked crowns have no epoch1 return at or above 1.3 m (fact 84); all
  B2+, PRIMARY and SECONDARY score 0.6239, 0.6446 and 0.6539 on all crowns of that variant (`T3_locked_scores.csv`).
- The sceptics found that about 38 % (run 2) and 40 % (run 3) of the gain over B2 comes from the vanished-crown rule
  (`agents/runs/run2/SCEPTIC_REPORT.md`, `run3/SCEPTIC_REPORT.md`).
- The selection rule was written after the DEV results were known, and both candidates' code had been read before it
  was written (`final/SELECTION_RULE.md`; fact 97). The post hoc baselines B2F+ and B5+ were added after the locked
  result was known and are exploratory, DEV only (fact 86).
- The fitted K of PRIMARY is not saved in any result file (fact 87). Method run times are from one run each (fact 88).
- Rule breaks and slips during the work are listed in `results/paper_pack/FACTS.md` (facts 90-107) and
  `FACTS_addendum.md` (facts 108-117).

## AI-use statement

I used Claude (Anthropic; the chat interface and Claude Code) and ChatGPT (OpenAI) in this project. The tools
suggested candidate methods and designs, and I decided which directions to pursue. All code in this repository was
written by AI tools under my direction; I ran every script myself and checked the outputs. The tools also helped
draft and refine the text of the paper and this documentation, which I reviewed and edited. Separately, AI research
agents are the subject of the study: the three research runs and three sceptic runs used Claude Code sub-agents
(model claude-opus-5-5, version 2.1.332), as recorded in docs/RUN_RECORD_v2.md. I take responsibility for all
content, results and conclusions.

## Licence

MIT, copyright 2026 Shahrukh Vasaya; see `LICENSE`. The data are not covered (see `data/README.md`). Dr Konrad
Wessels agreed to publication of the code, configuration, aggregate tables and figures
(`docs/PUBLISHING_APPROVAL.md`).

## How to cite

See `CITATION.cff`. Repository: https://github.com/ShahrukhVasaya/GGS662-Agentic-GeoAI-Project
