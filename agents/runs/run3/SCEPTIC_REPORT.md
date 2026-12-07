HOLDS WITH CONCERNS: idea_08 reproduces at 0.9483 with no leakage found and keeps its score under random common rescaling, but 40 % of its gain over B2 comes from the simple vanished-crown rule, not from the local likelihood.

# Sceptic report: idea_08 (spatially local maximum-likelihood scaling)

All numbers come from scripts in `sceptic\` (`common.py`, `check_abc.py`, `check_d.py`, `check_f.py`, `check_sens.py`),
run with `run_py.bat -B`. Raw outputs are in `sceptic\out\` and `sceptic\out_*.log`. No method file, `scorer.py` or
`data\` file was changed.

## (a) Predict reads only the pair data: OK

- Runtime test: I fitted on folds 2-4, cleared the method caches, and ran `predict` on a fresh copy of the pair with
  `open`, `pandas.read_csv` and `numpy.load` replaced by functions that raise an error. **0 blocked reads, 0 errors,
  0 of 1951 predictions differ** from the unguarded run.
- Static scan of idea_08 and its parents (idea_05/04/03/02) for `read_csv`, `dev_truth`, `open(`, `np.load`,
  `true_class`, `true_change`: the only hits are the `true_class` reads inside `fit()` (idea_02/03/04). There are none in
  `predict` or in the per-crown table. The table uses only `x, y, hag, crown_id` and the crown treeIDs.
- Side note (no effect on the score): the per-crown table is cached by `id(pair)`. If one pair object is freed and a new
  one gets the same id, the old table would be reused without warning. My scaled-pair tests clear the caches explicitly.

## (b) Nothing fitted outside the CV folds: OK

- Each fold fits 4 numbers on its training rows: (l0, kl) and (g0, kg). Fold values: LOSS (9.5,0.4) (8.0,0.4)
  (10.0,0.6) (8.5,0.1); GROWTH (3.0,0.6) (2.5,0.7) (2.5,0.7) (2.0,1.1).
- Leakage test: for each fold k, I randomly permuted the held-out fold's `true_class` and `true_change_pct` in the truth
  table and reran the full CV. **Held-out predictions that changed: 0 / 0 / 0 / 0.**
- The per-crown change table (n1, n2, pct, sd_pct) is computed from point data only, with no labels.
- Residual risk (not leakage): the design constants (0.75 m radius, 0.06 bandwidth, 0.75/0.23/0.02 weights) were picked
  by the author, who could see full-data CV scores from 8 ideas. I tested how much the score depends on them
  (`check_sens.py`): R_NB 0.5 / 1.0 gives 0.9499 / 0.9481; BW_LOC 0.04 / 0.09 gives 0.9430 / 0.9395; W_LOC 0.5 / 0.9
  gives 0.9527 / 0.9415. Every variant is between 0.940 and 0.953, so the default was not a lucky peak.

## (c) Rerun of the primary score (DENSITY, 4-fold CV by dev_fold): OK

- idea_08: **0.9483** (folds 0.9495 / 0.9674 / 0.9357 / 0.9408). Recall NONE 0.966, LOSS 0.976, GROWTH 0.904.
  This matches BEST.md exactly.
- B2 rerun: 0.8506 (0.8633 / 0.8552 / 0.8542 / 0.8298), also matching. Gain +0.0977, better in 4/4 folds.

## (d) Common-scale test (one factor U(0.7, 1.4) per crown, same factor on both epochs): OK

| run | share of predictions that change | new primary score (folds) | B2 share changed / new score |
|---|---|---|---|
| seed 20261130 | **3.6 % (71/1951)** | **0.9492** (0.9481 / 0.9703 / 0.9322 / 0.9461) | 3.6 % / 0.8494 |
| same seed, 0.5 m data floor re-applied | 3.5 % (69/1951) | 0.9496 | 3.6 % / 0.8494 |
| seed 99 | 3.3 % (64/1951) | 0.9479 | 4.6 % / 0.8333 |

- The score does not drop (0.9483 to 0.9479-0.9496), so it does not depend on absolute crown height.
- Predictions are not fully scale-invariant, because the fixed 1.3 m cut, the 0.5 m floor and the fixed d-grid bounds
  act on absolute heights. More changes happen for factors below 0.85 (4.3-6.9 % changed, against about 2-4 %
  elsewhere). The refitted thresholds also shift (kg falls from 0.6-1.1 to 0.1-0.3).
- Most changed crowns (50 of 71) are NONE crowns that flip to GROWTH. Recall is traded between classes, and the net
  effect on the score is zero. B2 is just as sensitive to rescaling.

## (e) DENSITY_LINE, covered crowns only: OK

- idea_08: **0.9321** (folds 0.9278 / 0.9314 / 0.9256 / 0.9435). Recall NONE 0.939, LOSS 0.979, GROWTH 0.880.
  B2: 0.8192 (0.7932 / 0.7915 / 0.8613 / 0.8307).
- Coverage is 0.9867 (1925 of 1951 crowns). On all crowns, uncovered included, idea_08 scores 0.9235.
- This matches BEST.md. The gain holds on the second variant, which was never used for tuning.

## (f) Gain over B2 by epoch1 returns bin: CONCERN

The pooled out-of-fold gain is +0.0999 (pooled primary score). It splits exactly over crowns, with each crown weighted by
1/(3·n_class):

| epoch1 returns bin | n | gain (points) | share of gain | of which vanished-crown rule | fixed / broken crowns | accuracy B2 to idea_08 |
|---|---|---|---|---|---|---|
| <10 | 239 | 0.0128 | 12.8 % | 0.0114 | 75 / 19 | 0.569 to 0.803 |
| 10-19 | 212 | 0.0074 | 7.4 % | 0.0034 | 28 / 5 | 0.816 to 0.925 |
| 20-49 | 521 | 0.0328 | 32.8 % | 0.0137 | 65 / 4 | 0.852 to 0.969 |
| 50-99 | 515 | 0.0216 | 21.7 % | 0.0080 | 41 / 0 | 0.917 to 0.996 |
| >=100 | 464 | 0.0253 | 25.3 % | 0.0034 | 24 / 1 | 0.948 to 0.998 |

- The gain is spread across all bins, so it does not depend on a single subgroup. Most of it (80 %) comes from crowns
  with 20 or more epoch1 returns.
- Concern: **0.0398 of the 0.0999 (40 %) comes from the vanished-crown rule** (n1 > 0 and n2 = 0 → LOSS). That rule is
  idea_01 bolted onto B2 and has nothing to do with local scaling. The local likelihood itself adds about +0.060.
- In the <10 bin, 89 % of the gain (0.0114 of 0.0128) comes from that rule. The local likelihood adds almost nothing
  there (+0.0014) and breaks 19 crowns that B2 got right.
- So "Why it works" in BEST.md gives the local likelihood too much credit. The fairer comparison is against idea_05
  (0.9109), which already includes the rule: the local likelihood is worth about +0.037, not +0.098.
- By class, the gain is LOSS +0.0387, NONE +0.0361, GROWTH +0.0250.
