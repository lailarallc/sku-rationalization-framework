"""Tests for the three pure dimension scoring functions."""

import pytest
from src.scoring.dimensions import (
    score_velocity,
    score_contribution_margin,
    score_cannibalization_risk,
)
from src.scoring.constants import (
    VELOCITY_P10, VELOCITY_P25, VELOCITY_P50, VELOCITY_P75, VELOCITY_P90,
    MARGIN_P10, MARGIN_P25, MARGIN_P50, MARGIN_P75, MARGIN_P90,
    CANNIBAL_P50, CANNIBAL_HIGH, CANNIBAL_VERY_HIGH,
)


# --- score_velocity ---

class TestScoreVelocity:
    def test_at_p75_scores_5(self):
        assert score_velocity(VELOCITY_P75) == 5

    def test_above_p75_scores_5(self):
        assert score_velocity(VELOCITY_P75 + 1) == 5

    def test_at_p50_scores_4(self):
        assert score_velocity(VELOCITY_P50) == 4

    def test_between_p50_and_p75_scores_4(self):
        assert score_velocity((VELOCITY_P50 + VELOCITY_P75) / 2) == 4

    def test_at_p25_scores_3(self):
        assert score_velocity(VELOCITY_P25) == 3

    def test_at_p10_scores_2(self):
        assert score_velocity(VELOCITY_P10) == 2

    def test_below_p10_scores_1(self):
        assert score_velocity(VELOCITY_P10 - 0.01) == 1

    def test_zero_scores_1(self):
        assert score_velocity(0.0) == 1

    def test_return_type_is_int(self):
        assert isinstance(score_velocity(10.0), int)


# --- score_contribution_margin ---

class TestScoreContributionMargin:
    def test_at_p75_scores_5(self):
        assert score_contribution_margin(MARGIN_P75) == 5

    def test_above_p75_scores_5(self):
        assert score_contribution_margin(MARGIN_P75 + 0.1) == 5

    def test_at_p50_scores_4(self):
        assert score_contribution_margin(MARGIN_P50) == 4

    def test_at_p25_scores_3(self):
        assert score_contribution_margin(MARGIN_P25) == 3

    def test_at_p10_scores_2(self):
        assert score_contribution_margin(MARGIN_P10) == 2

    def test_below_p10_scores_1(self):
        assert score_contribution_margin(MARGIN_P10 - 0.1) == 1

    # The thresholds are percentiles of real loaded margins, so they must sit in
    # the platform's plausible band (-50% to +90%, assert_sku_loaded_margin_in_band).
    # Before platform 4e9f37a they were calibrated on case-pack-inflated COGS
    # (-7.77 to -3.98).
    def test_margin_thresholds_in_plausible_band_when_calibrated(self):
        thresholds = [MARGIN_P10, MARGIN_P25, MARGIN_P50, MARGIN_P75, MARGIN_P90]
        outside = [t for t in thresholds if not -0.50 <= t <= 0.90]
        assert not outside, f"margin thresholds outside -0.50..0.90: {outside}"


# --- score_cannibalization_risk ---

class TestScoreCannibalizationRisk:
    def test_zero_scores_5(self):
        assert score_cannibalization_risk(0.0) == 5

    def test_at_p50_scores_5_when_p50_is_zero(self):
        # After recalibration, CANNIBAL_P50 = 0.0 — exact zero triggers score 5
        assert score_cannibalization_risk(CANNIBAL_P50) == 5

    def test_small_positive_scores_3_when_p50_is_zero(self):
        # With CANNIBAL_P50 = 0.0, any nonzero value below the HIGH cutoff scores 3
        assert score_cannibalization_risk(0.0001) == 3

    def test_at_high_cutoff_scores_3(self):
        assert score_cannibalization_risk(CANNIBAL_HIGH) == 3

    def test_at_very_high_cutoff_scores_2(self):
        assert score_cannibalization_risk(CANNIBAL_VERY_HIGH) == 2

    def test_above_very_high_cutoff_scores_1(self):
        assert score_cannibalization_risk(CANNIBAL_VERY_HIGH + 0.01) == 1

    def test_return_type_is_int(self):
        assert isinstance(score_cannibalization_risk(0.0), int)


class TestMeasuredCannibalization:
    def test_minimum_boundary(self):
        from src.scoring.dimensions import MIN_SOLO_STORES, measured_cannibalization
        assert measured_cannibalization(0.25, MIN_SOLO_STORES) == 0.25
        assert measured_cannibalization(0.25, MIN_SOLO_STORES - 1) is None
        assert measured_cannibalization(0.25, None) is None
        assert measured_cannibalization(None, 100) is None


def test_calibrate_keeps_cutoffs_when_too_few_skus_are_measured():
    from scripts.calibrate import keep_cannibal_cutoffs_if_too_few
    few = {"cannibal_n": 1.0, "cannibal_p75": 0.0, "cannibal_p90": 0.0}
    keep_cannibal_cutoffs_if_too_few(few)
    assert (few["cannibal_p75"], few["cannibal_p90"]) == (CANNIBAL_HIGH, CANNIBAL_VERY_HIGH)
    assert "cannibal_n" not in few
    enough = {"cannibal_n": 10.0, "cannibal_p75": 0.3, "cannibal_p90": 0.4}
    keep_cannibal_cutoffs_if_too_few(enough)
    assert enough == {"cannibal_p75": 0.3, "cannibal_p90": 0.4}
