# US Used Car Market Analysis: PostgreSQL + Tableau
---
## Summary
A data cleaning, SQL and dashboarding project on Craigslist used-car listings from 2021: a PostgreSQL pipeline with logged cleaning rules, data tests and analysis tables exported to Tableau Public. The same make, model and year is listed 13–15% above the national level in Oregon and Washington; a salvage title lowers the asking price by about 25%.

---
## Questions
1. Where is used-car supply concentrated, and where does the same car cost more?
2. Which makes and models dominate listings in each region?
3. Which brands and models hold their value best?
4. How much do title status, condition, mileage and seller type change the asking price?

---
## Approach
1. **Layered PostgreSQL pipeline:** raw (all text) → staging (typed) → clean → marts, rebuilt by one script.
2. **Cleaning in SQL:** 11 ordered rules with a row-count log, de-duplication of reposts by VIN, regex rules that map free-text model names to model families, and inference of missing makes.
3. **Data tests** that stop the pipeline when counts don't reconcile, values fall out of range or duplicates remain.
4. **Like-for-like comparisons:** each price is compared with the median for the same make, model and year. Depreciation is fitted with `regr_slope` on log price.
5. **Tableau Public dashboard** built from CSV exports of the mart tables.

---
## Results (10% extract; full-data run pending)
- **Regional prices:** Oregon +15%, Washington +13%, Idaho +11% above national for the same car; New Jersey −10%, Michigan −9%.
- **Depreciation:** Tacoma and Wrangler lose about 8% a year; Explorer, Grand Cherokee and Focus 13–14%.
- **Price drivers:** salvage −25%, rebuilt −17%, 150K+ miles −16%; "excellent" vs. "good" condition labels differ by under 2%.
- **Data quality:** 31% of raw rows removed; 13% were reposts of the same car.

---
## Tools
PostgreSQL, SQL (CTEs, window functions, regression aggregates, regex), Bash, Tableau Public, Python (matplotlib)

See [README.md](README.md) for figures, the cleaning log and how to run it.
