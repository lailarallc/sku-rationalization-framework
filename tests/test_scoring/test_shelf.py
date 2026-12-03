"""Shelf cost is information only: one-year promotion and break-even sensitivity."""

import json
from pathlib import Path

import pytest

from src.scoring.shelf import annual_promo_cost, annual_shelf_cost, loses_money_at, sensitivity

SCORED = Path(__file__).resolve().parents[2] / "data" / "cinderhaven_scored.json"


def test_promotion_is_one_year_of_the_three_year_total():
    assert annual_promo_cost(3000) == 1000
    assert annual_shelf_cost(10, 3000) == 5000


def test_break_even_boundary():
    # 0.5 margin x $4 x 2 units x 52 weeks = $208 a year per store
    assert not loses_money_at(208, uspw=2, loaded_margin_pct=0.5, wholesale_price=4)
    assert loses_money_at(209, uspw=2, loaded_margin_pct=0.5, wholesale_price=4)


def test_committed_snapshot_matches_the_functions():
    data = json.loads(SCORED.read_text(encoding="utf-8"))
    assert data["meta"]["shelf_skus_losing_money"] == {"100": 0, "200": 8, "400": 12}
    assert sensitivity(data["skus"]) == data["meta"]["shelf_skus_losing_money"]
    for s in data["skus"]:
        shelf = s["shelf"]
        assert shelf["annual_promo_cost"] == pytest.approx(shelf["promo_total"] / 3, abs=0.01)
        assert shelf["annual_shelf_cost"] == pytest.approx(
            shelf["active_stores"] * 400 + shelf["promo_total"] / 3, abs=0.01)
