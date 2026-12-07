"""The primary score (harness/scorer.py) is the mean of the three class recalls."""
from fractions import Fraction

import numpy as np
import scorer

# Hand-made example: 4 NONE, 3 LOSS, 2 GROWTH crowns.
Y_TRUE = ["NONE", "NONE", "NONE", "NONE", "LOSS", "LOSS", "LOSS", "GROWTH", "GROWTH"]
Y_PRED = ["NONE", "NONE", "NONE", "GROWTH", "LOSS", "LOSS", "NONE", "GROWTH", "NONE"]
# recalls by hand: NONE 3/4, LOSS 2/3, GROWTH 1/2; mean = (9/12 + 8/12 + 6/12) / 3 = 23/36
EXPECTED = Fraction(23, 36)


def test_primary_is_mean_of_three_recalls():
    r = scorer.recalls(Y_TRUE, Y_PRED)
    assert (r["NONE"][0], r["NONE"][1]) == (3, 4)
    assert (r["LOSS"][0], r["LOSS"][1]) == (2, 3)
    assert (r["GROWTH"][0], r["GROWTH"][1]) == (1, 2)
    assert scorer.primary(Y_TRUE, Y_PRED) == np.mean([3 / 4, 2 / 3, 1 / 2])


def test_primary_exact_fraction():
    assert scorer.primary(Y_TRUE, Y_PRED, exact=True) == EXPECTED


def test_all_none_scores_one_third():
    # B0 (always NONE) scores 1/3 whatever the class mix
    assert scorer.primary(Y_TRUE, ["NONE"] * len(Y_TRUE), exact=True) == Fraction(1, 3)
