# Dublin Housing Affordability Observatory

An interactive dashboard for comparing first-time-buyer purchase prices and private rents across Dublin's four local authorities. It also lets a household explore how income, savings, mortgage rate, and term change a simplified purchase scenario.

**[Open the public dashboard](https://dublin-housing.streamlit.app/)**

## Features

- Compares RTB/ESRI standardised rents for new and existing tenancies across Dublin City, Fingal, South Dublin, and Dún Laoghaire-Rathdown.
- Compares CSO median purchase prices for first-time buyers across the same local authorities.
- Shows a separate citywide CSO median price and price-index change, with its own observation period.
- Estimates a mortgage payment, deposit guide, borrowing limit, and remaining cash gap from editable household inputs.
- Shows source links, periods, definitions, and a downloadable copy of the exact CSV snapshot used by the app.

## Run locally

Requires Python 3.10 or later.

1. Open a terminal in this folder.
2. Install dependencies:

        python -m pip install -r requirements.txt

3. Start the dashboard:

        streamlit run app.py

## Data snapshot

`data/market_snapshot.csv` contains the data used by the dashboard. The source and observation period are stored on every row.

| Measure | Period | Source |
| --- | --- | --- |
| Dublin first-time-buyer median purchase price by local authority | 2024 | [CSO First-time Buyers 2022–2024](https://www.cso.ie/en/releasesandpublications/fp/fp-ftb/firsttimebuyers2022-2024/properties/) |
| Dublin median residential sale price and annual RPPI change | 12 months to September 2026 | [CSO Residential Property Price Index, September 2026](https://www.cso.ie/en/releasesandpublications/ep/p-rppi/residentialpropertypriceindexseptember2026/) |
| Standardised average rent for new and existing tenancies by local authority | Q2 2026 | [RTB/ESRI Rent Index, Q2 2026](https://www.rtb.ie/wp-content/uploads/2026/12/RTB-Rent-Index-Q2-2026-Final.pdf) |

The CSO first-time-buyer local-authority table is the latest dedicated series used here and is for 2024. The newer citywide sale-price figure is a different measure and is displayed separately. The RTB/ESRI rent index is based on registered tenancy data and reports standardised averages; it is not a listing price for a particular home.

To refresh the snapshot, update the CSV values and periods from the linked source releases, keep the same column names, and update this table if the source period changes. The dashboard intentionally uses a checked-in snapshot rather than depending on a live API at runtime, so the public demo is repeatable and its numbers remain inspectable.

## How the scenario works

- **Mortgage payment:** standard amortising-loan formula using the entered annual rate and term.
- **Income limit:** four times gross annual household income as a simplified first-time-buyer loan-to-income guide.
- **Loan-to-value limit:** the estimated loan is capped at 90% of the reference purchase price, corresponding to a 10% deposit guide.
- **Cash gap:** the amount still needed after the user's savings and the estimated loan limit are applied.
- **Rent share:** selected area's new-tenancy standardised rent divided by the user-entered net monthly household income.

The 4× and 90% values reflect standard Central Bank mortgage measures for first-time buyers. Exceptions can apply, and a lender assesses more than these two limits. The estimate excludes taxes, legal fees, insurance, maintenance, lender stress testing, and other household commitments. It is an educational scenario, not financial or mortgage advice.

## Privacy

The app does not write scenario inputs to the CSV, a database, or another application store. Values are used to calculate results during the active Streamlit session. When using a hosted copy, inputs are processed by that hosting service; use hypothetical values if you do not want to share personal financial details with the host.

## Project files

```text
dublin-housing-affordability/
├── app.py
├── affordability.py
├── data_loader.py
├── data/
│   └── market_snapshot.csv
├── requirements.txt
└── README.md
```

