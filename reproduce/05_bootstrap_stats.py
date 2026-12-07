"""Step 05. Paired spatial block bootstrap of PRIMARY - B2+ and SECONDARY - B2+ on the DEV out-of-fold predictions.

Purpose   A difference in score between two methods needs an interval. Crowns close together are not independent,
          so whole 50 m x 50 m blocks of crowns are resampled, and every method is scored on the same draw
          (paired). Settings come from reproduce/settings.ini and equal docs/STATS.md (seed 20261203, 2000 resamples,
          50 m blocks, 2.5 and 97.5 percentiles).
          The published intervals (docs/STATS.md, results/paper_pack/T5_differences_intervals.csv) are for the
          LOCKED window and the v4T robustness set. They need per-crown predictions that are not published, and
          the LOCKED cases need LOCKED crown outlines, so they cannot be recomputed here. This step applies the same
          procedure to the DEV cross-validation predictions of steps 03-04; these DEV intervals are new and were
          not reported in the paper.
Checks    pooled DEV scores equal the DEV confusion matrices in results/paper_pack/confusion_matrices.csv; same seed
          gives the same interval twice; shuffled labels score near 1/3; every crown has an outline centroid.
Inputs    reproduce/outputs/dev_*_oof.csv (steps 03 and 04); DEV crown outlines (benchmark_v2/, through
          harness/loader.py, which refuses the LOCKED window).
Outputs   reproduce/outputs/dev_bootstrap.csv
Runtime   [not recorded]; seconds once the outlines are read.
Run       harness\\run_py.bat -B reproduce\\05_bootstrap_stats.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repro_lib as R  # noqa: E402

METHODS = R.RUN_BASELINES + R.RUN_FROZEN       # B2+, PRIMARY, SECONDARY
VARIANT = "DENSITY"
CASE = "DEV DENSITY (v4, 4-fold CV)"          # case name in results/paper_pack/confusion_matrices.csv


def main():
    # 1. Inputs. Why: the bootstrap reuses the predictions of steps 03-04; nothing is refitted here.
    R.require_data()
    files = {m: R.OUTPUTS / f"dev_{m.replace('+', 'plus')}_oof.csv" for m in METHODS}
    missing = [f.name for f in files.values() if not f.exists()]
    if missing:
        print(f"run steps 03 and 04 first (missing reproduce/outputs/{', '.join(missing)})")
        return 1
    oof = {m: pd.read_csv(f).query("variant == @VARIANT").set_index("treeID").sort_index() for m, f in files.items()}
    ids = oof[METHODS[0]].index
    for m in METHODS:
        assert oof[m].index.equals(ids) and not ids.duplicated().any(), f"{m}: crown sets differ"
        assert (oof[m]["true_class"] == oof[METHODS[0]]["true_class"]).all(), f"{m}: truth differs"
    y = oof[METHODS[0]]["true_class"].to_numpy(dtype=object)
    preds = {m: oof[m]["pred"].to_numpy(dtype=object) for m in METHODS}
    print(f"Step 1: {len(ids)} DEV crowns, methods {', '.join(METHODS)}")

    # 2. Pooled scores against the published DEV confusion matrices.
    cm = pd.read_csv(R.PAPER_PACK / "confusion_matrices.csv").query("case == @CASE")
    for m in METHODS:
        c = cm[cm["method"] == m]
        rec = [c[(c.true_class == k) & (c.predicted_class == k)]["n"].sum() / c[c.true_class == k]["n"].sum()
               for k in R.harness_classes()]
        got = R.primary(y, preds[m])
        print(f"  {m:10s} pooled DEV score {got:.6f}  from confusion_matrices.csv {np.mean(rec):.6f}")
        assert round(got, R.CHECK_DECIMALS) == round(float(np.mean(rec)), R.CHECK_DECIMALS), f"{m}: pooled score"
    R.checks_passed("pooled DEV scores equal results/paper_pack/confusion_matrices.csv")

    # 3. Blocks from the DEV crown outline centroids (DEV only; the loader refuses the LOCKED window).
    R.use_harness()
    import loader as L
    crowns = L.load_crowns(L.dev_window(R.RUN_VERSION), VARIANT, R.RUN_VERSION).set_index("treeID")
    cen = crowns.geometry.centroid.reindex(ids)
    assert not cen.isna().any(), "crowns without an outline"
    blocks = R.block_index(cen.x.to_numpy(), cen.y.to_numpy())
    print(f"Step 3: {blocks.max() + 1} blocks of {R.BOOT_BLOCK_M:g} m")

    # 4. Bootstrap, twice with the same seed (repeatability), and the shuffled-label control.
    rows = R.paired_block_bootstrap(y, preds, blocks, reference=METHODS[0])
    again = R.paired_block_bootstrap(y, preds, blocks, reference=METHODS[0])
    assert rows == again, "same seed gave a different interval"
    neg = {m: float(R.shuffled_label_scores(y, preds[m]).mean()) for m in METHODS}
    assert all(abs(v - R.CHECK_CHANCE) < R.CHECK_CHANCE_TOL for v in neg.values()), neg
    R.checks_passed("same seed gives the same interval; shuffled-label scores near 1/3 "
                    + ", ".join(f"{m} {v:.4f}" for m, v in neg.items()))

    # 5. Table.
    out = pd.DataFrame(rows)
    out.insert(0, "case", f"DEV {VARIANT} all (4-fold CV out-of-fold; not in the paper)")
    R.OUTPUTS.mkdir(parents=True, exist_ok=True)
    out.to_csv(R.OUTPUTS / "dev_bootstrap.csv", index=False)
    for _, r in out.iterrows():
        print(f"  {r.comparison:18s} {r.point_estimate:+.4f}  95 % interval [{r.ci95_low:+.4f}, {r.ci95_high:+.4f}]"
              f"  blocks {r.n_blocks}  crowns {r.n_crowns}")
    print("written reproduce/outputs/dev_bootstrap.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
