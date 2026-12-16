# Home Energy Usage & Cost Monitor

A practical energy-monitoring project that turns smart-meter CSV readings into usage trends, estimated costs, and simple high-usage alerts.

## Architecture

- **Data pipeline** checks required columns, parses timestamps and energy values, removes invalid rows, and deduplicates timestamps.
- **SQLite** stores local readings so imported history is available between runs.
- **FastAPI** exposes endpoints for health checks, reading imports, reading history, and daily summaries.
- **Streamlit** displays usage charts, adjustable tariff estimates, and a simple one-week forecast.
- **Docker Compose** runs the dashboard and API with a shared persistent data volume.

The forecast uses the mean daily usage from the latest seven days. The spike alert compares each day with the median of the previous week. These are transparent baseline methods, not machine-learning predictions.

## Public demo

A read-only public demo uses the included fictional sample readings. It does not accept or store household meter data. [Open the live dashboard](https://home-energy-monitor-223.streamlit.app/).

## Run locally

Requires Python 3.10 or later.

1. Open a terminal in this folder.
2. Install dependencies:

        python -m pip install -r requirements.txt

3. Start the dashboard:

        streamlit run app.py

4. Start the API in a second terminal:

        uvicorn api:app --reload

Open the dashboard at http://localhost:8501 and the interactive API documentation at http://localhost:8000/docs.

The dashboard starts with fictional sample data. Importing a CSV stores cleaned readings in energy_readings.db beside the app. That database is ignored by Git and remains on your computer.

## CSV format

Provide two columns:

| Column | Meaning | Example |
| --- | --- | --- |
| timestamp | Reading time, preferably ISO 8601 with a timezone | 2026-12-01T08:00:00Z |
| kwh | Energy used in that interval, as a non-negative number | 0.42 |

Invalid timestamps, missing or non-numeric usage, negative usage, and duplicate timestamps are removed during import.

A reproducible, synthetic hourly dataset is included in sample_meter_readings.csv. Regenerate it with:

        python generate_sample_data.py

## API examples

Import a batch of readings:

        curl -X POST http://localhost:8000/readings/import -H "Content-Type: application/json" -d '[{"timestamp":"2026-12-01T08:00:00Z","kwh":0.42}]'

Read daily summaries with example tariff assumptions:

        curl "http://localhost:8000/summary/daily?unit_rate_pence=27&standing_charge_pence=60"

Use the Swagger UI at /docs to explore all endpoints.

## Docker Compose

With Docker installed, run both services and keep the SQLite database in a named volume:

        docker compose up --build

- Dashboard: http://localhost:8501
- API docs: http://localhost:8000/docs

Stop the services with Ctrl+C; the named volume keeps the local database between restarts.

## Tests

Install the development dependencies and run the pipeline tests:

        python -m pip install -r requirements-dev.txt
        python -m pytest

## Estimate and privacy notes

Enter the unit rate and standing charge from your own tariff to get a rough estimate. The calculation does not account for taxes, discounts, time-of-use rates, or supplier-specific rules. It is not a bill or financial advice.

Use the editable app locally for your own meter data. The public demo is a separate read-only app that reads only the fictional sample CSV. Do not deploy the local upload-enabled dashboard as a shared public app.
