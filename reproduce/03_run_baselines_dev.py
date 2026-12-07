"""Step 03. Score the pre-registered baseline B2+ on the development (DEV) window. Needs the data.

Purpose   B2+ is the baseline the frozen methods must beat: per-crown P95 change with LOSS and GROWTH thresholds
          tuned inside each training fold, plus the vanished-crown rule (harness/b2plus.py). It is scored with the
          harness scorer, 4-fold cross-validation by dev_fold, on both variants (DENSITY, DENSITY_LINE).
Checks    crown and class counts equal results/paper_pack/T1_benchmark.csv; DEV and LOCKED windows do not overlap
          (from config_v2.ini, no LOCKED file is read); the shuffled-label control is near 1/3; the scores equal
          results/paper_pack/T2_dev_scores.csv (repeatability against the published run).
Inputs    config.ini, config_v2.ini, benchmark_v2/, key_v3/, key_v4/ (DEV window only; see data/README.md).
Outputs   reproduce/outputs/dev_B2plus.json (scores) and dev_B2plus_oof.csv (per-crown out-of-fold predictions;
          local only, not for publication).
Runtime   [not recorded]; most of the time is reading the point clouds (B2+ fit 1.09 s and predict 0.8237 s on DEV
          DENSITY, one run; results/paper_pack/T9_method_run_times.csv).
Run       harness\\run_py.bat -B reproduce\\03_run_baselines_dev.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repro_lib as R  # noqa: E402


def main(argv):
    if len(argv) == 3 and argv[1] == "--one":
        R.dev_child(argv[2])
        return 0
    return R.dev_driver(R.RUN_BASELINES, Path(__file__).resolve())


if __name__ == "__main__":
    sys.exit(main(sys.argv))
