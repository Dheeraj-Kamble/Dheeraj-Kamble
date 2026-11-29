# Zomato restaurant analysis

A portfolio case study using Kaggle’s Bengaluru restaurant listings. The goal is to understand how listings, cuisines, ratings, price, and online ordering vary across the city.

## What I found

- BTM has the most listings in this snapshot, with 5,124. HSR and Koramangala 5th Block follow, each with about 2,500.
- North Indian is the most common cuisine label (21,085 listings), followed by Chinese (15,547).
- Restaurants marked as offering online ordering average 3.72/5, compared with 3.66/5 for those without it. This small difference is descriptive; it does not show that online ordering causes better ratings.
- 41,665 of 51,717 listings have a usable rating. The median rating is 3.7/5, and the median listed cost for two is ₹400.

The numbers describe this historical dataset only. Listing volume is not a measure of current demand, and listings may be duplicates or out of date.

## Dashboard

The image below is a static overview built from the dataset:

![Bengaluru restaurant analysis dashboard](dashboard_preview.png)

The project also includes a Streamlit dashboard for interactive exploration. A Power BI import file is generated locally when the analysis runs; this repository does not include a `.pbix` report.

**Tools:** Python/pandas for cleaning and analysis · SQL for business queries · Power BI for loading the cleaned dataset and building report visuals. The static preview charts are rendered in Python; they are not screenshots of a Power BI report.

## How to reproduce it

Download the CSV from [Kaggle: Zomato Restaurants](https://www.kaggle.com/datasets/rishikeshkonapure/zomato). The original and row-level processed data are not committed to this repository; the scripts create them locally.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/analyze.py --download
```

KaggleHub may ask you to sign in or configure a Kaggle API token. If the CSV is already downloaded, run:

```powershell
python src/analyze.py --input "C:\path\to\zomato.csv"
```

This creates a cleaned CSV for Power BI, summary tables, a SQLite database, charts, and `reports/insights.md`. To explore the interactive dashboard, run `streamlit run src/dashboard.py`.

In Power BI Desktop, select **Get data → Text/CSV**, choose `data/processed/restaurants_clean.csv`, and load it. Numeric fields include `rating`, `votes`, and `approx_cost_for_two`; location, cuisine, price band, and service options can be used for grouping or slicers.

## Skills shown

- Cleaning inconsistent ratings, prices, and yes/no fields with Python and pandas.
- Checking missing values and exact duplicates without filling missing ratings with guesses.
- Summarizing location, cuisine, pricing, ratings, and service options.
- Writing SQL queries for rankings and grouped comparisons.
- Presenting findings in charts, an interactive Streamlit view, and a Power BI-ready dataset.

## Data and limitations

The source is the [Kaggle Zomato dataset](https://www.kaggle.com/datasets/rishikeshkonapure/zomato), a historical snapshot of Bengaluru listings. It is not current restaurant coverage. Ratings and costs may be stale, a listing is not necessarily a unique operating business, and ordering availability does not indicate sales. Results should be treated as descriptive, not causal.
