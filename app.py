"""Superstore BI Dashboard - BIDM Section 5 assignment.

A Streamlit business-intelligence app over the Sample Superstore retail dataset:
sidebar filters, KPI cards, Plotly visuals, an automated insight callout and a
filtered CSV download.
"""

from datetime import timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Superstore BI Dashboard",
    page_icon="📊",
    layout="wide",
)

# ---------------------------------------------------------------------------
# 1. Data loading (relative path + @st.cache_data)
# ---------------------------------------------------------------------------


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load the Sample Superstore dataset shipped inside this repo."""
    df = pd.read_csv("data/superstore-56eb08bd.csv(1).txt")  # relative path
    # Dates are M/D/YYYY or M/D/YY depending on the row; "mixed" handles both.
    df["Order Date"] = pd.to_datetime(
        df["Order Date"], format="mixed", dayfirst=False
    )
    df["Ship Date"] = pd.to_datetime(
        df["Ship Date"], format="mixed", dayfirst=False
    )
    return df


df = load_data()

st.title("📊 Superstore Sales Dashboard")
st.caption(
    "Interactive BI dashboard built on the Sample Superstore retail dataset "
    "(Kaggle). Use the sidebar filters to explore."
)

# ---------------------------------------------------------------------------
# 2. Sidebar filters (4 filters, with empty-state handling)
# ---------------------------------------------------------------------------

st.sidebar.header("Filters")

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

regions = sorted(df["Region"].unique())
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)

categories = sorted(df["Category"].unique())
selected_categories = st.sidebar.multiselect(
    "Category", categories, default=categories
)

segments = sorted(df["Segment"].unique())
selected_segments = st.sidebar.multiselect("Segment", segments, default=segments)

# Empty-state handling: any filter left blank means no rows can match.
if (
    len(date_range) != 2
    or not selected_regions
    or not selected_categories
    or not selected_segments
):
    st.warning(
        "⚠️ No data to show: please pick a complete date range and at least one "
        "value in every sidebar filter.",
        icon="⚠️",
    )
    st.stop()

start_date, end_date = date_range
mask = (
    df["Order Date"].dt.date.between(start_date, end_date)
    & df["Region"].isin(selected_regions)
    & df["Category"].isin(selected_categories)
    & df["Segment"].isin(selected_segments)
)
filtered = df.loc[mask].copy()

if filtered.empty:
    st.warning(
        "⚠️ The current filters match no orders. Widen the date range or add "
        "more filter values.",
        icon="⚠️",
    )
    st.stop()

# ---------------------------------------------------------------------------
# 3. KPI metric cards (5 KPIs, deltas vs the previous period of equal length)
# ---------------------------------------------------------------------------

period_days = (end_date - start_date).days + 1
prev_end = start_date - timedelta(days=1)
prev_start = prev_end - timedelta(days=period_days - 1)
prev_mask = (
    df["Order Date"].dt.date.between(prev_start, prev_end)
    & df["Region"].isin(selected_regions)
    & df["Category"].isin(selected_categories)
    & df["Segment"].isin(selected_segments)
)
prev = df.loc[prev_mask]


def _delta(current: float, previous: float) -> str | None:
    if previous == 0:
        return None
    return f"{(current - previous) / previous:+.1%} vs previous {period_days}d"


sales = filtered["Sales"].sum()
profit = filtered["Profit"].sum()
margin = profit / sales if sales else 0.0
orders = filtered["Order ID"].nunique()
avg_discount = filtered["Discount"].mean()

prev_sales = prev["Sales"].sum()
prev_profit = prev["Profit"].sum()
prev_margin = prev_profit / prev_sales if prev_sales else 0.0
prev_orders = prev["Order ID"].nunique()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", f"${sales:,.0f}", _delta(sales, prev_sales))
c2.metric("Total Profit", f"${profit:,.0f}", _delta(profit, prev_profit))
c3.metric(
    "Profit Margin",
    f"{margin:.1%}",
    None if prev_margin == 0 else f"{margin - prev_margin:+.1%} pts",
)
c4.metric("Orders", f"{orders:,}", _delta(orders, prev_orders))
c5.metric("Avg Discount", f"{avg_discount:.1%}")

# ---------------------------------------------------------------------------
# 4. Plotly visuals (Trend, Comparison, Relationship, Drilldown)
# ---------------------------------------------------------------------------

# 4a. Trend: monthly sales
monthly = (
    filtered.set_index("Order Date")
    .resample("ME")
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    .reset_index()
)
fig_trend = px.line(
    monthly,
    x="Order Date",
    y=["Sales", "Profit"],
    markers=True,
    title="Monthly Sales & Profit Trend",
    labels={"value": "USD", "variable": "Measure"},
)

# 4b. Comparison: sales by sub-category
by_sub = (
    filtered.groupby("Sub-Category", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Quantity=("Quantity", "sum"),
    )
    .sort_values("Sales", ascending=True)
)
fig_bar = px.bar(
    by_sub,
    x="Sales",
    y="Sub-Category",
    color="Profit",
    orientation="h",
    title="Sales by Sub-Category (coloured by Profit)",
    color_continuous_scale="Tealrose",
)

# 4c. Relationship: sales vs profit per sub-category, sized by quantity
fig_scatter = px.scatter(
    by_sub,
    x="Sales",
    y="Profit",
    size="Quantity",
    color="Sub-Category",
    title="Sales vs Profit by Sub-Category (bubble = units sold)",
    labels={"Sales": "Total Sales ($)", "Profit": "Total Profit ($)"},
)

# 4d. Drilldown: Region -> Category -> Sub-Category sunburst
fig_sun = px.sunburst(
    filtered,
    path=["Region", "Category", "Sub-Category"],
    values="Sales",
    title="Sales Drilldown: Region → Category → Sub-Category",
)

left, right = st.columns(2)
left.plotly_chart(fig_trend, width="stretch")
right.plotly_chart(fig_bar, width="stretch")
left.plotly_chart(fig_scatter, width="stretch")
right.plotly_chart(fig_sun, width="stretch")

# ---------------------------------------------------------------------------
# 5. Automated insight callout
# ---------------------------------------------------------------------------

top_sub = by_sub.iloc[-1]
worst_sub = by_sub.sort_values("Profit").iloc[0]
share = top_sub["Sales"] / sales if sales else 0.0
best_region = (
    filtered.groupby("Region")["Profit"].sum().idxmax()
)
insight_lines = [
    f"💡 **{top_sub['Sub-Category']}** leads sales with "
    f"**${top_sub['Sales']:,.0f}** ({share:.0%} of the filtered total).",
    f"**{worst_sub['Sub-Category']}** is the weakest profit line at "
    f"**${worst_sub['Profit']:,.0f}** — worth a discount or pricing review.",
    f"**{best_region}** is the most profitable region under the current "
    "filters.",
]
st.subheader("Automated insights")
for line in insight_lines:
    st.info(line, icon="💡")

# ---------------------------------------------------------------------------
# 6. Filtered CSV download
# ---------------------------------------------------------------------------

st.subheader("Download")
st.download_button(
    label="⬇️ Download filtered data as CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="superstore_filtered.csv",
    mime="text/csv",
)

with st.expander("Preview filtered data"):
    st.dataframe(filtered, width="stretch")
