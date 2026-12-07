"""Step 01. Verify that every frozen file is byte-identical to its recorded SHA-256. Read only.

Purpose   The two methods were frozen on 30 Nov 2026 (final/FREEZE.md) and the harness on 3 Dec 2026
          (final/FREEZE_HARNESS.md) before the locked test. A matching hash shows the code here is the code that was
          scored. The step also checks the byte-identical copies the locked-run guard requires, and that the guard
          is in its finished state (final/LOCKED_DONE.txt present, no final/HUMAN_GO.txt).
Inputs    final/FREEZE.md, final/FREEZE_HARNESS.md and the files they list.
Outputs   printed table only; exit code 1 on any mismatch or missing file.
Runtime   about a second. Needs no data.
Run       harness\\run_py.bat -B reproduce\\01_verify_freeze.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repro_lib as R  # noqa: E402


def main():
    # 1. Read the freeze records. Why: the expected hashes must come from the records, not from this script.
    records = R.freeze_records()
    n_freeze = sum(r[2] == "final/FREEZE.md" for r in records)
    n_harness = sum(r[2] == "final/FREEZE_HARNESS.md" for r in records)
    assert n_freeze == 9, f"expected 9 rows in final/FREEZE.md, found {n_freeze}"
    assert n_harness == 13, f"expected 13 rows in final/FREEZE_HARNESS.md, found {n_harness}"
    print(f"Step 1: {len(records)} recorded hashes ({n_freeze} FREEZE.md, {n_harness} FREEZE_HARNESS.md, "
          "1 for FREEZE_HARNESS.md itself)")

    # 2. Hash every listed file and compare.
    rows, ident = R.verify_freeze()
    for r in rows:
        print(f"  {r['status']:<9} {r['file']:<45} {r['expected'][:16]}...")
    counts = {s: sum(r["status"] == s for r in rows) for s in ("match", "MISMATCH", "MISSING", "withheld")}
    print("Step 2: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    for r in rows:
        if r["status"] == "withheld":
            print(f"  withheld: {r['file']} ({R.WITHHELD[r['file']]})")

    # 3. Byte-identical copies required by the locked-run guard (final/run_locked_once_v2.py, check 5).
    for i in ident:
        print(f"  {'identical' if i['identical'] else 'DIFFERENT'}: {i['a']} == {i['b']}")
    print(f"Step 3: {sum(i['identical'] for i in ident)} of {len(ident)} copies identical")

    # 4. Locked-run guard state. Why: the locked test ran once; the guard must refuse any second run.
    done = (R.FINAL / "LOCKED_DONE.txt").exists()
    go = (R.FINAL / "HUMAN_GO.txt").exists()
    print(f"Step 4: final/LOCKED_DONE.txt present: {done}; final/HUMAN_GO.txt present: {go}")

    ok = (counts["MISMATCH"] == 0 and counts["MISSING"] == 0 and all(i["identical"] for i in ident)
          and done and not go)
    if not ok:
        print("Freeze check FAILED")
        return 1
    R.checks_passed(f"{counts['match']} of {len(rows)} frozen files match, {counts['withheld']} withheld, "
                    "guard finished")
    return 0


if __name__ == "__main__":
    sys.exit(main())
