"""Clean and summarize smart-meter readings for the energy monitor."""

import pandas as pd

REQUIRED_COLUMNS = {"timestamp", "kwh"}


def clean_readings(data):
    """Normalize meter columns, drop invalid rows, and keep one row per timestamp."""
    readings = data.copy()
    readings.columns = (
        readings.columns.astype(str).str.strip().str.lower().str.replace(" ", "_")
    )
    missing_columns = REQUIRED_COLUMNS - set(readings.columns)
    if missing_columns:
        names = ", ".join(sorted(missing_columns))
        raise ValueError(f"CSV is missing required column(s): {names}")

    raw_rows = len(readings)
    readings = readings[["timestamp", "kwh"]].copy()
    readings["timestamp"] = pd.to_datetime(readings["timestamp"], errors="coerce", utc=True)
    readings["kwh"] = pd.to_numeric(readings["kwh"], errors="coerce")
    valid = readings["timestamp"].notna() & readings["kwh"].notna() & (readings["kwh"] >= 0)
    invalid_rows = int((~valid).sum())
    readings = readings.loc[valid].copy()
    before_deduplication = len(readings)
    readings = readings.drop_duplicates(subset="timestamp", keep="last")
    duplicate_rows = before_deduplication - len(readings)
    readings = readings.sort_values("timestamp").reset_index(drop=True)
    report = {
        "raw_rows": raw_rows,
        "invalid_rows": invalid_rows,
        "duplicate_rows": duplicate_rows,
        "accepted_rows": len(readings),
    }
    return readings, report


def build_daily_summary(readings, unit_rate_pence=27.0, standing_charge_pence=60.0):
    """Aggregate hourly readings and estimate daily cost using user-supplied rates."""
    if readings.empty:
        return pd.DataFrame(columns=["day", "daily_kwh", "estimated_cost_gbp", "rolling_7d_kwh"])

    clean, _ = clean_readings(readings)
    clean["day"] = clean["timestamp"].dt.floor("D")
    daily = clean.groupby("day", as_index=False)["kwh"].sum()
    daily = daily.rename(columns={"kwh": "daily_kwh"})
    daily["estimated_cost_gbp"] = (
        daily["daily_kwh"] * float(unit_rate_pence) + float(standing_charge_pence)
    ) / 100
    daily["rolling_7d_kwh"] = daily["daily_kwh"].rolling(7, min_periods=1).mean()
    return daily


def find_usage_spikes(daily_summary):
    """Flag high-usage days compared with the median of the previous seven days."""
    if daily_summary.empty:
        return daily_summary.assign(baseline_kwh=pd.Series(dtype=float), is_spike=pd.Series(dtype=bool))
    result = daily_summary.copy()
    result["baseline_kwh"] = result["daily_kwh"].shift(1).rolling(7, min_periods=3).median()
    difference = result["daily_kwh"] - result["baseline_kwh"]
    result["is_spike"] = (
        result["baseline_kwh"].notna()
        & (result["daily_kwh"] > result["baseline_kwh"] * 1.4)
        & (difference >= 3.0)
    )
    return result


def forecast_next_week(daily_summary, unit_rate_pence=27.0, standing_charge_pence=60.0):
    """Estimate the next seven days using average daily use from the latest week."""
    if daily_summary.empty:
        return pd.DataFrame(columns=["day", "forecast_kwh", "estimated_cost_gbp"])
    recent_average = daily_summary.tail(7)["daily_kwh"].mean()
    last_day = pd.to_datetime(daily_summary["day"].max(), utc=True)
    forecast_days = pd.date_range(last_day + pd.Timedelta(days=1), periods=7, freq="D", tz="UTC")
    forecast = pd.DataFrame({"day": forecast_days, "forecast_kwh": recent_average})
    forecast["estimated_cost_gbp"] = (
        forecast["forecast_kwh"] * float(unit_rate_pence) + float(standing_charge_pence)
    ) / 100
    return forecast
