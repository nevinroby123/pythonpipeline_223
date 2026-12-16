"""Read-only public demo using fictional pantry and shopping data."""

from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_DIR = Path(__file__).parent
PANTRY_SAMPLE = PROJECT_DIR / "sample_pantry.csv"
SHOPPING_SAMPLE = PROJECT_DIR / "sample_shopping_list.csv"
CATEGORIES = ["Produce", "Dairy", "Bakery", "Meat & Fish", "Pantry", "Frozen", "Other"]

st.set_page_config(page_title="Grocery & Food Waste Planner Demo", page_icon="🥕", layout="wide")
st.title("Grocery & Food Waste Planner")
st.caption("A practical view of what is in the pantry, what to use soon, and what is on the list.")
st.info("Public demo: fictional sample data only. This page does not accept or save household inventory.")

pantry = pd.read_csv(PANTRY_SAMPLE)
pantry["expiry_date"] = pd.to_datetime(pantry["expiry_date"], errors="coerce").dt.date
shopping = pd.read_csv(SHOPPING_SAMPLE)
shopping["bought"] = shopping["bought"].astype(bool)
today = date.today()
active = shopping[~shopping["bought"]]
list_total = active["estimated_cost"].sum()
expiring = pantry[
    pantry["expiry_date"].notna()
    & (pantry["expiry_date"] >= today)
    & (pantry["expiry_date"] <= today + timedelta(days=7))
]
expired = pantry[pantry["expiry_date"].notna() & (pantry["expiry_date"] < today)]

metrics = st.columns(4)
metrics[0].metric("Pantry items", len(pantry))
metrics[1].metric("Use within 7 days", len(expiring))
metrics[2].metric("Past use-by date", len(expired))
metrics[3].metric("Shopping list estimate", f"£{list_total:.2f}", help="Unbought sample items")

left, right = st.columns([1.2, 1])
with left:
    st.subheader("Pantry by category")
    category_totals = pantry.groupby("category")["quantity"].sum().rename("Quantity").reset_index()
    chart = px.bar(
        category_totals,
        x="category",
        y="Quantity",
        color="category",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    chart.update_layout(showlegend=False, xaxis_title=None)
    st.plotly_chart(chart, use_container_width=True)

with right:
    st.subheader("Use these soon")
    if not expired.empty:
        st.warning(f"{len(expired)} sample item(s) are past their use-by date. Check before use.")
    soon = pd.concat([expired, expiring]).drop_duplicates().copy()
    if soon.empty:
        st.success("No sample items need attention this week.")
    else:
        soon["Days left"] = soon["expiry_date"].apply(
            lambda expiry: (expiry - today).days if pd.notna(expiry) else None
        )
        soon["expiry_date"] = soon["expiry_date"].astype(str)
        st.dataframe(
            soon[["item", "quantity", "unit", "expiry_date", "Days left"]],
            hide_index=True,
            use_container_width=True,
        )

st.subheader("Explore the sample pantry")
category_filter = st.multiselect("Filter by category", CATEGORIES, default=CATEGORIES)
search = st.text_input("Search sample items")
visible = pantry[pantry["category"].isin(category_filter)].copy()
if search.strip():
    visible = visible[visible["item"].str.contains(search, case=False, na=False)]
visible["expiry_date"] = visible["expiry_date"].astype(str).replace("NaT", "")
st.dataframe(
    visible[["item", "category", "quantity", "unit", "expiry_date", "storage"]],
    hide_index=True,
    use_container_width=True,
)

st.subheader("Sample shopping list")
st.dataframe(active[["item", "quantity", "unit", "estimated_cost", "priority"]], hide_index=True, use_container_width=True)
st.caption("All pantry entries and shopping costs shown here are fictional examples.")
