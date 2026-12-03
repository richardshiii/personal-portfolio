"""Forecasting models.

Every model takes a wide training frame (rows = months, columns = series)
and a horizon, and returns point forecasts for the next ``h`` months with
the same columns.

* ``linear_trend``   - the 2021 method: a straight line fitted to each series,
                       extrapolated from the last observed value.
* ``seasonal_naive`` - baseline: the value from the same month last year.
* ``ets``            - exponential smoothing with damped trend and yearly
                       seasonality, fitted on the log scale (statsmodels).
* ``lightgbm``       - one global gradient-boosting model trained across all
                       series on lagged monthly growth rates, forecast
                       recursively.
* ``ensemble``       - geometric mean of ETS and LightGBM.
"""
from __future__ import annotations

import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from statsmodels.tsa.holtwinters import ExponentialSmoothing

MODELS = ["linear_trend", "seasonal_naive", "ets", "lightgbm", "ensemble"]


def _future_index(train: pd.DataFrame, h: int) -> pd.DatetimeIndex:
    return pd.date_range(train.index[-1] + pd.offsets.MonthBegin(1), periods=h, freq="MS")


def linear_trend(train: pd.DataFrame, h: int) -> pd.DataFrame:
    """2021 approach: monthly growth = OLS slope over time; forecast = last value + slope x months ahead."""
    t = np.arange(len(train)).reshape(-1, 1)
    steps = np.arange(1, h + 1)
    out = {}
    for col in train.columns:
        slope = LinearRegression().fit(t, train[col].to_numpy()).coef_[0]
        out[col] = train[col].iloc[-1] + slope * steps
    return pd.DataFrame(out, index=_future_index(train, h))


def seasonal_naive(train: pd.DataFrame, h: int) -> pd.DataFrame:
    vals = np.vstack([train.iloc[-12 + (i % 12)].to_numpy() for i in range(h)])
    return pd.DataFrame(vals, index=_future_index(train, h), columns=train.columns)


def ets(train: pd.DataFrame, h: int) -> pd.DataFrame:
    out = {}
    for col in train.columns:
        y = np.log(train[col].astype(float))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = ExponentialSmoothing(y, trend="add", damped_trend=True, seasonal="add",
                                       seasonal_periods=12, initialization_method="estimated").fit()
        out[col] = np.exp(fit.forecast(h).to_numpy())
    return pd.DataFrame(out, index=_future_index(train, h))


N_LAGS = 13


def _features(logy: np.ndarray, month: int, series_code: int) -> list[float]:
    """Features for predicting the next month's log growth from a log-level history."""
    d = np.diff(logy[-(N_LAGS + 1):])[::-1]          # most recent growth first: d[0] = last month's growth
    return [*d, d[:3].mean(), d[:12].mean(), month, series_code]


def lightgbm(train: pd.DataFrame, h: int, seed: int = 0) -> pd.DataFrame:
    logs = np.log(train.astype(float))
    months = train.index.month.to_numpy()
    X, yv = [], []
    for code, col in enumerate(train.columns):
        ly = logs[col].to_numpy()
        for i in range(N_LAGS + 1, len(ly)):
            X.append(_features(ly[:i], months[i], code))
            yv.append(ly[i] - ly[i - 1])
    model = lgb.LGBMRegressor(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=10,
                              subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                              random_state=seed, verbose=-1)
    model.fit(np.array(X), np.array(yv))
    future = _future_index(train, h)
    out = {}
    for code, col in enumerate(train.columns):
        ly = list(logs[col].to_numpy())
        for m in future.month:
            ly.append(ly[-1] + model.predict(np.array([_features(np.array(ly), m, code)]))[0])
        out[col] = np.exp(ly[-h:])
    return pd.DataFrame(out, index=future)


def ensemble(train: pd.DataFrame, h: int) -> pd.DataFrame:
    return np.sqrt(ets(train, h) * lightgbm(train, h))


REGISTRY = {"linear_trend": linear_trend, "seasonal_naive": seasonal_naive, "ets": ets,
            "lightgbm": lightgbm, "ensemble": ensemble}


def forecast(train: pd.DataFrame, h: int, model: str) -> pd.DataFrame:
    if model not in REGISTRY:
        raise ValueError(f"Unknown model {model!r}; choose from {MODELS}")
    if len(train) < 24:
        raise ValueError("Need at least 24 months of history")
    return REGISTRY[model](train, h)
