# Mutual Fund Analytics — Capstone Project I

An end-to-end fintech data analytics and visualization project analyzing Indian mutual fund schemes, NAV trajectories, SIP inflows, investor demographics (T30/B30), risk-adjusted returns, and portfolio sector allocations.

## Repository Structure
    mutual_fund_analytics/
    ├── dashboard/
    │   └── app.py                      # Interactive 4-tab Streamlit web dashboard
    ├── data/
    │   ├── raw/                        # Raw source datasets
    │   └── processed/                  # Cleaned CSV outputs (10 datasets)
    ├── notebooks/
    │   └── EDA_Analysis.ipynb          # Statistical summaries, anomaly checks & charts
    ├── reports/
    │   ├── figures/                    # Exported high-DPI EDA visualizations
    │   ├── day1_data_quality_summary.txt
    │   ├── day2_sql_query_results.txt
    │   └── capstone_final_report.md
    ├── sql/
    │   ├── schema.sql                  # 11-table SQLite Star Schema DDL
    │   └── queries.sql                 # 10 business & analytical SQL queries
    ├── data_ingestion.py               # Initial data loading & audit
    ├── live_nav_fetch.py               # Live NAV API fetcher
    ├── data_cleaning.py                # ETL cleaning & SQLite database builder
    ├── run_sql_queries.py              # Automated SQL query runner
    ├── data_dictionary.md              # Schema & column definitions
    └── requirements.txt                # Python dependencies

## How to Run Locally

1. Install Dependencies:
   pip install -r requirements.txt

2. Build the SQLite Star Schema (bluestock_mf.db):
   python data_cleaning.py
   python run_sql_queries.py

3. Launch the Interactive Streamlit Dashboard:
   streamlit run dashboard/app.py

## Tech Stack
- Language & Data: Python 3.14, Pandas, NumPy, SQLAlchemy
- Database: SQLite3 (Star Schema: dim_fund, dim_date, fact_nav, fact_transactions, fact_performance, fact_portfolio, fact_aum, fact_sip_industry)
- Visualization & App: Matplotlib, Seaborn, Plotly, Streamlit
