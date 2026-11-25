import os
import sqlite3
import pandas as pd
import numpy as np
from sqlalchemy import create_engine

os.makedirs("data/processed", exist_ok=True)
os.makedirs("sql", exist_ok=True)

print("Starting Day 2 Data Cleaning & SQLite Pipeline...\n" + "=" * 60)

# 1. Clean fund_master01.csv
fm = pd.read_csv("data/raw/fund_master01.csv")
fm.drop_duplicates(subset=["amfi_code"], inplace=True)
fm["amfi_code"] = fm["amfi_code"].astype(str).str.strip()
fm["fund_house"] = fm["fund_house"].str.strip()
fm["scheme_name"] = fm["scheme_name"].str.strip()
fm["launch_date"] = pd.to_datetime(fm["launch_date"]).dt.strftime("%Y-%m-%d")
fm.to_csv("data/processed/clean_fund_master.csv", index=False)
print(f"[1/10] clean_fund_master.csv saved: {fm.shape}")

# 2. Clean nav_hist02.csv (parse dates, sort, forward-fill missing holidays, remove duplicates, validate NAV > 0)
nav = pd.read_csv("data/raw/nav_hist02.csv")
nav["amfi_code"] = nav["amfi_code"].astype(str).str.strip()
nav["date"] = pd.to_datetime(nav["date"])
nav = nav[nav["nav"] > 0].drop_duplicates(subset=["amfi_code", "date"])
nav.sort_values(["amfi_code", "date"], inplace=True)

# Reindex each fund across full business day calendar and forward-fill holidays
all_dates = pd.date_range(nav["date"].min(), nav["date"].max(), freq="B")
filled_frames = []
for code, grp in nav.groupby("amfi_code"):
    g = grp.set_index("date").reindex(all_dates)
    g["amfi_code"] = code
    g["nav"] = g["nav"].ffill().bfill()
    g.index.name = "date"
    filled_frames.append(g.reset_index())

clean_nav = pd.concat(filled_frames, ignore_index=True)
clean_nav["daily_return_pct"] = clean_nav.groupby("amfi_code")["nav"].pct_change() * 100
clean_nav["daily_return_pct"] = clean_nav["daily_return_pct"].fillna(0.0).round(4)
clean_nav["date"] = clean_nav["date"].dt.strftime("%Y-%m-%d")
clean_nav.to_csv("data/processed/clean_nav.csv", index=False)
print(f"[2/10] clean_nav.csv saved: {clean_nav.shape}")

# 3. Clean aumbyfundhouse03.csv
aum = pd.read_csv("data/raw/aumbyfundhouse03.csv").drop_duplicates()
aum["date"] = pd.to_datetime(aum["date"]).dt.strftime("%Y-%m-%d")
aum["fund_house"] = aum["fund_house"].str.strip()
aum.to_csv("data/processed/clean_aum_by_fund_house.csv", index=False)
print(f"[3/10] clean_aum_by_fund_house.csv saved: {aum.shape}")

# 4. Clean monthly_sip_inflows04.csv (fill initial 12 NaN YoY growth values with 0.0 or flag)
sip = pd.read_csv("data/raw/monthly_sip_inflows04.csv").drop_duplicates(subset=["month"])
sip["yoy_growth_pct"] = sip["yoy_growth_pct"].fillna(0.0)
sip.to_csv("data/processed/clean_monthly_sip_inflows.csv", index=False)
print(f"[4/10] clean_monthly_sip_inflows.csv saved: {sip.shape}")

# 5. Clean category_inflows05.csv
cat_inf = pd.read_csv("data/raw/category_inflows05.csv").drop_duplicates()
cat_inf["category"] = cat_inf["category"].str.strip()
cat_inf.to_csv("data/processed/clean_category_inflows.csv", index=False)
print(f"[5/10] clean_category_inflows.csv saved: {cat_inf.shape}")

# 6. Clean industry_folio_count06.csv
folios = pd.read_csv("data/raw/industry_folio_count06.csv").drop_duplicates(subset=["month"])
folios.to_csv("data/processed/clean_industry_folio_count.csv", index=False)
print(f"[6/10] clean_industry_folio_count.csv saved: {folios.shape}")

# 7. Clean scheme_performance07.csv (validate numeric returns, flag negative Sharpe, check expense ratio 0.1-2.5%)
perf = pd.read_csv("data/raw/scheme_performance07.csv").drop_duplicates(subset=["amfi_code"])
perf["amfi_code"] = perf["amfi_code"].astype(str).str.strip()
num_cols = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "sharpe_ratio", "expense_ratio_pct"]
for col in num_cols:
    perf[col] = pd.to_numeric(perf[col], errors="coerce")
perf["negative_sharpe_flag"] = perf["sharpe_ratio"] < 0
perf["expense_ratio_valid"] = perf["expense_ratio_pct"].between(0.1, 2.5)
perf.to_csv("data/processed/clean_performance.csv", index=False)
print(f"[7/10] clean_performance.csv saved: {perf.shape}")

# 8. Clean investor_transactions08.csv (standardise tx type, amount > 0, KYC check, fix dates)
tx = pd.read_csv("data/raw/investor_transactions08.csv").drop_duplicates()
tx["amfi_code"] = tx["amfi_code"].astype(str).str.strip()
tx["transaction_type"] = tx["transaction_type"].str.strip().str.title()
tx["transaction_type"] = tx["transaction_type"].replace({"Sip": "SIP"})
tx = tx[tx["amount_inr"] > 0]
tx["kyc_status"] = tx["kyc_status"].str.strip().str.title()
tx["transaction_date"] = pd.to_datetime(tx["transaction_date"]).dt.strftime("%Y-%m-%d")
tx.insert(0, "tx_id", range(1, len(tx) + 1))
tx.to_csv("data/processed/clean_transactions.csv", index=False)
print(f"[8/10] clean_transactions.csv saved: {tx.shape}")

# 9. Clean portfolio_holdings09.csv
holdings = pd.read_csv("data/raw/portfolio_holdings09.csv").drop_duplicates()
holdings["amfi_code"] = holdings["amfi_code"].astype(str).str.strip()
holdings["portfolio_date"] = pd.to_datetime(holdings["portfolio_date"]).dt.strftime("%Y-%m-%d")
holdings.to_csv("data/processed/clean_portfolio_holdings.csv", index=False)
print(f"[9/10] clean_portfolio_holdings.csv saved: {holdings.shape}")

# 10. Clean benchmark_indices10.csv
bench = pd.read_csv("data/raw/benchmark_indices10.csv").drop_duplicates(subset=["date", "index_name"])
bench["date"] = pd.to_datetime(bench["date"]).dt.strftime("%Y-%m-%d")
bench.to_csv("data/processed/clean_benchmark_indices.csv", index=False)
print(f"[10/10] clean_benchmark_indices.csv saved: {bench.shape}")

# Build dim_date table from all unique dates across NAV, transactions, and benchmarks
unique_dates = pd.to_datetime(
    pd.concat([clean_nav["date"], tx["transaction_date"], bench["date"]]).unique()
).sort_values()
dim_date = pd.DataFrame({
    "date_id": unique_dates.strftime("%Y%m%d").astype(int),
    "date": unique_dates.strftime("%Y-%m-%d"),
    "year": unique_dates.year,
    "month": unique_dates.month,
    "quarter": unique_dates.quarter,
    "is_weekday": (unique_dates.weekday < 5).astype(int)
})
dim_date.to_csv("data/processed/dim_date.csv", index=False)

# Load into SQLite database using SQLAlchemy
db_path = "bluestock_mf.db"
if os.path.exists(db_path):
    os.remove(db_path)

with open("sql/schema.sql", "r") as f:
    schema_sql = f.read()

conn = sqlite3.connect(db_path)
conn.executescript(schema_sql)
conn.commit()
conn.close()

engine = create_engine(f"sqlite:///{db_path}")
fm.to_sql("dim_fund", engine, if_exists="append", index=False)
dim_date.to_sql("dim_date", engine, if_exists="append", index=False)
clean_nav.to_sql("fact_nav", engine, if_exists="append", index=False, chunksize=5000)
tx.to_sql("fact_transactions", engine, if_exists="append", index=False, chunksize=5000)
perf.to_sql("fact_performance", engine, if_exists="append", index=False)
holdings.to_sql("fact_portfolio", engine, if_exists="append", index=False)
aum.to_sql("fact_aum", engine, if_exists="append", index=False)
sip.to_sql("fact_sip_industry", engine, if_exists="append", index=False)
cat_inf.to_sql("fact_category_inflows", engine, if_exists="append", index=False)
folios.to_sql("fact_industry_folios", engine, if_exists="append", index=False)
bench.to_sql("fact_benchmarks", engine, if_exists="append", index=False, chunksize=5000)

print("\nAll tables successfully loaded into bluestock_mf.db!")