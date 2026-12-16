"""Local-first pantry and grocery planning dashboard."""

from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_DIR = Path(__file__).parent
PANTRY_FILE = PROJECT_DIR / "pantry.csv"
SHOPPING_FILE = PROJECT_DIR / "shopping_list.csv"
SAMPLE_PANTRY = PROJECT_DIR / "sample_pantry.csv"
SAMPLE_SHOPPING = PROJECT_DIR / "sample_shopping_list.csv"
PANTRY_COLUMNS = ["item", "category", "quantity", "unit", "expiry_date", "estimated_value", "storage", "notes"]
SHOPPING_COLUMNS = ["item", "quantity", "unit", "estimated_cost", "priority", "bought"]
CATEGORIES = ["Produce", "Dairy", "Bakery", "Meat & Fish", "Pantry", "Frozen", "Other"]
STORAGE = ["Fridge", "Freezer", "Cupboard", "Counter"]
PRIORITIES = ["Normal", "High"]

st.set_page_config(page_title="Grocery & Food Waste Planner", page_icon="🥕", layout="wide")


def load_table(file_path, sample_path, columns, date_columns=()):
    """Load a local CSV, copying the fictional sample file on first use."""
    if not file_path.exists():
        file_path.write_text(sample_path.read_text(encoding="utf-8"), encoding="utf-8")
    table = pd.read_csv(file_path)
    for column in columns:
        if column not in table.columns:
            table[column] = False if column == "bought" else ""
    table = table[columns].fillna("")
    for column in date_columns:
        table[column] = pd.to_datetime(table[column], errors="coerce").dt.date
    if "bought" in table.columns:
        table["bought"] = table["bought"].astype(bool)
    for column in ["quantity", "estimated_value", "estimated_cost"]:
        if column in table.columns:
            table[column] = pd.to_numeric(table[column], errors="coerce").fillna(0)
    return table


def save_table(table, file_path, date_columns=()):
    """Save a table to its private local CSV file."""
    saved = table.copy()
    for column in date_columns:
        saved[column] = pd.to_datetime(saved[column], errors="coerce").dt.strftime("%Y-%m-%d")
    saved.to_csv(file_path, index=False)


def pantry_days_left(expiry_date):
    """Return the number of days until an item's expiry date."""
    if pd.isna(expiry_date):
        return None
    return (expiry_date - date.today()).days


st.title("Grocery & Food Waste Planner")
st.caption("Know what to use, what to buy, and how the shopping list fits your budget.")
st.info("Your editable pantry and shopping list are saved in local CSV files on this device. Sample items are fictional.")

pantry = load_table(PANTRY_FILE, SAMPLE_PANTRY, PANTRY_COLUMNS, ["expiry_date"])
shopping = load_table(SHOPPING_FILE, SAMPLE_SHOPPING, SHOPPING_COLUMNS)
today = date.today()
expiring_soon = pantry[
    pantry["expiry_date"].notna()
    & (pantry["expiry_date"] >= today)
    & (pantry["expiry_date"] <= today + timedelta(days=7))
]
expired = pantry[pantry["expiry_date"].notna() & (pantry["expiry_date"] < today)]
open_list = shopping[~shopping["bought"]]
list_total = open_list["estimated_cost"].sum()

st.sidebar.header("Weekly grocery budget")
weekly_budget = st.sidebar.number_input("Budget (£)", min_value=0.0, value=60.0, step=5.0)
if weekly_budget:
    st.sidebar.progress(min(list_total / weekly_budget, 1.0))
    st.sidebar.caption(f"£{list_total:.2f} of £{weekly_budget:.2f} planned")

metrics = st.columns(4)
metrics[0].metric("Pantry items", len(pantry))
metrics[1].metric("Use within 7 days", len(expiring_soon))
metrics[2].metric("Past expiry date", len(expired))
metrics[3].metric("Shopping list", f"£{list_total:.2f}")

left, right = st.columns([1.2, 1])
with left:
    st.subheader("Pantry by category")
    if pantry.empty:
        st.write("Add pantry items to see what you have.")
    else:
        category_totals = (
            pantry.groupby("category", dropna=False)["quantity"]
            .sum().rename("Quantity").reset_index()
        )
        chart = px.bar(
            category_totals, x="category", y="Quantity", color="category",
            color_discrete_sequence=px.colors.qualitative.Safe,
        )
        chart.update_layout(showlegend=False, xaxis_title=None)
        st.plotly_chart(chart, use_container_width=True)

with right:
    st.subheader("Use these soon")
    if not expired.empty:
        st.error(f"{len(expired)} item(s) are past their expiry date. Check them before use.")
    if expiring_soon.empty:
        st.success("Nothing is expiring in the next 7 days.")
    else:
        soon = expiring_soon[["item", "quantity", "unit", "expiry_date"]].copy()
        soon["Days left"] = soon["expiry_date"].apply(pantry_days_left)
        soon["expiry_date"] = soon["expiry_date"].astype(str)
        st.dataframe(soon, hide_index=True, use_container_width=True)

st.subheader("Pantry inventory")
category_filter = st.multiselect("Filter by category", CATEGORIES, default=CATEGORIES)
search = st.text_input("Search pantry items")
visible = pantry[pantry["category"].isin(category_filter)].copy()
if search.strip():
    matches = (
        visible["item"].str.contains(search, case=False, na=False)
        | visible["notes"].str.contains(search, case=False, na=False)
    )
    visible = visible[matches]

edited_pantry = st.data_editor(
    visible, hide_index=True, use_container_width=True, num_rows="dynamic",
    column_config={
        "item": st.column_config.TextColumn("Item", required=True),
        "category": st.column_config.SelectboxColumn("Category", options=CATEGORIES),
        "quantity": st.column_config.NumberColumn("Quantity", min_value=0.0, step=1.0),
        "unit": st.column_config.TextColumn("Unit"),
        "expiry_date": st.column_config.DateColumn("Use by", format="YYYY-MM-DD"),
        "estimated_value": st.column_config.NumberColumn("Value (£)", min_value=0.0, format="£%.2f"),
        "storage": st.column_config.SelectboxColumn("Storage", options=STORAGE),
        "notes": st.column_config.TextColumn("Notes", width="large"),
    },
    key="pantry_editor",
)
if st.button("Save pantry", type="primary"):
    hidden = pantry[~pantry.index.isin(visible.index)]
    edited_pantry = edited_pantry.dropna(subset=["item"])
    save_table(pd.concat([hidden, edited_pantry], ignore_index=True)[PANTRY_COLUMNS], PANTRY_FILE, ["expiry_date"])
    st.success("Pantry saved on this device.")
    st.rerun()

with st.expander("Add a pantry item"):
    with st.form("add_pantry_item", clear_on_submit=True):
        item_name = st.text_input("Item", max_chars=100)
        category = st.selectbox("Category", CATEGORIES)
        quantity = st.number_input("Quantity", min_value=0.0, value=1.0, step=1.0)
        unit = st.text_input("Unit (for example: items, kg, or packs)", value="items")
        expiry = st.date_input("Use-by date (optional)", value=None)
        value = st.number_input("Estimated value (£)", min_value=0.0, value=0.0, step=0.5)
        storage = st.selectbox("Storage", STORAGE)
        notes = st.text_input("Notes")
        if st.form_submit_button("Add to pantry"):
            if not item_name.strip():
                st.error("Enter an item name.")
            else:
                new_item = pd.DataFrame([{
                    "item": item_name.strip(), "category": category, "quantity": quantity,
                    "unit": unit.strip(), "expiry_date": expiry, "estimated_value": value,
                    "storage": storage, "notes": notes.strip(),
                }])
                save_table(pd.concat([pantry, new_item], ignore_index=True)[PANTRY_COLUMNS], PANTRY_FILE, ["expiry_date"])
                st.success(f"Added {item_name.strip()} to your pantry.")
                st.rerun()

st.subheader("Shopping list")
edited_shopping = st.data_editor(
    shopping, hide_index=True, use_container_width=True, num_rows="dynamic",
    column_config={
        "item": st.column_config.TextColumn("Item", required=True),
        "quantity": st.column_config.NumberColumn("Quantity", min_value=0.0, step=1.0),
        "unit": st.column_config.TextColumn("Unit"),
        "estimated_cost": st.column_config.NumberColumn("Estimated cost (£)", min_value=0.0, format="£%.2f"),
        "priority": st.column_config.SelectboxColumn("Priority", options=PRIORITIES),
        "bought": st.column_config.CheckboxColumn("Bought"),
    },
    key="shopping_editor",
)
if st.button("Save shopping list"):
    edited_shopping = edited_shopping.dropna(subset=["item"])
    save_table(edited_shopping[SHOPPING_COLUMNS], SHOPPING_FILE)
    st.success("Shopping list saved on this device.")
    st.rerun()

with st.expander("Add to shopping list"):
    with st.form("add_shopping_item", clear_on_submit=True):
        shopping_item = st.text_input("Shopping item", max_chars=100)
        shopping_quantity = st.number_input("Quantity to buy", min_value=0.0, value=1.0, step=1.0)
        shopping_unit = st.text_input("Unit", value="items")
        estimated_cost = st.number_input("Estimated cost (£)", min_value=0.0, value=0.0, step=0.5)
        priority = st.selectbox("Priority", PRIORITIES)
        if st.form_submit_button("Add to shopping list"):
            if not shopping_item.strip():
                st.error("Enter an item name.")
            else:
                new_item = pd.DataFrame([{
                    "item": shopping_item.strip(), "quantity": shopping_quantity,
                    "unit": shopping_unit.strip(), "estimated_cost": estimated_cost,
                    "priority": priority, "bought": False,
                }])
                save_table(pd.concat([shopping, new_item], ignore_index=True)[SHOPPING_COLUMNS], SHOPPING_FILE)
                st.success(f"Added {shopping_item.strip()} to your list.")
                st.rerun()

st.download_button(
    "Download pantry backup",
    data=pantry.to_csv(index=False).encode("utf-8"),
    file_name="pantry_backup.csv",
    mime="text/csv",
)
st.download_button(
    "Download shopping-list backup",
    data=shopping.to_csv(index=False).encode("utf-8"),
    file_name="shopping_list_backup.csv",
    mime="text/csv",
)

with st.expander("How it works"):
    st.markdown(
        "- Add items to your pantry and enter use-by dates to surface food that needs attention.\n"
        "- Add groceries to your list and enter estimated costs to compare the list with your weekly budget.\n"
        "- Edit quantities, expiry dates, or bought status in the tables, then save.\n"
        "- Your data stays in pantry.csv and shopping_list.csv beside this app on your computer."
    )
