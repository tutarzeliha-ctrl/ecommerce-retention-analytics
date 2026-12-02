import json

import streamlit as st

from mart import approaching_churn, load_customers, rfm_segments

st.set_page_config(page_title="E-Commerce Retention & Churn Analytics", page_icon="🛒", layout="wide")


@st.cache_data
def data():
    # Builds the dbt mart on first start (e.g. Streamlit Cloud), then reads it.
    return load_customers()


customers = data()
as_of = "2026-07-01"

st.title("🛒 E-Commerce Retention & Churn Analytics")
st.markdown(
    "Synthetic e-commerce data modelled with dbt (staging → marts). Every number below is read from the "
    f"`dim_customers` mart; churn is measured as of **{as_of}** (no completed order in 180 days, or none at all). "
    "Personal portfolio project."
)

completed_orders = int(customers["total_orders"].sum())
revenue = customers["lifetime_value_ltv"].sum()
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Customers", f"{len(customers):,}")
c2.metric("Completed orders", f"{completed_orders:,}")
c3.metric("Revenue (completed)", f"€{revenue:,.0f}")
c4.metric("Average order value", f"€{revenue / completed_orders:,.2f}")
c5.metric("Churn rate", f"{customers['is_churned'].mean():.1%}")

st.divider()

left, right = st.columns(2)
with left:
    st.subheader("RFM segments (active customers)")
    segments = rfm_segments(customers)
    st.bar_chart(segments["rfm_segment"].value_counts())
with right:
    st.subheader("Churn rate by acquisition channel")
    st.bar_chart(customers.groupby("acquisition_channel")["is_churned"].mean().sort_values())

st.divider()

at_risk = approaching_churn(customers)
st.subheader("Approaching churn: active, last order 120–180 days ago")
a1, a2 = st.columns(2)
a1.metric("Customers", f"{len(at_risk):,}")
a2.metric("Their lifetime value so far", f"€{at_risk['lifetime_value_ltv'].sum():,.0f}")
st.dataframe(
    at_risk[["user_id", "country_code", "acquisition_channel", "total_orders", "lifetime_value_ltv", "recency_days"]].head(20),
    width="stretch",
    hide_index=True,
)

st.subheader("Reverse ETL payloads (dry run: built, not sent)")
for _, u in at_risk.head(3).iterrows():
    payload = {
        "event": "APPROACHING_CHURN",
        "user_id": u["user_id"],
        "country": u["country_code"],
        "days_since_last_order": int(u["recency_days"]),
        "lifetime_value": round(float(u["lifetime_value_ltv"]), 2),
    }
    st.code(json.dumps(payload, indent=2), language="json")
