"""Benchmark version 4 (Part A, 2026-11-30) = version 3 + two steps on EVERY point of both epochs, after the u scale:
  a. keep only points with hag >= 0.5 m;
  b. add independent uniform noise in [-0.005, +0.005] m to hag (numpy default_rng, one recorded seed per epoch file,
     drawn in file order over the kept points), then round to 0.01 m.
Shared by harness/loader.py (version "v4") and scripts/build_truth_v4.py."""
import numpy as np

MIN_HAG = 0.5
NOISE_HALF = 0.005
STEP = 0.01
SEEDS = {
    ("W328100_7280750", "DENSITY", "epoch1"): 662901,
    ("W328100_7280750", "DENSITY", "epoch2"): 662902,
    ("W328100_7280750", "DENSITY_LINE", "epoch1"): 662903,
    ("W328100_7280750", "DENSITY_LINE", "epoch2"): 662904,
    ("W327600_7280500", "DENSITY", "epoch1"): 662911,       # used only for the truth n_returns counts
    ("W327600_7280500", "DENSITY", "epoch2"): 662912,
    ("W327600_7280500", "DENSITY_LINE", "epoch1"): 662913,
    ("W327600_7280500", "DENSITY_LINE", "epoch2"): 662914,
}


def apply_v4(hag, window, variant, epoch):
    """Return (keep mask, new hag of the kept points)."""
    keep = hag >= MIN_HAG
    rng = np.random.default_rng(SEEDS[(window, variant, epoch)])
    noise = rng.uniform(-NOISE_HALF, NOISE_HALF, int(keep.sum()))
    return keep, np.round((hag[keep] + noise) / STEP) * STEP
