"""SQLite storage helpers for local meter readings."""

import os
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

DEFAULT_DATABASE = Path(__file__).with_name("energy_readings.db")
DATABASE_PATH = Path(os.environ.get("ENERGY_DATABASE_PATH", str(DEFAULT_DATABASE)))


def connect():
    """Open the configured local database and ensure the readings table exists."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA busy_timeout = 5000")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS readings (
            timestamp TEXT PRIMARY KEY,
            kwh REAL NOT NULL CHECK (kwh >= 0)
        )
        """
    )
    return connection


def save_readings(readings):
    """Insert or update cleaned readings by timestamp."""
    if readings.empty:
        return 0
    values = [
        (row.timestamp.isoformat(), float(row.kwh))
        for row in readings.itertuples(index=False)
    ]
    with closing(connect()) as connection:
        connection.executemany(
            "INSERT OR REPLACE INTO readings (timestamp, kwh) VALUES (?, ?)",
            values,
        )
        connection.commit()
    return len(values)


def get_readings():
    """Return all readings in chronological order as a DataFrame."""
    with closing(connect()) as connection:
        readings = pd.read_sql_query(
            "SELECT timestamp, kwh FROM readings ORDER BY timestamp",
            connection,
        )
    if not readings.empty:
        readings["timestamp"] = pd.to_datetime(readings["timestamp"], utc=True)
    return readings
