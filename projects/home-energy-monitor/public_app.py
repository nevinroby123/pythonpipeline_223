"""Read-only public demo using fictional smart-meter readings."""

from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from energy_pipeline import build_daily_summary, clean_readings, find_usage_spikes, forecast_next_week

SAMPLE_FILE = Path(__file__).parent / "sample_meter_readings.csv"

st.set_page_config(page_title="Home Energy Monitor Demo", page_icon="⚡", layout="wide")
st.title("Home Energy Usage & Cost Monitor")
st.caption("Explore household usage patterns, estimated costs, and unusual daily spikes.")
st.info("Public demo: synthetic sample readings only. It does not accept or store household meter data.")

sample_data = pd.read_csv(SAMPLE_FILE)
readings, quality = clean_readings(sample_data)
st.sidebar.header("Try different assumptions")
unit_rate = st.sidebar.slider("Unit rate (pence per kWh)", min_value=5.0, max_value=100.0, value=27.0, step=0.5)
standing_charge = st.sidebar.slider("Standing charge (pence per day)", min_value=0.0, max_value=200.0, value=60.0, step=1.0)
history_days = st.sidebar.slider("Days to display", min_value=7, max_value=30, value=30)

daily = build_daily_summary(readings, unit_rate, standing_charge)
daily = daily.tail(history_days).copy()
daily_with_spikes = find_usage_spikes(daily)
forecast = forecast_next_week(daily, unit_rate, standing_charge)
total_kwh = daily["daily_kwh"].sum()
estimated_cost = daily["estimated_cost_gbp"].sum()
average_daily = daily["daily_kwh"].mean()
forecast_cost = forecast["estimated_cost_gbp"].sum()

metrics = st.columns(4)
metrics[0].metric("Sample readings", quality["accepted_rows"])
metrics[1].metric("Usage in view", f"{total_kwh:.1f} kWh")
metrics[2].metric("Estimated cost", f"£{estimated_cost:.2f}")
metrics[3].metric("Next 7-day estimate", f"£{forecast_cost:.2f}")

st.subheader("Daily use and 7-day average")
chart = go.Figure()
chart.add_trace(go.Scatter(x=daily["day"], y=daily["daily_kwh"], name="Daily use", mode="lines+markers"))
chart.add_trace(go.Scatter(x=daily["day"], y=daily["rolling_7d_kwh"], name="7-day average", mode="lines"))
chart.update_layout(xaxis_title="Day (UTC)", yaxis_title="Energy (kWh)", hovermode="x unified")
st.plotly_chart(chart, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Average use by hour")
    hourly = readings.assign(hour=readings["timestamp"].dt.hour).groupby("hour", as_index=False)["kwh"].mean()
    hourly = hourly.rename(columns={"kwh": "Average kWh"})
    st.plotly_chart(px.bar(hourly, x="hour", y="Average kWh"), use_container_width=True)

with right:
    st.subheader("Unusual usage days")
    anomalies = daily_with_spikes[daily_with_spikes["is_spike"]]
    if anomalies.empty:
        st.success("No unusual days found in the selected window.")
    else:
        display = anomalies[["day", "daily_kwh", "baseline_kwh"]].copy()
        display["day"] = display["day"].astype(str)
        st.dataframe(display, hide_index=True, use_container_width=True)

st.subheader("How the estimate works")
st.write(
    f"The chart uses a sample rate of {unit_rate:.1f} p/kWh plus {standing_charge:.0f} p/day standing charge. "
    "Change these sliders to explore different assumptions. The next-week estimate repeats recent average daily use."
)
st.caption(
    "The sample contains fictional readings. Cost figures are estimates only and do not reflect a supplier tariff or bill."
)
