"""Local dashboard for household energy readings."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from database import get_readings, save_readings
from energy_pipeline import build_daily_summary, clean_readings, find_usage_spikes, forecast_next_week

PROJECT_DIR = Path(__file__).parent
SAMPLE_FILE = PROJECT_DIR / "sample_meter_readings.csv"

st.set_page_config(page_title="Home Energy Monitor", page_icon="⚡", layout="wide")
st.title("Home Energy Usage & Cost Monitor")
st.caption("Import meter readings, understand household usage, and estimate upcoming costs.")
st.info("This local version saves imported readings in a SQLite file on this device. The rates below are your own estimates, not live tariff data.")

st.sidebar.header("Your tariff assumptions")
unit_rate = st.sidebar.number_input("Unit rate (pence per kWh)", min_value=0.1, max_value=500.0, value=27.0, step=0.5)
standing_charge = st.sidebar.number_input("Standing charge (pence per day)", min_value=0.0, max_value=500.0, value=60.0, step=1.0)

with st.expander("Import a smart-meter CSV"):
    st.write("The CSV must include timestamp and kwh columns. Invalid rows and duplicate timestamps are removed during import.")
    uploaded_file = st.file_uploader("Choose a readings CSV", type=["csv"], key="meter_csv")
    if st.button("Validate and import", disabled=uploaded_file is None):
        try:
            raw_data = pd.read_csv(uploaded_file)
            cleaned, report = clean_readings(raw_data)
            save_readings(cleaned)
            st.session_state["last_import_report"] = report
            st.success(f"Imported {report['accepted_rows']} valid readings into your local database.")
            st.rerun()
        except (ValueError, pd.errors.ParserError) as error:
            st.error(str(error))

if "last_import_report" in st.session_state:
    report = st.session_state["last_import_report"]
    st.caption(
        f"Last import: {report['raw_rows']} rows received, "
        f"{report['invalid_rows']} invalid and {report['duplicate_rows']} duplicate rows skipped."
    )

readings = get_readings()
using_sample = readings.empty
if using_sample:
    sample_data = pd.read_csv(SAMPLE_FILE)
    readings, _ = clean_readings(sample_data)
    st.caption("Showing included sample readings. Import your own CSV to start a local history.")

if readings.empty:
    st.warning("No valid meter readings are available yet.")
    st.stop()

daily = build_daily_summary(readings, unit_rate, standing_charge)
daily_with_spikes = find_usage_spikes(daily)
forecast = forecast_next_week(daily, unit_rate, standing_charge)
total_kwh = readings["kwh"].sum()
estimated_cost = daily["estimated_cost_gbp"].sum()
average_daily = daily["daily_kwh"].mean()
forecast_cost = forecast["estimated_cost_gbp"].sum()

metrics = st.columns(4)
metrics[0].metric("Readings", len(readings))
metrics[1].metric("Energy in period", f"{total_kwh:.1f} kWh")
metrics[2].metric("Estimated cost", f"£{estimated_cost:.2f}")
metrics[3].metric("Average per day", f"{average_daily:.1f} kWh")

st.subheader("Daily usage and cost")
chart = go.Figure()
chart.add_trace(go.Scatter(x=daily["day"], y=daily["daily_kwh"], name="Daily use", mode="lines+markers"))
chart.add_trace(go.Scatter(x=daily["day"], y=daily["rolling_7d_kwh"], name="7-day average", mode="lines"))
chart.update_layout(xaxis_title="Day (UTC)", yaxis_title="Energy (kWh)", hovermode="x unified")
st.plotly_chart(chart, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Usage by hour")
    hourly = readings.assign(hour=readings["timestamp"].dt.hour).groupby("hour", as_index=False)["kwh"].mean()
    hourly = hourly.rename(columns={"kwh": "Average kWh"})
    st.plotly_chart(px.bar(hourly, x="hour", y="Average kWh"), use_container_width=True)

with right:
    st.subheader("Next 7 days (simple estimate)")
    st.metric("Estimated cost", f"£{forecast_cost:.2f}", help="Uses the average daily usage from the latest seven days.")
    forecast_chart = px.line(forecast, x="day", y="forecast_kwh", markers=True, labels={"day": "Day (UTC)", "forecast_kwh": "Estimated kWh"})
    st.plotly_chart(forecast_chart, use_container_width=True)

st.subheader("Unusually high usage days")
anomalies = daily_with_spikes[daily_with_spikes["is_spike"]]
if anomalies.empty:
    st.success("No unusual daily spikes detected in this period.")
else:
    display_anomalies = anomalies[["day", "daily_kwh", "baseline_kwh"]].copy()
    display_anomalies["day"] = display_anomalies["day"].astype(str)
    st.dataframe(display_anomalies, hide_index=True, use_container_width=True)

st.subheader("Data quality")
st.write(
    f"{len(readings):,} readings in the current view. "
    "The import pipeline checks required columns, timestamps, numeric usage values, and duplicate times."
)
st.download_button(
    "Download cleaned readings",
    data=readings.assign(timestamp=readings["timestamp"].astype(str)).to_csv(index=False).encode("utf-8"),
    file_name="cleaned_energy_readings.csv",
    mime="text/csv",
)

with st.expander("About the estimate"):
    st.write(
        "The cost estimate multiplies each day's usage by the unit rate you enter and adds the daily standing charge. "
        "It does not include taxes, discounts, time-of-use pricing, or supplier-specific rules. "
        "The next-week figure repeats the average daily use from the latest seven days."
    )
