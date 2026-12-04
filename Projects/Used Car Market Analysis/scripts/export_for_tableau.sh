#!/usr/bin/env bash
# Export the mart tables to CSV for Tableau Public, which reads files
# rather than connecting to PostgreSQL.
#
#   tableau/data/*.csv              small summary tables (committed to git)
#   tableau/data/listings_clean.csv one row per clean listing (gitignored;
#                                   rebuild it locally with this script)
set -euo pipefail
cd "$(dirname "$0")/.."
export PGDATABASE="${PGDATABASE:-usedcars}"
OUT=tableau/data
mkdir -p "$OUT"

for t in state_summary model_summary brand_depreciation model_depreciation \
         price_by_age price_drivers top_models_by_region; do
  psql -X -q -v ON_ERROR_STOP=1 -c "\\copy (SELECT * FROM mart.$t) TO '$OUT/$t.csv' WITH (FORMAT csv, HEADER true)"
  echo "wrote $OUT/$t.csv"
done

for t in cleaning_log quality_report; do
  psql -X -q -v ON_ERROR_STOP=1 -c "\\copy (SELECT * FROM clean.$t) TO '$OUT/$t.csv' WITH (FORMAT csv, HEADER true)"
  echo "wrote $OUT/$t.csv"
done

# Listing-level table, without the VIN and the raw model text
psql -X -q -v ON_ERROR_STOP=1 -c "\\copy (
  SELECT listing_id, posted_at, seller_type, state, state_name, census_region, region,
         lat, lon, manufacturer, model_family, model_year, vehicle_age, price, odometer,
         condition, title_status, fuel, transmission, drive, body_type, body_group,
         paint_color, cylinders, price_band, mileage_band, age_band,
         price_vs_peers, peer_count
  FROM mart.listings) TO '$OUT/listings_clean.csv' WITH (FORMAT csv, HEADER true)"
echo "wrote $OUT/listings_clean.csv"
