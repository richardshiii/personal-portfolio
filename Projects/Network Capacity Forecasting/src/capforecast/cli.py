"""Command-line interface.

    python -m capforecast sample data/sample                  # write synthetic input data
    python -m capforecast run data/sample                     # a folder of network CSVs
    python -m capforecast run data/sample/network_a.csv       # or a single network file
"""
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

import pandas as pd

from . import data as D
from . import evaluate as E
from . import models as M
from . import plots as P


def run(input_path: str, out_root: str = "output", model: str = "ensemble", horizon: int = 12,
        threshold: float = 0.8, n_origins: int = 5) -> Path:
    src = Path(input_path)
    df = D.load(src)
    ref_dir = src if src.is_dir() else src.parent
    label = src.stem if src.is_file() else "all_networks"
    out = Path(out_root) / f"{date.today()}_{label}"
    (out / "charts").mkdir(parents=True, exist_ok=True)
    print(f"Loaded {len(df):,} rows: {df.network.nunique()} network(s), {df.region.nunique()} regions, "
          f"{df.role.nunique()} roles, {df.month.min():%Y-%m} to {df.month.max():%Y-%m}")

    results = {}
    for level in (["region", "role"], ["role"], ["region"]):
        name = "_".join(level)
        wide = D.to_wide(df, level)
        bt = E.backtest(wide, h=horizon, n_origins=n_origins)
        fc = M.forecast(wide, horizon, model)
        fc_long = E.with_intervals(fc, E.interval_widths(bt, model))
        results[name] = dict(wide=wide, bt=bt, fc=fc, fc_long=fc_long,
                             linear=M.linear_trend(wide, horizon), growth=E.growth_summary(wide, fc))
        fc_long.to_csv(out / f"forecast_by_{name}.csv", index=False)
        results[name]["growth"].to_csv(out / f"growth_by_{name}.csv", index=False)
        print(f"  forecast by {name}: {wide.shape[1]} series")

    summary = E.summarize(results["region_role"]["bt"])
    summary.to_csv(out / "backtest_summary.csv")
    P.backtest_chart(summary, out / "charts" / "backtest_mase.png")
    print("\nBacktest (region x role):\n" + summary.to_string())

    for name in ("role", "region"):
        r = results[name]
        for s in r["wide"].columns:
            P.fan_chart(r["wide"][s], r["fc_long"][r["fc_long"].series == s], r["linear"][s],
                        f"Demand forecast: {s.replace('_', ' ')}", out / "charts" / f"{name}_{s}.png")

    cap_file = ref_dir / "installed_capacity.csv"
    if cap_file.exists():
        alerts = E.capacity_alerts(results["region_role"]["fc_long"], pd.read_csv(cap_file), threshold)
        alerts.to_csv(out / "capacity_alerts.csv", index=False)
        P.utilization_chart(alerts, threshold, out / "charts" / "capacity_utilization.png")
        n = alerts.alert_month.notna().sum()
        print(f"\nCapacity alerts: {n} of {len(alerts)} region x role pairs cross {threshold:.0%} within {horizon} months")
    reg_file = ref_dir / "regions.csv"
    if reg_file.exists():
        P.region_map(results["region"]["growth"], pd.read_csv(reg_file), out / "charts" / "region_growth_map.html")

    print(f"\nOutputs written to {out}")
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="capforecast", description="Network capacity demand forecasting")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample", help="write synthetic sample data")
    s.add_argument("out_dir")
    s.add_argument("--months", type=int, default=60)
    s.add_argument("--seed", type=int, default=7)
    r = sub.add_parser("run", help="forecast a folder of network CSVs or a single CSV")
    r.add_argument("input")
    r.add_argument("--out", default="output")
    r.add_argument("--model", default="ensemble", choices=M.MODELS)
    r.add_argument("--horizon", type=int, default=12)
    r.add_argument("--threshold", type=float, default=0.8)
    a = ap.parse_args(argv)
    if a.cmd == "sample":
        D.write_sample(a.out_dir, months=a.months, seed=a.seed)
        print(f"Sample data written to {a.out_dir}")
    else:
        run(a.input, a.out, a.model, a.horizon, a.threshold)


if __name__ == "__main__":
    main()
