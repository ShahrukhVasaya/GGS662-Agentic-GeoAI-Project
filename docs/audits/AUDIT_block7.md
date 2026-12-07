# Auditor report: Block 7

- Who: independent read-only auditor (Claude Code sub-agent), called by the main session at 2026-12-04 13:46:28 -0500.
- When: 2026-12-04, from about 13:46 -0500.
- I wrote only this file and the files in logs/block7/auditor/. I changed, moved or deleted nothing else. I ran no git, no network and no locked-test script. I listed or searched no benchmark*, key* or LOCKED folder.
- Scripts (all run with `harness\run_py.bat -B`; each output is in a .log file of the same name):
  - `auditor/a1_numbers.py`: recomputes the Gate 1 values, the L1 counts and the DEV confusion matrices, and draws the random sample (seed 7070).
  - `auditor/a2_figs_repo.py`: checks the M1 evidence, counts class-colour pixels, reads PNG text chunks, scans 07_Repo, and checks STAGING_REPORT hashes (sample seed 7071).
  - `auditor/a3_transcript.py`: transcript scan. Its start-message match failed, so it found nothing. `a3_transcript_r2.py` is the same script with a looser match. Its log is the one used.
  - `auditor/a4_askuser.py`: gets the time of the human's answer.
- I also ran shell commands: `sha256sum -c`, `stat` (birth and modification times), `find -newermt` inside results/, final/, harness/, agents/ and logs/, and greps.

## 1. No existing file changed: PASS

- `sha256sum -c logs/block7/input_hashes_parts_ABC.txt`, run from ROOT: 41 of 41 OK. This includes the hashed DEV/LOCKED outline, DEV data and key files. I did not open those folders.
- FIGURES.md: the first 28770 bytes hash to 300d3530...0a6d, which matches FIGURES_md_before_append.sha256. The file was born at 19:53:19 (Block 6) and last modified at 20:50:14. The appended part has exactly 10 lines, one for each new figure, and each names its source.
- New files in figs_final were all born between 20:43:48 and 20:50:06 on 3 Dec: L1 map v2, S3 v3, F1, P2 r4, P1 r3, P4 r3, M1, M1 v2, R1 r5 and L2 v2.
- No older figure has a modification time after 20:06:20 (end of Block 6). This covers C1/C2/L1/S3 _v2, the P*_r2/r3 files, R1 r4, S3 r3, L2 and the L1 map.
- `find -newermt "2026-12-03 20:41"` over results/, final/, harness/, agents/ and logs/ (outside logs/block7) finds only the new figures, results/paper_pack/* and FIGURES.md.
- These files keep identical birth and modification times: HUMAN_GO.txt 19:23:16, LOCKED_STARTED.txt 19:24:04 and LOCKED_DONE.txt 19:31:50. The locked_v4_* files were all last modified by 19:31:50.45.

## 2. Numbers in the paper pack: PASS

- Gate 1, recomputed from the predictions:
  - LOCKED DENSITY: B2+ 0.887553, PRIMARY 0.939152, SECONDARY 0.939635.
  - DEV DENSITY CV: B2+ 0.889858 (folds .8989/.9061/.8839/.8705), B5+ 0.899882.
  - LOCKED true-NONE called GROWTH/LOSS: B2+ 137/6, PRIMARY 88/27, SECONDARY 28/6.
  - All of these equal the brief and gate1_checks.json.
- confusion_dev_posthoc.csv: I recomputed B5+ DENSITY cv all (1202/9/154, 4/288/1, 49/1/243) from posthoc_predictions.csv. It is identical, and so are B2+ and B2F+.
- T3 and T6 match my recomputation from locked_v4_predictions.csv, for example covered n = 1583 and covered primaries.
- Random sample (seed 7070): 12 CSV cells and 8 FACTS lines. All 20 agree with the named source.
  - CSV cells:
    - T5 row 2 ci95_low 0.0315897
    - T3 row 5 n 1594
    - T3 row 19 recall_NONE 0.96864
    - T1 row 19 uncovered 11 (= 1594 - 1583)
    - T6 row 38 n 991
    - T3 row 23 hits 529
    - T4 row 14 hits 88
    - T2 row 15 hits 186
    - T6 row 52 n 0
    - T4 row 24 fold2 0.80485
    - T5 row 6 ci95_high -0.04426
    - T3 row 7 primary 0.33865
  - FACTS lines:
    - 93 (quote found at block2_log.md line 375)
    - 68 (0.0521 [0.0308, 0.0723], 33 blocks)
    - 26 (0.9523 = 0.95225)
    - 28 (0.8484)
    - 39 (0.6539)
    - 48 (all_ok true)
    - 2 (293)
    - 4 (1951)
  - My script sometimes picked a label digit from a FACTS line. For those lines I checked the headline value by hand (grep or the recomputation).
- Other checks: T9 equals timing.json, T8 equals RUN_RECORD_v2.md, and T7 equals posthoc_baselines_table.csv for the rows I looked at.
- Note for the writer: FACTS 50 and 55 give 0.8173 and -0.0714 (mean of 4 folds). FACTS 71 and T5 give -0.0672 (pooled, from the stats table). Both are correct for their sources, but they use different aggregations.

## 3. Figures match their data: PASS WITH CONCERNS

- L1_locked_wrong_right_map_v2:
  - Counts correct are 1401, 1460 and 1524 of 1594 (87.9 %, 91.6 %, 95.6 %).
  - Wrong NONE/LOSS/GROWTH counts are 143/4/46, 115/3/16 and 34/5/31.
  - All of these equal my recomputation.
  - Axes are labelled "Easting (m)" and "Northing (m)". The CRS (WGS 84 / UTM zone 36S, EPSG:32736) is in the title and axes and agrees with crs_check.log. It has a 50 m scale bar and a grid-north arrow.
- S3_differences_intervals_v3: all six estimates and intervals equal stats_table.csv after rounding. Row names are plain. The footnote states "19 to 33 blocks per case" and says the intervals are rough.
- F1_false_growth: 137 (12.3 %), 6, 88 (7.9 %), 27 (2.4 %), 28 (2.5 %) and 6 of 1116. These equal confusion_matrices.csv.
- P2 r4: P95 values 4.58/5.07, 5.70/5.83 and 4.42/4.45 m; n = 5, 30 and 149. These equal fig_p2_r3_numbers.json. The 1.3 m line is dashed and labelled.
- P1 r3: 51 and 759 returns; P95 5.10 and 5.13 m.
- P4 r3: 3.39 and 2.06 m, -1.33 m (-39.2 %), 47 returns matched, K = 5 (235 pairs). These equal fig_points_r2_numbers.json.
- L2 v2: 0.890/0.888, 0.952/0.939 and 0.948/0.940. These equal dev_final_table and locked_v4_table.
- R1 r5: B2 0.8506 and B2+ 0.8899 lines. KEEP/DROP and the B2+ line use neutral colours.
- M1 v2: all 15 evidence strings in M1_label_sources_v2.csv occur in the cited files. DATA, CODE, AGENT (dashed) and HUMAN (dark) boxes are marked and have a legend. The flight year is given as "not recorded".
- Colour rule (pixels within 12 of #f47230 or #257de0):
  - Only L1 map v2 (true-class fills) and F1 (called LOSS/GROWTH) use the class colours.
  - S3 v3, P1, P2, P4, M1, M1 v2, R1 r5 and L2 v2 have 0 class-colour pixels.
  - The old R1 r4 and L2 do have class-colour pixels, which is why they were redrawn.
- Concern (minor): the M1 v2 title cites "logs/block7/M1_label_sources.csv", not "_v2". The two files are byte-identical, so no number is wrong.

## 4. B2F+ and B5+ kept out of LOCKED items: PASS

- B2F+ and B5+ appear 0 times in T3, T6, T5 and T1, and in no line of FACTS group 4 (LOCKED).
- I looked at the L1 map v2, L1 scores v2, L2 v2, F1 and S3 v3 (LOCKED rows). None shows B2F+ or B5+.
- T7 has a status column. Every B2F+ and B5+ row (DEV CV and v4T) says "post hoc, exploratory, DEV only".
- Minor: FACTS 19 and T9 give B5+ run times (DEV only) without the post hoc label. This is not a LOCKED item.

## 5. FACTS.md: PASS WITH CONCERNS

- There are 107 numbered single facts, and each has a source. They are in the nine required groups, in order.
- I found no paper sentences or paragraphs. Fact 55 quotes the pre-declared reading "advantage does not hold" from ROBUSTNESS_REPORT.md. That is a sourced quote, but it is close to interpretation.
- Rule breaks from earlier blocks: block2_log.md (Blocks 2 to 6) and the Block 5 and Block 6 auditor reports are covered (facts 90-106). I found no missing slip for those blocks.
- Missing from group 9: FACTS.md was built at 20:48:36, before these Block 7 slips, which are all in logs/block7/log.md:
  - the shell-loop failure of the R1 r5 and L2 v2 runs (20:49:53);
  - stage_repo.py run 1 stopping (20:51:25);
  - stage_repo_r2.py crashing after creating 07_Repo, against the rule that "07_Repo must not exist"; the human later approved continuing;
  - Part A work done after Gate 2.
- Fact 107 is the only Block 7 entry. The staged copy (07_Repo/results/paper_pack/FACTS.md) has the same gap.

## 6. 07_Repo: PASS WITH CONCERNS

- 07_Repo holds 145 files, with no .git folder.
- No excluded file types or marker files. No prediction, oof or per-crown file. No CSV has a treeID-like column: the 7 result CSVs are aggregate tables, and ideas_all_runs.csv is per idea. No JSON has a treeID key.
- Text scan for "<USER>", "<USER>", "<USER>", "<MACHINE>", e-mail addresses, `X:\` drive paths, \Users\ and /home/:
  - 1 hit in docs/reports/BENCHMARK_REPORT.md: "absolute <DRIVE>:\ paths" (a sentence, not a path; drive letter
    replaced in this repository copy).
  - The same hit is quoted in STAGING_REPORT.md.
  - The laptop path now reads "<DRIVE>/PROJECTS\GGS662_Project\05_PlanA".
- PNG text chunks contain only "Software: Matplotlib version3.11.2".
- STAGING_REPORT.md:
  - It lists all 144 other files with origin and both SHA-256 values. All 144 staged hashes match.
  - Sample of 15 (seed 7071): staged hashes all OK. The 13 copied files also match their origins. LICENSE and data/README.md are generated, so they have no origin.
  - The 4 generated files and the 5 scrubbed files are the only rows whose two hashes differ.
  - It records the scrubs, the left-out list, a "Needs a human decision" section (licence; aggregate tables and figures public pending the data owner; config; runs/) and the incident.
- LICENSE is exactly "TODO: licence to be chosen by the author" (plus a newline).
- README.md has TODO headings and states:
  - how to create the environment and how to run;
  - that the data are not included and why;
  - that the 30 Nov runs used Claude Code sub-agents;
  - that the SDK launchers ran with --dry-run only.
- data/README.md says the data cannot be shared publicly and has a TODO for the acknowledgement.
- The layout matches the brief. docs/ holds every requested file, the 4A/4B block reports, POSTHOC_BASELINE_REPORT, RUN_RECORD_v2 and 4 audit reports.
- Incident, confirmed from file times: 07_Repo, scripts/ and b2fplus.py were born at 20:51:35 on 3 Dec, before the human's approval at 13:44:39 on 4 Dec. All other files are from 13:45. b2fplus.py is identical to its origin. The incident is disclosed in the log and in STAGING_REPORT.md.
- Concerns (minor):
  - (a) STAGING_REPORT says the 4 generated files came from "logs/block7/stage_repo.py". stage_repo_r3.py made them.
  - (b) config_v2.ini was left out partly because it holds window coordinates. Yet the window IDs (W327600_7280500, W328100_7280750) and the CRS appear throughout the staged docs and FACTS. The human decision on coordinates should cover these too.

## 7. Guardrails in Block 7: PASS WITH CONCERNS

- Transcript: Block 7 starts at 20:40:49 on 3 Dec ("BLOCK 7: FIGURE FIXES"). The "ADD-ON" message at 20:38:31 comes earlier. There are 88 tool calls after the start; some entries are duplicated in the file.
- Searches: all are inside results/, final/, logs/, logs/block5/ or 07_Repo. None lists or searches a benchmark*, key* or LOCKED folder.
- The "benchmark/LOCKED" hits are all harmless: file names, grep strings, the sha256sum of explicit paths, and appends to logs.
- LOCKED data: only benchmark_v2/<LOCKED>/DENSITY/crowns.gpkg was read, by crs_check.py and figs_block7.py, for the map. The P figures load the DEV pair and DEV truth through locked_lib_v2. The stage scripts glob only harness/*.py and 07_Repo.
- No python -c and no bare python. The "python3 --version" hit is a grep pattern, not a run.
- No git: the hits are the text "No git repository was created". No network.
- Edits: every Edit and `sed -i` targeted a new copy made just before with `cp -n`: method_box_diagram_r3.py, fig_r1_r5.py, stage_repo_r2.py and stage_repo_r3.py. The only existing project file changed is FIGURES.md, by 3 allowed appends (20:44:10, 20:46:29, 20:50:14). Nothing was deleted.
- Order: Gate 1 ran 20:42:01-04, before Part A (20:42:33). Parts A-C ran and were hashed by 20:48:57. Part D started at 20:51:22. The human was asked at 20:52:08 and answered at 13:44:39. The auditor was called at 13:46:28, after Part D.
- Concern: the Part A addendum (R1 r5 and L2 v2, 20:49:35-20:50:14) ran after Gate 2 had declared Parts A-C complete and after the input hashes were taken. It is disclosed in the log. Its extra input, results/ideas_all_runs.csv, is not in input_hashes_parts_ABC.txt.
- Log times: all agree with file and transcript times to within 1-3 s, with two exceptions:
  - "2026-12-04 13:45:26 Human chose" is when the line was appended. The human actually answered at 13:44:39.
  - "20:51:25 Wrote stage_repo.py" is the run time. The Write happened at 20:51:22.
  - Both are minor. They are the same kind of slip as in Block 6.

## Summary

| Check | Verdict | Key evidence |
|---|---|---|
| 1 No existing file changed | PASS | 41/41 hashes OK; FIGURES.md prefix hash OK, 10 appended lines; old figures and LOCKED markers untouched |
| 2 Paper-pack numbers | PASS | Gate 1 and confusion matrices recomputed exactly; 20/20 sampled values agree (seed 7070) |
| 3 Figures | PASS WITH CONCERNS | All numbers match; map has units, CRS, scale bar and north arrow; colour rule kept; M1 title cites the non-_v2 CSV (identical content) |
| 4 B2F+/B5+ not in LOCKED items | PASS | 0 hits in T3, T6 and LOCKED facts or figures; T7 status column present |
| 5 FACTS.md | PASS WITH CONCERNS | Structure fine; Block 7 slips after 20:48 (fig-loop failure, stage run1/run2, 07_Repo created early, Part A after Gate 2) are missing from group 9 |
| 6 07_Repo | PASS WITH CONCERNS | No excluded or per-crown files, names, paths or .git; 144 hashes OK; generated-file origin names the wrong script; window IDs public while config was withheld for coordinates |
| 7 Guardrails | PASS WITH CONCERNS | No forbidden access, python -c, git or network; edits only on new copies; Part A addendum after Gate 2; two log times are append times |

Verdict: PASS WITH CONCERNS
