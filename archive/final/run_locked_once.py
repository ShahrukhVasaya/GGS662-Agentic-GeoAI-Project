"""Score the LOCKED window ONCE: benchmark version 4, both variants.
Methods: B0, B1, B2, B2+, B3, B4, method_frozen.py (PRIMARY) and method_secondary_frozen.py (SECONDARY).
Every method is fitted on DEV only (all DEV crowns of the same variant), then predicts LOCKED.
The SECONDARY is reported beside the PRIMARY; it cannot replace the PRIMARY, whatever the result (SELECTION_RULE.md,
Amendment 1).

Run (only after a human has created final/HUMAN_GO.txt):   harness\\run_py.bat -B final/run_locked_once.py

Order of checks, before any LOCKED file is opened:
  1. final/HUMAN_GO.txt must exist, else refuse.
  2. final/LOCKED_DONE.txt must not exist, else refuse (already run).
  3. final/LOCKED_STARTED.txt must not exist, else refuse (a previous attempt started and did not finish; a human
     must look at it before anything is run again).
  4. The SHA-256 of method_frozen.py, method_secondary_frozen.py and every import listed in FREEZE.md must match
     FREEZE.md, else refuse.
  5. The output files must not exist yet, else refuse.
Then LOCKED_STARTED.txt is written, DEV is fitted, LOCKED is scored, results are written, and LOCKED_DONE.txt is
written with the time when it finishes. The LOCKED loaders in harness/locked_lib.py repeat checks 1, 2 and 4.

Writes results/locked_v4_table.csv (long format, with a role column: PRIMARY / SECONDARY / BASELINE),
results/locked_v4_summary.json, final/LOCKED_STARTED.txt, final/LOCKED_DONE.txt.
"""
import json
import sys
import time
from pathlib import Path

FINAL = Path(__file__).resolve().parent
ROOT = FINAL.parent
GO, DONE, STARTED = FINAL / "HUMAN_GO.txt", FINAL / "LOCKED_DONE.txt", FINAL / "LOCKED_STARTED.txt"
OUT_TABLE = ROOT / "results" / "locked_v4_table.csv"
OUT_SUMMARY = ROOT / "results" / "locked_v4_summary.json"


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S %z")


def main():
    # ---- checks 1-3: plain file tests, before anything is imported or loaded
    if not GO.exists():
        raise SystemExit("final/HUMAN_GO.txt does not exist; refusing to run")
    if DONE.exists():
        raise SystemExit("final/LOCKED_DONE.txt exists; LOCKED has already been scored; refusing to run again")
    if STARTED.exists():
        raise SystemExit("final/LOCKED_STARTED.txt exists; an earlier attempt did not finish; refusing to run")
    sys.path.insert(0, str(ROOT / "harness"))
    import locked_lib as K                       # imports the harness loader and scorer; reads no data
    # ---- check 4: hashes
    tab = K.verify_hashes(FINAL)
    # ---- check 5: outputs
    for p in (OUT_TABLE, OUT_SUMMARY):
        if p.exists():
            raise SystemExit(f"{p.name} exists; refusing to overwrite")
    STARTED.write_text(f"started {now()}\n", encoding="utf-8")

    import pandas as pd
    import scorer as S
    import loader as L
    dev = L.dev_window(K.VERSION)
    locked = K.locked_window()
    methods = {k: K.load_method(k, FINAL) for k in K.METHOD_KEYS}
    alive = []
    rows, summary = [], {"started": STARTED.read_text(encoding="utf-8").strip(), "dev_window": dev,
                         "locked_window": locked, "version": K.VERSION, "sha256_verified": tab, "scores": {}}
    for v in ("DENSITY", "DENSITY_LINE"):
        dev_pair = L.load_pair(dev, v, K.VERSION)
        dev_truth = L.load_truth(dev, v, K.VERSION)
        lp = K.load_locked_pair(v, FINAL)
        lt = K.load_locked_truth(v, FINAL)
        alive.append((dev_pair, lp))   # the frozen methods cache by id(pair): keep every pair alive so no id is reused
        info = S.crown_info(lp)
        for key, M in methods.items():
            role = key if key in ("PRIMARY", "SECONDARY") else "BASELINE"
            label = K.LABEL.get(key, key)
            res = K.fit_predict_score(M, dev_pair, dev_truth, lp, lt, info)
            rows += K.rows_for(label, role, v, res)
            summary["scores"][f"{label}/{v}"] = {"role": role, "primary_all": res["all"]["primary"],
                                                 "primary_covered": res["covered"]["primary"],
                                                 "fit_on": f"DEV {dev}, all folds", "params": res["params"]}
            print(f"[{role:9s}] {label:38s} {v:13s} LOCKED primary {res['all']['primary']:.4f} "
                  f"covered {res['covered']['primary']:.4f}", flush=True)
    pd.DataFrame(rows).to_csv(OUT_TABLE, index=False)
    summary["finished"] = now()
    json.dump(summary, open(OUT_SUMMARY, "w"), indent=1, default=str)
    print("PRIMARY   =", K.LABEL["PRIMARY"], "| SECONDARY =", K.LABEL["SECONDARY"],
          "(reported beside the primary; cannot replace it)")
    DONE.write_text(f"LOCKED scored once; finished {summary['finished']}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
