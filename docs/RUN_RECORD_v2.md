# Run record, version 2: the three research runs and their sceptics

Written 2026-12-03 20:02:05 -0500 by logs/block6/run_record_v2.py. It completes
results/figs_final/RUN_RECORD.md, which is unchanged. "not recorded" = no source holds the value.

| run | role | harness | harness version (from the trace) | model | start | end | minutes | tokens (completion notice) | tokens (trace-derived sum) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | researcher | Claude Code (entrypoint claude-vscode) | 2.1.332 | claude-opus-5-5 | 2026-11-30 12:08:45 -0500 | 2026-11-30 12:20:17 -0500 | 11.5 | 141987 | 2751010 |
| 1 | sceptic | Claude Code (entrypoint claude-vscode) | 2.1.332 | claude-opus-5-5 | 2026-11-30 12:20:17 -0500 | 2026-11-30 12:35:37 -0500 | 15.3 | 127302 | 1660024 |
| 2 | researcher | Claude Code (entrypoint claude-vscode) | 2.1.332 | claude-opus-5-5 | 2026-11-30 12:37:56 -0500 | 2026-11-30 13:02:03 -0500 | 24.1 | 168917 | 4712722 |
| 2 | sceptic | Claude Code (entrypoint claude-vscode) | 2.1.332 | claude-opus-5-5 | 2026-11-30 13:02:03 -0500 | 2026-11-30 13:09:33 -0500 | 7.5 | 125589 | 1559935 |
| 3 | researcher | Claude Code (entrypoint claude-vscode) | 2.1.332 | claude-opus-5-5 | 2026-11-30 13:09:42 -0500 | 2026-11-30 13:23:17 -0500 | 13.6 | 144284 | 3131711 |
| 3 | sceptic | Claude Code (entrypoint claude-vscode) | 2.1.332 | claude-opus-5-5 | 2026-11-30 13:23:17 -0500 | 2026-11-30 13:52:18 -0500 | 29.0 | 133003 | 3215789 |

Sources:
- harness and harness version: the "entrypoint" and "version" fields of every line of runs/runN/traces/*_trace.jsonl
  (one value each across all six traces);
- model: runs/runN/traces/*_trace.meta.json;
- start, end: runs/runN/*_start.txt and *_end.txt; minutes = end minus start;
- tokens: runs/runs_summary.csv. As runs/OVERNIGHT_SUMMARY.md explains, the "completion notice" column is the
  figure the sub-agent completion notice reported (the three sceptic figures were filled into runs_summary.csv by hand
  after their notices arrived), and the "trace-derived sum" counts input + cache + output tokens of every turn, so it
  includes the cached prompt read again on each turn and is much larger.

## Check of the trace-derived sums (recomputed here from the traces)

Recomputed: usage of each assistant message id counted once (input + cache creation + cache read + output tokens).

| run | role | runs_summary.csv | recomputed | | assistant messages | output tokens only |
|---|---|---|---|---|---|---|
| 1 | researcher | 2751010 | 2751010 | equal | 25 | 37302 |
| 1 | sceptic | 1660024 | 1660024 | equal | 16 | 12305 |
| 2 | researcher | 4712722 | 4712722 | equal | 37 | 56556 |
| 2 | sceptic | 1559935 | 1559935 | equal | 15 | 13056 |
| 3 | researcher | 3131711 | 3131711 | equal | 29 | 43569 |
| 3 | sceptic | 3215789 | 3215789 | equal | 29 | 17513 |

How runs_summary.csv derived its figure is not recorded beyond OVERNIGHT_SUMMARY.md; where the two differ, the
difference is reported, not resolved.

## Claude Code version

- Version installed and running today (3 Dec 2026, on this PC): **2.1.336**, read from the path of the running
  process (VS Code extension folder anthropic.claude-code-2.1.336-win32-x64). The PC also holds an older
  extension folder, 2.1.332.
- This is today's version. It is not necessarily the version used on 30 Nov; the version recorded inside the 30 Nov
  traces is given in the table above.
- Cost in USD: not recorded.
