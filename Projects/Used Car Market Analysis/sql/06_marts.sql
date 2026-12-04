-- 06_marts.sql
-- Analysis tables. Each answers one business question and is exported to
-- CSV for Tableau Public (scripts/export_for_tableau.sh).
--
-- Prices are asking prices on Craigslist, not final sale prices. Medians
-- are used throughout because listing prices are skewed.

------------------------------------------------------------------------
-- mart.listings: one row per clean listing, with bands for filters
------------------------------------------------------------------------
CREATE TABLE mart.listings AS
SELECT
    l.*,
    CASE WHEN l.price <  10000 THEN '1 Under $10K'
         WHEN l.price <  20000 THEN '2 $10K-20K'
         WHEN l.price <  30000 THEN '3 $20K-30K'
         WHEN l.price <  50000 THEN '4 $30K-50K'
         ELSE                       '5 $50K and up' END              AS price_band,
    CASE WHEN l.odometer <  50000 THEN '1 Under 50K mi'
         WHEN l.odometer < 100000 THEN '2 50K-100K mi'
         WHEN l.odometer < 150000 THEN '3 100K-150K mi'
         ELSE                          '4 150K mi and up' END        AS mileage_band,
    CASE WHEN l.vehicle_age <= 3  THEN '1 0-3 years'
         WHEN l.vehicle_age <= 7  THEN '2 4-7 years'
         WHEN l.vehicle_age <= 12 THEN '3 8-12 years'
         ELSE                          '4 13+ years' END             AS age_band,
    CASE WHEN l.body_type IN ('pickup','truck') THEN 'pickup/truck'
         WHEN l.body_type IN ('suv')            THEN 'suv'
         WHEN l.body_type IN ('sedan','coupe','hatchback','convertible','wagon') THEN 'car'
         WHEN l.body_type IN ('van','mini-van') THEN 'van/minivan'
         WHEN l.body_type IS NULL               THEN 'unknown'
         ELSE 'other' END                                            AS body_group,
    -- this listing's price relative to the typical price of the same
    -- make, model family and model year (1.10 = 10% above its peers)
    round(l.price / NULLIF(p.median_price, 0)::numeric, 3)          AS price_vs_peers,
    p.n                                                              AS peer_count
FROM clean.listings l
LEFT JOIN clean.peer_prices p
       ON p.manufacturer = l.manufacturer
      AND p.model_family = l.model_family
      AND p.model_year   = l.model_year;

------------------------------------------------------------------------
-- Q1. Where is the supply, and what does a typical listing look like?
------------------------------------------------------------------------
CREATE TABLE mart.state_summary AS
SELECT
    state, state_name, census_region,
    count(*)                                                        AS listings,
    round(100.0 * count(*) / sum(count(*)) OVER (), 2)              AS pct_of_us_listings,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY price)              AS median_price,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY vehicle_age)        AS median_age_years,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY odometer)           AS median_miles,
    round(100.0 * avg((body_group = 'pickup/truck')::int), 1)       AS pct_pickup_truck,
    round(100.0 * avg((body_group = 'suv')::int), 1)                AS pct_suv,
    round(100.0 * avg((body_group = 'car')::int), 1)                AS pct_car,
    round(100.0 * avg((drive = '4wd')::int), 1)                     AS pct_4wd,
    -- geometric mean of price_vs_peers: the same car is X% dearer or
    -- cheaper here (a median would sit on exactly 1.000 too often, because
    -- many listings are themselves the median of their peer group)
    round(exp(avg(ln(price_vs_peers)) FILTER (WHERE peer_count >= 10))::numeric, 3)
                                                                    AS price_index
FROM mart.listings
GROUP BY state, state_name, census_region;

------------------------------------------------------------------------
-- Q2. Which makes and models dominate, and at what price?
------------------------------------------------------------------------
CREATE TABLE mart.model_summary AS
SELECT
    manufacturer, model_family,
    mode() WITHIN GROUP (ORDER BY body_group)                       AS body_group,
    count(*)                                                        AS listings,
    rank() OVER (ORDER BY count(*) DESC)                            AS supply_rank,
    rank() OVER (PARTITION BY manufacturer ORDER BY count(*) DESC)  AS rank_within_make,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY price)              AS median_price,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY vehicle_age)        AS median_age_years,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY odometer)           AS median_miles
FROM mart.listings
GROUP BY manufacturer, model_family
HAVING count(*) >= 30;

------------------------------------------------------------------------
-- Q3. Which brands hold their value?
-- Fit ln(price) = a + b * age over cars 1-15 years old. exp(b) - 1 is the
-- average change in price per extra year of age. Mileage is left in on
-- purpose: it is part of what a buyer gets with an older car.
------------------------------------------------------------------------
CREATE TABLE mart.brand_depreciation AS
SELECT
    manufacturer,
    count(*)                                                        AS listings,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY price)              AS median_price,
    round((100 * (exp(regr_slope(ln(price), vehicle_age)) - 1))::numeric, 1)
                                                                    AS pct_price_change_per_year,
    round(regr_r2(ln(price), vehicle_age)::numeric, 2)              AS r_squared
FROM mart.listings
WHERE vehicle_age BETWEEN 1 AND 15
GROUP BY manufacturer
HAVING count(*) >= 150;

-- the same fit for the 25 most-listed model families
CREATE TABLE mart.model_depreciation AS
SELECT
    l.manufacturer, l.model_family, m.body_group,
    count(*)                                                        AS listings,
    round((100 * (exp(regr_slope(ln(l.price), l.vehicle_age)) - 1))::numeric, 1)
                                                                    AS pct_price_change_per_year,
    round(regr_r2(ln(l.price), l.vehicle_age)::numeric, 2)          AS r_squared
FROM mart.listings l
JOIN mart.model_summary m USING (manufacturer, model_family)
WHERE l.vehicle_age BETWEEN 1 AND 15 AND m.supply_rank <= 25
GROUP BY l.manufacturer, l.model_family, m.body_group;

-- median price by age, for the depreciation curves in Tableau
CREATE TABLE mart.price_by_age AS
SELECT
    l.manufacturer, l.model_family, l.vehicle_age,
    count(*)                                                        AS listings,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY l.price)            AS median_price
FROM mart.listings l
JOIN mart.model_summary m USING (manufacturer, model_family)
WHERE m.supply_rank <= 25 AND l.vehicle_age <= 20
GROUP BY 1, 2, 3
HAVING count(*) >= 5;

------------------------------------------------------------------------
-- Q4. How much do title problems, condition and mileage cost a seller?
-- Each listing is compared with its peers (same make, model family, year),
-- so the gap is not just "salvage cars tend to be older". price_vs_peers is
-- the geometric mean of price / peer median (0.75 = 25% below peers).
------------------------------------------------------------------------
CREATE TABLE mart.price_drivers AS
SELECT 'title status' AS factor, title_status AS level,
       count(*) AS listings,
       round(exp(avg(ln(price_vs_peers)))::numeric, 3) AS price_vs_peers
FROM mart.listings WHERE peer_count >= 10 AND title_status IS NOT NULL
GROUP BY title_status
UNION ALL
SELECT 'condition', condition, count(*),
       round(exp(avg(ln(price_vs_peers)))::numeric, 3)
FROM mart.listings WHERE peer_count >= 10 AND condition IS NOT NULL
GROUP BY condition
UNION ALL
SELECT 'mileage', mileage_band, count(*),
       round(exp(avg(ln(price_vs_peers)))::numeric, 3)
FROM mart.listings WHERE peer_count >= 10
GROUP BY mileage_band
UNION ALL
SELECT 'seller type', seller_type, count(*),
       round(exp(avg(ln(price_vs_peers)))::numeric, 3)
FROM mart.listings WHERE peer_count >= 10 AND seller_type IS NOT NULL
GROUP BY seller_type;

------------------------------------------------------------------------
-- Q5. What do buyers find in each region? Top 5 models per census region.
------------------------------------------------------------------------
CREATE TABLE mart.top_models_by_region AS
WITH counts AS (
    SELECT census_region, manufacturer, model_family, count(*) AS listings,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY price) AS median_price
    FROM mart.listings
    GROUP BY 1, 2, 3
), ranked AS (
    SELECT counts.*,
           round(100.0 * listings / sum(listings) OVER (PARTITION BY census_region), 2) AS pct_of_region,
           row_number() OVER (PARTITION BY census_region ORDER BY listings DESC, model_family) AS rank_in_region
    FROM counts
)
SELECT * FROM ranked WHERE rank_in_region <= 5;
