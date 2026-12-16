# Job Application Tracker

A local-first Streamlit app for keeping job applications, interview stages, follow-up dates, job links, and private notes in one place.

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

The tracker is designed to run on your own computer. Do not deploy it as a shared public app: application details and notes are personal, and this simple version stores them in a local CSV rather than using per-user accounts. The generated `applications.csv` is excluded from Git so it is not accidentally committed. Use **Download a backup CSV** to make a copy.

The sample companies and application records are fictional. Job listing links use example.com placeholders.
