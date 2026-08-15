import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Sales Trend Visualization", layout="wide")
st.title("📈 Sales Trend Visualization")

df = pd.read_csv("sales_data.csv", parse_dates=["Date"])

c1,c2,c3 = st.columns(3)
c1.metric("Total Revenue", f"₹{df.Revenue.sum():,.0f}")
c2.metric("Units Sold", f"{df.Units.sum():,}")
c3.metric("Avg Discount", f"{df.DiscountPct.mean():.1f}%")

monthly = df.groupby("Date", as_index=False)["Revenue"].sum()
st.plotly_chart(px.line(monthly, x="Date", y="Revenue", markers=True,
                        title="Monthly Revenue Trend"), use_container_width=True)

region = df.groupby("Region", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
st.plotly_chart(px.bar(region, x="Region", y="Revenue", title="Revenue by Region"),
                use_container_width=True)

product = df.groupby("Product", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
st.plotly_chart(px.pie(product, names="Product", values="Revenue", title="Revenue Share by Product"),
                use_container_width=True)

st.subheader("Key Insights")
best_region = region.iloc[0]
best_product = product.iloc[0]
st.write(f"- Best region: **{best_region.Region}** with ₹{best_region.Revenue:,.0f} revenue.")
st.write(f"- Best product category: **{best_product.Product}** with ₹{best_product.Revenue:,.0f} revenue.")
st.write("- Use the monthly trend to identify seasonal peaks and investigate sudden drops.")
