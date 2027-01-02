-- SKU Rationalization Framework — Diagnostic Queries
-- Run against Cinderhaven Postgres (flyctl proxy 5432:5432 -a cinderhaven-db)
--
-- These queries support the scoring output in data/cinderhaven_scored.json.
-- Each section answers a specific question a client or analyst would ask.
-- ----------------------------------------------------------------------------


-- ============================================================================
-- 1. PORTFOLIO OVERVIEW
--    Quick counts by action bucket and product line.
-- ============================================================================

WITH scored AS (
    SELECT
        pm.sku,
        pm.product_line,
        -- Velocity
        v.uspw,
        -- Loaded margin
        m.loaded_margin_pct,
        -- Shelf cost (information only; one average year of promotion, or the store charge alone when promotion costs are not in the data)
        s.active_store_count * 400 + COALESCE(s.annual_promo_cost, 0) / 3.0 AS annual_shelf_cost,
        -- Cannibalization (proxy; NULL = fewer than 30 solo stores)
        GREATEST(0, COALESCE(-cp.velocity_delta_pct, 0)) AS cannibalization_risk
    FROM raw.product_master pm
    JOIN (
        SELECT sku, AVG(units_sold) AS uspw
        FROM raw.scan_data
        GROUP BY sku
    ) v ON pm.sku = v.sku
    JOIN public_intermediate.int_loaded_contribution_by_sku m ON pm.sku = m.sku
    JOIN public_intermediate.int_shelf_space_cost_by_sku s ON pm.sku = s.sku
    LEFT JOIN public_intermediate.int_cannibalization_pairs cp
        ON pm.sku = cp.sku AND cp.solo_stores >= 30
)
SELECT
    product_line,
    COUNT(*) AS total_skus,
    ROUND(AVG(uspw)::numeric, 2) AS avg_uspw,
    ROUND(AVG(loaded_margin_pct)::numeric, 2) AS avg_loaded_margin_pct,
    ROUND(AVG(annual_shelf_cost)::numeric, 0) AS avg_shelf_cost
FROM scored
GROUP BY product_line
ORDER BY product_line;


-- ============================================================================
-- 2. KILL CANDIDATES — FULL DETAIL
--    SKUs with 2+ dimensions scoring <= 2 (red flags). Shows which dimensions
--    are failing so each decision can be made on specifics.
-- ============================================================================

WITH dim_scores AS (
    SELECT
        pm.sku,
        pm.product_line,
        -- Velocity score
        CASE
            WHEN v.uspw >= 13.5066 THEN 5
            WHEN v.uspw >= 8.3338 THEN 4
            WHEN v.uspw >= 4.3606 THEN 3
            WHEN v.uspw >= 2.0201 THEN 2
            ELSE 1
        END AS vel_score,
        -- Margin score (higher = better)
        CASE
            WHEN m.loaded_margin_pct >= 0.5564 THEN 5
            WHEN m.loaded_margin_pct >= 0.5199 THEN 4
            WHEN m.loaded_margin_pct >= 0.4843 THEN 3
            WHEN m.loaded_margin_pct >= 0.4352 THEN 2
            ELSE 1
        END AS margin_score,
        -- Cannibalization score (0 = no signal → 5)
        CASE
            WHEN COALESCE(GREATEST(0, -cp.velocity_delta_pct), 0) = 0 THEN 5
            WHEN GREATEST(0, -cp.velocity_delta_pct) <= 0.0000             THEN 4
            WHEN GREATEST(0, -cp.velocity_delta_pct) <= 0.0745             THEN 3
            WHEN GREATEST(0, -cp.velocity_delta_pct) <= 0.2054             THEN 2
            ELSE 1
        END AS cannibal_score,
        -- Raw values
        ROUND(v.uspw::numeric, 2) AS uspw,
        ROUND(m.loaded_margin_pct::numeric, 2) AS loaded_margin_pct,
        ROUND((s.active_store_count * 400 + COALESCE(s.annual_promo_cost, 0) / 3.0)::numeric, 0) AS annual_shelf_cost,
        ROUND(GREATEST(0, COALESCE(-cp.velocity_delta_pct, 0))::numeric, 4) AS cannibal_risk
    FROM raw.product_master pm
    JOIN (SELECT sku, AVG(units_sold) AS uspw FROM raw.scan_data GROUP BY sku) v ON pm.sku = v.sku
    JOIN public_intermediate.int_loaded_contribution_by_sku m ON pm.sku = m.sku
    JOIN public_intermediate.int_shelf_space_cost_by_sku s ON pm.sku = s.sku
    LEFT JOIN public_intermediate.int_cannibalization_pairs cp
        ON pm.sku = cp.sku AND cp.solo_stores >= 30
),
with_counts AS (
    SELECT *,
        (CASE WHEN vel_score       <= 2 THEN 1 ELSE 0 END +
         CASE WHEN margin_score    <= 2 THEN 1 ELSE 0 END +
         CASE WHEN cannibal_score  <= 2 THEN 1 ELSE 0 END) AS red_flags
    FROM dim_scores
)
SELECT
    sku,
    product_line,
    red_flags,
    vel_score,
    margin_score,
    cannibal_score,
    ROUND((vel_score + margin_score + cannibal_score) / 3.0, 2) AS avg_score,
    uspw,
    loaded_margin_pct,
    annual_shelf_cost,
    cannibal_risk
FROM with_counts
WHERE red_flags >= 2
  AND vel_score < 4  -- guard: at or above median velocity is never kill
ORDER BY red_flags DESC, avg_score ASC;


-- ============================================================================
-- 3. REVENUE IMPACT OF KILL CANDIDATES
--    Estimated annual gross revenue and shelf cost for kill-bucket SKUs.
--    Use to quantify the "cost of the long tail."
-- ============================================================================

WITH kill_skus AS (
    -- Paste in the SKU list from query #2 above, or join to a temp table
    -- This version uses the same 2-red-flag threshold inline
    SELECT sku
    FROM (
        SELECT
            pm.sku,
            -- Red flag = score <= 2. Threshold is score >= 3 boundary:
            -- velocity/margin: P25; cannibalization: P75.
            (CASE WHEN v.uspw >= 4.3606 THEN 0 ELSE 1 END +
             CASE WHEN m.loaded_margin_pct >= 0.4843 THEN 0 ELSE 1 END +
             CASE WHEN COALESCE(GREATEST(0,-cp.velocity_delta_pct),0) <= 0.0745 THEN 0 ELSE 1 END
            ) AS red_flags,
            v.uspw
        FROM raw.product_master pm
        JOIN (SELECT sku, AVG(units_sold) AS uspw FROM raw.scan_data GROUP BY sku) v ON pm.sku = v.sku
        JOIN public_intermediate.int_loaded_contribution_by_sku m ON pm.sku = m.sku
        LEFT JOIN public_intermediate.int_cannibalization_pairs cp
            ON pm.sku = cp.sku AND cp.solo_stores >= 30
    ) t
    WHERE red_flags >= 2
      AND uspw < 8.3338  -- guard: velocity p50
)
SELECT
    COUNT(*)                                             AS kill_sku_count,
    ROUND(SUM(m.gross_revenue)::numeric, 0)             AS total_gross_revenue,
    ROUND(SUM(m.loaded_contribution)::numeric, 0)       AS total_loaded_contribution,
    ROUND(SUM(s.active_store_count * 400 + COALESCE(s.annual_promo_cost, 0) / 3.0)::numeric, 0)   AS total_shelf_cost,
    ROUND(AVG(m.loaded_margin_pct)::numeric, 2)         AS avg_loaded_margin_pct
FROM kill_skus k
JOIN public_intermediate.int_loaded_contribution_by_sku m ON k.sku = m.sku
JOIN public_intermediate.int_shelf_space_cost_by_sku s ON k.sku = s.sku;


-- ============================================================================
-- 4. CANNIBALIZATION DETAIL
--    For any SKU with a cannibalization signal, show which product line
--    siblings are co-distributed and how velocity differs.
-- ============================================================================

SELECT
    cp.sku,
    cp.product_line,
    cp.total_distribution_stores,
    cp.solo_stores,
    cp.shared_stores,
    ROUND(cp.solo_uspw::numeric, 3)   AS solo_uspw,
    ROUND(cp.shared_uspw::numeric, 3) AS shared_uspw,
    ROUND(cp.velocity_delta_pct::numeric, 4) AS velocity_delta_pct,
    ROUND(GREATEST(0, -cp.velocity_delta_pct)::numeric, 4) AS cannibalization_risk,
    cp.methodology_note
FROM public_intermediate.int_cannibalization_pairs cp
WHERE cp.solo_stores >= 30
  AND cp.velocity_delta_pct < 0   -- only SKUs with measurable cannibalization signal
ORDER BY cp.velocity_delta_pct ASC;


-- ============================================================================
-- 5. SHELF COST BREAKDOWN
--    Shows what's driving annual shelf cost per SKU: promo spend vs.
--    store-count maintenance proxy.
-- ============================================================================

SELECT
    s.sku,
    s.product_line,
    s.active_store_count,
    -- the view's annual_promo_cost is the three-year window total; NULL means it is not in the data, not $0
    ROUND((s.annual_promo_cost / 3.0)::numeric, 0)  AS annual_promo_cost,
    ROUND(s.maintenance_cost_proxy::numeric, 0)     AS maintenance_cost_proxy,
    ROUND((s.maintenance_cost_proxy + COALESCE(s.annual_promo_cost, 0) / 3.0)::numeric, 0) AS total_shelf_cost
FROM public_intermediate.int_shelf_space_cost_by_sku s
ORDER BY total_shelf_cost DESC;


-- ============================================================================
-- 6. LOADED CONTRIBUTION WATERFALL
--    Revenue → COGS → trade spend → chargebacks → deductions → net.
--    One row per SKU. Use to identify where margin is being destroyed.
-- ============================================================================

SELECT
    m.sku,
    m.product_line,
    ROUND(m.gross_revenue::numeric, 0)                      AS gross_revenue,
    ROUND(m.total_cogs::numeric, 0)                         AS cogs,
    ROUND(m.trade_spend::numeric, 0)                        AS trade_spend,
    ROUND(m.total_chargebacks::numeric, 0)                  AS chargebacks,
    ROUND(m.allocated_deductions::numeric, 0)               AS allocated_deductions,
    ROUND(m.loaded_contribution::numeric, 0)                AS loaded_contribution,
    ROUND(m.loaded_contribution_per_unit::numeric, 4)       AS contribution_per_unit,
    ROUND(m.loaded_margin_pct::numeric, 2)                  AS loaded_margin_pct
FROM public_intermediate.int_loaded_contribution_by_sku m
ORDER BY m.loaded_margin_pct DESC;
