"""Load and validate the small, versioned market-data snapshot."""

from pathlib import Path

import pandas as pd


DATA_FILE = Path(__file__).parent / "data" / "market_snapshot.csv"
EXPECTED_COLUMNS = {
    "area", "series", "metric", "value", "period", "source", "source_url"
}


def load_market_data(path=DATA_FILE):
    """Read the CSV snapshot and fail clearly if its schema is incomplete."""
    data = pd.read_csv(path)
    missing_columns = EXPECTED_COLUMNS - set(data.columns)
    if missing_columns:
        raise ValueError(f"Market data is missing columns: {sorted(missing_columns)}")
    data["value"] = pd.to_numeric(data["value"], errors="raise")
    return data


def get_area_metric(data, area, series, metric):
    """Get one value from a named area/series/metric combination."""
    matches = data.loc[
        (data["area"] == area)
        & (data["series"] == series)
        & (data["metric"] == metric),
        "value",
    ]
    if matches.empty:
        return None
    return float(matches.iloc[0])

