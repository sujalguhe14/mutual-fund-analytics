# Bluestock Mutual Fund Analytics — Data Dictionary

## 1. `dim_fund` (`clean_fund_master.csv`)
- **Source:** AMFI India Scheme Master
- `amfi_code` (TEXT, PK): Unique AMFI scheme code
- `fund_house` (TEXT): AMC name
- `scheme_name` (TEXT): Official scheme name
- `category` / `sub_category` (TEXT): Fund category and sub-category
- `plan` (TEXT): `Direct` or `Regular`
- `launch_date` (DATE): Scheme launch date (`YYYY-MM-DD`)
- `benchmark` (TEXT): Benchmark index
- `expense_ratio_pct` (REAL): Annual expense ratio (%)
- `exit_load_pct` (REAL): Exit load (%)
- `min_sip_amount` / `min_lumpsum_amount` (INTEGER): Minimum investment amounts (INR)
- `fund_manager` (TEXT): Fund manager name
- `risk_category` / `sebi_category_code` (TEXT): SEBI risk and category codes

## 2. `dim_date` (`dim_date.csv`)
- **Source:** Generated calendar dimension
- `date_id` (INTEGER, PK): Date key (`YYYYMMDD`)
- `date` (DATE): ISO date (`YYYY-MM-DD`)
- `year`, `month`, `quarter`, `is_weekday` (INTEGER): Calendar attributes

## 3. `fact_nav` (`clean_nav.csv`)
- **Source:** `mfapi.in` & AMFI Daily NAV History
- `amfi_code` (TEXT, FK): References `dim_fund(amfi_code)`
- `date` (DATE): Business day NAV date
- `nav` (REAL): Net Asset Value (INR)
- `daily_return_pct` (REAL): Daily return percentage

## 4. `fact_transactions` (`clean_transactions.csv`)
- **Source:** Investor transaction dataset
- `tx_id` (INTEGER, PK): Transaction ID
- `investor_id` (TEXT): Investor identifier
- `transaction_date` (DATE): Transaction date
- `amfi_code` (TEXT, FK): References `dim_fund(amfi_code)`
- `transaction_type` (TEXT): `SIP`, `Lumpsum`, or `Redemption`
- `amount_inr` (INTEGER): Transaction amount in INR
- `state`, `city`, `city_tier` (TEXT): Location and `T30`/`B30` classification
- `age_group`, `gender`, `annual_income_lakh`, `payment_mode`, `kyc_status`: Investor & payment attributes

## 5. `fact_performance` (`clean_performance.csv`)
- **Source:** Computed scheme performance and risk metrics
- `amfi_code` (TEXT, PK/FK): References `dim_fund(amfi_code)`
- `return_1yr_pct`, `return_3yr_pct`, `return_5yr_pct` (REAL): Trailing return metrics
- `benchmark_3yr_pct` (REAL): 3-year benchmark return (%)
- `alpha`, `beta`, `sharpe_ratio`, `sortino_ratio`, `std_dev_ann_pct`, `max_drawdown_pct` (REAL): Risk and return metrics
- `aum_crore` (INTEGER): Scheme AUM (INR Crore)
- `expense_ratio_pct` (REAL): Expense ratio (%)
- `morningstar_rating`, `risk_grade` (INTEGER/TEXT): Rating and risk grade
- `negative_sharpe_flag`, `expense_ratio_valid` (INTEGER): Validation flags

## 6. Supporting Tables
- `fact_portfolio` (`clean_portfolio_holdings.csv`): Scheme equity holdings and sector weights
- `fact_aum` (`clean_aum_by_fund_house.csv`): Fund house AUM over time
- `fact_sip_industry` (`clean_monthly_sip_inflows.csv`): Monthly SIP inflows and YoY growth
- `fact_category_inflows` (`clean_category_inflows.csv`): Category-wise net inflows
- `fact_industry_folios` (`clean_industry_folio_count.csv`): Industry folio counts
- `fact_benchmarks` (`clean_benchmark_indices.csv`): Daily benchmark index closing values