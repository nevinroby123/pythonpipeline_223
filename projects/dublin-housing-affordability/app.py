"""Dublin Housing Affordability Observatory — data-led market context and scenarios."""

import pandas as pd
import plotly.express as px
import streamlit as st

from affordability import estimate_purchase_scenario, rent_to_income_percent
from data_loader import get_area_metric, load_market_data


st.set_page_config(
    page_title="Dublin Housing Affordability Observatory",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#172b4d"
TEAL = "#0b8275"
GOLD = "#d79b37"


@st.cache_data
def get_market_data():
    """Cache the small, checked-in snapshot for the current app session."""
    return load_market_data()


def euro(value, decimals=0):
    """Format a euro amount for the dashboard."""
    if value is None or pd.isna(value):
        return "—"
    return f"€{value:,.{decimals}f}"


try:
    market = get_market_data()
except (OSError, ValueError, pd.errors.ParserError) as error:
    st.error(f"The market data could not be loaded: {error}")
    st.stop()

areas = ["Dublin City", "Fingal", "South Dublin", "Dún Laoghaire-Rathdown"]
selected_area = st.sidebar.selectbox("Local authority", areas, index=0)
st.sidebar.markdown("---")
st.sidebar.subheader("Your scenario")
st.sidebar.caption("Inputs are used only to calculate this page's estimates.")
gross_income = st.sidebar.number_input(
    "Gross annual household income (€)", min_value=0, max_value=500_000,
    value=80_000, step=5_000,
)
savings = st.sidebar.number_input(
    "Savings available for deposit (€)", min_value=0, max_value=2_000_000,
    value=50_000, step=5_000,
)
net_monthly_income = st.sidebar.number_input(
    "Net monthly household income (€)", min_value=0, max_value=50_000,
    value=4_500, step=250,
)
interest = st.sidebar.slider("Mortgage interest assumption", 0.0, 8.0, 3.75, 0.1)
term = st.sidebar.slider("Mortgage term (years)", 10, 40, 30)

price = get_area_metric(market, selected_area, "first_time_buyer", "median_purchase_price_eur")
new_rent = get_area_metric(market, selected_area, "new_tenancy_rent", "monthly_standardised_rent_eur")
existing_rent = get_area_metric(market, selected_area, "existing_tenancy_rent", "monthly_standardised_rent_eur")
area_growth = get_area_metric(market, selected_area, "new_tenancy_rent", "yoy_change_percent")
city_price = get_area_metric(market, "Dublin", "citywide_median_purchase_price", "median_purchase_price_eur")
city_price_growth = get_area_metric(market, "Dublin", "citywide_price_growth", "rppi_yoy_percent")
city_new_rent = get_area_metric(market, "Dublin", "new_tenancy_rent", "monthly_standardised_rent_eur")

scenario = estimate_purchase_scenario(price, gross_income, savings, interest, term)
rent_burden = rent_to_income_percent(new_rent, net_monthly_income)

st.title("Dublin Housing Affordability Observatory")
st.markdown("**A local view of first-time-buyer prices, rents, and household scenarios.**")
st.caption("Official reference data with transparent, editable assumptions · All amounts in euro")

metric_cols = st.columns(4)
metric_cols[0].metric("Dublin median sale price", euro(city_price), "12 months to Sep 2026")
metric_cols[1].metric("Dublin price change", f"{city_price_growth:.1f}%", "year on year · Sep 2026")
metric_cols[2].metric("Dublin new-tenancy rent", euro(city_new_rent), "per month · Q2 2026")
metric_cols[3].metric(f"{selected_area} FTB median", euro(price), "2024 transactions")

st.markdown("---")
overview, calculator, sources = st.tabs(
    ["Market overview", "Buyer scenario", "Data & method"]
)

with overview:
    left, right = st.columns([1.25, 1])
    with left:
        st.subheader("New and existing tenancy rents")
        rent_rows = market[
            market["series"].isin(["new_tenancy_rent", "existing_tenancy_rent"])
            & (market["metric"] == "monthly_standardised_rent_eur")
            & market["area"].isin(areas)
        ].copy()
        rent_rows["Tenancy"] = rent_rows["series"].map(
            {"new_tenancy_rent": "New tenancy", "existing_tenancy_rent": "Existing tenancy"}
        )
        fig = px.bar(
            rent_rows, x="area", y="value", color="Tenancy", barmode="group",
            color_discrete_map={"New tenancy": TEAL, "Existing tenancy": GOLD},
            labels={"area": "Local authority", "value": "Monthly rent (€)"},
            hover_data={"period": True, "source": False, "series": False, "Tenancy": False},
        )
        fig.update_layout(
            height=390, margin=dict(l=12, r=12, t=16, b=8),
            legend_title_text="", font=dict(color=NAVY),
            yaxis=dict(tickprefix="€", gridcolor="#edf0f4"),
            xaxis=dict(title="", tickangle=0), plot_bgcolor="white", paper_bgcolor="white",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption("RTB/ESRI standardised average rents, Q2 2026. New and existing tenancies are different populations.")

    with right:
        st.subheader("First-time-buyer purchase prices")
        prices = market[market["series"] == "first_time_buyer"].copy()
        prices = prices.sort_values("value", ascending=True)
        fig = px.bar(
            prices, x="value", y="area", orientation="h", text="value",
            color="value", color_continuous_scale=["#b8dcd5", TEAL],
            labels={"value": "Median purchase price (€)", "area": "Local authority"},
            hover_data={"period": True, "source": False},
        )
        fig.update_traces(texttemplate="€%{text:,.0f}", textposition="outside", cliponaxis=False)
        fig.update_layout(
            height=390, margin=dict(l=12, r=65, t=16, b=8),
            coloraxis_showscale=False, font=dict(color=NAVY),
            xaxis=dict(tickprefix="€", gridcolor="#edf0f4"),
            yaxis=dict(title="", categoryorder="total ascending"),
            plot_bgcolor="white", paper_bgcolor="white",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Median prices paid by first-time buyers, 2024. This is not the median price for all Dublin sales.")

    st.subheader(f"Selected area: {selected_area}")
    detail_cols = st.columns(4)
    detail_cols[0].metric("New tenancy rent", f"{euro(new_rent)} / month", f"{area_growth:+.1f}% year on year")
    detail_cols[1].metric("Existing tenancy rent", f"{euro(existing_rent)} / month", "RTB/ESRI · Q2 2026")
    detail_cols[2].metric("Rent share of net income", "—" if rent_burden is None else f"{rent_burden:.1f}%", "new rent ÷ entered net income")
    detail_cols[3].metric("First-time-buyer median", euro(price), "CSO · 2024")

with calculator:
    st.subheader(f"A purchase scenario for {selected_area}")
    st.write(
        "Explore how a reference first-time-buyer price compares with your income and savings. "
        "Adjust the inputs in the sidebar to see the estimate change."
    )
    st.info(
        "This is an illustrative calculation, not a mortgage decision. The 4× income and 10% "
        "deposit assumptions reflect the standard Central Bank limits for first-time buyers; "
        "exceptions and lender checks can change the outcome."
    )
    result_cols = st.columns(4)
    result_cols[0].metric("Reference purchase price", euro(price), "CSO FTB median · 2024")
    result_cols[1].metric("10% deposit guide", euro(scenario["required_deposit"]), "before other purchase costs")
    result_cols[2].metric("Estimated loan limit", euro(scenario["maximum_loan"]), "4× income and 90% LTV caps")
    result_cols[3].metric("Estimated monthly payment", euro(scenario["monthly_payment"]), f"{term} years at {interest:.2f}%")

    gap_cols = st.columns(2)
    with gap_cols[0]:
        if scenario["deposit_gap"] > 0:
            st.warning(f"Savings are {euro(scenario['deposit_gap'])} below the 10% deposit guide, before fees and taxes.")
        else:
            st.success("Entered savings meet the 10% deposit guide for this reference price, before fees and taxes.")
    with gap_cols[1]:
        if scenario["income_gap"] > 0:
            st.warning(f"The required loan exceeds the 4× income guide by {euro(scenario['income_gap'])}.")
        else:
            st.success("The required loan is within the 4× gross income guide. Lenders apply further checks.")

    st.markdown("#### Scenario inputs and results")
    scenario_table = pd.DataFrame([
        {"Measure": "Selected area", "Estimate": selected_area},
        {"Measure": "First-time-buyer median price (2024)", "Estimate": euro(price)},
        {"Measure": "Gross household income", "Estimate": euro(gross_income)},
        {"Measure": "Savings available", "Estimate": euro(savings)},
        {"Measure": "Mortgage assumption", "Estimate": f"{interest:.2f}% for {term} years"},
        {"Measure": "Estimated monthly repayment", "Estimate": euro(scenario["monthly_payment"])},
        {"Measure": "Remaining cash gap after estimated loan", "Estimate": euro(scenario["cash_gap"])},
        {"Measure": "Cash needed to meet 10% deposit", "Estimate": euro(scenario["deposit_gap"])},
        {"Measure": "Loan amount above 4× income guide", "Estimate": euro(scenario["income_gap"])},
    ])
    st.dataframe(scenario_table, use_container_width=True, hide_index=True)

with sources:
    st.subheader("Sources and definitions")
    st.markdown(
        "- **CSO first-time-buyer prices:** median prices by local authority for 2024, from "
        "[First-time Buyers 2022–2024](https://www.cso.ie/en/releasesandpublications/fp/fp-ftb/firsttimebuyers2022-2024/properties/).\n"
        "- **CSO citywide reference:** Dublin median price of €500,000 and annual price change "
        "of 3.9% for the 12 months to September 2026, from the "
        "[RPPI September 2026](https://www.cso.ie/en/releasesandpublications/ep/p-rppi/residentialpropertypriceindexseptember2026/).\n"
        "- **RTB/ESRI rents:** standardised new and existing tenancy rents by local authority, "
        "Q2 2026, from the [Rent Index report](https://www.rtb.ie/wp-content/uploads/2026/12/RTB-Rent-Index-Q2-2026-Final.pdf).\n"
        "- **Borrowing assumptions:** the Central Bank of Ireland's standard loan-to-income "
        "limit is 4× gross income for first-time buyers, with a 90% maximum loan-to-value "
        "limit. See [mortgage measures](https://www.centralbank.ie/consumer-hub/explainers/what-are-the-mortgage-measures)."
    )
    st.markdown(
        "The CSV snapshot is included for reproducibility. The CSO first-time-buyer price "
        "series is for 2024, while rent figures are Q2 2026 and the citywide price reference "
        "covers the 12 months to September 2026. They are separate measures and periods."
    )
    st.markdown("#### Snapshot data")
    st.dataframe(market, use_container_width=True, hide_index=True)
    st.download_button(
        "Download the data snapshot", data=market.to_csv(index=False),
        file_name="dublin_housing_market_snapshot.csv", mime="text/csv",
    )

st.markdown("---")
st.caption(
    "Housing market context and educational scenarios only · Not financial, legal, or mortgage advice · "
    "Data periods are shown alongside each measure."
)

