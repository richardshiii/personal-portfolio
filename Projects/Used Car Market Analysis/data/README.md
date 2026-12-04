# Data

This project uses the **Used Cars Dataset** by Austin Reese on Kaggle: Craigslist
car and truck listings across the US, scraped in spring 2021 (about 426,000
rows, 26 columns, ~1.4 GB).

<https://www.kaggle.com/datasets/austinreese/craigslist-carstrucks-data>

The raw files are **not** in this repository. To rebuild the database:

1. Download the dataset from Kaggle (a free Kaggle account is needed).
2. Unzip it and save `vehicles.csv` here as `data/raw/vehicles.csv`.
3. Run `./scripts/run_pipeline.sh` from the project folder.

`data/raw/` is listed in `.gitignore`, so nothing in it is ever committed.

## Smaller extract

The results currently in the repo were produced from an 18-column, 42,160-row
extract (about 10%) of the same dataset.
It has no listing URL, description, coordinates or posting date. The loader
detects this from the header, so it also runs with:

```bash
./scripts/run_pipeline.sh data/raw/used_car_data_sample.csv
```

## Columns used

| Column | Notes |
|---|---|
| `price` | Asking price in USD, not the final sale price. Many placeholder values (0, 1, 1234567). |
| `year` | Model year, stored as text like `2013.0`. |
| `manufacturer`, `model` | Free text typed by the seller; ~4% of makes are blank. |
| `odometer` | Miles, with placeholder values such as 0 and 1111111. |
| `condition`, `title_status`, `fuel`, `transmission`, `drive`, `type`, `paint_color`, `cylinders`, `size` | Seller-selected categories, many blank. |
| `VIN` | Present on about 60% of listings; used to find reposts. |
| `state`, `region` | Craigslist site location. |
| `url` | Full file only. `/ctd/` = dealer, `/cto/` = private seller. |
| `posting_date` | Full file only. |

The listing text (`description`) and image links are loaded into
`raw.vehicles` but not used in the analysis.
