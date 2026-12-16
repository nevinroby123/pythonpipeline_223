# Job Application Tracker

A local-first Streamlit app for keeping job applications, interview stages, follow-up dates, job links, and private notes in one place.

## Public demo

[Open the sample-only dashboard](https://job-app-tracker-223-demo.streamlit.app/). It is read-only and uses fictional records so visitors can explore the filters, application stages, and follow-up view without entering personal job-search details.

## Features

- Track each role from Saved through Applied, Assessment, Interview, Offer, Rejected, or Withdrawn.
- See counts for active applications, follow-ups due, and interviews or offers.
- Filter and search the application list.
- Edit or remove rows in the table, then save them.
- Export a CSV backup at any time.

## Run locally

1. Install Python 3.10 or later.
2. Open a terminal in this folder.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

The app opens in your browser. On the first run, it copies the fictional example rows from `sample_applications.csv` into `applications.csv`. Your changes are saved in that local file.

## Your data

Run the editable tracker locally on your own computer. The separate public demo uses `public_app.py`, which only reads the included fictional sample dataset and has no controls for entering or saving visitor data. The local app stores your personal tracker in `applications.csv`, excluded from Git. Use **Download a backup CSV** to make a copy.

The sample companies and application records are fictional. Job listing links use example.com placeholders.
