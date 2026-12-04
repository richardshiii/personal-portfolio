-- 01_raw_table.sql
-- Landing table for Kaggle's vehicles.csv (Craigslist listings, April-May 2021).
-- Every column is TEXT on purpose: the load never fails on a bad value
-- ("2013.0", "", "1111111"), and all type conversion happens in SQL where
-- it can be checked and logged.

CREATE TABLE raw.vehicles (
    id            text,
    url           text,
    region        text,
    region_url    text,
    price         text,
    year          text,
    manufacturer  text,
    model         text,
    condition     text,
    cylinders     text,
    fuel          text,
    odometer      text,
    title_status  text,
    transmission  text,
    vin           text,
    drive         text,
    size          text,
    type          text,
    paint_color   text,
    image_url     text,
    description   text,
    county        text,
    state         text,
    lat           text,
    long          text,
    posting_date  text
);

-- The load itself is a psql meta-command, run from scripts/run_pipeline.sh:
--   \copy raw.vehicles FROM 'data/raw/vehicles.csv' WITH (FORMAT csv, HEADER true)
