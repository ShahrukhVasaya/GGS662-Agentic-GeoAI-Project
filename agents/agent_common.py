"""Shared launcher code for agents/run_research_agent.py and agents/run_sceptic_agent.py (Block 6).

Pattern: 00_Course_Repo/week9/scripts/run_claude_agent.py (Claude Agent SDK `query` with ClaudeAgentOptions).
Protocol reproduced from the 30 Nov 2026 runs (runs/runN/traces/*_trace.jsonl, first user message):
    "Your working folder is <lab folder>.\nRead RESEARCH_TASK.md there and do the task."   (researcher)
    "Your working folder is <lab folder>.\nRead SCEPTIC_TASK.md there and do the task."    (sceptic, same folder)
The researcher gets a fresh copy of 06_Lab_v4 as its working folder; the sceptic then works in that same folder.

--dry-run prints the prompt and the options and exits: it copies nothing, imports no SDK and makes no API call.
A real run needs ANTHROPIC_API_KEY and the claude_agent_sdk package, and costs money (up to --max-budget-usd).
The turn and budget defaults are this script's choices; the 30 Nov runs recorded no such limits.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import sys
import time
from pathlib import Path

PLANA = Path(__file__).resolve().parents[1]          # 05_PlanA
PROJECT = PLANA.parent                                # GGS662_Project
TEMPLATE = PROJECT / "06_Lab_v4"
ALLOWED_TOOLS = ["Read", "Write", "Edit", "Glob", "Grep", "Bash"]
DEFAULT_MAX_TURNS = 150
DEFAULT_BUDGET_USD = 20.0


def parse(role):
    ap = argparse.ArgumentParser(description=f"Launch the {role} agent (Claude Agent SDK). Paid unless --dry-run.")
    ap.add_argument("--run-name", required=True, help="e.g. run4; working folder = GGS662_Project/06_Lab_<run-name>")
    ap.add_argument("--max-turns", type=int, default=DEFAULT_MAX_TURNS)
    ap.add_argument("--max-budget-usd", type=float, default=DEFAULT_BUDGET_USD)
    ap.add_argument("--model", default=None, help="model id; default: the SDK's default")
    ap.add_argument("--dry-run", action="store_true", help="print prompt and options, then exit (no copy, no API call)")
    return ap.parse_args()


def plan(role, args):
    task_file = {"researcher": "RESEARCH_TASK.md", "sceptic": "SCEPTIC_TASK.md"}[role]
    lab = PROJECT / f"06_Lab_{args.run_name}"
    prompt = f"Your working folder is {lab}.\nRead {task_file} there and do the task."
    trace = PLANA / "agents" / "traces" / f"{args.run_name}_{role}_trace.jsonl"
    options = dict(cwd=str(lab), allowed_tools=ALLOWED_TOOLS, permission_mode="acceptEdits",
                   max_turns=args.max_turns, max_budget_usd=args.max_budget_usd)
    if args.model:
        options["model"] = args.model
    return dict(role=role, task_file=task_file, template=str(TEMPLATE), lab=lab, prompt=prompt, options=options,
                trace=trace, task_text=(TEMPLATE / task_file).read_text(encoding="utf-8"))


def show(p, args):
    print(f"[DRY RUN] role: {p['role']}" if args.dry_run else f"role: {p['role']}")
    if p["role"] == "researcher":
        print(f"working folder: fresh copy of {p['template']} -> {p['lab']} (refuses if it exists)")
    else:
        print(f"working folder: {p['lab']} (the researcher's folder; must already exist)")
    print(f"trace file: {p['trace']}")
    print("options:", json.dumps(p["options"], indent=1))
    print("prompt:\n" + p["prompt"])
    print(f"--- {p['task_file']} as the agent will read it ({len(p['task_text'])} characters) ---")
    print(p["task_text"])


async def _run(p):
    from claude_agent_sdk import ClaudeAgentOptions, query     # imported only for a real run
    p["trace"].parent.mkdir(parents=True, exist_ok=True)
    with open(p["trace"], "x", encoding="utf-8") as tr:
        tr.write(json.dumps({"start": time.strftime("%Y-%m-%d %H:%M:%S %z"), "prompt": p["prompt"],
                             "options": p["options"]}) + "\n")
        async for message in query(prompt=p["prompt"], options=ClaudeAgentOptions(**p["options"])):
            print(message, flush=True)
            tr.write(json.dumps({"t": time.time(), "message": repr(message)}) + "\n"); tr.flush()
        tr.write(json.dumps({"end": time.strftime("%Y-%m-%d %H:%M:%S %z")}) + "\n")


def main(role):
    args = parse(role)
    p = plan(role, args)
    show(p, args)
    if args.dry_run:
        print("[DRY RUN] exiting: nothing copied, no SDK imported, no API call made.")
        return 0
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("Set ANTHROPIC_API_KEY before a real run (this makes paid API calls).")
    if role == "researcher":
        if p["lab"].exists():
            raise SystemExit(f"{p['lab']} exists; refusing to overwrite (choose a new --run-name)")
        shutil.copytree(TEMPLATE, p["lab"])
    elif not p["lab"].exists():
        raise SystemExit(f"{p['lab']} does not exist; run the researcher first")
    if p["trace"].exists():
        raise SystemExit(f"{p['trace']} exists; refusing to overwrite")
    asyncio.run(_run(p))
    return 0


if __name__ == "__main__":
    sys.exit("run agents/run_research_agent.py or agents/run_sceptic_agent.py")
