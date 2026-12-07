"""Smoke test: the synthetic pipeline of notebooks/01_walkthrough_synthetic.ipynb runs end to end with the real scorer,
B2+ and both frozen methods. Uses a smaller synthetic set than the notebook so it runs in about a minute."""
import numpy as np
import pandas as pd
import pytest
import repro_lib as R

SMALL = {"NONE": 8, "LOSS": 4, "GROWTH": 4}


@pytest.fixture(scope="module")
def data():
    return R.make_synthetic(seed=R.SYN["seed"], dev_counts=SMALL, test_counts=SMALL)


def test_synthetic_data_shapes(data):
    (dp, dt), (tp, tt) = data["dev"], data["test"]
    assert len(dt) == len(tt) == 16
    assert dt["true_class"].value_counts().to_dict() == SMALL
    assert sorted(dt["dev_fold"].unique()) == [1, 2, 3, 4]
    assert set(dt["treeID"]).isdisjoint(tt["treeID"])
    for e in ("epoch1", "epoch2"):
        n = len(dp[e]["hag"])
        assert all(len(v) == n for v in dp[e].values())
    assert len(dp["epoch2"]["hag"]) > 5 * len(dp["epoch1"]["hag"])


def test_same_seed_same_data():
    a = R.make_synthetic(seed=5, dev_counts=SMALL, test_counts=SMALL)
    b = R.make_synthetic(seed=5, dev_counts=SMALL, test_counts=SMALL)
    assert np.array_equal(a["dev"][0]["epoch2"]["hag"], b["dev"][0]["epoch2"]["hag"])
    pd.testing.assert_frame_equal(a["test"][1], b["test"][1])


def test_pipeline_end_to_end(data):
    out = R.run_synthetic_pipeline(data, bootstrap_resamples=200)
    keys = R.RUN_BASELINES + R.RUN_FROZEN
    assert set(out["cv"]) == set(keys) == set(out["test"])
    for k in keys:
        assert 0.0 <= out["cv"][k] <= 1.0 and 0.0 <= out["test"][k] <= 1.0
        p = out["preds"][k]
        assert set(p.index) == set(data["test"][1]["treeID"])
        assert set(p.unique()) <= {"NONE", "LOSS", "GROWTH"}
    assert [b["comparison"] for b in out["bootstrap"]] == [f"{k} - B2+" for k in R.RUN_FROZEN]
