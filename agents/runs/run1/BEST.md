# Best method

**Idea 08: `methods/idea_08.py` (gradient-boosting classifier on scale-free change features, with decision weights
tuned for mean recall).**
Primary score on DENSITY (4-fold CV by dev_fold): **0.9402**, folds 0.9373 / 0.9555 / 0.9407 / 0.9273.
B2 scores 0.8506. Recall: NONE 0.950, LOSS 0.983, GROWTH 0.884. NONE crowns called changed: 5.0 %.

The gains came in these steps:

| idea | change | score |
|---|---|---|
| 01 | removed crowns become LOSS | 0.8899 |
| 02 | density-matched P95 | 0.9067 |
| 05 | adds the spatially paired change | 0.9293 |
| 08 | classifier with recall-tuned weights | 0.9402 |

## Why it works

Each crown's change is measured like-for-like. The epoch2 P95 is computed at epoch1's sampling density, and each
epoch1 return is compared with the dense epoch2 surface at the same xy, which removes both the sparse-sample bias and
most of the "which part of the crown was sampled" noise. Crowns with epoch1 canopy returns but no epoch2 returns are
called LOSS. A shallow classifier then combines these ratio-type estimates with noise indicators (n1, paired-point
count, bootstrap sd). Its class weights are tuned on inner out-of-fold probabilities, so the decision rule maximises
the mean of the three recalls rather than accuracy.

## Where it still fails

- **Sparse crowns.** With < 10 epoch1 returns, mean recall is 0.755 (NONE 0.800, GROWTH 0.567). With 10-19 returns it
  is 0.881. Every change estimator has ~5-8 % noise there, which is as large as the growth signal.
- **Small growth.** GROWTH < 7.5 % has recall 0.755. LOSS > -30 % has 0.959. All larger changes are >= 0.98.
- **Small crowns.** Crowns < 10 m2 have mean recall 0.887; every larger area class is >= 0.984.
- **Narrow margin.** The KEEP over idea 05 is only +0.0109, just over the +0.01 bar, though it holds in all 4 folds.
- **Not scored here.** DENSITY_LINE and the common-scale test were not run. The features are percent changes, ratios
  and counts, so a common per-crown height scale should change predictions only through returns crossing the
  1.3 m cut-off.
