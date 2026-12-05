"""Compare a constrained ETF portfolio with a fixed VT-to-COST substitution."""

import argparse
import csv
import io
import json
import math
import sys
from dataclasses import replace
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "baseline" / "project2"))
from engine import GRID, TICKERS, Inputs, evaluate
from portfolio import build_covariance, estimate_from_csv, search_lowest_risk


def compare(prices_path, settings):
    cutoff = date.fromisoformat(settings["decision_cutoff"])
    with prices_path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.reader(source))
    tickers = (*TICKERS, settings["ticker"])
    if not rows or tuple(rows[0]) != ("Date", *tickers):
        raise ValueError("Expected header: Date,SGOV,GOVT,IGIB,VT,COST")
    prices = rows[1:]
    dates = [date.fromisoformat(row[0]) for row in prices]
    months = [day.year * 12 + day.month for day in dates]
    if len(dates) < 37 or any(b - a != 1 for a, b in zip(months, months[1:])):
        raise ValueError("Supply at least 37 consecutive monthly observations.")
    if any(day >= cutoff.replace(day=1) for day in dates):
        raise ValueError("Use completed months only, ending in the month before the cutoff.")
    if months[-1] != cutoff.year * 12 + cutoff.month - 1:
        raise ValueError("Price history must include the last completed month before cutoff.")
    if any(not math.isfinite(float(price)) for row in prices for price in row[1:]):
        raise ValueError("All prices must be finite.")
    buffer = io.StringIO()
    csv.writer(buffer).writerows(rows)
    sleeves, correlations = estimate_from_csv(buffer)
    shorter, short_correlations = estimate_from_csv(buffer, last_36=True)
    mandate = Inputs()
    etf_sleeves = {ticker: sleeves[ticker] for ticker in TICKERS}
    etf_correlations = {
        ticker: {other: correlations[ticker][other] for other in TICKERS}
        for ticker in TICKERS
    }
    base = search_lowest_risk(
        etf_sleeves, etf_correlations, mandate.net_floor + mandate.cost_bps / 10_000,
        {"SGOV"}, mandate.reserve, step=GRID,
    )
    if base is None:
        return {"as_of": str(cutoff), "status": "No feasible ETF baseline"}

    original = dict(base["weights"], COST=0.0)
    proposed = dict(original)
    funding_ticker = settings["funding_ticker"]
    weight = settings["maximum_position_weight"]
    if proposed[funding_ticker] + 1e-12 < weight:
        return {
            "as_of": str(cutoff), "original_weights": original,
            "status": "Baseline has insufficient VT to fund the full COST allocation",
        }
    proposed[funding_ticker] -= weight
    proposed["COST"] = weight

    def evaluate_pair(model_sleeves, model_correlations, inputs):
        covariance = build_covariance(model_sleeves, model_correlations)
        return {
            "original": evaluate(original, model_sleeves, covariance, inputs),
            "hypothetical": evaluate(proposed, model_sleeves, covariance, inputs),
        }

    shifted = {ticker: dict(stats) for ticker, stats in sleeves.items()}
    shifted["VT"]["return"] -= .01
    return {
        "as_of": str(cutoff),
        "first_price_date": str(dates[0]),
        "last_price_date": str(dates[-1]),
        "monthly_returns": len(dates) - 1,
        "method": "Fixed weights under each stress; no reoptimization after funding.",
        "base": evaluate_pair(sleeves, correlations, mandate),
        "stresses": {
            "Alternate 36-month window": evaluate_pair(shorter, short_correlations, mandate),
            "VT expected return minus 1 pp": evaluate_pair(shifted, correlations, mandate),
            "Annual cost plus 25 bp": evaluate_pair(
                sleeves, correlations, replace(mandate, cost_bps=mandate.cost_bps + 25)
            ),
            "SGOV minimum plus 10 pp": evaluate_pair(
                sleeves, correlations, replace(mandate, reserve=mandate.reserve + .10)
            ),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prices", type=Path, help="Aligned monthly adjusted closes as CSV")
    args = parser.parse_args()
    settings = json.loads((ROOT / "docs" / "project-settings.json").read_text(encoding="utf-8"))
    try:
        print(json.dumps(compare(args.prices, settings), indent=2, allow_nan=False))
    except (OSError, ValueError) as error:
        parser.error(str(error))
