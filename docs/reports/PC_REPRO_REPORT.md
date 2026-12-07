# PC migration check: does this PC reproduce the laptop's DEV results?

3 Dec 2026, 17:21 to 17:31 EST. DEV window W328100_7280750, benchmark version 4, both variants, 4-fold CV by dev_fold.
No new analysis was done. Nothing was computed on LOCKED.

## Verdict: PASS

- Every fold-mean score matches to 4 decimals. In fact all 16 means, all 128 fold values and all 2000 rows of
  `results/dev_final_table.csv` for these 8 methods are bit-identical (max |difference| 0.0; hits and n identical).
- No per-crown prediction changed: 0 of 62,144 out-of-fold rows (8 methods x 2 variants x {all, covered}).
- This holds even though most package versions differ from the laptop (section 2).

## 1. Scores and predictions: laptop against PC

Score: primary score (mean of the three class recalls), mean of 4 folds, all crowns. "Crowns changed": crowns whose
pooled out-of-fold prediction differs from `results/oof_predictions_dev_final.csv` (all crowns; covered-crown rows also
0 everywhere).

| method | variant | laptop score | PC score | difference | largest fold difference | crowns | crowns changed |
|---|---|---|---|---|---|---|---|
| B0 | DENSITY | 0.333333 | 0.333333 | 0 | 0 | 1951 | 0 |
| B0 | DENSITY_LINE | 0.333333 | 0.333333 | 0 | 0 | 1951 | 0 |
| B1 | DENSITY | 0.614209 | 0.614209 | 0 | 0 | 1951 | 0 |
| B1 | DENSITY_LINE | 0.605330 | 0.605330 | 0 | 0 | 1951 | 0 |
| B2 | DENSITY | 0.850612 | 0.850612 | 0 | 0 | 1951 | 0 |
| B2 | DENSITY_LINE | 0.812405 | 0.812405 | 0 | 0 | 1951 | 0 |
| B2+ | DENSITY | 0.889858 | 0.889858 | 0 | 0 | 1951 | 0 |
| B2+ | DENSITY_LINE | 0.848410 | 0.848410 | 0 | 0 | 1951 | 0 |
| B3 | DENSITY | 0.515744 | 0.515744 | 0 | 0 | 1951 | 0 |
| B3 | DENSITY_LINE | 0.519118 | 0.519118 | 0 | 0 | 1951 | 0 |
| B4 | DENSITY | 0.331450 | 0.331450 | 0 | 0 | 1951 | 0 |
| B4 | DENSITY_LINE | 0.337687 | 0.337687 | 0 | 0 | 1951 | 0 |
| PRIMARY (method_frozen) | DENSITY | 0.952251 | 0.952251 | 0 | 0 | 1951 | 0 |
| PRIMARY (method_frozen) | DENSITY_LINE | 0.926968 | 0.926968 | 0 | 0 | 1951 | 0 |
| SECONDARY (method_secondary_frozen) | DENSITY | 0.948349 | 0.948349 | 0 | 0 | 1951 | 0 |
| SECONDARY (method_secondary_frozen) | DENSITY_LINE | 0.923544 | 0.923544 | 0 | 0 | 1951 | 0 |

Unrounded values are in `compare_headline.csv`. Every row of the table comparison is in `compare_table_rows.csv`.
Totals are in `compare_summary.json`. On every crown, the true class and dev_fold also match the laptop's.

## 2. Environment (`env_versions.log`, run through `harness\run_py.bat`)

The laptop column comes from `logs/pip_freeze_raw.txt`. That file gives pandas, geopandas, pyogrio, shapely and pyproj
only as conda build URLs, with no version, so for those the version is taken from `requirements.txt` (written the same
day, 25 Nov, from `pip list --format=freeze`). Neither file records Python. Python is taken from `logs/block2_log.md`,
which says 3.13.18; `logs/build_log.md` says 3.13.13 for the 25 Nov build.

| package | laptop | PC | same? |
|---|---|---|---|
| python | 3.13.18 (block2_log; build_log says 3.13.13) | 3.13.18 | yes (against block2_log) |
| numpy | 2.5.0 | 2.5.5 | **no** |
| scipy | 1.18.0 | 1.18.1 | **no** |
| pandas | 3.0.3 (requirements.txt) | 3.1.2 | **no** |
| scikit-learn | 1.9.0 | 1.9.1 | **no** |
| laspy | 2.7.0 | 2.7.0 | yes |
| geopandas | 1.1.3 (requirements.txt) | 1.2.1 | **no** |
| rasterio | 1.5.0 | 1.5.2 | **no** |
| lazrs (extra) | 0.9.0 | 0.9.0 | yes |
| pyogrio (extra) | 0.12.1 (requirements.txt) | 0.13.0 | **no** |
| shapely (extra) | 2.1.2 (requirements.txt) | 2.2.0 | **no** |
| pyproj (extra) | 3.7.2 (requirements.txt) | 3.8.0 | **no** |
| joblib (extra) | 1.5.3 | 1.6.0 | **no** |
| threadpoolctl (extra) | 3.6.0 | 3.8.0 | **no** |

Of the 8 packages asked about, 6 differ: numpy, scipy, pandas, scikit-learn, geopandas and rasterio. Only Python and
laspy match. On this PC the BLAS is MKL 2026.2 (16 threads). The laptop's BLAS was not recorded. The same harmless
GDAL_DATA warnings appear as on the laptop.

## 3. SHA-256 of the files listed in FREEZE.md (`freeze_check.log`, `sha256sum -c`)

All 9 match: method_frozen.py, primary_imports/common.py, primary_imports/method.py,
method_secondary_frozen.py, secondary_imports/idea_04.py, idea_03.py, idea_02.py, method.py and baselines.py.

`harness/run_py.bat` is **not** listed in FREEZE.md, so its edit today (the PLANA path now uses %USERPROFILE%) is
outside the freeze check. It is the expected change; the original is `run_py_LAPTOP_ORIGINAL.bat`.

harness/method.py and harness/baselines.py also still equal their frozen copies (e39cc6... and 31149031...). This
matters because the audit (check 5c) found that these harness copies are the ones actually imported at run time.

## 4. How the re-score was run (`repro_pc.py`, log `repro_pc.log`)

- `repro_pc.py` calls `make()` from `harness/rescore_dev_final.py`, so modules are imported in the same order. Its body
  is a copy of that file's `one()`.
- Each method runs in its own process, as on the laptop.
- Outputs go only to `logs/pc_migration/parts/`. `rescore_dev_final.py` was not run, because it would have overwritten
  `logs/block4a/rescore_parts/` and `results/`.
- **One deliberate difference: the key files are read DEV-only.** `loader.load_truth` and `loader.nuisance` read all
  of `key_v4/truth.csv` and `key_v3/nuisance.csv` and then filter to DEV (audit, check 3, caveat). That would have
  loaded the LOCKED truth rows, so both functions were replaced in-process by readers that keep only the header and the
  lines whose first field is the DEV window id; no other row is parsed or kept. The bytes are still read from disk by
  the file reader. Methods and harness code are unchanged, and the result being bit-identical shows the replacement
  made no difference.
- No file outside `logs/pc_migration/` was created or modified. `find -newermt 17:21` shows only the `logs/` folder
  timestamp, from adding this subfolder. No `__pycache__` was written. No HUMAN_GO.txt, LOCKED_* or locked_v4_* file
  exists.

## 5. Does the locked run save per-crown predictions? No

Read as text only; not run or imported.

- `locked_lib.fit_predict_score` (L153-171) builds, for each method and variant, a per-crown DataFrame:
  `treeID, true_class, true_change_pct, pred`, for all and for covered crowns, in `res[sub]["pred"]`.
- `rows_for` (L174-185) writes only aggregate rows: primary, the breakdown tables and coverage. These go to
  `results/locked_v4_table.csv`.
- `results/locked_v4_summary.json` (run_locked_once.py L78-80) holds only the scores and the fitted params.
- So the per-crown predictions are computed and then thrown away. No file has treeID, method, variant and predicted
  class for LOCKED.
- **If that file is wanted, the script must change before HUMAN_GO**, because it can run only once. Not done here; it
  is outside this task.

## Files in this folder

env_versions.py/.log, freeze_expected.sha256, freeze_check.log, repro_pc.py, repro_pc.start, repro_pc.log,
parts/ (8 x .csv/.oof.csv/.json), compare_pc.py, compare_pc.log, compare_headline.csv, compare_table_rows.csv,
compare_summary.json, PC_REPRO_REPORT.md.
