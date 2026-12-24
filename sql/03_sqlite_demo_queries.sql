-- =====================================================================
-- CommercePulse 360 | Analytical SQL Showcase (SQLite / Standard SQL)
-- Open `sql/commercepulse_dw.db` in DB Browser for SQLite (or run via
-- Python sqlite3) to practice real interview SQL patterns on project data.
-- =====================================================================

-- 1. Monthly Revenue, MoM Growth % & Rolling 3-Month Sales (CTEs + Window Functions)
WITH monthly_rev AS (
    SELECT
        SUBSTR(order_date, 1, 7) AS year_month,
        COUNT(DISTINCT order_id) AS orders,
        ROUND(SUM(net_sales), 2) AS net_sales
    FROM vw_non_cancelled
    GROUP BY SUBSTR(order_date, 1, 7)
)
SELECT
    year_month,
    orders,
    net_sales,
    ROUND(
        (net_sales - LAG(net_sales) OVER (ORDER BY year_month)) * 100.0
        / NULLIF(LAG(net_sales) OVER (ORDER BY year_month), 0),
        2
    ) AS mom_growth_pct,
    ROUND(
        SUM(net_sales) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),
        2
    ) AS rolling_3m_sales
FROM monthly_rev
ORDER BY year_month;

-- 2. Regional Actual vs Target Achievement
WITH reg_actual AS (
    SELECT RegionKey, ROUND(SUM(net_sales), 2) AS actual_sales
    FROM vw_non_cancelled
    GROUP BY RegionKey
),
reg_target AS (
    SELECT RegionKey, Region, ROUND(SUM(TargetRevenue), 2) AS target_sales
    FROM Fact_Targets
    GROUP BY RegionKey, Region
)
SELECT
    t.Region,
    a.actual_sales,
    t.target_sales,
    ROUND(a.actual_sales - t.target_sales, 2) AS variance,
    ROUND(a.actual_sales * 100.0 / t.target_sales, 2) AS achievement_pct
FROM reg_target t
JOIN reg_actual a ON t.RegionKey = a.RegionKey
ORDER BY achievement_pct DESC;

-- 3. Carrier x Region SLA & Return Rate (Root-Cause Discovery Query)
SELECT
    r.Region,
    f.carrier,
    COUNT(*) AS delivered_items,
    ROUND(AVG(f.is_on_time) * 100, 2) AS on_time_sla_pct,
    ROUND(AVG(f.is_returned) * 100, 2) AS return_rate_pct,
    ROUND(SUM(f.refund_amount), 2) AS total_refunds
FROM Fact_OrderItems f
JOIN Dim_Region r ON f.RegionKey = r.RegionKey
WHERE f.order_status = 'Delivered'
GROUP BY r.Region, f.carrier
ORDER BY on_time_sla_pct ASC
LIMIT 10;

-- 4. Top 3 SKUs per Category by Net Sales (DENSE_RANK Window Function)
WITH sku_sales AS (
    SELECT
        p.category,
        p.product_id,
        p.product_name,
        ROUND(SUM(f.net_sales), 2) AS net_sales,
        DENSE_RANK() OVER (PARTITION BY p.category ORDER BY SUM(f.net_sales) DESC) AS rnk
    FROM vw_non_cancelled f
    JOIN Dim_Product p ON f.product_id = p.product_id
    GROUP BY p.category, p.product_id, p.product_name
)
SELECT * FROM sku_sales
WHERE rnk <= 3
ORDER BY category, rnk;

-- 5. Simple Customer RFM Snapshot (Quintiles / NTILE)
WITH rfm_base AS (
    SELECT
        customer_id,
        MAX(order_date) AS last_order_date,
        COUNT(DISTINCT order_id) AS frequency,
        ROUND(SUM(net_sales), 2) AS monetary
    FROM vw_non_cancelled
    GROUP BY customer_id
),
rfm_scored AS (
    SELECT
        customer_id,
        last_order_date,
        frequency,
        monetary,
        NTILE(5) OVER (ORDER BY last_order_date ASC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_base
)
SELECT
    r_score + f_score + m_score AS rfm_total_score,
    COUNT(*) AS customers,
    ROUND(AVG(monetary), 2) AS avg_monetary
FROM rfm_scored
GROUP BY r_score + f_score + m_score
ORDER BY rfm_total_score DESC;
