# Best method

**Idea 04: KDE mode of pooled neighbour log ratios** (`methods\idea_04.py`, helpers in `methods\common.py`).

## Scores

- DENSITY primary score (4-fold CV by dev_fold, scorer.cross_validate): **0.9523**.
  - Folds: 0.9549 / 0.9693 / 0.9279 / 0.9569.
  - Recall: NONE 0.932, LOSS 0.980, GROWTH 0.952. NONE called changed: 6.8 %.
- B2 for comparison: 0.8506.
- DENSITY_LINE covered crowns: 0.9353, against 0.8192 for B2.

## How it works

For every epoch1 first return of at least 1.3 m:

1. Take its K nearest epoch2 first returns in (x, y).
2. Pool the log ratios log(h2 / h1) for the whole crown.
3. The crown's change is exp(mode of the kernel density) - 1.

Two settings are tuned inside each training fold:

- (K, bandwidth), from {5, 10} x {0.02, 0.05};
- the LOSS / GROWTH thresholds, from the B2 grid.

A crown that has epoch1 returns but no epoch2 return of at least 1.3 m is called LOSS.

## Why it works

Comparing each sparse epoch1 return with the dense epoch2 returns at the same spot removes most of the noise that
comes from *which* parts of the crown the few epoch1 returns happened to hit; that noise is what limits a P95
comparison. Correct matches stack up at the true height ratio while mismatched canopy layers scatter, so the mode of
the pooled ratios tracks the scaling far more tightly than a median or a percentile. The NONE spread drops from about
4.2 % (P95 IQR) to about 1.5 %. The vanished-crown rule adds the -100 % losses that B2 cannot measure.

## Where it still fails

- **Sparse crowns.** Crowns with <10 epoch1 returns score a mean recall of 0.769: 34 % of their NONE crowns are
  called changed, LOSS recall is 0.878 and GROWTH 0.767. Crowns with 10-19 returns score 0.932. From 20 returns on,
  every bin scores >= 0.979.
- **Small crowns.** Crowns under 10 m2 score 0.918; crowns of 20 m2 or more score 1.000.
- **Small growth.** GROWTH below 7.5 % (+5 % crowns) has recall 0.908, the weakest change bin.
- **Dense NONE crowns.** Some NONE crowns with 20-90 returns read +2 to +5 %, just over the GROWTH threshold (about
  +2.5 to +3 %).
- **No epoch1 returns.** These crowns cannot be measured and default to NONE.
- **Fold 3** is the weakest fold (0.928).

## Closest alternative

Idea 07 adds a likelihood-ratio evidence gate and scored 0.9583. It was better in 3/4 folds but missed the +0.01
KEEP margin. Its weak spot is fold 4.
