- **Version 4: neither one-survey baseline is within 0.05 of B2.** B2 0.8506, B3 (epoch2 only) 0.5157, B4 (epoch1 only) 0.3315 (DENSITY, 4-fold CV mean).
- **Version 3: neither one-survey baseline is within 0.05 of B2.** B2 0.8414, B3 (epoch2 only) 0.5053, B4 (epoch1 only) 0.3210 (DENSITY, 4-fold CV mean).

**Part A audit of 06_Lab_v4: FAIL.**
- **u recovery:** best correlation with the true u is 0.895 (FAIL above 0.20).
- **Artefact features:** best cross-validated AUC is 0.701 (FAIL above 0.60).
- The findings are at the end of this report.

**Gate W4 fails for version 3 / 06_Lab (independent auditor, findings at the end).**
- **u is recoverable.** The per-crown scale u can be recovered from the 06_Lab files alone, through the 0.001 m quantisation lattice of the scaled hag.
- **Partial class leak.** The auditor also found a partial epoch2-only class leak: the rounding lattice of the planted v2 edit.
- **Version 4 was built to close these leaks.**

# Baseline report: scoring harness, baselines and leak probes (Plan A, Block 2)

Written 2026-11-30 by `harness/make_report.py` from the result files in `results/`. Every number comes from a harness script run on this laptop (`logs/block2_log.md` lists the runs). The DEV window is W328100_7280750. **No score, feature or prediction was computed on the LOCKED window.**

## Why there are four benchmark versions

- **Version 1 → version 2.** In version 1, LOSS was planted by deleting every return above a cut height, and a classifier that saw epoch2 alone scored 0.762, so the benchmark leaked through epoch2. Version 2 planted LOSS by scaling heights towards the ground instead (no return deleted), keeping every other part of the build the same.
- **Version 2 → version 3.** The epoch2-only classifier still scored 0.741 in version 2, because every analysed crown is at least 3 m tall before the edit, so a short crown in epoch2 marks LOSS. Version 3 multiplies the height above ground of every analysed-crown return, in both epochs, by one hidden per-crown factor drawn log-uniformly from 0.6 to 1.6, which removes that 3 m floor while keeping every crown's class (the planted sizes are recomputed under the scale and move near the 1.3 m return floor; see the truth table).
- **Version 3 → version 4.** The version 3 audit recovered u from the 0.001 m rounding lattice of the scaled heights and found a rounding fingerprint of the planted edit in epoch2. Version 4 therefore drops every return below 0.5 m (removing the scaled-ground channel) and adds uniform noise of +-0.005 m before rounding to 0.01 m in both epochs, which erases the sub-centimetre lattices while leaving the version 3 truth unchanged.

Decisions taken along the way (human side, recorded in `logs/block2_log.md` with dates, both marked "redefined after seeing the result"):
- **P2.** The original P2 (B2 fitted on shuffled labels) was replaced by a random-prediction control: B2's two-threshold form scores well with no labels at all.
- **P1.** The P1 pass mark (0.40, then 0.45) was withdrawn. The epoch2-only and epoch1-only classifiers are now baselines B3 and B4, not gates.

## Versions 1 to 4 side by side (DEV, primary score = mean of the 3 per-class recalls, 4-fold CV mean)

| method | v1 DENSITY | v1 DENSITY_LINE covered | v2 DENSITY | v2 DENSITY_LINE covered | v3 DENSITY | v3 DENSITY_LINE covered | v4 DENSITY | v4 DENSITY_LINE covered |
|---|---|---|---|---|---|---|---|---|
| B0 | 0.3333 | 0.3333 | 0.3333 | 0.3333 | 0.3333 | 0.3333 | 0.3333 | 0.3333 |
| B1 | 0.6447 | 0.6235 | 0.6063 | 0.6007 | 0.6161 | 0.6069 | 0.6142 | 0.6084 |
| B2 | 0.8769 | 0.8185 | 0.8349 | 0.7994 | 0.8414 | 0.8191 | 0.8506 | 0.8192 |
| B3 | 0.7624 (as P1) | — | 0.7411 (as P1) | — | 0.5053 | 0.5056 | 0.5157 | 0.5185 |
| B4 | — | — | — | — | 0.3210 | 0.3393 | 0.3315 | 0.3393 |

- **B3 in v1/v2 is probe P1.** It used the same features, model and cross-validation. On version 3, probe P1 gives 0.5053, identical to B3.
- **B4 was not run on versions 1 and 2.**

### Per-class recall, DENSITY (pooled out-of-fold)

| version | method | NONE | LOSS | GROWTH | NONE called changed |
|---|---|---|---|---|---|
| v1 | B1 | 0.9363 | 0.4096 | 0.5973 | 0.0637 |
| v1 | B2 | 0.8110 | 0.9420 | 0.8737 | 0.1890 |
| v1 | B3 (P1) | 0.9201 | 0.9454 | 0.4232 | 0.0799 |
| v2 | B1 | 0.9333 | 0.2867 | 0.6041 | 0.0667 |
| v2 | B2 | 0.8330 | 0.8157 | 0.8430 | 0.1670 |
| v2 | B3 (P1) | 0.9341 | 0.9044 | 0.3959 | 0.0659 |
| v3 | B1 | 0.9348 | 0.3242 | 0.6041 | 0.0652 |
| v3 | B2 | 0.8183 | 0.8498 | 0.8498 | 0.1817 |
| v3 | B3 | 0.9092 | 0.5222 | 0.0819 | 0.0908 |
| v3 | B4 | 0.8842 | 0.0546 | 0.0239 | 0.1158 |
| v4 | B1 | 0.9355 | 0.3276 | 0.5973 | 0.0645 |
| v4 | B2 | 0.8571 | 0.8601 | 0.8294 | 0.1429 |
| v4 | B3 | 0.9136 | 0.5188 | 0.1195 | 0.0864 |
| v4 | B4 | 0.8725 | 0.0683 | 0.0478 | 0.1275 |

## Probe and check results

| probe | v1 | v2 | v3 | v4 | rule / status |
|---|---|---|---|---|---|
| P1 epoch2-only classifier (B3 from v3 on) | 0.7624 | 0.7411 | 0.5053 | 0.5157 | v1 rule > 0.40 = leak (triggered); v2 rule <= 0.45 (failed); withdrawn for v3 |
| P2 original: B2 on shuffled labels, seed 0 | 0.6612 | 0.6474 | 0.6497 | 0.6473 | v1 rule > 0.40 = stop (triggered); replaced |
| P2 original, seeds 1-20 range | 0.5511-0.7673 | 0.5003-0.7627 | 0.5245-0.7449 | 0.5402-0.7701 | context |
| P2 new: random predictions, seed 0 | 0.3305 (diagnostic) | 0.3305 | 0.3305 | 0.3305 | pass if 0.30-0.37: PASS |
| P2 new, seeds 1-20 range | 0.3197-0.3488 | 0.3197-0.3488 | 0.3197-0.3488 | 0.3197-0.3488 | context |
| P3 field check (DENSITY, DENSITY_LINE) | True | True | True | True | pass = True |

- **P1/B3 top features, v1** (permutation importance, mean drop in balanced accuracy over the 4 test folds): r_p95_max 0.0846, p95 0.0353, p10 0.0315, p25 0.0281, mean 0.0250, p99 0.0223, p90 0.0222, area_m2 0.0198, max 0.0190, max_all 0.0189.

- **P1/B3 top features, v2** (permutation importance, mean drop in balanced accuracy over the 4 test folds): p99 0.0538, p10 0.0412, mean 0.0265, p95 0.0248, p25 0.0241, max 0.0183, area_m2 0.0162, p90 0.0112, p50 0.0110, p75 0.0105.

- **P1/B3 top features, v3** (permutation importance, mean drop in balanced accuracy over the 4 test folds): r_p25_p95 0.0070, std 0.0064, p95 0.0049, mean 0.0030, p10 0.0026, p75 0.0024, p25 0.0019, p50 0.0012, n_first 0.0008, r_single_any 0.0007.

- **P1/B3 top features, v4** (permutation importance, mean drop in balanced accuracy over the 4 test folds): p10 0.0097, r_ge13_any 0.0090, r_p25_p95 0.0074, p50 0.0071, dens_ge13 0.0055, mean 0.0050, std 0.0048, p25 0.0044, max 0.0038, p90 0.0032.

- **The original P2 measured B2's shape, not the scorer.** A diagnostic check (`harness/p2_diagnostic.py`, version 1) found:
  - random predictions through the same scorer and CV averaged 0.3340 (range 0.3197-0.3488, 21 seeds);
  - train and test crowns were disjoint in every fold: True;
  - B1, which fits nothing, scored 0.6447.
  - So the original P2 measured the prior built into B2's rule shape, not a scorer error.

## Gates

| gate | result |
|---|---|
| H0 laptop check: DEV/DENSITY counts and 8 DEV file hashes (v1) | PASS |
| H1 / H2 / H3 on v1 | PASS / PASS / PASS |
| H1 / H2 / H3 on v2 | PASS / PASS / PASS |
| H1 / H2 / H3 on v3 | PASS / PASS / PASS |
| H1 / H2 / H3 on v4 | PASS / PASS / PASS |
| V1 source hashes (7 files, before and after the v2 build) | PASS |
| V2 zero shared records epoch1/epoch2, 4 pairs (v2) | PASS |
| V3 same point count, only Z differs, only in LOSS/GROWTH crowns (v2) | PASS |
| V4 NONE full-density P95 unchanged (v2) | PASS |
| V5 edited crowns and classes identical to v1 | PASS |
| V6 H1-H3 and new P2 on v2 | PASS |
| W1 true_class v3 identical to v2 (7,090 rows) | PASS |
| W2 NONE full-density P95 before = after with u (both windows) | PASS |
| W3 H1, H2 (vs truth v3), H3, P2, P3 on v3 | PASS |
| W4 06_Lab: no LAZ, no LOCKED, no u, no forbidden or unscaled field | **FAIL** (auditor: u recoverable from the lab). The builder's own check gave PASS, but it tested fields, strings and values only, not recoverability |
| X1 true_class v4 identical to v3 (7,090 rows) | PASS |
| X2 harness P95 v4 within 0.02 m of v3 for >= 99 % of crowns (DEV, each variant and epoch) | PASS; crowns outside: DENSITY/epoch1 3/1941, DENSITY/epoch2 1/1916, DENSITY_LINE/epoch1 2/1924, DENSITY_LINE/epoch2 1/1917 |
| X3 B0 = 1/3, oracle = 1, P2 and P3 pass on v4 | PASS |
| X4 06_Lab_v4: no LAZ, no LOCKED, no u, no forbidden or unscaled field, no point below 0.5 m | builder check PASS (fields, strings, values, min hag); recoverability: FAIL |

- **H2 on v3.** The harness P95 equals `crown_p95.py`'s pipeline with the same per-crown scale exactly (max abs diff 0.0 / 0.0).
  - Return counts match truth v3 with 0 / 0 mismatches.
  - Undefined P95: 10 crowns in epoch1, 35 in epoch2.
- **H3 on every version.** B0 scores exactly 1/3 in each fold (exact fractions), and an oracle scores exactly 1.
- **NONE crowns with no epoch2 return >= 1.3 m after scaling:** W327600_7280500/DENSITY 0/1116, W327600_7280500/DENSITY_LINE 0/1116, W328100_7280750/DENSITY 0/1365, W328100_7280750/DENSITY_LINE 0/1365. The stop rule is > 2 %.
- **W4 details (`results/check_lab_v3.json`):**
  - 13 files;
  - the lab arrays equal the version 3 loader output;
  - share of non-zero crown-point hag values that differ from the unscaled values: DENSITY/epoch1 0.9686, DENSITY/epoch2 0.9658, DENSITY_LINE/epoch1 0.9719, DENSITY_LINE/epoch2 0.9655. The rest round back to the same 0.001 m value;
  - points outside analysed crowns are unscaled, as specified;
  - `run_example.py` run inside 06_Lab reproduces the harness B1/B2 scores: True.

## Version 3 tables (DEV, the version 06_Lab is built from)

### Primary score and fold values

| method | variant | CV mean, all crowns | folds 1-4 | CV mean, covered crowns | folds 1-4 (covered) |
|---|---|---|---|---|---|
| B0 | DENSITY | 0.3333 | 0.3333 / 0.3333 / 0.3333 / 0.3333 | 0.3333 | 0.3333 / 0.3333 / 0.3333 / 0.3333 |
| B0 | DENSITY_LINE | 0.3333 | 0.3333 / 0.3333 / 0.3333 / 0.3333 | 0.3333 | 0.3333 / 0.3333 / 0.3333 / 0.3333 |
| B1 | DENSITY | 0.6161 | 0.6165 / 0.6098 / 0.5769 / 0.6613 | 0.6175 | 0.6164 / 0.6097 / 0.5812 / 0.6629 |
| B1 | DENSITY_LINE | 0.6032 | 0.6142 / 0.5978 / 0.6007 / 0.6000 | 0.6069 | 0.6163 / 0.6083 / 0.6018 / 0.6011 |
| B2 | DENSITY | 0.8414 | 0.8406 / 0.8460 / 0.8490 / 0.8298 | 0.8435 | 0.8402 / 0.8456 / 0.8552 / 0.8329 |
| B2 | DENSITY_LINE | 0.8116 | 0.7922 / 0.7710 / 0.8533 / 0.8297 | 0.8191 | 0.7944 / 0.7915 / 0.8579 / 0.8326 |
| B3 | DENSITY | 0.5053 | 0.4840 / 0.5183 / 0.5203 / 0.4988 | 0.5063 | 0.4848 / 0.5180 / 0.5216 / 0.5007 |
| B3 | DENSITY_LINE | 0.5063 | 0.4805 / 0.5243 / 0.5262 / 0.4942 | 0.5056 | 0.4815 / 0.5252 / 0.5236 / 0.4923 |
| B4 | DENSITY | 0.3210 | 0.3265 / 0.3062 / 0.3251 / 0.3262 | 0.3213 | 0.3263 / 0.3076 / 0.3250 / 0.3263 |
| B4 | DENSITY_LINE | 0.3384 | 0.3342 / 0.3407 / 0.3416 / 0.3370 | 0.3393 | 0.3357 / 0.3424 / 0.3418 / 0.3371 |

- **Coverage** (share of crowns with at least one epoch1 return with hag >= 1.3 m):
  - DENSITY: 1941/1951 = 0.9949;
  - DENSITY_LINE: 1924/1951 = 0.9862.
- **Coverage drops slightly from v2** (0.9969 → 0.9949 on DENSITY): u < 1 can push a crown's last epoch1 returns under 1.3 m.
- **B2 thresholds per fold (LOSS / GROWTH), DENSITY:** -8/+4.0, -11/+5.5, -9/+5.5, -8/+5.5; DENSITY_LINE: -7/+6.0, -7/+5.5, -8/+6.0, -8/+6.0.

### Per-class recall and NONE called changed, DENSITY (pooled out-of-fold, all crowns)

| method | NONE | LOSS | GROWTH | NONE called changed |
|---|---|---|---|---|
| B0 | 1.0000 (1365/1365) | 0.0000 (0/293) | 0.0000 (0/293) | 0.0000 (0/1365) |
| B1 | 0.9348 (1276/1365) | 0.3242 (95/293) | 0.6041 (177/293) | 0.0652 (89/1365) |
| B2 | 0.8183 (1117/1365) | 0.8498 (249/293) | 0.8498 (249/293) | 0.1817 (248/1365) |
| B3 | 0.9092 (1241/1365) | 0.5222 (153/293) | 0.0819 (24/293) | 0.0908 (124/1365) |
| B4 | 0.8842 (1207/1365) | 0.0546 (16/293) | 0.0239 (7/293) | 0.1158 (158/1365) |

### Per-class recall and NONE called changed, DENSITY_LINE (pooled out-of-fold, all crowns)

| method | NONE | LOSS | GROWTH | NONE called changed |
|---|---|---|---|---|
| B0 | 1.0000 (1365/1365) | 0.0000 (0/293) | 0.0000 (0/293) | 0.0000 (0/1365) |
| B1 | 0.8908 (1216/1365) | 0.3072 (90/293) | 0.6075 (178/293) | 0.1092 (149/1365) |
| B2 | 0.7810 (1066/1365) | 0.8464 (248/293) | 0.7952 (233/293) | 0.2190 (299/1365) |
| B3 | 0.9077 (1239/1365) | 0.5154 (151/293) | 0.0922 (27/293) | 0.0923 (126/1365) |
| B4 | 0.8835 (1206/1365) | 0.0785 (23/293) | 0.0512 (15/293) | 0.1165 (159/1365) |

### Recall by true change size, DENSITY (share of crowns in the bin predicted as their true class)

| true change bin (%) | n | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|
| LOSS <=-50 | 99 | 0.6566 | 0.6566 | 0.9394 | 0.0505 |
| LOSS (-50,-30] | 96 | 0.3125 | 0.9583 | 0.4583 | 0.0417 |
| LOSS >-30 | 98 | 0.0000 | 0.9388 | 0.1633 | 0.0714 |
| NONE 0 | 1365 | 0.9348 | 0.8183 | 0.9092 | 0.8842 |
| GROWTH <7.5 | 98 | 0.1837 | 0.5918 | 0.0306 | 0.0204 |
| GROWTH [7.5,15) | 98 | 0.6429 | 0.9694 | 0.1122 | 0.0306 |
| GROWTH >=15 | 97 | 0.9897 | 0.9897 | 0.1031 | 0.0206 |

### By crown area class (m²), DENSITY: mean of the per-class recalls in the bin (NONE / LOSS / GROWTH recall)

| crown area class (m²) | n NONE/LOSS/GROWTH | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|
| <10 | 635/152/139 | 0.6165 (0.87/0.32/0.65) | 0.7820 (0.71/0.78/0.86) | 0.5325 (0.92/0.60/0.08) | 0.3177 (0.87/0.06/0.02) |
| 10-20 | 467/73/87 | 0.6096 (0.99/0.30/0.54) | 0.8794 (0.90/0.90/0.84) | 0.4823 (0.91/0.45/0.08) | 0.3310 (0.91/0.04/0.05) |
| 20-50 | 248/66/62 | 0.6404 (0.99/0.35/0.58) | 0.9086 (0.95/0.94/0.84) | 0.4717 (0.88/0.44/0.10) | 0.3132 (0.88/0.06/0.00) |
| >=50 | 15/2/5 | 0.7000 (1.00/0.50/0.60) | 1.0000 (1.00/1.00/1.00) | 0.2667 (0.80/0.00/0.00) | 0.2667 (0.80/0.00/0.00) |

Share of NONE crowns called changed, by crown area class (m²):

| crown area class (m²) | n NONE | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|
| <10 | 635 | 0.1276 | 0.2929 | 0.0803 | 0.1276 |
| 10-20 | 467 | 0.0128 | 0.1049 | 0.0857 | 0.0942 |
| 20-50 | 248 | 0.0081 | 0.0524 | 0.1210 | 0.1210 |
| >=50 | 15 | 0.0000 | 0.0000 | 0.2000 | 0.2000 |

### By epoch1 returns >= 1.3 m per crown, DENSITY: mean of the per-class recalls in the bin (NONE / LOSS / GROWTH recall)

| epoch1 returns >= 1.3 m per crown | n NONE/LOSS/GROWTH | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|
| <10 | 160/49/30 | 0.5737 (0.67/0.29/0.77) | 0.6256 (0.43/0.61/0.83) | 0.5774 (0.91/0.65/0.17) | 0.3096 (0.81/0.12/0.00) |
| 10-19 | 150/29/33 | 0.6372 (0.90/0.34/0.67) | 0.8340 (0.73/0.90/0.88) | 0.5674 (0.91/0.76/0.03) | 0.3097 (0.86/0.07/0.00) |
| 20-49 | 362/80/80 | 0.6163 (0.96/0.25/0.64) | 0.8365 (0.81/0.85/0.85) | 0.4900 (0.92/0.50/0.05) | 0.3233 (0.90/0.01/0.06) |
| 50-99 | 378/66/70 | 0.6347 (0.98/0.39/0.53) | 0.9008 (0.89/0.89/0.91) | 0.5104 (0.93/0.50/0.10) | 0.3380 (0.94/0.06/0.01) |
| >=100 | 315/69/80 | 0.6374 (1.00/0.36/0.55) | 0.9073 (0.98/0.96/0.79) | 0.4437 (0.87/0.38/0.09) | 0.3044 (0.86/0.04/0.01) |

Share of NONE crowns called changed, by epoch1 returns >= 1.3 m per crown:

| epoch1 returns >= 1.3 m per crown | n NONE | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|
| <10 | 160 | 0.3312 | 0.5687 | 0.0875 | 0.1938 |
| 10-19 | 150 | 0.1000 | 0.2733 | 0.0867 | 0.1400 |
| 20-49 | 362 | 0.0387 | 0.1906 | 0.0801 | 0.1050 |
| 50-99 | 378 | 0.0185 | 0.1058 | 0.0688 | 0.0608 |
| >=100 | 315 | 0.0000 | 0.0222 | 0.1333 | 0.1429 |

## Version 3 truth: planted change sizes after the common scale (full-density P95, returns >= 1.3 m)

LOCKED rows are the truth metric only. No score was computed on LOCKED.

| window | class | target % | n | reached median | min | max | missed > 1 pp | below floor after (-100) |
|---|---|---|---|---|---|---|---|---|
| W327600_7280500 | GROWTH | +5 | 80 | +4.99 | +4.54 | +5.80 | 0 | 0 |
| W327600_7280500 | GROWTH | +10 | 80 | +9.99 | +9.41 | +10.36 | 0 | 0 |
| W327600_7280500 | GROWTH | +20 | 79 | +20.00 | +17.89 | +20.62 | 1 | 0 |
| W327600_7280500 | LOSS | -60 | 79 | -60.61 | -100.00 | -57.37 | 41 | 20 |
| W327600_7280500 | LOSS | -40 | 80 | -40.01 | -100.00 | -29.02 | 19 | 2 |
| W327600_7280500 | LOSS | -20 | 80 | -19.96 | -20.73 | -17.58 | 5 | 0 |
| W328100_7280750 | GROWTH | +5 | 98 | +4.99 | +1.44 | +5.29 | 1 | 0 |
| W328100_7280750 | GROWTH | +10 | 98 | +9.99 | +8.65 | +10.60 | 1 | 0 |
| W328100_7280750 | GROWTH | +20 | 97 | +19.97 | +15.11 | +21.87 | 11 | 0 |
| W328100_7280750 | LOSS | -60 | 97 | -60.91 | -100.00 | -46.97 | 64 | 29 |
| W328100_7280750 | LOSS | -40 | 98 | -40.01 | -100.00 | -32.02 | 32 | 3 |
| W328100_7280750 | LOSS | -20 | 98 | -20.00 | -22.54 | -17.48 | 12 | 0 |

- **u draw.** u was drawn with seed 662800 (`logs/build_v3/seeds.csv`) for 1,951 DEV and 1,594 LOCKED crowns. The values are in `key_v3/nuisance.csv`, which is never copied to 06_Lab.
- **Version 3 is computed, not rewritten.** It rewrites no LAZ file: the loader applies u on read (`scripts/nuisance_v3.py`, shared with `scripts/build_truth_v3.py`).

## Figure

`results/fig_baselines.png` (2 × 2, version 3, DEV):
- **(a)** primary score with fold values, for B0, B1, B2 and the one-survey group B3, B4;
- **(b)** recall by true change size;
- **(c)** primary score by epoch1 returns bin;
- **(d)** share of NONE crowns called changed, by epoch1 returns bin.

`results/fig_baselines_v4.png` is the same figure for version 4.

## Deviations and notes

- **Baseline scoring lives in `harness/run_baselines.py`**, not in `baselines.py`. This keeps `baselines.py` free of the loader so it can be copied into 06_Lab. B3 and B4 are in `baselines.py`.
- **The rules changed after results were seen.** P2 and the P1 pass mark were redefined by the human side after their results were known. Both are recorded, dated, in `logs/block2_log.md`.
- **One failed build run.** The v2 build's first run failed because `key_v2/` did not exist. It is kept in `logs/failed/`.
- **BLAS crash and its fix.**
  - In this environment, numpy matrix multiplication (BLAS) crashes the process with Windows error 0xc06d007f unless the env's DLL folders are on PATH, as `conda activate` would put them. The v1 build log saw the same crash through `numpy.linalg`.
  - The figure script hit it twice; those runs are kept in `logs/failed/make_figure_run*_FAIL_*`. It was then run with the same interpreter and those folders prepended to PATH.
  - A crash is fatal, never silent, so no other result can be affected.
- **The scale moves planted sizes near the floor.** u is applied before the 1.3 m return floor, so it changes which returns count towards the P95.
  - Classes are unchanged (W1), but reached sizes spread around their targets: see the truth table.
  - On DEV, 121 edited crowns now miss their target by > 1 pp, and 32 LOSS crowns end with no return >= 1.3 m. In version 2 the counts were 45 and 45.
  - true_change_pct in truth v3 and in dev_truth.csv is the reached size under the scale.
- **Unscaled points outside crowns.** Points outside analysed crowns keep their unscaled hag, as specified. Whether u can be recovered from the lab is tested by the auditor below.
- **One-survey signal remains.** In version 3, B3 (epoch2 only) recalls 0.9394 of the LOSS <= -50 % bin (n = 99) but at most 0.4583 of any other changed bin.
  - That bin holds the DEV LOSS crowns left with no full-density return >= 1.3 m after the edit (32 crowns).
  - This is reported, not fixed.
- **Earlier files are untouched.** Versions 1 and 2 (benchmark, key, config.ini, results, logs) were not modified. All version 2 and 3 result files carry `_v2` / `_v3` suffixes, apart from `fig_baselines.png` and this report, which are new in this block and cover version 3.

## Auditor findings, Block 2c (version 3 / 06_Lab; independent sub-agent; inserted unedited from logs/auditor_block2/findings.md)

# Independent audit of benchmark version 3 (gates W1-W4, recovery of u, recovery of class)

Auditor code only. No builder script, gate code or builder result was imported or reused. The builder scripts were read for reference only. All scripts and outputs are in `05_PlanA/logs/auditor_block2/`, and every number below comes from one of them. Interpreter: planA env, `python -B`. Nothing was written outside this folder, and no `__pycache__` appeared in 06_Lab (checked by listing it after the scorer import). On the LOCKED window only the truth metric was recomputed (W1/W2); no score, feature or prediction was computed there.

## Summary

| gate | verdict |
|---|---|
| W1 true_class v3 == v2 | PASS |
| W2 NONE crowns: full-density P95 before == after (u applied) | PASS (DEV and LOCKED) |
| W3 H1/P3 fields | PASS |
| W3 H2 per-crown return counts | PASS |
| W3 H3 scorer (all-NONE = 1/3, perfect = 1) | PASS |
| W3 P2 random predictions ~1/3 | PASS |
| W4 lab folder reveals nothing beyond dev_truth.csv | FAIL: u can be recovered from the lab data |
| Recovery of u | YES |
| Recovery of the true class by a non-change channel | PARTIALLY (a single-epoch fingerprint of the planted edit) |

## W1: true_class unchanged (script `a4_truth_recompute.py`, output `a4_truth_recompute.out`)
- The v2 and v3 truth tables each have 7090 rows.
- 0 rows are unmatched on (window_id, variant, crown_id), and v3 has 0 duplicate keys.
- 0 true_class mismatches.
- **PASS.**

## W2: NONE crowns, full-density P95 before == after with u applied (`a4_truth_recompute.py`)

**Method.** I wrote my own pipeline to the spec:
- crown labels: rasterise every polygon of the crowns layer onto a 1 m integer-aligned grid, 0 = no crown;
- DTM: value of the containing 1 m cell, no interpolation;
- hag = round((Z − DTM)/0.001)·0.001;
- scaling: hag' = round(hag·u/0.001)·0.001 for points of analysed crowns only;
- P95: numpy percentile "linear" over returns with hag' ≥ 1.3 m;
- input: all points of full_before.laz and full_after.laz.

**DEV (W328100_7280750).** 1951 crowns, all of which are analysed; u ranges from 0.60006 to 1.59977.
- 1365 NONE crowns: P95 before equals P95 after exactly for 1365 of 1365.
- Their counts of returns ≥ 1.3 m are also equal for 1365 of 1365.
- No NONE crown has an undefined P95.

**LOCKED (W327600_7280500), truth metric only.** 1594 crowns; u ranges from 0.60045 to 1.59953.
- 1116 NONE crowns: P95 equal for 1116 of 1116, counts equal for 1116 of 1116.

**Cross-check against key_v3/truth.csv.**
- My P95s, rounded to 6 decimals, equal p95_full_before_m and p95_full_after_m for 1951 of 1951 crowns (DEV) and 1594 of 1594 (LOCKED). The maximum absolute difference is 0.
- n_full_before and n_full_after match for every crown.
- The direction of every edit is reproduced: LOSS P95 after < before (or undefined) for 293 of 293 DEV and 239 of 239 LOCKED crowns; GROWTH P95 after > before for 293 of 293 DEV and 239 of 239 LOCKED crowns.

**PASS.**

## W3: harness checks on DEV v3

### H1/P3: lab data fields (`a1_inventory.py`, `a2_labbasics.py`, `a5_lab_vs_spec.py`)
- Each epoch npz holds exactly x, y, hag (float64), return_number and number_of_returns (uint8), and crown_id (int64).
- Each crowns npz holds exactly treeID (int64, 1951 values) and geometry_wkt.
- The npz archives contain no other members and no zip comments.
- In all four epoch files the lab arrays are bitwise identical to my own recomputation from the version 2 LAZ plus u:
  - x and y are identical and in the same order as the LAZ;
  - return_number and number_of_returns are equal;
  - crown_id equals my label-grid assignment;
  - hag equals my scaled hag', maximum difference 0.
- The 1951 outlines are exactly equal (shapely equals_exact, tolerance 0) to the crowns layer of crowns.gpkg.
- The gpkg columns area_m2, inside_window, treetop_height and low_support_dtm, and the treetops layer (height, winRadius), are not carried into the lab.

**PASS.**

### H2: per-crown counts of returns with hag' ≥ 1.3 m (`a4_truth_recompute.py`)
- Recomputed from the version 2 epoch files over the window plus 20 m buffer (half-open), with u applied.
- n_returns_epoch1 and n_returns_epoch2 match key_v3 for 1951 of 1951 crowns in each of DENSITY epoch1, DENSITY epoch2, DENSITY_LINE epoch1 and DENSITY_LINE epoch2.
- Points read: 708,963 per epoch1 file and 7,089,630 per epoch2 file.

**PASS.**

### H3: scorer (`a10_scorer.py`)
- I imported 06_Lab/scorer.py read-only and also wrote an independent re-implementation: mean of the NONE, LOSS and GROWTH recalls per dev_fold, averaged over the 4 folds, with exact fractions.
- All-NONE (B0): exactly 1/3 in every fold, for both DENSITY and DENSITY_LINE, in both implementations. It is also 1/3 on covered crowns only.
- Perfect predictions: exactly 1 in both implementations.

**PASS.**

### P2: random predictions in the training-fold class shares (`a10_scorer.py`)
- Lab scorer, 200 seeds: mean 0.3323, sd 0.0110, range 0.3070 to 0.3661. 200 of 200 runs fall inside 0.30–0.37.
- Independent scorer, 200 other seeds: mean 0.3352, sd 0.0115, range 0.3040 to 0.3646.
- Results are the same for both variants.

**PASS.**

## W4: what 06_Lab reveals (`a1_inventory.py`, `a2_labbasics.py`, `a5_lab_vs_spec.py`, `a11_devtruth.py`, `a3_u_lattice.py`, `a9_u_ground.py`)

| item | result |
|---|---|
| LAZ/LAS file | none. 14 files: 6 npz (zip, magic PK), 6 text files, dev_truth.csv, README.md |
| LOCKED window | none. All x lie in 328080–328369.999 and all y in 7280730–7281019.999 (DEV plus buffer, disjoint from LOCKED). No text file mentions W327600, 7280500, LOCKED, key_v*, fulldensity or nuisance |
| gps_time, treetop_height, height, winRadius or z field | none present as a field |
| unscaled hag | inside crowns, every hag equals the scaled hag' (bitwise). Points with crown_id 0 are unscaled, as the spec defines |
| dev_truth.csv | columns treeID, variant, true_class, true_change_pct, dev_fold; equals key_v3 for 3902 of 3902 rows (class, pct, fold) |
| u, or anything that allows u to be recovered | **present: u is recoverable (next section)** |

**W4 verdict: FAIL**, on the u item only.

Related observation: the arrays keep the LAZ point order, which is gps_time order. 99.78% (epoch1) and 99.98% (epoch2) of consecutive points have non-decreasing gps_time. The array index therefore acts as an acquisition-time proxy, although no gps_time field is present. I found no class signal in that order (see below).

## Recovery of u

**Channel 1: the 0.001 m quantisation lattice** (`a3_u_lattice.py`, outputs `a3_u_lattice_*.out/csv`).
- **Mechanism.** hag is an integer k times 0.001 m, and hag' = round(k·u)·0.001 = m·0.001. Every observed integer m therefore lies within 0.5 of a multiple of u. The phase exp(2πi·m/u) then has mean sinc(π/u): positive for u > 1, negative for u < 1, and about 0 at a wrong u.
- **Procedure.** For each crown:
  - take the integer histogram of m;
  - high-pass it (subtract a 31-bin moving average);
  - FFT it;
  - search u over a 200,001-point grid in [0.55, 1.70] with a matched filter (harmonics 1 to 3).
- **Inputs.** Only the 06_Lab npz arrays. nuisance.csv was read only at the end, to score the estimate.

| input | Pearson r(u_hat, u) | Spearman | share within 0.05% | within 1% | within 5% | median relative error |
|---|---|---|---|---|---|---|
| DENSITY epoch1+epoch2 | 0.9607 | 0.9496 | 0.8293 | 0.8498 | 0.8888 | 7.9e-6 |
| DENSITY epoch2 only | 0.9562 | 0.9434 | 0.8165 | 0.8416 | 0.8795 | 8.4e-6 |
| DENSITY epoch1 only | 0.6283 | 0.5879 | 0.3608 | 0.4044 | 0.4593 | 0.084 |
| DENSITY_LINE epoch1+epoch2 | 0.9642 | 0.9535 | 0.8350 | 0.8544 | 0.8852 | 7.3e-6 |

- **Where it fails.** DENSITY, both epochs: 293 failures above 1% error. They sit near u ≈ 1 (true-u quartiles 0.919, 0.981, 1.023, where the lattice is weak and the high-pass removes it) and on small crowns (median 424 points, against 1039 overall).
- **Result.** Where the attack succeeds it recovers u essentially exactly, to about 1e-5 relative.

**Channel 2: spread of near-ground returns** (`a9_u_ground.py`).
- Ground returns inside a crown are scaled by u. Ground returns outside crowns (crown_id 0) are not, so they act as an unscaled reference.
- The ratio of within-crown to outside-crown MAD of returns with |hag| < 0.5 m gives r(log u_hat, log u) = 0.4589 and Spearman 0.4878, over 1930 crowns. The median relative error is 0.26.
- This channel is weaker but independent of channel 1.

Other channels a careful adversary could also use, not quantified here: height discontinuities at crown boundaries against unscaled neighbouring points, and agreement between the epochs.

**Answer: YES, u can be recovered** from the lab files alone:
- exactly (relative error below 0.05%) for 83% of DEV crowns;
- r = 0.96 overall;
- from epoch2 alone, 82% of crowns.

This defeats the purpose of the nuisance factor, because an agent can divide hag by u_hat and restore the version 2 heights.

**Likely fix.** Dither below the quantum (for example, add uniform ±0.0005 m to Z or hag before scaling) or work from unquantised values, so that hag' is not a deterministic rounding of an integer lattice. Then re-run this attack. A per-crown scale also visibly rescales ground returns (channel 2). Consider leaving the returns below a height floor unscaled, or accept that channel and quantify it.

## Recovery of the true class

dev_truth.csv was used only to measure success.

**1. Point identity between epochs** (`a6_shared_points.py`). This is not a leak.
- DENSITY: 69 of 708,963 epoch1 points share an exact (x, y) with an epoch2 point. DENSITY_LINE: 108.
- In every such pair the heights differ: the share with equal hag is 0 in every class. These are coincidences, not shared returns.
- Epoch1 and epoch2 are disjoint draws, so there is no point-identity change signal.

**2. Metadata and ordering** (`a7_order_meta.py`). No leak found. The per-crown statistics tested, with their AUCs for LOSS-vs-rest and GROWTH-vs-rest:

| statistic | AUC range |
|---|---|
| treeID, row position in dev_truth (sorted by variant, treeID) | 0.466–0.503 |
| treeID mod 2, treeID mod 10 | 0.481–0.527 |
| WKT length and vertex count (crown size) | 0.458–0.527 |
| mean array position of each crown's returns, number of contiguous runs (gps order) | 0.459–0.535, all four epoch files |
| returns of any height in each epoch, and their epoch2/epoch1 ratio | 0.465–0.531 |

- At 293 against 1658 crowns, the standard error of an AUC is about 0.018, so these values are at most about 2 SE from 0.5.
- Class counts by dev_fold are not balanced the same way in every fold (for example fold 3: 46 GROWTH, 56 LOSS, 260 NONE). This is not exploitable without the labels.
- NONE true_change_pct is always 0. dev_truth is v3 truth, not v2 (only 2762 of 3902 pct values equal v2).

**3. Single-epoch quantisation fingerprint of the planted edit** (`a8_edit_lattice.py`, `a8b_check_freq.py`, output `a8_edit_lattice_DENSITY.out`, `a8b_check_freq.out`). **This is a leak**: a synthetic artefact, not a real change signal.
- **Origin.** build_benchmark_v2.py writes edited crowns as Z' = DTM + s·(Z − DTM), re-quantised to 0.001 m. Inside a 1 m DTM cell, the version 2 hag integers of an edited crown therefore lie on a lattice of spacing s. Unedited crowns carry no such lattice.
- **Procedure, epoch2 alone.** Undo u with u_hat from channel 1, which is itself a lab-only estimate. Then sum the per-cell power spectra of the integer heights and take the maximum over frequencies 0.03–0.5. Epoch1, which is never edited, is the control.

| crowns | epoch2 AUC LOSS vs NONE | epoch2 AUC GROWTH vs NONE | epoch1 control AUC LOSS / GROWTH |
|---|---|---|---|
| u_hat > 1.03 (141 LOSS, 147 GROWTH, 624 NONE) | **0.775** | 0.580 | 0.530 / 0.484 |
| all crowns | 0.591 | 0.521 | 0.530 / 0.491 |
| u_hat < 0.97 | 0.505 | 0.523 | 0.527 / 0.502 |

- On u_hat < 0.97 crowns the u < 1 collision structure masks the signal with this simple statistic.
- **Confirmation (evaluation only, using s from key_v2 edit_parameter).** For 89 of 288 edited crowns with u_hat > 1.03, the epoch2 spectral peak lies within 0.002 of the edit frequency frac(1/s): 46.8% of LOSS and 15.6% of GROWTH crowns. The same holds for only 3 crowns in epoch1. So the peak is the edit lattice, not a height-distribution effect, and in those crowns it also reveals s.
- The LOSS factors s range from 0.319 to 0.80, the GROWTH factors from 1.05 to 1.228. The GROWTH lattice is weaker because s is close to 1.
- This artefact comes from the version 2 edit, not from u. Version 3 only obscures it for crowns with u < 1.

**Answer: PARTIALLY.**
- There is no leak through ordering, metadata, file structure or shared points.
- There is a real non-change leak: an epoch2-only fingerprint of the planted edit. It separates LOSS from NONE with AUC 0.775 on the 47% of crowns with u_hat > 1.03, and GROWTH from NONE with AUC 0.580.
- I did not try to turn it into a full classifier (no new methods), so the reachable score is not measured.
- **Likely fix.** The same as for u: dither below the 0.001 m quantum when the edited Z is written, so that the edit leaves no lattice.

## Other observations
- **Label grid.** The crowns layer of each benchmark_v2 crowns.gpkg holds only the analysed crowns (1951 DEV, 1594 LOCKED), so "rasterise all polygons" and "analysed crowns" give the same grid. Every non-zero crown_id in the lab belongs to an analysed crown.
- **Variants share inputs.** For each window, the label grids and DTMs of DENSITY and DENSITY_LINE are identical. The DENSITY and DENSITY_LINE epoch2 files are different draws (only 0.0015% of positions have equal x).
- **Size of the u failures.** About 15% of crowns (u close to 1, or few points) escape the channel 1 attack. A better attack would raise this figure, not lower it.
- **Scripts:** `a1_inventory.py`, `a2_labbasics.py`, `a3_u_lattice.py`, `a4_truth_recompute.py`, `a5_lab_vs_spec.py`, `a6_shared_points.py`, `a7_order_meta.py`, `a8_edit_lattice.py`, `a8b_check_freq.py`, `a9_u_ground.py`, `a10_scorer.py`, `a11_devtruth.py`. Each has a matching `.out` file, plus csv and npy intermediates.

## Auditor findings, Part A (version 4 / 06_Lab_v4; fresh independent sub-agent; inserted unedited from logs/auditor_block2d/findings.md)

# Leak audit, 06_Lab_v4 (block 2d)

Scope: I attacked the lab data in `06_Lab_v4/data` with my own code. The hidden key (`05_PlanA/key_v3/nuisance.csv`, rows for window W328100_7280750) was used only to score u estimates. I opened only the header of `truth.csv` and did not use it. AUCs use `dev_truth.csv` labels. The main case is DENSITY; DENSITY_LINE is the check. All scripts and outputs are in `05_PlanA/logs/auditor_block2d/`, and every script was run through `06_Lab_v4/run_py.bat -B`.

## 1. u recovery

**Best Pearson: r = +0.895 (Spearman +0.919), n = 1946 crowns, DENSITY.**
- Method: epoch1 per-crown P95 divided by an allometric fit of P95 on crown area (a log-log line fitted to all crowns, no labels).
- It works because the natural spread of tree heights in this window is small compared with the u range (0.6 to 1.6). Raw epoch1 P95 alone already gives r = +0.797.
- The channel is plain height scaling, not a numerical artefact.

**Best Spearman: rho = +0.937 (Pearson +0.792), DENSITY.**
- Method: the mean of two standardised log estimates, both from epoch1, with equal weight: the allometric residual and edge-LSQ (p90).
- Edge-LSQ means: build a 1 m raster of a per-cell height statistic (cell max, median or p90). Take every pair of 4-neighbouring cells that hold different crown ids. Solve a robust least-squares system: log h_a − log h_b = log u_a − log u_b, with crown_id 0 (unscaled) as the anchor plus one bias term for edges between a crown and the outside.

**DENSITY_LINE check:** allometric (epoch1) r = +0.884 / rho = +0.911; edge-LSQ (epoch1, p90) r = +0.813 / rho = +0.871.

**Other channels tried (DENSITY, Pearson / Spearman with true u):**

| channel | epoch | Pearson | Spearman |
|---|---|---|---|
| edge-LSQ, cell max, lag 1 | 1 | +0.848 | +0.906 |
| edge-LSQ, cell p90, lag 1 | 1 | +0.851 | +0.910 |
| edge-LSQ, cell median, lag 1 | 1 | +0.816 | +0.885 |
| edge-LSQ, lag 2 (max / median / p90) | 1 | +0.844 / +0.820 / +0.846 | +0.896 / +0.874 / +0.898 |
| edge-LSQ, cell max, lag 1 | 2 | +0.743 | +0.765 |
| edge-LSQ, geometric mean of the epoch1 and epoch2 estimates | 1+2 | +0.837 | +0.865 |
| raw P95 | 1 | +0.797 | +0.855 |
| raw P95 | 2 | +0.691 | +0.723 |
| P95 / allometric(area) | 2 | +0.749 | +0.762 |
| P95 / geometric-mean P95 of neighbouring crowns within 10 m / 20 m | 1 | +0.807 / +0.810 | +0.837 / +0.860 |
| P95 / P95 of outside-crown returns within r+3 m | 1 | +0.802 | +0.848 |
| low layer: median of last-of-many returns < 3 m, inside vs outside within r+5 m | 2 | +0.412 | +0.429 |
| fraction of crown returns < 1.0 m (truncation at 0.5 m) | 2 | −0.262 | −0.504 |
| tie fraction (duplicate hag values in a crown) | 1 / 2 | −0.303 / −0.269 | −0.290 / −0.322 |
| lattice: share of hag*100 even, ≡0 mod 5, ≡0 mod 10, chi² of mod-10 residues | 1, 2 | \|r\| ≤ 0.021 | \|rho\| ≤ 0.027 |
| return structure: share of last-of-many returns; mean return_number/number_of_returns | 1, 2 | +0.010 to +0.108 | +0.012 to +0.122 |
| count ratio n(epoch2)/n(epoch1) | 1+2 | +0.012 | +0.007 |

Notes on these channels:
- **Lattice and bit patterns.** Every hag value is bit-identical to k·0.01 for its integer k, and each value k has exactly one float bit pattern across the whole file (`a02_bits.py`). There is no channel based on the computation path. The ±0.005 m dither followed by rounding to 0.01 m erases the 0.001 m lattice; every lattice feature correlates with u at |r| < 0.03.
- **Agreement between the epochs.** This cannot reveal u, because u is the same in both epochs and cancels in any ratio.
- **epoch2 alone.** Only the product u·s can be identified from epoch2, because the edit and u are the same scaling operation on hag. This is why every epoch2 channel is weaker.

## 2. Artefact features (not a height statistic, not a crown area)

Feature pool (`a06_features.py`):
- **Metadata:** treeID, array position, number of vertices and WKT length, ring orientation, start vertex, compactness (perimeter / √area), centroid.
- **Counts:** n, occupied 1 m cells, returns per occupied cell.
- **Array order:** mean, std and range of normalised index; share of returns whose predecessor has the same crown id.
- **Return structure:** share of first, single, last, last-of-many and intermediate returns; mean return_number, number_of_returns and their ratio; share of returns with number_of_returns = 1, 2, 3.
- **Duplicates:** share of duplicated x,y.
- **Cell position:** sub-cell position and distance to the 1 m cell edge.
- **Rounding residues:** share of hag*100 even, ≡0 mod 5, ≡0 mod 10; chi² of mod-10 residues.
- **Ties:** tie fraction and distinct values / n.
- **Cross-epoch:** the epoch2 − epoch1 difference of each feature, and the n ratio.

Selection: the feature and its sign were chosen by AUC on the 3 training dev_folds, and the AUC was computed on the held-out fold (`a07_cv.py`).

### DENSITY (main case)

| feature set | class vs NONE | mean held-out AUC | folds 1 / 2 / 3 / 4 | feature chosen |
|---|---|---|---|---|
| (b) both epochs | LOSS | **0.701** | 0.779 / 0.700 / 0.636 / 0.690 | x_d_distinct_over_n (−) in all 4 folds |
| (b) both epochs | GROWTH | **0.539** | 0.510 / 0.560 / 0.601 / 0.487 | e1_idx_mean, x_d_distinct_over_n ×2, e1_dedge |
| (c) epoch2 alone | LOSS | **0.595** | 0.585 / 0.604 / 0.575 / 0.616 | e2_lastmulti (−) once, e2_tiefrac (+) ×3 |
| (c) epoch2 alone | GROWTH | **0.483** | 0.507 / 0.524 / 0.431 / 0.471 | varies (e2_idx_mean, meta_cx, e2_inter, compactness) |
| (c) epoch1 alone | LOSS | **0.533** | 0.512 / 0.520 / 0.563 / 0.536 | varies (start vertex, compactness ×2, e1_share_nr2) |
| (c) epoch1 alone | GROWTH | **0.524** | 0.510 / 0.543 / 0.557 / 0.487 | e1_idx_mean ×2, e1_dedge ×2 |

### DENSITY_LINE (check)

| feature set | class vs NONE | mean held-out AUC | folds 1 / 2 / 3 / 4 |
|---|---|---|---|
| (b) both epochs | LOSS | 0.701 | 0.751 / 0.686 / 0.656 / 0.713 |
| (b) both epochs | GROWTH | 0.540 | 0.502 / 0.587 / 0.536 / 0.536 |
| (c) epoch2 alone | LOSS | 0.594 | 0.578 / 0.602 / 0.573 / 0.624 |
| (c) epoch2 alone | GROWTH | 0.493 | 0.512 / 0.524 / 0.464 / 0.471 |
| (c) epoch1 alone | LOSS | 0.530 | 0.515 / 0.520 / 0.563 / 0.521 |
| (c) epoch1 alone | GROWTH | 0.482 | 0.449 / 0.483 / 0.526 / 0.471 |

### Raw in-sample AUC of the top candidates (DENSITY)

An AUC below 0.5 means the feature separates with the opposite sign.

- **Both epochs, LOSS:**
  - x_d_distinct_over_n 0.297
  - e2_tiefrac 0.627
  - x_d_tiefrac 0.625
  - e2_distinct_over_n 0.379
  - x_n_ratio 0.400
  - x_log_n_ratio 0.400
- **Both epochs, GROWTH:**
  - x_d_distinct_over_n 0.561
  - x_d_tiefrac 0.454
  - e1_dedge 0.457
  - e1_idx_mean 0.541
  - e2_idx_mean 0.540
  - e1_mod5 0.463
- **epoch2 alone, LOSS:**
  - e2_tiefrac 0.627
  - e2_distinct_over_n 0.379
  - e2_lastmulti 0.403
  - e2_rn 0.420
  - e2_rn1 0.578
  - e2_rnfrac 0.438
- **epoch2 alone, GROWTH:**
  - e2_idx_mean 0.540
  - meta_perim_over_sqrt_area 0.524
  - meta_startvert_y_mod 0.524
  - e2_inter 0.524
  - meta_cx 0.524
  - e2_mod10 0.478
- **epoch1 alone, LOSS:**
  - meta_startvert_x_mod 0.442
  - meta_perim_over_sqrt_area 0.447
  - e1_share_nr2 0.553
  - e1_single 0.455
  - e1_chi2_mod10 0.544
- **epoch1 alone, GROWTH:**
  - e1_dedge 0.457
  - e1_idx_mean 0.541
  - e1_mod5 0.463
  - e1_rnfrac 0.466
  - e1_last 0.467

### What the surviving signal is

**Ties / distinct values (the LOSS signal, 0.70 held-out).** This is a proxy for height spread, not a rounding leak.
- A crown whose heights are compressed by s < 1 occupies fewer 0.01 m bins, so it has more ties.
- I regressed distinct-values / n on log n and log(P95 − P05) using NONE crowns only (`a08_checks.py`). The residual's in-sample AUC is only 0.547 (epoch1) and 0.504 (epoch2) for LOSS, and 0.505 / 0.546 for GROWTH. For the epoch2 − epoch1 difference it is 0.531 / 0.532.
- In other words, once height spread is controlled for, the tie signal disappears.

**Count ratio n2/n1 and share of last-of-many returns (LOSS, about 0.60).** This is the physical deletion channel.
- Returns pushed below the 0.5 m floor by s < 1 are dropped.
- Low returns are mostly later returns of multi-return pulses, so the epoch2 return mix shifts toward first returns.
- number_of_returns is not rewritten after the deletion, but ground returns are always dropped anyway, so this alone carries no strong signal.

**GROWTH.** No artefact feature beats about 0.54 held-out. The epoch1-alone results are at chance, as they must be, since epoch1 is unedited.

### For reference: height statistics (outside the artefact definition)

These are the `REF_*` features:
- Both epochs, P95 ratio: held-out AUC 0.989 for LOSS and 0.901 for GROWTH (DENSITY); 0.977 and 0.865 (DENSITY_LINE).
- epoch2 P95 alone, in-sample: 0.845 for LOSS and 0.590 for GROWTH. The hidden u does not mask large LOSS edits in epoch2 alone.

## 3. What else I tried, with no leak found

- **npz file structure:** member order, compression and timestamps (all 1980-01-01) are the same for every file and variant. The dtypes are fixed: x, y and hag float64; return fields uint8; crown_id int64.
- **Precision:** x and y are exact to 0.001 m.
- **Bit patterns:** each hag value has exactly one bit pattern (`a02_bits.py`).
- **Array order:** the order follows the scan or flight line, is not sorted by crown, x or y, and returns of one pulse are not adjacent (`a05_pulse_check.py`). Index-based features reach at most 0.54.
- **Duplicated x,y:** 6 returns in epoch1 and 326 in epoch2. As a per-crown share they carry no class signal.
- **Crown polygons:** vertex count, start vertex, orientation, WKT length and treeID order give no signal beyond about 0.55 in-sample, which is chance-level selection.
- **Edge test for whether edits leak past the crown cells:** I compared the P90 of outside-crown returns within 1 m of a crown, epoch2 over epoch1. Class medians are NONE 1.012, LOSS 1.018 and GROWTH 1.021. CV AUC is 0.487 for LOSS and 0.537 for GROWTH. The edits stay inside the crown cells.

## 4. Scripts behind each number

| script | produces |
|---|---|
| `a01_inspect.py` | file and array metadata, lattice check, ordering, duplicates |
| `a02_bits.py` | bit-pattern determinism of hag |
| `a03_u_recovery.py` | edge-LSQ, allometric, neighbour and low-layer u channels → `u_recovery_DENSITY.csv`, `u_recovery_DENSITY_LINE.csv` |
| `a04_u_combo.py` | combined u estimate (best Spearman 0.937) → `u_combo_DENSITY.csv` |
| `a09_u_lattice.py` | correlations of the lattice, return-structure, count and tie features with u → `u_lattice_DENSITY.csv` |
| `a05_pulse_check.py` | pulse adjacency and array order |
| `a06_features.py` | per-crown feature table → `features_DENSITY.csv`, `features_DENSITY_LINE.csv` |
| `a07_cv.py` | 4-fold CV selection, held-out and in-sample AUCs → `cv_DENSITY.csv`, `cv_DENSITY_LINE.csv` |
| `a08_checks.py` | tie residual after controlling for spread; edge-ring leak test (DENSITY) |
| `common.py` | loaders, AUC, CV helper |

## Bottom line

- **u:** recoverable to r ≈ 0.90, but only through height scaling (allometry, edges and neighbours in epoch1). There is no numerical or lattice leak. In epoch2 alone, u and s cannot be separated.
- **Artefacts:** the best non-height feature separates LOSS from NONE at a held-out AUC of 0.70 using both epochs and 0.60 using epoch2 alone. Both are explained by height spread (ties) and by the physical deletion of returns below 0.5 m.
- **GROWTH and epoch1 alone:** at or near chance (0.48 to 0.54).
- **Overall:** I found no rounding, ordering, metadata or edge artefact that leaks the class.
