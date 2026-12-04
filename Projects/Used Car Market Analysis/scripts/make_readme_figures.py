"""Draw the README figures from the CSVs written by export_for_tableau.sh.

    python scripts/make_readme_figures.py
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "tableau" / "data"
OUT = ROOT / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, GRAY, INK, INK2 = "#257de0", "#f47230", "#c8c8c8", "#191919", "#666666"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRAY, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": "#ececec",
    "axes.axisbelow": True, "axes.titleweight": "bold", "axes.titlesize": 12,
    "axes.titlelocation": "left",
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=160)
    plt.close(fig)
    print("wrote", OUT / name)


def cleaning_funnel():
    log = pd.read_csv(DATA / "cleaning_log.csv")
    log["label"] = log["step"].str[3:]
    log = log.iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh(log["label"], log["rows_removed"], color=BLUE, height=0.6)
    for y, (v, p) in enumerate(zip(log["rows_removed"], log["pct_of_raw"])):
        ax.text(v, y, f"  {v:,} ({p:.1f}%)", va="center", color=INK, fontsize=9)
    raw = int(log["rows_removed"].sum() + log["rows_remaining"].min())
    kept = int(log["rows_remaining"].min())
    ax.set_title(f"Cleaning: {raw:,} raw listings -> {kept:,} kept", loc="right")
    ax.set_xlim(0, log["rows_removed"].max() * 1.3)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Listings removed")
    save(fig, "cleaning_funnel.png")


def state_price_index():
    s = pd.read_csv(DATA / "state_summary.csv")
    s = s[s["listings"] >= 300].copy()
    s["pct"] = 100 * (s["price_index"] - 1)
    s = s.sort_values("pct")
    fig, ax = plt.subplots(figsize=(8, 0.26 * len(s) + 1.2))
    colors = [ORANGE if v > 0 else BLUE for v in s["pct"]]
    ax.barh(s["state_name"], s["pct"], color=colors, height=0.65)
    ax.axvline(0, color=INK2, lw=0.8)
    ax.set_xlabel("Asking price vs. the national median for the same make, model and year (%)")
    ax.set_title("The same car is listed for more in the Pacific Northwest")
    ax.grid(axis="y", visible=False)
    save(fig, "state_price_index.png")


def brand_depreciation():
    b = pd.read_csv(DATA / "brand_depreciation.csv").sort_values("pct_price_change_per_year")
    fig, ax = plt.subplots(figsize=(8, 0.26 * len(b) + 1.2))
    ax.barh(b["manufacturer"], -b["pct_price_change_per_year"], color=BLUE, height=0.65)
    for y, v in enumerate(-b["pct_price_change_per_year"]):
        ax.text(v, y, f" {v:.1f}%", va="center", fontsize=8.5, color=INK)
    ax.set_xlabel("Average drop in asking price per extra year of age (cars 1-15 years old)")
    ax.set_title("How fast each brand loses value (shorter bar = holds value better)")
    ax.grid(axis="y", visible=False)
    save(fig, "brand_depreciation.png")


def price_drivers():
    d = pd.read_csv(DATA / "price_drivers.csv")
    d = d[(d["listings"] >= 30) & (d["factor"].isin(["title status", "mileage", "seller type"]) |
                                   d["level"].isin(["fair", "good", "excellent", "like new"]))]
    d["level"] = d["level"].str.replace(r"^\d ", "", regex=True)
    d["label"] = d["factor"] + ": " + d["level"]
    d["pct"] = 100 * (d["price_vs_peers"] - 1)
    order = {"title status": 0, "condition": 1, "mileage": 2, "seller type": 3}
    d = d.sort_values(["factor", "pct"], key=lambda c: c.map(order) if c.name == "factor" else c,
                      ascending=[False, True])
    fig, ax = plt.subplots(figsize=(8, 0.3 * len(d) + 1.2))
    colors = [BLUE if v < 0 else GRAY for v in d["pct"]]
    ax.barh(d["label"], d["pct"], color=colors, height=0.65)
    for y, v in enumerate(d["pct"]):
        ax.text(v, y, f" {v:+.0f}% " if v >= 0 else f" {v:+.0f}% ", va="center",
                ha="left" if v >= 0 else "right", fontsize=8.5, color=INK)
    ax.axvline(0, color=INK2, lw=0.8)
    ax.set_xlim(d["pct"].min() * 1.35, max(d["pct"].max(), 0) + 10)
    ax.set_xlabel("Asking price vs. the same make, model and year (%)")
    ax.set_title("What lowers a used car's asking price")
    ax.grid(axis="y", visible=False)
    save(fig, "price_drivers.png")


if __name__ == "__main__":
    cleaning_funnel()
    state_price_index()
    brand_depreciation()
    price_drivers()
