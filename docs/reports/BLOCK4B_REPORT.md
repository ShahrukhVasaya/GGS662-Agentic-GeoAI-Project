# Block 4b report: revised locked script and v4T robustness check

3 Dec 2026, on the PC (Python 3.13.18; packages in logs/pc_migration/env_versions.log). DEV only.
- Nothing was computed on LOCKED.
- final/run_locked_once.py and final/run_locked_once_v2.py were not run.
- No HUMAN_GO.txt exists.
Every step, with times, is in logs/block2_log.md under "Block 4b".

## 1. Results

**Part A, the revised locked script: done, and its DEV test is exact.**
- New: `final/run_locked_once_v2.py`, `harness/locked_lib_v2.py` and `final/FREEZE_HARNESS.md`.
- Fit on DEV folds 1–3 and scored on fold 4, all 8 methods × 2 variants reproduce the cross-validated fold-4 values
  exactly: 32/32, all and covered crowns.
- The prediction file the test wrote equals the fold-4 rows of `results/oof_predictions_dev_final.csv`: 32/32
  prediction sets.

**Part B, the robustness check: by the pre-declared reading, the PRIMARY's advantage over B2+ does not hold** when
LOSS is made by removing the top of the crown.

| DENSITY, Test 1 (transfer: fit on v4, predict v4T) | score |
|---|---|
| PRIMARY (method_frozen, run 2 idea_04) | 0.8173 |
| B2+ | 0.8887 |
| PRIMARY − B2+ | **−0.0714** → below 0: advantage does not hold |
| SECONDARY (method_secondary_frozen, run 3 idea_08), for information | 0.9244 |

- All of the PRIMARY's loss is in LOSS recall: 0.980 on v4, 0.577 on v4T Test 1, and 0.110 on LOSS > −30 %.
- Its NONE and GROWTH predictions are unchanged.
- Per the plan, the frozen methods, the selection and the LOCKED plan do not change. Full detail is in
  `results/ROBUSTNESS_REPORT.md`.

**Part C, the auditor: PASS WITH CONCERNS.** Its report is appended unedited in section 6.

## 2. Part A: final/run_locked_once_v2.py and harness/locked_lib_v2.py

The old `run_locked_once.py` and `locked_lib.py` are unchanged. v2 keeps every guard: HUMAN_GO, LOCKED_DONE,
LOCKED_STARTED, the FREEZE.md hashes and no overwrite. It adds:

| brief item | how |
|---|---|
| a. per-crown predictions | `results/locked_v4_predictions.csv`: treeID, variant, method, role, predicted_class, true_class, true_change_pct, epoch1_returns (returns ≥ 1.3 m), covered |
| b. harness hash check | `final/FREEZE_HARNESS.md`, 13 files. It holds the brief's 7 plus the 4 `scripts/` modules the loader imports, `config_v2.ini` (window roles and paths), and `final/FREEZE.md` itself, so FREEZE.md can no longer be edited together with a frozen file. Also, after the methods load, every module loaded from inside 05_PlanA must be listed in FREEZE.md or FREEZE_HARNESS.md with a matching hash. |
| c. identical copies | harness/method.py = both frozen method.py copies; harness/baselines.py = the frozen baselines.py |
| d. nothing shown early | everything is computed in memory with nothing printed. Then the three outputs are written (exclusive create), then LOCKED_DONE.txt, then the scores are printed. |
| e. versions | Python and 13 package versions in `locked_v4_summary.json` |
| f. guards at the lowest level | `_load_pair_any`, `_load_truth_any`, `nuisance_any` and `locked_window` each call the full go check for any non-DEV window |

v2 also reads `key_v4/truth.csv` and `key_v3/nuisance.csv` line by line and keeps only the requested window's
lines. The old loader read them whole.

**Old script refuses after v2 (step 2, confirmed by reading).**
- Both use the same `final/LOCKED_STARTED.txt`, `final/LOCKED_DONE.txt` and `results/locked_v4_table.csv` /
  `locked_v4_summary.json`.
- v2 writes STARTED (exclusive create) before any LOCKED access. The old script then refuses at its STARTED check
  (L45–46), and after completion also at DONE (L43–44) and at its output check (L52–54).
- v2 refuses if the old script ran first.
- **The old script could still be run first** once HUMAN_GO exists. Only `final/run_locked_once_v2.py` should be run.

**DEV test (step 3)** (`harness/test_locked_logic_v2_dev_r2.py`; output `logs/block4b/test_v2_run3_full/`):
- It runs the same path as v2 (`run_all` → `build_outputs` → `write_outputs`).
- All 32 scores are exact and all 32 prediction sets are equal.
- v2's DEV loaders return exactly the harness loader's arrays and truth.
- Every guard refuses or passes as required:
  - with no HUMAN_GO;
  - when the DEV window is relabelled LOCKED, at each low-level loader;
  - against scratch copies with one changed byte in a frozen file, a harness file, FREEZE.md, the v2 script, or a
    frozen baselines copy.
- Every loaded project module is listed and matching.

**Failed runs, kept.**
- Run 1 (`test_v2_run1_noFH`) was a planned pre-run before FREEZE_HARNESS.md existed; its logic all passed.
- Run 2 (`test_v2_run2_full`) exited 1 because of a bug in the test's own pass/fail bookkeeping: "tampered" is a
  substring of "untampered". Every equality and guard result in it was correct.
- Run 3 used a corrected copy (`_r2.py`, one line changed) and passed.

## 3. Part B: v4T and the two tests

**Plan.** `final/ROBUSTNESS_PLAN.md`, written 18:09:44, verbatim from the brief, before any v4T code or file. The
auditor confirmed it is older than all 54 v4T files.

**Data** (`scripts/build_v4T.py`, `harness/loader_v4T.py`). Same as v4 except the LOSS edit:
- For each LOSS crown, every return above a cut height is deleted. The cut is chosen on the truth's u-scaled
  full-density heights so the remaining P95 is closest to the target. The cut lies between distinct heights, and
  ties go to deleting less.
- epoch2 = the v2 epoch2 draw, with LOSS-crown points at their unedited height and minus the deleted points.
- Noise: v4's exact per-point values. Only LOSS-crown points newly above 0.5 m get noise from new seeds
  (662941/662942).
- `harness/check_v4T.py` confirms that epoch1 is identical to v4, every epoch2 point outside LOSS crowns is
  identical and in order, and no LOSS return lies above its cut.

**Targets not reached (decision rule): 54 of 293 LOSS crowns** miss by more than 1 percentage point. All are kept,
with the realised change recorded.
- By target: −60 %: 43; −40 %: 10; −20 %: 1.
- 44 of the 54 have a target below the 1.3 m floor. Every return ≥ 1.3 m is deleted, giving −100 %, the v2/v3
  convention. v4 had 32 such crowns.
- The other 10 have too few returns for a finer cut. v4 itself had 108 crowns more than 1 pp off target.

**Scores** (mean of 4 folds, all crowns):

| method | DENSITY T1 | DENSITY T2 | DENSITY v4 | DENSITY_LINE T1 | DENSITY_LINE T2 | DENSITY_LINE v4 |
|---|---|---|---|---|---|---|
| B1 | 0.6220 | 0.6220 | 0.6142 | 0.6199 | 0.6199 | 0.6053 |
| B2 | 0.8625 | 0.8618 | 0.8506 | 0.8230 | 0.8228 | 0.8124 |
| B2+ | 0.8887 | 0.8880 | 0.8899 | 0.8499 | 0.8497 | 0.8484 |
| B3 | 0.5220 | 0.6364 | 0.5157 | 0.5148 | 0.6421 | 0.5191 |
| PRIMARY | 0.8173 | 0.8619 | 0.9523 | 0.8002 | 0.8234 | 0.9270 |
| SECONDARY | 0.9244 | 0.9408 | 0.9483 | 0.9040 | 0.9112 | 0.9235 |

Confusion matrices, per-class and change-bin recalls: `results/ROBUSTNESS_REPORT.md`. Tables:
`results/robustness_v4T_table.csv` and `results/robustness_v4T_predictions.csv`.

## 4. Deviations

1. **Test bookkeeping bug** (section 2). Run 2 was kept as a failed run, and a corrected copy was written as a new
   file.
2. **18:27, a stray `python -`.** A shell command for collecting report numbers contained a bare interpreter outside
   `run_py.bat`, waiting on stdin. It ran no code and was killed. The commands after it in the chain never ran.
   Disclosed at the time.
3. **Not noticed by me; found by the auditor:**
   - **17:49:48:** an `ls benchmark_v2/*` listed the LOCKED window's folder and its two subfolder names. No file in
     it was opened.
   - **18:09:52:** `python3 --version` ran a bare interpreter outside run_py.bat. No code ran.
   Both are now in the log. Neither affects any result.
4. **Scope beyond the brief, all stricter.** FREEZE_HARNESS.md also covers the scripts/ modules, config_v2.ini and
   FREEZE.md. There is a check that every loaded project module is hash-listed. v2 reads key files by window lines.
5. **v4T below-floor convention.** For the 44 LOSS crowns whose target lies below 1.3 m, top removal leaves nothing
   ≥ 1.3 m (−100 %), rather than the nearest reachable change. The auditor notes the nearest cut would miss by about
   8 pp on average. These 44 crowns are easy LOSS cases for every method, so this choice does not explain the
   PRIMARY's drop, which is concentrated in LOSS > −30 % (11/100).

## 5. Before HUMAN_GO (for the human)

- **Run only `final/run_locked_once_v2.py`.** The old script is still runnable, has the weaker guards, and would use
  up the single LOCKED run.
- Auditor concerns that remain open (section 6, check 1):
  - project modules are imported before their hashes are checked;
  - run_py.bat and `__pycache__` are not hashed;
  - all methods run in one process.
  None of these is a current violation, and the DEV test reproduced every value in one process.
- **The robustness result does not change the frozen selection or the LOCKED plan,** as fixed in the plan. It does
  mean the PRIMARY's DEV advantage depends on LOSS looking like whole-crown scaling. If the LOCKED truth was built the
  same way as v4 (v2 LOSS scaling), LOCKED cannot test this.

## 6. Auditor findings (added unedited: byte copy of logs/auditor_block4b/AUDIT.md)

# Auditor report: Block 4b

Written by the independent auditor sub-agent (Claude), 2026-12-03 18:37 -0500. I read code as text, recomputed results from files, and scanned the session transcript. I opened no LOCKED file. I did not run either run_locked_once script, and I created no HUMAN_GO, LOCKED_STARTED or LOCKED_DONE file. I wrote only inside logs/auditor_block4b/. Python ran only through `harness\run_py.bat -B`.

Scripts I wrote and their outputs (all in logs/auditor_block4b/):
- a3_check_fold4.py -> a3_check_fold4.log (check 3: fold-4 scores and predictions)
- a5_truth_recompute.py -> a5_truth_recompute.log, a5_truth_recompute.csv (check 5: v4T truth for 50 crowns)
- a6_compare_v4.py -> a6_compare_v4.log (check 6: v4T truth vs v4, miss counts)
- a7_transcript_scan.py -> a7_transcript_scan.log, a7_tool_index.txt (every Block 4b tool call), a7_hits.txt (pattern hits), a7_goal.txt (the human's BLOCK 4b GOAL text)
- a7_dump_calls.py -> a7_calls.txt (full input and result of 11 selected tool calls)
- Shell checks (sha256sum, cmp, stat, find) are quoted below. They read only DEV paths. benchmark* folders were pruned in every `find`.

## 1. Guard order in run_locked_once_v2.py / locked_lib_v2.py: PASS WITH CONCERNS

Order in final/run_locked_once_v2.py `main()`:
1. Lines 45-53: HUMAN_GO.txt must exist. LOCKED_DONE.txt must be absent. LOCKED_STARTED.txt must be absent. locked_v4_table.csv, locked_v4_predictions.csv and locked_v4_summary.json must all be absent. These are plain file tests, run before any project import.
2. Lines 55-58: `verify_hashes` checks FREEZE.md, all 9 files. `verify_harness_hashes` checks FREEZE_HARNESS.md: all 13 files, and the 13 HARNESS_REQUIRED entries must be listed. `verify_identical` checks harness/method.py == primary_imports/method.py, harness/method.py == secondary_imports/method.py, and harness/baselines.py == secondary_imports/baselines.py.
3. Lines 59-60: the 8 methods are loaded, then `verify_loaded_modules` runs. Every sys.modules entry whose file is inside 05_PlanA must be listed in FREEZE.md or FREEZE_HARNESS.md, with a matching hash.
4. Line 61: LOCKED_STARTED.txt is written with exclusive create (`"x"`). Only after this is any data loaded (line 65 onward).

The low-level loaders are guarded. `_load_pair_any` (line 224), `_load_truth_any` (253) and `nuisance_any` (216) each call `_guard(window)`. For any window whose config role is not DEV, `_guard` calls `assert_go`, which re-checks HUMAN_GO, LOCKED_DONE and all four hash checks. `locked_window()` (263) calls `assert_go` unconditionally. Key files are read with `_window_csv`, which keeps only the requested window's lines.

Output order:
- `run_all` and `build_outputs` print nothing.
- `write_outputs` creates all three files with exclusive create (lines 355-365).
- LOCKED_DONE.txt is then written with `"x"` (run script line 77).
- Only then are scores printed (lines 80-83).

Contents:
- `predictions_frame` (lines 323-330) writes treeID, variant, method, role, predicted_class, true_class, true_change_pct, epoch1_returns (`crown_info` n_epoch1) and covered. This meets the brief.
- `package_versions()` records Python, the executable and 13 packages into the summary json (run script line 72). The DEV test's test_summary.json contains them.

Interaction with the old script:
- Both scripts use the same final/LOCKED_STARTED.txt and LOCKED_DONE.txt.
- The old final/run_locked_once.py checks DONE (line 43) and STARTED (line 45) before anything else. Once v2 has written STARTED, the old script refuses. This holds whether v2 finished or crashed.
- The reverse also holds: v2 refuses if the old script ran first.

What is new compared with the unchanged run_locked_once.py and locked_lib.py:
- The old script prints each score as soon as it is computed (line 81).
- The old script writes no per-crown predictions and no package versions.
- The old script does not check harness hashes or the identical copies.
- The old script writes STARTED with a plain write, not exclusive create.
- In the old code, `_load_pair_any` and `_load_truth_any` are unguarded. Only the wrappers `load_locked_pair` and `load_locked_truth` call `assert_go`.
- The old `_load_truth_any` and `L.nuisance` read key_v4/truth.csv and key_v3/nuisance.csv whole, including LOCKED rows.
v2 fixes all of these.

Concerns (none breaks the guard order):
- a. **The old script can still be run first.** final/run_locked_once.py is still present and runnable. If a human creates HUMAN_GO.txt and runs it instead of v2, LOCKED is scored once with the weaker guards: no harness hashes, scores printed mid-run, no prediction file. After that, v2 refuses. The human should run only `final/run_locked_once_v2.py`. FREEZE_HARNESS.md does not list the old script.
- b. **Project code runs before its hash is checked.** `import locked_lib_v2` (line 54) executes locked_lib_v2.py, loader.py, scorer.py, method.py and the four scripts/ modules before their hashes are checked (line 56). A tampered file would be caught by the check unless the tampering also disabled the check. Hashing the files with hashlib before importing them would close this gap.
- c. **`verify_loaded_modules` misses later imports.** It runs once, before the data is loaded. Modules imported lazily later are not checked. I found only third-party lazy imports (`sklearn.ensemble` in baselines.py:140; `scipy.spatial` in primary_imports/common.py:25,117,194), so no project module escapes the check. Third-party packages are not hashed; their versions are recorded.
- d. **One process instead of two.** FREEZE.md says to "Run each [frozen method] in its own Python process". v2, like the old script, runs all 8 methods in one process. The `method` and `baselines` modules then resolve to whichever copy loads first; all copies are byte-identical, which `verify_identical` checks. Pairs are kept alive for the id(pair) caches. The DEV test reproduced every fold-4 value exactly in one process (check 3), so in practice this is fine.
- e. **No STARTED check inside the loaders.** `assert_go` in the low-level loaders does not check LOCKED_STARTED. This is by design: STARTED exists during the real run. It means a helper called outside run_locked_once_v2.py, with HUMAN_GO present and DONE absent, could load LOCKED without writing STARTED.
- f. **The harness loader itself is still unguarded.** harness/loader.py `load_pair` and `load_truth` refuse non-DEV roles. `L.nuisance` has no role check and reads nuisance.csv whole. v2 does not use it.

## 2. FREEZE_HARNESS.md hashes: PASS WITH CONCERNS

- I recomputed all 13 SHA-256 values with sha256sum. All 13 match: harness/loader.py, scorer.py, locked_lib_v2.py, b2plus.py, baselines.py, method.py; final/run_locked_once_v2.py; scripts/planA_config.py, crown_p95.py, nuisance_v3.py, noise_v4.py; config_v2.ini; final/FREEZE.md.
- FREEZE_HARNESS.md itself hashes to 8a78001b...988bbd, which equals the value in logs/block2_log.md (Block 4b, 17:59:34).
- I checked all 9 FREEZE.md hashes with `sha256sum -c`: all OK.
- `cmp` shows harness/method.py and baselines.py are byte-identical to the 3 frozen copies.
- Transcript (22:59:33Z): the file was generated by a sha256sum loop, behind `test ! -e`.

Coverage: I listed every project import at run time. loader imports planA_config, crown_p95, nuisance_v3 and noise_v4. b2plus imports baselines and method. baselines and scorer import method. The frozen files import from final/*_imports, which are covered by FREEZE.md. Every one of these is listed. Nothing else in 05_PlanA is imported.

Small gaps, none used to compute anything:
- harness/run_py.bat (the launcher) is not hashed.
- FREEZE_HARNESS.md cannot hash itself. Its hash is in a log file that is not checked by code.
- scripts/__pycache__ holds crown_p95 and planA_config .pyc files from 2026-11-25. The hash check covers the .py files only. Python ignores a stale .pyc, but a crafted .pyc with matching metadata would not be caught.
- The old run_locked_once.py is not listed (see 1a).

## 3. DEV test of v2: PASS

Run-2 failure reason: confirmed.
- `diff` of test_locked_logic_v2_dev.py vs _r2.py shows exactly 3 changes: the docstring header, `SELF_REL`, and line 204 -> 207 (`must_refuse` now excludes keys containing "untampered").
- Run 2's log shows every equality True and every guard correct. The three `verify_harness_hashes_scratch_untampered_*` checks returned "did NOT refuse", which is correct. The old substring rule counted them as must-refuse, so `ALL PASS (logic): False`, and the run exited 1 at 18:04:27.
- Run 2 and run 3 test_predictions.csv and test_table.csv are byte-identical (`cmp`).
- Run 3: `ALL PASS: True`, exit 0 at 18:09:33.

Independent recomputation (a3_check_fold4.log; test_result.json was not used):
- **Scores: 32/32 equal exactly (`==`).** That is 8 methods x 2 variants x {all, covered}. Each value in logs/block4b/test_v2_run3_full/test_summary.json equals the `primary_fold`/`fold4` value in results/dev_final_table.csv. I also recomputed each score from test_predictions.csv as the mean of the 3 class recalls; it agrees within 1e-12.
- **Predictions: 32/32 sets equal.** For every method x variant, the subset "all" rows match the dev_fold==4 rows of results/oof_predictions_dev_final.csv. The covered==True rows match subset "covered". treeIDs, predicted class, true class and true_change_pct all match.
- The file has 8,720 rows and columns treeID, variant, method, role, predicted_class, true_class, true_change_pct, epoch1_returns, covered.

Concern: the test runs the locked_lib_v2 functions (`run_all` -> `build_outputs` -> `write_outputs`) but not `run_locked_once_v2.main()`. The order inside `main()` (STARTED -> compute -> write -> DONE -> print) is verified by reading only (check 1). This is by design, since main() needs HUMAN_GO.

## 4. ROBUSTNESS_PLAN.md written before any v4T file: PASS

Creation (birth) and modification times, EST:
- final/ROBUSTNESS_PLAN.md: born 18:09:44.385, modified 18:09:44.394.
- The earliest v4T item is scripts/build_v4T.py, born 18:12:34.533.
- Then logs/build_v4T/seeds.csv 18:12:45, key_v4T/full_deleted_index.npy 18:12:50 and benchmark_v4T 18:12:50.
- Then harness/loader_v4T.py and check_v4T.py 18:13:37, robustness_v4T.py 18:14:31.
- Then results/robustness_v4T_* 18:26:43, and logs/block4b/robustness* 18:14:41-18:27:07.
- All 54 v4T files and folders I listed are newer than the plan.

Transcript order:
- 23:09:44Z: the plan is written with `test ! -e ... && cat >`, right after test run 3 passed (18:09:33). This follows the rule "do not start Part B unless the DEV test is exact".
- 23:12:34Z: the first v4T tool call writes scripts/build_v4T.py.
- No earlier Block 4b tool call creates or reads any v4T path.
- build_v4T.py also refuses to run if the plan file is missing (line ~102).

Plan text:
- The 7 bullets match the human's BLOCK 4b GOAL item 4 byte for byte (`diff` of a7_goal.txt lines 20-26 vs the plan's bullets: no difference).
- The plan carries a timestamp (2026-12-03 18:09:44 -0500).
- The extra decision-rule paragraph is quoted from the brief's DECISION RULES.
- The SHA-256 is 86682c66...4b2, matching logs/block2_log.md.
- The text is internally consistent: Test 1 is the main test, and the reading rule applies to DENSITY Test 1 with thresholds +0.02 and 0.

## 5. v4T truth recomputed for 50 crowns: PASS WITH CONCERNS

Sample: seed 20261203; 35 LOSS + 15 others (14 NONE, 1 GROWTH).

My own code path (a5_truth_recompute.py):
- My own DTM cell lookup, Z-scale rounding and u-scaling. Only DEV lines of key_v3/nuisance.csv were read.
- I reused only `crown_p95.label_grid` and `assign`.
- My own cut search: brute force with `np.percentile(..., 'linear')` over every allowed prefix, ties to the larger k.
- My own deletion and P95.
- Inputs: key_v2 full_before/full_after, benchmark_v2 DEV crowns.gpkg and dtm.tif.

Results:
- **Truth: 50/50 rows match key_v4T/truth.csv in both variants.** Max |diff| of p95_full_before_m and p95_full_after_m is 1.8e-15. true_change_pct differs by 0. below_floor_after is equal for all.
- **Cuts:**
  - 28 of the 35 LOSS crowns use the "cut" rule. My closest-to-target cut equals loss_edits.csv `cut_height_m` for all 28 (max |diff| 0).
  - The other 7 use the below-floor rule, in agreement with the build. The rule is the same for all 35.
- **Deleted points:** my deleted set equals the crown's points in key_v4T/full_deleted_index.npy for all 50 crowns. Non-LOSS crowns have no deleted points.
- **epoch2:** in benchmark_v4T/W328100_7280750/{DENSITY, DENSITY_LINE}/epoch2.laz, the 35 sampled LOSS crowns (27,470 and 27,438 points) have **0 returns above the cut**. For below-floor crowns there are 0 returns >= 1.3 m. Heights are on the same pre-noise u-scaled scale.

Concerns:
- **"Closest to target" does not hold for below-floor crowns.** When the target P95 T is below 1.3 m, the build deletes every return >= 1.3 m, which gives -100 %. This follows build_v4T.py's docstring and the v2/v3 below-floor convention, but it is not the closest achievable change. Keeping only the lowest return >= 1.3 m gives a P95 of about 1.3 m. For the 44 below-floor crowns, that cut would miss the target by about 7.6 pp on average (max 30.3; 2 would be within 1 pp). The -100 rule misses by 40-60 pp. This makes those 44 crowns extreme LOSS cases. It is disclosed, but the human should know that v4T's -60 % group includes 37 crowns at -100 %.
- **Some cut-rule crowns stay far from target.** Example: crown 198 (target -40) realised -14.73 % with 3 points deleted. This is a genuine property of its height distribution: my brute-force search agrees it is the closest allowed cut.

## 6. v4T crown set, classes, folds and targets equal v4: PASS

a6_compare_v4.log; DEV lines only:
- 3,902 rows in both files, with the same columns.
- For DENSITY and DENSITY_LINE: the same 1,951 crowns. true_class, dev_fold and target_change_pct are equal to v4 (`Series.equals`). Classes: NONE 1365, LOSS 293, GROWTH 293.
- Non-LOSS rows: every column except n_returns_epoch2 and n_returns_any_epoch2 is identical to v4. I did not compare those two.
- `cmp` shows benchmark_v4T DEV crowns.gpkg, dtm.tif and epoch1.laz byte-identical to benchmark_v2 for both variants.
- benchmark_v4T contains only W328100_7280750.

LOSS crowns missing the target by more than 1 pp:
- **54 of 293** in each variant (target -60: 43, -40: 10, -20: 1). This equals the `target_missed` column.
- **44 of the 54 are below the floor**; below_floor_after totals 44.
- v4 for comparison: 108 missed, 32 below the floor.
- The 10 misses not below the floor realised -63.65, -58.86, -58.73, -58.49, -57.38, -38.75, -38.30, -25.71, -18.82 and -14.73 %.
- This matches the claim (54, of which 44 below the floor).

## 7. No LOCKED file opened; code review; changed files: PASS WITH CONCERNS

Code review: which windows each new script can reach, and how key files are read.
- harness/locked_lib_v2.py: any window, but non-DEV needs `assert_go`. Key files are read line by line (`_window_csv`).
- test_locked_logic_v2_dev.py and _r2.py: DEV only. `L.nuisance` and `L.load_truth` are replaced with DEV line readers before `L.load_pair` and `L.load_truth` are called. Guards are tested by relabelling DEV as LOCKED. Tamper tests use temp-dir copies only.
- harness/loader_v4T.py: DEV only (`_dev()` checks the role). Reads benchmark_v4T and key_v4T only; nuisance via `nuisance_any`, truth via `_window_csv`.
- harness/check_v4T.py and robustness_v4T.py: DEV only, via `K._load_pair_any(dev)`, `K._load_truth_any(dev)` and loader_v4T. robustness_v4T imports rescore_dev_final but uses only `R.make` (method loading), not its whole-file loaders. key_v4T/loss_edits.csv is read whole, but it is a DEV-only file.
- scripts/build_v4T.py: the window is hard-coded to W328100_7280750, and the build stops unless its config role is DEV. key_v4/truth.csv and key_v3/nuisance.csv are read with `window_csv` (DEV lines). Other inputs are DEV key_v2 and benchmark_v2 paths.
- logs/block4b/robustness_tables.py: reads results files only (DEV).
- logs/pc_migration/*.py: from Block 4a/PC migration, before Block 4b. repro_pc.py patches the loader to DEV-only line readers; compare_pc.py and env_versions.py read no key data.
- No script names W327600 except noise_v4.py's seed table, which is pre-existing and frozen.

Transcript scan: Block 4b starts at 22:49:42Z (17:49:42 EST). There are 38 tool calls and 23 pattern hits (a7_hits.txt). Judgement of each:
- **"W327600": 2 hits.**
  - 22:49:48Z: `cat config_v2.ini | grep -v "W327600"` (a filter pattern), and `ls benchmark_v2/*`. The `ls` **listed the LOCKED directory benchmark_v2/W327600_7280500**, showing its two subfolder names (DENSITY, DENSITY_LINE). This is a directory listing, not a file open, and no data was read. It is still a touch of a LOCKED path, and it was not disclosed. Minor.
  - 23:30:54Z: my own brief.
- **HUMAN_GO / run_locked_once / LOCKED_STARTED|DONE: 17 hits.** All are text: the docstrings and code of the new files being written, log text, the FREEZE_HARNESS.md header, a `grep -n` over the two scripts' source (22:54:51Z), and my brief. Neither run script was executed. No HUMAN_GO, LOCKED_STARTED, LOCKED_DONE or locked_v4_* file exists anywhere (find, benchmark* pruned).
- **"python -c": 1 hit**, in my brief only.
- **Bare python: 3 hits.**
  - **23:27:19Z (18:27:19 EST), disclosed.** The command was a chain: `cat ... | head; grep ...; python - 2>/dev/null; awk ...; awk ...; wc -l ...; grep -c ",-100.0," key_v4T/truth.csv; awk ... loss_edits.csv; head -3 loss_edits.csv`. `python -` waited on stdin with no input. The tool moved the command to the background after 120 s. TaskStop killed it at 23:29:24Z (18:29:24 EST). The task's output file shows only the first two commands' output, then "[killed]". No code was given to the interpreter, and the commands after it never ran. The files they would have read are DEV-only results and key_v4T files anyway. The disclosure is accurate.
  - **23:09:52Z (18:09:52 EST), not disclosed.** `python3 --version 2>/dev/null` ran a bare interpreter outside run_py.bat and printed "Python 3.13.13". That is not the planA env, which is 3.13.18. No code was run and no file was read, but it breaks the same rule and is not in the log.
  - 23:29:30Z: log text describing the deviation.
- Other: the 23:09:52Z command also ran `grep "^W328100_7280750,DENSITY," key_v4/truth.csv`, which keeps DEV lines only, as allowed.
- The Block 4b Write calls created only new files: locked_lib_v2.py, run_locked_once_v2.py, test_locked_logic_v2_dev.py, build_v4T.py, loader_v4T.py, check_v4T.py, robustness_v4T.py, robustness_tables.py and ROBUSTNESS_REPORT.md. FREEZE_HARNESS.md, ROBUSTNESS_PLAN.md and the r2 test were written by shell behind `test ! -e`. There were no Edit calls. Every write to logs/block2_log.md was `cat >>`.

Files changed since 2026-12-03 17:49 (find with benchmark* pruned, then stat):
- The only pre-existing file that changed is **logs/block2_log.md** (born 2026-11-29, modified 18:30:58). Its Block 4b part is appended at the end.
- Folder mtimes changed (., final, harness, logs, results, scripts) because new files were added.
- Every other changed file was born in Block 4b and is listed in check 4 or above.
- Nothing in key_v2, key_v3, key_v4 or benchmark_v2/W328100_7280750 changed.

## Summary

| check | result |
|---|---|
| 1. Guard order in v2 (and old-script interaction) | PASS WITH CONCERNS (old script still runnable first; project modules imported before their hashes are checked) |
| 2. FREEZE_HARNESS.md hashes and coverage | PASS WITH CONCERNS (13/13 match, all run-time project modules covered; run_py.bat, __pycache__ and the old script not covered) |
| 3. DEV test of v2 (run 2 failure, run 3 equalities) | PASS (32/32 scores exact, 32/32 prediction sets equal, run-2 cause confirmed) |
| 4. ROBUSTNESS_PLAN.md older than all v4T files; text verbatim | PASS |
| 5. v4T truth recomputed for 50 crowns | PASS WITH CONCERNS (50/50 exact, 28/28 cuts equal, 0 returns above cut; below-floor rule gives -100 %, not the closest achievable) |
| 6. v4T crowns, classes, folds, targets = v4; byte copies; miss count | PASS (54 missed, 44 below floor, as claimed) |
| 7. No LOCKED file opened; code review; changed files | PASS WITH CONCERNS (no LOCKED file opened; one undisclosed `ls` of the LOCKED folder name and one undisclosed `python3 --version`) |

Overall verdict: PASS WITH CONCERNS. No LOCKED data was opened. The v2 guards, the DEV test and the v4T build check out against independent recomputation. Before HUMAN_GO, the human should note:
- Only final/run_locked_once_v2.py should be run. The old run_locked_once.py would still run if started first.
- Two small rule breaks were not disclosed: an `ls` that listed the LOCKED folder's subfolder names, and a bare `python3 --version`.
- v4T's 44 below-floor LOSS crowns are set to -100 %, not to the nearest reachable change.
