# How to reproduce

Every step is a numbered script in `reproduce/`. Each one says at the top what it does, what it reads and writes, and
how long it takes; prints a short note per sub-step; checks its inputs and outputs with `assert`; and prints a
"Checks passed" line. Settings (seeds, resamples, block size, tolerances) are read from `reproduce/settings.ini`,
never written twice. The scripts import the frozen code; they do not copy or change it.

## 1. Platform and environment

Tested on Windows 11 with Miniconda. `harness\run_py.bat` (from the project) runs
`%USERPROFILE%\miniconda3\envs\planA\python.exe` with the environment's DLL folders on PATH; without them numpy BLAS
calls crashed on the project PC. If your Miniconda is elsewhere, use the Linux and macOS form below.

```
conda env create -f environment.yml
```

Linux and macOS (untested): everywhere below, replace `harness\run_py.bat -B` with `conda run -n planA python -B` and
use `/` in paths, for example `conda run -n planA python -B reproduce/00_check_environment.py`. `run_all.bat` is
Windows only; run the steps one by one instead.

Run every command from the repository root. `-B` stops Python from writing `__pycache__` folders.

## 2. Without the data

| step | command | what it does | expected |
|---|---|---|---|
| 00 | `harness\run_py.bat -B reproduce\00_check_environment.py` | compares every pin in `environment.yml` with the installed version | every pin matches; "Checks passed" |
| 01 | `harness\run_py.bat -B reproduce\01_verify_freeze.py` | SHA-256 of every file in `final/FREEZE.md` and `final/FREEZE_HARNESS.md`, the byte-identical copies the locked guard requires, and the guard state; read only | every frozen file matches (none withheld); guard finished; "Checks passed" |
| tests | `harness\run_py.bat -B -m pytest` | scorer, crown P95, bootstrap, freeze, synthetic smoke test | all pass |
| notebook | `harness\run_py.bat -B notebooks\run_notebook.py notebooks\01_walkthrough_synthetic.ipynb` | re-executes the synthetic walkthrough and saves it with outputs | every step prints "Checks passed" |
| 06 | `harness\run_py.bat -B reproduce\06_make_tables_figures.py` | cross-checks the published aggregate tables against each other, then writes the evidence table and two figures to `reproduce/outputs/` | "Checks passed" twice; the table matches `README.md` |

Steps 02-05 stop without the data with "data not included, see data/README.md" and exit code 3.

## 3. With the data

`config_v2.ini` is included. Put the data where its paths point and add `config.ini`, as `data/README.md` describes.
Then:

| step | command | what it does | checks |
|---|---|---|---|
| 02 | `harness\run_py.bat -B reproduce\02_build_benchmark.py` | runs the original builders in `scripts/` in order: source hashes, benchmark version 2, truth versions 3 and 4, robustness set v4T. It builds the files of both windows; it scores nothing. Skips if the benchmark is already built. | config has one DEV and one LOCKED window; every output folder exists |
| 03 | `harness\run_py.bat -B reproduce\03_run_baselines_dev.py` | B2+ on the DEV window, 4-fold cross-validation by `dev_fold`, both variants | crown and class counts equal `T1_benchmark.csv`; DEV and LOCKED windows do not overlap (from the config; no locked file is read); shuffled-label control near 1/3; scores equal `T2_dev_scores.csv` |
| 04 | `harness\run_py.bat -B reproduce\04_run_methods_dev.py` | PRIMARY and SECONDARY on the DEV window, each in its own process, as `final/FREEZE.md` requires | as step 03 |
| 05 | `harness\run_py.bat -B reproduce\05_bootstrap_stats.py` | paired spatial block bootstrap (settings of `docs/STATS.md`) of PRIMARY − B2+ and SECONDARY − B2+ on the DEV out-of-fold predictions of steps 03-04 | pooled scores equal the DEV confusion matrices in `confusion_matrices.csv`; same seed gives the same interval; shuffled-label control near 1/3 |
| 06 | as above | | |

Step 05's DEV intervals are new: the paper reports intervals for the locked window and for v4T
(`docs/STATS.md`), which need per-crown predictions that are not published.

Outputs of steps 03-06 go to `reproduce/outputs/`. The `*_oof.csv` files there hold per-crown predictions and are for
local use only.

`reproduce\run_all.bat` runs 00 and 01 (both must pass), then 02-06 in order, skipping a step that reports missing
data and stopping at any other failure.

## 4. The locked test

The locked window was scored once, on 3 December 2026 (started 19:24:04 -0500, finished 19:31:50 -0500;
`results/paper_pack/FACTS.md`, facts 43-44), by `final/run_locked_once_v2.py`. The script is blocked from running
again by design: it refuses unless a person has created `final/HUMAN_GO.txt`, and it refuses whenever
`final/LOCKED_DONE.txt` exists, which it does. There is no reproduction step for it, and the locked data are not
included. Its outputs are in `results/paper_pack/` (`T3_locked_scores.csv`, `T5_differences_intervals.csv`,
`T6_confusion_locked.csv`) and in `docs/locked_run/`, which also describes the five checks the guard makes.

## 5. Where each published number comes from

`results/paper_pack/FACTS.md` lists every reported number with its source file, and
`results/paper_pack/SOURCE_MAP.md` gives the location of each source in this repository. The scripts that wrote the
published tables and figures are in `archive/analysis_scripts/` for reference.
