"""Block 5 M1: results/figs_final/RUN_RECORD.md from runs/runN/traces/{researcher,sceptic}_trace.meta.json and
runs/runN/{researcher,sceptic}_{start,end}.txt only. Values not in those files are written "not recorded".
Run: harness\\run_py.bat -B logs\\block5\\run_record.py"""
import json
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "figs_final" / "RUN_RECORD.md"
NR = "not recorded"


def main():
    if OUT.exists():
        raise SystemExit("exists")
    rows = []
    for r in (1, 2, 3):
        for role in ("researcher", "sceptic"):
            meta = json.load(open(ROOT / "runs" / f"run{r}" / "traces" / f"{role}_trace.meta.json"))
            st = (ROOT / "runs" / f"run{r}" / f"{role}_start.txt").read_text().strip()
            en = (ROOT / "runs" / f"run{r}" / f"{role}_end.txt").read_text().strip()
            fmt = "%Y-%m-%d %H:%M:%S %z"
            dur = (datetime.strptime(en, fmt) - datetime.strptime(st, fmt)).total_seconds() / 60
            tok = [meta[k] for k in meta if "token" in k.lower()]
            rows.append(dict(run=r, role=role, harness=meta.get("harness", NR), version=meta.get("version", NR),
                             model=meta.get("model", NR), start=st, end=en, minutes=f"{dur:.1f}",
                             tokens=(str(tok) if tok else NR), agent=meta.get("agentType", NR),
                             desc=meta.get("description", NR), keys=", ".join(sorted(meta))))
    tab = "\n".join(f"| {x['run']} | {x['role']} | {x['harness']} | {x['version']} | {x['model']} | {x['start']} | "
                    f"{x['end']} | {x['minutes']} | {x['tokens']} |" for x in rows)
    tab2 = "\n".join(f"| {x['run']} | {x['role']} | {x['agent']} | {x['desc']} | {x['keys']} |" for x in rows)
    doc = f"""# Run record: the three research runs and their sceptics

Written {time.strftime("%Y-%m-%d %H:%M:%S %z")} by logs/block5/run_record.py. Sources, and nothing else:
runs/runN/traces/researcher_trace.meta.json, sceptic_trace.meta.json, and runs/runN/{{researcher,sceptic}}_{{start,end}}.txt.
"not recorded" = the value is not in those files. Minutes = end minus start, computed from the two text files.

| run | role | harness name | harness version | model | start | end | minutes | tokens |
|---|---|---|---|---|---|---|---|---|
{tab}

What the meta files do hold (for reference):

| run | role | agentType | description | all keys in the meta file |
|---|---|---|---|---|
{tab2}

Note, not used in the table: the trace logs runs/runN/traces/*_trace.jsonl (not a named source for this table) contain
per-message fields "version" (value 2.1.332 in all six) and "entrypoint" (claude-vscode), and per-message "usage"
records. Token totals were not computed from them: the brief names the meta and start/end files as the sources.
"""
    with open(OUT, "x", encoding="utf-8") as f:
        f.write(doc)
    print(doc)


if __name__ == "__main__":
    main()
