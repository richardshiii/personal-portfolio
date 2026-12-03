import numpy as np
import pandas as pd
import pytest

from capforecast import data as D
from capforecast import evaluate as E
from capforecast import models as M


@pytest.fixture(scope="module")
def wide():
    return D.to_wide(D.generate(months=48, seed=1), ["region", "role"])


def test_generator_shape_and_positivity():
    df = D.generate(months=36, seed=3)
    assert len(df) == 36 * len(D.NETWORKS) * len(D.REGIONS) * len(D.ROLES)
    assert (df.demand_units > 0).all()


def test_linear_trend_recovers_exact_line():
    idx = pd.date_range("2020-01-01", periods=30, freq="MS")
    train = pd.DataFrame({"s": 100 + 5.0 * np.arange(30)}, index=idx)
    fc = M.linear_trend(train, 12)
    assert np.allclose(fc["s"].to_numpy(), 245 + 5.0 * np.arange(1, 13))


@pytest.mark.parametrize("model", M.MODELS)
def test_models_return_positive_forecasts_with_future_index(wide, model):
    fc = M.forecast(wide, 6, model)
    assert fc.shape == (6, wide.shape[1])
    assert fc.index[0] == wide.index[-1] + pd.offsets.MonthBegin(1)
    assert (fc.to_numpy() > 0).all()


def test_backtest_has_no_lookahead_and_expected_rows(wide):
    bt = E.backtest(wide, h=6, n_origins=2, step=3, model_names=["linear_trend", "seasonal_naive"])
    assert len(bt) == 2 * 2 * wide.shape[1] * 6
    last_origin = bt.origin.max()
    assert last_origin == wide.index[-7]          # final fold ends at the last observed month


def test_capacity_alert_fires_on_first_crossing():
    months = pd.date_range("2025-01-01", periods=4, freq="MS")
    fc_long = pd.DataFrame({"month": months, "series": "X|r", "forecast": [70, 75, 85, 95],
                            "horizon": [1, 2, 3, 4], "lower": [65, 70, 80, 90], "upper": [75, 79, 90, 99]})
    cap = pd.DataFrame({"region": ["X"], "role": ["r"], "capacity_units": [100]})
    a = E.capacity_alerts(fc_long, cap, threshold=0.8)
    assert a.loc[0, "alert_month"] == "2025-03"
    assert a.loc[0, "months_until_alert"] == 3
