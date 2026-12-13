-- 1) Funnel stages: distinct sessions and stage conversion
WITH stage_counts AS (
  SELECT event_type, COUNT(DISTINCT session_id) AS sessions
  FROM events
  WHERE event_type IN ('product_view','add_to_cart','checkout_started','purchase')
  GROUP BY event_type
), ordered AS (
  SELECT *, LAG(sessions) OVER (ORDER BY CASE event_type
    WHEN 'product_view' THEN 1 WHEN 'add_to_cart' THEN 2
    WHEN 'checkout_started' THEN 3 WHEN 'purchase' THEN 4 END) AS previous_stage
  FROM stage_counts
)
SELECT event_type, sessions,
       ROUND(100.0 * sessions / NULLIF(previous_stage,0),2) AS conversion_from_previous_pct,
       ROUND(100.0 * (previous_stage-sessions) / NULLIF(previous_stage,0),2) AS dropoff_pct
FROM ordered ORDER BY CASE event_type WHEN 'product_view' THEN 1 WHEN 'add_to_cart' THEN 2 WHEN 'checkout_started' THEN 3 ELSE 4 END;

-- 2) RFM metrics and quintile scores
WITH rfm AS (
 SELECT c.customer_id,
        CURRENT_DATE - MAX(o.order_date::date) AS recency_days,
        COUNT(DISTINCT o.order_id) AS frequency,
        SUM(o.order_value) AS monetary
 FROM customers c LEFT JOIN orders o ON c.customer_id=o.customer_id AND o.status='completed'
 GROUP BY c.customer_id
)
SELECT *, NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
          NTILE(5) OVER (ORDER BY frequency) AS f_score,
          NTILE(5) OVER (ORDER BY monetary) AS m_score
FROM rfm;

-- 3) Monthly cohort retention
WITH first_purchase AS (
 SELECT customer_id, DATE_TRUNC('month', MIN(order_date)) AS cohort_month
 FROM orders WHERE status='completed' GROUP BY customer_id
), activity AS (
 SELECT o.customer_id, f.cohort_month, DATE_TRUNC('month',o.order_date) AS activity_month,
        ((EXTRACT(YEAR FROM DATE_TRUNC('month',o.order_date))-EXTRACT(YEAR FROM f.cohort_month))*12 +
         (EXTRACT(MONTH FROM DATE_TRUNC('month',o.order_date))-EXTRACT(MONTH FROM f.cohort_month)))::int AS cohort_age
 FROM orders o JOIN first_purchase f USING(customer_id) WHERE o.status='completed'
), cohort_counts AS (
 SELECT cohort_month, cohort_age, COUNT(DISTINCT customer_id) AS active_customers
 FROM activity GROUP BY cohort_month, cohort_age
), cohort_sizes AS (
 SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_size FROM first_purchase GROUP BY cohort_month
)
SELECT cc.cohort_month, cc.cohort_age, cc.active_customers, cs.cohort_size,
       ROUND(100.0*cc.active_customers/cs.cohort_size,2) AS retention_pct
FROM cohort_counts cc JOIN cohort_sizes cs USING(cohort_month)
ORDER BY cc.cohort_month, cc.cohort_age;

-- 4) Customers inactive for 90+ days (change threshold to suit business)
WITH last_order AS (
 SELECT customer_id, MAX(order_date) AS last_purchase, COUNT(*) AS completed_orders, SUM(order_value) AS lifetime_revenue
 FROM orders WHERE status='completed' GROUP BY customer_id
)
SELECT c.customer_id, c.channel, c.region, lo.last_purchase,
       CURRENT_DATE - lo.last_purchase::date AS days_since_purchase,
       COALESCE(lo.completed_orders,0) AS completed_orders,
       COALESCE(lo.lifetime_revenue,0) AS lifetime_revenue,
       CASE WHEN lo.last_purchase IS NULL OR CURRENT_DATE-lo.last_purchase::date >= 90 THEN 'Inactive'
            WHEN CURRENT_DATE-lo.last_purchase::date >= 63 THEN 'At Risk' ELSE 'Active' END AS churn_status
FROM customers c LEFT JOIN last_order lo USING(customer_id);

-- 5) Revenue and repeat customers by acquisition channel
SELECT c.channel, COUNT(DISTINCT o.customer_id) AS buyers,
       COUNT(DISTINCT o.order_id) AS orders, SUM(o.order_value) AS revenue,
       COUNT(DISTINCT CASE WHEN customer_orders.order_count > 1 THEN o.customer_id END) AS repeat_buyers
FROM customers c JOIN orders o USING(customer_id)
JOIN (SELECT customer_id, COUNT(*) AS order_count FROM orders WHERE status='completed' GROUP BY customer_id) customer_orders USING(customer_id)
WHERE o.status='completed' GROUP BY c.channel ORDER BY revenue DESC;
