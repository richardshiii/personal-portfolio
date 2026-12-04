-- 05_data_quality_checks.sql
-- Tests on the clean table. Each DO block stops the pipeline with an error
-- if its check fails (run_pipeline.sh uses ON_ERROR_STOP), so the marts
-- and the Tableau export are never built from data that broke a rule.

-- 1. Nothing went missing: raw rows = removed rows + clean rows
DO $$
DECLARE n_raw bigint; n_removed bigint; n_clean bigint;
BEGIN
    SELECT count(*) INTO n_raw FROM raw.vehicles;
    SELECT COALESCE(sum(rows_removed), 0) INTO n_removed FROM clean.cleaning_log;
    SELECT count(*) INTO n_clean FROM clean.listings;
    IF n_clean = 0 THEN RAISE EXCEPTION 'clean.listings is empty'; END IF;
    IF n_raw <> n_removed + n_clean THEN
        RAISE EXCEPTION 'row counts do not add up: raw % <> removed % + clean %',
                        n_raw, n_removed, n_clean;
    END IF;
END $$;

-- 2. Required fields are filled and inside the allowed ranges
DO $$
DECLARE bad bigint;
BEGIN
    SELECT count(*) INTO bad FROM clean.listings
    WHERE price IS NULL OR price NOT BETWEEN 500 AND 250000
       OR model_year IS NULL OR model_year < 1990
       OR odometer IS NULL OR odometer > 500000
       OR manufacturer IS NULL OR model_family IS NULL
       OR state IS NULL OR vehicle_age < 0;
    IF bad > 0 THEN RAISE EXCEPTION '% clean rows break a range or not-null rule', bad; END IF;
END $$;

-- 3. No car appears twice
DO $$
DECLARE dup bigint;
BEGIN
    SELECT count(*) INTO dup FROM (
        SELECT vin FROM clean.listings WHERE vin_is_valid
        GROUP BY vin HAVING count(*) > 1) d;
    IF dup > 0 THEN RAISE EXCEPTION '% VINs appear more than once', dup; END IF;
END $$;

-- 4. Category columns only hold known values
DO $$
DECLARE bad text;
BEGIN
    SELECT string_agg(DISTINCT condition, ', ') INTO bad FROM clean.listings
    WHERE condition NOT IN ('new','like new','excellent','good','fair','salvage');
    IF bad IS NOT NULL THEN RAISE EXCEPTION 'unexpected condition values: %', bad; END IF;

    SELECT string_agg(DISTINCT title_status, ', ') INTO bad FROM clean.listings
    WHERE title_status NOT IN ('clean','rebuilt','salvage','lien','missing');
    IF bad IS NOT NULL THEN RAISE EXCEPTION 'unexpected title_status values: %', bad; END IF;
END $$;

-- 5. A report (not a test) of how complete each column is after cleaning,
--    and how much of the model text the hand-written rules cover.
CREATE TABLE clean.quality_report AS
SELECT 'rows in clean table' AS measure, count(*)::numeric AS value FROM clean.listings
UNION ALL SELECT 'pct with condition',    round(100.0 * count(condition)    / count(*), 1) FROM clean.listings
UNION ALL SELECT 'pct with body type',    round(100.0 * count(body_type)    / count(*), 1) FROM clean.listings
UNION ALL SELECT 'pct with drive',        round(100.0 * count(drive)        / count(*), 1) FROM clean.listings
UNION ALL SELECT 'pct with paint color',  round(100.0 * count(paint_color)  / count(*), 1) FROM clean.listings
UNION ALL SELECT 'pct with cylinders',    round(100.0 * count(cylinders)    / count(*), 1) FROM clean.listings
UNION ALL SELECT 'pct with size',         round(100.0 * count(size)         / count(*), 1) FROM clean.listings
UNION ALL SELECT 'pct with seller type',  round(100.0 * count(seller_type)  / count(*), 1) FROM clean.listings
UNION ALL SELECT 'pct with a valid VIN',  round(100.0 * count(*) FILTER (WHERE vin_is_valid) / count(*), 1) FROM clean.listings
UNION ALL SELECT 'pct make filled in by cleaning',
          round(100.0 * count(*) FILTER (WHERE manufacturer_source <> 'listed') / count(*), 1) FROM clean.listings
UNION ALL SELECT 'pct model family from a rule',
          round(100.0 * count(*) FILTER (WHERE family_source = 'rule') / count(*), 1)
          FROM clean.listings_checked WHERE exclusion_reason IS NULL
UNION ALL SELECT 'distinct make + model families',
          count(DISTINCT (manufacturer, model_family)) FROM clean.listings;
