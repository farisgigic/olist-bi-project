-- ============================================================
-- Golden Queries: Evaluation Loop (5-10 test queries)
-- These are used to verify the BI Agent's SQL generation accuracy
-- ============================================================

-- GQ1: Total Revenue by Year-Month
-- Expected: Monthly revenue breakdown sorted chronologically
SELECT
    d.year,
    d.month,
    d.month_name,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(f.total_amount) AS total_revenue,
    ROUND(AVG(f.total_amount), 2) AS avg_order_item_value
FROM fact_order_items f
JOIN dim_date d ON f.date_key = d.date_key
JOIN dim_order o ON f.order_key = o.order_key
WHERE o.order_status = 'delivered'
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- GQ2: Top 10 Product Categories by Revenue
-- Expected: Top product categories ranked by total revenue
SELECT
    p.product_category_name_english AS category,
    COUNT(*) AS items_sold,
    SUM(f.total_amount) AS total_revenue,
    ROUND(AVG(f.review_score), 2) AS avg_review_score
FROM fact_order_items f
JOIN dim_product p ON f.product_key = p.product_key
WHERE p.product_category_name_english IS NOT NULL
GROUP BY p.product_category_name_english
ORDER BY total_revenue DESC
LIMIT 10;

-- GQ3: Customer Distribution by State
-- Expected: Number of unique customers per Brazilian state
SELECT
    c.customer_state AS state,
    COUNT(DISTINCT c.customer_id) AS total_customers,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(f.total_amount) AS total_revenue
FROM fact_order_items f
JOIN dim_customer c ON f.customer_key = c.customer_key
JOIN dim_order o ON f.order_key = o.order_key
GROUP BY c.customer_state
ORDER BY total_revenue DESC;

-- GQ4: Average Delivery Time by State
-- Expected: Avg delivery days per customer state for delivered orders
SELECT
    c.customer_state AS state,
    ROUND(AVG(o.delivery_days), 1) AS avg_delivery_days,
    ROUND(AVG(o.estimated_delivery_days), 1) AS avg_estimated_days,
    ROUND(AVG(o.delivery_days - o.estimated_delivery_days), 1) AS avg_delay_days,
    COUNT(*) AS total_deliveries
FROM fact_order_items f
JOIN dim_customer c ON f.customer_key = c.customer_key
JOIN dim_order o ON f.order_key = o.order_key
WHERE o.order_status = 'delivered' AND o.delivery_days IS NOT NULL
GROUP BY c.customer_state
ORDER BY avg_delivery_days DESC;

-- GQ5: Payment Method Analysis
-- Expected: Revenue breakdown by payment type
SELECT
    pt.payment_type,
    COUNT(*) AS transaction_count,
    SUM(f.payment_value) AS total_payment_value,
    ROUND(AVG(f.payment_installments), 1) AS avg_installments
FROM fact_order_items f
JOIN dim_payment_type pt ON f.payment_type_key = pt.payment_type_key
GROUP BY pt.payment_type
ORDER BY total_payment_value DESC;

-- GQ6: Seller Performance - Top 10 Sellers by Revenue
-- Expected: Top sellers with revenue and review metrics
SELECT
    s.seller_id,
    s.seller_city,
    s.seller_state,
    COUNT(*) AS items_sold,
    SUM(f.total_amount) AS total_revenue,
    ROUND(AVG(f.review_score), 2) AS avg_review_score
FROM fact_order_items f
JOIN dim_seller s ON f.seller_key = s.seller_key
GROUP BY s.seller_id, s.seller_city, s.seller_state
ORDER BY total_revenue DESC
LIMIT 10;

-- GQ7: Monthly Revenue Growth Rate
-- Expected: Month-over-month revenue growth percentage
WITH monthly_rev AS (
    SELECT
        d.year,
        d.month,
        SUM(f.total_amount) AS revenue
    FROM fact_order_items f
    JOIN dim_date d ON f.date_key = d.date_key
    JOIN dim_order o ON f.order_key = o.order_key
    WHERE o.order_status = 'delivered'
    GROUP BY d.year, d.month
    ORDER BY d.year, d.month
)
SELECT
    year,
    month,
    revenue,
    LAG(revenue) OVER (ORDER BY year, month) AS prev_month_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY year, month))
        / NULLIF(LAG(revenue) OVER (ORDER BY year, month), 0) * 100, 2
    ) AS growth_rate_pct
FROM monthly_rev;

-- GQ8: Late Delivery Rate by Product Category
-- Expected: Categories with highest late delivery percentage
SELECT
    p.product_category_name_english AS category,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN o.is_late_delivery THEN 1 ELSE 0 END) AS late_deliveries,
    ROUND(
        SUM(CASE WHEN o.is_late_delivery THEN 1 ELSE 0 END)::NUMERIC / COUNT(*) * 100, 2
    ) AS late_delivery_pct
FROM fact_order_items f
JOIN dim_product p ON f.product_key = p.product_key
JOIN dim_order o ON f.order_key = o.order_key
WHERE o.order_status = 'delivered' AND p.product_category_name_english IS NOT NULL
GROUP BY p.product_category_name_english
HAVING COUNT(*) >= 50
ORDER BY late_delivery_pct DESC
LIMIT 10;

-- GQ9: Review Score Distribution
-- Expected: Count and percentage of each review score (1-5)
SELECT
    f.review_score,
    COUNT(*) AS count,
    ROUND(COUNT(*)::NUMERIC / SUM(COUNT(*)) OVER () * 100, 2) AS percentage
FROM fact_order_items f
WHERE f.review_score IS NOT NULL
GROUP BY f.review_score
ORDER BY f.review_score;

-- GQ10: Weekend vs Weekday Sales Comparison
-- Expected: Compare revenue metrics between weekends and weekdays
SELECT
    CASE WHEN d.is_weekend THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(f.total_amount) AS total_revenue,
    ROUND(AVG(f.total_amount), 2) AS avg_item_value,
    ROUND(AVG(f.review_score), 2) AS avg_review
FROM fact_order_items f
JOIN dim_date d ON f.date_key = d.date_key
JOIN dim_order o ON f.order_key = o.order_key
WHERE o.order_status = 'delivered'
GROUP BY CASE WHEN d.is_weekend THEN 'Weekend' ELSE 'Weekday' END;
