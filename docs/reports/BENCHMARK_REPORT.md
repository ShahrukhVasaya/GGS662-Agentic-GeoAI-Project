# Plan A benchmark report: crown-height change, truth by construction

Built 2026-11-25 by `scripts/build_benchmark.py`. `scripts/make_report.py` computed every number below from `key/truth.csv`, `key/split.csv`, `logs/build_summary.json` and `logs/gates.json`. **No method was scored. No score was computed on the LOCKED window.**

## The design is short of 4 DEV / 2 LOCKED windows

- **The planned design was 4 DEV and 2 LOCKED windows. This benchmark has 1 DEV window (W328100_7280750) and 1 LOCKED window (W327600_7280500).**
  - Only two Welverdiend 2024 windows have full-density points, crown polygons and a DTM. They are the two A5 windows, with crowns segmented once by A5 on the 2024 full-density CHM.
  - No other 2024 crown polygons exist for Welverdiend. The other crown products in the thesis data are 2018 segmentations. The rule was not to make crowns, so none were made.
- **There is no second site.**
  - Agincourt_SE, Agincourt_SW, Andover, Justicia_Original and Justicia_SabiSands each have a deduplicated 2024 cloud.
  - None of them has 2024 crowns: their crown products are 2018 tables and rasters. No 2024 DTM was found for them.
  - The LOCKED window is therefore a second Welverdiend window. Details are in `logs/build_log.md`, Step 2.
- **Human decision (2026-11-25):** build DEV = W328100_7280750 and LOCKED = W327600_7280500, as whole A5 windows with the A5 crowns as they are.
  - epoch1 is 8.43 returns/m² in both windows.
  - Where 84.3 returns/m² does not fit a disjoint draw, epoch2 is the highest density that fits after epoch1 is taken. This replaces the 1:10 decision rule.
  - DEV crowns get `dev_fold` (1–4) by the quadrant of the 250 m window that holds the treetop. No files are split.
- **Buffers.** The DEV and LOCKED buffered boxes share part of their y range, but they are 210 m apart in x, so they do not touch (G4).

## Windows

| window_id | site | role | crowns (analysed) | full-density returns (buffered) | epoch1 returns/m² | epoch2 returns/m² | epoch2 : epoch1 | epoch1 points | epoch2 points |
|---|---|---|---|---|---|---|---|---|---|
| W328100_7280750 | Welverdiend | DEV | 1,951 | 13,480,316 | 8.43 | 84.3 | 10.000 | 708,963 | 7,089,630 |
| W327600_7280500 | Welverdiend | LOCKED | 1,594 | 5,147,317 | 8.43 | 51.31 | 6.087 | 708,963 | 4,315,171 |

- **LOCKED epoch2 density.** W327600_7280500 has 5,147,317 full-density returns over the 84,100 m² buffered area, which is 61.20 /m².
  - After the LOSS deletions and the epoch1 draw, the smallest disjoint pool over both variants holds 4,315,333 points.
  - So epoch2 = **51.31 returns/m²** (k = 4,315,171), a ratio of **6.087 : 1**. The nominal 84.3 would need k = 7,089,630.
- **DEV epoch2 density.** W328100_7280750 uses the nominal 8.43 / 84.3 (10 : 1).
- **Thinning area.** Densities are over the buffered area (window + 20 m), as in the pilot: k = round(density × area).

## Counts per window, variant and class

Rows are crowns in `key/truth.csv`. n_returns counts returns ≥ 1.3 m in the crown (the pilot P95 metric), counted from the written epoch files with `crown_p95.py`.

| window_id | variant | NONE | LOSS | GROWTH | total | epoch1 < 10 returns (flagged) | epoch1 0 returns ≥ 1.3 m | epoch1 0 returns any height |
|---|---|---|---|---|---|---|---|---|
| W328100_7280750 | DENSITY | 1,365 | 293 | 293 | 1,951 | 230 | 6 | 0 |
| W328100_7280750 | DENSITY_LINE | 1,365 | 293 | 293 | 1,951 | 315 | 21 | 9 |
| W327600_7280500 | DENSITY | 1,116 | 239 | 239 | 1,594 | 206 | 10 | 2 |
| W327600_7280500 | DENSITY_LINE | 1,116 | 239 | 239 | 1,594 | 811 | 740 | 723 |

- **What DENSITY_LINE removes.** The flight line with the most points in the buffered area is removed before the epoch1 thinning:
  - W328100_7280750: point_source_id **8**, 5,420,573 of 13,480,316 buffered returns.
  - W327600_7280500: point_source_id **4**, 2,898,499 of 5,147,317.
- **Crowns with zero returns in DENSITY_LINE epoch1:**
  - W328100_7280750: 9 crowns with no returns at all, and 21 with no return ≥ 1.3 m.
  - W327600_7280500: **723** crowns with no returns at all, and **740** with no return ≥ 1.3 m.
  - W327600_7280500 has only two real flight lines; the third holds 1,460 returns. Removing line 4 leaves part of the window covered by a single line or none, so many crowns get no epoch1 returns there.
- **Flagged crowns.** Crowns with fewer than 10 returns in epoch1 are kept and flagged (`flag_lt10_returns_epoch1`).

### DEV folds (W328100_7280750, same in both variants)

Fold 1 = SW, 2 = SE, 3 = NW, 4 = NE quadrant of the 250 m window, by treetop.

| window_id | dev_fold | NONE | LOSS | GROWTH |
|---|---|---|---|---|
| W328100_7280750 | 1 | 368 | 75 | 82 |
| W328100_7280750 | 2 | 374 | 72 | 73 |
| W328100_7280750 | 3 | 260 | 56 | 46 |
| W328100_7280750 | 4 | 363 | 90 | 92 |

## Planted edits: target and size reached (full-density P95, all returns ≥ 1.3 m)

| window_id | true_class | target_change_pct | n | reached_median | reached_min | reached_max | missed_gt_1pp |
|---|---|---|---|---|---|---|---|
| W327600_7280500 | GROWTH | +5% | 80 | +5.00% | +4.97% | +5.02% | 0 |
| W327600_7280500 | GROWTH | +10% | 80 | +10.00% | +9.97% | +10.02% | 0 |
| W327600_7280500 | GROWTH | +20% | 79 | +20.00% | +19.97% | +20.03% | 0 |
| W327600_7280500 | LOSS | -60% | 79 | -60.00% | -62.01% | -21.51% | 19 |
| W327600_7280500 | LOSS | -40% | 80 | -39.99% | -48.83% | -39.10% | 2 |
| W327600_7280500 | LOSS | -20% | 80 | -20.00% | -21.57% | -17.40% | 5 |
| W328100_7280750 | GROWTH | +5% | 98 | +5.00% | +4.97% | +5.04% | 0 |
| W328100_7280750 | GROWTH | +10% | 98 | +10.00% | +9.97% | +10.04% | 0 |
| W328100_7280750 | GROWTH | +20% | 97 | +20.00% | +19.97% | +20.03% | 0 |
| W328100_7280750 | LOSS | -60% | 97 | -59.80% | -60.14% | -25.71% | 42 |
| W328100_7280750 | LOSS | -40% | 98 | -40.00% | -41.91% | -14.72% | 3 |
| W328100_7280750 | LOSS | -20% | 98 | -20.00% | -20.87% | -18.83% | 1 |

- **How many edits.** 30% of each window's crowns are edited: half LOSS, half GROWTH. Within each class the sizes are spread evenly, cycled through and then shuffled.
- **LOSS** deletes every return of the crown above t = f × P95_before. f is chosen so the full-density P95 lands as close as possible to the target. f per crown is `edit_parameter` in `truth.csv`.
- **GROWTH** stretches heights above ground, Z′ = DTM + s × (Z − DTM). s is iterated to the target; s per crown is `edit_parameter`.
- **Missed targets.** 72 edits miss their target by more than 1 percentage point (`target_missed`). `true_change_pct` records the size reached.
  - 58 of them are LOSS crowns whose target height, (1 − p) × P95_before, is below the 1.3 m return floor of the metric. The P95 cannot drop that far, because returns below 1.3 m are not counted.
  - 11 have few full-density returns (4–43). With so few heights, the P95 moves in steps and no cut lands within 1 pp.
  - 3 have more returns (117, 149, 669) but few heights near the target, so the P95 jumps past it.
- **Truth is the same in both variants.** It is the full-density edit. Only n_returns differ between variants.
- **NONE crowns.** No NONE crown has an undefined full-density P95; undefined values: 0.

## Gates

| gate | result |
|---|---|
| G1 | PASS |
| G2 | PASS |
| G3 | PASS |
| G4 | PASS |
| G5 | PASS |
| G6 | PASS |

- **G1.** The SHA-256 of all 8 source inputs is the same before and after the build (`logs/input_hashes.csv`).
- **G2.** 0 identical records between epoch1 and epoch2 in all 4 pairs. Records are compared on the full raw record bytes. No epoch1 point shares even its XYZ with an epoch2 point: W327600_7280500/DENSITY 0, W327600_7280500/DENSITY_LINE 0, W328100_7280750/DENSITY 0, W328100_7280750/DENSITY_LINE 0.
- **G3.** Each `crowns.gpkg` holds exactly the crowns of `truth.csv` for that window and variant, each once.
- **G4.** The DEV box [328080.0, 7280730.0, 328370.0, 7281020.0] and the LOCKED box [327580.0, 7280480.0, 327870.0, 7280770.0] (buffers included, widened to the epoch-file extents) do not touch.
- **G5.** NONE crowns have identical full-density P95 before and after: W327600_7280500 1116/1116, W328100_7280750 1365/1365. This was recomputed from `key/fulldensity/*/full_before.laz` and `full_after.laz`. The recorded P95 in `truth.csv` matches the recomputation for every crown.
- **G6.** `python scripts/load_test.py`, started in `05_PlanA`, reads `config.ini` only. Output: "pair benchmark/W327600_7280500/DENSITY: epoch1 708963 points, epoch2 4315171 points; crowns.gpkg True, dtm.tif True".
  - The pair it loaded happens to be the LOCKED window, the first row of `split.csv`. It only reads the files and computes no score.

## Notes and deviations

- **Benchmark `crowns.gpkg`.** It holds only the analysed A5 crowns: treetop in the window and ≥ 3 m. Both layers are kept. The geometry is unchanged.
  - The build checked that this subset gives the same point-to-crown assignment and full-density P95 as all A5 polygons.
  - The column `n_points_full` (the full-density return count before the edit) was dropped. Compared with epoch2 counts, it would reveal LOSS deletions.
- **Truth material is kept out of `benchmark/`.**
  - Full-density before/after clouds are in `key/fulldensity/`, with `full_after_index_into_before.npy`.
  - Epoch draw indices are in `key/indices/`. They index the full-density read order: registry file order, window + 20 m.
- **DTM.** `dtm.tif` is a byte copy of the Step 3B `EXPLORATORY_DTM_2024_CSF_TIN_1m.tif`, the DTM the pilot and A5 used. It is labelled EXPLORATORY in the thesis package.
- **Source duplicates.** The deduplicated source has 0 duplicate full records in either buffered read. It has 1 (W328100_7280750) and 2 (W327600_7280500) pairs of distinct records that share XYZ.
- **Seeds.** All seeds are in `logs/seeds.csv` (also `config.ini [seeds]`). The SHA-256 of every output file is in `logs/build_summary.json`.
- **Environment workaround.** `rasterio.windows.from_bounds` → `numpy.linalg` crashes this environment (Windows fatal exception 0xc06d007f; logs in `logs/failed/`). The inventory computes that window by hand instead.
- **Other kept failures.** The first `make_report.py` run wrote the report, then failed printing it to the cp1252 console. That first report is kept as `logs/failed/BENCHMARK_REPORT_v1_SUPERSEDED_*.md`. It said the non-floor misses were all low-return crowns and that there were no other failed attempts. Both statements were inexact and are corrected here.

## Auditor findings (independent sub-agent; inserted unedited)

# Auditor findings: 05_PlanA benchmark

Independent re-check of gates G1 to G6. I did not use the builder's gate results (logs/gates.json, gates_run1.log, BENCHMARK_REPORT.md), and I did not run scripts/gates.py or scripts/build_benchmark.py. Every number below comes from my own scripts in logs/auditor/:

- a_g1_hashes.py: G1
- a_g2_g4_pairs.py: G2 and the LAZ extents; output in g2_g4_pairs.json
- a_g4_overlap.py: G4
- a_g3_g5.py: G3 and G5; output in g3_g5.json and g5_recomputed_<window>.csv
- a_extra.py: index and record checks, and the return recounts; output in extra.json
- a_misc.py: truth.csv consistency and the benchmark headers
- a_g6_loader.py: G6
- auditlib.py: my own reimplementation of the truth metric (it does not import the builder's modules)

Nothing was scored on the LOCKED window W327600_7280500. On that window I only counted points, compared records and recomputed the truth metric, as the rules allow.

## G1: Source input hashes unchanged. Verdict: PASS

I computed SHA-256 for the 8 source inputs named in config.ini: 4 LAZ fragments, the DTM, 2 crown GeoPackages and AUTHORITATIVE_DATASETS.json.
- My hash matches the "before" row in logs/input_hashes.csv for 8 of 8 files. It also matches the "after" row for 8 of 8.
- My hash matches config.ini [expected_sha256] for 7 of 7 files. AUTHORITATIVE_DATASETS.json has no expected value; its hash is 9cd7a9da...017d and matches the before row.
- No file appears in the csv without being hashed by me, and no [expected_sha256] key was left unhashed.

## G2: No identical points between epoch1 and epoch2. Verdict: PASS

Counts are distinct records found in both epochs of a pair.

| pair | epoch1 n | epoch2 n | shared full record | shared XYZ | shared XY only | shared all fields except Z |
|---|---|---|---|---|---|---|
| W327600_7280500/DENSITY | 708963 | 4315171 | 0 | 0 | 34 | 0 |
| W327600_7280500/DENSITY_LINE | 708963 | 4315171 | 0 | 0 | 34 | 0 |
| W328100_7280750/DENSITY | 708963 | 7089630 | 0 | 0 | 61 | 0 |
| W328100_7280750/DENSITY_LINE | 708963 | 7089630 | 0 | 0 | 99 | 0 |

How the points were drawn, checked against key/indices and key/fulldensity (a_extra.py):
- In all 4 pairs the epoch1 and epoch2 index sets have 0 indices in common.
- Every epoch2 index is a point that survived the edit.
- epoch1.laz equals full_before at the epoch1 indices, record for record (True in all 4 pairs).
- epoch2.laz equals full_after at the epoch2 indices, record for record (True in all 4 pairs).

Within a single epoch, duplicate XYZ points number 0 to 2, and duplicate full records number 0 in all files.

## G3: Exactly one truth row per crown per variant. Verdict: PASS

| window/variant | crowns in gpkg (unique) | truth rows | crowns missing from truth | truth IDs not in gpkg | crowns with a row count other than 1 |
|---|---|---|---|---|---|
| W327600_7280500/DENSITY | 1594 (1594) | 1594 | 0 | 0 | 0 |
| W327600_7280500/DENSITY_LINE | 1594 (1594) | 1594 | 0 | 0 | 0 |
| W328100_7280750/DENSITY | 1951 (1951) | 1951 | 0 | 0 | 0 |
| W328100_7280750/DENSITY_LINE | 1951 (1951) | 1951 | 0 | 0 | 0 |

- truth.csv has 7090 rows and 0 duplicate (window, variant, crown) keys.
- The crown set in each benchmark crowns.gpkg equals my own selection from the source crowns: treetop inside the window (half-open bounds) and treetop height of at least 3 m. That is 1594 crowns for the LOCKED window and 1951 for DEV.
- In both windows, the two variants carry identical class, change and P95 columns.

## G4: No DEV/LOCKED overlap, buffers included. Verdict: PASS

- Roles in config.ini agree with key/split.csv. W328100_7280750 is DEV; W327600_7280500 is LOCKED.
- Buffered windows (buffer_m = 20):
  - LOCKED: [327580, 7280480, 327870, 7280770]
  - DEV: [328080, 7280730, 328370, 7281020]
- I checked 16 combinations: DEV against LOCKED for each of buffered window, actual LAZ header extents (6 LAZ files per window), benchmark gpkg extents and source crown extents. All 16 have 0 overlap.
- The smallest gap is 210.0 m in x, between the buffered windows and between the source crown extents. The y ranges do overlap, so the separation is entirely in x.
- Actual LAZ extents are LOCKED [327580.0, 7280480.0, 327869.999, 7280769.999] and DEV [328080.0, 7280730.0, 328369.999, 7281019.999].

## G5: NONE crowns unchanged at full density; LOSS/GROWTH change verified. Verdict: PASS

I recomputed per-crown P95 myself from key/fulldensity/<window>/full_before.laz and full_after.laz:
- normalisation: the source DTM, indexed by hand from the geotransform, then re-quantised to 0.001 m;
- crown assignment: the crowns layer rasterised onto a 1 m integer-aligned grid;
- returns: all returns of at least 1.3 m;
- P95: numpy percentile, method "linear";
- points read over the window plus the 20 m buffer.

I ran it twice, once with the benchmark crowns.gpkg and once with the source crowns.gpkg. The results are identical.

| | LOCKED W327600_7280500 | DEV W328100_7280750 |
|---|---|---|
| full_before / full_after points | 5147317 / 5010307 | 13480316 / 13235020 |
| NONE crowns | 1116 | 1365 |
| NONE crowns with identical P95 before and after | 1116 | 1365 |
| NONE crowns with identical point count | 1116 | 1365 |
| NONE crowns, max abs P95 difference | 0.0 | 0.0 |
| LOSS / GROWTH crowns | 239 / 239 | 293 / 293 |
| Edited crowns, max abs error of recorded true_change_m | 8.0e-15 | 4.1e-15 |
| Edited crowns with error > 1e-6 m | 0 | 0 |
| All crowns, max abs error of recorded p95_full_before_m / p95_full_after_m | 4.4e-15 / 3.6e-15 | 4.4e-15 / 4.4e-15 |
| n_full_before / n_full_after mismatches | 0 / 0 | 0 / 0 |
| LOSS with change >= 0; GROWTH with change <= 0 | 0; 0 | 0; 0 |

I also compared full_before with full_after record by record:
- Every surviving point has all non-Z fields identical.
- LOCKED window: all 137010 deleted points lie in LOSS crowns, and all 270842 points with a changed Z lie in GROWTH crowns.
- DEV window: the same holds for 245296 deleted points and 591264 changed-Z points.
- In both windows, no point outside an edited crown was touched.

## G6: Fresh process loads a pair and the truth table from config.ini only. Verdict: PASS

I ran `python -I logs/auditor/a_g6_loader.py` with the working directory set to <DRIVE>/PROJECTS\GGS662_Project\05_PlanA. The loader uses only configparser, csv, os and laspy, and none of the builder's modules.
- It loaded W328100_7280750/DENSITY: epoch1 has 708963 points and epoch2 has 7089630 points.
- All 4 files in the pair are present.
- It read truth.csv: 7090 rows and 19 columns, of which 1951 rows belong to this pair.
- Exit code 0.

## Other observations (secondary)

1. **Epoch1 coverage gap in LOCKED/DENSITY_LINE.**
   - The line removed in that window is point_source_id 4, which holds 2898499 of the 5147317 full-density points.
   - What is left in epoch1 is line 6 (708517 points) and line 7 (446 points). The epoch1 minimum x is 327700.387, against a buffered window minimum of 327580.
   - My recount gives 740 of 1594 crowns with zero returns of at least 1.3 m in epoch1, and truth.csv flags 811 crowns with fewer than 10 returns.
   - For comparison, the other pairs have 10 (LOCKED/DENSITY), 6 (DEV/DENSITY) and 21 (DEV/DENSITY_LINE) zero-return crowns.
   - This is a design consequence, not a gate failure, but nearly half of that pair's crowns have no epoch1 support.
2. **Same acquisition in both epochs.**
   - epoch1 and epoch2 share gps_time values: 303072, 247818, 185905 and 175766 distinct values for the 4 pairs.
   - These are different returns of the same pulses, from one flight. A method could pair returns across epochs by pulse and pick up the edits from geometry: GROWTH Z-stretch, LOSS removals.
   - It is not a point-identity leak, but it is a possible shortcut that real multi-date data would not offer.
3. **LOSS targets missed.** 144 truth rows (72 crowns × 2 variants) are LOSS crowns that miss their target by more than 1 percentage point: 26 crowns in LOCKED and 46 in DEV. They are flagged in the `target_missed` column, and my recomputation of that flag has 0 mismatches. No GROWTH crown misses.
4. **truth.csv consistency.**
   - true_change_m equals p95_after minus p95_before to within 1.3e-15.
   - true_change_pct matches my recomputation to within 5.0e-5, which is the rounding to 4 decimals.
   - No NONE row has a nonzero change.
   - My recount of n_returns_epoch1, n_returns_epoch2, n_returns_any_epoch1, n_returns_any_epoch2 and flag_lt10 from the benchmark files gives 0 mismatches in all 4 pairs.
   - dev_fold is filled only for DEV (3902 rows).
5. **No truth leakage found in benchmark/.**
   - Each pair holds exactly epoch1.laz, epoch2.laz, crowns.gpkg and dtm.tif.
   - crowns.gpkg has only the layers crowns and treetops. Crown columns are treeID, area_m2, inside_window, treetop_height, low_support_dtm; treetop columns are treeID, height, winRadius. There is no class or edit field.
   - LAZ headers are neutral: system and software "GGS662 PLANA", date 2026-11-25, file_source_id 0, null UUID, no EVLRs, and only the WKT and ExtraBytes VLRs.
   - Minor: every dtm.tif is a byte-identical copy of the full source DTM, so the DEV pair ships a DTM that also covers the LOCKED area. It holds ground heights only, no points.
6. **Absolute paths.** None in scripts/*.py or config.ini. logs/input_hashes.csv does record absolute paths (under <DATA_ROOT>) in its `path` column; that is a log, not code.
7. **Minor clutter.** scripts/__pycache__/*.pyc files are present in the deliverable.
