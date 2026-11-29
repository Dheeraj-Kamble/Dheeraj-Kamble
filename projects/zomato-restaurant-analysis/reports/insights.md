# Zomato Restaurant Analysis: Findings

## Dataset snapshot

- Rows in source: 51,717
- Exact duplicate rows removed: 0
- Rows retained: 51,717
- Listings with a parsed rating: 41,665 (80.6%)
- Median rating: 3.70/5
- Median approximate cost for two: ₹400

## What the data shows

### Restaurant availability

Top locations by listing count (locations with at least 20 listings):
- BTM: 5,124 listings; mean rating 3.57/5.
- HSR: 2,523 listings; mean rating 3.67/5.
- Koramangala 5th Block: 2,504 listings; mean rating 4.01/5.
- JP Nagar: 2,235 listings; mean rating 3.68/5.
- Whitefield: 2,144 listings; mean rating 3.62/5.

### Cuisine mix

Most common cuisine labels (locations with at least 20 listings):
- North Indian: 21,085 listings; mean rating 3.64/5.
- Chinese: 15,547 listings; mean rating 3.61/5.
- South Indian: 8,644 listings; mean rating 3.61/5.
- Fast Food: 8,096 listings; mean rating 3.61/5.
- Biryani: 6,492 listings; mean rating 3.55/5.

### Online ordering and ratings

- No: 14,459 listings with ratings; mean rating 3.66/5.
- Yes: 27,206 listings with ratings; mean rating 3.72/5.

## Interview-ready interpretation

Use these as descriptive signals. Higher listing counts indicate where this dataset has more coverage, not necessarily current demand. Compare average ratings only alongside sample size and votes. Online-order availability is not evidence that ordering caused a rating difference.

## Data quality notes

- Source CSV: `zomato.csv` from the Kaggle dataset linked in the README.
- Missing parsed ratings: 10,052
- Missing parsed costs: 346
- Missing locations: 21
- Ratings outside 0–5 and non-numeric values are set to missing, not imputed.
- Currency is assumed to be Indian rupees for the Bengaluru dataset; confirm the selected Kaggle file's geography before presenting costs.
