# Agent launcher scripts

## How the 30 Nov 2026 runs were launched

The three research runs and their sceptics were launched on 30 Nov 2026 as **Claude Code sub-agents**, not through
these scripts.
- **Sub-agents:** the six traces in `runs/runN/traces/` are sub-agent ("sidechain") transcripts.
- **Settings:** their `*.meta.json` files show agentType general-purpose, spawnDepth 1 and model claude-opus-5-5.
- **The prompt:** each agent's whole first message was, for example:

      Your working folder is <PROJECT_ROOT>\06_Lab_run2.
      Read RESEARCH_TASK.md there and do the task.

  The sceptic's message was the same with SCEPTIC_TASK.md, in the same folder.

The task files are the same in every lab folder. 06_Lab_run1, 06_Lab_run2, 06_Lab_run3 and 06_Lab_v4 hold
byte-identical copies:
- RESEARCH_TASK.md, SHA-256 bf87504c…cf1ba;
- SCEPTIC_TASK.md, SHA-256 21c3d7a2…22e87.

## What these scripts do

They reproduce that protocol with the Claude Agent SDK. They follow the pattern of
`00_Course_Repo/week9/scripts/run_claude_agent.py`.
- `run_research_agent.py --run-name runN` copies 06_Lab_v4 to a fresh folder, `06_Lab_runN` (it refuses if that
  exists), and sends the same two-line prompt.
- `run_sceptic_agent.py --run-name runN` then sends the sceptic prompt, in that same folder.
- **Tools** are restricted to Read, Write, Edit, Glob, Grep and Bash, with permission mode acceptEdits.
- **Limits:** a turn limit (default 150) and a budget limit (default USD 20). These defaults are the scripts' own
  choices; the 30 Nov runs recorded no such limits.
- **Trace:** every message is saved to `agents/traces/<run>_<role>_trace.jsonl`.
- **`--dry-run`** prints the prompt, the options and the task file, then exits. It copies nothing, imports no SDK and
  makes no API call.

## How close the reproduction is

These scripts reproduce the protocol: the same task files, the same prompt, a fresh lab copy, then the sceptic in
the same folder. They do not reproduce the exact 30 Nov setting.
- **Launch mechanism:** the 30 Nov agents ran inside a Claude Code session, with Claude Code's tools and permission
  handling. These scripts use the Agent SDK directly.
- **Model and version:** both depend on what is installed when the scripts are run.

## Status

Written in Block 6, 3 Dec 2026, and run with `--dry-run` only (logs in `logs/block6/dryrun_*.log`). No paid API call
was made. The planA Python environment does not even contain the `claude_agent_sdk` package, so a real run would
first need it installed and `ANTHROPIC_API_KEY` set. **A real run costs money.**
