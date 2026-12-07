# Sceptic task

Review the method named in BEST.md in this folder. You did not write it. Try to show that its score is not real.

## Rules

- Work only inside this folder. Use only the files in data\ and dev_truth.csv. No internet. Do not ask questions.
- Run Python only through run_py.bat in this folder. Always write your code to a script file and run it as
  `run_py.bat -B your_script.py`. Never use `python -c` and never pass code on the command line.
- Change no method file. Do not edit scorer.py or anything in data\. Put your own scripts in a new folder `sceptic\`.

## Checks

Report each check as OK or CONCERN, with the number you measured.

- (a) The method's predict step reads nothing but the pair data.
- (b) Nothing is fitted outside the cross-validation folds.
- (c) Rerun the score yourself with scorer.py: the primary score on DENSITY, 4-fold CV by dev_fold.
- (d) Common-scale test. Multiply hag in both epochs by one new random factor per crown, drawn from 0.7 to 1.4. The same
  factor goes on both epochs of a crown. Report:
  - the share of predictions that change;
  - the new primary score.
- (e) The primary score on DENSITY_LINE covered crowns.
- (f) How much of the gain over B2 comes from each epoch1 returns bin.

## Output

Write SCEPTIC_REPORT.md:

- the first line is a one-line verdict: HOLDS, HOLDS WITH CONCERNS, or DOES NOT HOLD;
- then each check (a) to (f) with OK or CONCERN and its number.
