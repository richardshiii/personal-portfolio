# Building the Tableau Public dashboard

Tableau Public can't connect to PostgreSQL, so the pipeline exports its tables
to CSV and the dashboard is built from those files:

```bash
./scripts/run_pipeline.sh            # rebuild the database
./scripts/export_for_tableau.sh      # write tableau/data/*.csv
```

Tableau Public (the free desktop app) runs on Mac: <https://public.tableau.com/app/discover>.
Publishing is free, but **every workbook you save there is public**.

The plan is three dashboards in one workbook, each answering one question.

---

## 1. Data sources

In Tableau Public: **Connect → Text file**, then add each file as its own data source.

| Data source | File | Used for |
|---|---|---|
| Listings | `listings_clean.csv` | map, KPIs, body-type mix, filters |
| States | `state_summary.csv` | price index map and bar |
| Brand depreciation | `brand_depreciation.csv` | brand bar chart |
| Price by age | `price_by_age.csv` | depreciation curves |
| Price drivers | `price_drivers.csv` | discount chart |
| Cleaning log | `cleaning_log.csv` | data-quality panel |

Check the field types after connecting:
- `state` → Geographic Role → **State/Province** (right-click the field).
- `listing_id` → Dimension, so it isn't summed.
- `price_band`, `mileage_band` and `age_band` start with "1 ", "2 ", ... so they sort correctly.
  Create aliases or a calculated field `MID([price_band], 3)` to hide the number.

---

## 2. Calculated fields

In **Listings**:

```
// Price vs peers, %
([price_vs_peers] - 1)

// Listings (count)
COUNTD([listing_id])
```

In **States**:

```
// Price index, %   (format as percentage, 1 decimal)
[price_index] - 1
```

In **Price drivers**:

```
// vs peers, %
[price_vs_peers] - 1

// Level (no number prefix)
IF REGEXP_MATCH([level], '^\d ') THEN MID([level], 3) ELSE [level] END
```

---

## 3. Dashboard 1: "Where are the cars, and where are they expensive?"

| Sheet | Build |
|---|---|
| **KPI tiles** (4 small sheets) | Listings: `CNT(listing_id)`. Median price: `MEDIAN(price)`. Median age: `MEDIAN(vehicle_age)`. Median miles: `MEDIAN(odometer)`. Show as big text, no axes. |
| **Price index map** | States source. `state` on Detail → filled map. Color = `Price index, %`, **diverging** palette centered at 0 (Edit Colors → Center: 0). Tooltip: state name, listings, median price, price index. |
| **Listings by state** | States source. Bar of `SUM(listings)`, sorted descending, top 15 (Filter → Top → 15 by listings). |
| **Body type by region** | Listings source. Rows: `census_region`. Columns: `CNT(listing_id)`, quick table calc **Percent of Total** computed along `body_group`. Color: `body_group`. 100% stacked bar. |

Filters (apply to all sheets that use Listings): `census_region`, `manufacturer`, `body_group`, `price_band`.

Headline text to put at the top: *"The same make, model and year is listed 13-15% above the
national level in Oregon and Washington, and 9-10% below it in New Jersey and Michigan."*
(Update the numbers from `state_summary.csv` after the full-data run.)

---

## 4. Dashboard 2: "Which cars hold their value?"

| Sheet | Build |
|---|---|
| **Brand depreciation** | Brand depreciation source. Rows: `manufacturer`, sorted by `pct_price_change_per_year`. Columns: `-[pct_price_change_per_year]` labelled "Price drop per year of age (%)". One color. |
| **Depreciation curves** | Price by age source. Columns: `vehicle_age` (continuous). Rows: `median_price`. Color: `model_family`. Add `model_family` as a **multi-select filter** and default it to 4 contrasting models, for example Toyota Tacoma, Jeep Wrangler, Honda Accord and Ford Explorer. More than ~6 lines at once is unreadable. |
| **5-year vs 10-year table** (optional) | Price by age source, filtered to `vehicle_age` 5 and 10, `vehicle_age` on Columns, `model_family` on Rows, `median_price` as text. |

Caption: *"Pickups and the Wrangler keep their value best; mainstream sedans and
three-row SUVs lose it fastest."*

---

## 5. Dashboard 3: "What lowers the asking price?" (+ data quality)

| Sheet | Build |
|---|---|
| **Price drivers** | Price drivers source. Filter `listings >= 30`. Rows: `factor`, `Level (no number prefix)`. Columns: `vs peers, %`. Color by sign (negative = one color, positive = grey). Label with the value. |
| **Cleaning funnel** | Cleaning log source. Rows: `step`. Columns: `rows_removed`, label with `rows_removed` and `pct_of_raw`. Title: "How the raw data was cleaned". |

Add a text box explaining *price vs peers*: each listing is compared with the median
asking price of listings with the same make, model family and model year, so a
salvage-title discount isn't just "salvage cars are older".

---

## 6. Publish

1. **File → Save to Tableau Public As...**, name it "US Used Car Market (Craigslist 2021)".
2. On the Tableau Public page, add a description with a link back to the GitHub repo.
3. Copy the public URL into the project README (the "Dashboard" line near the top).
4. Take a screenshot of each dashboard and save them as
   `docs/figures/tableau_dashboard_1.png` (and `_2`, `_3`) for the README.
