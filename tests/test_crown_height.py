"""Crown height: P95 of returns >= 1.3 m (harness/method.py crown_p95, numpy percentile 'linear')."""
import numpy as np
from method import crown_p95, MIN_POINT_HAG


def _epoch(crown_ids, hag):
    hag = np.asarray(hag, float)
    return {"crown_id": np.asarray(crown_ids, np.int64), "hag": hag}


def test_p95_of_known_array():
    # crown 1: heights 1, 2, ..., 20 m; the 1 m return is below the 1.3 m floor, so 19 values remain (2..20).
    # P95 (linear) of 19 sorted values: position 0.95 * 18 = 17.1 -> 19 + 0.1 * (20 - 19) = 19.1
    h = np.arange(1.0, 21.0)
    out = crown_p95(_epoch(np.ones_like(h, dtype=int), h), [1])
    assert MIN_POINT_HAG == 1.3
    assert int(out.loc[1, "n"]) == 19
    assert np.isclose(out.loc[1, "P95"], 19.1)
    assert np.isclose(out.loc[1, "P95"], np.percentile(h[h >= 1.3], 95, method="linear"))


def test_crown_without_returns_above_floor_is_nan():
    ids = [2, 2, 2, 3]
    h = [0.4, 1.0, 1.29, 5.0]
    out = crown_p95(_epoch(ids, h), [2, 3])
    assert int(out.loc[2, "n"]) == 0 and np.isnan(out.loc[2, "P95"])
    assert int(out.loc[3, "n"]) == 1 and out.loc[3, "P95"] == 5.0


def test_points_outside_crowns_are_ignored():
    out = crown_p95(_epoch([0, 0, 1], [30.0, 30.0, 4.0]), [1])
    assert out.loc[1, "P95"] == 4.0
