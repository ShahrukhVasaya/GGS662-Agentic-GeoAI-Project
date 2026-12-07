# The locked test: evidence and the one-time guard

The locked window was scored once, by `final/run_locked_once_v2.py`:

- started 2026-12-03 19:24:04 -0500 (`final/LOCKED_STARTED.txt`);
- finished 2026-12-03 19:31:50 -0500 (`final/LOCKED_DONE.txt`).

Text of the done marker, `final/LOCKED_DONE.txt`, verbatim:

```
LOCKED scored once by final/run_locked_once_v2.py; finished 2026-12-03 19:31:50 -0500
```

## Files here

- `locked_v4_summary.json`: the summary the run wrote (`results/locked_v4_summary.json` in the project). It holds
  the start and finish times, the window names, the package versions, the result of every guard check and the scores
  of all methods. One value was changed for publication: the Python executable path now begins with `<USER_HOME>`
  instead of the user's home folder (07_Repo/STAGING_REPORT.md). Its SHA-256 therefore differs from the original
  (`1f44edd93b30b8dd9ac94142a30a2077645db7278770811176b9a951b62d41f4` here,
  `2bf17663cf6ce609b832c6a879333834018704583ce1a3839065668f4435b254` for the original).
- The per-crown predictions of the locked run are not published (`data/README.md`).
- The locked scores are in `results/paper_pack/T3_locked_scores.csv` and `T6_confusion_locked.csv`, and the
  intervals in `T5_differences_intervals.csv`.

## How the guard works

`final/run_locked_once_v2.py` (frozen; listed in `final/FREEZE_HARNESS.md`) runs five checks before it opens any
locked file, in this order (from its docstring):

1. `final/HUMAN_GO.txt` must exist, else it refuses. Only a person creates this file.
2. `final/LOCKED_DONE.txt` must not exist, else it refuses (already run, by either version of the script).
3. `final/LOCKED_STARTED.txt` must not exist, else it refuses (an earlier attempt did not finish).
4. None of the three output files may exist (`results/locked_v4_table.csv`, `locked_v4_predictions.csv`,
   `locked_v4_summary.json`).
5. Hashes: every file in `final/FREEZE.md` and `final/FREEZE_HARNESS.md` must match its SHA-256; `harness/method.py`
   and `harness/baselines.py` must be byte-identical to the frozen import copies; after the methods are loaded, every
   module loaded from inside the project must be a listed file with a matching hash.

Only then is `LOCKED_STARTED.txt` written. The locked loaders in `harness/locked_lib_v2.py` repeat checks 1, 2 and 5
inside every low-level loader. All scores are computed in memory with nothing printed, the three outputs are written
with exclusive create, then `LOCKED_DONE.txt`, and only then are the scores printed. All five checks passed on
3 Dec 2026; the `checks` entry of `locked_v4_summary.json` records the hashes and loaded modules.

## Why it cannot run again from this repository

In this repository the guard refuses at check 1 (no `final/HUMAN_GO.txt`) and would refuse at check 2
(`final/LOCKED_DONE.txt` is present). The locked data are not included.
`reproduce/` has no step for the locked test, and `reproduce/01_verify_freeze.py` checks that the guard is in this
finished state. Do not create `HUMAN_GO.txt`.
