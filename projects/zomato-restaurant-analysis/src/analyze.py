from __future__ import annotations

import argparse
import re
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
CHARTS = ROOT / "charts"


def key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


ALIASES = {
    "name": ["name", "restaurantname"],
    "location": ["location", "city", "locality"],
    "rating": ["rate", "rating", "aggregaterating"],
    "votes": ["votes", "votecount"],
    "approx_cost_for_two": ["approxcostfortwopeople", "approxcostfortwo", "averagecostfortwo"],
    "online_order": ["onlineorder", "hasonlinedelivery", "onlineordering"],
    "book_table": ["booktable", "hastablebooking"],
    "cuisines": ["cuisines", "cuisine"],
    "restaurant_type": ["resttype", "restauranttype"],
    "listing_type": ["listedintype"],
    "listing_city": ["listedincity"],
}


def locate_csv(input_path: str | None, download: bool) -> Path:
    if input_path:
        p = Path(input_path).expanduser()
        if p.is_dir():
            candidates = sorted(p.rglob("*.csv"))
            if not candidates:
                raise FileNotFoundError(f"No CSV found in {p}")
            return candidates[0]
        if not p.exists():
            raise FileNotFoundError(p)
        return p
    local = ROOT / "data" / "raw" / "zomato.csv"
    if local.exists():
        return local
    if download:
        import kagglehub
        folder = Path(kagglehub.dataset_download("rishikeshkonapure/zomato"))
        candidates = sorted(folder.rglob("*.csv"))
        if not candidates:
            raise FileNotFoundError(f"KaggleHub returned {folder}, but no CSV was found")
        return candidates[0]
    raise FileNotFoundError("Put the Kaggle CSV at data/raw/zomato.csv, pass --input, or use --download")


def parse_number(series: pd.Series) -> pd.Series:
    cleaned = series.astype("string").str.replace(",", "", regex=False).str.extract(r"(-?\d+(?:\.\d+)?)", expand=False)
    return pd.to_numeric(cleaned, errors="coerce")


def load_clean(path: Path) -> tuple[pd.DataFrame, dict]:
    try:
        encoding = "utf-8"
        source_columns = list(pd.read_csv(path, encoding=encoding, nrows=0).columns)
    except UnicodeDecodeError:
        encoding = "latin-1"
        source_columns = list(pd.read_csv(path, encoding=encoding, nrows=0).columns)
    source_by_key = {key(c): c for c in source_columns}
    selected_sources = [source_by_key[alias] for aliases in ALIASES.values() for alias in aliases if alias in source_by_key]
    selected_sources = list(dict.fromkeys(selected_sources))
    # Avoid loading long review/menu fields; they add hundreds of MB but are not used here.
    # Load full records to preserve row parsing around embedded commas/newlines in review text;
    # discard high-volume text fields immediately after standardizing the analysis columns.
    raw = pd.read_csv(path, encoding=encoding, low_memory=False)
    input_rows = len(raw)
    colmap = {key(c): c for c in raw.columns}
    rename = {}
    for target, choices in ALIASES.items():
        for candidate in choices:
            if candidate in colmap:
                rename[colmap[candidate]] = target
                break
    df = raw.rename(columns=rename).copy()
    for col in ["name", "location", "cuisines", "online_order", "book_table", "restaurant_type", "listing_type", "listing_city"]:
        if col not in df:
            df[col] = pd.NA
        df[col] = df[col].astype("string").str.strip().replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
    if "rating" not in df:
        df["rating"] = pd.NA
    df["rating"] = parse_number(df["rating"])
    df.loc[~df["rating"].between(0, 5), "rating"] = pd.NA
    if "votes" not in df:
        df["votes"] = pd.NA
    df["votes"] = parse_number(df["votes"])
    if "approx_cost_for_two" not in df:
        df["approx_cost_for_two"] = pd.NA
    df["approx_cost_for_two"] = parse_number(df["approx_cost_for_two"])
    for col in ["online_order", "book_table"]:
        normalized = df[col].str.lower()
        df[col] = normalized.map({"yes": "Yes", "no": "No", "true": "Yes", "false": "No", "1": "Yes", "0": "No"}).fillna("Unknown")
    before_dedupe = len(df)
    df = df.drop_duplicates().copy()
    df["price_band"] = pd.cut(df["approx_cost_for_two"], bins=[-1, 500, 1000, 2000, float("inf")], labels=["Budget (≤500)", "Mid (501–1,000)", "Premium (1,001–2,000)", "High (>2,000)"])
    df["price_band"] = df["price_band"].astype("string").fillna("Unknown")
    # Exclude page URLs, review text, menus, phone numbers, and addresses from this analytics model.
    # These fields inflate the model without supporting the questions in the dashboard.
    model_columns = ["name", "location", "rating", "votes", "approx_cost_for_two", "online_order", "book_table", "cuisines", "restaurant_type", "listing_type", "listing_city", "price_band"]
    df = df[model_columns].copy()
    df = df.reset_index(drop=True)
    quality = {
        "input_file": path.name, "input_rows": input_rows, "rows_after_exact_deduplication": len(df),
        "duplicate_rows_removed": before_dedupe - len(df), "rating_missing_after_cleaning": int(df.rating.isna().sum()),
        "cost_missing_after_cleaning": int(df.approx_cost_for_two.isna().sum()),
        "location_missing": int(df.location.isna().sum()), "columns_in_source": source_columns,
    }
    return df, quality


def write_outputs(df: pd.DataFrame, quality: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True); REPORTS.mkdir(parents=True, exist_ok=True); CHARTS.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "restaurants_clean.csv", index=False)
    pd.DataFrame([quality]).to_json(OUT / "data_quality.json", orient="records", indent=2)
    by_location = df.groupby("location", dropna=True).agg(restaurants=("name", "size"), avg_rating=("rating", "mean"), avg_cost=("approx_cost_for_two", "mean")).query("restaurants >= 20").sort_values("restaurants", ascending=False)
    by_location.to_csv(OUT / "location_summary.csv")
    cuisines = df[["cuisines", "rating"]].dropna(subset=["cuisines"]).copy()
    cuisines["cuisine"] = cuisines.cuisines.str.split(r"\s*,\s*")
    cuisines = cuisines.explode("cuisine").groupby("cuisine").agg(restaurants=("cuisine", "size"), avg_rating=("rating", "mean")).query("restaurants >= 20").sort_values("restaurants", ascending=False)
    cuisines.to_csv(OUT / "cuisine_summary.csv")
    db = OUT / "zomato.db"
    if db.exists():
        db.unlink()
    with sqlite3.connect(db) as con:
        df.to_sql("restaurants", con, if_exists="replace", index=False)
        cuisines.reset_index().to_sql("restaurant_cuisines", con, if_exists="replace", index=False)
    make_charts(df, by_location, cuisines)
    write_report(df, quality, by_location, cuisines)


def make_charts(df: pd.DataFrame, locations: pd.DataFrame, cuisines: pd.DataFrame) -> None:
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(9, 5)); df.rating.dropna().plot.hist(bins=20, ax=ax, color="#e4572e", edgecolor="white")
    ax.set(title="Restaurant rating distribution", xlabel="Rating (out of 5)", ylabel="Restaurant listings"); fig.tight_layout(); fig.savefig(CHARTS / "rating_distribution.png", dpi=160); plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 5)); locations.head(12).sort_values("restaurants").restaurants.plot.barh(ax=ax, color="#178f8a")
    ax.set(title="Restaurant listings by location (top 12)", xlabel="Listings", ylabel=""); fig.tight_layout(); fig.savefig(CHARTS / "top_locations.png", dpi=160); plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 5)); cuisines.head(12).sort_values("restaurants").restaurants.plot.barh(ax=ax, color="#f2a541")
    ax.set(title="Most common cuisine labels (top 12)", xlabel="Listings mentioning cuisine", ylabel=""); fig.tight_layout(); fig.savefig(CHARTS / "top_cuisines.png", dpi=160); plt.close(fig)
    price = df.dropna(subset=["rating", "approx_cost_for_two"])
    if len(price):
        fig, ax = plt.subplots(figsize=(8, 5)); price.boxplot(column="rating", by="price_band", ax=ax, grid=False, rot=20)
        fig.suptitle(""); ax.set(title="Ratings across approximate cost bands", xlabel="Approximate cost for two", ylabel="Rating (out of 5)"); fig.tight_layout(); fig.savefig(CHARTS / "rating_by_price.png", dpi=160); plt.close(fig)


def write_report(df: pd.DataFrame, quality: dict, locations: pd.DataFrame, cuisines: pd.DataFrame) -> None:
    rated = df.dropna(subset=["rating"])
    online = df[df.online_order.isin(["Yes", "No"])].groupby("online_order").rating.agg(["count", "mean"])
    online_lines = "\n".join(f"- {flag}: {int(row['count']):,} listings with ratings; mean rating {row['mean']:.2f}/5." for flag, row in online.iterrows()) or "- Not enough online-order data to compare."
    loc = locations.head(5)
    loc_lines = "\n".join(f"- {name}: {int(row.restaurants):,} listings; mean rating {row.avg_rating:.2f}/5." for name, row in loc.iterrows())
    cuisine_lines = "\n".join(f"- {name}: {int(row.restaurants):,} listings; mean rating {row.avg_rating:.2f}/5." for name, row in cuisines.head(5).iterrows())
    text = f"""# Zomato Restaurant Analysis: Findings

## Dataset snapshot

- Rows in source: {quality['input_rows']:,}
- Exact duplicate rows removed: {quality['duplicate_rows_removed']:,}
- Rows retained: {len(df):,}
- Listings with a parsed rating: {len(rated):,} ({len(rated)/max(1,len(df)):.1%})
- Median rating: {rated.rating.median():.2f}/5
- Median approximate cost for two: ₹{df.approx_cost_for_two.median():,.0f}

## What the data shows

### Restaurant availability

Top locations by listing count (locations with at least 20 listings):
{loc_lines or '- No location has at least 20 listings.'}

### Cuisine mix

Most common cuisine labels (locations with at least 20 listings):
{cuisine_lines or '- No cuisine label has at least 20 listings.'}

### Online ordering and ratings

{online_lines}

## Interview-ready interpretation

Use these as descriptive signals. Higher listing counts indicate where this dataset has more coverage, not necessarily current demand. Compare average ratings only alongside sample size and votes. Online-order availability is not evidence that ordering caused a rating difference.

## Data quality notes

- Source: `{quality['input_file']}`
- Missing parsed ratings: {quality['rating_missing_after_cleaning']:,}
- Missing parsed costs: {quality['cost_missing_after_cleaning']:,}
- Missing locations: {quality['location_missing']:,}
- Ratings outside 0–5 and non-numeric values are set to missing, not imputed.
- Currency is assumed to be Indian rupees for the Bengaluru dataset; confirm the selected Kaggle file's geography before presenting costs.
"""
    (REPORTS / "insights.md").write_text(text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean and analyze the Kaggle Zomato restaurant dataset")
    parser.add_argument("--input", help="CSV file or folder downloaded from Kaggle")
    parser.add_argument("--download", action="store_true", help="Download dataset via KaggleHub")
    args = parser.parse_args()
    path = locate_csv(args.input, args.download)
    OUT.mkdir(parents=True, exist_ok=True)
    for previous in [OUT / "restaurants_clean.csv", OUT / "zomato.db"]:
        if previous.exists():
            previous.unlink()
    df, quality = load_clean(path)
    write_outputs(df, quality)
    print(f"Analyzed {len(df):,} rows from {path}")
    print(f"Outputs: {OUT}, {CHARTS}, {REPORTS / 'insights.md'}")


if __name__ == "__main__":
    main()
