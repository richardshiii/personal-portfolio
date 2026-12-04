-- 04_clean.sql
-- Turns staging.vehicles into clean.listings.
--   Part A  fix the make and model text (fill in missing makes, group models)
--   Part B  flag rows that fail a rule (each row gets its first failed rule)
--   Part C  remove duplicate reposts
--   Part D  write clean.listings and the step-by-step clean.cleaning_log

------------------------------------------------------------------------
-- Part A. Make and model
------------------------------------------------------------------------

-- A1. Brand words sellers type into the model field ("chevy silverado",
--     "2015 toyota camry"). Used to strip the brand from the model text and,
--     when the manufacturer field is blank, to fill it in.
CREATE TABLE ref.brand_aliases (alias text PRIMARY KEY, manufacturer text NOT NULL);
INSERT INTO ref.brand_aliases
SELECT DISTINCT manufacturer_raw, manufacturer_raw
FROM staging.vehicles WHERE manufacturer_raw IS NOT NULL
ON CONFLICT DO NOTHING;
INSERT INTO ref.brand_aliases VALUES
    ('chevy','chevrolet'), ('chev','chevrolet'), ('vw','volkswagen'),
    ('mercedes','mercedes-benz'), ('benz','mercedes-benz'), ('mb','mercedes-benz'),
    ('landrover','land rover'), ('range','land rover'), ('alfa','alfa-romeo'),
    ('harley','harley-davidson'), ('infinity','infiniti'), ('caddy','cadillac'),
    ('toyta','toyota'), ('hyndai','hyundai'), ('volkswagon','volkswagen')
ON CONFLICT DO NOTHING;

-- A2. Normalized model text: drop a leading model year and a leading brand word.
CREATE TABLE clean.model_text AS
WITH s1 AS (
    SELECT listing_id, manufacturer_raw,
           -- "2015 camry le" -> "camry le"; keep letters, digits, space, - / &
           trim(regexp_replace(
                regexp_replace(model_raw, '^(19|20)\d{2}\s+', ''),
                '[^a-z0-9 \-/&]', '', 'g')) AS m
    FROM staging.vehicles
), s2 AS (
    SELECT s1.*,
           split_part(m, ' ', 1) AS first_word,
           ba.manufacturer       AS brand_in_text
    FROM s1
    LEFT JOIN ref.brand_aliases ba ON ba.alias = split_part(s1.m, ' ', 1)
)
SELECT
    listing_id,
    manufacturer_raw,
    brand_in_text,
    -- remove the brand word only when something is left after it
    CASE WHEN brand_in_text IS NOT NULL AND position(' ' IN m) > 0
         THEN substr(m, position(' ' IN m) + 1)
         ELSE m END AS model_text
FROM s2;

-- A3. When the make is blank and the text has no brand word, infer the make
--     from the first word of the model, but only if that word belongs to one
--     make in at least 95% of listings that do have a make (and >= 20 of them).
CREATE TABLE ref.model_word_to_make AS
WITH known AS (
    SELECT split_part(model_text, ' ', 1) AS word, manufacturer_raw AS make, count(*) AS n
    FROM clean.model_text
    WHERE manufacturer_raw IS NOT NULL AND model_text <> ''
    GROUP BY 1, 2
), ranked AS (
    SELECT word, make, n,
           sum(n) OVER (PARTITION BY word) AS word_total,
           row_number() OVER (PARTITION BY word ORDER BY n DESC) AS rk
    FROM known
)
SELECT word, make, n, word_total, round(n::numeric / word_total, 3) AS share
FROM ranked
WHERE rk = 1 AND word_total >= 20 AND n::numeric / word_total >= 0.95;

CREATE TABLE clean.make_model AS
SELECT
    mt.listing_id,
    COALESCE(mt.manufacturer_raw, mt.brand_in_text, w.make) AS manufacturer,
    CASE
        WHEN mt.manufacturer_raw IS NOT NULL THEN 'listed'
        WHEN mt.brand_in_text    IS NOT NULL THEN 'brand word in model text'
        WHEN w.make              IS NOT NULL THEN 'inferred from model name'
        ELSE 'unknown'
    END AS manufacturer_source,
    NULLIF(mt.model_text, '') AS model_text
FROM clean.model_text mt
LEFT JOIN ref.model_word_to_make w
       ON w.word = split_part(mt.model_text, ' ', 1);

-- A4. Model family: first matching rule, else the first word of the model text.
ALTER TABLE clean.make_model ADD COLUMN model_family text, ADD COLUMN family_source text;

UPDATE clean.make_model mm
SET model_family  = m.family,
    family_source = 'rule'
FROM (
    SELECT DISTINCT ON (mm2.listing_id)
           mm2.listing_id,
           -- every pattern starts with ^, so this replaces the whole text
           -- with the rule's family name (\1 = the pattern's first group)
           regexp_replace(mm2.model_text, '(?:' || r.pattern || ').*$', r.model_family) AS family
    FROM clean.make_model mm2
    JOIN ref.model_family_rules r
      ON (r.manufacturer IS NULL OR r.manufacturer = mm2.manufacturer
          OR (r.manufacturer = 'ram' AND mm2.manufacturer = 'dodge'))
     AND mm2.model_text ~ r.pattern
    ORDER BY mm2.listing_id, r.priority
) m
WHERE mm.listing_id = m.listing_id;

UPDATE clean.make_model
SET model_family  = split_part(model_text, ' ', 1),
    family_source = 'first word'
WHERE model_family IS NULL AND model_text IS NOT NULL;

-- Ram pickups listed under "dodge" are reported under the Ram brand,
-- which is how they have been sold since 2010.
UPDATE clean.make_model
SET manufacturer = 'ram'
WHERE manufacturer = 'dodge' AND model_family LIKE 'ram %';

------------------------------------------------------------------------
-- Part B. Row-level rules. A row's exclusion_reason is the FIRST rule it
-- fails, in the order below, so the log adds up exactly.
------------------------------------------------------------------------
CREATE TABLE clean.listings_checked AS
WITH base AS (
    SELECT s.*, mm.manufacturer, mm.manufacturer_source, mm.model_text,
           mm.model_family, mm.family_source
    FROM staging.vehicles s
    JOIN clean.make_model mm USING (listing_id)
)
SELECT
    b.*,
    CASE
        WHEN b.price IS NULL OR b.price < 500
            THEN '01 price missing or under $500 (placeholder prices)'
        WHEN b.price > 250000
            THEN '02 price over $250,000 (typos like 1234567)'
        WHEN b.model_year IS NULL OR b.model_year < 1990
             OR b.model_year > COALESCE(b.posted_year, 2021) + 1
            THEN '03 model year missing, before 1990, or in the future'
        WHEN b.odometer IS NULL OR b.odometer > 500000
            THEN '04 odometer missing or over 500,000 miles'
        WHEN b.odometer < 100 AND b.model_year < COALESCE(b.posted_year, 2021) - 1
            THEN '05 odometer under 100 on a car older than a year'
        WHEN b.manufacturer IS NULL OR b.model_family IS NULL
            THEN '06 make or model unknown'
        WHEN b.title_status = 'parts only'
            THEN '07 sold for parts only'
        WHEN b.state IS NULL OR b.state NOT IN (SELECT state FROM ref.states)
            THEN '08 state missing or not a US state'
    END AS exclusion_reason
FROM base b;

-- B2. Price far below comparable listings. Dealers often post the down
--     payment or a monthly price ("$1,995", "$299") on a $25,000 truck.
--     Compare each price with the median for the same make, model family
--     and model year; flag it if it is under 30% of that median.
CREATE TABLE clean.peer_prices AS
SELECT manufacturer, model_family, model_year,
       count(*) AS n,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY price) AS median_price
FROM clean.listings_checked
WHERE exclusion_reason IS NULL
GROUP BY 1, 2, 3;

UPDATE clean.listings_checked c
SET exclusion_reason = '09 price under 30% of similar listings (down-payment or monthly ads)'
FROM clean.peer_prices p
WHERE c.exclusion_reason IS NULL
  AND p.manufacturer = c.manufacturer
  AND p.model_family = c.model_family
  AND p.model_year   = c.model_year
  AND p.n >= 10
  AND c.price < 0.3 * p.median_price;

------------------------------------------------------------------------
-- Part C. Duplicates. Dealers repost the same car, and post it in several
-- nearby Craigslist regions. Keep the most recent posting.
--   - with a valid VIN: same VIN = same car
--   - without one: same make, model text, year, odometer, price and state
------------------------------------------------------------------------
WITH ranked AS (
    SELECT listing_id,
           row_number() OVER (
               PARTITION BY CASE WHEN vin_is_valid THEN vin
                                 ELSE concat_ws('|', manufacturer, model_text, model_year,
                                                odometer, price, state) END
               ORDER BY posted_at DESC NULLS LAST, listing_id DESC
           ) AS rn
    FROM clean.listings_checked
    WHERE exclusion_reason IS NULL
)
UPDATE clean.listings_checked c
SET exclusion_reason = CASE WHEN c.vin_is_valid
                            THEN '10 duplicate listing (same VIN)'
                            ELSE '11 duplicate listing (same car details, no VIN)' END
FROM ranked r
WHERE r.listing_id = c.listing_id AND r.rn > 1;

------------------------------------------------------------------------
-- Part D. Final table and the cleaning log
------------------------------------------------------------------------
CREATE TABLE clean.listings AS
SELECT
    c.listing_id, c.posted_at, c.seller_type,
    c.state, st.state_name, st.census_region, c.region, c.lat, c.lon,
    c.manufacturer, c.manufacturer_source, c.model_family, c.model_text,
    c.model_year,
    GREATEST(COALESCE(c.posted_year, 2021) - c.model_year, 0) AS vehicle_age,
    c.price, c.odometer,
    c.condition, c.title_status, c.fuel, c.transmission, c.drive,
    c.body_type, c.paint_color, c.cylinders, c.size,
    c.vin, c.vin_is_valid
FROM clean.listings_checked c
JOIN ref.states st USING (state)
WHERE c.exclusion_reason IS NULL;

ALTER TABLE clean.listings ADD PRIMARY KEY (listing_id);

CREATE TABLE clean.cleaning_log AS
WITH steps AS (
    SELECT COALESCE(exclusion_reason, '99 kept') AS step, count(*) AS rows
    FROM clean.listings_checked
    GROUP BY 1
), total AS (SELECT count(*) AS n FROM staging.vehicles)
SELECT
    step,
    rows AS rows_removed,
    round(100.0 * rows / total.n, 2) AS pct_of_raw,
    total.n - sum(rows) OVER (ORDER BY step) AS rows_remaining
FROM steps, total
WHERE step <> '99 kept'
ORDER BY step;
