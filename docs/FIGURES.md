# Block 5 figures: list, sources, numbers, example crowns

3 Dec 2026. Presentation figures and uncertainty statistics. Nothing was fitted or scored, and no method changed.
The locked test was not run again.
- **LOCKED figures and statistics** use only `results/locked_v4_table.csv`, `results/locked_v4_predictions.csv`,
  `results/locked_v4_summary.json` (window id) and the LOCKED crowns outline file
  (`benchmark_v2/W327600_7280500/DENSITY/crowns.gpkg`, layer crowns, plus its DENSITY_LINE twin to confirm they are
  identical).
- **Point-cloud pictures (P1–P5)** use DEV only.
- **Format:** all PNG, 300 dpi, base font 16 pt.
- **Class colours** are those of fig_map_dev.png (`harness/make_block4a_figures.py`): NONE #b0b0b0, LOSS #f47230,
  GROWTH #257de0. On the maps, wrong NONE crowns are #474747, as in fig_map_dev.png.

Every number drawn is recorded, with its source, in these files:
- `logs/block5/fig_points_r2_numbers.json` (P1, P3, P4, P5);
- `fig_p2_r3_numbers.json` (P2);
- `fig_charts_numbers.json` (C1, C2, L1, L2);
- `fig_r1_r4_numbers.json` (R1);
- `results/figs_final/stats_table.csv` and `confusion_matrices.csv` (S1–S3).

`logs/block5/check_numbers.py` compared 88 of these numbers with `BLOCK4A_REPORT.md`, `BLOCK4B_REPORT.md` (and
ROBUSTNESS_REPORT.md) and `locked_v4_table.csv`: **0 disagree** (`logs/block5/check_numbers.json`).

## Example crowns: rule written before plotting

Chosen at 2026-12-03 19:37:43 by `logs/block5/select_examples.py`, before any plotting script existed. The output is
`logs/block5/EXAMPLE_RULES.md` and `examples.json`.

**Rules.** All use DEV, DENSITY. "Count" = `n_returns_epoch1` in `key_v4/truth.csv` (epoch1 returns ≥ 1.3 m).
Ties are broken by the area closest to the candidate set's median area, then by the lowest treeID.

| figure | rule | treeID | class | count | area m² |
|---|---|---|---|---|---|
| P1 | NONE crown with count closest to the NONE median (51) | 1192 | NONE | 51 | 10 |
| P2 | NONE crown with count closest to 5 / 30 / 150 | 821 / 1389 / 1407 | NONE | 5 / 30 / 149 | 4 / 9 / 22 |
| P3, P4 | LOSS, target −40 %, within 1 percentage point of target in both v4 and v4T (63 candidates); area closest to their median (10 m²) | 777 | LOSS | 49 | 10 |
| P5 | the 50 m × 50 m block at the centre of the DEV window | x 328200–328250, y 7280850–7280900 | | | |

## Figures (current version first; superseded versions kept, never overwritten)

| file | content | sources | numbers shown |
|---|---|---|---|
| **P1_crown_side_view_r2.png** | crown 1192, epoch1 and epoch2 side view, P95 lines | v4 DEV DENSITY pair, through `harness/locked_lib_v2._load_pair_any` (DEV; key files read as DEV lines) | epoch1: 51 returns ≥ 1.3 m, P95 5.10 m; epoch2: 759 returns, P95 5.13 m. Counts equal `key_v4/truth.csv` |
| **P2_sparse_p95_three_crowns_r3.png** | crowns 821, 1389, 1407; epoch1 over epoch2, both P95 lines | as P1 | 821: 5 returns, P95 4.58 / 5.07 m; 1389: 30, 5.70 / 5.83 m; 1407: 149, 4.42 / 4.45 m (epoch1 / epoch2) |
| **P3_planted_change_four_ways_r2.png** | crown 777 at full density: original, LOSS by scaling, GROWTH +10 % (illustration), LOSS by top removal | `key_v2/fulldensity/W328100_7280750/full_before.laz` and `full_after.laz`, `key_v4T/full_deleted_index.npy`, DEV DTM and crowns, `key_v3/nuisance.csv` (DEV lines) | P95 3.46 m (original); 2.07 m, −40.3 % (scaling); 2.08 m, −39.9 % (top removal). Each equals `key_v4/truth.csv` or `key_v4T/truth.csv` to 1e-6 (checked in the script). The GROWTH panel has no number. |
| **P4_concept_summary_vs_matched_r2.png** | crown 777: left, two P95 lines and their difference; right, each epoch1 first return ≥ 1.3 m joined to its K = 5 nearest epoch2 first returns | v4 DEV DENSITY pair; the neighbour rule of `final/primary_imports/common.py` (read only) | epoch1 P95 3.39 m, epoch2 P95 2.06 m, difference −1.33 m (−39.2 %); 47 epoch1 first returns, 235 pairs, K = 5 |
| **P5_title_3d_view_r2.png** | 3D view of the 50 m block, epoch2, coloured by height | v4 DEV DENSITY pair | axes only (131,588 points drawn) |
| **C1_leak_history.png** | epoch2-only classifier score, versions 1–4, chance line | `results/probes.json`, `probes_v2.json`, `probes_v3.json`, `probes_v4.json` (P1 "mean"); v3/v4 equal `baselines_dev_v3/_v4.json` B3/DENSITY | 0.762, 0.741, 0.505, 0.516; chance 0.333 |
| **C2_robustness_v4_vs_v4T.png** | primary score and LOSS recall, B2+ / PRIMARY / SECONDARY, v4 (DEV CV) and v4T Test 1, DENSITY | `results/dev_final_table.csv`, `results/robustness_v4T_table.csv` | primary v4 → v4T: B2+ 0.890 → 0.889, PRIMARY 0.952 → 0.817, SECONDARY 0.948 → 0.924; LOSS recall: 0.980 → 0.976, 0.980 → 0.577, 0.976 → 0.908 |
| **L1_locked_scores.png** | LOCKED primary score, 8 methods: DENSITY all crowns, and DENSITY_LINE covered crowns | `results/locked_v4_table.csv` | DENSITY: B0 0.333, B1 0.618, B2 0.858, B2+ 0.888, B3 0.474, B4 0.339, PRIMARY 0.939, SECONDARY 0.940. DENSITY_LINE covered: 0.333, 0.610, 0.844, 0.889, 0.486, 0.340, 0.925, 0.943. Covered 853 of 1594; 741 uncovered (stated on the figure). |
| **L1_locked_wrong_right_map.png** | LOCKED DENSITY crowns wrong or right for B2+, PRIMARY and SECONDARY, wrong coloured by true class | `results/locked_v4_predictions.csv`, LOCKED crowns outline | wrong (of 1594): B2+ 193 (NONE 143, LOSS 4, GROWTH 46); PRIMARY 134 (115, 3, 16); SECONDARY 70 (34, 5, 31) |
| **L2_dev_vs_locked.png** | DEV (4-fold CV) against LOCKED, DENSITY, 3 methods | `results/dev_final_table.csv`, `results/locked_v4_table.csv` | DEV / LOCKED: B2+ 0.890 / 0.888; PRIMARY 0.952 / 0.939; SECONDARY 0.948 / 0.940 (y axis starts at 0.8, stated) |
| **R1_fig_ideas_redrawn_r4.png** | fig_ideas.png redrawn: labels kept clear of every marker, with leader lines; legend below the panels | `results/ideas_all_runs.csv`, `results/dev_final_table.csv` | the 24 (predicted, actual) points as in ideas_all_runs.csv; B2 0.8506, B2+ 0.8899 |
| **S3_differences_intervals_r3.png** | the six bootstrap differences with 95 % intervals | `results/figs_final/stats_table.csv` | see STATS.md |

**Superseded and kept.** These are not overwritten. Each was replaced for layout or wording only; the numbers are
unchanged.

| file | why it was replaced |
|---|---|
| P1_crown_side_view.png, P3_planted_change_four_ways.png | identical content; replaced so the set comes from one script version (r2) |
| P2_sparse_p95_three_crowns.png | panel titles overlapped |
| P2_sparse_p95_three_crowns_r2.png | squeezed layout |
| P4_concept_summary_vs_matched.png | right-hand title too long; a P95 label was hidden under points |
| P5_title_3d_view.png | title said "savanna" (not sourced) and "from above" (the view is oblique) |
| R1_fig_ideas_redrawn.png | labels touched markers |
| S3_differences_intervals.png | the zero line crossed a label |
| S3_differences_intervals_r2.png | labels pushed into the title |

The failed script runs are kept too: `fig_r1_r2.py` and `fig_r1_r3.py`, with their logs.

## Statistics (S1–S3)

`results/figs_final/STATS.md`, `stats_table.csv` and `confusion_matrices.csv`, from `logs/block5/stats.py`.
- Seed 20261203, 2000 resamples.
- Blocks are the 50 m × 50 m cells of the EPSG:32736 grid that hold each crown's outline centroid.
- Primary score = pooled mean of the three class recalls.

| case | difference | point | 95 % interval | blocks |
|---|---|---|---|---|
| LOCKED DENSITY, all crowns | PRIMARY − B2+ | +0.0516 | [+0.0316, +0.0696] | 33 |
| LOCKED DENSITY, all crowns | SECONDARY − B2+ | +0.0521 | [+0.0308, +0.0723] | 33 |
| LOCKED DENSITY_LINE, covered crowns | PRIMARY − B2+ | +0.0361 | [+0.0095, +0.0623] | 19 |
| LOCKED DENSITY_LINE, covered crowns | SECONDARY − B2+ | +0.0539 | [+0.0317, +0.0756] | 19 |
| v4T Test 1 DENSITY | PRIMARY − B2+ | −0.0672 | [−0.0934, −0.0443] | 27 |
| v4T Test 1 DENSITY | SECONDARY − B2+ | +0.0384 | [+0.0185, +0.0579] | 27 |

- **Pooled vs fold-mean.** The v4T point estimates are pooled scores, so they differ from the fold-mean differences in
  ROBUSTNESS_REPORT.md (−0.0714 for PRIMARY − B2+).
- **Few blocks.** There are only 19–33 blocks, so these intervals rest on few independent units.
- **What the interval covers.** It covers spatial resampling of crowns for fixed predictions, not refitting.

## Run record (M1)

`results/figs_final/RUN_RECORD.md`, from the six `*.meta.json` files and the start/end text files only.
- **Model:** claude-opus-5-5, for all six.
- **Harness name and version, and token counts:** "not recorded" in those files. The trace `.jsonl` files carry
  "version" 2.1.332 and per-message usage; they were not used, and this is noted there.
- **Minutes:** run 1 11.5 + 15.3; run 2 24.1 + 7.5; run 3 13.6 + 29.0 (researcher + sceptic).

## Choices and deviations

1. **P3 GROWTH panel.** The brief asks for one crown in four panels, but a benchmark crown carries only one edit. The
   GROWTH +10 % panel applies the v2 GROWTH rule (`scripts/build_benchmark_v2.py` L155–163) to crown 777 for the
   figure. It is labelled "illustration only", and it shows no number.
2. **Side views** use the easting offset from the crown's outline centroid as the horizontal axis.
3. **P4 uses K = 5.** The fitted K (5 or 10) is not saved in any result file, so K = 5, the smaller candidate, is
   shown and stated on the figure. The script checked its neighbour pairs against
   `common.pooled_neighbor_ratios(pair, K=5)` for crown 777: identical.
4. **L1 map** shows DENSITY, the all-crowns variant.
5. **Log times.** Two lines in `logs/block2_log.md` carried hand-typed times that were wrong; a correction was
   appended, with the true times taken from the files.
6. **Bare python, attempted.** A shell command contained a stray bare `python3`. The permission system denied it
   before it ran, and it is logged.
7. **One pre-run correction.** One line of `stats.py` (the npz save) was corrected before the script was first run.

## Files made

- **results/figs_final/** (in use): P1_crown_side_view_r2.png, P2_sparse_p95_three_crowns_r3.png,
  P3_planted_change_four_ways_r2.png, P4_concept_summary_vs_matched_r2.png, P5_title_3d_view_r2.png,
  C1_leak_history.png, C2_robustness_v4_vs_v4T.png, L1_locked_scores.png, L1_locked_wrong_right_map.png,
  L2_dev_vs_locked.png, R1_fig_ideas_redrawn_r4.png, S3_differences_intervals_r3.png, STATS.md, stats_table.csv,
  confusion_matrices.csv, RUN_RECORD.md, FIGURES.md.
- **results/figs_final/** (superseded, kept): the 9 PNGs listed above.
- **logs/block5/:**
  - scripts: select_examples.py, fig_points.py, fig_points_r2.py, fig_p2_r3.py, fig_charts.py, fig_r1_r2.py
    (failed), fig_r1_r3.py (failed), fig_r1_r4.py, stats.py, fig_s3_r2.py, fig_s3_r3.py, run_record.py,
    check_numbers.py;
  - their logs and numbers files; EXAMPLE_RULES.md, examples.json, stats_bootstrap_draws.npz, check_numbers.json.

## Auditor findings (added unedited: byte copy of logs/block5/auditor/AUDIT.md)

# Auditor report: Block 5

- **Who:** an independent auditor sub-agent (Claude Code). It had no part in making the Block 5 figures.
- **When:** 2026-12-03, from about 19:48 to 19:53 EST (-0500).
- **Scope:** results/figs_final/, logs/block5/, and the Block 5 part of the main-session transcript.
- **Ground rules kept:**
  - The only LOCKED file I opened was the outline file, by its exact path:
    benchmark_v2/W327600_7280500/DENSITY/crowns.gpkg, read in a2_recompute.py for the block centroids.
  - For the LOCKED DENSITY_LINE twin I only read the file time with `stat`.
  - I read no LOCKED point cloud, DTM or key line.
  - I read key files line by line and kept only the header and lines starting with "W328100_7280750,".
  - Every `find` pruned benchmark*. My file-change check also pruned key*.
  - I ran no run_locked_once script and touched no go/started/done file.
  - I ran Python only through harness\run_py.bat.

**Scripts I wrote** (all in logs/block5/auditor/):
- **a1_select.py:** picks the ten numbers at random.
- **a2_recompute.py** (log: a2_recompute.log): recomputes the ten numbers, two confusion matrices and the bootstrap. It
  also recomputes the P1/P2 sparse P95s from the DEV pair.
- **a3_transcript.py** (log: a3_transcript.log): scans the transcript for the watched words, for denied calls, and
  for Read/Write/Edit targets.
- **a3b_allshell.py** (log: a3b_allshell.log): lists every shell command after "BLOCK 5 GOAL".

## Check 1. Ten random numbers: PASS (10 of 10 agree)

**How the numbers were chosen.**
- I typed the "numbers shown" column of the draft FIGURES.md table into three pools:
  - LOCKED: 33 numbers;
  - point cloud P1–P4: 24 numbers;
  - other: 39 numbers.
- `random.Random(5)` then drew 3, 2 and 5 numbers from these pools, in that order.
- I read each number from the PNG with the Read tool.

| # | figure | on the figure | recomputed / read from source | source | agree |
|---|---|---|---|---|---|
| 1 | L1_locked_scores.png | "covered crowns (853 of 1594)"; "741 crowns have no epoch1 return ≥ 1.3 m" | 853 covered of 1594, 741 not covered. All 741 uncovered rows have epoch1_returns = 0, and no covered row has 0. | locked_v4_predictions.csv, DENSITY_LINE | yes |
| 2 | L1_locked_wrong_right_map.png | PRIMARY wrong on 134 (NONE 115, LOSS 3, GROWTH 16) | 134 (115 / 3 / 16). B2+ 193 (143/4/46) and SECONDARY 70 (34/5/31) also agree. | locked_v4_predictions.csv, DENSITY | yes |
| 3 | L1_locked_scores.png | DENSITY B1 0.618 | 0.617867 from predictions; table 0.6178671585609093 | locked_v4_predictions.csv; locked_v4_table.csv | yes |
| 4 | P3_planted_change_four_ways_r2.png | scaling "P95 2.07 m (-40.3 %)" | p95_full_after_m 2.0689, before 3.4637, change −40.27 % (true_change_pct −40.2691). Top removal: 2.08, −39.95 % (figure −39.9 %) | key_v4/truth.csv and key_v4T/truth.csv, DEV lines, crown 777 DENSITY | yes |
| 5 | P2_sparse_p95_three_crowns_r3.png | treeID 1389 "30 epoch1 returns ≥ 1.3 m" | n_returns_epoch1 = 30. From the DEV pair: 30 returns ≥ 1.3 m, P95 5.70 (figure 5.70); epoch2 370, P95 5.8255 (figure 5.83) | key_v4/truth.csv DEV line; `_load_pair_any(DEV, "DENSITY")` | yes |
| 6 | C1_leak_history.png | v4 0.516 | 0.5157439783821242 (probes_v4.json "window" is the DEV window) | results/probes_v4.json P1 mean | yes |
| 7 | C2_robustness_v4_vs_v4T.png | v4T B2+ primary 0.889 | fold mean recomputed from predictions 0.8887; table primary_cv_mean 0.888700 (pooled would be 0.8875) | robustness_v4T_predictions.csv, robustness_v4T_table.csv | yes |
| 8 | C2_robustness_v4_vs_v4T.png | v4 B2+ LOSS recall 0.980 | 287 / 293 = 0.979522; table 0.9795221843003413 | oof_predictions_dev_final.csv; dev_final_table.csv | yes |
| 9 | S3_differences_intervals_r3.png | LOCKED DENSITY all, PRIMARY − B2+, upper end +0.070 | 0.069564 (my reproduction with the same seed gives the same value) | stats_table.csv; check 3 | yes |
| 10 | S3_differences_intervals_r3.png | LOCKED DENSITY_LINE covered, SECONDARY − B2+, point +0.054 | 0.053936 from predictions | locked_v4_predictions.csv | yes |

**Extra P-figure check.** I recomputed the remaining P1/P2 values independently from the DEV pair (count ≥ 1.3 m and
linear P95 per crown).
- Crown 1192: 51 and 759 returns, P95 5.095 and 5.131. The figure shows 5.10 and 5.13.
- Crown 821: 5 and 55 returns, P95 4.58 and 5.069. The figure shows 4.58 and 5.07.
- Crown 1407: 149 and 1471 returns, P95 4.422 and 4.445. The figure shows 4.42 and 4.45.
- The counts equal key_v4 n_returns_epoch1 and n_returns_epoch2.

The main session's own check_numbers.json reports 88 checks, all_ok true.

## Check 2. Two confusion matrices: PASS

I recomputed both matrices with pd.crosstab from the prediction files. Each is cell-for-cell equal to
confusion_matrices.csv and to the tables in STATS.md.

**LOCKED DENSITY_LINE, covered crowns, PRIMARY** (n = 853; rows are the true class):

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 527 | 18 | 56 |
| LOSS | 3 | 113 | 2 |
| GROWTH | 8 | 0 | 126 |

- Recalls: 0.8769, 0.9576, 0.9403.
- Primary score: 0.9249, the same as STATS.md and L1 (0.925).

**v4T Test 1 DENSITY, B2+** (test == "transfer", subset == "all", n = 1951):

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1170 | 5 | 190 |
| LOSS | 4 | 286 | 3 |
| GROWTH | 50 | 0 | 243 |

- Recalls: 0.8571, 0.9761, 0.8294.
- Pooled primary score: 0.8875, the same as STATS.md.

## Check 3. Bootstrap interval: PASS (reproduced exactly); method sound with stated limits

**My own implementation.** I wrote it from the definition in stats.py, with my own code path:
- block = (floor(cx/50), floor(cy/50)) of the centroid of each outline (geopandas);
- per resample, the crowns of the drawn blocks are concatenated;
- the pooled mean of the three recalls is computed for each method on the same draw;
- the difference is taken against B2+.

**Own seed (default_rng(777)), LOCKED DENSITY all:**
- PRIMARY − B2+: point +0.051599, 95 % [0.0323, 0.0700]. The table gives [0.0316, 0.0696], so the ends differ by
  about 0.0007 and 0.0004.
- SECONDARY − B2+: [0.0305, 0.0715]. The table gives [0.0308, 0.0723].
- This is the size of difference expected from seed noise alone.

**Same seed (20261203) and same draw order** (one `integers(0, nb, (2000, nb))` per case, in the order LOCKED DENSITY
all, LOCKED DENSITY_LINE covered, v4T Test 1):
- All six intervals equal stats_table.csv to 6 decimals.
- All six vectors of 2000 differences equal logs/block5/stats_bootstrap_draws.npz (np.allclose).
- The block counts also agree: 33, 19 and 27.

**Is the method sound?** Mostly yes: it is paired, uses spatial blocks and has no refit, and the code matches the
description. Its limits:
- **Few blocks.** There are only 19–33 blocks, so the percentile intervals are probably a little too narrow; with
  few clusters the cluster bootstrap tends to under-cover.
- **Unequal blocks.** In LOCKED DENSITY, blocks hold 1 to 82 crowns (median 59), and edge blocks are partial.
- **Block size.** 50 m is a choice that nothing in the data justifies. Correlation beyond 50 m is not captured.
- **One window.** The LOCKED intervals describe one window, not other sites.
- **Fixed predictions.** Only resampling of crowns is covered. Refit variance is not.

STATS.md and the draft FIGURES.md state the first and last limits. No resample had an empty class
(resamples_with_empty_class = 0). The conclusions do not depend on these limits: the intervals are far from 0, except
LOCKED DENSITY_LINE covered PRIMARY − B2+ (lower end +0.009, 0.4 % of resamples ≤ 0), which should be called
"marginal".

## Check 4. No LOCKED point cloud or key data opened: PASS

**Code review of every script in logs/block5/:**
- **select_examples.py** reads:
  - config_v2.ini (asserts role DEV);
  - key_v4 and key_v4T truth, line-filtered to "W328100_7280750";
  - the DEV DENSITY crowns.gpkg.
- **fig_points.py and fig_points_r2.py** use `dev = L.dev_window("v4")`.
  - `K._load_pair_any(dev)`, `K._load_truth_any(dev)` and `K.nuisance_any(dev)` call `_guard`, which raises for any
    non-DEV window unless the go conditions hold. They read key files line by line (`_window_csv`).
  - P3 reads key_v2/fulldensity/W328100_7280750/full_before.laz and full_after.laz, key_v4T/full_deleted_index.npy
    (an index into the DEV full-density cloud), and the DEV dtm.tif and crowns.
  - P4 imports final/primary_imports/common.py and only reads it.
- **fig_p2_r3.py:** the same DEV loader calls.
- **fig_charts.py** reads probes*.json, baselines_dev_v3/_v4.json, ideas_all_runs.csv, dev_final_table.csv,
  robustness_v4T_table.csv, locked_v4_table.csv, locked_v4_predictions.csv and locked_v4_summary.json (for the
  window id). It also reads the LOCKED DENSITY and DENSITY_LINE crowns.gpkg outline files only.
- **stats.py** reads locked_v4_predictions.csv, oof_predictions_dev_final.csv, robustness_v4T_predictions.csv,
  locked_v4_summary.json, and the LOCKED and DEV DENSITY crowns.gpkg.
- **fig_r1_r2/r3/r4.py** read dev_final_table.csv and ideas_all_runs.csv.
- **fig_s3_r2/r3.py** read stats_table.csv.
- **run_record.py** reads runs/runN/traces/*.meta.json and runs/runN/*_start/end.txt.
- **check_numbers.py** reads the numbers JSON files, locked_v4_table.csv, stats_table.csv, confusion_matrices.csv,
  robustness_v4T_table.csv and the report .md files.
- **Result:** no script opens a LOCKED laz, the LOCKED dtm, nuisance.csv rows of LOCKED, key_v2/*/W327600_7280500, or
  any go/started/done file. Every output file is opened with mode "x" (exclusive create) or written behind an
  exists-check.

**Transcript scan.** Block 5 starts at 2026-12-04T00:35:27Z (19:35:27 EST). After it there are 93 tool_use entries.
Watched words: W327600, benchmark, key_v, HUMAN_GO, run_locked_once, LOCKED_STARTED/DONE, "python -c", and bare
python/python3.

| hit | what it is | judgement |
|---|---|---|
| Write select_examples.py, fig_points.py, fig_p2_r3.py, fig_charts.py, stats.py ("benchmark", "key_v") | script text naming DEV paths and the LOCKED outline file | OK (covered by the code review) |
| 00:39:45 Bash ("key_v") | appends the time correction to block2_log.md; the words are inside the log text | OK |
| 00:46:17 Bash ("benchmark") | appends to the log, then `find . -path ./benchmark -prune -o -path ./benchmark_v2 -prune -o -path ./benchmark_v4T -prune -o -newermt ...` | OK: all three benchmark* folders, which are all that exist, were pruned. Minor: key_v2/key_v3 were not pruned, so find read file metadata (times) under key folders, possibly including a LOCKED subfolder of key_v2. No file content was opened, and the output was filtered to files changed since 19:36. |
| 00:46:25 Bash ("python3") | `...; python3 2>/dev/null; ...` | **Denied** by the permission classifier ("Permission for this action was denied by the Claude Code auto mode classifier"). The whole command did not run. Confirmed. |
| 00:46:35 Bash ("python3") | the log line disclosing the attempt, then the same command without python3 | OK |
| 00:47:20 Write figures_main.md; 00:47:49 Agent (this audit's prompt) | text only | OK |

- There was no "python -c" and no run_locked_once call. The only bare python is the denied one.
- Every Python run used `cmd //c "harness\\run_py.bat -B logs\\block5\\..."`.
- Read calls opened only PNGs in results/figs_final.
- Write/Edit calls targeted only new files in logs/block5/, plus the scratchpad draft.
- All writes to logs/block2_log.md were `cat >>` appends (9 times). No sed -i or Edit touched it.
- Some entries appear twice with no timestamp. They are duplicate transcript records of the same calls.
- Note: the deviation line in block2_log.md says the stray python3 happened "again". Block 5 has only one such
  attempt, so "again" must refer to an earlier block.

**The two hand-typed times** are in logs/block2_log.md L1023 ("19:44-19:49 Surveyed sources") and L1027 ("19:50
select_examples.py"). They are wrong:
- the transcript shows the survey commands at 00:36:10–00:36:50Z (19:36);
- select_examples.py was run at 00:37:41Z;
- the file times are 19:37:41 and 19:37:43;
- examples.json gives chosen_at 19:37:43.

A "CORRECTION (19:39:46)" line was appended (Bash at 00:39:45Z) and gives the true times. The original lines were left
in place, not edited. Confirmed.

The "one pre-run correction" to stats.py is also confirmed: Write at 00:44:21Z, Edit of the np.savez line at
00:44:27Z, and the run started at 19:44:32. Small timing note: the transcript timestamps run a few seconds ahead of the
file mtimes (for example, the fig_charts.py Write is at 00:42:08Z but the file mtime is 19:42:15). This is not material.

## Check 5. No existing file changed: PASS

**Files changed since 19:36.** `find` from ROOT for files changed since 2026-12-03 19:36:00 (pruning benchmark,
benchmark_v2, benchmark_v4T, key, key_v2, key_v3, key_v4 and key_v4T) finds only:
- files inside results/figs_final/ and logs/block5/;
- logs/block2_log.md;
- the parent folders logs/ and results/, whose times change when a subfolder is added.

**Birth times.** Every file in results/figs_final/ and logs/block5/ was born at or after 19:36. results/figs_final was
born at 19:39:27 and logs/block5 at 19:36:10. None is older.

**logs/block2_log.md.**
- It was born 2026-11-29 22:54:28 and modified at 19:47:53 (the last append).
- The "## Block 5" heading is at L1016, after two blank lines that the first append added.
- The Block 5 text runs from L1016 to L1057 (end of file).
- No earlier copy of the file exists, so I could not compare it byte for byte. Instead, the transcript shows that
  every Block 5 write to it was an append (`cat >>`), and no Block 5 script names it. So the part before
  "## Block 5" is unchanged, as far as the record shows.

**Protected files** were not changed after 19:31:50:

| file | modified |
|---|---|
| final/HUMAN_GO.txt | 19:23:16 |
| LOCKED_STARTED.txt | 19:24:04 |
| LOCKED_DONE.txt | 19:31:50.45 |
| results/locked_v4_table.csv | 19:31:50.43 |
| locked_v4_predictions.csv | 19:31:50.45 |
| locked_v4_summary.json | 19:31:50.45 |

**Inputs.** The inputs Block 5 read are all older than Block 5:

| file | modified |
|---|---|
| key_v4/truth.csv | 11-30 |
| key_v4T/truth.csv | 12-03 18:13 |
| key_v3/nuisance.csv | 11-30 |
| key_v4T/full_deleted_index.npy | 12-03 18:12 |
| DEV key_v2 full-density files | 11-29 |
| DEV benchmark_v2 files | 11-29 |
| LOCKED outline files (time read with stat) | 11-29 |
| harness/locked_lib_v2.py | 12-03 17:53 |
| harness/loader.py | 11-30 |

## Figure notes (presentation only; no wrong numbers found)

1. **Class colours used for other meanings.** The class colours are right on the maps: L1 map wrong-GROWTH #257de0,
   wrong-LOSS #f47230, wrong-NONE #474747. But the same colours carry other meanings elsewhere:
   - GROWTH blue #257de0 marks the PRIMARY method in L1_locked_scores and the PRIMARY − B2+ intervals in S3.
   - LOSS orange #f47230 marks the "leaky" v1/v2 bars in C1 and the v4T series in C2.
   - In P2 and P4, epoch2 is light blue (#8fb8e8), close to the GROWTH hue.

   An audience may read these as classes. Consider neutral method colours.
2. **v4T PRIMARY − B2+ differs between C2 and S3.** C2 shows fold means (0.889 and 0.817, a difference of −0.072).
   S3 shows the pooled difference (−0.067). Each is labelled correctly, and STATS.md and FIGURES.md explain this, but
   the figures themselves do not. A short footnote on S3 would help.
3. **Truncated axes.** C2's left panel starts its y axis at 0.5, and L2 starts at 0.8. The ticks show this, but bar
   lengths overstate the gaps. L2 states it; C2 does not.
4. **P2 points below 1.3 m.**
   - P2 plots epoch1 points below 1.3 m (for example about 0.9–1.1 m in crowns 1389 and 1407).
   - But the panel titles count only returns ≥ 1.3 m, and P2 has no 1.3 m line (P1 has one).
   - A viewer counting dots will not get 30 or 149.
5. **S3 interval called "marginal".** The LOCKED DENSITY_LINE covered PRIMARY − B2+ interval [+0.009, +0.062] is
   close to 0 and should be described as marginal in the talk.
6. **Numbers without a source.** None found: every number checked has a source in the numbers JSON files, the stats
   files or the result tables. P3's GROWTH panel is labelled "illustration only" and shows no number, as stated.

## Summary

| check | verdict | key evidence |
|---|---|---|
| 1. Ten random figure numbers | PASS | 10 of 10 agree (3 LOCKED, 2 point-cloud, 5 other; seed 5). The P1/P2 P95s, recomputed from the DEV pair, also agree. |
| 2. Two confusion matrices | PASS | LOCKED DENSITY_LINE covered PRIMARY and v4T Test 1 B2+ are cell-for-cell equal to confusion_matrices.csv and STATS.md. |
| 3. Bootstrap interval | PASS | Same seed: all 6 intervals and all 2000-draw vectors match exactly. Own seed: the ends are within 0.001. The method is sound, but 19–33 blocks is few. |
| 4. No LOCKED point cloud or key data | PASS | Code review: DEV-guarded loaders, LOCKED outline file only. Transcript: 1 bare python3, denied before it ran. Both wrong log times corrected by an appended line. Minor: an unpruned key_v* traversal read file times only. |
| 5. No existing file changed | PASS | Only new files in figs_final/ and block5/, plus appends to block2_log.md. The locked_v4_* and go/started/done files are unchanged since 19:31:50. |
| Figures | notes | Class colours reused for methods and series; C2 fold mean against S3 pooled; P2 shows sub-1.3 m points; truncated axes. |

**Overall verdict: PASS.** Block 5 numbers are correct and traceable. No LOCKED point cloud or LOCKED key data was
opened, the locked test was not re-run, and no existing file was changed except by appending to
logs/block2_log.md. The figure notes are presentation fixes and need no recomputation.


## Block 7 additions (appended 3 Dec 2026; one line per new file: file | what it shows | source data)

- L1_locked_wrong_right_map_v2.png | LOCKED DENSITY crowns wrong/right for B2+, PRIMARY, SECONDARY; axes in metres, CRS WGS 84 / UTM zone 36S read from the outline file, 50 m scale bar, grid-north arrow, % of crowns correct in titles | results/locked_v4_predictions.csv; benchmark_v2/W327600_7280500/DENSITY/crowns.gpkg (outline only)
- S3_differences_intervals_v3.png | the six bootstrap differences with plain row names and a footnote that the intervals (19 to 33 blocks) are rough | results/figs_final/stats_table.csv
- F1_false_growth.png | LOCKED DENSITY: true-NONE crowns called GROWTH / LOSS for B2+ (137 / 6), PRIMARY (88 / 27), SECONDARY (28 / 6) | results/figs_final/confusion_matrices.csv
- P2_sparse_p95_three_crowns_r4.png | P2 with a labelled dashed line at 1.3 m; epochs in neutral greys | v4 DEV DENSITY pair via harness/locked_lib_v2._load_pair_any; logs/block5/examples.json
- P1_crown_side_view_r3.png | P1 with epochs in neutral greys and a 1.3 m line (colour rule A5) | v4 DEV DENSITY pair via harness/locked_lib_v2._load_pair_any; logs/block5/examples.json
- P4_concept_summary_vs_matched_r3.png | P4 with epochs, match lines and difference arrow in neutral colours (colour rule A5) | v4 DEV DENSITY pair; final/primary_imports/common.py neighbour rule (read only)
- M1_method_box_diagram.png | method box diagram, first layout (superseded by _v2: one arrow crossed other boxes, some labels overflowed) | labels and evidence: logs/block7/M1_label_sources.csv (facts from final/ and results/)
- M1_method_box_diagram_v2.png | method box diagram: data, fixed-code, agent and human steps from the full-density cloud to the statistics; flight year "not recorded in final/ or results/" | logs/block7/M1_label_sources_v2.csv (same facts as M1_label_sources.csv, line breaks only differ)
- R1_fig_ideas_redrawn_r5.png | R1 with KEEP markers and the B2+ line in neutral colours (colour rule A5; r4 used the GROWTH blue and LOSS orange) | results/ideas_all_runs.csv; results/dev_final_table.csv
- L2_dev_vs_locked_v2.png | L2 with neutral series colours (colour rule A5; the original drew LOCKED in the GROWTH blue) | results/dev_final_table.csv; results/locked_v4_table.csv
- M1_method_box_diagram_v3.png | method box diagram, same as _v2; the title now cites the label-source file this run wrote (Block 7b) | logs/block7/M1_label_sources_v3.csv (byte-identical to M1_label_sources_v2.csv)


## Block 8 additions (appended 4 Dec 2026; one line per new file: file | what it shows | source data)

- C2_robustness_v4_vs_v4T_v3.png | C2 with fold-mean primary scores (0.890/0.889, 0.952/0.817, 0.948/0.924) and pooled LOSS recall; plain names; note on the pooled S3 differences below the panels | results/dev_final_table.csv, results/robustness_v4T_table.csv (primary_cv_mean; recall LOSS); results/figs_final/stats_table.csv (note)
- C2_robustness_v4_vs_v4T_v3_numbers.csv | every number drawn in C2 v3 with its source row | as C2 v3
- M1_method_box_diagram_v4.png | coloured method overview, 3 phase bands, 9 numbered steps tagged DATA/CODE/AGENT/HUMAN (superseded by _v4_r2: the "Agents discover" band title runs past its band) | M1_method_box_diagram_v4_label_sources.csv
- M1_method_box_diagram_v4_label_sources.csv | label evidence for M1 v4 (each quote found in its file; "(2024)" from BENCHMARK_REPORT.md line 8) | final/, results/, config_v2.ini, BENCHMARK_REPORT.md
- M1_method_box_diagram_v4_r2.png | M1 v4 with band titles at 18 pt (fits the bands); paper version | M1_method_box_diagram_v4_r2_label_sources.csv
- M1_method_box_diagram_v4_r2_label_sources.csv | label evidence for M1 v4_r2 (same content as the v4 file) | final/, results/, config_v2.ini, BENCHMARK_REPORT.md
- L1_locked_wrong_right_map_v3_local.png | L1 map v2 with axes as metres from the window's south-west corner (0-250), no absolute coordinates; scale bar, north arrow, accuracies, CRS name kept | results/locked_v4_predictions.csv; locked crowns outline (path in logs/block8/figs_block8_r2.py); corner from config_v2.ini
- L1_locked_wrong_right_map_v3_local_numbers.csv | every number drawn in the map | as the map
- RQ1_panel.png | RQ1 2x2 (superseded by _r2: the "chance" label sits over a bar in (a)) | as RQ1_panel_r2
- RQ1_panel_numbers.csv | numbers drawn in RQ1_panel | as RQ1_panel_r2
- RQ1_panel_r2.png | RQ1: (a) locked scores, all crowns, 8 methods; (b) one flight line removed, covered crowns; (c) development vs locked for the tuned baseline and agent methods 1, 2; (d) four locked differences with 95 % intervals | results/locked_v4_table.csv, results/dev_final_table.csv, results/figs_final/stats_table.csv (checked against paper_pack T3, T5)
- RQ1_panel_r2_numbers.csv | every number drawn in RQ1_panel_r2 with its source row | as RQ1_panel_r2
- RQ2_panel.png | RQ2 2x2 (superseded by _r2: panel letters (c), (d) touch the titles) | as RQ2_panel_r2
- RQ2_panel_numbers.csv | numbers drawn in RQ2_panel | as RQ2_panel_r2
- RQ2_panel_r2.png | RQ2: (a) fold-mean primary under height scaling (v4) and top removal (v4T Test 1); (b) pooled LOSS recall under both; (c), (d) v4T Test 1 confusion matrices of agent methods 1 and 2 | results/dev_final_table.csv, results/robustness_v4T_table.csv, results/figs_final/confusion_matrices.csv
- RQ2_panel_r2_numbers.csv | every number drawn in RQ2_panel_r2 with its source row | as RQ2_panel_r2
- RQ3_panel.png | RQ3: (a) unchanged crowns called GROWTH / LOSS on the locked window (137/6, 88/27, 28/6 of 1116); (b)-(d) wrong/right maps in local coordinates with scale bar and north arrow | results/figs_final/confusion_matrices.csv (checked against paper_pack T6); results/locked_v4_predictions.csv; locked crowns outline
- RQ3_panel_numbers.csv | every number drawn in RQ3_panel with its source row | as RQ3_panel
