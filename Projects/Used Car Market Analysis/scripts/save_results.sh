#!/usr/bin/env bash
# Run the business-question queries and save their output to docs/results.md.
set -euo pipefail
cd "$(dirname "$0")/.."
export PGDATABASE="${PGDATABASE:-usedcars}"
SOURCE="$(psql -X -At -c "SELECT count(*) FROM raw.vehicles")"
{
  echo "# Query results"
  echo
  echo "Output of \`sql/07_business_questions.sql\`, run on $(date +%Y-%m-%d) against ${SOURCE} raw listings."
  echo "Prices are Craigslist asking prices, not sale prices."
  echo
  echo '```'
  psql -X -f sql/07_business_questions.sql
  echo '```'
} > docs/results.md
echo "wrote docs/results.md"
