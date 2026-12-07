"""Block 4a step 3 (with Amendment 1): freeze the PRIMARY and the SECONDARY method by byte copy.
Run:  run_py.bat -B harness/freeze.py
PRIMARY   run 2 idea_04 -> final/method_frozen.py,           imports in final/primary_imports/
SECONDARY run 3 idea_08 -> final/method_secondary_frozen.py, imports in final/secondary_imports/
Sources are the archived files under runs/runN/methods; each is also compared with the 06_Lab_runN copy it was
archived from. method.py and baselines.py are not archived under runs/, so they come from 06_Lab_runN (both are
byte-identical to harness/method.py and harness/baselines.py; checked here). Copies only; never overwrites;
reads nothing outside 05_PlanA/runs, 06_Lab_run2, 06_Lab_run3 and 05_PlanA/harness."""
import hashlib
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # 05_PlanA
PROJ = ROOT.parent
FINAL = ROOT / "final"

# (role, destination relative to final, archived source relative to 05_PlanA or None, lab source relative to project)
FILES = [
    ("PRIMARY", "method_frozen.py", "runs/run2/methods/idea_04.py", "06_Lab_run2/methods/idea_04.py"),
    ("PRIMARY", "primary_imports/common.py", "runs/run2/methods/common.py", "06_Lab_run2/methods/common.py"),
    ("PRIMARY", "primary_imports/method.py", None, "06_Lab_run2/method.py"),
    ("SECONDARY", "method_secondary_frozen.py", "runs/run3/methods/idea_08.py", "06_Lab_run3/methods/idea_08.py"),
    ("SECONDARY", "secondary_imports/idea_04.py", "runs/run3/methods/idea_04.py", "06_Lab_run3/methods/idea_04.py"),
    ("SECONDARY", "secondary_imports/idea_03.py", "runs/run3/methods/idea_03.py", "06_Lab_run3/methods/idea_03.py"),
    ("SECONDARY", "secondary_imports/idea_02.py", "runs/run3/methods/idea_02.py", "06_Lab_run3/methods/idea_02.py"),
    ("SECONDARY", "secondary_imports/method.py", None, "06_Lab_run3/method.py"),
    ("SECONDARY", "secondary_imports/baselines.py", None, "06_Lab_run3/baselines.py"),
]
HARNESS_SAME = {"method.py": "harness/method.py", "baselines.py": "harness/baselines.py"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    for _, dst, _, _ in FILES:
        if (FINAL / dst).exists():
            raise SystemExit(f"{dst} exists; refusing to overwrite")
    rows = []
    for role, dst, arch, lab in FILES:
        src = ROOT / arch if arch else PROJ / lab
        h_lab = sha(PROJ / lab)
        h_arch = sha(ROOT / arch) if arch else None
        if arch and h_arch != h_lab:
            raise SystemExit(f"{arch} differs from {lab}; not frozen")
        name = Path(dst).name
        if name in HARNESS_SAME and sha(ROOT / HARNESS_SAME[name]) != h_lab:
            raise SystemExit(f"{lab} differs from {HARNESS_SAME[name]}")
        (FINAL / dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, FINAL / dst)
        h_dst = sha(FINAL / dst)
        if h_dst != h_lab:
            raise SystemExit(f"copy of {dst} differs from its source")
        rows.append((role, dst, arch or "(not archived under runs/)", lab, h_dst))
    t = time.strftime("%Y-%m-%d %H:%M:%S %z")
    L = ["# Freeze", "",
         f"Frozen: {t}, by harness/freeze.py (byte copy, shutil.copyfile).", "",
         "Selection: SELECTION_RULE.md with Amendment 1; applied in SELECTION.md.", "",
         "- **PRIMARY:** run 2 idea_04, KDE mode of pooled neighbour log ratios -> `final/method_frozen.py`.",
         "- **SECONDARY:** run 3 idea_08, spatially local maximum-likelihood scaling -> `final/method_secondary_frozen.py`.",
         "  Scored on LOCKED and reported beside the primary; it cannot replace the primary, whatever the LOCKED result.",
         "", "Neither file may be changed or tuned after this point.", "",
         "## Files and SHA-256", "",
         "Each copy's SHA-256 equals its archived source under runs/ and the 06_Lab_runN file it was archived from.",
         "method.py and baselines.py are not archived under runs/; they come from the lab and are also byte-identical",
         "to harness/method.py and harness/baselines.py.", "",
         "| role | frozen file (under final/) | archived source (under 05_PlanA) | lab source | SHA-256 |",
         "|---|---|---|---|---|"]
    for role, dst, arch, lab, h in rows:
        L.append(f"| {role} | {dst} | {arch} | {lab} | {h} |")
    L += ["", "## How the frozen files are imported", "",
          "- PRIMARY: put `final/primary_imports` first on sys.path, then load `final/method_frozen.py`; class `Idea04`.",
          "- SECONDARY: put `final/secondary_imports` first on sys.path, then load `final/method_secondary_frozen.py`;"
          " class `Idea`. Its own sys.path line adds `05_PlanA` (it holds no Python module); idea_04.py adds `final/`"
          " (no module named method, baselines or idea_0N there).",
          "- Run each in its own Python process: both cache per-pair tables by id(pair), and both define a module"
          " named idea_04 or common.", ""]
    (FINAL / "FREEZE.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
