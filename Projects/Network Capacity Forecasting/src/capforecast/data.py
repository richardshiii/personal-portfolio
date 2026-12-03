"""Synthetic network-capacity data and loaders.

The generator produces monthly server demand for a fictional content-delivery
network: several networks x regions x server roles. Each series combines

* a growth trend with one change point (growth can speed up or slow down),
* yearly seasonality (Q4 traffic peak, summer dip),
* occasional step changes (a new site or a hardware refresh),
* multiplicative noise.

These are the patterns that make a single straight-line fit unreliable,
which is the point the project demonstrates.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REGIONS = pd.DataFrame(
    {
        "region": ["Seattle", "Ashburn", "Dallas", "Sao_Paulo", "London", "Frankfurt", "Singapore", "Sydney"],
        "continent": ["North America", "North America", "North America", "South America",
                      "Europe", "Europe", "Asia", "Oceania"],
        "lat": [47.61, 39.04, 32.78, -23.55, 51.51, 50.11, 1.35, -33.87],
        "lon": [-122.33, -77.49, -96.80, -46.63, -0.13, 8.68, 103.82, 151.21],
    }
)
ROLES = ["edge_cache", "compute", "storage"]
NETWORKS = ["network_a", "network_b"]

# Yearly shape: index 0 = January. Q4 peak, mild summer dip.
SEASONAL_SHAPE = np.array([0.00, -0.02, -0.01, 0.00, -0.01, -0.03, -0.04, -0.03, 0.00, 0.03, 0.06, 0.08])


def generate(start: str = "2020-01", months: int = 60, seed: int = 7) -> pd.DataFrame:
    """Return long-format monthly demand: month, network, region, role, demand_units."""
    rng = np.random.default_rng(seed)
    idx = pd.period_range(start, periods=months, freq="M")
    t = np.arange(months)
    moy = idx.month.to_numpy() - 1
    rows = []
    for network in NETWORKS:
        for region in REGIONS.region:
            for role in ROLES:
                base = rng.lognormal(mean=np.log(400), sigma=0.6)
                g1 = rng.normal(0.018, 0.010)                      # monthly growth before change point
                cp = int(rng.integers(int(0.4 * months), int(0.8 * months)))
                g2 = g1 + rng.normal(0.0, 0.012)                   # growth after change point
                slope = np.where(t < cp, g1 * t, g1 * cp + g2 * (t - cp))
                amp = rng.uniform(0.6, 1.6) * (1.3 if role == "edge_cache" else 0.8)
                season = amp * SEASONAL_SHAPE[moy]
                step = np.zeros(months)
                if rng.random() < 0.3:                             # new site / hardware refresh
                    s = int(rng.integers(12, months - 6))
                    step[s:] = rng.uniform(0.08, 0.20)
                noise = rng.normal(0, rng.uniform(0.015, 0.04), months)
                demand = base * np.exp(slope + season + step + noise)
                rows.append(pd.DataFrame({
                    "month": idx.astype(str), "network": network, "region": region,
                    "role": role, "demand_units": demand.round(1),
                }))
    return pd.concat(rows, ignore_index=True)


def installed_capacity(df: pd.DataFrame, seed: int = 11) -> pd.DataFrame:
    """Installed capacity per region x role: latest demand times 1.2-2.0 headroom."""
    rng = np.random.default_rng(seed)
    last = df[df.month == df.month.max()].groupby(["region", "role"]).demand_units.sum().reset_index()
    last["capacity_units"] = (last.demand_units * rng.uniform(1.2, 2.0, len(last))).round(0)
    return last[["region", "role", "capacity_units"]]


def write_sample(out_dir: str | Path, **kwargs) -> None:
    """Write one CSV per network (like the original tool's input), plus capacity and region files."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    df = generate(**kwargs)
    for network, g in df.groupby("network"):
        g.to_csv(out / f"{network}.csv", index=False)
    installed_capacity(df).to_csv(out / "installed_capacity.csv", index=False)
    REGIONS.to_csv(out / "regions.csv", index=False)


def load(path: str | Path) -> pd.DataFrame:
    """Load one network CSV or every network CSV in a folder (skips the reference files)."""
    p = Path(path)
    files = [p] if p.is_file() else sorted(f for f in p.glob("*.csv")
                                           if f.name not in {"installed_capacity.csv", "regions.csv"})
    if not files:
        raise FileNotFoundError(f"No network CSV files found at {p}")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    required = {"month", "network", "region", "role", "demand_units"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    df["month"] = pd.PeriodIndex(df.month, freq="M").to_timestamp()
    return df


def to_wide(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Aggregate to the chosen level and pivot: rows = month, columns = series id."""
    df = df.assign(month=pd.PeriodIndex(df.month, freq="M").to_timestamp()) \
        if not pd.api.types.is_datetime64_any_dtype(df.month) else df
    g = df.groupby(["month", *keys]).demand_units.sum().reset_index()
    g["series"] = g[keys].astype(str).agg("|".join, axis=1)
    return g.pivot(index="month", columns="series", values="demand_units").sort_index().asfreq("MS")
