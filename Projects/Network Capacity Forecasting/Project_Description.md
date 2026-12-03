# Network Capacity Forecasting: 2021 Co-op Tool, Rebuilt in 2026
---
## Summary
Rebuilt the network capacity forecasting tool I developed during my 2021 co-op. The original tool produced ballpark growth estimates for future planning, using one linear trend per series. The new version adds a rolling-origin backtest, seasonal (ETS) and machine-learning (LightGBM) models, prediction intervals and capacity alerts. Tested on 10 years of real Wikipedia traffic, the ensemble cut forecast error by 19% compared with the original method (about 30% in stable years), and by 40% on synthetic data.

> Independent re-implementation on synthetic and public data. Contains no code, data or internal information from my former employer.

---
## The 2021 Tool
- Python command-line tool that produced ballpark capacity growth estimates for future planning
- Read one network's capacity CSV or a whole folder of them
- Mapped data-center locations to regional groups
- Estimated monthly and yearly growth by server role and region with linear regression
- Projected 12 months out, and output CSV summaries, line charts and a bubble map of growth by location

---
## The 2026 Re-implementation
1. **Two datasets:** a synthetic generator (trend, change points, seasonality, step changes, installed capacity) and 10 years of public Wikipedia page views as real-world demand.
2. **Five models:** the 2021 linear trend (kept as a baseline), seasonal naive, ETS with damped trend and seasonality, a global LightGBM model, and an ETS + LightGBM ensemble.
3. **Rolling-origin backtest:** 5 cut-offs, 12-month horizon, scored on MASE, sMAPE, bias and 12-month error.
4. **80% prediction intervals** calibrated from backtest errors.
5. **Capacity alerts:** the first month each site's upper forecast passes 80% of installed capacity.
6. **Engineering:** installable package with CLI, pytest suite and walkthrough notebook.

---
## Results
- **Real data (Wikipedia page views, 2016–2026, 24 series):** ensemble vs 2021 method, MASE **0.71 → 0.58** (19% lower); error in stable years **9.5% → 6.5%**.
- **Structural break:** during the 2025–26 decline in human page views, every model over-forecast by 7–15%, which shows why forecasts need monitoring and retraining.
- **Synthetic data:** MASE **0.78 → 0.46** (40% lower); 12-month error **13.2% → 8.2%**.
- Capacity alerts turn forecasts into a ranked list of sites needing hardware, with lead times.

---
## Tools
Python, pandas, NumPy, statsmodels, LightGBM, scikit-learn, Matplotlib, Plotly, pytest

See [README.md](README.md) for figures, methodology and usage.
