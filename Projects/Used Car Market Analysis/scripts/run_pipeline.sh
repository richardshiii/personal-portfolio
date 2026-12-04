#!/usr/bin/env bash
# Rebuild the whole database from the raw CSV.
#
#   ./scripts/run_pipeline.sh                      # uses data/raw/vehicles.csv (full Kaggle file)
#   ./scripts/run_pipeline.sh data/raw/sample.csv  # or any other copy of the data
#
# Connection settings come from the usual PostgreSQL variables
# (PGHOST, PGPORT, PGUSER, PGDATABASE); the default database is "usedcars".
set -euo pipefail

cd "$(dirname "$0")/.."
CSV="${1:-data/raw/vehicles.csv}"
export PGDATABASE="${PGDATABASE:-usedcars}"
export PGOPTIONS="${PGOPTIONS:-} -c client_min_messages=warning"
PSQL=(psql -X -q -v ON_ERROR_STOP=1)

if [[ ! -f "$CSV" ]]; then
  echo "Data file not found: $CSV"
  echo "Download vehicles.csv from https://www.kaggle.com/datasets/austinreese/craigslist-carstrucks-data"
  echo "and save it as data/raw/vehicles.csv (see data/README.md)."
  exit 1
fi

# Create the database on first run.
if ! psql -X -lqt | cut -d '|' -f 1 | grep -qw "$PGDATABASE"; then
  createdb "$PGDATABASE"
fi

echo "1/7 schemas and raw table"
"${PSQL[@]}" -f sql/00_schemas.sql -f sql/01_raw_table.sql

echo "2/7 loading $CSV"
# The full Kaggle file has 26 columns. Older 18-column extracts (no url,
# description, coordinates or posting date) are loaded into the matching columns.
HEADER="$(head -1 "$CSV" | tr -d '\r' | tr '[:upper:]' '[:lower:]')"
if [[ "$HEADER" == id,url,* ]]; then
  COLS=""
else
  COLS="($(echo "$HEADER" | tr -d '"'))"
fi
"${PSQL[@]}" -c "\\copy raw.vehicles $COLS FROM '$CSV' WITH (FORMAT csv, HEADER true)"

for f in 02_staging 03_reference_tables 04_clean 05_data_quality_checks 06_marts; do
  echo "$(( 10#${f:0:2} + 1 ))/7 $f"
  "${PSQL[@]}" -f "sql/$f.sql"
done

"${PSQL[@]}" -c "SELECT * FROM clean.cleaning_log;"
echo "Done. Run ./scripts/export_for_tableau.sh to write the CSVs for Tableau."
