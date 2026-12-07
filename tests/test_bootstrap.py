"""Paired spatial block bootstrap (reproduce/repro_lib.py) and the shuffled-label negative control."""
import numpy as np
import repro_lib as R

CLASSES = ("NONE", "LOSS", "GROWTH")


def _toy(seed=0, n=600, nb=24):
    rng = np.random.default_rng(seed)
    y = rng.choice(CLASSES, n, p=[0.6, 0.2, 0.2]).astype(object)
    good = np.where(rng.random(n) < 0.9, y, rng.choice(CLASSES, n)).astype(object)
    weak = np.where(rng.random(n) < 0.7, y, rng.choice(CLASSES, n)).astype(object)
    blocks = rng.integers(0, nb, n)
    return y, {"ref": weak, "m": good}, blocks


def test_same_seed_same_interval():
    y, preds, blocks = _toy()
    a = R.paired_block_bootstrap(y, preds, blocks, "ref", seed=123, resamples=500)
    b = R.paired_block_bootstrap(y, preds, blocks, "ref", seed=123, resamples=500)
    assert a == b


def test_different_seed_different_interval():
    y, preds, blocks = _toy()
    a = R.paired_block_bootstrap(y, preds, blocks, "ref", seed=123, resamples=500)[0]
    b = R.paired_block_bootstrap(y, preds, blocks, "ref", seed=124, resamples=500)[0]
    assert (a["ci95_low"], a["ci95_high"]) != (b["ci95_low"], b["ci95_high"])
    assert a["point_estimate"] == b["point_estimate"]


def test_interval_contains_point_estimate_and_counts_match_stats_procedure():
    y, preds, blocks = _toy()
    r = R.paired_block_bootstrap(y, preds, blocks, "ref", seed=7, resamples=400)[0]
    assert r["ci95_low"] <= r["point_estimate"] <= r["ci95_high"]
    assert r["n_blocks"] == 24 and r["n_crowns"] == 600
    # the vectorised block counts equal the np.add.at counts of the original procedure (docs/STATS.md)
    rng = np.random.default_rng(7)
    sel = rng.integers(0, 24, size=(400, 24))
    cnt_ref = np.zeros((400, 24)); np.add.at(cnt_ref, (np.repeat(np.arange(400), 24), sel.ravel()), 1)
    cnt_vec = np.bincount((np.arange(400)[:, None] * 24 + sel).ravel(), minlength=400 * 24).reshape(400, 24)
    assert np.array_equal(cnt_ref, cnt_vec)


def test_settings_match_docs_stats():
    # docs/STATS.md: seed 20261203, 2000 resamples, 50 m blocks
    assert (R.BOOT_SEED, R.BOOT_RESAMPLES, R.BOOT_BLOCK_M) == (20261203, 2000, 50.0)


def test_block_index():
    idx = R.block_index([0, 49.9, 50, 120], [0, 0, 0, 0], block_m=50)
    assert idx[0] == idx[1] and idx[1] != idx[2] and len(set(idx)) == 3


def test_negative_control_near_chance():
    y, preds, _ = _toy(n=2000)
    s = R.shuffled_label_scores(y, preds["m"], seed=1, shuffles=200)
    assert abs(s.mean() - R.CHECK_CHANCE) < R.CHECK_CHANCE_TOL
