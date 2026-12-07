"""pytest setup: make reproduce/repro_lib.py and the harness importable. No data is needed by any test."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "reproduce"))

import repro_lib  # noqa: E402

repro_lib.use_harness()
