
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analysis import create_database, DB_PATH

st.set_page_config(
    page_title="Automotive Supply Chain Analytics",
    page_icon="🚗",
    layout="wide"
)

# Make sure the SQL database exists
if not DB_PATH.exists():
    create_database()

# Load data from SQLite
with sqlite3.connect(DB_PATH) as connection:
    orders = pd.read_sql_query("SELECT * FROM orders", connection)
    inventory = pd.read_sql_query("SELECT * FROM inventory", connection)

orders["order_date"] = pd.to_datetime(orders["order_date"])
orders["planned_delivery"] = pd.to_datetime(orders["planned_delivery"])
orders["actual_delivery"] = pd.to_datetime(orders["actual_delivery"])

# Dashboard heading
st.title("🚗 Automotive Supply Chain Analytics")
st.caption(
    "Interactive analysis of fictional automotive supply-chain data"
)

st.divider()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

suppliers = sorted(orders["supplier"].unique())

selected_suppliers = st.sidebar.multiselect(
    "Select suppliers",
    suppliers,
    default=suppliers
)

products = sorted(orders["product"].unique())

selected_products = st.sidebar.multiselect(
    "Select products",
    products,
    default=products
)

filtered = orders[
    orders["supplier"].isin(selected_suppliers)
    & orders["product"].isin(selected_products)
].copy()

if filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

# Calculate KPIs
total_orders = len(filtered)

on_time_percentage = (
    filtered["on_time"].sum() / total_orders
) * 100

delayed_orders = (filtered["delay_days"] > 0).sum()

average_delay = filtered.loc[
    filtered["delay_days"] > 0, "delay_days"
].mean()

average_delay = 0 if pd.isna(average_delay) else average_delay

total_value = filtered["order_value_eur"].sum()

# KPI cards
st.subheader("Supply Chain Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Orders", f"{total_orders:,}")
col2.metric("On-Time Delivery", f"{on_time_percentage:.1f}%")
col3.metric("Delayed Orders", f"{delayed_orders:,}")
col4.metric("Order Value", f"€{total_value:,.0f}")

st.caption(
    f"Average delay among delayed orders: {average_delay:.1f} days"
)

st.divider()

# Supplier performance
st.subheader("Supplier Performance")

supplier_stats = (
    filtered.groupby("supplier")
    .agg(
        total_orders=("order_id", "count"),
        on_time_rate=("on_time", "mean"),
        average_delay=("delay_days", "mean"),
        order_value=("order_value_eur", "sum")
    )
    .reset_index()
)

supplier_stats["on_time_rate"] *= 100

fig_supplier = px.bar(
    supplier_stats.sort_values("on_time_rate", ascending=True),
    x="on_time_rate",
    y="supplier",
    orientation="h",
    color="on_time_rate",
    color_continuous_scale="Blues",
    labels={
        "on_time_rate": "On-Time Delivery (%)",
        "supplier": "Supplier"
    },
    title="On-Time Delivery by Supplier"
)

st.plotly_chart(fig_supplier, use_container_width=True)


# Business insights
st.subheader("Business Insights")

best_supplier = supplier_stats.loc[
    supplier_stats["on_time_rate"].idxmax()
]

weakest_supplier = supplier_stats.loc[
    supplier_stats["on_time_rate"].idxmin()
]

insight_col1, insight_col2 = st.columns(2)

with insight_col1:
    st.success(
        f"**Best-performing supplier:** {best_supplier['supplier']}\n\n"
        f"On-time delivery: {best_supplier['on_time_rate']:.1f}%"
    )

with insight_col2:
    st.warning(
        f"**Supplier requiring attention:** {weakest_supplier['supplier']}\n\n"
        f"On-time delivery: {weakest_supplier['on_time_rate']:.1f}%"
    )

st.info(
    "Management recommendation: Review delivery performance, "
    "investigate recurring delays and evaluate supplier reliability "
    "before making procurement decisions."
)

st.divider()

# Monthly order trends
st.subheader("Monthly Order Trends")

filtered["month"] = (
    filtered["order_date"].dt.to_period("M").astype(str)
)

monthly = (
    filtered.groupby("month")
    .agg(
        total_orders=("order_id", "count"),
        order_value=("order_value_eur", "sum")
    )
    .reset_index()
)

fig_monthly = px.line(
    monthly,
    x="month",
    y="total_orders",
    markers=True,
    title="Purchase Orders Over Time",
    labels={
        "month": "Month",
        "total_orders": "Number of Orders"
    }
)

st.plotly_chart(fig_monthly, use_container_width=True)

st.divider()

# Inventory analysis
st.subheader("Inventory Overview")

inv_col1, inv_col2 = st.columns(2)

with inv_col1:
    fig_inventory = px.bar(
        inventory.sort_values("inventory_value_eur", ascending=False),
        x="product",
        y="inventory_value_eur",
        title="Inventory Value by Product",
        labels={
            "product": "Product",
            "inventory_value_eur": "Inventory Value (€)"
        }
    )
    st.plotly_chart(fig_inventory, use_container_width=True)

with inv_col2:
    reorder_items = inventory[
    inventory["reorder_required"] == 1
]

    st.metric("Products Requiring Reorder", len(reorder_items))

    if reorder_items.empty:
        st.success("No products currently below reorder level.")
    else:
        st.warning("The following products are below their reorder levels:")
        st.dataframe(
            reorder_items[
                ["product", "stock_quantity", "reorder_level"]
            ],
            hide_index=True,
            use_container_width=True
        )

st.divider()


# Data quality checks
st.subheader("Data Quality & Validation")

duplicate_orders = orders["order_id"].duplicated().sum()
missing_values = orders.isnull().sum().sum()
invalid_quantities = (orders["quantity"] <= 0).sum()
invalid_values = (orders["order_value_eur"] <= 0).sum()

quality_col1, quality_col2, quality_col3, quality_col4 = st.columns(4)

quality_col1.metric("Duplicate Orders", int(duplicate_orders))
quality_col2.metric("Missing Values", int(missing_values))
quality_col3.metric("Invalid Quantities", int(invalid_quantities))
quality_col4.metric("Invalid Order Values", int(invalid_values))

if (
    duplicate_orders == 0
    and missing_values == 0
    and invalid_quantities == 0
    and invalid_values == 0
):
    st.success("All data quality checks passed!")
else:
    st.warning("Data quality issues detected. Review the source records.")


# Detailed order data
st.subheader("Purchase Order Details")

st.dataframe(
    filtered.sort_values("delay_days", ascending=False),
    use_container_width=True,
    hide_index=True
)

# Download filtered data
csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download filtered order data",
    data=csv,
    file_name="supply_chain_orders.csv",
    mime="text/csv"
)

st.caption(
    "Academic portfolio project | All data is fictional and generated for demonstration."
)
