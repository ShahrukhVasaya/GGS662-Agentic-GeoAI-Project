# Robustness check v4T: LOSS made by removing the top of the crown

3 Dec 2026, Block 4b. DEV only (window W328100_7280750). The plan is in `final/ROBUSTNESS_PLAN.md`, written at
18:09:44, before any v4T file existed. Nothing was tuned on v4T. The frozen methods, the selection and the LOCKED plan
do not change, whatever the result.

## Result: by the pre-declared reading, the advantage does NOT hold

Reading fixed in the plan: DENSITY, Test 1 (transfer), PRIMARY minus B2+.

| | PRIMARY | B2+ | PRIMARY − B2+ | reading |
|---|---|---|---|---|
| DENSITY, Test 1 | 0.8173 | 0.8887 | **−0.0714** | below 0: **advantage does not hold** |

The frozen PRIMARY (run 2 idea_04) loses its advantage over B2+ when LOSS is made by deleting the top of the crown.
On v4 it led B2+ by +0.0624 (0.9523 against 0.8899). On v4T, with the v4 fit, it trails by −0.0714. The SECONDARY
(run 3 idea_08) keeps a lead over B2+ in every cell. It is reported for information only: the plan's reading concerns
the PRIMARY.

## 1. Scores (primary score: mean of the three class recalls, mean of 4 folds, all crowns)

Test 1 = transfer: fit on the other three folds of v4, predict the held-out fold of v4T.
Test 2 = refit: 4-fold CV within v4T. v4 = the Block 4a DEV score, for reference.

| method | DENSITY Test 1 | DENSITY Test 2 | DENSITY v4 | DENSITY_LINE Test 1 | DENSITY_LINE Test 2 | DENSITY_LINE v4 |
|---|---|---|---|---|---|---|
| B1 | 0.6220 | 0.6220 | 0.6142 | 0.6199 | 0.6199 | 0.6053 |
| B2 | 0.8625 | 0.8618 | 0.8506 | 0.8230 | 0.8228 | 0.8124 |
| B2+ | **0.8887** | 0.8880 | 0.8899 | 0.8499 | 0.8497 | 0.8484 |
| B3 | 0.5220 | 0.6364 | 0.5157 | 0.5148 | 0.6421 | 0.5191 |
| PRIMARY (method_frozen) | **0.8173** | 0.8619 | 0.9523 | 0.8002 | 0.8234 | 0.9270 |
| SECONDARY (method_secondary_frozen) | 0.9244 | 0.9408 | 0.9483 | 0.9040 | 0.9112 | 0.9235 |

PRIMARY minus B2+ in the other cells (for information; not part of the reading):
- DENSITY Test 2: −0.0261;
- DENSITY_LINE Test 1: −0.0497;
- DENSITY_LINE Test 2: −0.0263.

Fold values, covered-crown scores and every breakdown are in `results/robustness_v4T_table.csv`.

## 2. Per-class recall (pooled out-of-fold)

| method | test | NONE | LOSS | GROWTH |
|---|---|---|---|---|
| PRIMARY, DENSITY | v4 | 0.932 | 0.980 | 0.952 |
| PRIMARY, DENSITY | Test 1 | 0.932 | **0.577** | 0.952 |
| PRIMARY, DENSITY | Test 2 | 0.834 | 0.805 | 0.959 |
| B2+, DENSITY | v4 | 0.857 | 0.980 | 0.829 |
| B2+, DENSITY | Test 1 | 0.857 | 0.976 | 0.829 |
| B2+, DENSITY | Test 2 | 0.855 | 0.976 | 0.829 |
| PRIMARY, DENSITY_LINE | Test 1 | 0.902 | 0.580 | 0.918 |
| B2+, DENSITY_LINE | Test 1 | 0.776 | 0.959 | 0.802 |

All of the PRIMARY's loss is in LOSS recall. Its NONE and GROWTH predictions in Test 1 are the same as on v4 for
1656 of 1658 crowns on each variant. v4T changes nothing on those crowns, so this is expected.

**Recall by true change, DENSITY Test 1 against v4:**

| true change | PRIMARY v4T Test 1 | PRIMARY v4 | B2+ v4T Test 1 | B2+ v4 |
|---|---|---|---|---|
| LOSS ≤ −50 % | 0.883 (91/103) | 1.000 | 1.000 | 1.000 |
| LOSS (−50, −30] % | 0.744 (67/90) | 0.969 | 0.978 | 0.969 |
| LOSS > −30 % | **0.110 (11/100)** | 0.969 | 0.950 | 0.969 |

## 3. Confusion matrices (rows: true class; columns: predicted class; all crowns pooled over folds)

**PRIMARY, DENSITY, Test 1 (transfer)**

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1272 | 16 | 77 |
| LOSS | 108 | 169 | 16 |
| GROWTH | 12 | 2 | 279 |

**B2+, DENSITY, Test 1 (transfer)**

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1170 | 5 | 190 |
| LOSS | 4 | 286 | 3 |
| GROWTH | 50 | 0 | 243 |

**PRIMARY, DENSITY, Test 2 (refit)**

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1138 | 146 | 81 |
| LOSS | 37 | 236 | 20 |
| GROWTH | 9 | 3 | 281 |

**B2+, DENSITY, Test 2 (refit)**

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1167 | 8 | 190 |
| LOSS | 4 | 286 | 3 |
| GROWTH | 50 | 0 | 243 |

The DENSITY_LINE matrices are in `logs/block4b/robustness_tables.txt`.

## 4. What the numbers say (interpretation, not part of the reading)

- **Top removal cuts the P95 but leaves most of each crown's points.** B2 and B2+ classify on the P95 change, so
  they see the same signal as in v4.
- **The PRIMARY doesn't.** It takes the mode of pooled neighbour log height ratios, which suits a whole-crown scaling.
  A crown that lost only its top 5 % of returns keeps most of its height distribution, so the mode barely moves, and
  the PRIMARY calls it NONE. That accounts for 108 of its 124 LOSS errors on DENSITY.
- **Refitting on v4T (Test 2) only partly recovers.** LOSS recall reaches 0.805, but at a cost to NONE (0.834).
- **The SECONDARY** (local maximum-likelihood scaling) loses less LOSS recall: 0.908 in Test 1.
- **B3**, the epoch2-only classifier, gains a lot when refitted on v4T (LOSS recall 0.877). Its features evidently
  pick up the missing top directly. It is still far below B2+.

## 5. The v4T data (`scripts/build_v4T.py`; `logs/build_v4T/build_v4T_summary.json`)

**Identical to v4.** Window, crowns, the 293 LOSS and 293 GROWTH crowns, classes, targets, dev_fold, GROWTH edits,
epoch1 files, the epoch2 point draw, nuisance scale u, 0.5 m floor and noise. Checked by `harness/check_v4T.py`
(`logs/block4b/check_v4T.json`):
- epoch1 arrays are identical;
- every epoch2 point outside the LOSS crowns is identical, in the same order;
- NONE and GROWTH truth rows equal v4 except the recomputed `n_returns` columns. Even those are unchanged for
  NONE/GROWTH; epoch1 counts equal v4.

**LOSS edit.**
- For each LOSS crown, every return above a cut height is deleted. The cut is chosen on the same u-scaled
  full-density heights the v4 truth uses, so that the remaining P95 is as close as possible to (1 − target) × P95
  before. The cut lies between distinct heights, and ties go to deleting less.
- If the target is below the 1.3 m floor, every return ≥ 1.3 m is deleted: P95 undefined, −100 %. This is the
  v2/v3 convention.
- epoch2 = the v2 epoch2 point draw, with LOSS-crown points back at their unedited height and minus the deleted points.
- 242,899 full-density points were deleted: 127,675 from DENSITY epoch2 and 128,301 from DENSITY_LINE epoch2.

**Noise.** Every epoch2 point that v4 kept keeps its exact v4 noise value. LOSS-crown points that are now above 0.5 m
but were not in v4 (8,946 and 9,005 points) get noise from new seeds 662941 and 662942 (`logs/build_v4T/seeds.csv`).

**Truth** is the realised full-density P95 change, recomputed (`key_v4T/truth.csv`; per crown in
`key_v4T/loss_edits.csv`).

**Targets not reached (decision rule: kept, realised change recorded).** 54 of 293 LOSS crowns miss their target by
more than 1 percentage point:

| target | missed | of | realised change: mean / min / max |
|---|---|---|---|
| −20 % | 1 | 98 | −20.0 / −20.9 / −18.8 % |
| −40 % | 10 | 98 | −44.0 / −100 / −14.7 % |
| −60 % | 43 | 97 | −74.9 / −100 / −25.7 % |

- 44 of the 54 are crowns whose target lies below the 1.3 m floor (−100 %). v4 had 32 LOSS crowns below the floor.
- The other 10 have too few returns ≥ 1.3 m for a fine cut.
- For comparison, v4 had 108 LOSS crowns more than 1 pp from target.

**Vanished crowns** (≥ 1 epoch1 return ≥ 1.3 m, none in epoch2), which trigger the B2+ rule: 24 on DENSITY and 25 on
DENSITY_LINE, against 35 and 32 in v4. Despite the extra below-floor crowns, there are fewer of these in the thinned
epochs, so B2+'s rule is not what gives it the advantage here.

## Files

- `results/robustness_v4T_table.csv`: long format with method, variant, test, subset, metric, group, class, hits,
  n and value. It covers fold scores, means, recalls, change-bin, area and returns breakdowns, and the confusion
  matrices.
- `results/robustness_v4T_predictions.csv`: per crown, with method, variant, test, subset, treeID, dev_fold,
  true_class, true_change_pct and pred.
- Code: `scripts/build_v4T.py`, `harness/loader_v4T.py`, `harness/check_v4T.py`, `harness/robustness_v4T.py`.
- Logs: `logs/block4b/build_v4T_run1.log`, `check_v4T.log`, `robustness_v4T_run1.log`, `robustness_summary.json`,
  `robustness_tables.txt`.
