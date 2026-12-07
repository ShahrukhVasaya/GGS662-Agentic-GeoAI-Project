"""Launch the sceptic agent in the researcher's working folder (protocol of the 30 Nov runs; see agent_common.py).
PAID API CALLS unless --dry-run.
Dry run:  harness\\run_py.bat -B agents\\run_sceptic_agent.py --run-name run4 --dry-run"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent_common import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main("sceptic"))
