"""Shelf cost: shown for information, never scored.

STORE_RATE is an assumption ($ per SKU per store per year, the platform view's
proxy), not a measured cost. Promotion is recorded over the three-year data
window, so one year is the window total divided by three.
"""

from __future__ import annotations

STORE_RATE = 400
SENSITIVITY_RATES = (100, 200, 400)
PROMO_WINDOW_YEARS = 3
WEEKS_PER_YEAR = 52


def annual_promo_cost(promo_total: float | None) -> float | None:
    """One average year of promotion from the window total. None when the data holds no promotion cost: never 0."""
    return None if promo_total is None else promo_total / PROMO_WINDOW_YEARS


def annual_shelf_cost(active_stores: int, promo_total: float | None, rate: float = STORE_RATE) -> float:
    """Without a promotion cost this is the store charge alone, and the page says so."""
    return active_stores * rate + (annual_promo_cost(promo_total) or 0)


def loses_money_at(rate: float, uspw: float, loaded_margin_pct: float, wholesale_price: float) -> bool:
    """True if loaded margin does not cover `rate` per store per year.

    Promotion is left out: loaded margin already deducts it.
    """
    return loaded_margin_pct * wholesale_price * uspw * WEEKS_PER_YEAR < rate


def sensitivity(skus: list[dict], rates: tuple[int, ...] = SENSITIVITY_RATES) -> dict[str, int]:
    """SKUs losing money at each rate. `skus` are scored records with raw values."""
    return {
        str(rate): sum(
            loses_money_at(rate, s["raw"]["uspw"], s["raw"]["loaded_margin_pct"], s["shelf"]["wholesale_price"])
            for s in skus
            if s.get("shelf") and s["raw"]["uspw"] is not None and s["raw"]["loaded_margin_pct"] is not None
        )
        for rate in rates
    }
