# Recruitment Pipeline Insights

An interactive dashboard for reviewing hiring funnel conversion, sourcing outcomes, time to hire, and applications waiting too long in a stage. The public demo uses synthetic data only. A local copy can analyze a CSV export with the documented schema.

## Preview

![Static dashboard preview made from the included synthetic demo data](assets/dashboard-preview.png)

This image is a static preview of the dashboard layout. Run the app locally to use its filters, hover details, and upload your own CSV.
## Run locally

From this directory, install dependencies and start the dashboard:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser. The included `application_events.csv` is synthetic and contains anonymized candidate IDs only.

## Use your own data locally

The public demo intentionally does not accept uploads. To analyze your own data, run a local copy and replace `application_events.csv` with your own CSV. Keep one row per application stage event and use these columns:

| Column | Meaning |
| --- | --- |
| `application_id` | Stable ID for one application |
| `candidate_id` | An anonymized candidate identifier |
| `role` | Job title or requisition name |
| `source` | Where the application came from |
| `stage` | Stage reached in this event |
| `changed_at` | Date the application entered the stage (`YYYY-MM-DD`) |

Supported stages are `Applied`, `Screening`, `Interview`, `Final Interview`, `Offer`, `Hired`, and `Rejected`. Keep one row for each stage transition. The app uses the latest event to identify the current stage.

## What the dashboard shows

- **Pipeline KPIs:** applications, active applications, hires, and median days from application to hire.
- **Hiring funnel:** number of distinct applications that reached each stage.
- **Stage conversion:** share moving from one stage to the next.
- **Source performance:** application volume, hires, and hire rate by source.
- **Applications to review:** active applications whose last stage change exceeds the selected number of days.
- **Filters:** role, source, application date range, and stage-age threshold.

The funnel uses application history, while the active list uses each application's most recent event. The hire rate is descriptive and should be interpreted alongside volume and role mix.

## Privacy and responsible use

The public demo uses synthetic data. For local analysis, use anonymized IDs and avoid names, contact details, protected characteristics, or other sensitive personal data. This dashboard is for process analysis; it does not rank candidates or recommend hiring decisions. Review the data and context before acting on any apparent bottleneck.

## Project structure

```text
recruitment-pipeline-insights/
├── app.py
├── application_events.csv
├── generate_sample_data.py
├── requirements.txt
└── README.md
```
