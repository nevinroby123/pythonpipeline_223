# Grocery & Food Waste Planner

A local-first Streamlit dashboard for keeping a household pantry organized, spotting food to use soon, and estimating a shopping list against a weekly budget.

## Public demo

[Open the sample-only dashboard](https://grocery-waste-planner-223.streamlit.app/). It uses fictional pantry and shopping data and is read-only. Visitors can explore the charts and filters without entering household information.

## Features

- See pantry totals and items approaching their use-by date.
- Filter and search the pantry, then edit quantities and dates.
- Build a shopping list with quantities, priorities, and estimated costs.
- Compare the list total with a weekly grocery budget.
- Save your pantry and shopping list as local CSV files.

## Run the editable app locally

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

The first run copies the fictional examples to `pantry.csv` and `shopping_list.csv`. The app saves your changes in those files beside the script.

## Data and privacy

Use the editable version locally on your own computer. Household inventory and shopping details can be personal, so do not deploy `app.py` as a shared public app. The separate `public_app.py` only reads the included fictional sample files and has no controls for entering or saving visitor data. The local CSV files are excluded from Git by `.gitignore`.
