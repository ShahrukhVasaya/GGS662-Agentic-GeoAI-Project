"""Step 04. Score the two frozen methods, PRIMARY and SECONDARY, on the development (DEV) window. Needs the data.

Purpose   PRIMARY (final/method_frozen.py, KDE mode of pooled neighbour log ratios) and SECONDARY
          (final/method_secondary_frozen.py, spatially local maximum-likelihood scaling) are loaded from the frozen
          files, unchanged, and scored like B2+ in step 03: harness scorer, 4-fold cross-validation by dev_fold,
          both variants. Each method runs in its own Python process, as final/FREEZE.md requires.
Checks    as step 03: counts against T1, windows disjoint, shuffled-label control near 1/3, and the scores equal
          results/paper_pack/T2_dev_scores.csv.
Inputs    config.ini, config_v2.ini, benchmark_v2/, key_v3/, key_v4/ (DEV window only; see data/README.md).
Outputs   reproduce/outputs/dev_PRIMARY.json, dev_SECONDARY.json and their *_oof.csv (per-crown predictions; local only).
Runtime   [not recorded] in total. One fit on DEV DENSITY took 57.25 s (PRIMARY) and 77.93 s (SECONDARY), one run
          each (results/paper_pack/T9_method_run_times.csv); this step fits each method 16 times (4 folds x 2
          variants x all/covered crowns).
Run       harness\\run_py.bat -B reproduce\\04_run_methods_dev.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repro_lib as R  # noqa: E402


def main(argv):
    if len(argv) == 3 and argv[1] == "--one":
        R.dev_child(argv[2])
        return 0
    return R.dev_driver(R.RUN_FROZEN, Path(__file__).resolve())


if __name__ == "__main__":
    sys.exit(main(sys.argv))
