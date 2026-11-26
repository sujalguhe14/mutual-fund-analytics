import os
import sqlite3
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# Page Config
st.set_page_config(
    page_title="Bluestock Mutual Fund Analytics",
    page_icon="📈",
    layout="wide"
)

# Resolve DB path safely whether run from root or dashboard/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "bluestock_mf.db")


@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_PATH)
    df_fund = pd.read_sql_query("SELECT * FROM dim_fund", conn)
    df_perf = pd.read_sql_query("SELECT * FROM fact_performance", conn)
    df_nav = pd.read_sql_query("SELECT * FROM fact_nav", conn)
    df_sip = pd.read_sql_query("SELECT * FROM fact_sip_industry", conn)
    df_tx = pd.read_sql_query("SELECT * FROM fact_transactions", conn)
    df_port = pd.read_sql_query("SELECT * FROM fact_portfolio", conn)
    conn.close()

    df_nav["date"] = pd.to_datetime(df_nav["date"])
    return df_fund, df_perf, df_nav, df_sip, df_tx, df_port


df_fund, df_perf, df_nav, df_sip, df_tx, df_port = load_data()

# Sidebar Filters
st.sidebar.header("Filter Schemes")
categories = ["All"] + sorted(df_perf["category"].dropna().unique().tolist())
selected_cat = st.sidebar.selectbox("Category", categories)

plans = ["All"] + sorted(df_perf["plan"].dropna().unique().tolist())
selected_plan = st.sidebar.selectbox("Plan Type", plans)

filtered_perf = df_perf.copy()
if selected_cat != "All":
    filtered_perf = filtered_perf[filtered_perf["category"] == selected_cat]
if selected_plan != "All":
    filtered_perf = filtered_perf[filtered_perf["plan"] == selected_plan]

# Header & Top KPIs
st.title("📈 Bluestock Mutual Fund Analytics Dashboard")
st.caption("Capstone Project I | Star Schema Warehouse (`bluestock_mf.db`) + Interactive Visuals")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Filtered Schemes", len(filtered_perf))
col2.metric("Total AUM (INR Cr)", f"{filtered_perf['aum_crore'].sum():,}")
col3.metric("Avg 3Y Return (%)", f"{filtered_perf['return_3yr_pct'].mean():.2f}%")
col4.metric("Avg Sharpe Ratio", f"{filtered_perf['sharpe_ratio'].mean():.2f}")

st.divider()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "1. Market & SIP Overview",
    "2. Scheme & NAV Comparison",
    "3. Interactive SIP Calculator",
    "4. Investor & Sector Insights"
])

# --- TAB 1: MARKET & SIP OVERVIEW ---
with tab1:
    c1, c2 = st.columns(2)

    with c1:
        top_aum = filtered_perf.sort_values("aum_crore", ascending=False).head(10)
        fig_aum = px.bar(
            top_aum,
            x="aum_crore",
            y="scheme_name",
            color="category",
            orientation="h",
            title="Top 10 Schemes by AUM (INR Crore)",
            labels={"aum_crore": "AUM (Crore)", "scheme_name": ""}
        )
        fig_aum.update_layout(yaxis=dict(autorange="reversed"), height=420)
        st.plotly_chart(fig_aum, use_container_width=True)

    with c2:
        sip_sorted = df_sip.sort_values("month")
        fig_sip = px.line(
            sip_sorted,
            x="month",
            y="sip_inflow_crore",
            markers=True,
            title="Monthly Industry SIP Inflows (INR Crore)",
            labels={"month": "Month", "sip_inflow_crore": "SIP Inflow (Crore)"}
        )
        fig_sip.update_layout(height=420)
        st.plotly_chart(fig_sip, use_container_width=True)

    fig_risk = px.scatter(
        filtered_perf,
        x="std_dev_ann_pct",
        y="return_3yr_pct",
        size="aum_crore",
        color="sharpe_ratio",
        hover_name="scheme_name",
        color_continuous_scale="Viridis",
        title="Risk vs. 3-Year Return (Bubble Size = AUM, Color = Sharpe Ratio)",
        labels={
            "std_dev_ann_pct": "Annualized Volatility / Std Dev (%)",
            "return_3yr_pct": "3-Year Return (%)"
        }
    )
    st.plotly_chart(fig_risk, use_container_width=True)

# --- TAB 2: SCHEME & NAV COMPARISON ---
with tab2:
    scheme_list = sorted(filtered_perf["scheme_name"].unique().tolist())
    default_schemes = scheme_list[:3] if len(scheme_list) >= 3 else scheme_list
    selected_schemes = st.multiselect("Select Schemes to Compare NAV Trends", scheme_list, default=default_schemes)

    if selected_schemes:
        selected_codes = df_perf[df_perf["scheme_name"].isin(selected_schemes)][["amfi_code", "scheme_name"]]
        nav_sub = df_nav.merge(selected_codes, on="amfi_code")

        fig_nav = px.line(
            nav_sub,
            x="date",
            y="nav",
            color="scheme_name",
            title="Historical NAV Trajectory",
            labels={"date": "Date", "nav": "NAV (INR)", "scheme_name": "Scheme"}
        )
        st.plotly_chart(fig_nav, use_container_width=True)

        st.subheader("Selected Scheme Fundamentals & Risk Metrics")
        comp_cols = [
            "scheme_name", "fund_house", "category", "plan",
            "aum_crore", "expense_ratio_pct", "return_1yr_pct",
            "return_3yr_pct", "alpha", "beta", "sharpe_ratio", "morningstar_rating"
        ]
        st.dataframe(
            filtered_perf[filtered_perf["scheme_name"].isin(selected_schemes)][comp_cols],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Select at least one scheme above to view NAV trends.")

# --- TAB 3: INTERACTIVE SIP CALCULATOR ---
with tab3:
    st.subheader("SIP Wealth Projection Simulator")
    sc1, sc2, sc3 = st.columns(3)
    monthly_sip = sc1.slider("Monthly SIP Amount (INR)", min_value=500, max_value=100000, value=10000, step=500)
    years = sc2.slider("Investment Horizon (Years)", min_value=1, max_value=30, value=10)
    exp_return = sc3.slider("Expected Annual Return (%)", min_value=6.0, max_value=20.0, value=12.0, step=0.5)

    r = (exp_return / 100) / 12
    months = np.arange(1, years * 12 + 1)
    invested = monthly_sip * months
    corpus = monthly_sip * (((1 + r) ** months - 1) / r) * (1 + r)

    total_invested = invested[-1]
    est_wealth = corpus[-1]
    est_gains = est_wealth - total_invested

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Invested", f"₹{total_invested:,.0f}")
    m2.metric("Estimated Wealth Gains", f"₹{est_gains:,.0f}")
    m3.metric("Projected Corpus", f"₹{est_wealth:,.0f}")

    sip_df = pd.DataFrame({
        "Year": months / 12,
        "Invested Amount (INR)": invested,
        "Projected Corpus (INR)": corpus
    })
    fig_calc = px.area(
        sip_df,
        x="Year",
        y=["Projected Corpus (INR)", "Invested Amount (INR)"],
        title="SIP Compounding Curve Over Time"
    )
    st.plotly_chart(fig_calc, use_container_width=True)

# --- TAB 4: INVESTOR & SECTOR INSIGHTS ---
with tab4:
    ic1, ic2 = st.columns(2)

    with ic1:
        tier_df = df_tx.groupby(["city_tier", "transaction_type"], as_index=False)["amount_inr"].sum()
        fig_tier = px.bar(
            tier_df,
            x="city_tier",
            y="amount_inr",
            color="transaction_type",
            barmode="group",
            title="Transaction Volume (INR) by City Tier (T30 vs B30)",
            labels={"city_tier": "City Tier", "amount_inr": "Total Amount (INR)"}
        )
        st.plotly_chart(fig_tier, use_container_width=True)

    with ic2:
        sec_df = df_port.groupby("sector", as_index=False)["market_value_cr"].sum().sort_values("market_value_cr", ascending=False)
        fig_sec = px.pie(
            sec_df,
            names="sector",
            values="market_value_cr",
            hole=0.4,
            title="Portfolio Holdings Allocation by Sector"
        )
        st.plotly_chart(fig_sec, use_container_width=True)
