#!/usr/bin/env python3
"""Target Project 1: linked five-year statements and FCFF valuation engine.

USD millions except per-share data. Standard library only.
"""
from __future__ import annotations
from copy import deepcopy
import json
from pathlib import Path

YEARS = [2026, 2027, 2028, 2029, 2030]
VALUATION_DATE = "2026-09-10"
MARKET_PRICE = 155.73
WACC = 0.0879
TERMINAL_GROWTH = 0.025
# Latest filed balance-sheet bridge available before valuation date (2026 Q2 10-Q).
BRIDGE_CASH = 5411.0
BRIDGE_DEBT = 15357.0
POINT_IN_TIME_SHARES = 454.296736  # outstanding at 2026-08-21

OPENING = {
    "revenue": 104780.0, "inventory": 12304.0, "ppe": 33749.0,
    "other_assets": 7949.0, "cash": 5488.0, "accounts_payable": 12622.0,
    "debt": 16456.0, "revolver": 0.0, "other_liabilities": 14247.0,
    "equity": 16165.0,
}

COMMON = {
    "depreciation_to_opening_ppe": 3134.0 / 33749.0,
    "tax_rate": 0.223, "inventory_days": 12304.0 / 75511.0 * 365,
    "accounts_payable_days": 12622.0 / 75511.0 * 365,
    "debt_rate": 445.0 / 16456.0, "revolver_rate": 0.06,
    "debt_repayment": 1000.0, "dividends": 2100.0, "buybacks": 500.0,
    "minimum_cash": 3000.0, "revolver_limit": 4000.0,
}

SCENARIOS = {
    "downside": {
        "revenue_growth": [-0.010, 0.000, 0.005, 0.010, 0.015],
        "gross_margin": [0.275, 0.275, 0.276, 0.277, 0.278],
        "sga_to_gp": [0.740, 0.740, 0.738, 0.735, 0.735],
        "capex": [5000.0, 4500.0, 4200.0, 4000.0, 4000.0],
        "basis": "Sales relapse and margin reversion; unusual tariff refund is not capitalized.",
    },
    "base": {
        "revenue_growth": [0.020, 0.030, 0.030, 0.025, 0.025],
        "gross_margin": [0.280, 0.281, 0.282, 0.282, 0.282],
        "sga_to_gp": [0.735, 0.730, 0.725, 0.725, 0.725],
        "capex": [5000.0, 4500.0, 4000.0, 3800.0, 3800.0],
        "basis": "Modest recovery near the FY2023-FY2025 margin range.",
    },
    "upside": {
        "revenue_growth": [0.040, 0.040, 0.035, 0.030, 0.030],
        "gross_margin": [0.282, 0.284, 0.285, 0.285, 0.285],
        "sga_to_gp": [0.728, 0.720, 0.715, 0.715, 0.715],
        "capex": [5200.0, 4800.0, 4400.0, 4200.0, 4200.0],
        "basis": "Traffic, merchandising and advertising gains persist with reinvestment.",
    },
}


def project(case: str = "base", overrides: dict | None = None) -> list[dict[str, float]]:
    a = deepcopy(COMMON)
    a.update(deepcopy(SCENARIOS[case]))
    # Remove net nonrecurring FY2025 SG&A benefit from all scenario starting paths.
    a["sga_to_gp"] = [x + 342.0 / (104780.0-75511.0) for x in a["sga_to_gp"]]
    if overrides:
        a.update(deepcopy(overrides))
    prior = dict(OPENING)
    rows = []
    for i, year in enumerate(YEARS):
        revenue = prior["revenue"] * (1 + a["revenue_growth"][i])
        gross_profit = revenue * a["gross_margin"][i]
        cogs = revenue - gross_profit
        sga = gross_profit * a["sga_to_gp"][i]
        depreciation = prior["ppe"] * a["depreciation_to_opening_ppe"]
        depreciation_separate = depreciation * 2617.0 / 3134.0
        ebit = gross_profit - sga - depreciation_separate
        interest = prior["debt"] * a["debt_rate"] + prior["revolver"] * a["revolver_rate"]
        pretax = ebit - interest
        tax = max(0.0, pretax) * a["tax_rate"]
        net_income = pretax - tax
        inventory = cogs * a["inventory_days"] / 365
        accounts_payable = cogs * a["accounts_payable_days"] / 365
        ppe = prior["ppe"] + a["capex"][i] - depreciation
        delta_nwc = (inventory - prior["inventory"]) - (accounts_payable - prior["accounts_payable"])
        cfo = net_income + depreciation - delta_nwc
        debt_repayment = min(a["debt_repayment"], prior["debt"])
        debt = prior["debt"] - debt_repayment
        dividends, buybacks = a["dividends"], a["buybacks"]
        equity = prior["equity"] + net_income - dividends - buybacks
        cash_pre_draw = prior["cash"] + cfo - a["capex"][i] - debt_repayment - a["dividends"] - a["buybacks"]
        revolver = prior["revolver"]
        # First reduce discretionary distributions before relying on extra borrowing.
        shortfall = max(0.0, a["minimum_cash"] - cash_pre_draw - (a["revolver_limit"]-revolver))
        cut_buybacks = min(buybacks, shortfall)
        buybacks -= cut_buybacks
        cut_dividends = min(dividends, shortfall-cut_buybacks)
        dividends -= cut_dividends
        cash_pre_draw += cut_buybacks + cut_dividends
        equity += cut_buybacks + cut_dividends
        cash = cash_pre_draw
        if cash < a["minimum_cash"]:
            draw = min(a["minimum_cash"] - cash, a["revolver_limit"] - revolver)
            revolver += draw
            cash += draw
        if cash < a["minimum_cash"] - 0.05:
            raise ValueError(f"FY{year}E liquidity failure: cash {cash:.1f}")
        fcff = ebit * (1 - a["tax_rate"]) + depreciation - a["capex"][i] - delta_nwc
        assets = cash + inventory + ppe + prior["other_assets"]
        liabilities_equity = accounts_payable + debt + revolver + prior["other_liabilities"] + equity
        gap = assets - liabilities_equity
        row = {
            "year": year, "revenue": revenue, "gross_profit": gross_profit, "cogs": cogs,
            "sga": sga, "depreciation": depreciation, "depreciation_separate": depreciation_separate,
            "buybacks": buybacks, "dividends": dividends, "distribution_cut": cut_buybacks+cut_dividends, "ebit": ebit, "interest": interest,
            "pretax": pretax, "tax": tax, "net_income": net_income, "inventory": inventory,
            "accounts_payable": accounts_payable, "ppe": ppe, "other_assets": prior["other_assets"],
            "cash": cash, "debt": debt, "revolver": revolver,
            "other_liabilities": prior["other_liabilities"], "equity": equity,
            "cfo": cfo, "capex": a["capex"][i], "financing_cash_flow": -debt_repayment-dividends-buybacks+(revolver-prior["revolver"]),
            "delta_cash": cash-prior["cash"], "delta_nwc": delta_nwc, "fcff": fcff, "gap": gap,
        }
        rows.append(row)
        prior = row
    assert_articulation(rows)
    return rows


def assert_base_reconciles() -> None:
    assets = OPENING["cash"] + OPENING["inventory"] + OPENING["ppe"] + OPENING["other_assets"]
    claims = OPENING["accounts_payable"] + OPENING["debt"] + OPENING["revolver"] + OPENING["other_liabilities"] + OPENING["equity"]
    if abs(assets - claims) > 0.01:
        raise ValueError(f"Base-year filing reconciliation failed: {assets-claims:.2f}")


def assert_articulation(rows: list[dict[str, float]]) -> None:
    assert_base_reconciles()
    prior_cash = OPENING["cash"]
    for r in rows:
        gap = r["cash"]+r["inventory"]+r["ppe"]+r["other_assets"]-r["accounts_payable"]-r["debt"]-r["revolver"]-r["other_liabilities"]-r["equity"]
        if abs(gap) > 0.05:
            raise ValueError(f"FY{r['year']}E balance sheet gap {gap:.2f}")
        expected = prior_cash + r["cfo"] - r["capex"] + r["financing_cash_flow"]
        if abs(expected - r["cash"]) > 0.05:
            raise ValueError(f"FY{r['year']}E cash-flow tie failed")
        prior_cash = r["cash"]


def dcf(rows: list[dict[str, float]], wacc: float = WACC, growth: float = TERMINAL_GROWTH) -> dict[str, float]:
    assert_articulation(rows)
    if not (0 < growth < wacc < 1):
        raise ValueError("Require 0 < terminal growth < WACC < 100%")
    explicit = sum(r["fcff"] / (1+wacc)**n for n, r in enumerate(rows, 1))
    terminal = rows[-1]["fcff"] * (1+growth) / (wacc-growth)
    pv_terminal = terminal / (1+wacc)**5
    ev = explicit + pv_terminal
    equity = ev + BRIDGE_CASH - BRIDGE_DEBT
    return {"pv_explicit": explicit, "pv_terminal": pv_terminal, "enterprise_value": ev,
            "equity_value": equity, "per_share": equity/POINT_IN_TIME_SHARES,
            "terminal_share": pv_terminal/ev}


def reverse_dcf(rows: list[dict[str, float]]) -> float:
    target_ev = MARKET_PRICE * POINT_IN_TIME_SHARES - BRIDGE_CASH + BRIDGE_DEBT
    lo, hi = -0.50, 1.50
    for _ in range(100):
        shift = (lo+hi)/2
        shifted = deepcopy(rows)
        for r in shifted:
            r["fcff"] *= 1+shift
        value = dcf(shifted)["enterprise_value"]
        if value < target_ev: lo = shift
        else: hi = shift
    return (lo+hi)/2


def build_output() -> dict:
    cases = {}
    for name in SCENARIOS:
        rows = project(name)
        cases[name] = {"basis": SCENARIOS[name]["basis"], "valuation": dcf(rows), "statements": rows}
    sensitivity = {}
    for w in [0.0779, 0.0879, 0.0979]:
        sensitivity[f"{w:.2%}"] = {f"{g:.2%}": dcf(project("base"), w, g)["per_share"] for g in [0.015, 0.025, 0.035]}
    base = project("base")
    return {"company":"Target Corporation", "ticker":"TGT", "valuation_date":VALUATION_DATE,
            "currency":"USD millions except per-share", "market_price":MARKET_PRICE,
            "share_basis":"454.296736m common shares outstanding at 2026-08-21",
            "cases":cases, "sensitivity":sensitivity, "reverse_fcff_level_shift":reverse_dcf(base),
            "checks":{"base_year_reconciliation":"PASS","balance_sheet_all_years":"PASS","cash_flow_tie_all_years":"PASS"}}


def main() -> None:
    output = build_output()
    out = Path(__file__).with_name("visible_output.json")
    out.write_text(json.dumps(output, indent=2), encoding="utf-8")
    vals = {k:v["valuation"]["per_share"] for k,v in output["cases"].items()}
    print("TARGET CORPORATION - PROJECT 1 FCFF OUTPUT")
    print(f"Valuation date: {VALUATION_DATE}; market price: ${MARKET_PRICE:.2f}")
    print(f"Downside/base/upside: ${vals['downside']:.2f} / ${vals['base']:.2f} / ${vals['upside']:.2f}")
    print(f"Base terminal-value share: {output['cases']['base']['valuation']['terminal_share']:.1%}")
    print(f"Market-implied uniform FCFF level shift: {output['reverse_fcff_level_shift']:+.1%}")
    print("Checks: PASS - base reconciliation, five balance sheets, five cash-flow ties")
    print("Decision: WATCH / DEFER")
    print(f"Visible output written to {out.name}")


if __name__ == "__main__":
    main()
