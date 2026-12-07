# Auditor report: Block 4a

Auditor: independent sub-agent. Written 2026-11-30, about 16:26 -0500.

Scripts used (all in `logs/auditor_block4a/`, run with `run_py.bat -B`):
- `repro_dev.py` (log `repro_dev.log`, rows `repro_dev_rows.csv`, result `repro_dev_result.json`);
- `scan_transcript.py` (outputs `transcript_tool_uses.log`, `transcript_flags.log`);
- `show_lines.py`;
- `report_checks.py` (log `report_checks.log`).

Hashes come from `sha256sum`. No LOCKED folder was listed or opened. `find` pruned `benchmark*` directories. `run_locked_once.py` was read with `cat` only.

---

## 1. SELECTION_RULE.md older than SELECTION.md; rule logic; constant count: PASS, with concerns

**Times on disk** (mtime / Windows creation time):

| file | mtime | created |
|---|---|---|
| SELECTION_RULE.md | 15:49:12.297 | 14:38:32 |
| SELECTION.md | 15:51:53.133 | 15:51:53 |
| count_constants.py | 15:51:06 | |
| constant_count.json | 15:51:10 | |
| FREEZE.md | 15:52:15 | |

SELECTION.md was re-created by `sed -i` at 15:51:53. So its creation time does not show 14:39. Only the transcript does.

**Transcript, main session** (UTC-5 applied):
- L2111/L2112, 14:38:31.999 to 14:38:32.562: SELECTION_RULE.md is created. The tool result prints "Written: 2026-11-30 14:38:32 -0500".
- L2150, 14:39:10.49: first write of SELECTION.md ("Applied: $T"). The rule (14:38:32) predates its application (14:39:10). PASS.
- L2192, 15:49:03.8: the human's TIE-BREAK DECISION message. It states the amendment text and asks to "record that the human expected the primary to be run 2 idea_04 before the count was made".
- L2246, 15:49:12.4: Amendment 1 is appended. The tool result shows "Written: 2026-11-30 15:49:12 -0500" and stat 15:49:12.297.
  - The amendment (15:49:12) is older than the final SELECTION.md (15:51:53). PASS.
- L2253, 15:49:16.8: the expectation line is appended to SELECTION.md.
- L2359/L2364, 15:51:06 to 15:51:10: count_constants.py is written and run.
- L2376/L2378, 15:51:46: the hand count is appended and the title is changed with sed.
- L2387/L2389, 15:51:53: further sed edits to SELECTION.md lines 7, 9 and 54.
- Order: expectation (15:49:16) → counting (15:51:06 onward). PASS.
- Between 14:39:56 and 15:49:03 there are no tool calls (L2173 → L2230).

**Rule text.** The SELECTION_RULE.md body is verbatim the text in the BLOCK 4a GOAL message (L2031, step 2). Amendment 1 is verbatim the text of L2192.

**Selection logic, checked against the rule.**
- Eligibility:
  - run 1 moved -0.0090 (> 0.005): ineligible;
  - run 2 moved -0.0011: eligible;
  - run 3 moved +0.0009: eligible.
- Highest DEV score: run 2 (0.952251) against run 3 (0.9483). The gap is 0.0040, within 0.01, so the tie-break applies.
- Neither run has a fitted model. Each fits 4 values per fold:
  - run 2: `runs/run2/methods/idea_04.py` L27, K, bw, L, G;
  - run 3: `runs/run3/methods/idea_04.py` L63-64, g0, kg, l0, kl.
- Amendment 1 then applies. The application follows the rule text.

**Constant lists, spot-checked against the code.** Every cited line number is correct:
- `common.py` L52, L53, L101, L119/L122;
- `idea_04.py` (run 2) L11, L35;
- `idea_03.py` L17-18;
- `idea_08.py` L19-23, L39-41, L51, L54, L65, L80, L90, L91;
- run 3 `idea_04.py` L76.

The values are correct. I found no executed constant missing from either list. The executed-path claims are correct:
- run 3: idea_04's mq_table, R and QS are overridden by `table = staticmethod(local_table)` and never run;
- run 3: idea_02.crown_values is imported but not called;
- run 2: method.MIN_POINT_HAG is not referenced by idea_04 or common, which hard-code 1.3. Counting 1.3 once is fair.

**Do I agree run 2 has fewer constants? Yes.**

The counting is not perfectly even-handed:
- For run 2, the fixed form of the Gaussian kernel (-0.5, 2π) is excluded as "not a constant".
- For run 3, the constants of Silverman's bandwidth rule (factor 0.9, exponent -0.2, IQR divisor 1.34, quartiles 25/75), the 4-bandwidth kernel truncation and the 0.5 median quantile are counted. That is 7 items.
- These are equally "standard-form" constants. Excluding them gives run 3 about 29, which is still more than 23.
- The mechanical literal count (44 against 75) also orders them the same way.
- Its "executed path" is a hand-chosen list of top-level definitions (count_constants.py L21-35), so it is not judgement-free. The report's wording "needs no judgement" overstates this.

**Concern: the amendment was not blind.**
- SELECTION.md as written at 14:39:10, and read by the human before 15:49, already said run 3 has "other constants (radius 0.75 m, K_NB 48, bandwidth 0.06, mixture weights) ... fixed in the file".
- So the human chose a "fewest constants" tie-break knowing run 3 carries many more fixed constants. The outcome was predictable when the amendment was written.
- The recorded "expectation" is real but adds little evidential value.
- This does not change the outcome. Both the original rule's main criterion (highest DEV mean) and the amendment's final fallback also pick run 2.

**Minor issues.**
- SELECTION.md L5 says "The content and the application time are unchanged". In fact, after the count, lines 1, 7, 9 and 54 were edited in place (sed at 15:51:46 and 15:51:53).
- SELECTION.md L76 ("No file anywhere under 05_PlanA is newer than SELECTION_RULE.md except this file") was true at 14:39. It is stale and unlabelled now: SELECTION_RULE.md itself changed at 15:49:12, and many files are newer.

---

## 2. Frozen files byte-identical to sources and to FREEZE.md: PASS

From `sha256sum`. Every frozen file equals its FREEZE.md hash, its `runs/` source and its 06_Lab source:

| frozen | SHA-256 | equal to |
|---|---|---|
| method_frozen.py | b42a23339e5b1e153a3cf9f03b560861d86304ceab0e109f9f2f533ec2aaa6ff | runs/run2/methods/idea_04.py, 06_Lab_run2/methods/idea_04.py |
| primary_imports/common.py | 0f92d05b5a423614a473d95163d1b489321f1f320eb7fd0a484e2651ce644dbe | runs/run2/methods/common.py, 06_Lab_run2/methods/common.py |
| primary_imports/method.py | e39cc6fdcfe9e82da10287e3c0cec0e24882ccfec4df15a9293ff59d1b8bbaf7 | 06_Lab_run2/method.py, harness/method.py |
| method_secondary_frozen.py | 9eea8323221033901c19e1fc677f7d7dae360cce9774ea3a0ada26c9ee49b944 | runs/run3/methods/idea_08.py, 06_Lab_run3/methods/idea_08.py |
| secondary_imports/idea_04.py | 98516ccb5008d520d7fb8e3ffb07d34e4588f860f96075170ab52f0ee56c3776 | runs/run3/methods/idea_04.py, 06_Lab_run3/methods/idea_04.py |
| secondary_imports/idea_03.py | cade105e5a86f1632cac4791efc61d77e54c36cd3fe7e1c819d3491e9928fb5c | runs/run3/methods/idea_03.py, 06_Lab_run3/methods/idea_03.py |
| secondary_imports/idea_02.py | 6a53bb8d1f39af3bef015b906b5242b0cbe97c547384b2dfffb6bb72b6035aeb | runs/run3/methods/idea_02.py, 06_Lab_run3/methods/idea_02.py |
| secondary_imports/method.py | e39cc6fdcfe9e82da10287e3c0cec0e24882ccfec4df15a9293ff59d1b8bbaf7 | 06_Lab_run3/method.py |
| secondary_imports/baselines.py | 31149031fe2e6bf186d2bdf20ae2ebf4bb3632349e9cea035aa6b27a156b72ef | 06_Lab_run3/baselines.py, harness/baselines.py |

**Other checks.**
- Nothing in final/ is newer than FREEZE.md except run_locked_once.py (15:55:34) and the folder itself.
- No `__pycache__` exists under runs/ or final/.
- There is no `idea_0*.py`, `method.py` or `baselines.py` directly in `final/`, nor any `*.py` in `05_PlanA/` itself. The FREEZE.md import note is correct.

---

## 3. dev_final_table.csv reproduces from the harness: PASS

`repro_dev.py`:
- loads the frozen PRIMARY first, with `final/primary_imports` at sys.path[0];
- then uses harness `loader` (v4, `dev_window`, role DEV), `scorer.evaluate`, `baselines.B2` and `b2plus.B2Plus`;
- keeps both pairs alive for the whole process.

Modules resolved:
- `method` → final/primary_imports/method.py;
- `common` → final/primary_imports/common.py;
- `baselines`, `scorer`, `loader` → harness.

**Result** (`repro_dev_result.json`), for B2, B2+ and method_frozen (PRIMARY), on DENSITY and DENSITY_LINE:
- 750 of 750 rows matched. These cover every fold, the CV mean, all and covered, every breakdown row, and coverage.
- 0 unmatched rows.
- max |difference| = 0.0.
- 564 hits/n pairs compared, 0 mismatches.

Recomputed values (log):

| method | variant | mean | folds | covered |
|---|---|---|---|---|
| B2 | DENSITY | 0.8506116718 | 0.86332 / 0.85517 / 0.85415 / 0.82980 | 0.8527608433 |
| B2 | DENSITY_LINE | 0.8124050490 | | covered 0.8191806247 |
| B2+ | DENSITY | 0.8898577035 | 0.89887 / 0.90610 / 0.88391 / 0.87054 | |
| B2+ | DENSITY_LINE | 0.8484103400 | | |
| PRIMARY | DENSITY | 0.9522512655 | 0.954923 / 0.969257 / 0.927895 / 0.956930 | 0.9547537584 |
| PRIMARY | DENSITY_LINE | 0.9269682982 | | covered 0.9352513709 |

**dev_final_summary.json.** `winners_reproduce_archived: true`. I checked its archived values against the sources:
- W1 0.940193 and W2 0.952251 equal the sceptics' `results.json` c/mean exactly (0.9401925553472771 and 0.9522512654698119);
- the fold values and DENSITY_LINE covered values (W2 0.9353; W3 0.9321 with folds 0.9278 / 0.9314 / 0.9256 / 0.9435) match BEST.md and ideas.csv;
- W3 DENSITY 0.9483 with folds 0.9495 / 0.9674 / 0.9357 / 0.9408 matches BEST.md and ideas.csv.

The rescored values agree at the stated precision. The largest difference is 4.9e-05, which is rounding.

**Caveats.**
- Reproduction at 4 decimals is the only possible check where the archive has only 4 decimals.
- Run 1 DENSITY_LINE has no archived value.
- The harness loader reads key_v3/nuisance.csv and key_v4/truth.csv whole and then filters to DEV. This is pre-existing harness behaviour that the brief told me to use. No LOCKED values were computed or printed.

---

## 4. No LOCKED file opened in Block 4a: PASS, with notes

**Code review** of b2plus.py, run_b2plus.py, count_constants.py, freeze.py, rescore_dev_final.py, merge_ideas.py, test_locked_logic_dev.py and make_block4a_figures.py:
- Every data access goes through `L.dev_window`, `L.load_pair`, `L.load_truth` or `L.load_crowns`. These raise PermissionError for a non-DEV role (loader.py L84-87, L145-146).
- No script names the LOCKED window.
- `test_locked_logic_dev.py` calls `_load_pair_any` and `_load_truth_any` only with `dev`, and `assert_go` only to check that it refuses.
- `locked_lib.py` defines LOCKED loaders. Their only caller is run_locked_once.py.

**Logs** (block4a/*.log) show only DEV outputs:
- loader equal on DEV;
- fold-4 checks;
- "assert_go_without_HUMAN_GO: refused".

**Transcript** (`scan_transcript.py`):
- 106 main-session tool_use calls after "BLOCK 4a GOAL" (L2031, 14:36:17).
- The LOCKED window id appears in a tool INPUT only at L2832 (16:20:10). That is the Agent call that launched this auditor (in its hard-rules text).
- The id appears in tool RESULTS only at L2477 (15:54:20). There, `cat scripts/noise_v4.py; grep config_v2.ini; head -1 key_v4/truth.csv` printed:
  - the seed table of noise_v4.py, which lists the LOCKED window key;
  - the config sections `[window:W327600_7280500] role = LOCKED`;
  - the header line of key_v4/truth.csv.
- That is code, config and a CSV header, not LOCKED data or rows.
- All other matches are the words "LOCKED"/"locked" in written code and docs (locked_lib.py, run_locked_once.py, logs).
- No tool input touches a benchmark or key path of LOCKED, runs run_locked_once.py, or creates HUMAN_GO.
- The only subagent transcript modified after 14:30 is this auditor's own (agent-a1ae76702c419af82).

**Other evidence.**
- A re-stat of the 298 files in `logs/block4a/tree_before_rescore.txt` (runs/, 06_Lab_run1-3, 06_Lab_v4) shows 0 changed or missing.
- `find -newermt 14:30` under runs/ and 06_Lab_run1-3 finds nothing.
- Access times are not informative. My own reproduction updated the atime of key_v3/nuisance.csv and key_v4/truth.csv (16:22). I did not look at the atime of any LOCKED file.

---

## 5. run_locked_once.py guards: PASS on the required guards, with weaknesses

Traced as text (run_locked_once.py, locked_lib.py).

**Order before any LOCKED data access.**
1. Module top level imports only json, sys, time and pathlib; `main()` runs only under `__main__`.
2. L41-46: HUMAN_GO missing → SystemExit; LOCKED_DONE exists → SystemExit; LOCKED_STARTED exists → SystemExit.
3. L48 imports locked_lib (loader and scorer; no data).
4. L50 `verify_hashes`:
   - parses every PRIMARY/SECONDARY row of FREEZE.md;
   - requires both `method_frozen.py` and `method_secondary_frozen.py`;
   - compares all 9 files.
5. L52-54: refuses if an output exists.
6. L55 writes LOCKED_STARTED.
7. L60 `locked_window()` reads config only; L62 loads the method classes; L67-68 load DEV.
8. L69 `load_locked_pair` → `assert_go` (HUMAN_GO, DONE, hashes again) → `_load_pair_any` → `gpd.read_file(LOCKED crowns.gpkg)`. This is the first LOCKED file access.
9. L70 truth, also behind `assert_go`.

The guards come first on every path. A second run is refused by DONE, or by STARTED after a crash.

**Required behaviour.**
- It fits on DEV only: `fit_predict_score(M, dev_pair, dev_truth, lp, lt, info)` calls `m.fit([dev_pair], dev_truth)`. LOCKED truth is used only for scoring.
- Roles are labelled PRIMARY, SECONDARY and BASELINE (L74).
- Outputs are written only at the end (L83-85).
- LOCKED_DONE.txt is written last (L88).

**State now.** HUMAN_GO.txt, LOCKED_DONE.txt, LOCKED_STARTED.txt and locked_v4_* do not exist anywhere in the project. Checked by `find`, pruning benchmark*, at 16:21 and 16:26.

**Weaknesses (none is a current violation).**
- a. **Unguarded LOCKED loaders.** `locked_lib._load_pair_any`, `_load_truth_any` and `locked_window()` have no guard. Any other script can load LOCKED through them without HUMAN_GO. The guard exists only in the `load_locked_*` wrappers.
- b. **Scores printed before completion.** Scores are printed per method and variant as they are computed (L81). On a crash midway, LOCKED scores have been seen, but no DONE is written. Re-running then needs a human to delete LOCKED_STARTED.txt. A deleted STARTED or DONE file is not otherwise detectable.
- c. **Frozen copies hashed but not used.**
  - `method` (and `baselines`) are already in sys.modules from harness/ (scorer imports `method` via locked_lib; B0 to B4 import `baselines`) before the frozen files load.
  - So at LOCKED time the PRIMARY and SECONDARY run against harness/method.py and harness/baselines.py, not the hash-checked `*_imports/method.py` and `baselines.py`.
  - These are byte-identical today (e39cc6..., 31149031...), so results are unaffected.
  - But harness code is not hash-verified at run time: loader, scorer, locked_lib, b2plus, baselines and method.
  - FREEZE.md itself is not anchored: editing it together with a frozen file passes the check.
- d. **Single process, against FREEZE.md.** FREEZE.md says "Run each in its own Python process". run_locked_once.py runs all 8 methods in one process. Mitigation: test_locked_logic_dev.py uses the same single-process pattern, and it matched the per-process CV fold-4 values exactly for all 8 methods and both variants.

---

## 6. Five files executed by the heredoc slip: PASS

SHA-256, from `sha256sum`:

| archived (05_PlanA/runs/...) | hash | run-folder copy | hash |
|---|---|---|---|
| run1/sceptic/results.json | 1548bf03fadcc44b06e698b77196cf367ce3bd7e53caebbf8bc890d7a8dae09e | 06_Lab_run1/sceptic/results.json | 1548bf03fadcc44b06e698b77196cf367ce3bd7e53caebbf8bc890d7a8dae09e |
| run2/sceptic/results.json | c1d20d687e5e46d881af152c2a7be6009fd7f3688b15ddb016bc8c239ebaafb8 | 06_Lab_run2/sceptic/results.json | c1d20d687e5e46d881af152c2a7be6009fd7f3688b15ddb016bc8c239ebaafb8 |
| run3/sceptic/out/d_20261130_plain.json | 0ba84bb7ca8ee4fe3a7ccb935d2fd79800b31a7659abc44b75dd9785fe77f402 | 06_Lab_run3/sceptic/out/d_20261130_plain.json | 0ba84bb7ca8ee4fe3a7ccb935d2fd79800b31a7659abc44b75dd9785fe77f402 |
| run2/methods/idea_04.py | b42a23339e5b1e153a3cf9f03b560861d86304ceab0e109f9f2f533ec2aaa6ff | 06_Lab_run2/methods/idea_04.py | b42a23339e5b1e153a3cf9f03b560861d86304ceab0e109f9f2f533ec2aaa6ff |
| run3/methods/idea_04.py | 98516ccb5008d520d7fb8e3ffb07d34e4588f860f96075170ab52f0ee56c3776 | 06_Lab_run3/methods/idea_04.py | 98516ccb5008d520d7fb8e3ffb07d34e4588f860f96075170ab52f0ee56c3776 |

**Supporting evidence.**
- mtimes and sizes are unchanged and equal to the lab copies: 12:34:47, 13:08:47, 13:35:30, 12:44:09 and 13:12:45; 4366, 3590, 2471, 1879 and 3280 bytes.
- The hashes equal those recorded in logs/block2_log.md L574-578.
- The transcript at L2155 shows only "command not found" and syntax errors.
- In each .py file, bash aborts at the first `(` line (L9 or L11) before any `>` that could redirect.
- `find -newer SELECTION_RULE.md` at 14:39:30 (L2162/L2167) found no stray files.

---

## 7. BLOCK4A_REPORT.md: numbers PASS; wording issues noted

**Numbers.** `report_checks.py` recomputed both report tables from dev_final_table.csv for all 11 rows on both variants: primary, 4 folds, covered, 3 recalls, NONE called changed. Every printed value matches. Figure and text claims also match:

| claim | from the table |
|---|---|
| GROWTH < 7.5 % | PRIMARY 0.908 (89/98), B2 0.541 (53/98) |
| NONE | 0.932 against 0.857 |
| LOSS ≤ -50 % | B2+ 1.000, B2 0.657 |
| < 10 returns, mean recall | 0.769 / 0.733 / 0.665 |
| NONE called changed, < 10 returns | 0.338 (54/160) against 0.512 (82/160) |
| B2+ rule crowns | 35 and 32 (LOSS hits +35 and +32) |
| LOSS recall | 0.860 → 0.980 |
| map, crowns wrong | 251 and 113 of 1951 |

**Wording problems.**
- §3 ("At 15:49:16, before any counting, ... expected ... run 2 idea_04") is true. It omits that run 3's large set of fixed constants was already written in SELECTION.md at 14:39, before the human wrote the amendment. The tie-break's outcome was foreseeable (see check 1).
- §3: "[The mechanical count] needs no judgement about what a design constant is." This overstates it: the set of "executed" definitions is hand-listed.
- §7 says the hash check covers "every import". This is true of the FREEZE.md list. But at LOCKED run time the frozen `method.py` and `baselines.py` copies are shadowed by the unverified harness copies (check 5c). Harness code is not hash-checked at all.
- §8.2 "none was written to" is supported by the hashes and mtimes.
- §8.6: "identical before and after" is correct. I re-confirmed 298 files with 0 changes.
- Not stated in the report:
  - the "content unchanged" note in SELECTION.md is inaccurate (in-place sed edits at 15:51);
  - the run_locked_once.py weaknesses 5a, 5b and 5d.

---

## Summary

| check | result |
|---|---|
| 1 Timing, rule logic, constant count | PASS (concerns: amendment not blind; Silverman-rule constants counted for run 3 while kernel-form constants were excluded for run 2; the gap survives) |
| 2 Frozen files and hashes | PASS |
| 3 DEV table reproduction | PASS (750/750 rows exact) |
| 4 No LOCKED access in Block 4a | PASS (only config and code text naming the window, and one CSV header line, were printed) |
| 5 run_locked_once guards | PASS (weaknesses: unguarded `_load_*_any` helpers; harness code and FREEZE.md not hash-anchored; frozen method.py and baselines.py shadowed by harness copies; scores printed before completion) |
| 6 Five executed files | PASS |
| 7 Report | numbers PASS; wording overstatements noted |
