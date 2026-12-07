# Block 5 statistics (S1-S3)

Written 2026-12-03 19:44:35 -0500 by logs/block5/stats.py (started 2026-12-03 19:44:34 -0500). From saved prediction files only;
nothing was fitted or scored. Seed 20261203, 2000 resamples.

## S2. 95 % intervals for the differences (paired spatial block bootstrap)

Primary score = mean of the three class recalls, pooled over the crowns of the sample. Blocks: 50 m x 50 m cells of
the EPSG:32736 grid holding each crown's outline centroid; a resample draws as many blocks as the case has, with
replacement, and every method is scored on the same draw. Interval = 2.5 and 97.5 percentiles of the 2000 differences.

| case | comparison | method | B2+ | difference | 95 % interval | share of resamples <= 0 | crowns | blocks |
|---|---|---|---|---|---|---|---|---|
| LOCKED DENSITY all | PRIMARY - B2+ | 0.9392 | 0.8876 | +0.0516 | [+0.0316, +0.0696] | 0.0000 | 1594 | 33 |
| LOCKED DENSITY all | SECONDARY - B2+ | 0.9396 | 0.8876 | +0.0521 | [+0.0308, +0.0723] | 0.0000 | 1594 | 33 |
| LOCKED DENSITY_LINE covered | PRIMARY - B2+ | 0.9249 | 0.8888 | +0.0361 | [+0.0095, +0.0623] | 0.0040 | 853 | 19 |
| LOCKED DENSITY_LINE covered | SECONDARY - B2+ | 0.9428 | 0.8888 | +0.0539 | [+0.0317, +0.0756] | 0.0000 | 853 | 19 |
| v4T Test 1 DENSITY | PRIMARY - B2+ | 0.8203 | 0.8875 | -0.0672 | [-0.0934, -0.0443] | 1.0000 | 1951 | 27 |
| v4T Test 1 DENSITY | SECONDARY - B2+ | 0.9260 | 0.8875 | +0.0384 | [+0.0185, +0.0579] | 0.0000 | 1951 | 27 |

Notes:
- LOCKED: one fit on all DEV crowns, so the pooled score equals results/locked_v4_table.csv "primary".
- v4T Test 1: the headline score in ROBUSTNESS_REPORT.md is the mean of the 4 fold scores (PRIMARY 0.8173, B2+ 0.8887);
  the bootstrap uses the pooled score over all out-of-fold predictions, so the point estimate here differs slightly
  from the fold-mean difference (-0.0714).
- Resamples in which a class had no crown: 0 (recalls are then averaged over the
  classes present).
- Blocks are not independent of the sampling of crowns into dev folds; the interval reflects spatial resampling of
  crowns for fixed predictions, not refitting.

## S1. Confusion matrices (rows: true class; columns: predicted class)

Also in confusion_matrices.csv (long format).

**LOCKED DENSITY all, B2+** (n = 1594; recalls NONE 0.8719, LOSS 0.9833, GROWTH 0.8075; primary 0.8876)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 973 | 6 | 137 |
| LOSS | 4 | 235 | 0 |
| GROWTH | 46 | 0 | 193 |
**LOCKED DENSITY all, PRIMARY** (n = 1594; recalls NONE 0.8970, LOSS 0.9874, GROWTH 0.9331; primary 0.9392)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1001 | 27 | 88 |
| LOSS | 2 | 236 | 1 |
| GROWTH | 15 | 1 | 223 |
**LOCKED DENSITY all, SECONDARY** (n = 1594; recalls NONE 0.9695, LOSS 0.9791, GROWTH 0.8703; primary 0.9396)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1082 | 6 | 28 |
| LOSS | 5 | 234 | 0 |
| GROWTH | 30 | 1 | 208 |
**LOCKED DENSITY covered, B2+** (n = 1583; recalls NONE 0.8707, LOSS 0.9874, GROWTH 0.8075; primary 0.8885)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 963 | 6 | 137 |
| LOSS | 3 | 235 | 0 |
| GROWTH | 46 | 0 | 193 |
**LOCKED DENSITY covered, PRIMARY** (n = 1583; recalls NONE 0.8960, LOSS 0.9916, GROWTH 0.9331; primary 0.9402)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 991 | 27 | 88 |
| LOSS | 1 | 236 | 1 |
| GROWTH | 15 | 1 | 223 |
**LOCKED DENSITY covered, SECONDARY** (n = 1583; recalls NONE 0.9693, LOSS 0.9832, GROWTH 0.8703; primary 0.9409)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1072 | 6 | 28 |
| LOSS | 4 | 234 | 0 |
| GROWTH | 30 | 1 | 208 |
**LOCKED DENSITY_LINE all, B2+** (n = 1594; recalls NONE 0.9346, LOSS 0.4812, GROWTH 0.4561; primary 0.6239)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1043 | 10 | 63 |
| LOSS | 123 | 115 | 1 |
| GROWTH | 129 | 1 | 109 |
**LOCKED DENSITY_LINE all, PRIMARY** (n = 1594; recalls NONE 0.9337, LOSS 0.4728, GROWTH 0.5272; primary 0.6446)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1042 | 18 | 56 |
| LOSS | 124 | 113 | 2 |
| GROWTH | 113 | 0 | 126 |
**LOCKED DENSITY_LINE all, SECONDARY** (n = 1594; recalls NONE 0.9534, LOSS 0.4812, GROWTH 0.5272; primary 0.6539)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1064 | 4 | 48 |
| LOSS | 123 | 115 | 1 |
| GROWTH | 111 | 2 | 126 |
**LOCKED DENSITY_LINE covered, B2+** (n = 853; recalls NONE 0.8785, LOSS 0.9746, GROWTH 0.8134; primary 0.8888)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 528 | 10 | 63 |
| LOSS | 2 | 115 | 1 |
| GROWTH | 24 | 1 | 109 |
**LOCKED DENSITY_LINE covered, PRIMARY** (n = 853; recalls NONE 0.8769, LOSS 0.9576, GROWTH 0.9403; primary 0.9249)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 527 | 18 | 56 |
| LOSS | 3 | 113 | 2 |
| GROWTH | 8 | 0 | 126 |
**LOCKED DENSITY_LINE covered, SECONDARY** (n = 853; recalls NONE 0.9135, LOSS 0.9746, GROWTH 0.9403; primary 0.9428)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 549 | 4 | 48 |
| LOSS | 2 | 115 | 1 |
| GROWTH | 6 | 2 | 126 |
**DEV DENSITY (v4, 4-fold CV), B2+** (n = 1951; recalls NONE 0.8571, LOSS 0.9795, GROWTH 0.8294; primary 0.8887)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1170 | 5 | 190 |
| LOSS | 4 | 287 | 2 |
| GROWTH | 50 | 0 | 243 |
**DEV DENSITY (v4, 4-fold CV), PRIMARY** (n = 1951; recalls NONE 0.9319, LOSS 0.9795, GROWTH 0.9522; primary 0.9545)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1272 | 16 | 77 |
| LOSS | 5 | 287 | 1 |
| GROWTH | 12 | 2 | 279 |
**DEV DENSITY (v4, 4-fold CV), SECONDARY** (n = 1951; recalls NONE 0.9656, LOSS 0.9761, GROWTH 0.9044; primary 0.9487)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1318 | 10 | 37 |
| LOSS | 7 | 286 | 0 |
| GROWTH | 28 | 0 | 265 |
**v4T Test 1 DENSITY, B2+** (n = 1951; recalls NONE 0.8571, LOSS 0.9761, GROWTH 0.8294; primary 0.8875)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1170 | 5 | 190 |
| LOSS | 4 | 286 | 3 |
| GROWTH | 50 | 0 | 243 |
**v4T Test 1 DENSITY, PRIMARY** (n = 1951; recalls NONE 0.9319, LOSS 0.5768, GROWTH 0.9522; primary 0.8203)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1272 | 16 | 77 |
| LOSS | 108 | 169 | 16 |
| GROWTH | 12 | 2 | 279 |
**v4T Test 1 DENSITY, SECONDARY** (n = 1951; recalls NONE 0.9656, LOSS 0.9078, GROWTH 0.9044; primary 0.9260)

| true \ predicted | NONE | LOSS | GROWTH |
|---|---|---|---|
| NONE | 1318 | 10 | 37 |
| LOSS | 26 | 266 | 1 |
| GROWTH | 28 | 0 | 265 |
