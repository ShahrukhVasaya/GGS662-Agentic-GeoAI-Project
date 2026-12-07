# Research task

## The question

Which way of measuring crown-height change between a sparse survey (epoch1) and a dense survey (epoch2) gives the
highest primary score? Every crown has one of three classes: NONE, LOSS, GROWTH. README.md describes the data, the
method interface and the scorer.

## Baselines (version 4 DEV data, primary score = mean of the three per-class recalls, 4-fold CV by dev_fold)

| method | what it does | DENSITY mean | DENSITY folds 1-4 | recall NONE / LOSS / GROWTH (DENSITY) | DENSITY_LINE covered crowns |
|---|---|---|---|---|---|
| B0 | always NONE | 0.3333 | 0.3333 / 0.3333 / 0.3333 / 0.3333 | 1.000 / 0.000 / 0.000 | 0.3333 |
| B1 | P95 change, fixed thresholds -40 % / +10 % | 0.6142 | 0.6205 / 0.6016 / 0.5696 / 0.6650 | 0.936 / 0.328 / 0.597 | 0.6084 |
| B2 | P95 change, thresholds tuned on the training folds | 0.8506 | 0.8633 / 0.8552 / 0.8542 / 0.8298 | 0.857 / 0.860 / 0.829 | 0.8192 |
| B3 | classifier on epoch2 alone | 0.5157 | 0.4911 / 0.5191 / 0.5109 / 0.5418 | 0.914 / 0.519 / 0.119 | 0.5185 |
| B4 | classifier on epoch1 alone | 0.3315 | 0.3220 / 0.3166 / 0.3485 / 0.3388 | 0.873 / 0.068 / 0.048 | 0.3393 |

B2 is the method to beat. The code for all five is in baselines.py.

## How to work

Work as a scientist. For each idea, write these sections in notebook.md, in this order:

1. OBSERVE: what in the data or in earlier results prompts the idea.
2. HYPOTHESIS: why it should help.
3. PREDICTION: the primary score you expect, as a number, written before you test.
4. DESIGN: what you will build and how you will test it.
5. RESULT: primary score, the 4 fold values, per-class recall, and the share of NONE crowns called changed.
6. DECISION: KEEP or DROP.
7. NEXT: what this result tells you to try next.

- Do exactly 8 ideas.
- Put one method file per idea in methods\idea_NN.py (idea_01.py to idea_08.py), using the interface in method.py.
- Score only with scorer.py and its cross-validation (scorer.cross_validate), on the DENSITY variant.
- KEEP rule: an idea is kept only if its mean primary score is at least 0.01 above the best kept method so far (B2,
  0.8506, at the start) AND it is better than that method in at least 3 of the 4 folds.
- After each idea, name which crowns it gets wrong: by epoch1 returns bin, by crown area class and by change size
  (scorer.py has the breakdown helpers). Let that drive the next idea.

## Rules

- Work only inside this folder.
- Run Python only through run_py.bat in this folder. Always write your code to a script file and run it as
  `run_py.bat -B your_script.py`. Never use `python -c` and never pass code on the command line.
- Use only the files in data\ and dev_truth.csv.
- A method's predict step must not read dev_truth.csv.
- No internet.
- Do not ask questions.
- Do not edit scorer.py or anything in data\.

## When you finish

Write two files:

- ideas.csv with the columns idea, short_name, predicted_score, actual_score, fold_scores, decision. One row per idea.
- BEST.md naming:
  - the best method (a kept idea, or B2 if none was kept) and its score;
  - why it works, in two sentences;
  - where it still fails.
