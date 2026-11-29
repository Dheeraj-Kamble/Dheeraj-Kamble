from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "restaurants_clean.csv"

st.set_page_config(page_title="Zomato Restaurant Analysis", page_icon="🍽️", layout="wide")
st.title("🍽️ Zomato Restaurant Analysis")
st.caption("Explore historical restaurant listings by location, cuisine, rating, price, and online ordering.")
if not DATA.exists():
    st.info("Run `python src/analyze.py --input <path-to-kaggle-csv>` first. See the README for setup.")
    st.stop()

df = pd.read_csv(DATA)
locations = ["All"] + sorted(df.location.dropna().astype(str).unique().tolist())
cuisine_options = sorted({c.strip() for value in df.cuisines.dropna().astype(str) for c in value.split(",") if c.strip()})
c1, c2, c3 = st.columns(3)
location = c1.selectbox("Location", locations)
cuisine = c2.selectbox("Cuisine includes", ["All"] + cuisine_options)
price_band = c3.selectbox("Price band", ["All"] + sorted(df.price_band.dropna().astype(str).unique()))
view = df.copy()
if location != "All": view = view[view.location.astype(str) == location]
if cuisine != "All": view = view[view.cuisines.fillna("").str.contains(cuisine, case=False, regex=False)]
if price_band != "All": view = view[view.price_band.astype(str) == price_band]

rated = view.rating.dropna()
m1, m2, m3, m4 = st.columns(4)
m1.metric("Listings", f"{len(view):,}")
m2.metric("Average rating", f"{rated.mean():.2f}/5" if len(rated) else "N/A")
m3.metric("Median cost for two", f"₹{view.approx_cost_for_two.median():,.0f}" if view.approx_cost_for_two.notna().any() else "N/A")
m4.metric("Online ordering", f"{(view.online_order == 'Yes').mean():.0%}" if len(view) else "N/A")

left, right = st.columns(2)
with left:
    st.subheader("Ratings")
    st.bar_chart(rated.value_counts().sort_index())
with right:
    st.subheader("Listings by location")
    st.bar_chart(view.location.value_counts().head(15))

st.subheader("Top rated listings with at least 100 votes")
top = view[view.votes.fillna(0) >= 100].sort_values(["rating", "votes"], ascending=False)
show_cols = [c for c in ["name", "location", "rating", "votes", "approx_cost_for_two", "cuisines", "online_order"] if c in top]
st.dataframe(top[show_cols].head(100), use_container_width=True, hide_index=True)
st.caption("Dataset is a historical Kaggle snapshot. These are descriptive comparisons, not causal findings or current market coverage.")
