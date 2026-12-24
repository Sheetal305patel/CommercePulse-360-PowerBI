-- =====================================================================
-- CommercePulse 360 | KPI Reconciliation & Data Quality Audit Queries
-- Compare output of these queries directly against Power BI cards &
-- docs/expected_baseline_metrics.md (target: 0.00% discrepancy).
-- =====================================================================

USE commercepulse_dw;

-- 1. Duplicate Order Audit (Raw vs Deduplicated)
SELECT
    COUNT(*)                   AS raw_order_rows,
    COUNT(DISTINCT order_id)   AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_removed
FROM orders;

-- 2. Null & Status Check
SELECT
    TRIM(order_status) AS normalized_status,
    COUNT(*) AS order_count,
    SUM(CASE WHEN ship_date IS NULL THEN 1 ELSE 0 END) AS null_ship_dates
FROM vw_stg_orders_dedup
GROUP BY TRIM(order_status)
ORDER BY order_count DESC;

-- 3. Headline Revenue, COGS, Freight (Excl. Cancelled)
SELECT
    COUNT(DISTINCT o.order_id)              AS non_cancelled_orders,
    COUNT(*)                                AS line_items,
    ROUND(SUM(oi.gross_sales), 2)           AS gross_sales,
    ROUND(SUM(oi.discount_amount), 2)       AS total_discount,
    ROUND(SUM(oi.net_sales), 2)             AS net_sales,
    ROUND(SUM(oi.cogs), 2)                  AS total_cogs,
    ROUND(SUM(oi.freight_cost), 2)          AS total_freight,
    ROUND(SUM(oi.net_sales) - SUM(oi.cogs), 2) AS gross_profit_pre_refund
FROM vw_stg_order_items oi
INNER JOIN vw_stg_orders_dedup o
    ON oi.order_id = o.order_id
WHERE o.order_status <> 'Cancelled';

-- 4. Year-over-Year Net Sales & Growth %
WITH yearly AS (
    SELECT
        YEAR(o.order_date) AS yr,
        SUM(oi.net_sales)  AS net_sales,
        COUNT(DISTINCT o.order_id) AS orders
    FROM vw_stg_order_items oi
    INNER JOIN vw_stg_orders_dedup o
        ON oi.order_id = o.order_id
    WHERE o.order_status <> 'Cancelled'
    GROUP BY YEAR(o.order_date)
)
SELECT
    yr,
    ROUND(net_sales, 2) AS net_sales,
    orders,
    ROUND(
        (net_sales - LAG(net_sales) OVER (ORDER BY yr))
        / NULLIF(LAG(net_sales) OVER (ORDER BY yr), 0) * 100,
        2
    ) AS yoy_growth_pct
FROM yearly
ORDER BY yr;

-- 5. Category Revenue & Pre-Refund Margin %
SELECT
    p.category,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(oi.net_sales), 2) AS net_sales,
    ROUND(SUM(oi.discount_amount) / NULLIF(SUM(oi.gross_sales), 0) * 100, 2) AS avg_discount_pct,
    ROUND((SUM(oi.net_sales) - SUM(oi.cogs)) / NULLIF(SUM(oi.net_sales), 0) * 100, 2) AS margin_pre_refund_pct
FROM vw_stg_order_items oi
INNER JOIN vw_stg_orders_dedup o ON oi.order_id = o.order_id
INNER JOIN vw_stg_products p ON oi.product_id = p.product_id
WHERE o.order_status <> 'Cancelled'
GROUP BY p.category
ORDER BY net_sales DESC;
