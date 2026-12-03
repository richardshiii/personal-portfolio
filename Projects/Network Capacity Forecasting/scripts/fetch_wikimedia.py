"""Download monthly Wikipedia page views from the public Wikimedia REST API.

Maps the real data onto this project's input format:
    network = "wikipedia"
    region  = language edition (en, de, ja, ...)
    role    = access method (desktop, mobile-web, mobile-app)
    demand_units = monthly page views by human users, in millions

Usage (from the project folder):
    python scripts/fetch_wikimedia.py                       # default editions, 2016-01 onward
    python scripts/fetch_wikimedia.py --out data/wikimedia

Data: Wikimedia Foundation, Pageviews API (https://wikimedia.org/api/rest_v1/), CC0.
Only the Python standard library is used.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.request
from datetime import date
from pathlib import Path

API = "https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/{project}/{access}/user/monthly/{start}/{end}"
EDITIONS = ["en", "de", "ja", "es", "fr", "ru", "it", "pt"]
ACCESS = ["desktop", "mobile-web", "mobile-app"]
HEADERS = {"User-Agent": "capforecast-portfolio/1.0 (https://github.com/richardshiii/personal-portfolio)"}


def fetch(project: str, access: str, start: str, end: str) -> list[dict]:
    url = API.format(project=project, access=access, start=start, end=end)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["items"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/wikimedia")
    ap.add_argument("--start", default="2016-01")
    args = ap.parse_args()

    today = date.today()
    last_full = date(today.year, today.month, 1)      # API end is exclusive: stops at the last full month
    start = args.start.replace("-", "") + "0100"
    end = last_full.strftime("%Y%m%d") + "00"

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for ed in EDITIONS:
        for acc in ACCESS:
            items = fetch(f"{ed}.wikipedia", acc, start, end)
            for it in items:
                ts = it["timestamp"]
                rows.append({"month": f"{ts[:4]}-{ts[4:6]}", "network": "wikipedia", "region": ed,
                             "role": acc.replace("-", "_"), "demand_units": round(it["views"] / 1e6, 3)})
            print(f"{ed}.wikipedia {acc}: {len(items)} months")
            time.sleep(0.2)                               # be polite to the API

    path = out / "wikipedia.csv"
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["month", "network", "region", "role", "demand_units"])
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {path}")


if __name__ == "__main__":
    main()
