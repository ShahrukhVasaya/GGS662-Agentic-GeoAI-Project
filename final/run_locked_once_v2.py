"""Score the LOCKED window ONCE (version 2 of run_locked_once.py; Block 4b). Benchmark version 4, both variants.
Methods: B0, B1, B2, B2+, B3, B4, method_frozen.py (PRIMARY) and method_secondary_frozen.py (SECONDARY).
Every method is fitted on DEV only (all DEV crowns of the same variant), then predicts LOCKED.
The SECONDARY is reported beside the PRIMARY; it cannot replace the PRIMARY, whatever the result.

Run (only after a human has created final/HUMAN_GO.txt):   harness\\run_py.bat -B final/run_locked_once_v2.py

It shares final/LOCKED_STARTED.txt, final/LOCKED_DONE.txt and the results/locked_v4_* names with run_locked_once.py,
so once either script has started, both refuse.

Order of checks, before any LOCKED file is opened:
  1. final/HUMAN_GO.txt must exist, else refuse.
  2. final/LOCKED_DONE.txt must not exist, else refuse (already run, by either script).
  3. final/LOCKED_STARTED.txt must not exist, else refuse (an earlier attempt, by either script, did not finish).
  4. No output file may exist: results/locked_v4_table.csv, locked_v4_predictions.csv, locked_v4_summary.json.
  5. Hashes: every file in FREEZE.md; every file in FREEZE_HARNESS.md (harness code, the scripts the loader imports,
     config_v2.ini, this script, FREEZE.md itself); harness/method.py and harness/baselines.py byte-identical to the
     frozen import copies; after the methods are loaded, every module loaded from inside 05_PlanA is a listed file
     with a matching hash.
Then LOCKED_STARTED.txt is written. The LOCKED loaders in harness/locked_lib_v2.py repeat checks 1, 2 and 5 inside
every low-level loader. Everything is computed in memory with nothing printed; then the three outputs are written
(exclusive create), then LOCKED_DONE.txt, then the scores are printed.
"""
import sys
import time
from pathlib import Path

FINAL = Path(__file__).resolve().parent
ROOT = FINAL.parent
GO, DONE, STARTED = FINAL / "HUMAN_GO.txt", FINAL / "LOCKED_DONE.txt", FINAL / "LOCKED_STARTED.txt"
OUT_TABLE = ROOT / "results" / "locked_v4_table.csv"
OUT_PREDS = ROOT / "results" / "locked_v4_predictions.csv"
OUT_SUMMARY = ROOT / "results" / "locked_v4_summary.json"
SELF = "final/run_locked_once_v2.py"


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S %z")


def main():
    # ---- checks 1-4: plain file tests, before anything is imported or loaded
    if not GO.exists():
        raise SystemExit("final/HUMAN_GO.txt does not exist; refusing to run")
    if DONE.exists():
        raise SystemExit("final/LOCKED_DONE.txt exists; LOCKED has already been scored; refusing to run again")
    if STARTED.exists():
        raise SystemExit("final/LOCKED_STARTED.txt exists; an earlier attempt did not finish; refusing to run")
    for p in (OUT_TABLE, OUT_PREDS, OUT_SUMMARY):
        if p.exists():
            raise SystemExit(f"{p.name} exists; refusing to overwrite")
    sys.path.insert(0, str(ROOT / "harness"))
    import locked_lib_v2 as K                    # imports the harness loader and scorer; reads no data
    # ---- check 5: hashes (frozen files, harness files, identical copies), then every loaded module
    checks = {"freeze": K.verify_hashes(FINAL), "freeze_harness": K.verify_harness_hashes(FINAL),
              "identical": K.verify_identical(ROOT)}
    methods = {k: K.load_method(k, FINAL) for k in K.METHOD_KEYS}
    checks["modules"] = K.verify_loaded_modules(FINAL)
    with open(STARTED, "x", encoding="utf-8") as f:
        f.write(f"started {now()} by {SELF}\n")
    started = STARTED.read_text(encoding="utf-8").strip()

    import loader as L
    dev = L.dev_window(K.VERSION)
    locked = K.locked_window(FINAL)
    fit_pairs, fit_truths, tgt_pairs, tgt_truths = {}, {}, {}, {}
    for v in ("DENSITY", "DENSITY_LINE"):         # every pair kept alive: the frozen methods cache by id(pair)
        fit_pairs[v] = K._load_pair_any(dev, v, FINAL)
        fit_truths[v] = K._load_truth_any(dev, v, FINAL)
        tgt_pairs[v] = K._load_pair_any(locked, v, FINAL)
        tgt_truths[v] = K._load_truth_any(locked, v, FINAL)
    results = K.run_all(methods, fit_pairs, fit_truths, tgt_pairs, tgt_truths)
    table, preds, scores = K.build_outputs(results)
    summary = {"started": started, "finished": now(), "script": SELF, "dev_window": dev, "locked_window": locked,
               "version": K.VERSION, "fit_on": f"DEV {dev}, all folds, same variant",
               "package_versions": K.package_versions(), "checks": checks, "scores": scores}
    K.write_outputs(table, preds, summary, OUT_TABLE, OUT_PREDS, OUT_SUMMARY)
    with open(DONE, "x", encoding="utf-8") as f:
        f.write(f"LOCKED scored once by {SELF}; finished {summary['finished']}\n")
    # ---- only now: print
    for k, s in scores.items():
        print(f"[{s['role']:9s}] {k:52s} LOCKED primary {s['primary_all']:.4f} covered {s['primary_covered']:.4f}")
    print("PRIMARY   =", K.LABEL["PRIMARY"], "| SECONDARY =", K.LABEL["SECONDARY"],
          "(reported beside the primary; cannot replace it)")


if __name__ == "__main__":
    main()
