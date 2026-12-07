"""Block 4a step 5: merge runs/run{1,2,3}/ideas.csv into results/ideas_all_runs.csv (read-only on runs/).
Run:  run_py.bat -B harness/merge_ideas.py"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COLS = ["idea", "short_name", "predicted_score", "actual_score", "fold_scores", "decision"]
parts = []
for n in (1, 2, 3):
    d = pd.read_csv(ROOT / "runs" / f"run{n}" / "ideas.csv", dtype=str)
    if list(d.columns) != COLS:
        raise SystemExit(f"run{n}: columns {list(d.columns)}")
    d.insert(0, "run", n)
    parts.append(d)
out = pd.concat(parts, ignore_index=True)
out.to_csv(ROOT / "results" / "ideas_all_runs.csv", index=False)
print(out.to_string())
print(len(out), "rows;", out.groupby("run").size().to_dict())
