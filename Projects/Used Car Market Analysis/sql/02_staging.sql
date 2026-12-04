-- 02_staging.sql
-- Type conversion and text standardization. No rows are removed here:
-- staging.vehicles has the same row count as raw.vehicles, so every
-- later exclusion can be counted against it.

CREATE TABLE staging.vehicles AS
WITH typed AS (
    SELECT
        -- identifiers
        NULLIF(trim(id), '')::bigint                                        AS listing_id,
        NULLIF(trim(url), '')                                               AS url,
        NULLIF(lower(trim(region)), '')                                     AS region,
        upper(NULLIF(trim(state), ''))                                      AS state,

        -- Craigslist URLs encode the seller: /ctd/ = dealer, /cto/ = by owner
        CASE
            WHEN url ~ '/ctd/' THEN 'dealer'
            WHEN url ~ '/cto/' THEN 'private'
        END                                                                 AS seller_type,

        -- numbers arrive as text such as "2013.0" or "120941.0"
        CASE WHEN price    ~ '^\s*\d+(\.\d+)?\s*$' THEN price::numeric    END AS price,
        CASE WHEN year     ~ '^\s*\d{4}(\.0+)?\s*$' THEN year::numeric::int END AS model_year,
        CASE WHEN odometer ~ '^\s*\d+(\.\d+)?\s*$' THEN odometer::numeric  END AS odometer,
        CASE WHEN lat  ~ '^\s*-?\d+(\.\d+)?\s*$' THEN lat::numeric  END       AS lat,
        CASE WHEN long ~ '^\s*-?\d+(\.\d+)?\s*$' THEN long::numeric END       AS lon,

        -- "6 cylinders" -> 6 ; "other" -> NULL
        substring(cylinders FROM '(\d+)')::int                              AS cylinders,

        -- posting_date looks like 2021-05-04T12:31:18-0500
        CASE WHEN posting_date ~ '^\d{4}-\d{2}-\d{2}T'
             THEN posting_date::timestamptz END                             AS posted_at,

        -- text attributes: lower-case, trimmed, blanks -> NULL
        NULLIF(lower(trim(manufacturer)), '')                               AS manufacturer_raw,
        NULLIF(lower(regexp_replace(trim(model), '\s+', ' ', 'g')), '')     AS model_raw,
        NULLIF(lower(trim(condition)), '')                                  AS condition,
        NULLIF(lower(trim(fuel)), '')                                       AS fuel,
        NULLIF(lower(trim(title_status)), '')                               AS title_status,
        NULLIF(lower(trim(transmission)), '')                               AS transmission,
        NULLIF(upper(trim(vin)), '')                                        AS vin,
        NULLIF(lower(trim(drive)), '')                                      AS drive,
        NULLIF(lower(trim(size)), '')                                       AS size,
        NULLIF(lower(trim(type)), '')                                       AS body_type,
        NULLIF(lower(trim(paint_color)), '')                                AS paint_color
    FROM raw.vehicles
)
SELECT
    t.*,
    -- a real VIN is 17 characters and never uses I, O or Q
    (t.vin ~ '^[A-HJ-NPR-Z0-9]{17}$')                                       AS vin_is_valid,
    extract(year FROM t.posted_at)::int                                     AS posted_year
FROM typed t;

CREATE INDEX ON staging.vehicles (listing_id);
