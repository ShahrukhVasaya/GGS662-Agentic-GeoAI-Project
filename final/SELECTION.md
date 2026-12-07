# Selection: rule applied; primary and secondary chosen by Amendment 1

- **Applied:** 2026-11-30 14:39:10 -0500.
- **Rule written:** 2026-11-30 14:38:32 -0500 (SELECTION_RULE.md).
- **Rewritten:** 2026-11-30, minutes after it was first written. That first write was a shell heredoc that ran the file paths as commands and left blanks where they should be; see "Deviation" at the end. The content and the application time are unchanged.

**Outcome of the original rule (14:39:10): it cannot separate two candidates, run 2 idea_04 and run 3 idea_08.** The human then added Amendment 1; see "Amendment 1: applied" at the end.
- Per the Block 4a decision rule I stopped and report both.
- At 14:39:10 no method was frozen.

## Candidates (the winners named in each archived BEST.md)

| run | method | sceptic verdict | DEV fold-mean | common-scale score (sceptic) | move | eligible |
|---|---|---|---|---|---|---|
| 1 | idea_08: gradient-boosting classifier with recall-tuned weights | HOLDS WITH CONCERNS | 0.9402 | 0.9312 (main test, seed 12345) | -0.0090 | **no**: moved by more than 0.005 |
| 2 | idea_04: KDE mode of pooled neighbour log ratios | HOLDS WITH CONCERNS | 0.9523 | 0.9511 (seed 662) | -0.0011 | yes |
| 3 | idea_08: spatially local maximum-likelihood scaling | HOLDS WITH CONCERNS | 0.9483 | 0.9492 (main test, seed 20261130) | +0.0009 | yes |

### Where the numbers come from

**DEV fold-means.** From BEST.md, matching the sceptics' reruns with the scorer:
- run 1: 0.940193 (`runs/run1/sceptic/results.json`, c/mean);
- run 2: 0.952251 (`runs/run2/sceptic/results.json`, c/mean);
- run 3: 0.9483 (`runs/run3/SCEPTIC_REPORT.md` (c)).

**Common-scale scores.** From the sceptics' own result files:
- run 1: `runs/run1/sceptic/results.json`, d/seed12345_roundTrue/mean = 0.931188;
- run 2: `runs/run2/sceptic/results.json`, d/new_mean = 0.951116;
- run 3: `runs/run3/sceptic/out/d_20261130_plain.json`, idea_08/scaled = 0.949182.

**Other common-scale tests.**
- Run 1's other tests also moved by more than 0.005: 0.930653 without rounding (results.json), and 0.9307 with seed 777 (report).
- Run 3's other tests moved by at most 0.0013: 0.949638 with the 0.5 m floor re-applied, and 0.947904 with seed 99 (`runs/run3/sceptic/out/`).

**Not re-scored here.** These are the archived figures; the re-score in Block 4a step 4 was not reached.

## Applying the rule

1. **Eligible:** run 2 and run 3. Run 1 is excluded because its common-scale test moved the score by 0.0090.
2. **Highest DEV fold-mean among the eligible:** run 2 at 0.9523, then run 3 at 0.9483. The difference is 0.0040, within 0.01, so the tie-break applies.
3. **Tie-break: "the one with no fitted model (fewest fitted parameters)":**
   - **Run 2 idea_04** has no fitted model. fit() sets 4 values per fold (`runs/run2/methods/idea_04.py` line 27):
     - K, from {5, 10};
     - the bandwidth, from {0.02, 0.05};
     - the LOSS threshold L, on the B2 grid;
     - the GROWTH threshold G, on the B2 grid.
   - **Run 3 idea_08** has no fitted model. fit(), inherited from its idea_04, sets 4 values per fold (`runs/run3/methods/idea_04.py` lines 63-64):
     - g0 and kg (GROWTH), each on a grid;
     - l0 and kl (LOSS), each on a grid.
     - The grids are G0 0-15 in steps of 0.5 and K 0-3 in steps of 0.1 (`runs/run3/methods/idea_03.py`).
     - Its other constants (radius 0.75 m, K_NB 48, bandwidth 0.06, mixture weights) are fixed in the file, not fitted.
   - **Result:** neither has a fitted model, and each has 4 fitted parameters. The tie-break does not separate them.

## Decision needed (answered by Amendment 1, below)

Choose run 2 idea_04 (0.9523) or run 3 idea_08 (0.9483), or give a further tie-break.

Not done yet:
- the freeze, steps 3 to 8;
- the auditor step.

## Deviation

**What happened.** The first write of this file used an unquoted shell heredoc. The backtick-quoted paths in it were executed as commands, so bash tried to run as shell scripts:
- `runs/run1/sceptic/results.json`
- `runs/run2/sceptic/results.json`
- `runs/run3/sceptic/out/d_20261130_plain.json`
- `runs/run2/methods/idea_04.py`
- `runs/run3/methods/idea_04.py`

**What was affected.** Every line failed as "command not found" or a syntax error.

**Checks afterwards.**
- All 5 files keep their original modification times (12:34 to 13:35) and sizes.
- All 5 are byte-identical to their copies in the 06_Lab_runN folders.
- No file anywhere under 05_PlanA is newer than SELECTION_RULE.md except this file.

## Amendment 1: applied

- **Recorded before the constant count, at 2026-11-30 15:49:16 -0500:** the human (in the tie-break decision message) expected the PRIMARY to be run 2 idea_04. No constant had been counted when this line was written.
- **Count made:** 2026-11-30 15:51:46 -0500, after the line above.

### How constants were counted

A constant is a number written in the code that fit() or predict() actually runs and that can change a prediction.
The candidate's import chain was followed by hand (listed in `harness/count_constants.py`). Shared code counts for both.

Not counted, for both candidates alike:
- unit conversions (x100 for percent, exp(d) - 1, the /3 of the mean of three recalls);
- tie-break tolerances (1e-12) and numeric guards (1e-9 clip, max(n, 1));
- array indexing (0, 1, -1) and the fixed form of a Gaussian kernel (-0.5, 2*pi).

A grid counts its start, stop and step. A listed candidate set counts each distinct value.

As a check that does not depend on this judgement, every int or float literal on the same code path was also counted
mechanically: `harness/count_constants.py`, output in `final/constant_count.json`.

### Run 2 idea_04: 4 fitted + 19 fixed = 23 constants

Fitted per fold (4): K; bandwidth bw; LOSS threshold L; GROWTH threshold G.

Fixed (19):
1-2. K candidates 5, 10 (`idea_04.py` SETTINGS)
3-4. bandwidth candidates 0.02, 0.05 (SETTINGS)
5-7. LOSS_GRID start -90, stop 0, step 1 (`common.py` L52)
8-10. GROWTH_GRID start 0.5, stop 50, step 0.5 (`common.py` L53)
11. minimum return height 1.3 m (`common.py` crown_counts, pooled_neighbor_ratios; method.py MIN_POINT_HAG)
12. first-return filter, return_number == 1 (`common.py` L119, L122)
13-15. MODE_GRID start -1.6, stop 0.8, step 0.002 (`common.py` L101)
16. KDE subsample cap 3000 (`common.py` kde_mode)
17. subsample random seed 0 (`common.py` kde_mode)
18-19. vanished-crown rule: epoch1 count >= 1 and epoch2 count == 0 (`idea_04.py` L35)

### Run 3 idea_08: 4 fitted + 32 fixed = 36 constants

Fitted per fold (4): g0, kg (GROWTH); l0, kl (LOSS).

Fixed (32):
1-3. G0 grid start 0, stop 15, step 0.5 (`idea_03.py` L17)
4-6. K grid start 0, stop 3, step 0.1 (`idea_03.py` L18)
7-9. DGRID start -1.6, stop 0.6, step 0.005 (`idea_08.py` L19)
10. density bin width STEP 0.005 (L20)
11. uniform mixture weight EPS 0.02 (L21)
12-13. mixture weights W_LOC 0.75, W_CROWN 0.23 (L22)
14-16. R_NB 0.75 m, K_NB 48, BW_LOC 0.06 (L23)
17. minimum local neighbours 3 (L65)
18-23. crown-wide bandwidth rule: floor 0.02, factor 0.9, exponent -0.2, IQR divisor 1.34, quartiles 25 and 75 (L39-40)
24. kernel truncation at 4 bandwidths (L41)
25-27. log-height range: floor 0.5 m, margin 0.2 below, margin 0.2 above (L51)
28. epoch1 minimum height 1.3 m, also the truncation cut (method.py MIN_POINT_HAG; L54, L90)
29. epoch2 point minimum 0.0 m (L91)
30. posterior median, quantile 0.5 (L80)
31-32. vanished-crown rule: n1 > 0 and n2 == 0 (`idea_04.py` L76)

### Mechanical check (every numeric literal on the executed path)

- Run 2 idea_04: **44**.
- Run 3 idea_08: **75**.

The order is the same as the hand count. No reasonable choice of what to exclude closes a gap of 13 constants:
run 3's mixture model, local-neighbour search and bandwidth rule alone carry more than 13 fixed values.

### Result

| | fitted | fixed | total | numeric literals |
|---|---|---|---|---|
| run 2 idea_04 | 4 | 19 | **23** | 44 |
| run 3 idea_08 | 4 | 32 | **36** | 75 |

- **PRIMARY: run 2 idea_04** (KDE mode of pooled neighbour log ratios), fewest constants in total.
  The second tie-break (higher DEV fold-mean) is not needed; run 2 is also higher on it (0.9523 against 0.9483).
- **SECONDARY: run 3 idea_08** (spatially local maximum-likelihood scaling). It is scored on LOCKED and reported
  beside the primary. It cannot replace the primary, whatever the LOCKED result.
- The outcome matches what the human expected before the count.
- Run 1 idea_08 stays ineligible (common-scale move -0.0090).

Next: both are frozen (FREEZE.md).
