"""Fetch aligned monthly adjusted closes from Yahoo Finance chart data."""

import csv
import json
import math
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
TICKERS = ("SGOV", "GOVT", "IGIB", "VT", "COST")
START = date(2021, 10, 1)


def monthly_prices(ticker, end):
    params = urlencode({
        "period1": int(datetime.fromisoformat(str(START)).replace(tzinfo=timezone.utc).timestamp()),
        "period2": int(datetime.fromisoformat(str(end)).replace(tzinfo=timezone.utc).timestamp()),
        "interval": "1d",
    })
    url = f"https://query2.finance.yahoo.com/v8/finance/chart/{ticker}?{params}"
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=20) as response:
        series, = json.load(response)["chart"]["result"]
    if series["meta"]["symbol"] != ticker or series["meta"]["currency"] != "USD":
        raise ValueError(f"Unexpected symbol or currency for {ticker}")
    prices = series["indicators"]["adjclose"][0]["adjclose"]
    monthly = {}
    for stamp, price in zip(series["timestamp"], prices, strict=True):
        day = datetime.fromtimestamp(stamp, timezone.utc).date()
        if not START <= day < end:
            raise ValueError(f"Unexpected observation date for {ticker}: {day}")
        if price is None or not math.isfinite(price) or price <= 0:
            raise ValueError(f"Missing or invalid adjusted close for {ticker} on {day}")
        monthly[day.strftime("%Y-%m")] = (day, price)
    return monthly


def main():
    settings = json.loads((ROOT / "docs" / "project-settings.json").read_text(encoding="utf-8"))
    end = date.fromisoformat(settings["decision_cutoff"]).replace(day=1)
    series = [monthly_prices(ticker, end) for ticker in TICKERS]
    dates = [tuple(day for day, _ in prices.values()) for prices in series]
    if not dates[0] or any(ticker_dates != dates[0] for ticker_dates in dates[1:]):
        raise ValueError("Tickers do not share the same month-end trading dates")
    expected_count = (end.year - START.year) * 12 + end.month - START.month
    if len(dates[0]) != expected_count:
        raise ValueError("History does not cover every requested month")
    target = ROOT / "data" / "monthly-adjusted-prices.csv"
    target.parent.mkdir(exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(("Date", *TICKERS))
        for day in dates[0]:
            writer.writerow((day, *(prices[day.strftime("%Y-%m")][1] for prices in series)))
    print(f"Saved {len(dates[0])} months from {dates[0][0]} through {dates[0][-1]} to {target}")


if __name__ == "__main__":
    main()
