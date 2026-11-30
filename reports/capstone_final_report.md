# Capstone Project I: Mutual Fund Analytics — Executive Report

## 1. Executive Summary
This project builds an end-to-end Mutual Fund Analytics pipeline covering data ingestion, ETL cleaning, relational data warehousing (`bluestock_mf.db`), SQL KPI reporting, Exploratory Data Analysis (EDA), and an interactive Streamlit web dashboard.

- **Universe Covered:** 40 Mutual Fund schemes across major AMCs (`Direct` & `Regular` plans)
- **Historical Depth:** 46,000 business-day NAV records & 8,050 benchmark index observations
- **Investor Activity:** 32,778 transactions across T30 and B30 city tiers (`SIP`, `Lumpsum`, `Redemption`)
- **Portfolio Holdings:** 322 equity stock positions mapped across market sectors

---

## 2. Key Analytical & Fintech Findings
1. **Steady Retail SIP Momentum:** Industry monthly SIP inflows demonstrate consistent upward growth, providing a predictable liquidity cushion compared to lump-sum flows.
2. **Direct vs. Regular Expense Ratio Impact:** Direct plans maintain significantly lower expense ratios (`< 1.0%` for top index/large-cap schemes), directly preserving long-term compounding and net alpha.
3. **Risk-Adjusted Performance (`Sharpe` & `Alpha`):** High trailing 3-year returns alone do not guarantee superior performance; filtering for positive `alpha` alongside strong `sharpe_ratio` separates genuine fund-manager skill from high-beta market exposure.
4. **T30 vs. B30 Adoption:** While T30 metros dominate total transaction value via larger lump-sum tickets, B30 cities show strong participation through systematic SIP tickets.
5. **Sector Concentration:** Equity portfolio holdings cluster heavily around Financial Services, IT, and Energy/Industrials, making sector-level exposure tracking essential for diversification.

---

## 3. Architecture & Deliverables
| Day | Deliverable | Key Files |
| :--- | :--- | :--- |
| **Day 1** | Data Ingestion & Quality Audit | `data_ingestion.py`, `live_nav_fetch.py`, `reports/day1_data_quality_summary.txt` |
| **Day 2** | ETL Pipeline & SQLite Star Schema | `data_cleaning.py`, `sql/schema.sql`, `sql/queries.sql`, `run_sql_queries.py`, `data_dictionary.md` |
| **Day 3** | Exploratory Data Analysis & Visuals | `notebooks/EDA_Analysis.ipynb`, `reports/figures/*.png` |
| **Day 4** | Interactive Streamlit Dashboard | `dashboard/app.py`, `requirements.txt` |
| **Day 5** | Executive Documentation & Release | `README.md`, `reports/capstone_final_report.md` |
