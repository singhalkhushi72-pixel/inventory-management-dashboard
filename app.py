"""
Inventory Management Dashboard
--------------------------------
A Streamlit dashboard for tracking stock levels, low-stock alerts,
category/supplier performance, and inventory valuation.

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Inventory Management Dashboard",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# Helper Functions
# -----------------------------

def get_text_columns(df: pd.DataFrame):
    """Return columns that hold text, robust across pandas versions."""
    return [
        c for c in df.columns
        if df[c].dtype == object or pd.api.types.is_string_dtype(df[c])
    ]


@st.cache_data
def load_default_data():
    return pd.read_csv("data/sample_inventory.csv")


def compute_inventory_metrics(df: pd.DataFrame, qty_col, reorder_col, price_col) -> pd.DataFrame:
    """Add valuation and stock-status columns."""
    df = df.copy()
    df[qty_col] = pd.to_numeric(df[qty_col], errors="coerce").fillna(0)
    df[reorder_col] = pd.to_numeric(df[reorder_col], errors="coerce").fillna(0)
    df[price_col] = pd.to_numeric(df[price_col], errors="coerce").fillna(0)

    df["Stock Value"] = df[qty_col] * df[price_col]

    def status(row):
        if row[qty_col] <= 0:
            return "Out of Stock"
        elif row[qty_col] <= row[reorder_col]:
            return "Low Stock"
        else:
            return "Healthy"

    df["Stock Status"] = df.apply(status, axis=1)
    return df


# -----------------------------
# Sidebar — Data Input
# -----------------------------
st.sidebar.title("📦 Inventory Dashboard")
st.sidebar.markdown("Upload your own inventory CSV, or explore the sample dataset.")

uploaded_file = st.sidebar.file_uploader("Upload CSV file", type=["csv"])

if uploaded_file is not None:
    df_raw = pd.read_csv(uploaded_file)
    st.sidebar.success(f"Loaded {len(df_raw)} rows from uploaded file.")
else:
    df_raw = load_default_data()
    st.sidebar.info("Using sample dataset. Upload your own CSV to replace it.")

st.sidebar.markdown("---")

# -----------------------------
# Sidebar — Column Mapping
# -----------------------------
all_columns = df_raw.columns.tolist()
text_columns = get_text_columns(df_raw)


def guess_col(candidates, columns):
    for c in candidates:
        if c in columns:
            return columns.index(c)
    return 0


st.sidebar.subheader("Column Mapping")

item_col = st.sidebar.selectbox(
    "Item Name column", options=all_columns,
    index=guess_col(["Item Name", "Item", "Product"], all_columns),
)
category_col = st.sidebar.selectbox(
    "Category column", options=all_columns,
    index=guess_col(["Category"], all_columns),
)
supplier_col = st.sidebar.selectbox(
    "Supplier column", options=all_columns,
    index=guess_col(["Supplier"], all_columns),
)
qty_col = st.sidebar.selectbox(
    "Quantity in Stock column", options=all_columns,
    index=guess_col(["Quantity", "Stock", "Qty"], all_columns),
)
reorder_col = st.sidebar.selectbox(
    "Reorder Level column", options=all_columns,
    index=guess_col(["Reorder Level", "Reorder Point", "Min Stock"], all_columns),
)
price_col = st.sidebar.selectbox(
    "Unit Price column", options=all_columns,
    index=guess_col(["Unit Price", "Price", "Cost"], all_columns),
)

st.sidebar.markdown("---")

# -----------------------------
# Process Data
# -----------------------------
processed_df = compute_inventory_metrics(df_raw, qty_col, reorder_col, price_col)

# -----------------------------
# Sidebar — Filters
# -----------------------------
st.sidebar.subheader("Filters")

categories = ["All"] + sorted(processed_df[category_col].dropna().unique().tolist())
selected_category = st.sidebar.selectbox("Category", categories)

suppliers = ["All"] + sorted(processed_df[supplier_col].dropna().unique().tolist())
selected_supplier = st.sidebar.selectbox("Supplier", suppliers)

status_options = ["All", "Healthy", "Low Stock", "Out of Stock"]
selected_status = st.sidebar.selectbox("Stock Status", status_options)

filtered_df = processed_df.copy()
if selected_category != "All":
    filtered_df = filtered_df[filtered_df[category_col] == selected_category]
if selected_supplier != "All":
    filtered_df = filtered_df[filtered_df[supplier_col] == selected_supplier]
if selected_status != "All":
    filtered_df = filtered_df[filtered_df["Stock Status"] == selected_status]

st.sidebar.markdown("---")
st.sidebar.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

if filtered_df.empty:
    st.warning("No inventory items match the selected filters.")
    st.stop()

# -----------------------------
# Header + KPIs
# -----------------------------
st.title("📦 Inventory Management Dashboard")
st.markdown("Track stock levels, spot low-stock risks, and analyze inventory value by **category** and **supplier**.")

total_items = len(filtered_df)
total_units = filtered_df[qty_col].sum()
total_value = filtered_df["Stock Value"].sum()
low_stock_count = (filtered_df["Stock Status"] == "Low Stock").sum()
out_of_stock_count = (filtered_df["Stock Status"] == "Out of Stock").sum()

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
kpi1.metric("Total SKUs", f"{total_items}")
kpi2.metric("Total Units", f"{int(total_units):,}")
kpi3.metric("Inventory Value", f"₹{total_value:,.0f}")
kpi4.metric("Low Stock Items", f"{low_stock_count}", delta=None)
kpi5.metric("Out of Stock", f"{out_of_stock_count}", delta=None)

st.markdown("---")

# -----------------------------
# Low Stock Alerts
# -----------------------------
st.subheader("🚨 Low Stock & Out of Stock Alerts")

alert_df = filtered_df[filtered_df["Stock Status"].isin(["Low Stock", "Out of Stock"])].sort_values(
    by=qty_col
)

if alert_df.empty:
    st.success("All items are sufficiently stocked. No alerts right now.")
else:
    def highlight_status(val):
        if val == "Out of Stock":
            return "background-color: #e74c3c; color: white;"
        elif val == "Low Stock":
            return "background-color: #f39c12; color: white;"
        return ""

    display_cols = [item_col, category_col, supplier_col, qty_col, reorder_col, price_col, "Stock Value", "Stock Status"]
    try:
        # pandas >= 2.1 uses Styler.map; older pandas uses Styler.applymap
        styled = alert_df[display_cols].style.map(highlight_status, subset=["Stock Status"])
    except AttributeError:
        styled = alert_df[display_cols].style.applymap(highlight_status, subset=["Stock Status"])
    st.dataframe(styled, use_container_width=True)

st.markdown("---")

# -----------------------------
# Charts Row 1: Stock Levels + Status Distribution
# -----------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Stock Levels by Item")
    top_n = st.slider("Show top N items by quantity", 5, min(50, total_items), min(15, total_items))
    stock_chart_df = filtered_df.sort_values(by=qty_col, ascending=False).head(top_n)
    color_map = {"Healthy": "#2ecc71", "Low Stock": "#f39c12", "Out of Stock": "#e74c3c"}
    fig_stock = px.bar(
        stock_chart_df,
        x=item_col,
        y=qty_col,
        color="Stock Status",
        color_discrete_map=color_map,
    )
    fig_stock.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_stock, use_container_width=True)

with col2:
    st.subheader("Stock Status Distribution")
    status_counts = filtered_df["Stock Status"].value_counts().reset_index()
    status_counts.columns = ["Stock Status", "Count"]
    fig_status = px.pie(
        status_counts,
        names="Stock Status",
        values="Count",
        color="Stock Status",
        color_discrete_map=color_map,
        hole=0.45,
    )
    fig_status.update_traces(textinfo="percent+label")
    st.plotly_chart(fig_status, use_container_width=True)

st.markdown("---")

# -----------------------------
# Category Analysis
# -----------------------------
st.subheader(f"📂 Category Analysis — by {category_col}")

col3, col4 = st.columns(2)

with col3:
    cat_value = filtered_df.groupby(category_col)["Stock Value"].sum().reset_index().sort_values(
        by="Stock Value", ascending=False
    )
    fig_cat_value = px.bar(
        cat_value, x=category_col, y="Stock Value",
        color="Stock Value", color_continuous_scale="Blues",
        title="Inventory Value by Category",
    )
    st.plotly_chart(fig_cat_value, use_container_width=True)

with col4:
    cat_qty = filtered_df.groupby(category_col)[qty_col].sum().reset_index().sort_values(
        by=qty_col, ascending=False
    )
    fig_cat_qty = px.bar(
        cat_qty, x=category_col, y=qty_col,
        color=qty_col, color_continuous_scale="Greens",
        title="Total Units by Category",
    )
    st.plotly_chart(fig_cat_qty, use_container_width=True)

st.markdown("---")

# -----------------------------
# Supplier Analysis
# -----------------------------
st.subheader(f"🚚 Supplier Analysis — by {supplier_col}")

col5, col6 = st.columns(2)

with col5:
    supplier_value = filtered_df.groupby(supplier_col)["Stock Value"].sum().reset_index().sort_values(
        by="Stock Value", ascending=False
    )
    fig_supplier_value = px.bar(
        supplier_value, x=supplier_col, y="Stock Value",
        color="Stock Value", color_continuous_scale="Purples",
        title="Inventory Value by Supplier",
    )
    st.plotly_chart(fig_supplier_value, use_container_width=True)

with col6:
    supplier_items = filtered_df.groupby(supplier_col).size().reset_index(name="Item Count").sort_values(
        by="Item Count", ascending=False
    )
    fig_supplier_items = px.bar(
        supplier_items, x=supplier_col, y="Item Count",
        color="Item Count", color_continuous_scale="Oranges",
        title="Number of SKUs by Supplier",
    )
    st.plotly_chart(fig_supplier_items, use_container_width=True)

st.markdown("---")

# -----------------------------
# Inventory Valuation Breakdown (Treemap)
# -----------------------------
st.subheader("💰 Inventory Valuation Breakdown")

treemap_df = filtered_df[filtered_df["Stock Value"] > 0]
if not treemap_df.empty:
    fig_treemap = px.treemap(
        treemap_df,
        path=[category_col, supplier_col, item_col],
        values="Stock Value",
        color="Stock Value",
        color_continuous_scale="RdYlGn",
    )
    fig_treemap.update_layout(margin=dict(t=30, l=10, r=10, b=10))
    st.plotly_chart(fig_treemap, use_container_width=True)
else:
    st.info("No positive-value items to display in the valuation breakdown.")

st.markdown("---")

# -----------------------------
# Full Data Table
# -----------------------------
st.subheader("📋 Full Inventory Table")
st.dataframe(
    filtered_df[[item_col, category_col, supplier_col, qty_col, reorder_col, price_col, "Stock Value", "Stock Status"]]
    .sort_values(by="Stock Value", ascending=False),
    use_container_width=True,
)

# -----------------------------
# Download processed data
# -----------------------------
csv_download = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download Inventory Report as CSV",
    data=csv_download,
    file_name="inventory_report.csv",
    mime="text/csv",
)
