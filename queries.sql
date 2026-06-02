-- =============================================
-- E-Commerce Customer Analytics & Churn Prediction
-- =============================================

-- 1. Overall purchase patterns by category
SELECT 
    p.category,
    COUNT(t.transaction_id) AS total_transactions,
    SUM(t.quantity) AS total_units_sold,
    ROUND(SUM(t.total_amount), 2) AS total_revenue,
    ROUND(AVG(t.total_amount), 2) AS avg_order_value
FROM transactions t
JOIN products p ON t.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;

-- 2. RFM Scoring base query
SELECT 
    c.customer_id,
    c.segment,
    c.region,
    MAX(t.transaction_date) AS last_purchase_date,
    COUNT(t.transaction_id) AS frequency,
    ROUND(SUM(t.total_amount), 2) AS monetary
FROM customers c
JOIN transactions t ON c.customer_id = t.customer_id
GROUP BY c.customer_id, c.segment, c.region
ORDER BY monetary DESC;

-- 3. Churn rate by segment
SELECT 
    segment,
    COUNT(customer_id) AS total_customers,
    SUM(churned) AS churned_customers,
    ROUND(100.0 * SUM(churned) / COUNT(customer_id), 2) AS churn_rate_pct,
    ROUND(AVG(lifetime_value), 2) AS avg_lifetime_value
FROM customers
GROUP BY segment
ORDER BY churn_rate_pct DESC;

-- 4. Churn rate by region
SELECT 
    region,
    COUNT(customer_id) AS total_customers,
    SUM(churned) AS churned_customers,
    ROUND(100.0 * SUM(churned) / COUNT(customer_id), 2) AS churn_rate_pct
FROM customers
GROUP BY region
ORDER BY churn_rate_pct DESC;

-- 5. Customer Lifetime Value by segment
SELECT 
    segment,
    COUNT(customer_id) AS total_customers,
    ROUND(AVG(lifetime_value), 2) AS avg_clv,
    ROUND(MIN(lifetime_value), 2) AS min_clv,
    ROUND(MAX(lifetime_value), 2) AS max_clv
FROM customers
GROUP BY segment
ORDER BY avg_clv DESC;

-- 6. Monthly revenue trend
SELECT 
    strftime('%Y-%m', transaction_date) AS month,
    COUNT(transaction_id) AS total_transactions,
    COUNT(DISTINCT customer_id) AS unique_customers,
    ROUND(SUM(total_amount), 2) AS monthly_revenue,
    ROUND(AVG(total_amount), 2) AS avg_order_value
FROM transactions
GROUP BY month
ORDER BY month ASC;

-- 7. Return rate by category
SELECT 
    p.category,
    COUNT(t.transaction_id) AS total_transactions,
    SUM(t.returned) AS total_returns,
    ROUND(100.0 * SUM(t.returned) / COUNT(t.transaction_id), 2) AS return_rate_pct
FROM transactions t
JOIN products p ON t.product_id = p.product_id
GROUP BY p.category
ORDER BY return_rate_pct DESC;

-- 8. Top 10 highest value customers
SELECT 
    c.customer_id,
    c.customer_name,
    c.segment,
    c.region,
    ROUND(c.lifetime_value, 2) AS lifetime_value,
    c.churned,
    c.days_since_last_purchase
FROM customers c
ORDER BY lifetime_value DESC
LIMIT 10;