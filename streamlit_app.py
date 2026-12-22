import streamlit as st
import sqlite3
import pandas as pd

st.set_page_config(
    page_title="GreenLeaf Grocers Dashboard",
    page_icon="🌿",
    layout="wide"
)

st.title("🌿 GreenLeaf Grocers")
st.subheader("Inventory & Sales Analytics Dashboard")

conn = sqlite3.connect("database/greenleaf.db")

products = pd.read_sql_query("SELECT * FROM products", conn)
sales = pd.read_sql_query("SELECT * FROM sales", conn)

conn.close()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Products", len(products))

with col2:
    st.metric("Total Stock Units", int(products["stock_qty"].sum()))

with col3:
    st.metric(
        "Inventory Value",
        f"₹{(products['unit_price'] * products['stock_qty']).sum():,.2f}"
    )

st.subheader("📦 Product Inventory")
st.dataframe(products, use_container_width=True)

st.subheader("💰 Sales Records")
st.dataframe(sales, use_container_width=True)

st.subheader("📊 Product Stock Chart")
st.bar_chart(products.set_index("name")["stock_qty"])