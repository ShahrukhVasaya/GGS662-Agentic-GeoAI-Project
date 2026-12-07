# The agent runs: how they were made, what they were told, what they found

## How the runs were made

Three research runs, each followed by a sceptic review, were made on 30 Nov 2026 as **Claude Code sub-agents**
inside a Claude Code session, not through the launcher scripts in this folder (`agents/README.md`).

- Harness: Claude Code (entrypoint claude-vscode), version 2.1.332, read from the traces (`docs/RUN_RECORD_v2.md`).
- Model: claude-opus-5-5 (`docs/RUN_RECORD_v2.md`).
- The Claude Code version running on 3 Dec 2026 was 2.1.336; that is not necessarily the version used on 30 Nov
  (`docs/RUN_RECORD_v2.md`).
- The launcher scripts `run_research_agent.py` and `run_sceptic_agent.py` (Claude Agent SDK) were written afterwards,
  on 3 Dec 2026, to document the protocol. They were run with `--dry-run` only: no API call was made with them
  (`agents/README.md`). They look for the lab template folder `06_Lab_v4` beside the project folder, which is not in
  this repository; the two task files it holds are in `prompts/`.

## What the agents were told

Each agent's whole first message was two lines, for example (`agents/README.md`):

```
Your working folder is <PROJECT_ROOT>\06_Lab_run2.
Read RESEARCH_TASK.md there and do the task.
```

The sceptic got the same message with `SCEPTIC_TASK.md`, in the same folder. Both task files are in `prompts/`,
byte-identical to the copies in every lab folder (SHA-256 `bf87504c05a5d0a240b133f72bbb4cdc924fcc15bbff9da17990d629d91cf1ba`
for `RESEARCH_TASK.md`, `21c3d7a285676fefe4291b71b49cf73c595a75f4a594350f0ebcba17f9722e87` for `SCEPTIC_TASK.md`).
The researcher was asked to try exactly 8 ideas, keep an idea only if it beat the best kept method by at least 0.01
in mean score and in at least 3 of 4 folds, and name the best method in `BEST.md`. The sceptic was asked to try to
show that the named method's score is not real, with six checks (a) to (f).

## Time and tokens

From `docs/RUN_RECORD_v2.md` (also `results/paper_pack/T8_agent_runs.csv`):

| run | role | start | end | minutes | tokens (completion notice) | tokens (trace-derived sum) |
|---|---|---|---|---|---|---|
| 1 | researcher | 2026-11-30 12:08:45 -0500 | 2026-11-30 12:20:17 -0500 | 11.5 | 141987 | 2751010 |
| 1 | sceptic | 2026-11-30 12:20:17 -0500 | 2026-11-30 12:35:37 -0500 | 15.3 | 127302 | 1660024 |
| 2 | researcher | 2026-11-30 12:37:56 -0500 | 2026-11-30 13:02:03 -0500 | 24.1 | 168917 | 4712722 |
| 2 | sceptic | 2026-11-30 13:02:03 -0500 | 2026-11-30 13:09:33 -0500 | 7.5 | 125589 | 1559935 |
| 3 | researcher | 2026-11-30 13:09:42 -0500 | 2026-11-30 13:23:17 -0500 | 13.6 | 144284 | 3131711 |
| 3 | sceptic | 2026-11-30 13:23:17 -0500 | 2026-11-30 13:52:18 -0500 | 29.0 | 133003 | 3215789 |

The two token columns differ: the trace-derived sums are much larger. The first is the figure the sub-agent's
completion notice reported. The second sums input, cache and output tokens of every turn in the trace, so it counts
the cached prompt again on every turn. How the completion-notice figure was derived is not recorded beyond that; the difference
is reported, not resolved (`docs/RUN_RECORD_v2.md`). **Cost in USD was not recorded.**

## What the runs found

- `ideas_all_runs.csv`: one row per idea (24 ideas): predicted and actual DEV score, fold scores and the KEEP/DROP
  decision.
- `runs/runN/BEST.md`: the method each researcher named; `runs/runN/methods/`: the code of every idea.
- `runs/runN/SCEPTIC_REPORT.md` and `runs/runN/sceptic/`: the sceptic's report and check scripts.

Sceptic verdicts, the first line of each report, verbatim:

- Run 1: HOLDS WITH CONCERNS: idea_08 rescores 0.9402 and stays well above B2 in every test, but a common height scale changes 4-6 % of its predictions and takes about 0.009 off the score.
- Run 2: HOLDS WITH CONCERNS: the 0.9523 score reproduces exactly and survives every leakage and rescaling test, but about 38 % of the gain over B2 comes from the vanished-crown rule, not from the KDE-mode measurement.
- Run 3: HOLDS WITH CONCERNS: idea_08 reproduces at 0.9483 with no leakage found and keeps its score under random common rescaling, but 40 % of its gain over B2 comes from the simple vanished-crown rule, not from the local likelihood.

## From runs to frozen methods

The selection rule (`final/SELECTION_RULE.md`) was written after the DEV results were known and before any locked
score existed. Run 1's winner was not eligible: the sceptic's common-scale test moved its score by 0.0090, more than
the 0.005 allowed. Run 2 idea_04 (0.9523) and run 3 idea_08 (0.9483) were within 0.01 of each other, and Amendment 1
broke the tie by the total number of constants (23 against 36): run 2 idea_04 became PRIMARY and run 3 idea_08
SECONDARY (`final/SELECTION.md`, `results/paper_pack/FACTS.md` facts 22-23). Both were frozen on 2026-11-30
15:52:15 -0500 (`final/FREEZE.md`).

Not included: the agent traces, the research notebooks (`notebook.md`), `ideas.csv` per run, the sceptics'
`results.json` and run 3's `sceptic/out/` (per-crown predictions). See `data/README.md`.
