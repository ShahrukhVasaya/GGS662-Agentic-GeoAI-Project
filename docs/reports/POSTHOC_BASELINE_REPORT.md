# Post hoc baselines B2F+ and B5+ (exploratory) — Block 6

**These baselines were added on 3 Dec 2026, after the LOCKED result was known. They are scored on DEV only and are
exploratory.** Plan: final/POSTHOC_BASELINE_PLAN.md (written 2026-12-03 19:58:34 -0500, before any post hoc baseline was coded or scored.), before any of them was coded or
scored. They change nothing: not the frozen methods, not the selection, not any LOCKED result.

## Definitions (harness/b2fplus.py, harness/b5plus.py)

- **B2F+**: B2+ with crown height from first returns only (return_number = 1), no thinning: P95 of first returns
  >= 1.3 m per epoch; percent change; B2 grid search unchanged; vanished-crown rule of B2+ unchanged.
- **B5+**: first returns only. epoch2 first returns thinned at random, window-wide, to the epoch1 first-return count of
  the pair (same buffered window, so equal density); 10 replicates, seeds 663001-663010; per replicate the crown P95
  of kept first returns >= 1.3 m; epoch2 height = median over replicates holding at least one such return; epoch1
  height = P95 of epoch1 first returns >= 1.3 m; then the B2 grid search and the B2+ vanished-crown rule.
- **Vanished-crown rule, both**: unchanged from B2+ (b2plus.vanished: >= 1 epoch1 return >= 1.3 m and none in epoch2,
  all returns, unthinned). For B5+ the brief says "the same vanished-crown rule as B2+"; for B2F+ "as B2+" was read the
  same way. A first-returns-only rule would be a different baseline and was not scored.

Scoring: harness/posthoc_score.py, same scorer. DEV = 4-fold CV by dev_fold on DEV v4. v4T Test 1 = for each fold, fit
on the other three folds of v4, predict v4T (harness/robustness_v4T.transfer). PRIMARY and SECONDARY are not re-scored:
their rows are copied from results/dev_final_table.csv and results/robustness_v4T_table.csv.

**Reproduction check (decision rule): passed.** B2+ re-scored here equals the Block 4a table row for row
(cv: 248 of 248 rows identical) and the Block 4b v4T table
(transfer: 248 of 248 identical); DEV DENSITY 0.8898577034980154.

## 1. DEV, 4-fold CV

### DENSITY

| method | primary | folds 1 / 2 / 3 / 4 | covered crowns | recall NONE | recall LOSS | recall GROWTH | NONE called changed |
|---|---|---|---|---|---|---|---|
| B2+ | 0.8899 | 0.8989 / 0.9061 / 0.8839 / 0.8705 | 0.8921 | 0.857 | 0.980 | 0.829 | 14.3 % |
| B2F+ (post hoc) | 0.8883 | 0.8852 / 0.9083 / 0.8864 / 0.8733 | 0.8906 | 0.811 | 0.980 | 0.867 | 18.9 % |
| B5+ (post hoc) | 0.8999 | 0.8939 / 0.9124 / 0.9070 / 0.8862 | 0.9022 | 0.881 | 0.983 | 0.829 | 11.9 % |
| PRIMARY | 0.9523 | 0.9549 / 0.9693 / 0.9279 / 0.9569 | 0.9548 | 0.932 | 0.980 | 0.952 | 6.8 % |
| SECONDARY | 0.9483 | 0.9495 / 0.9674 / 0.9357 / 0.9408 | 0.9509 | 0.966 | 0.976 | 0.904 | 3.4 % |

### DENSITY_LINE

| method | primary | folds 1 / 2 / 3 / 4 | covered crowns | recall NONE | recall LOSS | recall GROWTH | NONE called changed |
|---|---|---|---|---|---|---|---|
| B2+ | 0.8484 | 0.8296 / 0.8127 / 0.8865 / 0.8648 | 0.8560 | 0.776 | 0.956 | 0.802 | 22.4 % |
| B2F+ (post hoc) | 0.8407 | 0.8256 / 0.8088 / 0.8797 / 0.8487 | 0.8483 | 0.801 | 0.945 | 0.761 | 19.9 % |
| B5+ (post hoc) | 0.8463 | 0.8383 / 0.8154 / 0.8810 / 0.8504 | 0.8539 | 0.796 | 0.942 | 0.788 | 20.4 % |
| PRIMARY | 0.9270 | 0.9209 / 0.8745 / 0.9462 / 0.9662 | 0.9353 | 0.902 | 0.959 | 0.918 | 9.8 % |
| SECONDARY | 0.9235 | 0.9282 / 0.9058 / 0.9203 / 0.9399 | 0.9321 | 0.940 | 0.959 | 0.874 | 6.0 % |

## 2. v4T Test 1 (fit on v4, predict v4T: LOSS made by removing the top of the crown)

### DENSITY

| method | primary | folds 1 / 2 / 3 / 4 | covered crowns | recall NONE | recall LOSS | recall GROWTH | NONE called changed |
|---|---|---|---|---|---|---|---|
| B2+ | 0.8887 | 0.8989 / 0.9015 / 0.8839 / 0.8705 | 0.8910 | 0.857 | 0.976 | 0.829 | 14.3 % |
| B2F+ (post hoc) | 0.8855 | 0.8808 / 0.8991 / 0.8924 / 0.8696 | 0.8877 | 0.811 | 0.969 | 0.867 | 18.9 % |
| B5+ (post hoc) | 0.8730 | 0.8748 / 0.8683 / 0.8848 / 0.8641 | 0.8752 | 0.876 | 0.935 | 0.802 | 12.4 % |
| PRIMARY | 0.8173 | 0.8083 / 0.8350 / 0.7923 / 0.8338 | 0.8195 | 0.932 | 0.577 | 0.952 | 6.8 % |
| SECONDARY | 0.9244 | 0.9362 / 0.9488 / 0.8940 / 0.9186 | 0.9269 | 0.966 | 0.908 | 0.904 | 3.4 % |

### DENSITY_LINE

| method | primary | folds 1 / 2 / 3 / 4 | covered crowns | recall NONE | recall LOSS | recall GROWTH | NONE called changed |
|---|---|---|---|---|---|---|---|
| B2+ | 0.8499 | 0.8296 / 0.8127 / 0.8925 / 0.8648 | 0.8576 | 0.776 | 0.959 | 0.802 | 22.4 % |
| B2F+ (post hoc) | 0.8392 | 0.8256 / 0.8042 / 0.8857 / 0.8413 | 0.8467 | 0.801 | 0.939 | 0.761 | 19.9 % |
| B5+ (post hoc) | 0.8327 | 0.8289 / 0.7978 / 0.8593 / 0.8447 | 0.8400 | 0.802 | 0.911 | 0.775 | 19.8 % |
| PRIMARY | 0.8002 | 0.7743 / 0.7866 / 0.8034 / 0.8366 | 0.8062 | 0.902 | 0.580 | 0.918 | 9.8 % |
| SECONDARY | 0.9040 | 0.9104 / 0.8965 / 0.9024 / 0.9066 | 0.9122 | 0.940 | 0.898 | 0.874 | 6.0 % |

Full tables: results/posthoc_baselines_table.csv (long format; columns method, variant, test, subset, metric, group,
class, hits, n, value; includes the breakdowns and confusion matrices); per-crown predictions:
results/posthoc_predictions.csv.

## 3. Cost and speed (DEV DENSITY, one run each, this PC: Windows-11-10.0.26200-SP0, Python 3.13.18)

Fit on all 1951 DEV DENSITY crowns, then predict the same pair; data loading not timed; harness/time_methods.py,
logs/block6/timing.json.

| method | fit (s) | predict (s) | total (s) | started |
|---|---|---|---|---|
| B2+ | 1.09 | 0.8237 | 1.91 | 2026-12-03 20:02:30 -0500 |
| B5+ | 1.24 | 0.2729 | 1.51 | 2026-12-03 20:02:34 -0500 |
| PRIMARY | 57.25 | 0.0237 | 57.27 | 2026-12-03 20:02:38 -0500 |
| SECONDARY | 77.93 | 0.0004 | 77.93 | 2026-12-03 20:03:38 -0500 |

B5+, PRIMARY and SECONDARY compute their per-crown change during fit and cache it by pair, so their predict time is a
lookup; B2+ recomputes the P95 change in predict. One run each: no spread is measured.

## Auditor findings (added unedited: byte copy of logs/block6/auditor/AUDIT.md)

# Auditor report: Block 6

- Auditor: independent sub-agent (Claude Code, general-purpose), launched by the main session at 20:06:57.
- Audit run: 2026-12-03 about 20:07 to 20:11 EST (-0500).
- Scope: DEV only. I opened no LOCKED data. I did not open benchmark*/W327600_7280500 or key_v2/*/W327600_7280500. I read no LOCKED key rows: the only key access was through locked_lib_v2._load_pair_any(DEV), which keeps DEV lines only. My only `find` pruned benchmark* and key_v*.
- I changed no existing file. I ran no locked script and no agent launcher. I made no API call.

Scripts and outputs I wrote (all in logs/block6/auditor/):
- check2_b5plus.py, which writes check2_b5plus_50.csv. This recomputes B5+ for 50 crowns.
- check3_tables.py checks the numbers in POSTHOC_main.md against the result CSVs.
- check4_find.py, check4_transcript.py, check4_transcript2.py, check4_show.py and check4_show2.py scan the transcript. check4_transcript.py failed on its first run because its start-message match was too strict. check4_transcript2.py is the fixed copy, and it writes check4_hits.txt.
- check6_traces.py reads the trace meta files, the first messages and the token sums.

I ran all Python through `harness\run_py.bat -B`.

## 1. Plan written before the post hoc files: PASS

- **File times.** final/POSTHOC_BASELINE_PLAN.md was born at 19:58:34.17. Every post hoc file was born later:

  | File | Born |
  |---|---|
  | harness/b2fplus.py | 19:59:14 |
  | harness/b5plus.py | 19:59:15 |
  | harness/posthoc_score.py | 19:59:46 |
  | logs/block6/posthoc_parts/* | 20:01:06 to 20:02:01 |
  | posthoc_summary.json, results/posthoc_baselines_table.csv, results/posthoc_predictions.csv | 20:02:01 |
  | harness/time_methods.py | 20:02:26 |
  | timing.json | 20:04:56 |
  | POSTHOC_main.md | 20:05:29 |

- **Transcript.** The "BLOCK 6 GOAL" message is at 00:57:56Z. The first tool call after it is the Bash command that writes the plan (00:58:33.996Z = 19:58:34 EST). That command refuses to run if the file already exists (`test ! -e`). The first post hoc code is the Write of b2fplus.py at 00:59:05Z.
- **Content.** The plan states all three required points:
  - it was added on 3 Dec 2026, after the LOCKED result was known (it cites LOCKED_DONE.txt, 19:31:50);
  - it is DEV only (4-fold CV on v4 plus v4T Test 1, never LOCKED);
  - it is exploratory and changes nothing.
- **Minor.** block2_log.md records "19:59:53 Wrote harness/b2fplus.py, b5plus.py, posthoc_score.py". 19:59:53 is when the log line was appended. The files themselves were written at 19:59:14 to 19:59:46. Also, README.md was born at 20:01:34, but the log says 20:01:39. Neither affects the order of events.

## 2. B5+ recomputed for 50 crowns: PASS

- **Method.** check2_b5plus.py loads the DEV v4 DENSITY pair with `_load_pair_any("W328100_7280750", "DENSITY")`. It draws 50 of the 1951 crowns with numpy default_rng(**20261203**). It then recomputes each crown's heights with its own pandas and numpy code, without calling method.crown_p95:
  - it keeps first returns only;
  - h1 = np.percentile(..., 95) ('linear') of epoch1 first returns >= 1.3 m;
  - for each of seeds 663001 to 663010, it draws default_rng(seed).choice(n2, size=k, replace=False) with k = 304,447 epoch1 first returns and n2 = 3,035,813 epoch2 first returns;
  - per replicate it takes the crown P95 of the kept first returns >= 1.3 m;
  - h2 = median over the replicates that hold at least one such return.
- **Result.** I compared these with b5plus.b5_heights(pair) and B5Plus().pct(pair):
  - h1 agrees for 50 of 50 crowns, h2 for 50 of 50 and percent change for 50 of 50;
  - the largest difference in percent change is 0.0;
  - the code's k and n2 are the same as mine.
- **What the sample covers.** One crown has a NaN change. One crown has fewer than 10 usable replicates. One crown is a vanished crown.
- **Predicted class.** I rebuilt each class from three things: my percent change, the fold thresholds in posthoc_parts/B5plus.json (DENSITY/cv/all), and the vanished rule, which I recomputed myself (>= 1 epoch1 return >= 1.3 m and 0 epoch2 returns, all returns).
  - The fold thresholds are: fold 1 (-13, 4.5), fold 2 (-13, 4.5), fold 3 (-14, 4.5), fold 4 (-13, 5.0).
  - My classes equal results/posthoc_predictions.csv (B5+, DENSITY, cv, all) for 50 of 50 crowns: 31 NONE, 10 GROWTH, 9 LOSS.
  - My vanished flags equal b2plus.vanished for 50 of 50 crowns.
- **B2F+ definition matches the brief.** b2fplus.B2FPlus.pct uses `return_number == 1` and method.crown_p95 at 1.3 m for both epochs, with no thinning. It uses the B2 grid search, copied into PctPlus.fit, and the unchanged b2plus.vanished rule.
- **Disclosed choice.** The vanished rule uses all returns, not first returns only. POSTHOC_main.md states this.

## 3. Decision rule and table numbers: PASS

- **B2+ reproduction.** The DEV DENSITY cv mean for B2+ is 0.8898577034980154 in all four places, and the comparison with dev_final_table.csv is exact (==):
  - posthoc_parts/B2plus.json;
  - posthoc_summary.json (b2plus_reproduces_exactly: true; cv 248/248 rows and transfer 248/248 rows, 0 unmatched, 0 not identical);
  - results/posthoc_baselines_table.csv;
  - results/dev_final_table.csv.
- **posthoc_score.py.** It writes the files in results/ only if the reproduction passes. It uses exclusive create ("x") for every output.
- **POSTHOC_main.md tables.** check3_tables.py parsed all four tables and checked 200 numbers. These cover the primary score, the 4 folds, covered crowns, the 3 recalls and "NONE called changed", for every row. There were **0 mismatches** at the printed precision:
  - the B2+, B2F+ and B5+ rows match results/posthoc_baselines_table.csv;
  - the PRIMARY and SECONDARY rows match results/dev_final_table.csv (cv) and results/robustness_v4T_table.csv (transfer).
- **Timing table.** It matches logs/block6/timing.json: B2+ 1.09 + 0.82 s, B5+ 1.24 + 0.27 s, PRIMARY 57.25 s, SECONDARY 77.93 s.

## 4. No LOCKED access in Block 6: PASS, with one minor note

**Code review.** I read every new Block 6 script.
- harness/b2fplus.py, b5plus.py, posthoc_score.py and time_methods.py get data only through `L.dev_window("v4")`, `_load_pair_any`, `_load_truth_any` and loader_v4T.
  - `_window_csv` keeps only the lines whose first field is the DEV window.
  - `_guard` calls assert_go for any non-DEV window. That would refuse now anyway, because LOCKED_DONE.txt exists.
  - loader_v4T checks role == DEV and has no LOCKED v4T.
- logs/block6/fig_fixes.py reads results/locked_v4_table.csv for figure L1. That is a results file, as allowed in Block 5, and it opens no LOCKED raw data.
- run_record_v2.py reads runs/ only. posthoc_report.py reads results/ and logs/block6/ only.
- agents/*.py read only 06_Lab_v4/*_TASK.md.

**Transcript scan.** The transcript is e24b9e05….jsonl. Block 6 starts at line 1238, 2026-12-04T00:57:56Z. I scanned 37 tool calls (18 Bash, 3 PowerShell, 11 Write, 4 Read, 1 Agent) and found 4 hits:
- **00:58:37Z Bash.** `find .. -maxdepth 3 -name RESEARCH_TASK.md -o -maxdepth 3 -name SCEPTIC_TASK.md | grep -v benchmark`. This searched for the task files.
  - The find did not prune benchmark* or key_v*. At depth 3 it lists the entries of 05_PlanA/benchmark*/ and key_v2/, which include the names of the W327600_7280500 folders. It does not descend into them.
  - No LOCKED file was opened, read or hashed. The output was filtered.
  - Judged: no data access, but the main session should have pruned those folders. **Minor note.**
- **01:00:12Z Bash** `claude --version` and **01:00:16Z PowerShell** `Get-Command claude ... --version`. These read the version only. No agent was started and no API call was made. OK.
- **01:06:57Z Agent.** This is the launch prompt for this audit, which names the patterns as text. OK.

There were no hits for HUMAN_GO, run_locked_once, `python -c` or a bare `python`/`python3` in any command. Every Python run went through `harness\run_py.bat`.

## 5. No changed files: PASS

- **Changed files.** `find` from ROOT, pruning benchmark* and key_v*, for files changed since 19:53:30 (the end of Block 5) finds only:
  - final/POSTHOC_BASELINE_PLAN.md;
  - harness/b2fplus.py, b5plus.py, posthoc_score.py and time_methods.py;
  - agents/ (4 files);
  - logs/block6/** (and my own auditor files);
  - results/posthoc_baselines_table.csv and results/posthoc_predictions.csv;
  - results/figs_final/{C1_leak_history, C2_robustness_v4_vs_v4T, L1_locked_scores, S3_differences_intervals}_v2.png and RUN_RECORD_v2.md;
  - logs/block2_log.md;
  - parent folders.
- **All new.** Every one of these files except block2_log.md was born at or after 19:58:34, so all are new. The output scripts use exclusive create.
- **logs/block2_log.md: appends only.**
  - It was born 2026-11-29 and last modified at 20:06:57.
  - "## Block 5" is still at L1016, where the Block 5 auditor found it.
  - The Block 5 auditor's quoted lines L1023 ("19:44-19:49 Surveyed sources") and L1027 ("19:50 logs/block5/select_examples.py") are unchanged at the same line numbers.
  - "## Block 6" is at L1066, followed by appended lines up to L1096.
  - In the transcript, every Block 6 write to this file is `cat >> logs/block2_log.md` (5 times). No Write or Edit tool touched it.
- **Protected files.** All are unchanged since the locked test:
  - final/HUMAN_GO.txt: 19:23:16;
  - LOCKED_STARTED.txt: 19:24:04;
  - LOCKED_DONE.txt: 19:31:50.45;
  - results/locked_v4_{table,predictions,summary}: 19:31:50.43 to 19:31:50.45.
- **Block 5 figure originals.** All are unchanged:
  - C1_leak_history.png: 19:42:19;
  - C2_robustness_v4_vs_v4T.png: 19:42:19;
  - L1_locked_scores.png: 19:42:20;
  - S3_differences_intervals.png: 19:44:35;
  - S3 _r2: 19:44:55; S3 _r3: 19:45:07;
  - RUN_RECORD.md: 19:45:26;
  - FIGURES.md: 19:53:19.

## 6. The launcher scripts made no API call: PASS

**Code.** agent_common.main() calls parse(), then plan(), then show(). Under `--dry-run` it prints and returns 0. This happens before:
- the API-key check;
- shutil.copytree;
- the trace-file creation;
- `asyncio.run(_run(p))`.

claude_agent_sdk is imported only inside `_run`. At module level the script imports only standard-library modules. In dry-run mode the only file access is reading 06_Lab_v4/{RESEARCH,SCEPTIC}_TASK.md.

**Dry-run logs.** Both runs took 20:01:13 and exited with code 0. Both print "[DRY RUN] exiting: nothing copied, no SDK imported, no API call made." In the transcript, both were run with `--dry-run` only.

**Filesystem.**
- <PROJECT_ROOT>\06_Lab_run4 does not exist.
- 05_PlanA\agents\traces does not exist.
- The planA site-packages folder has 107 entries and none matches "claude" or "anthropic". So neither claude_agent_sdk nor anthropic is installed.

**README claims.** They match the evidence:
- All six runs/runN/traces/*.meta.json files show agentType general-purpose, spawnDepth 1 and model claude-opus-5-5.
- Every trace's first message is a sidechain user message of exactly the form "Your working folder is <PROJECT_ROOT>\06_Lab_runN.\nRead RESEARCH_TASK.md (or SCEPTIC_TASK.md) there and do the task."
- SHA-256 hashes are identical across 06_Lab_run1, run2, run3 and v4: RESEARCH_TASK.md is bf87504c…91cf1ba and SCEPTIC_TASK.md is 21c3d7a2…9722e87.

**RUN_RECORD_v2.md.** The tokens match runs/runs_summary.csv for all six runs (141987/127302, 168917/125589, 144284/133003; trace sums 2751010, 1660024, 4712722, 1559935, 3131711, 3215789). My own recount (unique assistant message ids; input + cache creation + cache read + output) gives the same six trace sums. The harness version in all traces is 2.1.332, with entrypoint claude-vscode, as stated.

**The four _v2 figures.**
- None uses #f47230 or #257de0: the series are greys and purples. fig_fixes.py also checks this against a list of banned colours.
- C1 and C2 y axes start at 0.
- C2 reports the pooled v4T difference to B2+ as PRIMARY -0.067 and SECONDARY +0.038. S3_v2 shows the v4T Test 1 rows as -0.067 and +0.038, with its axis and footnote labelled "pooled". The script checks the C2 differences against stats_table.csv.
- L1_v2 shows the same LOCKED numbers, drawn from results/locked_v4_table.csv.

## Summary

| Check | Verdict | Key evidence |
|---|---|---|
| 1 Plan timing and content | PASS | Plan born 19:58:34, the first tool call of Block 6; all post hoc files born 19:59:14 or later; all 3 required statements present |
| 2 B5+ recompute (seed 20261203, 50 crowns) | PASS | h1, h2 and percent change 50/50 identical (max diff 0.0); class 50/50; vanished 50/50; B2F+ definition as briefed |
| 3 Decision rule and table numbers | PASS | B2+ 0.8898577034980154 in all 4 files; 248/248 + 248/248 rows; 200/200 report numbers match |
| 4 No LOCKED access | PASS (minor note) | Code is DEV-guarded; 4 transcript hits, all harmless; one unpruned `find -maxdepth 3` listed folder names under benchmark*/key_v2 but opened nothing |
| 5 No changed files | PASS | All changed files are new except block2_log.md (appends only, Block 5 text intact); protected and Block 5 files unchanged |
| 6 Launchers made no API call | PASS | Dry-run returns before any SDK import, copy or network call; no 06_Lab_run4, no agents/traces; no SDK installed; README, RUN_RECORD_v2 and figures check out |

**Overall verdict: PASS.** Block 6 stayed on DEV, did not touch the locked test, did not change any existing file except appends to block2_log.md, and made no API call. The one note is that the main session ran an unpruned `find` at 00:58:37Z. It listed folder names under benchmark*/key_v2 but opened no LOCKED data.
