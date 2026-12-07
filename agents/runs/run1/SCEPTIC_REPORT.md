HOLDS WITH CONCERNS: idea_08 rescores 0.9402 and stays well above B2 in every test, but a common height scale changes 4-6 % of its predictions and takes about 0.009 off the score.

# Sceptic report: methods/idea_08.py (BEST.md)

Scripts and raw numbers: `sceptic/sceptic_checks.py`, `sceptic/results.json`, `sceptic/run_log.txt`. All scores come from
`scorer.cross_validate` (4-fold CV by dev_fold). No method file, scorer.py or data file was changed.

## (a) Predict reads nothing but the pair data: OK

- Static: `idea_08.predict`, `idea_07.feats`, `idea_05.paired_change` and `idea_02.matched_stats` read only `pair[...]`.
  No method file calls `open`, `read_csv` or `np.load`.
- Dynamic: I fitted on folds 2-4 and then ran `predict` with `open`, `pd.read_csv` and `np.load` replaced by functions that
  raise an error. **0 file reads** were attempted, and the predictions were **identical (100 %)** to the run without the
  block.
- The feature caches are keyed by `id(pair)` and hold only quantities computed from the pair.

## (b) Nothing fitted outside the CV folds: OK (minor note)

- A spy subclass recorded the folds that `fit()` received: [2,3,4], [1,3,4], [1,2,4], [1,2,3]. The held-out fold was never
  seen.
- The class weights are tuned by an inner CV over the training folds only, and the model is then refit on the training
  folds.
- The features are unsupervised: bootstrap subsamples use a fixed seed and no labels.
- Note (not a fit, but a selection outside the folds): design choices were picked after looking at labels for all crowns.
  `work/paired_explore.py` chose the 0.15 m radius and the median aggregation, and the features and depth were chosen
  across 8 ideas on the same CV score. This adds a small optimistic bias, which matters most for the narrow +0.0109 margin
  over idea 05.

## (c) Rerun of the primary score (DENSITY): OK

- **0.9402** (0.94019), folds 0.9373 / 0.9555 / 0.9407 / 0.9273. This matches BEST.md exactly.
- Recall: NONE 0.950, LOSS 0.983, GROWTH 0.884.
- A second run gives the same score, so the result is deterministic.

## (d) Common-scale test: CONCERN

Method: one uniform factor in [0.7, 1.4] per crown, applied to `hag` of the returns in both epochs by `crown_id`. Returns
outside every crown (crown_id 0) keep factor 1. The scaled `hag` is re-rounded to 0.01 m. The share of changed predictions
compares pooled out-of-fold predictions with the unscaled run.

| run | share of predictions changed | new primary score | folds | B2 on the same scaled data |
|---|---|---|---|---|
| seed 12345, rounded (main) | **5.7 % (111 / 1951)** | **0.9312** | 0.9369 / 0.9551 / 0.9121 / 0.9206 | 0.8446 |
| seed 12345, not rounded | 4.8 % (93) | 0.9307 | 0.9422 / 0.9495 / 0.9211 / 0.9097 | 0.8436 |
| seed 777, rounded | 4.4 % (86) | 0.9307 | 0.9192 / 0.9465 / 0.9399 / 0.9171 | 0.8438 |

- BEST.md expected predictions to change only through returns crossing the 1.3 m cut. Instead, about 1 crown in 20 flips.
  The score falls by about 0.009, close to the whole +0.0109 margin by which idea 08 was kept over idea 05 (0.9293).
- B2 falls by only about 0.006 on the same data, so part of the drop comes from the cut-off itself.
- Some of the flips may come from the test setup rather than the method. Epoch2 neighbours at crown edges that fall
  outside every crown (crown_id 0) keep factor 1 in the paired-change feature.
- The gain over B2 still holds under scaling (+0.087).

## (e) DENSITY_LINE, covered crowns: OK

- Coverage: 0.987 (1925 of 1951 crowns).
- Primary score on covered crowns: **0.9033**, folds 0.8829 / 0.8705 / 0.9186 / 0.9413. On all crowns it is 0.8932.
- B2 on covered crowns scores 0.8192, so the gain holds (+0.084). The score is 0.037 below the DENSITY result, and the
  folds spread more (0.87-0.94).

## (f) Gain over B2 by epoch1 returns bin: OK (with a note)

Pooled out-of-fold primary: idea 08 0.9390, B2 0.8489, a gain of **+0.0902**. Each crown's contribution is
(hit_idea08 - hit_B2) / n_class / 3, summed per bin.

| epoch1 returns bin | n | gain (points) | share of gain | mean3 idea08 / B2 | gain by class NONE / LOSS / GROWTH |
|---|---|---|---|---|---|
| <10 | 239 | +0.0156 | 17.3 % | 0.755 / 0.665 | +0.012 / +0.013 / -0.009 |
| 10-19 | 212 | +0.0034 | 3.8 % | 0.881 / 0.846 | +0.003 / +0.003 / -0.003 |
| 20-49 | 521 | +0.0289 | 32.1 % | 0.955 / 0.848 | +0.011 / +0.014 / +0.005 |
| 50-99 | 515 | +0.0188 | 20.8 % | 0.980 / 0.902 | +0.005 / +0.008 / +0.006 |
| >=100 | 464 | +0.0234 | 26.0 % | 0.992 / 0.904 | -0.000 / +0.003 / +0.020 |

- The gain is spread across all bins and is not driven by one artefact bin.
- **44 % of the total gain (+0.0398) comes from the removal-rule crowns alone.** These are crowns with epoch1 returns but no
  epoch2 return >= 1.3 m, forced to LOSS. That is the simple idea 01 rule, not the classifier.
- In the sparse bins (<20 returns), idea 08 recalls GROWTH *worse* than B2.

## Extra check: are the epochs artificially aligned?

- Only 0.007 % of epoch1 returns have an exactly matching xy in epoch2, so there is no exact-pairing shortcut.
- 96 % of epoch1 returns have an epoch2 return within 0.15 m (median nearest distance 0.054 m), which is consistent with
  the ~10x density difference.
