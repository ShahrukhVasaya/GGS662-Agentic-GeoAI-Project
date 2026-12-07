# Build log: 08_Repo_Final, Phase 1

Built on 7 Dec 2026; clock at the end of the build: 2026-12-07 14:48:26 -05:00. Read only: `05_PlanA`, `07_Repo`,
and two files by explicit path, `06_Lab_v4/RESEARCH_TASK.md` and `06_Lab_v4/SCEPTIC_TASK.md`. Every file was copied,
never moved; nothing outside `08_Repo_Final` was changed, apart from the package install in section 8, which you
approved. No git command was run. No locked script was run, no locked file was opened, and no `HUMAN_GO.txt` was
created.

## 1. Review

### What each script does (one line each)

**harness/** (copied from `05_PlanA/harness/`; * = frozen, listed in `final/FREEZE_HARNESS.md`)

| file | what it does |
|---|---|
| `loader.py` * | the only way methods see data: `load_pair(window, variant, version)` returns per-point arrays and crown outlines; refuses the LOCKED window |
| `scorer.py` * | primary score (mean of three class recalls), 4-fold CV by `dev_fold`, covered-crown scoring, breakdown tables |
| `method.py` * | method interface (`fit`, `predict`), class labels, per-crown P95 helper `crown_p95`, `p95_change_pct` |
| `baselines.py` * | B0 (always NONE), B1 (fixed thresholds), B2 (tuned thresholds), B3/B4 (one-epoch gradient boosting) |
| `b2plus.py` * | B2+ = B2 plus the vanished-crown rule (pre-registered baseline) |
| `locked_lib_v2.py` * | logic for `final/run_locked_once_v2.py`: hash checks, locked loaders behind the go conditions, fitting and output writing |
| `b2fplus.py` | post hoc baseline B2F+ (first returns only; exploratory, DEV only) |
| `b5plus.py` | post hoc baseline B5+ (first returns, epoch2 thinned to epoch1 density; exploratory, DEV only) |
| `build_lab.py` | builds the clean-room lab folder for the agents (`../06_Lab`) from the version 3 loader output |
| `check_lab.py` | gate W4: the lab holds no LAZ, no LOCKED data and no hidden fields; lab scorer reproduces harness scores |
| `check_v4T.py` | pair-level check of the robustness set v4T against v4 (DEV) |
| `count_constants.py` | counts numeric literals on each candidate's code path (Amendment 1 tie-break) |
| `freeze.py` | freezes PRIMARY and SECONDARY by byte copy and writes `final/FREEZE.md` |
| `gates_v2.py` | gates V2-V5 on benchmark version 2 (build checks) |
| `gates_v4.py` | gates X1-X2 on benchmark version 4 (DEV only) |
| `loader_v4T.py` | loader for the DEV-only robustness set v4T |
| `make_block4a_figures.py` | Block 4a DEV figures |
| `make_figure.py` | Block 2 baseline figure (`fig_baselines.png`) |
| `make_report.py` | writes `BASELINE_REPORT.md` (versions 1-3) |
| `merge_ideas.py` | merges the three runs' `ideas.csv` into `ideas_all_runs.csv` |
| `p2_diagnostic.py` | scorer diagnostic with label-free random predictions |
| `partB_archive.py` | archives one agent run and updates the run summary |
| `posthoc_score.py` | scores B2F+ and B5+ (DEV and v4T Test 1) with B2+ as reproduction check |
| `probes.py` | leak probes on the DEV window (P1 epoch2-only classifier and others) |
| `rescore_dev_final.py` | re-scores every method on DEV v4 (one process per method); wrote `results/dev_final_table.csv` |
| `robustness_v4T.py` | robustness Test 1 (fit v4, predict v4T) and Test 2 (CV within v4T); wrote `results/robustness_v4T_table.csv` |
| `run_b2plus.py` | Block 4a: B2+ on DEV v4 with all breakdowns |
| `run_baselines.py` | gates H1-H3 and baseline scoring on DEV (versions 1-3) |
| `step0_check.py` | gate H0: loads DEV pair and truth through `config.ini`, checks counts and hashes |
| `test_locked_logic_v2_dev_r2.py` | DEV-only test of every refusal path of the locked guard (the passing run) |
| `time_methods.py` | wall-clock fit and predict time on DEV DENSITY (T9) |
| `run_py.bat` | runs the `planA` Python with the environment's DLL folders on PATH |

**scripts/** (copied from `05_PlanA/scripts/`; * = frozen)

| file | what it does |
|---|---|
| `planA_config.py` * | reads `config.ini` (at import) and resolves config-relative paths |
| `crown_p95.py` * | reference per-crown P95: LAS reading, DTM normalisation, 1 m crown label grid, point assignment |
| `nuisance_v3.py` * | version 3 per-crown common height scale `u`, applied to both epochs |
| `noise_v4.py` * | version 4: keep hag >= 0.5 m, add +-0.005 m uniform noise, round to 0.01 m |
| `pilot_lib.py` | shared LAS helpers from the pilot (read, thin, write with neutral header, sha256) |
| `build_benchmark_v2.py` | builds benchmark version 2 (`benchmark_v2/`, `key_v2/`): planted LOSS by height scaling and GROWTH, sparse and dense draws |
| `build_truth_v3.py` | truth version 3 (`key_v3/`): common scale `u` per crown |
| `build_truth_v4.py` | truth version 4 (`key_v4/`): n_returns columns from the version 4 epochs |
| `build_v4T.py` | robustness set v4T (DEV only): LOSS by removing the crown top |
| `hash_sources_v2.py` | gate V1: SHA-256 of the source inputs vs `config_v2.ini [expected_sha256]` |
| `inventory.py` | step 2 of the version 1 build: measures what exists in each candidate window |
| `copy_list.py` | writes `COPY_LIST.md` (source files read) |
| `make_report.py` | writes the version 1 `BENCHMARK_REPORT.md` |

**final/** (copied from `05_PlanA/final/`; * = frozen)

| file | what it does |
|---|---|
| `method_frozen.py` * | PRIMARY, run 2 idea_04: KDE mode of pooled neighbour log ratios |
| `primary_imports/common.py`, `method.py` * | its imports |
| `method_secondary_frozen.py` * | SECONDARY, run 3 idea_08: spatially local maximum-likelihood scaling |
| `secondary_imports/idea_02.py`, `idea_03.py`, `idea_04.py`, `method.py`, `baselines.py` * | its imports |
| `run_locked_once_v2.py` * | scores the LOCKED window once behind five checks (never run in this build) |

**agents/**: `agent_common.py` (shared Agent SDK launcher code, `--dry-run` prints and exits), `run_research_agent.py`,
`run_sceptic_agent.py` (launchers); `runs/runN/methods/idea_0N.py` (the agents' idea code), `runs/runN/sceptic/*.py`
(the sceptics' check scripts).

**archive/**: see `archive/README.md` (one line per file).

**reproduce/, tests/, notebooks/** (new): described in `REPRODUCE.md`; each script's docstring gives purpose, inputs,
outputs and runtime.

### Which version of each duplicated script produced the reported results

| duplicates | used for the reported results | evidence |
|---|---|---|
| `scripts/build_benchmark.py`, `build_benchmark_v2.py` | `build_benchmark_v2.py`, then `build_truth_v3.py`, `build_truth_v4.py` (loader version "v4") | `harness/loader.py` docstring; `docs/reports/BLOCK4A_REPORT.md` ("benchmark version 4") |
| `scripts/hash_inputs.py`, `hash_sources_v2.py` | `hash_sources_v2.py` | reads `config_v2.ini` |
| `scripts/gates.py`, `harness/gates_v2.py`, `gates_v4.py` | `gates_v2.py` (version 2 build) and `gates_v4.py` (version 4) | docstrings |
| `scripts/load_test.py`, `harness/loader.py` | `harness/loader.py` | frozen; used by every scoring script |
| `harness/locked_lib.py`, `locked_lib_v2.py` | `locked_lib_v2.py` | `final/FREEZE_HARNESS.md`; module list in `docs/locked_run/locked_v4_summary.json` |
| `final/run_locked_once.py`, `run_locked_once_v2.py` | `run_locked_once_v2.py` | `final/LOCKED_DONE.txt`; FACTS 43-44 |
| `harness/test_locked_logic_dev.py`, `_v2_dev.py`, `_v2_dev_r2.py` | `_v2_dev_r2.py` (the passing run) | FACTS 101 |
| `harness/run_baselines.py`, `run_b2plus.py`, `rescore_dev_final.py` | `rescore_dev_final.py` wrote the published DEV table; it checks that it reproduces the earlier baseline and B2+ scores | `results/dev_final_summary.json` |
| `harness/method.py`, `final/primary_imports/method.py`, `final/secondary_imports/method.py` | identical bytes (SHA-256 e39cc6fd...) | `reproduce/01_verify_freeze.py` |
| `harness/baselines.py`, `final/secondary_imports/baselines.py` | identical bytes (31149031...) | same |
| `final/method_frozen.py`, `agents/runs/run2/methods/idea_04.py` | identical bytes (b42a2333...); `final/` is the scored copy | `final/FREEZE.md` |
| `final/method_secondary_frozen.py`, `agents/runs/run3/methods/idea_08.py` | identical bytes (9eea8323...) | same |
| `final/secondary_imports/idea_02.py`, `idea_03.py`, `idea_04.py` and `agents/runs/run3/methods/` copies | identical bytes | same |
| `scripts/make_report.py`, `harness/make_report.py` | not duplicates: version 1 benchmark report and baseline report | docstrings |
| figure drafts (`_r2`, `_v2`, ...) | final versions only were copied (`results/paper_pack/figures/`) | `docs/FIGURES.md` names each superseded draft |
| `archive/analysis_scripts/block5/fig_r1_r4.py`, `block7/fig_r1_r5.py`; `run_record.py`, `run_record_v2.py` | `fig_r1_r5.py` (figure R1 r5); `run_record_v2.py` (`docs/RUN_RECORD_v2.md`) | docstrings |

### Frozen files

All 9 files of `final/FREEZE.md` and all 13 of `final/FREEZE_HARNESS.md` (which include `config_v2.ini` and
`final/FREEZE.md`), plus `final/FREEZE_HARNESS.md` itself, whose hash is in the project's working log. They are
listed with their status in section 2. None was edited, reformatted or renamed.

## 2. Freeze check

`harness\run_py.bat -B reproduce\01_verify_freeze.py`, last run 2026-12-07 15:04 -05:00, after `config_v2.ini` was
added (section 12):

- files checked: 23 (9 from `FREEZE.md`, 13 from `FREEZE_HARNESS.md`, 1 for `FREEZE_HARNESS.md` itself);
- matches: 23;
- mismatches: 0; missing: 0; withheld: 0;
- (first build: 22 matches and `config_v2.ini` withheld);
- byte-identical copies required by the guard: 3 of 3;
- guard state: `final/LOCKED_DONE.txt` present, `final/HUMAN_GO.txt` absent.

## 3. Test output

`harness\run_py.bat -B -m pytest -v`, verbatim except two paths: the Python executable path and the rootdir held the
user and machine name, and are shown here as `<USER_HOME>` and `<REPO_ROOT>`.

```
============================= test session starts =============================
platform win32 -- Python 3.13.18, pytest-9.2.0, pluggy-1.7.0 -- <USER_HOME>\miniconda3\envs\planA\python.exe
rootdir: <REPO_ROOT>
configfile: pytest.ini
testpaths: tests
plugins: platformdirs-4.14.9
collecting ... collected 18 items

tests/test_bootstrap.py::test_same_seed_same_interval PASSED             [  5%]
tests/test_bootstrap.py::test_different_seed_different_interval PASSED   [ 11%]
tests/test_bootstrap.py::test_interval_contains_point_estimate_and_counts_match_stats_procedure PASSED [ 16%]
tests/test_bootstrap.py::test_settings_match_docs_stats PASSED           [ 22%]
tests/test_bootstrap.py::test_block_index PASSED                         [ 27%]
tests/test_bootstrap.py::test_negative_control_near_chance PASSED        [ 33%]
tests/test_crown_height.py::test_p95_of_known_array PASSED               [ 38%]
tests/test_crown_height.py::test_crown_without_returns_above_floor_is_nan PASSED [ 44%]
tests/test_crown_height.py::test_points_outside_crowns_are_ignored PASSED [ 50%]
tests/test_freeze.py::test_records_found PASSED                          [ 55%]
tests/test_freeze.py::test_every_frozen_file_matches PASSED              [ 61%]
tests/test_freeze.py::test_locked_guard_is_finished PASSED               [ 66%]
tests/test_scorer.py::test_primary_is_mean_of_three_recalls PASSED       [ 72%]
tests/test_scorer.py::test_primary_exact_fraction PASSED                 [ 77%]
tests/test_scorer.py::test_all_none_scores_one_third PASSED              [ 83%]
tests/test_smoke_synthetic.py::test_synthetic_data_shapes PASSED         [ 88%]
tests/test_smoke_synthetic.py::test_same_seed_same_data PASSED           [ 94%]
tests/test_smoke_synthetic.py::test_pipeline_end_to_end PASSED           [100%]

============================= 18 passed in 4.63s ==============================
```

The first run of the suite also passed (18 of 18) but warned about `log(0)` inside the frozen methods: my synthetic
generator kept ground returns at 0.00 m. Benchmark version 4 drops every return below 0.5 m (`scripts/noise_v4.py`),
so the generator now applies that floor and rounding, imported from the frozen module. No test was changed to make
it pass.

Other runs in this build (all through `harness\run_py.bat`):
- `reproduce\00_check_environment.py`: 19 of 19 pins match.
- `reproduce\06_make_tables_figures.py`: 90 cross-table comparisons agree; table identical when built twice; its
  values equal `results/paper_pack/FACTS.md` facts 25-27, 31-33, 40-42, 49-51 and 67-72.
- `reproduce\run_all.bat` (started from another folder): 00, 01 and 06 passed; 02-05 stopped with "data not included,
  see data/README.md" (exit code 3) and were skipped.
- `notebooks\run_notebook.py notebooks\01_walkthrough_synthetic.ipynb`: executed and saved in 29 s, no error output.

## 4. Scrub

Searched every `.md`, `.csv`, `.json`, `.ini`, `.py`, `.bat`, `.yml`, `.txt`, `.ipynb`, `.cff` in `08_Repo_Final`
for drive paths (`X:\`), `\Users\`, `/home/`, the user and machine name, e-mail addresses and personal names.

- Fixed (2): `docs/reports/BENCHMARK_REPORT.md` line 253, "absolute <DRIVE>:\ paths in its `path` column" (drive letter masked here too) became "absolute
  paths (under <DATA_ROOT>) in its `path` column"; `docs/audits/AUDIT_block7.md` line 103, which quotes that sentence,
  now shows `<DRIVE>:\` with a note.
- Already scrubbed in 07_Repo and copied from there: `agents/README.md` (`<PROJECT_ROOT>`),
  `docs/reports/POSTHOC_BASELINE_REPORT.md`, `docs/audits/AUDIT_block6.md`, `docs/audits/AUDIT_block7.md`
  (`<USER>`, `<MACHINE>`), `docs/locked_run/locked_v4_summary.json` (`<USER_HOME>`), `config_template.ini`
  (placeholders). A new search found no remaining hit in them.
- Left: `docs/audits/AUDIT_block7.md` line 102 names the pattern "`X:\` drive paths" in a list of what was scanned;
  it is not a path.
- Hits inside frozen files: none.
- Not copied: `07_Repo/STAGING_REPORT.md`, `07_Repo/repo_tree.txt`, the run notebooks (`runs/runN/notebook.md`),
  `harness/run_py_LAPTOP_ORIGINAL.bat` (user name in a path), `final/HUMAN_GO.txt`.
- Not a path or name, but see open question 3: window IDs and the site name.

## 5. Files by source

Checked with `cmp` against each origin at the end of the build.

| source | files | identical to origin |
|---|---|---|
| `05_PlanA` (188 in the first build, plus `config_v2.ini` in section 12) | 189 | 189 |
| `07_Repo` (scrubbed copies: `agents/README.md`, `config_template.ini`, `docs/reports/BENCHMARK_REPORT.md`, `docs/reports/POSTHOC_BASELINE_REPORT.md`, `docs/audits/AUDIT_block6.md`, `docs/audits/AUDIT_block7.md`, `docs/locked_run/locked_v4_summary.json`) | 7 | 5 (`BENCHMARK_REPORT.md` and `AUDIT_block7.md` scrubbed further, section 4) |
| `06_Lab_v4` (`agents/prompts/RESEARCH_TASK.md`, `SCEPTIC_TASK.md`) | 2 | 2 |
| written new (32 in the first build, plus `.gitignore` in section 12) | 33 | - |

New files: `README.md`, `REPRODUCE.md`, `BUILD_LOG.md`, `LICENSE`, `CITATION.cff`, `environment.yml` (the 07_Repo
pins plus four test and notebook packages), `pytest.ini`, `reproduce/` (settings.ini, repro_lib.py, 00-06,
run_all.bat), `notebooks/` (walkthrough notebook, run_notebook.py), `tests/` (conftest.py and 5 test files),
`data/README.md`, `archive/README.md`, `agents/AGENT_RUNS.md`, `docs/README.md`, `docs/PUBLISHING_APPROVAL.md`,
`docs/locked_run/README.md`, `results/paper_pack/SOURCE_MAP.md`.

Local, not for the repository: `reproduce/outputs/` (written by step 06: evidence table and two figures). Steps 03-05
would also write per-crown `*_oof.csv` files there. The Phase 2 `.gitignore` should exclude this folder.

## 6. Layout decisions

- **`scripts/`, not `build/`.** The brief asks for `build/`. `harness/loader.py` (frozen) imports from `ROOT/scripts`,
  and `final/FREEZE_HARNESS.md` records `scripts/planA_config.py` and the other loader dependencies by that path; the
  builders also import `pilot_lib`, `planA_config` and `crown_p95` from their own folder. Renaming would break the
  loader and the freeze paths, so the original name is kept. Open question 1.
- **Plans stay in `final/`.** `SELECTION_RULE.md`, `SELECTION.md`, `ROBUSTNESS_PLAN.md` and
  `POSTHOC_BASELINE_PLAN.md` stay where the code, `FREEZE.md` and FACTS refer to them; `docs/README.md` indexes them.
- **Aggregate tables also in `results/`.** `results/dev_final_table.csv`, `locked_v4_table.csv`,
  `robustness_v4T_table.csv`, `posthoc_baselines_table.csv` and `dev_final_summary.json` keep their paths, because
  FACTS and T1-T9 name them as sources. `results/paper_pack/SOURCE_MAP.md` maps every other source.
- **Figures:** final versions only, in `results/paper_pack/figures/`. 07_Repo also staged three superseded drafts
  (`C2_..._v2.png`, `M1_..._v2.png`, `L1_locked_wrong_right_map_v2.png`); they were not copied.
- **Analysis scripts** (07_Repo `vis/`) went to `archive/analysis_scripts/blockN/`; they do not run from the
  repository (README there).
- **Synthetic bootstrap block size.** The synthetic windows are 64-80 m across, so the notebook uses 16 m blocks
  (`reproduce/settings.ini [synthetic] block_m`); the paper value, 50 m, is kept for steps 05 and the tests.

## 7. Noted, not changed (frozen code)

1. `harness/b2plus.py` `_predict_ids` computes `pct = p95_change_pct(pair)` and never uses it; `B2.predict` then
   computes it again and `vanished()` computes both epochs' crown P95 once more. Three P95 passes per predict where one
   would do. No effect on results.
2. `harness/loader.py` imports `planA_config` but never uses it. `planA_config` reads `config.ini` when imported, so
   the version 4 loader cannot be imported without `config.ini`, although every path it uses comes from
   `config_v2.ini`. Documented in `data/README.md`.
3. The threshold grid searches (`baselines.B2.fit`, `common.tune_thresholds` and `tune_thresholds_binned`,
   `idea_02.tune`) make one full pass over the crowns per grid value, in Python list comprehensions. Sorting once and
   using `searchsorted` would vectorise them. Small cost on 1951 crowns.
4. The frozen methods cache per-pair tables in module-level dicts keyed by `id(pair)` that are never cleared: memory
   grows with each pair, and a reused id would return a stale table. `final/FREEZE.md` already requires one process
   per method; `reproduce/` follows it, and the notebook keeps every pair alive.
5. `final/method_secondary_frozen.py` and `secondary_imports/idea_0N.py` insert folders into `sys.path` when imported
   (a side effect on import).
6. `final/primary_imports/common.py` `kde_mode` subsamples a pool larger than 3000 values with
   `np.random.default_rng(0)` on every call: deterministic, but the same seed for every crown.
7. `harness/run_py.bat` hard-codes `%USERPROFILE%\miniconda3\envs\planA`; other installs need the `conda run` form
   given in `REPRODUCE.md`.

## 8. Environment change (approved by you during the build)

The `planA` environment had no `pytest`, `nbformat`, `nbclient` or `ipykernel`, and no `pip`. With your approval they
were installed with `conda install -n planA -c conda-forge --override-channels --freeze-installed`. A dry run first
showed only new packages (no update, downgrade or removal). Installed: pytest 9.2.0, nbformat 5.11.1, nbclient
0.11.0, ipykernel 7.4.0, and their dependencies. `environment.yml` now pins the four; step 00 confirms all 19 pins.

## 9. Rule events during the build

- One listing outside the allowed folders: early in the review, a command listed the top-level folder names of the
  project folder `GGS662_Project`, the parent of 05_PlanA, which the saved project rule says never to list. It showed
  only the top-level folder names (`00_Course_Repo` to `07_Repo`), no benchmark, key or LOCKED folder name, and no
  file was opened. All later reads used explicit paths or the allowed folders (`harness`, `final`, `agents`,
  `results/paper_pack`, `results/figs_final`).
- One write outside `08_Repo_Final` (rule 1): while building the file tree for this log, one command wrote a
  temporary file `08_tree_tmp.txt` into `GGS662_Project` and deleted it in the same command. No existing file was
  touched; the file no longer exists. The tree was then built inside `08_Repo_Final`.
- Python ran only through `harness\run_py.bat` (from `08_Repo_Final\harness`, a byte-identical copy).

## 10. Not done, and open questions

Not done:
- Steps 02-05 were not run against real data: the data are not in the repository, and copying them in is not
  allowed. They were run only without data (they stop with the "data not included" message). The functions they
  call (scorer evaluate, method loading, bootstrap, shuffled-label control) are exercised by the tests and the
  notebook on synthetic data, but the loader path itself was not exercised. Their runtimes are `[not recorded]`.
- The agent launchers cannot dry-run from the repository alone: `agents/agent_common.py` reads the task file from
  `06_Lab_v4` beside the project folder. The two task files are in `agents/prompts/`.

Questions from the first build, with your answers of 7 Dec 2026 (applied in section 12):
1. `build/` vs `scripts/`: keep `scripts/`.
2. `config_v2.ini`: checked for absolute paths, user names and machine names (none found), so copied in
   byte-identical. Freeze check now 23 of 23.
3. Window IDs and site name: publish as they are.
4. Title: "Can AI Agents Find a Better Comparison for Tree-Crown Height Change from Sparse and Dense LiDAR? A
   Controlled Benchmark".
5. Slots: AI statement inserted; publishing-approval date left as `[FILL IN DATE]`; data request text inserted
   with `[CONFIRM]` kept for you; repository URL in `CITATION.cff` after Phase 2.
6. Archive analysis scripts: kept; `archive/README.md` now opens by saying they are for provenance only and do
   not run from the repository.
7. `L1_locked_wrong_right_map_v3_local.png`: may be public.

Filled later on 7 Dec 2026: approval date "December 2026"; request text confirmed as written (`[CONFIRM]` removed);
the `config.ini` note in `data/README.md` marked "Untested" in bold. Still open: the repository URL in
`CITATION.cff` (added after the first push).

## 11. File tree

`reproduce/outputs/` (local, four files from step 06) is not shown.

```
.gitignore
BUILD_LOG.md
CITATION.cff
LICENSE
README.md
REPRODUCE.md
agents/
  AGENT_RUNS.md
  README.md
  agent_common.py
  ideas_all_runs.csv
  prompts/
    RESEARCH_TASK.md
    SCEPTIC_TASK.md
  run_research_agent.py
  run_sceptic_agent.py
  runs/
    run1/
      BEST.md
      SCEPTIC_REPORT.md
      methods/
        __init__.py
        _common.py
        idea_01.py
        idea_02.py
        idea_03.py
        idea_04.py
        idea_05.py
        idea_06.py
        idea_07.py
        idea_08.py
      sceptic/
        sceptic_checks.py
    run2/
      BEST.md
      SCEPTIC_REPORT.md
      methods/
        common.py
        idea_01.py
        idea_02.py
        idea_03.py
        idea_04.py
        idea_05.py
        idea_06.py
        idea_07.py
        idea_08.py
      sceptic/
        checks.py
    run3/
      BEST.md
      SCEPTIC_REPORT.md
      methods/
        idea_01.py
        idea_02.py
        idea_03.py
        idea_04.py
        idea_05.py
        idea_06.py
        idea_07.py
        idea_08.py
      sceptic/
        check_abc.py
        check_d.py
        check_f.py
        check_sens.py
        common.py
archive/
  README.md
  analysis_scripts/
    block5/
      check_numbers.py
      fig_charts.py
      fig_p2_r3.py
      fig_points_r2.py
      fig_r1_r4.py
      fig_s3_r3.py
      run_record.py
      select_examples.py
      stats.py
    block6/
      fig_fixes.py
      posthoc_report.py
      run_record_v2.py
    block7/
      build_facts.py
      build_paper_pack.py
      fig_l2_v2.py
      fig_r1_r5.py
      figs_block7.py
      gate1_checks.py
      method_box_diagram_r3.py
  final/
    run_locked_once.py
  harness/
    locked_lib.py
    test_locked_logic_dev.py
    test_locked_logic_v2_dev.py
  scripts/
    build_benchmark.py
    gates.py
    hash_inputs.py
    load_test.py
config_template.ini
config_v2.ini
data/
  README.md
docs/
  FIGURES.md
  PUBLISHING_APPROVAL.md
  README.md
  RUN_RECORD_v2.md
  STATS.md
  audits/
    AUDIT_block4a.md
    AUDIT_block4b.md
    AUDIT_block5.md
    AUDIT_block6.md
    AUDIT_block7.md
  locked_run/
    README.md
    locked_v4_summary.json
  reports/
    BASELINE_REPORT.md
    BENCHMARK_REPORT.md
    BLOCK4A_REPORT.md
    BLOCK4B_REPORT.md
    PC_REPRO_REPORT.md
    POSTHOC_BASELINE_REPORT.md
    ROBUSTNESS_REPORT.md
environment.yml
final/
  FREEZE.md
  FREEZE_HARNESS.md
  LOCKED_DONE.txt
  LOCKED_STARTED.txt
  POSTHOC_BASELINE_PLAN.md
  ROBUSTNESS_PLAN.md
  SELECTION.md
  SELECTION_RULE.md
  constant_count.json
  method_frozen.py
  method_secondary_frozen.py
  primary_imports/
    common.py
    method.py
  run_locked_once_v2.py
  secondary_imports/
    baselines.py
    idea_02.py
    idea_03.py
    idea_04.py
    method.py
harness/
  b2fplus.py
  b2plus.py
  b5plus.py
  baselines.py
  build_lab.py
  check_lab.py
  check_v4T.py
  count_constants.py
  freeze.py
  gates_v2.py
  gates_v4.py
  loader.py
  loader_v4T.py
  locked_lib_v2.py
  make_block4a_figures.py
  make_figure.py
  make_report.py
  merge_ideas.py
  method.py
  p2_diagnostic.py
  partB_archive.py
  posthoc_score.py
  probes.py
  rescore_dev_final.py
  robustness_v4T.py
  run_b2plus.py
  run_baselines.py
  run_py.bat
  scorer.py
  step0_check.py
  test_locked_logic_v2_dev_r2.py
  time_methods.py
notebooks/
  01_walkthrough_synthetic.ipynb
  run_notebook.py
pytest.ini
reproduce/
  00_check_environment.py
  01_verify_freeze.py
  02_build_benchmark.py
  03_run_baselines_dev.py
  04_run_methods_dev.py
  05_bootstrap_stats.py
  06_make_tables_figures.py
  repro_lib.py
  run_all.bat
  settings.ini
results/
  dev_final_summary.json
  dev_final_table.csv
  locked_v4_table.csv
  paper_pack/
    FACTS.md
    FACTS_addendum.md
    SOURCE_MAP.md
    T1_benchmark.csv
    T2_dev_scores.csv
    T3_locked_scores.csv
    T4_robustness_v4T.csv
    T5_differences_intervals.csv
    T6_confusion_locked.csv
    T7_posthoc_baselines.csv
    T8_agent_runs.csv
    T9_method_run_times.csv
    confusion_dev_posthoc.csv
    confusion_matrices.csv
    figures/
      C1_leak_history_v2.png
      C2_robustness_v4_vs_v4T_v3.png
      C2_robustness_v4_vs_v4T_v3_numbers.csv
      F1_false_growth.png
      L1_locked_scores_v2.png
      L1_locked_wrong_right_map_v3_local.png
      L1_locked_wrong_right_map_v3_local_numbers.csv
      L2_dev_vs_locked_v2.png
      M1_method_box_diagram_v4_r2.png
      M1_method_box_diagram_v4_r2_label_sources.csv
      P1_crown_side_view_r3.png
      P2_sparse_p95_three_crowns_r4.png
      P3_planted_change_four_ways_r2.png
      P4_concept_summary_vs_matched_r3.png
      P5_title_3d_view_r2.png
      R1_fig_ideas_redrawn_r5.png
      RQ1_panel_r2.png
      RQ1_panel_r2_numbers.csv
      RQ2_panel_r2.png
      RQ2_panel_r2_numbers.csv
      RQ3_panel.png
      RQ3_panel_numbers.csv
      S3_differences_intervals_v3.png
    stats_table.csv
  posthoc_baselines_table.csv
  robustness_v4T_table.csv
scripts/
  build_benchmark_v2.py
  build_truth_v3.py
  build_truth_v4.py
  build_v4T.py
  copy_list.py
  crown_p95.py
  hash_sources_v2.py
  inventory.py
  make_report.py
  noise_v4.py
  nuisance_v3.py
  pilot_lib.py
  planA_config.py
tests/
  conftest.py
  test_bootstrap.py
  test_crown_height.py
  test_freeze.py
  test_scorer.py
  test_smoke_synthetic.py
```

## 12. Changes after review (7 Dec 2026, last check 15:04 -05:00)

- `config_v2.ini` copied from `05_PlanA` byte-identical (`cmp` identical; SHA-256 matches `FREEZE_HARNESS.md`). Before
  copying it was searched, printing counts only, for drive paths, `\Users\`, `/home/`, this PC's user and machine
  name, the laptop user name from `run_py_LAPTOP_ORIGINAL.bat`, `%USERPROFILE%`, e-mail addresses and
  OneDrive/Desktop/Documents: 0 hits each. All nine path values are relative. `reproduce/repro_lib.py` now lists no
  withheld file; `reproduce/01_verify_freeze.py` reports 23 of 23.
- `README.md`: new title; plain names next to code labels in the summary, both results tables and the method list
  (tuned baseline (B2+), agent method 1 (PRIMARY), agent method 2 (SECONDARY)); AI-use statement inserted verbatim;
  `config_v2.ini` added to the repository map; freeze sentence no longer says "present".
- `CITATION.cff`: new title.
- `docs/PUBLISHING_APPROVAL.md`: date slot now `[FILL IN DATE]`.
- `data/README.md`: request text inserted with `[CONFIRM]`; `config_v2.ini` now listed as included; `config.ini`
  still not included (the frozen `scripts/planA_config.py` needs a file of that name at import; a copy of
  `config_v2.ini` should do, untested).
- `REPRODUCE.md`, `docs/locked_run/README.md`: withheld wording removed.
- `archive/README.md`: opening rewritten. It now says everything there is for provenance only and does not run from
  the repository, and no longer says that none of the files produced a reported number (the analysis scripts did).
- `.gitignore` (new): `reproduce/outputs/`, data folders and file types, `config.ini`, `HUMAN_GO.txt`, caches.
  No file meant for the repository matches it.
- Re-run after the changes: tests 18 passed; freeze 23 of 23; step 03 still stops with "data not included" (exit 3).
- No git command was run in this step.

## 13. Phase 2 (git and GitHub, 7 Dec 2026)

- `git init -b main`; `.gitattributes` (`* -text`) added so git stores every file byte-for-byte. Without it, the
  machine's `core.autocrlf = true` would have stored LF line endings for CRLF files such as `harness/loader.py` and
  `final/FREEZE.md`, and a fresh clone would fail the freeze check. After re-staging, the staged bytes of all 23
  frozen files matched the recorded hashes.
- Rule 1 event: that comparison wrote short-lived temporary files to the Windows temp folder (outside
  `08_Repo_Final`) and deleted them.
- Commit author set for this repository only (no global git setting changed).
- First commit `91cb090` pushed to https://github.com/ShahrukhVasaya/GGS662-Agentic-GeoAI-Project (branch `main`).
- Second commit: repository URL added to `CITATION.cff` (`repository-code`) and `README.md`.
