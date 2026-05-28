import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


def show_dashboard(df):

    st.title("Retail Orders Dashboard")

    # ================= KPI =================
    total_sales = df["sales"].sum()
    total_profit = df["profit"].sum()
    total_orders = len(df)

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Sales", f"${total_sales:,.0f}")
    col2.metric("Total Profit", f"${total_profit:,.0f}")
    col3.metric("Total Orders", total_orders)

    st.divider()

    # ================= Filters =================
    if "category" in df.columns:
        categories = st.multiselect(
            "Select Category",
            df["category"].unique(),
            default=df["category"].unique()
        )

        df = df[df["category"].isin(categories)]

    # ================= Charts =================

    col1, col2 = st.columns(2)

    # Top Products
    if "product_name" in df.columns:
        top_products = (
            df.groupby("product_name")["sales"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )

        fig1 = px.bar(
            top_products,
            x="product_name",
            y="sales",
            title="Top 10 Products"
        )

        col1.plotly_chart(fig1, use_container_width=True)

    # Sales by Category
    if "category" in df.columns:
        cat_sales = (
            df.groupby("category")["sales"]
            .sum()
            .reset_index()
        )

        fig2 = px.pie(
            cat_sales,
            names="category",
            values="sales",
            title="Sales by Category"
        )

        col2.plotly_chart(fig2, use_container_width=True)

    # ================= Line Chart =================

    if "order_date" in df.columns:

        df["order_date"] = df["order_date"].astype(str)

        sales_over_time = (
            df.groupby("order_date")["sales"]
            .sum()
            .reset_index()
        )

        fig3 = px.line(
            sales_over_time,
            x="order_date",
            y="sales",
            title="Sales Over Time"
        )

        st.plotly_chart(fig3, use_container_width=True)

    # ================= Scatter =================

    if "profit" in df.columns and "sales" in df.columns:

        fig4 = px.scatter(
            df,
            x="sales",
            y="profit",
            color="category" if "category" in df.columns else None,
            title="Sales vs Profit"
        )

        st.plotly_chart(fig4, use_container_width=True)

    # ================= Data Table =================

    with st.expander("Show Raw Data"):
        st.dataframe(df)