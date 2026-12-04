-- 07_business_questions.sql
-- The questions the dashboard answers, as plain queries. Run with
--   psql -d usedcars -f sql/07_business_questions.sql
-- Output from the latest run is saved in docs/results.md.

\echo '\n== Q1. Which states have the most listings, and is the same car dearer there? =='
-- price_index 1.10 = the same make, model and year is listed about 10% above
-- its national median in that state
SELECT state_name, census_region, listings, pct_of_us_listings,
       median_price, pct_pickup_truck, price_index
FROM mart.state_summary
ORDER BY listings DESC
LIMIT 10;

\echo '\n== Q1b. Most and least expensive states for the same car (states with 300+ listings) =='
(SELECT 'highest' AS side, state_name, listings, price_index
 FROM mart.state_summary WHERE listings >= 300 ORDER BY price_index DESC LIMIT 5)
UNION ALL
(SELECT 'lowest', state_name, listings, price_index
 FROM mart.state_summary WHERE listings >= 300 ORDER BY price_index ASC LIMIT 5);

\echo '\n== Q2. What are the 15 most-listed models, and their typical price, age and miles? =='
SELECT supply_rank, manufacturer, model_family, body_group, listings,
       median_price, median_age_years, median_miles
FROM mart.model_summary
ORDER BY supply_rank
LIMIT 15;

\echo '\n== Q2b. Share of listings by body type in each region =='
SELECT census_region,
       round(100.0 * avg((body_group = 'pickup/truck')::int), 1) AS pct_pickup_truck,
       round(100.0 * avg((body_group = 'suv')::int), 1)          AS pct_suv,
       round(100.0 * avg((body_group = 'car')::int), 1)          AS pct_car,
       round(100.0 * avg((body_group = 'van/minivan')::int), 1)  AS pct_van
FROM mart.listings
GROUP BY census_region
ORDER BY pct_pickup_truck DESC;

\echo '\n== Q3. Which brands lose value slowest? (% price change per year of age, cars 1-15 years old) =='
SELECT manufacturer, listings, median_price, pct_price_change_per_year, r_squared
FROM mart.brand_depreciation
ORDER BY pct_price_change_per_year DESC;

\echo '\n== Q3b. Slowest- and fastest-depreciating of the 25 most-listed models =='
(SELECT 'slowest' AS side, manufacturer, model_family, body_group, listings, pct_price_change_per_year
 FROM mart.model_depreciation ORDER BY pct_price_change_per_year DESC LIMIT 5)
UNION ALL
(SELECT 'fastest', manufacturer, model_family, body_group, listings, pct_price_change_per_year
 FROM mart.model_depreciation ORDER BY pct_price_change_per_year ASC LIMIT 5);

\echo '\n== Q3c. Value at 5 vs 10 years for the top models (median asking price) =='
SELECT manufacturer, model_family,
       max(median_price) FILTER (WHERE vehicle_age = 5)  AS price_at_5_years,
       max(median_price) FILTER (WHERE vehicle_age = 10) AS price_at_10_years,
       round((100.0 * max(median_price) FILTER (WHERE vehicle_age = 10)
                    / max(median_price) FILTER (WHERE vehicle_age = 5))::numeric, 0)
                                                          AS pct_kept_from_5_to_10
FROM mart.price_by_age
GROUP BY manufacturer, model_family
HAVING max(median_price) FILTER (WHERE vehicle_age = 5)  IS NOT NULL
   AND max(median_price) FILTER (WHERE vehicle_age = 10) IS NOT NULL
ORDER BY pct_kept_from_5_to_10 DESC;

\echo '\n== Q4. What do title, condition, mileage and seller type do to price? (1.00 = same as peers) =='
SELECT factor, level, listings, price_vs_peers,
       round(100 * (price_vs_peers - 1), 1) AS pct_vs_peers
FROM mart.price_drivers
WHERE listings >= 30
ORDER BY factor, price_vs_peers DESC;

\echo '\n== Q5. Top 5 models in each census region =='
SELECT census_region, rank_in_region, manufacturer, model_family, listings, pct_of_region, median_price
FROM mart.top_models_by_region
ORDER BY census_region, rank_in_region;

\echo '\n== Q6. Where to buy and where to sell: F-150 price index by state (states with 25+ F-150s) =='
WITH f150 AS (
    SELECT state_name, count(*) AS listings,
           round(exp(avg(ln(price_vs_peers)))::numeric, 3) AS price_index
    FROM mart.listings
    WHERE manufacturer = 'ford' AND model_family = 'f-150' AND peer_count >= 10
    GROUP BY state_name
    HAVING count(*) >= 25
)
SELECT state_name, listings, price_index,
       rank() OVER (ORDER BY price_index) AS cheapest_rank
FROM f150
ORDER BY price_index;
