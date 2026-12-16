"""FastAPI endpoints for importing and reading smart-meter data."""

from datetime import datetime
from typing import Annotated

import pandas as pd
from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

from database import get_readings, save_readings
from energy_pipeline import build_daily_summary, clean_readings, find_usage_spikes

app = FastAPI(
    title="Home Energy Monitor API",
    description="Local API for validating, storing, and summarizing household meter readings.",
    version="1.0.0",
)


class ReadingPoint(BaseModel):
    """A single hourly meter reading."""

    timestamp: datetime
    kwh: float = Field(ge=0, description="Energy used in kilowatt-hours")


@app.get("/health")
def health():
    """Report that the API is available."""
    return {"status": "ok"}


@app.post("/readings/import")
def import_readings(points: list[ReadingPoint]):
    """Validate and store a batch of readings in the local SQLite database."""
    data = pd.DataFrame([point.model_dump() for point in points])
    clean, report = clean_readings(data)
    saved = save_readings(clean)
    return {"saved_rows": saved, "data_quality": report}


@app.get("/readings")
def list_readings(
    start: Annotated[datetime | None, Query(description="Optional UTC start timestamp")] = None,
    end: Annotated[datetime | None, Query(description="Optional UTC end timestamp")] = None,
):
    """Return stored readings, optionally limited to a time window."""
    readings = get_readings()
    if start is not None:
        start_time = pd.Timestamp(start)
        start_time = start_time.tz_localize("UTC") if start_time.tzinfo is None else start_time.tz_convert("UTC")
        readings = readings[readings["timestamp"] >= start_time]
    if end is not None:
        end_time = pd.Timestamp(end)
        end_time = end_time.tz_localize("UTC") if end_time.tzinfo is None else end_time.tz_convert("UTC")
        readings = readings[readings["timestamp"] <= end_time]
    return readings.assign(timestamp=readings["timestamp"].astype(str)).to_dict("records")


@app.get("/summary/daily")
def daily_summary(
    unit_rate_pence: Annotated[float, Query(gt=0, le=500)] = 27.0,
    standing_charge_pence: Annotated[float, Query(ge=0, le=500)] = 60.0,
):
    """Return daily usage, estimated cost, and unusual usage days."""
    summary = build_daily_summary(get_readings(), unit_rate_pence, standing_charge_pence)
    result = find_usage_spikes(summary)
    if result.empty:
        return []
    result["day"] = result["day"].astype(str)
    return result.to_dict("records")
