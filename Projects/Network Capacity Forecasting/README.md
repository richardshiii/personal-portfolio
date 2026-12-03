# Network Capacity Forecasting

This project revisits a forecasting tool I built in **2021**, during my co-op, and rebuilds it with modern methods: a rolling-origin backtest, seasonal and machine-learning models, prediction intervals and capacity alerts.

**Results on held-out months:**
- **Real data** (10 years of Wikipedia traffic, 24 series): the new ensemble cuts forecast error by **19%** compared with the original straight-line method (MASE 0.71 → 0.58), and by about **30% in stable years**.
- **Synthetic data** (built with seasonality and growth changes): **40%** lower error (MASE 0.78 → 0.46).

> **About this repository.** This is an independent re-implementation written from scratch in 2026. It contains **no code, data, or internal information from my former employer**. It runs on two public-safe datasets: synthetic data from the included generator, and public Wikipedia page-view data.

---

## The original tool (2021)

As a co-op, I built a Python command-line tool that turned monthly network capacity data into ballpark growth estimates for future planning:

- Read a single network's CSV or a whole folder of them, and combined them
- Mapped data-center locations to larger regional groups
- Fitted a **linear regression** per server role and per region to estimate monthly and yearly growth
- Projected each series **12 months out**, and produced CSV summaries, line charts by role and region, and a **bubble map** of growth by location

Its main limitation was the model: one straight line per series, with no seasonality, no validation and no uncertainty.

## What's new in this version

| | 2021 tool | 2026 re-implementation |
| --- | --- | --- |
| Model | Linear trend per series | Linear trend (kept as the baseline), seasonal naive, **ETS** with damped trend and yearly seasonality, a **global LightGBM** model, and an **ETS + LightGBM ensemble** |
| Validation | None | **Rolling-origin backtest**: 5 cut-offs × 12-month horizon, no look-ahead |
| Uncertainty | Point estimate only | **80% prediction intervals**, calibrated from backtest errors |
| Planning output | Growth rates | Growth rates **plus capacity alerts**: first month each site's upper forecast passes 80% of installed capacity |
| Interface | Script | Installable package with a CLI (`capforecast run <folder or file>`), unit tests, walkthrough notebooks |
| Data | Internal | Synthetic generator **and** 10 years of real public web traffic (Wikipedia) |
| Map | Static bubble map | Interactive bubble map (Plotly HTML) |

## Results on real data: Wikipedia page views

To test the method on real traffic, the pipeline runs on monthly page views by human users for 8 Wikipedia language editions × 3 access methods (desktop, mobile web, mobile app), January 2016 to November 2026, from the public [Wikimedia Pageviews API](https://wikimedia.org/api/rest_v1/) (CC0). Language editions stand in for regions, access methods stand in for server roles, and page views stand in for demand.

![Wikipedia page views by access method](docs/figures/wiki_traffic_by_access.png)

The data has a long shift from desktop to mobile, a yearly cycle, and a sharp **2025–26 decline**. The Wikimedia Foundation reported human page views down about 8% year over year in 2025, after updating its bot detection, and attributed the decline to generative AI and social media ([TechCrunch](https://techcrunch.com/2025/10/18/wikipedia-says-traffic-is-falling-due-to-ai-search-summaries-and-social-video)). That's a structural break no model could learn from earlier history, which makes it a realistic stress test.

Backtest with 8 cut-offs, six months apart (May 2022 to November 2025), and a 12-month horizon:

| Model | MASE | sMAPE | 12-month error | Error, stable years | Error, 2025 break |
| --- | --- | --- | --- | --- | --- |
| **ETS + LightGBM (default)** | **0.58** | **7.5%** | **11.8%** | **6.5%** | 11.3% |
| LightGBM (global) | 0.63 | 8.1% | 12.6% | 7.5% | **10.8%** |
| ETS (damped, seasonal) | 0.67 | 8.7% | 13.0% | 7.5% | 13.0% |
| Linear trend (2021 method) | 0.71 | 10.6% | 14.4% | 9.5% | 13.4% |
| Seasonal naive | 0.75 | 9.6% | 12.6% | 8.3% | 16.2% |

*Error columns: mean absolute % error over the 12 months after each cut-off.*

![Error by cut-off](docs/figures/wiki_error_by_origin.png)

**What the real data shows:**
- **In stable years** (cut-offs 2022–2024), the ensemble's error is about 30% lower than the 2021 straight line's (6.5% vs 9.5%).
- **During the 2025–26 break,** every model over-forecasts by 7–15%, because they expected traffic to stay at its old level. LightGBM, which reacts fastest to recent growth rates, holds up best.
- **The prediction intervals are too narrow during the break:** 61% coverage against an 80% target, because they were calibrated on calm years. That's the strongest argument for monitoring forecast error and retraining when it jumps.

![English Wikipedia mobile web forecast](docs/figures/wiki_forecast_en_mobile_web.png)

## Results on synthetic data

The synthetic generator adds what the public data lacks: installed capacity, so the capacity-alert step can be demonstrated end to end. Backtest across 24 region × role series:

| Model | MASE | sMAPE | Bias | 12-month error |
| --- | --- | --- | --- | --- |
| **ETS + LightGBM (default)** | **0.46** | **5.0%** | **−0.5%** | **8.2%** |
| ETS (damped, seasonal) | 0.46 | 5.2% | −1.1% | 8.3% |
| LightGBM (global) | 0.50 | 5.2% | +0.1% | 8.4% |
| Linear trend (2021 method) | 0.78 | 9.1% | −3.0% | 13.2% |
| Seasonal naive | 1.72 | 26.2% | −21.7% | 22.9% |

*MASE: error relative to a seasonal-naive forecast; below 1 is better. Bias: average signed % error; negative means under-forecasting, the costly direction for capacity planning.*

![Backtest error by model](docs/figures/backtest_mase.png)

**Why a straight line misses.** It has no notion of seasons, and it weighs growth from years ago the same as last quarter. It overshoots right after the Q4 peak and undershoots when growth accelerates:

![2021 method vs 2026 forecast](docs/figures/forecast_edge_cache.png)

The gap between the methods grows with the horizon, which is where capacity decisions are made:

![Error by months ahead](docs/figures/error_by_horizon.png)

**From forecasts to decisions.** Each site's upper forecast bound is compared with installed capacity, giving a ranked list of where hardware is needed first and how much lead time remains:

![Capacity utilization](docs/figures/capacity_utilization.png)

## How it works

1. **Load:** one network CSV or a folder of them (`month, network, region, role, demand_units`).
2. **Aggregate** to three levels: region × role, role, and region.
3. **Backtest** every model at 5 rolling cut-offs and score MASE, sMAPE, bias and 12-month error.
4. **Forecast** 12 months with the chosen model (default: ensemble). LightGBM is one model trained across all series on lagged monthly growth rates and calendar month, and forecasts recursively.
5. **Intervals:** for each horizon, the 10th and 90th percentiles of backtest errors (actual ÷ forecast) are applied to the new forecast.
6. **Alerts:** the first month the upper bound exceeds 80% of installed capacity.

Limitations:
- Prediction intervals under-cover: 73% on synthetic data and 61% on real data, against an 80% target. They are estimated from few backtest errors and can't anticipate a regime change.
- Synthetic data was built with seasonality and growth changes, so its 40% gain shows the method rather than a real-world result. On real data the gain is 19% overall.
- Wikipedia page views are a stand-in for server demand, and the public data has no capacity figures, so capacity alerts run on the synthetic data only.

## Quick start

```bash
pip install -e ".[dev]"

capforecast sample data/sample              # generate synthetic data (already included)
capforecast run data/sample                 # forecast all networks in the folder
python scripts/fetch_wikimedia.py           # refresh the real Wikipedia data (already included)
capforecast run data/wikimedia              # forecast the real data
capforecast run data/sample/network_a.csv   # or a single network
capforecast run data/sample --model ets --threshold 0.75

pytest                                      # 9 tests
```

Each run writes to `output/<date>_<input>/`:

| File | Contents |
| --- | --- |
| `forecast_by_{region_role, role, region}.csv` | Monthly forecast with lower and upper 80% bounds |
| `growth_by_{region_role, role, region}.csv` | Monthly and yearly growth in units and % (the original tool's output) |
| `backtest_summary.csv` | Model comparison |
| `capacity_alerts.csv` | Alert month and peak utilization per region × role |
| `charts/` | Forecast charts by role and region, backtest and utilization charts, interactive `region_growth_map.html` |

## Project structure

```
├── src/capforecast/
│   ├── data.py        # synthetic data generator, loaders
│   ├── models.py      # linear trend, seasonal naive, ETS, LightGBM, ensemble
│   ├── evaluate.py    # backtest, metrics, intervals, growth summary, capacity alerts
│   ├── plots.py       # charts and interactive map
│   └── cli.py         # `capforecast sample` / `capforecast run`
├── notebooks/
│   ├── 01_walkthrough_synthetic.ipynb   # full walkthrough incl. capacity alerts (synthetic data)
│   └── 02_real_data_wikipedia.ipynb     # backtest and forecast on real Wikipedia traffic
├── scripts/fetch_wikimedia.py    # downloads the public Wikipedia page-view data
├── tests/                        # pytest suite
├── data/sample/                  # synthetic input data
├── data/wikimedia/               # real data: Wikipedia page views (CC0)
└── docs/figures/
```

## Tech stack

Python · pandas · NumPy · statsmodels · LightGBM · scikit-learn · Matplotlib · Plotly · pytest
