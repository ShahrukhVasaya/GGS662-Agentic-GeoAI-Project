# Robustness plan: different change generator (v4T)

Written: 2026-12-03 18:09:44 -0500 (Block 4b), before any v4T file was built or any score on v4T was computed.
The plan below is the human's text from the Block 4b goal, verbatim.

- Question: does the frozen PRIMARY keep its advantage over B2+ when LOSS is made by removing the top of the crown instead of scaling the whole crown?
- Data: a DEV-only pair set "v4T" in a new folder. Same window, crowns, edited crown set, classes, GROWTH edits, nuisance scale, 0.5 m floor and noise as v4. Only the LOSS edit differs: delete epoch2 returns above a per-crown cut height so the full-density crown P95 falls by the same targets (20, 40, 60 percent). Truth is the realised P95 change, recomputed.
- Test 1 (main): transfer. For each dev_fold, fit on the other three folds of v4, predict the held-out fold of v4T.
- Test 2 (secondary): refit. 4-fold CV entirely within v4T.
- Methods: B1, B2, B2+, B3, PRIMARY, SECONDARY. Both variants. Same primary score.
- Reading, fixed now: on DENSITY, Test 1, PRIMARY minus B2+ of +0.02 or more = advantage holds; below 0 = advantage does not hold; in between = inconclusive.
- The frozen methods, the selection and the LOCKED plan do not change whatever the result.

Decision rule carried from the brief: if v4T cannot reach the loss targets for some crowns, they are kept, the realised
change is recorded, and their number is reported.
