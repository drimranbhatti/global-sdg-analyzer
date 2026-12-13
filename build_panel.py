"""Build the global panel from the public World Bank Indicators API."""

import csv
from datetime import date
import time
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import requests
import yaml

ROOT = Path(__file__).resolve().parent
API = "https://api.worldbank.org/v2/country"


def fetch_page(session, url, page):
    params = {"format": "json", "per_page": 20000}
    if url == API:
        params["per_page"] = 500
    else:
        params["source"] = 2  # World Development Indicators, full history
        params["date"] = f"1960:{date.today().year}"
    if page > 1:
        params["page"] = page

    for attempt in range(4):
        time.sleep(0.5 if attempt == 0 else 2 ** attempt)
        try:
            response = session.get(url, params=params, timeout=90)
            response.raise_for_status()
            meta, rows = response.json()
            pages = int(meta["pages"])
            if int(meta["page"]) != page or pages < page or not isinstance(rows, list):
                raise ValueError(f"Invalid page from {url}")
            return pages, rows
        except (requests.RequestException, ValueError, KeyError, TypeError):
            if attempt == 3:
                raise


def records(session, url):
    page = 1
    while True:
        pages, rows = fetch_page(session, url, page)
        yield from rows
        if page == pages:
            break
        page += 1


def build(session, groups, output):
    countries = sorted(
        row["id"] for row in records(session, API)
        if row["region"]["id"] != "NA" and row["region"]["value"] != "Aggregates"
    )
    if not countries:
        raise ValueError("No World Bank economies returned")

    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as temp:
        panel = Path(temp) / "panel_long.csv"
        coverage = Path(temp) / "coverage.csv"
        with panel.open("w", newline="") as data, coverage.open("w", newline="") as counts:
            writer = csv.writer(data, lineterminator="\n")
            summary = csv.writer(counts, lineterminator="\n")
            writer.writerow(["country", "year", "sdg", "indicator", "value"])
            summary.writerow(["country", "indicator", "observations"])
            for sdg, indicators in groups.items():
                for code in indicators:
                    print("Fetching", code, flush=True)
                    observations = Counter()
                    for row in records(session, f"{API}/all/indicator/{code}"):
                        country = row["countryiso3code"]
                        if country in countries and row["value"] is not None:
                            writer.writerow([country, int(row["date"]), sdg, code, row["value"]])
                            observations[country] += 1
                    summary.writerows((c, code, observations[c]) for c in countries)

        # Only publish after every download has succeeded.
        for path in (panel, coverage):
            path.replace(output / path.name)


if __name__ == "__main__":
    with requests.Session() as client:
        build(client, yaml.safe_load((ROOT / "sdgs.yaml").read_text()), ROOT / "data")
