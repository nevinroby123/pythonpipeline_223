from pathlib import Path

import pandas as pd
import pytest

from energy_pipeline import build_daily_summary, clean_readings, find_usage_spikes, forecast_next_week


def test_clean_readings_drops_invalid_and_duplicate_rows():
    raw = pd.DataFrame({
        "Timestamp": [
            "2026-12-01T00:00:00Z",
            "2026-12-01T00:00:00Z",
            "not-a-time",
            "2026-12-01T02:00:00Z",
        ],
        "KWH": [1.0, 1.5, 2.0, -0.5],
    })

    cleaned, report = clean_readings(raw)

    assert len(cleaned) == 1
    assert cleaned.iloc[0]["kwh"] == 1.5
    assert report == {
        "raw_rows": 4,
        "invalid_rows": 2,
        "duplicate_rows": 1,
        "accepted_rows": 1,
    }


def test_clean_readings_requires_both_columns():
    with pytest.raises(ValueError, match="timestamp"):
        clean_readings(pd.DataFrame({"usage": [1.0]}))


def test_daily_summary_applies_unit_and_standing_charges():
    readings = pd.DataFrame({
        "timestamp": [
            "2026-12-01T00:00:00Z",
            "2026-12-01T01:00:00Z",
            "2026-12-02T00:00:00Z",
        ],
        "kwh": [1.0, 1.0, 1.0],
    })

    summary = build_daily_summary(readings, unit_rate_pence=30, standing_charge_pence=60)

    assert summary["daily_kwh"].tolist() == [2.0, 1.0]
    assert summary["estimated_cost_gbp"].round(2).tolist() == [1.20, 0.90]


def test_spike_detection_compares_to_previous_week():
    daily = pd.DataFrame({
        "day": pd.date_range("2026-12-01", periods=9, tz="UTC"),
        "daily_kwh": [10.0] * 8 + [20.0],
    })

    result = find_usage_spikes(daily)

    assert result.iloc[-1]["is_spike"]


def test_forecast_uses_latest_seven_days():
    daily = pd.DataFrame({
        "day": pd.date_range("2026-12-01", periods=7, tz="UTC"),
        "daily_kwh": [10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 20.0],
    })

    forecast = forecast_next_week(daily, unit_rate_pence=30, standing_charge_pence=60)

    assert len(forecast) == 7
    assert forecast.iloc[0]["day"] == pd.Timestamp("2026-12-08", tz="UTC")
    assert forecast.iloc[0]["forecast_kwh"] == pytest.approx(100 / 7)


def test_sample_data_includes_visible_usage_spikes():
    sample_file = Path(__file__).parents[1] / "sample_meter_readings.csv"
    readings, _ = clean_readings(pd.read_csv(sample_file))
    daily = build_daily_summary(readings)

    assert find_usage_spikes(daily)["is_spike"].sum() >= 2
