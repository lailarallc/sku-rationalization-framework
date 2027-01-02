# SKU Rationalization Scoring Methodology

**Version:** 2.0  
**Data source:** Cinderhaven Postgres, 2023 to 2026 window  
**Portfolio:** 50 SKUs, 5 product lines, 6 retailers

---

## Overview

Every SKU in the portfolio is scored across three dimensions. Each dimension produces a score from 1 (worst) to 5 (best), calibrated against the actual distribution of that dimension across the portfolio. The scores are combined into a weighted composite and each SKU is assigned to one of four action buckets.

The framework answers: *which SKUs should be examined first, fixed, maintained, or doubled down on?* Labels are relative to this portfolio. "Kill" means "examine first." It does not mean the SKU loses money.

Cinderhaven is a fictional brand. All data is synthetic.

---

## The Three Dimensions

### 1. Velocity
**What it measures:** Average units sold per store per week (USPW).  
**Direction:** Higher is better.  
**Data source:** `raw.scan_data`, aggregated per SKU across the full data window.

| Score | Threshold |
|-------|-----------|
| 5 | ≥ 13.51 USPW (p75) |
| 4 | ≥ 8.33 USPW (p50) |
| 3 | ≥ 4.36 USPW (p25) |
| 2 | ≥ 2.02 USPW (p10) |
| 1 | < 2.02 USPW |

### 2. Contribution Margin
**What it measures:** Loaded contribution margin as a percentage of gross revenue, after deducting COGS, trade spend, chargebacks, and allocated retailer deductions.  
**Direction:** Higher is better. All Cinderhaven SKUs carry positive loaded margins (31% to 62%); scoring is portfolio-relative, so a low score means thin next to the rest of the portfolio, not unprofitable.  
**Data source:** `public_intermediate.int_loaded_contribution_by_sku`

| Score | Threshold |
|-------|-----------|
| 5 | ≥ 55.64% (p75) |
| 4 | ≥ 51.99% (p50) |
| 3 | ≥ 48.43% (p25) |
| 2 | ≥ 43.52% (p10) |
| 1 | < 43.52% |

**COGS formula (B2B):** `units_ordered × cogs_per_unit`  
(units ordered × cost per unit; units_ordered is already in single units)

### 3. Cannibalization Risk
**What it measures:** Velocity penalty when sibling SKUs (same product line) are co-distributed in the same store. Expressed as the inverted velocity delta: `max(0, -(shared_uspw - solo_uspw) / solo_uspw)`. A value of 0 means no measurable cannibalization.  
**Direction:** Lower is better (inverted scoring).  
**Data source:** `public_intermediate.int_cannibalization_pairs`

**Methodology note:** This is a *proxy* (cross-sectional velocity comparison), not a rigorous difference-in-differences estimate. Store-level authorizations are overwhelmingly concentrated in a single wave at the start of the data window (9,943 of 9,992 authorization events fall in calendar 2023, zero in 2024, and a 49-event tranche in 2025 (span 2023-01-01 to 2025-11-07)), leaving no pre-authorization scan history to serve as a DiD baseline. The proxy compares velocity in stores where a SKU is alone in its product line versus stores where sibling SKUs are also present. SKUs with fewer than 30 solo stores (stores where the SKU is the only one from its product line) are treated as not measured and score 5. Because the p50 threshold is 0.000, no SKU can score 4.

| Score | Threshold |
|-------|-----------|
| 5 | = 0.000 (no signal) |
| 4 | ≤ 0.000 (p50) |
| 3 | ≤ 0.0745 (high) |
| 2 | ≤ 0.2054 (very high) |
| 1 | > 0.2054 |

**In this dataset the cannibalization measure flags no SKU.** The synthetic sales data
has no cannibalization effect built in, and only one SKU (CHP-SC-001, 51 solo stores)
has enough solo stores to measure. The other 49 score 5 by default. The tool therefore
works here as a two-measure score, on velocity and margin. The measure stays in the tool
for real data.

**Why the minimum is 30 solo stores.** It is a common rule of thumb, not a proof. It
replaced a minimum of 3, under which 36 SKUs were measured and 9 were flagged on 5 to 28
solo stores each. None of those 9 drops stood out from random noise. Compared only with
stores of the same retailer and size, the largest drop was 2.8% and four showed no drop.
**The minimum was chosen after seeing the labels.** Moving from 3 to 30 changed them
from 4 kill, 24 review, 16 maintain and 6 double down to 2, 22, 18 and 8.

**The cut-offs.** 0.0745 and 0.2054 are the 75th and 90th percentiles of the 36 SKUs
measured under the old minimum. They decide no label here. `scripts/calibrate.py`
replaces them only when at least 10 SKUs reach the minimum. Recalibrate them on real data.

---

## Shelf Cost (shown, not scored)

Shelf cost = active stores x $400 + one average year of promotion.

- **The $400 per store is an assumption.** It stands in for compliance, data and reset
  work and has no recorded source. It is charged for every SKU in every store and makes
  up 97% of the total.
- **Promotion is one year.** The platform view's "annual" column is the total for the
  whole 2023 to 2025 window. This tool divides it by three.
  If no promotion in the data has a cost, the tool says the cost is not in this data, and shelf
  cost is the store charge alone.
- **Break-even test.** Loaded margin rate x list wholesale price x units per store per
  week x 52, compared with the assumed store cost. Promotion is left out because loaded
  margin already deducts it. SKUs that do not cover the cost: 12 at $400, 8 at $200,
  none at $100.

**Why it is not scored.** As a total, it follows store count and flags SKUs for being
widely sold. Per dollar of sales, its rank correlation with velocity is -0.98, so it
would flag slow sellers twice.

**Why production complexity was dropped.** The old measure (landed cost / MSRP) had a
correlation of -0.96 with loaded margin, so thin-margin SKUs were flagged twice. The
platform holds no ingredient or changeover counts by SKU. Minimum run is set by product
line, and weeks of sales per minimum run again follows velocity.

---

## Threshold Calibration

Velocity and margin thresholds are derived from the actual percentile distribution of each dimension across the 50-SKU portfolio. They are not intuition-based. Because velocity and margin cut-offs are quartiles of the same 50 SKUs, 13 SKUs are flagged on each whatever the line looks like. No fixed velocity hurdle is used: the platform's retailer floors are shares of category sales, which this tool does not hold.

To recalibrate against updated data:
```bash
flyctl proxy 5432:5432 -a cinderhaven-db   # in a separate terminal
python scripts/calibrate.py
```

This overwrites `src/scoring/constants.py` with new percentile values. Recalibrate whenever the underlying data window changes materially.

---

## Quadrant Assignment

Quadrant is determined by counting *red flags* (dimensions that score 2 or below), not by the weighted composite score. The composite score ranks SKUs within quadrants; it does not determine the quadrant.

| Red flag count | Action bucket |
|----------------|---------------|
| 2 or more | **Kill**: examine first |
| Exactly 1 | **Review**: find the weakness and fix it |
| 0, but min score < 4 | **Maintain**: no critical failures; hold and optimize |
| 0, and all scores ≥ 4 | **Double Down**: strong across all dimensions; invest and protect |

**The guard.** A SKU that sells at or above the portfolio's median velocity is never
labeled Kill. With two or more flags it gets Review. This rule was added after the
three-measure result labeled two fast sellers Kill: CHP-PS-002 (17.0 units per store per
week, 43% margin) and CHP-PS-009 (13.8 units, 39% margin). With the 30-store minimum it changes no label.

---

## Weighted Composite Score

The composite score (1 to 5) is computed as:

```
score = Σ(dimension_score × weight)
```

Default weights are equal (one third per dimension). The interactive demo tool at `app/index.html` allows weights to be adjusted per the client's priorities. Adjusting weights re-ranks the composite but does not change action bucket assignments.

---

## Limitations and Caveats

1. **Cannibalization is a proxy.** Cross-sectional comparison is directional, not causal. A positive cannibalization signal may reflect store-mix differences rather than true demand transfer. Rigorous DiD would require a longer pre-authorization window.

2. **Loaded margin excludes the store charge.** It deducts COGS, promotion events, chargebacks and deductions. All 50 SKUs are positive, at 31% to 62%. A score of 1 means a thin margin next to the rest of the portfolio, not a loss.

3. **Thresholds are portfolio-relative.** A SKU that scores 5 on velocity in this portfolio might score 3 in a different brand's portfolio. Thresholds should be recalibrated for each new client engagement.

4. **The $400 store charge is an assumption.** Replace it with the client's own figures before using the break-even test.
