import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from filters import apply_filters

st.set_page_config(page_title="Customer Personality Dashboard", page_icon="📊", layout="wide")

DARK_TEAL = "#1F3A40"
TEAL = "#00796B"
PALE = "#E0F1ED"
CHART_COLORS = [TEAL, DARK_TEAL, "#26998B", "#5B9B92", "#8ABDB4", "#B7D8D2"]

st.markdown("""
<style>
    .stApp { background-color: #F7FAF9; }
    h1, h2, h3 { color: #1F3A40; }
    [data-testid="stMetric"] {
        background: white; border: 1px solid #D6E5E1;
        padding: 14px 16px; border-radius: 12px;
    }
    section[data-testid="stSidebar"] { background-color: #EAF3F1; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    data = pd.read_csv("data/marketing_campaign_cleaned.csv")
    data["Dt_Customer"] = pd.to_datetime(data["Dt_Customer"], errors="coerce")
    spend_cols = ["MntWines", "MntFruits", "MntMeatProducts",
                  "MntFishProducts", "MntSweetProducts", "MntGoldProds"]
    if "Total_Spending" not in data.columns:
        data["Total_Spending"] = data[spend_cols].sum(axis=1)
    return data

data = load_data()
spend_cols = ["MntWines", "MntFruits", "MntMeatProducts",
              "MntFishProducts", "MntSweetProducts", "MntGoldProds"]
spend_labels = ["Wines", "Fruits", "Meat", "Fish", "Sweet", "Gold"]
product_map = dict(zip(spend_labels, spend_cols))

st.title("Customer Personality Analysis")
st.caption("Interactive dashboard | Cleaned customer dataset | Dark teal visual theme")

# Sidebar filters
st.sidebar.header("Dashboard Filters")
if st.sidebar.button("Reset all filters", use_container_width=True):
    for key in ["date_range", "education_filter", "marital_filter",
                "income_filter", "spending_filter", "search_filter"]:
        st.session_state.pop(key, None)
    st.rerun()

min_date = data["Dt_Customer"].min().date()
max_date = data["Dt_Customer"].max().date()
date_range = st.sidebar.date_input(
    "Customer enrollment date range", value=(min_date, max_date),
    min_value=min_date, max_value=max_date, key="date_range"
)
education_options = sorted(data["Education"].dropna().unique().tolist())
marital_options = sorted(data["Marital_Status"].dropna().unique().tolist())
education_filter = st.sidebar.multiselect(
    "Education", education_options, default=education_options, key="education_filter"
)
marital_filter = st.sidebar.multiselect(
    "Marital status", marital_options, default=marital_options, key="marital_filter"
)
income_min, income_max = int(data["Income"].min()), int(data["Income"].max())
income_filter = st.sidebar.slider(
    "Income range", income_min, income_max, (income_min, income_max), key="income_filter"
)
spend_min, spend_max = int(data["Total_Spending"].min()), int(data["Total_Spending"].max())
spending_filter = st.sidebar.slider(
    "Total spending range", spend_min, spend_max, (spend_min, spend_max), key="spending_filter"
)
search_filter = st.sidebar.text_input(
    "Search customer ID / profile", key="search_filter",
    placeholder="Enter ID, education or status"
)

start_date, end_date = (None, None)
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
elif isinstance(date_range, (tuple, list)) and len(date_range) == 1:
    start_date = end_date = date_range[0]

filtered = apply_filters(
    data,
    start_date=start_date,
    end_date=end_date,
    education=education_filter,
    marital_status=marital_filter,
    income_range=income_filter,
    spending_range=spending_filter,
    search_text=search_filter,
)

st.sidebar.caption(f"Showing {len(filtered):,} of {len(data):,} customers")

# KPI cards
c1, c2, c3, c4 = st.columns(4)
c1.metric("Customers", f"{len(filtered):,}")
c2.metric("Average income", f"{filtered['Income'].mean():,.0f}" if len(filtered) else "—")
c3.metric("Average spending", f"{filtered['Total_Spending'].mean():,.0f}" if len(filtered) else "—")
c4.metric("Total spending", f"{filtered['Total_Spending'].sum():,.0f}" if len(filtered) else "—")

if filtered.empty:
    st.warning("No customers match the selected filters. Change or reset the filters.")
    st.stop()

def finish_chart(fig):
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

st.subheader("Customer spending analysis")
left, right = st.columns(2)

with left:
    totals = filtered[spend_cols].sum()
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(spend_labels, totals.values, color=TEAL)
    ax.set_title("Total spending by product type", color=DARK_TEAL, weight="bold")
    ax.set_xlabel("Amount spent")
    ax.set_ylabel("Product type")
    ax.invert_yaxis()
    finish_chart(fig)

with right:
    fig, ax = plt.subplots(figsize=(7, 5))
    if totals.sum() > 0:
        ax.pie(totals.values, labels=spend_labels, autopct="%1.1f%%",
               colors=CHART_COLORS, startangle=90, textprops={"color": DARK_TEAL})
    ax.set_title("Share of spending by product type", color=DARK_TEAL, weight="bold")
    ax.set_xlabel("Product category share")
    ax.set_ylabel("Share of total spending")
    finish_chart(fig)

st.subheader("Income and spending distributions")
left, right = st.columns(2)
with left:
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.histplot(filtered["Income"].dropna(), bins=25, color=TEAL, edgecolor="white", ax=ax)
    ax.set_title("Customer income distribution", color=DARK_TEAL, weight="bold")
    ax.set_xlabel("Income")
    ax.set_ylabel("Number of customers")
    finish_chart(fig)
with right:
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.violinplot(data=filtered, x="Education", y="Total_Spending",
                   color=TEAL, inner="quartile", ax=ax)
    ax.set_title("Spending distribution by education", color=DARK_TEAL, weight="bold")
    ax.set_xlabel("Education")
    ax.set_ylabel("Total spending")
    ax.tick_params(axis="x", rotation=15)
    finish_chart(fig)

st.subheader("Relationships and customer profile")
left, right = st.columns(2)
with left:
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(filtered["Income"], filtered["Total_Spending"],
               color=TEAL, alpha=0.55, edgecolors="none")
    ax.set_title("Income vs total spending", color=DARK_TEAL, weight="bold")
    ax.set_xlabel("Income")
    ax.set_ylabel("Total spending")
    finish_chart(fig)
with right:
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.boxplot(data=filtered, y="Total_Spending", color=TEAL, ax=ax)
    ax.set_title("Spread of total customer spending", color=DARK_TEAL, weight="bold")
    ax.set_xlabel("Customer distribution")
    ax.set_ylabel("Total spending")
    finish_chart(fig)

left, right = st.columns(2)
with left:
    numeric = filtered.select_dtypes(include=np.number)
    corr = numeric.corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, cmap=sns.light_palette(TEAL, as_cmap=True), ax=ax,
                linewidths=.25, cbar_kws={"label": "Correlation"})
    ax.set_title("Correlation heatmap", color=DARK_TEAL, weight="bold")
    ax.set_xlabel("Numerical variables")
    ax.set_ylabel("Numerical variables")
    finish_chart(fig)
with right:
    counts = filtered["Marital_Status"].value_counts()
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.bar(counts.index.astype(str), counts.values, color=TEAL)
    ax.set_title("Customer count by marital status", color=DARK_TEAL, weight="bold")
    ax.set_xlabel("Marital status")
    ax.set_ylabel("Number of customers")
    ax.tick_params(axis="x", rotation=20)
    finish_chart(fig)

st.subheader("Trends over enrollment time")
monthly = (filtered.dropna(subset=["Dt_Customer"])
           .assign(Month=lambda x: x["Dt_Customer"].dt.to_period("M").dt.to_timestamp())
           .groupby("Month")["Total_Spending"].sum().sort_index())
left, right = st.columns(2)
with left:
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(monthly.index, monthly.values, color=TEAL, linewidth=2.5, marker="o", markersize=3)
    ax.set_title("Monthly total spending trend", color=DARK_TEAL, weight="bold")
    ax.set_xlabel("Enrollment month")
    ax.set_ylabel("Total spending")
    ax.tick_params(axis="x", rotation=30)
    finish_chart(fig)
with right:
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.fill_between(monthly.index, monthly.values, color=TEAL, alpha=.35)
    ax.plot(monthly.index, monthly.values, color=DARK_TEAL, linewidth=2)
    ax.set_title("Monthly spending area chart", color=DARK_TEAL, weight="bold")
    ax.set_xlabel("Enrollment month")
    ax.set_ylabel("Total spending")
    ax.tick_params(axis="x", rotation=30)
    finish_chart(fig)

st.divider()
st.subheader("Filtered customer records")
st.dataframe(filtered, use_container_width=True, hide_index=True)
st.download_button(
    "Download filtered customer data (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_customer_personality_data.csv",
    mime="text/csv",
)
st.caption("Source: cleaned Customer Personality Analysis dataset. All charts and KPIs use the same filtered customer records.")
