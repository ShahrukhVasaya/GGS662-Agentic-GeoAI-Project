"""Block 6 B5: results/figs_final/RUN_RECORD_v2.md, completing RUN_RECORD.md (which is not changed).
Sources: runs/runN/traces/*_trace.meta.json, runs/runN/*_{start,end}.txt (as RUN_RECORD.md); token counts from
runs/runs_summary.csv (columns tokens_researcher, tokens_sceptic = sub-agent completion notice; tokens_*_trace =
trace-derived sums) and runs/OVERNIGHT_SUMMARY.md (how they were made); a recomputation of the trace-derived sum from
runs/runN/traces/*_trace.jsonl (usage of each assistant message id counted once: input + cache creation + cache read +
output tokens); the "version" field of the trace lines. Claude Code version installed today: passed on the command line
(read from the running process path, see logs/block2_log.md Block 6).
Run: harness\\run_py.bat -B logs\\block6\\run_record_v2.py 2.1.336"""
import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "figs_final" / "RUN_RECORD_v2.md"
NR = "not recorded"


def trace_stats(path):
    usage, versions, entry, n_lines = {}, set(), set(), 0
    for line in open(path, encoding="utf-8"):
        n_lines += 1
        d = json.loads(line)
        if "version" in d:
            versions.add(d["version"])
        if "entrypoint" in d:
            entry.add(d["entrypoint"])
        m = d.get("message") if isinstance(d.get("message"), dict) else None
        if m and m.get("role") == "assistant" and isinstance(m.get("usage"), dict):
            usage[m.get("id") or d.get("uuid")] = m["usage"]            # one record per message id (last kept)
    tot = sum(int(u.get("input_tokens", 0) or 0) + int(u.get("cache_creation_input_tokens", 0) or 0)
              + int(u.get("cache_read_input_tokens", 0) or 0) + int(u.get("output_tokens", 0) or 0) for u in usage.values())
    out_tok = sum(int(u.get("output_tokens", 0) or 0) for u in usage.values())
    return dict(total=tot, output=out_tok, messages=len(usage), versions=sorted(versions), entry=sorted(entry), lines=n_lines)


def main():
    if OUT.exists():
        raise SystemExit("exists")
    today_version = sys.argv[1]
    summ = {int(r["run"]): r for r in csv.DictReader(open(ROOT / "runs" / "runs_summary.csv", encoding="utf-8"))}
    rows = []
    for r in (1, 2, 3):
        for role in ("researcher", "sceptic"):
            meta = json.load(open(ROOT / "runs" / f"run{r}" / "traces" / f"{role}_trace.meta.json"))
            st = (ROOT / "runs" / f"run{r}" / f"{role}_start.txt").read_text().strip()
            en = (ROOT / "runs" / f"run{r}" / f"{role}_end.txt").read_text().strip()
            fmt = "%Y-%m-%d %H:%M:%S %z"
            mins = (datetime.strptime(en, fmt) - datetime.strptime(st, fmt)).total_seconds() / 60
            ts = trace_stats(ROOT / "runs" / f"run{r}" / "traces" / f"{role}_trace.jsonl")
            s = summ.get(r, {})
            rows.append(dict(run=r, role=role, model=meta.get("model", NR), start=st, end=en, minutes=mins,
                             notice=s.get(f"tokens_{role}") or NR, trace_sum=s.get(f"tokens_{role}_trace") or NR,
                             recomputed=ts["total"], out=ts["output"], msgs=ts["messages"],
                             version=", ".join(ts["versions"]) or NR, entry=", ".join(ts["entry"]) or NR))
    t1 = "\n".join(f"| {x['run']} | {x['role']} | Claude Code (entrypoint {x['entry']}) | {x['version']} | {x['model']} | "
                   f"{x['start']} | {x['end']} | {x['minutes']:.1f} | {x['notice']} | {x['trace_sum']} |" for x in rows)
    t2 = "\n".join(f"| {x['run']} | {x['role']} | {x['trace_sum']} | {x['recomputed']} | "
                   f"{'equal' if str(x['recomputed']) == str(x['trace_sum']) else 'differs'} | {x['msgs']} | {x['out']} |" for x in rows)
    doc = f"""# Run record, version 2: the three research runs and their sceptics

Written {time.strftime("%Y-%m-%d %H:%M:%S %z")} by logs/block6/run_record_v2.py. It completes
results/figs_final/RUN_RECORD.md, which is unchanged. "not recorded" = no source holds the value.

| run | role | harness | harness version (from the trace) | model | start | end | minutes | tokens (completion notice) | tokens (trace-derived sum) |
|---|---|---|---|---|---|---|---|---|---|
{t1}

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
{t2}

How runs_summary.csv derived its figure is not recorded beyond OVERNIGHT_SUMMARY.md; where the two differ, the
difference is reported, not resolved.

## Claude Code version

- Version installed and running today (3 Dec 2026, on this PC): **{today_version}**, read from the path of the running
  process (VS Code extension folder anthropic.claude-code-{today_version}-win32-x64). The PC also holds an older
  extension folder, 2.1.332.
- This is today's version. It is not necessarily the version used on 30 Nov; the version recorded inside the 30 Nov
  traces is given in the table above.
- Cost in USD: not recorded.
"""
    with open(OUT, "x", encoding="utf-8") as f:
        f.write(doc)
    print(doc)


if __name__ == "__main__":
    main()
