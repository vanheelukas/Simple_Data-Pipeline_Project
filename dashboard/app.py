import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import plotly.express as px

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# =========================
# DATABASE CONNECTION
# =========================
DB_PATH = Path("sql/sales.db")

@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_PATH)

    query = """
    SELECT
        f.order_id,
        d.order_date,
        d.year,
        d.month,
        d.month_name,
        d.weekday,
        p.product,
        p.category,
        c.customer_type,
        r.region,
        f.unit_price,
        f.quantity,
        f.discount,
        f.total_price
    FROM fact_sales f
    JOIN dim_date d ON f.date_id = d.date_id
    JOIN dim_product p ON f.product_id = p.product_id
    JOIN dim_customer c ON f.customer_id = c.customer_id
    JOIN dim_region r ON f.region_id = r.region_id
    """

    df = pd.read_sql(query, conn)
    conn.close()

    df["order_date"] = pd.to_datetime(df["order_date"])
    return df

df = load_data()

# =========================
# SIDEBAR FILTERS
# =========================
st.sidebar.header("🔍 Filters")

year_filter = st.sidebar.multiselect(
    "Year",
    options=sorted(df["year"].unique()),
    default=sorted(df["year"].unique())
)

region_filter = st.sidebar.multiselect(
    "Region",
    options=sorted(df["region"].unique()),
    default=sorted(df["region"].unique())
)

category_filter = st.sidebar.multiselect(
    "Category",
    options=sorted(df["category"].unique()),
    default=sorted(df["category"].unique())
)

customer_type_filter = st.sidebar.multiselect(
    "Customer Type",
    options=sorted(df["customer_type"].unique()),
    default=sorted(df["customer_type"].unique())
)

df_filtered = df[
    (df["year"].isin(year_filter)) &
    (df["region"].isin(region_filter)) &
    (df["category"].isin(category_filter)) &
    (df["customer_type"].isin(customer_type_filter))
]

# =========================
# TITLE
# =========================
st.title("📊 Sales Analytics Dashboard")
st.markdown("End-to-end analytics pipeline using **Python, SQL & Streamlit**")

# =========================
# KPI METRICS
# =========================
total_revenue = df_filtered["total_price"].sum()
total_orders = df_filtered["order_id"].nunique()
total_quantity = df_filtered["quantity"].sum()
avg_order_value = total_revenue / total_orders if total_orders else 0

col1, col2, col3, col4 = st.columns(4)

col1.metric("💰 Total Revenue", f"€{total_revenue:,.0f}")
col2.metric("🧾 Orders", f"{total_orders:,}")
col3.metric("📦 Units Sold", f"{total_quantity:,}")
col4.metric("📊 Avg Order Value", f"€{avg_order_value:,.2f}")

st.divider()

# =========================
# REVENUE OVER TIME
# =========================
revenue_time = (
    df_filtered
    .groupby(["year", "month", "month_name"], as_index=False)
    .agg(revenue=("total_price", "sum"))
    .sort_values(["year", "month"])
)

fig_time = px.line(
    revenue_time,
    x="month_name",
    y="revenue",
    color="year",
    markers=True,
    title="📈 Revenue Over Time"
)

st.plotly_chart(fig_time, use_container_width=True)

# =========================
# REVENUE BY REGION
# =========================
col_left, col_right = st.columns(2)

with col_left:
    revenue_region = (
        df_filtered
        .groupby("region", as_index=False)
        .agg(revenue=("total_price", "sum"))
        .sort_values("revenue", ascending=False)
    )

    fig_region = px.bar(
        revenue_region,
        x="region",
        y="revenue",
        title="🌍 Revenue by Region"
    )

    st.plotly_chart(fig_region, use_container_width=True)

with col_right:
    revenue_category = (
        df_filtered
        .groupby("category", as_index=False)
        .agg(revenue=("total_price", "sum"))
        .sort_values("revenue", ascending=False)
    )

    fig_category = px.pie(
        revenue_category,
        names="category",
        values="revenue",
        title="🧃 Revenue by Category"
    )

    st.plotly_chart(fig_category, use_container_width=True)

# =========================
# TOP PRODUCTS
# =========================
st.subheader("🏆 Top 10 Products")

top_products = (
    df_filtered
    .groupby("product", as_index=False)
    .agg(revenue=("total_price", "sum"))
    .sort_values("revenue", ascending=False)
    .head(10)
)

fig_products = px.bar(
    top_products,
    x="revenue",
    y="product",
    orientation="h",
    title="Top Products by Revenue"
)

st.plotly_chart(fig_products, use_container_width=True)

# =========================
# CUSTOMER TYPE ANALYSIS
# =========================
st.subheader("👥 Customer Type Analysis")

cust_type = (
    df_filtered
    .groupby("customer_type", as_index=False)
    .agg(
        revenue=("total_price", "sum"),
        orders=("order_id", "nunique")
    )
)

fig_customer = px.bar(
    cust_type,
    x="customer_type",
    y="revenue",
    title="Revenue by Customer Type"
)

st.plotly_chart(fig_customer, use_container_width=True)

# =========================
# RAW DATA VIEW
# =========================
with st.expander("📄 View Raw Data"):
    st.dataframe(df_filtered, use_container_width=True)

