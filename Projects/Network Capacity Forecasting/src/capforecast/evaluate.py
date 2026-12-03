"""Rolling-origin backtesting, conformal prediction intervals and capacity alerts."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import models as M


def _all_forecasts(train: pd.DataFrame, h: int, model_names: list[str]) -> dict[str, pd.DataFrame]:
    """Forecast with each model; the ensemble reuses the ETS and LightGBM runs instead of refitting."""
    out = {}
    for name in model_names:
        if name == "ensemble":
            continue
        out[name] = M.forecast(train, h, name)
    if "ensemble" in model_names:
        e = out["ets"] if "ets" in out else M.ets(train, h)
        g = out["lightgbm"] if "lightgbm" in out else M.lightgbm(train, h)
        out["ensemble"] = np.sqrt(e * g)
    return out


def backtest(wide: pd.DataFrame, h: int = 12, n_origins: int = 5, step: int = 3,
             model_names: list[str] | None = None) -> pd.DataFrame:
    """Rolling-origin evaluation.

    Each origin trains on all months before it and forecasts the next ``h``.
    Origins move back ``step`` months at a time, so the last one ends exactly
    at the final observed month. Returns one row per origin x model x series x horizon.
    """
    model_names = model_names or M.MODELS
    rows = []
    for k in range(n_origins):
        cut = len(wide) - h - step * (n_origins - 1 - k)
        train, test = wide.iloc[:cut], wide.iloc[cut:cut + h]
        assert train.index.max() < test.index.min()                       # no look-ahead
        scale = (train - train.shift(12)).abs().mean()                     # seasonal-naive MAE in training
        for name, fc in _all_forecasts(train, h, model_names).items():
            fc = fc.loc[test.index]
            err = pd.DataFrame({
                "origin": train.index[-1], "model": name,
                "series": np.repeat(test.columns.to_numpy()[None, :], len(test), 0).ravel(),
                "horizon": np.repeat(np.arange(1, len(test) + 1), test.shape[1]),
                "actual": test.to_numpy().ravel(), "forecast": fc.to_numpy().ravel(),
            })
            err["scale"] = err.series.map(scale)
            rows.append(err)
    return pd.concat(rows, ignore_index=True)


def summarize(bt: pd.DataFrame) -> pd.DataFrame:
    """MASE, sMAPE (%), bias (%) and 12-month-ahead absolute % error per model."""
    e = bt.assign(
        ae=(bt.forecast - bt.actual).abs(),
        smape=200 * (bt.forecast - bt.actual).abs() / (bt.forecast.abs() + bt.actual.abs()),
        pct=100 * (bt.forecast - bt.actual) / bt.actual,
    )
    s = e.groupby("model").agg(
        MASE=("ae", lambda x: (x / e.loc[x.index, "scale"]).mean()),
        sMAPE=("smape", "mean"),
        bias_pct=("pct", "mean"),
    )
    s["APE_at_12m"] = e[e.horizon == e.horizon.max()].groupby("model").pct.apply(lambda x: x.abs().mean())
    return s.sort_values("MASE").round(3)


def interval_widths(bt: pd.DataFrame, model: str, lo: float = 0.1, hi: float = 0.9) -> pd.DataFrame:
    """Per-horizon quantiles of log(actual / forecast) from the backtest (split-conformal style)."""
    r = bt[bt.model == model].assign(lr=lambda d: np.log(d.actual / d.forecast))
    return r.groupby("horizon").lr.quantile([lo, hi]).unstack().rename(columns={lo: "q_lo", hi: "q_hi"})


def with_intervals(fc: pd.DataFrame, widths: pd.DataFrame) -> pd.DataFrame:
    """Long frame: month, series, forecast, lower, upper (80% interval by default)."""
    long = fc.reset_index(names="month").melt(id_vars="month", var_name="series", value_name="forecast")
    long["horizon"] = long.groupby("series").cumcount() + 1
    long = long.merge(widths, left_on="horizon", right_index=True, how="left")
    long["lower"] = long.forecast * np.exp(long.q_lo)
    long["upper"] = long.forecast * np.exp(long.q_hi)
    return long.drop(columns=["q_lo", "q_hi"])


def coverage(bt: pd.DataFrame, model: str, n_calib_origins: int) -> float:
    """Honest interval coverage: calibrate on the earliest origins, test on the rest."""
    b = bt[bt.model == model]
    origins = sorted(b.origin.unique())
    calib, test = b[b.origin.isin(origins[:n_calib_origins])], b[b.origin.isin(origins[n_calib_origins:])]
    w = interval_widths(calib, model)
    t = test.merge(w, left_on="horizon", right_index=True)
    inside = (t.actual >= t.forecast * np.exp(t.q_lo)) & (t.actual <= t.forecast * np.exp(t.q_hi))
    return float(inside.mean())


def growth_summary(train: pd.DataFrame, fc: pd.DataFrame) -> pd.DataFrame:
    """Monthly and yearly growth per series, in units and percent (like the original tool's output)."""
    last = train.iloc[-1]
    in12 = fc.iloc[min(11, len(fc) - 1)]
    out = pd.DataFrame({
        "latest_units": last,
        "forecast_12m_units": in12,
        "yearly_growth_units": in12 - last,
        "monthly_growth_units": (in12 - last) / 12,
        "yearly_growth_pct": 100 * (in12 / last - 1),
    })
    return out.round(2).reset_index(names="series")


def capacity_alerts(fc_long: pd.DataFrame, capacity: pd.DataFrame, threshold: float = 0.8) -> pd.DataFrame:
    """For each region x role, the first month the upper forecast bound passes ``threshold`` x capacity."""
    f = fc_long.copy()
    f[["region", "role"]] = f.series.str.split("|", expand=True)
    f = f.merge(capacity, on=["region", "role"], how="inner")
    f["utilization_p90"] = f.upper / f.capacity_units
    rows = []
    for (region, role), g in f.groupby(["region", "role"]):
        g = g.sort_values("month")
        hit = g[g.utilization_p90 >= threshold]
        rows.append({
            "region": region, "role": role, "capacity_units": g.capacity_units.iloc[0],
            "forecast_12m": round(g.forecast.iloc[-1], 1),
            "peak_utilization_p90": round(g.utilization_p90.max(), 3),
            "alert_month": hit.month.iloc[0].strftime("%Y-%m") if len(hit) else None,
            "months_until_alert": int(hit.horizon.iloc[0]) if len(hit) else None,
        })
    out = pd.DataFrame(rows)
    return out.sort_values(["months_until_alert", "peak_utilization_p90"], ascending=[True, False],
                           na_position="last").reset_index(drop=True)
