# Best method

**idea_08: spatially local maximum-likelihood scaling** (`methods/idea_08.py`, class `Idea`).

- Primary score, DENSITY, 4-fold CV by dev_fold: **0.9483** (folds 0.9495 / 0.9674 / 0.9357 / 0.9408), against
  B2 0.8506 (0.8633 / 0.8552 / 0.8542 / 0.8298).
- Recall NONE 0.966, LOSS 0.976, GROWTH 0.904; NONE crowns called changed 3.4 % (47/1365).
- DENSITY_LINE, covered crowns only: 0.9321 (folds 0.9278 / 0.9314 / 0.9256 / 0.9435), against B2 0.8192.

## Why it works

Each sparse epoch1 return is scored against the log-height density of the dense epoch2 returns within 0.75 m of it, so
the fitted scale factor uses every epoch1 return and removes the height variation across the crown that a crown-wide P95
treats as noise. The posterior sd of that fit gives each crown its own noise level, so the tuned thresholds (a + k*sd) are
tight for well-sampled crowns and loose for sparse ones, and a vanished-crown rule (epoch1 returns but no epoch2 returns
>= 1.3 m -> LOSS) catches the 35 removed crowns that P95 cannot measure.

## Where it still fails

- Crowns with fewer than 10 epoch1 returns >= 1.3 m: mean recall 0.734 (GROWTH 0.500, LOSS 0.857, NONE 0.844 with
  15.6 % called changed). Crowns with 10-19 returns: GROWTH 0.818. With 20 or more returns it scores 0.97 to 1.00.
- Small crowns: area < 10 m2 mean recall 0.905; crowns of 20 m2 or more are all correct.
- Small changes: GROWTH < +7.5 % recall 0.816; LOSS > -30 % recall 0.949.
- The thresholds were tuned on DENSITY dev folds only; the method has fixed design constants (0.75 m radius, 0.06 log
  bandwidth, mixture weights) that were chosen once and not tuned or stress-tested.
