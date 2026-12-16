# Practical Python Projects

Small, complete Python projects built around real workflows. Each project includes a runnable app, example data, and setup instructions.

## Featured project: Recruitment Pipeline Insights

An interactive dashboard for reviewing hiring funnel conversion, sourcing outcomes, time to hire, and applications that may need attention. The public demo uses synthetic, anonymized sample data; a local copy can analyze a CSV export.

![Recruitment dashboard preview](projects/recruitment-pipeline-insights/assets/dashboard-preview.png)

- [Project guide and demo data](projects/recruitment-pipeline-insights/README.md)
- [Run the dashboard](projects/recruitment-pipeline-insights/README.md#run-locally)
- [Dashboard source](projects/recruitment-pipeline-insights/app.py)

## Personal Expense and Subscription Tracker

A CSV-based tool that summarizes monthly spending, flags repeated merchant descriptions, and creates a spending chart.

- [Setup and usage](README-expense-tracker.md)
- Run it from the repository root with `python main.py`.

## Job Application Tracker

A local-first dashboard for tracking application stages, interviews, and follow-up dates. Personal tracker data stays in a local CSV file.

- [Project guide and setup](projects/job-application-tracker/README.md)
- [Dashboard source](projects/job-application-tracker/app.py)
- [Fictional sample data](projects/job-application-tracker/sample_applications.csv)

## Job Application Tracker

A local tracker for organizing job applications, interview stages, and follow-ups, with a separate read-only public demo using fictional sample records.

- [Open the public sample dashboard](https://job-app-tracker-223-demo.streamlit.app/)
- [Project guide and local setup](projects/job-application-tracker/README.md)
- [Local tracker source](projects/job-application-tracker/app.py)
- [Public sample-only app source](projects/job-application-tracker/public_app.py)

## Grocery & Food Waste Planner

A pantry and shopping planner that highlights food nearing its use-by date and estimates the cost of a grocery list.

- [Open the public sample dashboard](https://grocery-waste-planner-223.streamlit.app/)
- [Project guide and local setup](projects/grocery-waste-planner/README.md)
- [Local editable app](projects/grocery-waste-planner/app.py)
- [Read-only public demo](projects/grocery-waste-planner/public_app.py)

## Home Energy Usage & Cost Monitor

An intermediate project that cleans smart-meter CSV data, stores readings in SQLite, exposes a FastAPI service, and visualizes usage and estimated costs.

- [Open the public sample dashboard](https://home-energy-monitor-223.streamlit.app/)
- [Project guide, architecture, and local setup](projects/home-energy-monitor/README.md)
- [Local Streamlit dashboard](projects/home-energy-monitor/app.py)
- [FastAPI service](projects/home-energy-monitor/api.py)

## Private Document Search

A local-first document knowledge base that searches PDF, DOCX, TXT, Markdown, and CSV files, then returns ranked passages with source references. The public demo uses fictional sample documents only.

- [Open the public sample search demo](https://document-search-223.streamlit.app/)
- [Project guide and local setup](projects/private-document-search/README.md)
- [Local Streamlit app](projects/private-document-search/app.py)
- [FastAPI service](projects/private-document-search/api.py)

## Dublin Housing Affordability Observatory

An interactive Dublin dashboard comparing first-time-buyer purchase prices, new and existing tenancy rents, and an editable household affordability scenario. The market snapshot is sourced from CSO and RTB/ESRI releases, with periods and assumptions shown in the app.

- [Open the public dashboard](https://dublin-housing.streamlit.app/)\n- [Project guide, sources, and local setup](projects/dublin-housing-affordability/README.md)
- [Dashboard source](projects/dublin-housing-affordability/app.py)
- [Downloadable market-data snapshot](projects/dublin-housing-affordability/data/market_snapshot.csv)

## Technology

Python, pandas, Streamlit, Plotly, and CSV-based data workflows.

## Data and privacy

The recruitment dashboard's sample dataset is synthetic and uses anonymized candidate IDs. Avoid uploading names, contact details, protected characteristics, or other sensitive personal information. The dashboard provides process insights; it does not rank candidates or recommend hiring decisions.
