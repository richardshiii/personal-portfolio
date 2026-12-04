# US Used Car Market Analysis: PostgreSQL + Tableau

Data cleaning, SQL analysis and a Tableau Public dashboard built on Craigslist used-car listings from 2021. The project answers four business questions about the US used-car market: where the supply is, where the same car costs more, which cars hold their value, and what lowers an asking price.

Everything runs in PostgreSQL: one script loads the raw file, applies logged cleaning rules, runs data tests and builds analysis tables. Those tables are exported to CSV for Tableau Public.

> **Current results come from a 42,160-row extract (about 10%) of the dataset.** The pipeline is written for the full 426,000-row Kaggle file. To rerun it, drop the file into `data/raw/` and run one command.

---

## Key findings

| Question | Finding (10% extract) |
| --- | --- |
| Where is the same car most expensive? | The same make, model and year is listed **13–15% above the national level in Oregon and Washington** (Idaho +11%), and **9–10% below it in New Jersey and Michigan**. |
| What is for sale? | Full-size pickups lead every region. The **F-150, Silverado 1500 and Ram 1500 are the three most-listed models** nationally, and pickups are 20% of listings in the West vs. 14% in the Northeast. |
| Which cars hold their value? | **Toyota Tacoma and Jeep Wrangler lose about 8% a year**; the Ford Explorer, Jeep Grand Cherokee and Ford Focus lose 13–14%. Among brands, Ram holds value best and Volvo worst. |
| What lowers the asking price? | Against the same make, model and year: **salvage title −25%, rebuilt −17%, 150K+ miles −16%**. Sellers' "excellent" vs. "good" condition labels make almost no difference (within 2%). |
| How dirty is the raw data? | **31% of rows were removed**. The two biggest causes were reposts of the same car (13%, matched by VIN) and placeholder prices of $0–$499 (9%). |

## Where the same car costs more

![State price index](docs/figures/state_price_index.png)

**Method.** Each listing's price is divided by the median asking price for the **same make, model family and model year**. A state's index is the geometric mean of those ratios across its listings. This compares like with like, so a state doesn't look expensive just because it has more new trucks.

## Which brands hold their value

![Brand depreciation](docs/figures/brand_depreciation.png)

The fit uses `regr_slope(ln(price), vehicle_age)` in PostgreSQL over cars 1–15 years old. `exp(slope) − 1` is the average change in asking price for each extra year of age. Results by model are in [`docs/results.md`](docs/results.md) (Q3b, Q3c).

## What lowers the asking price

![Price drivers](docs/figures/price_drivers.png)

## Cleaning

![Cleaning funnel](docs/figures/cleaning_funnel.png)

Every rule is applied in SQL ([`sql/04_clean.sql`](sql/04_clean.sql)). Each removed row gets the first rule it failed, so the log in `clean.cleaning_log` adds up exactly, and a data test checks that it does. The main problems and fixes:

| Problem in the raw data | Fix |
| --- | --- |
| Every column arrives as text, with numbers written as `2013.0` and `120941.0` | Load into an all-text `raw` table, then cast with pattern checks in `staging`, so one bad value can't fail the load |
| Prices of $0, $1 and $1,234,567 | Keep $500–$250,000 |
| "$1,995" on a $25,000 truck (a down payment or monthly price) | Remove prices under 30% of the median for the same make, model and year (groups with 10+ listings) |
| The same car posted several times, often in nearby Craigslist regions | Keep the newest post per valid VIN; without a VIN, match on make, model, year, odometer, price and state |
| Model years of 1900 or in the future; odometers of 0 or 1,111,111 | Range rules, logged separately |
| Free-text model names: `f150 xlt`, `f-150 supercrew`, `silverad0`, `328i` | 60 regex rules in `ref.model_family_rules` map them to families (F-150, Silverado 1500, 3 Series). Anything else falls back to its first word |
| Blank make on ~4% of rows | Filled in from a brand word in the model text ("chevy silverado") or from a model name that belongs to one make in 95%+ of listings |
| Ram pickups listed under "dodge" | Reported under Ram |

Data tests ([`sql/05_data_quality_checks.sql`](sql/05_data_quality_checks.sql)) stop the pipeline if row counts don't reconcile, a value falls outside its range, a VIN appears twice, or a category has an unexpected value.

---

## Pipeline

```
data/raw/vehicles.csv
   │  \copy
   ▼
raw.vehicles          all columns text, exactly as downloaded
   │  02_staging.sql
   ▼
staging.vehicles      typed and standardized, no rows removed
   │  03_reference_tables.sql   ref.states, ref.model_family_rules
   │  04_clean.sql              make/model fixes, rules, de-duplication
   ▼
clean.listings        + clean.cleaning_log, clean.quality_report
   │  05_data_quality_checks.sql (stops the run on failure)
   │  06_marts.sql
   ▼
mart.*                state_summary, model_summary, brand_depreciation,
   │                  model_depreciation, price_by_age, price_drivers,
   │                  top_models_by_region, listings
   │  export_for_tableau.sh
   ▼
tableau/data/*.csv  ──►  Tableau Public dashboard
```

SQL used: CTEs, window functions (`row_number`, `rank`, `sum() over`), ordered-set aggregates (`percentile_cont`, `mode`), `FILTER`, regression aggregates (`regr_slope`, `regr_r2`), regex matching and replacement, and PL/pgSQL test blocks.

## How to run

Requires PostgreSQL 14+ (for example [Postgres.app](https://postgresapp.com) on a Mac) and Python with pandas and matplotlib for the figures.

```bash
# 1. get the data (see data/README.md), then:
./scripts/run_pipeline.sh                 # full Kaggle file: data/raw/vehicles.csv
# or: ./scripts/run_pipeline.sh data/raw/used_car_data_sample.csv

./scripts/export_for_tableau.sh           # CSVs for Tableau -> tableau/data/
./scripts/save_results.sh                 # business-question queries -> docs/results.md
python scripts/make_readme_figures.py     # README figures -> docs/figures/
```

The database name defaults to `usedcars`. The usual `PGHOST`, `PGUSER` and `PGDATABASE` variables override it.

## Repository layout

```
sql/
  00_schemas.sql               raw / staging / ref / clean / mart schemas
  01_raw_table.sql             all-text landing table
  02_staging.sql               types, standardized text, dealer vs. private from the URL
  03_reference_tables.sql      states + census regions, model-name rules
  04_clean.sql                 make/model cleanup, row rules, de-duplication, cleaning log
  05_data_quality_checks.sql   tests that stop the pipeline, plus a quality report
  06_marts.sql                 analysis tables
  07_business_questions.sql    the questions, as queries
scripts/                       run, export, results and figure scripts
tableau/data/                  exported CSVs (listing-level file is gitignored)
docs/results.md                output of 07_business_questions.sql
docs/figures/                  README charts
data/README.md                 where to get the data
```

---

## Notes on method

- These are **listings with asking prices, not sales**. Counting listings as sales overstates the market, because the same car is often posted several times.
- Reposts are removed before anything is counted: about 1 in 8 rows in the extract repeats a car already listed (matched by VIN).
- Listings with a $0 price or an unknown make are removed, or the make is filled in where the model name makes it clear. They aren't reported as an "unknown" bucket.

## Limitations

- Prices are **Craigslist asking prices** from spring 2021, not transaction prices, and Craigslist isn't the whole used-car market.
- Spring 2021 was the start of the chip-shortage price surge, so levels are higher than the years before.
- The current figures come from a 10% extract. Small states and single models have small samples; the full-data run will tighten them.
- Model families come from rules on free text. About 42% of clean rows matched a specific rule; the rest use the first word of the model, which is correct for most nameplates (`civic`, `camry`) but can't tell trims apart.
