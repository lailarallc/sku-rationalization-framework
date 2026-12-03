"""Tests for quadrant assignment and weighted composite score."""

import pytest
from src.scoring.quadrants import assign_quadrant, compute_weighted_score

# Hand-verified fixtures: (velocity, contribution_margin, cannibalization_risk) -> quadrant
FIXTURES = [
    ((5, 5, 5), "double_down"),
    ((4, 4, 4), "double_down"),
    ((5, 4, 4), "double_down"),
    ((3, 3, 3), "maintain"),
    ((4, 3, 3), "maintain"),
    ((5, 5, 3), "maintain"),
    ((2, 3, 3), "fix_or_kill"),
    ((3, 1, 5), "fix_or_kill"),
    ((5, 5, 2), "fix_or_kill"),
    ((1, 1, 1), "kill"),
    ((2, 2, 3), "kill"),
    ((2, 5, 1), "kill"),
    # below-median velocity (score 3): the guard does not apply
    ((3, 2, 2), "kill"),
    # at or above median velocity (4 and 5): the guard caps at fix_or_kill
    ((4, 2, 2), "fix_or_kill"),
    ((5, 1, 1), "fix_or_kill"),
]
_DIMS = ("velocity", "contribution_margin", "cannibalization_risk")


def _scores(values):
    return dict(zip(_DIMS, values))


@pytest.mark.parametrize("values,expected", FIXTURES)
def test_assign_quadrant(values, expected):
    assert assign_quadrant(_scores(values)) == expected


def test_missing_dimension_is_insufficient_even_for_a_fast_seller():
    assert assign_quadrant(_scores((5, None, 1))) == "insufficient_data"


@pytest.mark.parametrize("values,expected", [((5, 5, 5), 5.0), ((1, 1, 1), 1.0), ((3, 3, 3), 3.0), ((5, 3, 1), 3.0)])
def test_weighted_score_equal_weights(values, expected):
    assert compute_weighted_score(_scores(values)) == pytest.approx(expected, abs=1e-4)


def test_weighted_score_custom_weights():
    weights = {"velocity": 0.6, "contribution_margin": 0.2, "cannibalization_risk": 0.2}
    assert compute_weighted_score(_scores((5, 1, 1)), weights) == pytest.approx(3.4, abs=1e-4)


def test_retired_weight_names_are_refused():
    """A weight on a retired dimension would be silently dropped from the score."""
    weights = {"velocity": 0.2, "contribution_margin": 0.2, "shelf_space_cost": 0.2,
               "production_complexity": 0.2, "cannibalization_risk": 0.2}
    with pytest.raises(ValueError, match="exactly"):
        compute_weighted_score(_scores((5, 5, 5)), weights)
