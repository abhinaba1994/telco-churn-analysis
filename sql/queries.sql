-- Telco churn analysis (SQLite). Table: customers (one row per customer).
-- "Monthly revenue lost" = sum of monthlyCharges of customers who churned.

-- Q1. Headline KPIs
SELECT COUNT(*) AS customers,
       SUM(churned) AS churned,
       ROUND(100.0*AVG(churned),1) AS churn_rate_pct,
       ROUND(SUM(monthlyCharges),0) AS monthly_revenue_all,
       ROUND(SUM(CASE WHEN churned=1 THEN monthlyCharges END),0) AS monthly_revenue_lost,
       ROUND(100.0*SUM(CASE WHEN churned=1 THEN monthlyCharges END)/SUM(monthlyCharges),1) AS pct_revenue_lost
FROM customers;

-- Q2. Churn by contract type
SELECT contract, COUNT(*) AS customers, SUM(churned) AS churned,
       ROUND(100.0*AVG(churned),1) AS churn_rate_pct,
       ROUND(SUM(CASE WHEN churned=1 THEN monthlyCharges END),0) AS monthly_revenue_lost
FROM customers GROUP BY contract ORDER BY churn_rate_pct DESC;

-- Q3. Churn by tenure band, with each band's share of all churners (window SUM)
SELECT tenure_band, COUNT(*) AS customers, SUM(churned) AS churned,
       ROUND(100.0*AVG(churned),1) AS churn_rate_pct,
       ROUND(100.0*SUM(churned)/SUM(SUM(churned)) OVER (),1) AS pct_of_all_churners
FROM customers GROUP BY tenure_band ORDER BY MIN(tenure);

-- Q4. Internet service x contract (churn rate, only groups with 100+ customers)
SELECT internetService, contract, COUNT(*) AS customers,
       ROUND(100.0*AVG(churned),1) AS churn_rate_pct
FROM customers GROUP BY internetService, contract
HAVING COUNT(*) >= 100 ORDER BY churn_rate_pct DESC;

-- Q5. Payment method
SELECT paymentMethod, COUNT(*) AS customers, ROUND(100.0*AVG(churned),1) AS churn_rate_pct
FROM customers GROUP BY paymentMethod ORDER BY churn_rate_pct DESC;

-- Q6. Do support add-ons matter? Internet customers only, grouped by add-ons held
SELECT CASE WHEN onlineSecurity='Yes' AND techSupport='Yes' THEN 'Security + Tech support'
            WHEN onlineSecurity='Yes' OR techSupport='Yes' THEN 'One of the two'
            ELSE 'Neither' END AS support_addons,
       COUNT(*) AS customers, ROUND(100.0*AVG(churned),1) AS churn_rate_pct,
       ROUND(AVG(monthlyCharges),1) AS avg_monthly_charge
FROM customers WHERE internetService <> 'No' GROUP BY support_addons ORDER BY churn_rate_pct DESC;

-- Q7. Which segments lose the most revenue? Ranked with a running share (Pareto, window functions)
WITH seg AS (
  SELECT contract, internetService, COUNT(*) AS customers, SUM(churned) AS churned,
         ROUND(100.0*AVG(churned),1) AS churn_rate_pct,
         SUM(CASE WHEN churned=1 THEN monthlyCharges END) AS rev_lost
  FROM customers GROUP BY contract, internetService)
SELECT contract, internetService, customers, churned, churn_rate_pct, ROUND(rev_lost,0) AS monthly_revenue_lost,
       ROUND(100.0*rev_lost/SUM(rev_lost) OVER (),1) AS pct_of_total_lost,
       ROUND(100.0*SUM(rev_lost) OVER (ORDER BY rev_lost DESC)/SUM(rev_lost) OVER (),1) AS cumulative_pct
FROM seg WHERE rev_lost IS NOT NULL ORDER BY rev_lost DESC;

-- Q8. Highest-risk profile: month-to-month, fiber, electronic check, first year
SELECT COUNT(*) AS customers, SUM(churned) AS churned,
       ROUND(100.0*AVG(churned),1) AS churn_rate_pct,
       ROUND(SUM(monthlyCharges),0) AS monthly_revenue,
       ROUND(AVG(monthlyCharges),1) AS avg_monthly_charge
FROM customers
WHERE contract='Month-to-month' AND internetService='Fiber optic'
  AND paymentMethod='Electronic check' AND tenure <= 12;

-- Q9. Scenario: annual revenue protected if churn among month-to-month customers fell by 5, 10 or 15
--     percentage points. Uses this group's average monthly charge. An assumption, not a forecast.
WITH base AS (
  SELECT COUNT(*) AS n, AVG(monthlyCharges) AS avg_rev FROM customers WHERE contract='Month-to-month')
SELECT p.pts AS churn_reduction_pts,
       ROUND(n*p.pts/100.0) AS customers_kept,
       ROUND(n*p.pts/100.0*avg_rev*12,0) AS annual_revenue_protected
FROM base, (SELECT 5 AS pts UNION ALL SELECT 10 UNION ALL SELECT 15) p;
