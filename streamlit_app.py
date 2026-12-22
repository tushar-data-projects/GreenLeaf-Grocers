import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="GreenLeaf Grocers Dashboard",
    page_icon="🌿",
    layout="wide"
)

st.title("🌿 GreenLeaf Grocers")
st.subheader("Inventory & Sales Analytics Dashboard")
st.caption("Public Demo Dashboard | Sample Data")

products = pd.DataFrame({
    "name": ["Rice", "Milk", "Sugar", "Bread", "Cooking Oil",
             "Tea", "Biscuits", "Salt", "Coffee"],
    "category": ["Grains", "Dairy", "Essentials", "Bakery",
                 "Essentials", "Beverages", "Snacks",
                 "Essentials", "Beverages"],
    "unit_price": [65, 30, 45, 40, 150, 120, 25, 20, 210],
    "stock_qty": [115, 50, 80, 30, 40, 30, 57, 50, 27]
})

sales = pd.DataFrame({
    "Sale ID": [1, 2, 3, 4, 5],
    "Product": ["Rice", "Milk", "Sugar", "Biscuits", "Coffee"],
    "Quantity": [2, 3, 2, 3, 1],
    "Total Amount (₹)": [130, 90, 90, 75, 210]
})

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Products", len(products))

with col2:
    st.metric("Total Stock Units", int(products["stock_qty"].sum()))

with col3:
    inventory_value = (
        products["unit_price"] * products["stock_qty"]
    ).sum()
    st.metric("Inventory Value", f"₹{inventory_value:,.2f}")

st.subheader("📦 Product Inventory")
st.dataframe(products, use_container_width=True)

st.subheader("💰 Sample Sales Records")
st.dataframe(sales, use_container_width=True)

st.subheader("📊 Product Stock Chart")
st.bar_chart(products.set_index("name")["stock_qty"])

st.success("GreenLeaf Grocers Public Demo Dashboard is running!")
