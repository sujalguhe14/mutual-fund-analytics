-- 1. Top 5 funds by AUM
SELECT amfi_code, scheme_name, fund_house, category, aum_crore, return_3yr_pct
FROM fact_performance
ORDER BY aum_crore DESC
LIMIT 5;

-- 2. Average NAV per month across schemes (2025)
SELECT substr(date, 1, 7) AS year_month, ROUND(AVG(nav), 2) AS avg_nav
FROM fact_nav
WHERE date LIKE '2025%'
GROUP BY year_month
ORDER BY year_month;

-- 3. Monthly SIP inflow and YoY growth (latest 12 months)
SELECT month, sip_inflow_crore, active_sip_accounts_crore, yoy_growth_pct
FROM fact_sip_industry
ORDER BY month DESC
LIMIT 12;

-- 4. Transaction count and total amount by state
SELECT state, COUNT(*) AS total_tx, SUM(amount_inr) AS total_amount_inr, ROUND(AVG(amount_inr), 2) AS avg_tx_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- 5. Funds with expense_ratio < 1%
SELECT amfi_code, scheme_name, fund_house, plan, expense_ratio_pct, return_3yr_pct
FROM fact_performance
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;

-- 6. T30 vs B30 city tier breakdown by transaction type
SELECT city_tier, transaction_type, COUNT(*) AS tx_count, SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY city_tier, transaction_type
ORDER BY city_tier, total_amount_inr DESC;

-- 7. Top 5 funds by Sharpe Ratio with positive Alpha
SELECT amfi_code, scheme_name, category, sharpe_ratio, alpha, beta
FROM fact_performance
WHERE alpha > 0
ORDER BY sharpe_ratio DESC
LIMIT 5;

-- 8. Portfolio holdings market value by sector
SELECT sector, COUNT(DISTINCT amfi_code) AS funds_holding, ROUND(SUM(market_value_cr), 2) AS total_market_val_cr
FROM fact_portfolio
GROUP BY sector
ORDER BY total_market_val_cr DESC;

-- 9. Latest AMC AUM ranking
SELECT fund_house, aum_lakh_crore, aum_crore, num_schemes
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
ORDER BY aum_crore DESC;

-- 10. Average SIP amount by investor age group
SELECT age_group, COUNT(*) AS sip_count, ROUND(AVG(amount_inr), 2) AS avg_sip_inr, SUM(amount_inr) AS total_sip_inr
FROM fact_transactions
WHERE transaction_type = 'SIP'
GROUP BY age_group
ORDER BY avg_sip_inr DESC;