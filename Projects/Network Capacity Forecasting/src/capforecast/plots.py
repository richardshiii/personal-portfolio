"""Charts: forecast fan charts, backtest comparison, capacity utilization, and an interactive map."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#9a9a9a"
CRITICAL, WARNING = "#c8102e", "#e3a008"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRID, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "legend.frameon": False, "figure.facecolor": "white",
})


def fan_chart(history: pd.Series, fc: pd.DataFrame, linear: pd.Series | None, title: str, path: Path,
              ylabel: str = "Server units", legend_loc: str = "upper left") -> None:
    """History, forecast with 80% interval, and (optionally) the 2021 straight-line forecast for contrast."""
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=130)
    ax.plot(history.index, history.values, color=INK, lw=1.6, label="Actual")
    ax.fill_between(fc.month, fc.lower, fc.upper, color=BLUE, alpha=0.18, lw=0, label="80% interval")
    ax.plot(fc.month, fc.forecast, color=BLUE, lw=2, label="Forecast")
    if linear is not None:
        ax.plot(linear.index, linear.values, color=ORANGE, lw=1.6, ls="--", label="2021 method (linear)")
    ax.axvline(history.index[-1], color=GRAY, lw=0.8, ls=":")
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    ax.set_ylabel(ylabel)
    ax.legend(loc=legend_loc, ncols=4, fontsize=9)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def backtest_chart(summary: pd.DataFrame, path: Path) -> None:
    labels = {"linear_trend": "Linear trend (2021)", "seasonal_naive": "Seasonal naive",
              "ets": "ETS (damped, seasonal)", "lightgbm": "LightGBM (global)", "ensemble": "ETS + LightGBM"}
    s = summary.sort_values("MASE", ascending=False)
    colors = [ORANGE if m == "linear_trend" else (BLUE if m == s.index[-1] else GRAY) for m in s.index]
    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=130)
    bars = ax.barh([labels.get(m, m) for m in s.index], s.MASE, color=colors, height=0.6)
    for b, v in zip(bars, s.MASE):
        ax.text(v + 0.02, b.get_y() + b.get_height() / 2, f"{v:.2f}", va="center", fontsize=9, color=INK2)
    ax.axvline(1, color=GRAY, lw=0.8, ls=":")
    ax.set_xlabel("MASE (lower is better; 1.0 = seasonal-naive error level in training)")
    ax.grid(axis="y", visible=False)
    ax.set_title("Backtest error: 5 rolling origins, 12-month horizon", loc="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def utilization_chart(alerts: pd.DataFrame, threshold: float, path: Path, top: int = 12) -> None:
    a = alerts.sort_values("peak_utilization_p90", ascending=True).tail(top)
    names = a.region.str.replace("_", " ") + " · " + a.role.str.replace("_", " ")
    colors = [CRITICAL if v >= 1 else (WARNING if v >= threshold else GRAY) for v in a.peak_utilization_p90]
    fig, ax = plt.subplots(figsize=(8, 0.32 * len(a) + 1.2), dpi=130)
    ax.barh(names, 100 * a.peak_utilization_p90, color=colors, height=0.6)
    ax.axvline(100 * threshold, color=INK2, lw=1, ls="--")
    ax.text(100 * threshold, len(a) - 0.4, f" {int(100 * threshold)}% alert threshold", fontsize=8.5, color=INK2)
    for i, (v, m) in enumerate(zip(a.peak_utilization_p90, a.months_until_alert)):
        lab = f"{100 * v:.0f}%" + (f" · alert in {int(m)} mo" if pd.notna(m) else "")
        ax.text(100 * v + 1, i, lab, va="center", fontsize=8.5, color=INK2)
    ax.set_xlabel("Peak 12-month utilization (upper 80% bound / installed capacity)")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, max(130, 100 * a.peak_utilization_p90.max() + 25))
    ax.set_title("Which sites run out of headroom first", loc="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def region_map(growth: pd.DataFrame, regions: pd.DataFrame, path: Path) -> None:
    """Interactive bubble map (HTML): bubble size = forecast yearly growth in units."""
    import plotly.express as px

    g = growth.merge(regions, left_on="series", right_on="region")
    g["growth_plot"] = g.yearly_growth_units.clip(lower=0)
    fig = px.scatter_geo(g, lat="lat", lon="lon", size="growth_plot", color="yearly_growth_pct",
                         hover_name="region", color_continuous_scale="Blues", size_max=45,
                         hover_data={"latest_units": True, "forecast_12m_units": True,
                                     "yearly_growth_pct": ":.1f", "lat": False, "lon": False, "growth_plot": False},
                         projection="natural earth",
                         title="Forecast 12-month demand growth by region (bubble = units added)")
    fig.write_html(path, include_plotlyjs="cdn")


def error_by_horizon_chart(bt: pd.DataFrame, path: Path) -> None:
    """Mean absolute % error by months ahead, one line per model."""
    labels = {"linear_trend": "Linear trend (2021)", "ets": "ETS", "lightgbm": "LightGBM", "ensemble": "ETS + LightGBM"}
    colors = {"linear_trend": ORANGE, "ets": GRAY, "lightgbm": "#7a7a7a", "ensemble": BLUE}
    e = bt.assign(ape=100 * (bt.forecast - bt.actual).abs() / bt.actual)
    t = e[e.model.isin(labels)].groupby(["model", "horizon"]).ape.mean().unstack(0)
    fig, ax = plt.subplots(figsize=(8, 3.4), dpi=130)
    for m in ["linear_trend", "ets", "lightgbm", "ensemble"]:
        ax.plot(t.index, t[m], color=colors[m], lw=2.2 if m in {"ensemble", "linear_trend"} else 1.4,
                marker="o", ms=3.5, label=labels[m])
    ax.set_xlabel("Months ahead")
    ax.set_ylabel("Mean absolute % error")
    ax.set_xticks(range(1, int(t.index.max()) + 1))
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title("Forecast error grows with the horizon; the gap widens", loc="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def error_by_origin_chart(bt: pd.DataFrame, path: Path, title: str) -> None:
    """Mean absolute % error of each backtest fold (12 months after each cut-off), one line per model."""
    labels = {"linear_trend": "Linear trend (2021)", "ets": "ETS", "lightgbm": "LightGBM", "ensemble": "ETS + LightGBM"}
    colors = {"linear_trend": ORANGE, "ets": GRAY, "lightgbm": "#7a7a7a", "ensemble": BLUE}
    e = bt.assign(ape=100 * (bt.forecast - bt.actual).abs() / bt.actual)
    t = e[e.model.isin(labels)].groupby(["origin", "model"]).ape.mean().unstack()
    fig, ax = plt.subplots(figsize=(8, 3.4), dpi=130)
    for m in ["linear_trend", "ets", "lightgbm", "ensemble"]:
        ax.plot(t.index, t[m], color=colors[m], lw=2.2 if m in {"ensemble", "linear_trend"} else 1.4,
                marker="o", ms=3.5, label=labels[m])
    ax.set_xlabel("Forecast cut-off (each point = error over the following 12 months)")
    ax.set_ylabel("Mean absolute % error")
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def history_chart(wide: pd.DataFrame, path: Path, title: str, ylabel: str) -> None:
    colors = [BLUE, ORANGE, "#7a7a7a", GRAY]
    fig, ax = plt.subplots(figsize=(9, 3.4), dpi=130)
    for c, col in zip(colors, wide.columns):
        ax.plot(wide.index, wide[col], color=c, lw=1.8, label=col.replace("_", " "))
    ax.set_ylabel(ylabel)
    ax.legend(loc="upper left", fontsize=9, ncols=len(wide.columns))
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
