"""Generate the reproducible synthetic meter CSV used in the public demo."""

from datetime import datetime, timedelta, timezone
import csv
from pathlib import Path

START = datetime(2026, 11, 16, tzinfo=timezone.utc)
OUTPUT = Path(__file__).with_name("sample_meter_readings.csv")


def make_sample_rows():
    """Create one month of hourly, fictional household meter readings."""
    rows = []
    for day_index in range(30):
        for hour in range(24):
            timestamp = START + timedelta(days=day_index, hours=hour)
            usage = 0.22 + 0.12 * (1 + __import__("math").sin(hour / 24 * 2 * __import__("math").pi))
            if 6 <= hour <= 8:
                usage += 0.45
            if 17 <= hour <= 21:
                usage += 0.65
            if timestamp.weekday() >= 5:
                usage += 0.08
            if day_index == 17 and hour == 18:
                usage += 4.5
            if day_index == 24 and hour == 19:
                usage += 3.8
            rows.append({"timestamp": timestamp.isoformat(), "kwh": round(usage, 3)})
    return rows


def main():
    """Write all generated readings to the sample CSV file."""
    with OUTPUT.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["timestamp", "kwh"])
        writer.writeheader()
        writer.writerows(make_sample_rows())
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
