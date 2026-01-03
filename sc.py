import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Supply Chain Analytics Dashboard",
    page_icon="📦",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
.main {
    background-color: #0E1117;
}
.metric-label {
    color: #AAB1B7;
}
</style>
""", unsafe_allow_html=True)

# ---------------- TITLE SECTION ----------------
st.title("📦 Supply Chain Analytics Dashboard")
st.subheader("Data-Driven Insights for Smarter Operations")

st.markdown("""
This dashboard provides **end-to-end visibility** into the supply chain,  
helping decision-makers **reduce cost, improve delivery performance, and optimize inventory**.
""")

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    df = pd.read_csv("supply_chain_data.csv")
    # Rename columns to simpler names for plotting
    df = df.rename(columns={
        "Product type": "Product_Type",
        "Number of products sold": "Units_Sold",
        "Revenue generated": "Revenue",
        "Lead times": "Lead_Time",
        "Manufacturing lead time": "Mfg_Lead_Time",
        "Supplier name": "Supplier",
        "Location": "Region",
        "Costs": "Total_Cost"
    })
    return df

df = load_data()

# ---------------- SIDEBAR FILTERS ----------------
st.sidebar.header("🔧 Filters")

product_filter = st.sidebar.multiselect(
    "Product Type",
    options=sorted(df["Product_Type"].unique()),
    default=sorted(df["Product_Type"].unique())
)

region_filter = st.sidebar.multiselect(
    "Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

supplier_filter = st.sidebar.multiselect(
    "Supplier",
    options=sorted(df["Supplier"].unique()),
    default=sorted(df["Supplier"].unique())
)

df_filtered = df[
    df["Product_Type"].isin(product_filter) &
    df["Region"].isin(region_filter) &
    df["Supplier"].isin(supplier_filter)
]

# ---------------- KPI SECTION ----------------
st.markdown("### 🔍 Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

total_orders = df_filtered.shape[0]
total_revenue = df_filtered["Revenue"].sum()
avg_lead_time = df_filtered["Lead_Time"].mean()
avg_cost = df_filtered["Total_Cost"].mean()

col1.metric("📦 Total SKUs", f"{total_orders}")
col2.metric("💰 Total Revenue", f"₹{total_revenue:,.0f}")
col3.metric("⏱ Avg Lead Time", f"{avg_lead_time:.1f} Days")
col4.metric("📉 Avg Logistics Cost", f"₹{avg_cost:,.0f}")

# ---------------- REVENUE & DEMAND ANALYSIS ----------------
st.markdown("### 📈 Revenue & Demand by Product")

tab1, tab2 = st.tabs(["By Product Type", "By Supplier"])

with tab1:
    prod_rev = df_filtered.groupby("Product_Type", as_index=False).agg(
        {"Revenue": "sum", "Units_Sold": "sum"}
    )
    fig1 = px.bar(
        prod_rev,
        x="Product_Type",
        y="Revenue",
        color="Product_Type",
        hover_data=["Units_Sold"],
        title="Revenue & Volume by Product Type"
    )
    st.plotly_chart(fig1, use_container_width=True)

with tab2:
    supp_rev = df_filtered.groupby("Supplier", as_index=False).agg(
        {"Revenue": "sum", "Units_Sold": "sum", "Total_Cost": "sum"}
    )
    fig2 = px.bar(
        supp_rev,
        x="Supplier",
        y="Revenue",
        color="Total_Cost",
        hover_data=["Units_Sold"],
        title="Supplier Revenue vs Cost"
    )
    st.plotly_chart(fig2, use_container_width=True)

# ---------------- DELIVERY / LEAD TIME PERFORMANCE ----------------
st.markdown("### 🚚 Lead Time Performance by Region & Product")

col_a, col_b = st.columns(2)

with col_a:
    fig3 = px.box(
        df_filtered,
        x="Region",
        y="Lead_Time",
        color="Region",
        title="Lead Time Distribution by Region"
    )
    st.plotly_chart(fig3, use_container_width=True)

with col_b:
    fig4 = px.box(
        df_filtered,
        x="Product_Type",
        y="Lead_Time",
        color="Product_Type",
        title="Lead Time Distribution by Product Type"
    )
    st.plotly_chart(fig4, use_container_width=True)

# ---------------- COST ANALYSIS ----------------
st.markdown("### 💸 Cost & Efficiency Insights")

col_c, col_d = st.columns(2)

with col_c:
    fig5 = px.scatter(
        df_filtered,
        x="Units_Sold",
        y="Total_Cost",
        color="Product_Type",
        size="Revenue",
        hover_data=["Supplier", "Region"],
        title="Cost vs Demand (Bubble = Revenue)"
    )
    st.plotly_chart(fig5, use_container_width=True)

with col_d:
    df_filtered["Revenue_per_Unit"] = df_filtered["Revenue"] / df_filtered["Units_Sold"]
    eff = df_filtered.groupby("Supplier", as_index=False).agg(
        {"Revenue_per_Unit": "mean", "Defect rates": "mean"}
    )
    fig6 = px.scatter(
        eff,
        x="Defect rates",
        y="Revenue_per_Unit",
        text="Supplier",
        title="Supplier Quality vs Revenue per Unit"
    )
    fig6.update_traces(textposition="top center")
    st.plotly_chart(fig6, use_container_width=True)

# ---------------- BUSINESS INSIGHTS ----------------
st.markdown("###  Key Business Insights")

st.success("""
✔ Revenue is driven mainly by specific **product types and key suppliers**  
✔ Regions show **different lead time patterns**, revealing service-level risks  
✔ Some suppliers combine **high revenue per unit with low defect rates**  
✔ Clear levers for **optimizing supplier mix, regional inventory, and pricing**
""")

# ---------------- CONCLUSION ----------------
st.markdown("### Conclusion")
st.info("""
This dashboard enables **data-driven supply chain decisions** by highlighting  
demand drivers, cost hotspots, lead-time risks, and supplier quality levers.
""")

