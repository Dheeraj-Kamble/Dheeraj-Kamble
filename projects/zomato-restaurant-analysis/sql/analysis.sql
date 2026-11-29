-- Queries run against the `restaurants` table in data/processed/zomato.db.

-- 1. Coverage and completeness by location
SELECT location, COUNT(*) AS restaurants,
       ROUND(AVG(rating), 2) AS avg_rating,
       ROUND(AVG(approx_cost_for_two), 0) AS avg_cost_for_two
FROM restaurants
WHERE location IS NOT NULL
GROUP BY location
HAVING COUNT(*) >= 20
ORDER BY restaurants DESC
LIMIT 20;

-- 2. Most common cuisine labels (the analysis expands comma-separated cuisines)
SELECT cuisine, COUNT(*) AS restaurant_count,
       ROUND(AVG(rating), 2) AS avg_rating
FROM restaurant_cuisines
GROUP BY cuisine
HAVING COUNT(*) >= 20
ORDER BY restaurant_count DESC
LIMIT 20;

-- 3. Rating and online-ordering comparison; descriptive, not causal
SELECT online_order, COUNT(*) AS restaurants,
       ROUND(AVG(rating), 2) AS avg_rating,
       ROUND(AVG(votes), 1) AS avg_votes
FROM restaurants
GROUP BY online_order
ORDER BY restaurants DESC;

-- 4. Price bands
SELECT price_band, COUNT(*) AS restaurants,
       ROUND(AVG(rating), 2) AS avg_rating,
       ROUND(AVG(votes), 1) AS avg_votes
FROM restaurants
WHERE approx_cost_for_two IS NOT NULL
GROUP BY price_band
ORDER BY MIN(approx_cost_for_two);

-- 5. Strong-rated, well-reviewed restaurants (minimum vote threshold limits tiny samples)
SELECT name, location, rating, votes, approx_cost_for_two, cuisines
FROM restaurants
WHERE rating >= 4.0 AND votes >= 100
ORDER BY rating DESC, votes DESC
LIMIT 25;
