"""Pure scoring functions for all three SKU rationalization dimensions.

Each function takes a raw measured value and returns a score 1–5.
5 = best performance, 1 = worst performance.

Thresholds are calibrated from actual Cinderhaven data percentile
distributions. Cannibalization is inverted: a low raw value earns a high score.

No database access, no side effects. Tests live in tests/test_scoring/.
"""

from __future__ import annotations

from src.scoring.constants import (
    CANNIBAL_HIGH,
    CANNIBAL_P50,
    CANNIBAL_VERY_HIGH,
    MARGIN_P10,
    MARGIN_P25,
    MARGIN_P50,
    MARGIN_P75,
    VELOCITY_P10,
    VELOCITY_P25,
    VELOCITY_P50,
    VELOCITY_P75,
)

# Fewest solo stores (stores carrying no sibling SKU) for the cannibalization
# figure to count. Chosen after seeing the labels; docs/scoring_methodology.md says so.
MIN_SOLO_STORES = 30


def measured_cannibalization(risk: float | None, solo_stores: int | None) -> float | None:
    """The risk if enough solo stores stand behind it, else None (not measured)."""
    if risk is None or solo_stores is None or solo_stores < MIN_SOLO_STORES:
        return None
    return risk


def score_velocity(uspw: float | None) -> int | None:
    """Score velocity (units/store/week). Higher is better."""
    if uspw is None:
        return None
    if uspw >= VELOCITY_P75:
        return 5
    if uspw >= VELOCITY_P50:
        return 4
    if uspw >= VELOCITY_P25:
        return 3
    if uspw >= VELOCITY_P10:
        return 2
    return 1


def score_contribution_margin(loaded_margin_pct: float | None) -> int | None:
    """Score loaded contribution margin rate. Higher is better.

    All Cinderhaven SKUs have positive loaded margins (31% to 62%); scoring is
    portfolio-relative — score 5 = top quartile in the portfolio.
    """
    if loaded_margin_pct is None:
        return None
    if loaded_margin_pct >= MARGIN_P75:
        return 5
    if loaded_margin_pct >= MARGIN_P50:
        return 4
    if loaded_margin_pct >= MARGIN_P25:
        return 3
    if loaded_margin_pct >= MARGIN_P10:
        return 2
    return 1


def score_cannibalization_risk(cannibalization_risk: float) -> int:
    """Score cannibalization risk. Lower risk (closer to 0) is better.

    cannibalization_risk is the inverted velocity delta:
      max(0, -(shared_uspw - solo_uspw) / solo_uspw)
    A value of 0 means no measurable cannibalization signal.
    A positive value means velocity drops when sibling SKUs are present.

    Caller passes 0.0 when the raw value is None (fewer than MIN_SOLO_STORES solo stores);
    absence of signal is treated as no penalty, not missing data.
    """
    if cannibalization_risk == 0.0:
        return 5
    if cannibalization_risk <= CANNIBAL_P50:
        return 4
    if cannibalization_risk <= CANNIBAL_HIGH:
        return 3
    if cannibalization_risk <= CANNIBAL_VERY_HIGH:
        return 2
    return 1
