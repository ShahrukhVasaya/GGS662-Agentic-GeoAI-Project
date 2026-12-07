# Post hoc baselines: plan (Block 6)

Written: 2026-12-03 19:58:34 -0500, before any post hoc baseline was coded or scored.

- These baselines (B2F+ and B5+) were added on 3 Dec 2026, AFTER the LOCKED result was known
  (final/LOCKED_DONE.txt, 2026-12-03 19:31:50 -0500).
- They are scored on DEV only: 4-fold CV on DEV v4 (both variants) and v4T Test 1 (fit on v4, predict v4T).
  They are never scored on LOCKED.
- They are reported as exploratory. They change nothing: not the frozen methods, not the selection, not any LOCKED
  result, and not any conclusion drawn from the pre-registered comparisons.

Definitions (from the Block 6 brief):
- B2F+: as B2+, but crown height uses first returns only (return_number = 1), no thinning.
- B5+: first returns only; epoch2 first returns thinned at random to the window-wide epoch1 first-return density;
  10 thinned replicates with fixed seeds; crown height = median of the crown P95 over replicates that hold at least
  one return; then the same threshold search and the same vanished-crown rule as B2+.
