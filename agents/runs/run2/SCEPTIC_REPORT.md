HOLDS WITH CONCERNS: the 0.9523 score reproduces exactly and survives every leakage and rescaling test, but about 38 % of the gain over B2 comes from the vanished-crown rule, not from the KDE-mode measurement.

# Sceptic report: idea 04 (KDE mode of pooled neighbour log ratios)

Script: `sceptic\checks.py` (run with `run_py.bat -B sceptic\checks.py`). Raw numbers: `sceptic\results.json`.
No method file, scorer.py or data file was changed.

## (a) Predict reads only the pair data: OK

- `idea_04.py` and `common.py` contain no file reads (`open`, `read_csv`, `np.load`, `dev_truth`).
- I fitted the method on folds 2-4, cleared the helper cache and ran `predict` with `open`, `pd.read_csv` and `np.load`
  replaced by functions that raise. It ran with 0 file accesses.
- Its predictions matched the normal run on 1951 of 1951 crowns. They also matched after I shuffled the row order of the
  crown table.
- The only state is the module cache `common._CACHE`. It is keyed by `id(pair)` and holds label-free per-crown
  measurements.

## (b) Nothing fitted outside the CV folds: OK

- (K, bw, L, G) are tuned inside `fit` on the training rows only. Per fold:
  - folds 1, 2 and 4: K = 10, bw = 0.05, L = -16 %, G = +2.5 / +3.0 / +2.5 %;
  - fold 3: K = 5, bw = 0.05, L = -9 %, G = +3 %.
- Shuffling the test-fold labels (fold 3) left the fitted parameters unchanged.
- The KDE measurement is computed on all crowns, but it uses no labels.
- Fixing each of the 4 (K, bw) settings instead of tuning it gives 0.9388 / 0.9543 / 0.9415 / 0.9539, so the inner
  selection adds nothing.
- Residual caveat, outside the code:
  - the estimator form (pooled mode, the 4-setting grid) was chosen in `work\est_compare4.py` using AUCs on all
    DENSITY labels;
  - idea 04 is the best of 8 ideas scored on the same CV.

  This is a mild design-level selection effect. The KDE-mode gain over idea 02 (+0.019) is larger than the
  per-setting spread, so it does not explain the gain.

## (c) Rerun with scorer.py, DENSITY, 4-fold CV by dev_fold: OK

| | primary | folds 1-4 |
|---|---|---|
| idea 04 | **0.9523** | 0.9549 / 0.9693 / 0.9279 / 0.9569 |
| B2 | 0.8506 | 0.8633 / 0.8552 / 0.8542 / 0.8298 |

- idea 04 recall: NONE 0.932, LOSS 0.980, GROWTH 0.952.
- This is identical to BEST.md.

## (d) Common-scale test (one U(0.7, 1.4) factor per crown, on both epochs, seed 662): OK

Setup:
- Points with crown_id 0 were left unscaled.
- hag was re-rounded to 0.01 m.

Results:

| measure | value |
|---|---|
| Out-of-fold predictions that change (full CV refit) | **4.7 % (91 / 1951)** |
| Predictions that change with one fixed fitted model (fold-1 parameters) | 2.8 % |
| New primary score | **0.9511** (folds 0.9608 / 0.9658 / 0.9292 / 0.9487); was 0.9523, change -0.0011 |
| New recall | NONE 0.927, LOSS 0.976, GROWTH 0.956 |
| B2 under the same scaling | 0.8328 (was 0.8506) |

- The method uses log ratios, so a shared scale cancels in principle.
- The flips come from three edge effects:
  - epoch2 neighbours that fall in a different crown, or outside any crown, carry a different factor;
  - points cross the 1.3 m cut;
  - one KDE mode can jump between peaks.
- Size of the change in the measured percent: median |shift| 0.20 points, 95th percentile 2.5 points, maximum 91 points.
- The score does not depend on absolute height.

## (e) DENSITY_LINE covered crowns: OK

| | primary | folds 1-4 |
|---|---|---|
| idea 04 | **0.9353** | 0.9205 / 0.8989 / 0.9518 / 0.9698 |
| B2 | 0.8192 | |

- Coverage is 0.9867 (1925 / 1951 crowns).
- This matches BEST.md.
- Fold 2 (0.899) is noticeably weaker than on DENSITY.

## (f) Gain over B2 by epoch1 returns bin: CONCERN

Pooled out-of-fold primary: 0.9561 against 0.8504, a gain of **+0.1057**. The fold-mean gain is +0.1016. The pooled
gain splits exactly by bin as follows:

| epoch1 returns | crowns | gain | from NONE | from LOSS | from GROWTH | share of gain |
|---|---|---|---|---|---|---|
| <10 | 239 | +0.0159 | +0.0068 | +0.0114 | -0.0023 | 15 % |
| 10-19 | 212 | +0.0091 | +0.0034 | +0.0034 | +0.0023 | 9 % |
| 20-49 | 521 | +0.0356 | +0.0083 | +0.0137 | +0.0137 | 34 % |
| 50-99 | 515 | +0.0195 | +0.0059 | +0.0080 | +0.0057 | 18 % |
| >=100 | 464 | +0.0255 | +0.0005 | +0.0034 | +0.0216 | 24 % |

- The gain is spread across all bins and is not driven by one subgroup.
- In the <10 bin, GROWTH is slightly worse than B2 (-0.0023).
- The concern is attribution. **+0.0398 of the +0.1057 (38 %) comes from the vanished-crown rule.** That rule calls
  LOSS when a crown has epoch1 returns but no epoch2 return of at least 1.3 m. Idea 01, which is B2 plus only this rule,
  already scored 0.8899.
- The KDE-mode measurement itself adds about +0.06 over that. The gain is real, but BEST.md's "why it works" credits it
  mainly to the mode estimator, and that overstates the estimator's share.
