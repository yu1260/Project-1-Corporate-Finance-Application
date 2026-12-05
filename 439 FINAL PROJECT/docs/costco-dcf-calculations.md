# Costco DCF calculations

Decision cutoff: December 1, 2026, regular market close (4:00 p.m. Eastern).

Financial figures are in USD millions, shares are in millions, and prices are in USD per share. The market quote and entry rule are recorded in [project settings](project-settings.json).

## FY2026 historical inputs

| Input | Value | Filing location |
| --- | ---: | --- |
| Net sales | 297,247 | Item 7, Net Sales |
| Membership fees | 5,907 | Item 7, Membership Fees |
| Merchandise gross profit | 32,968 | Item 7, Gross Margin |
| SG&A | 27,190 | Item 7, Selling, General and Administrative Expenses |
| Operating income | 11,685 | Item 8, Consolidated Statements of Operations |
| Effective tax rate | 24.7% | Item 7, Highlights for 2026 |
| Depreciation and amortization | 2,674 | Note 11, Segment Reporting |
| Capital expenditures | 6,435 | Item 8, Consolidated Statements of Cash Flows |
| Cash and cash equivalents | 20,207 | Item 8, Consolidated Balance Sheets |
| Short-term investments | 1,094 | Item 8, Consolidated Balance Sheets |
| Common shares outstanding on September 29, 2026 | 443.129349 | Cover page |
| FY2027 capital expenditure guidance | About 7,500 | Item 7, Liquidity and Capital Resources |

[Costco FY2026 Form 10-K](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm) · [SEC filing record, October 7, 2026](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/0000909832-26-000093-index.htm)

## Historical tie-out

Costco's merchandise gross profit plus membership fees less SG&A reproduces reported operating income.

```text
32,968 + 5,907 - 27,190 = 11,685 USD million
```

**Verification.** The student independently checked this arithmetic with a calculator and confirmed the result.

| Calculation | Formula | Result |
| --- | --- | ---: |
| Total revenue | 297,247 + 5,907 | 303,154 million |
| Merchandise gross margin | 32,968 ÷ 297,247 | 11.09% |
| SG&A as a share of net sales | 27,190 ÷ 297,247 | 9.15% |
| Cash and short-term investments before any operating cash adjustment | 20,207 + 1,094 | 21,301 million |

## Five-year forecast formulas

Apply these formulas to each year from FY2027 through FY2031. The historical ratios above are reference points. Forecast rates require explicit assumptions.

| Forecast line | Calculation |
| --- | --- |
| Net sales | Prior-year net sales × (1 + sales growth) |
| Membership fees | Prior-year membership fees × (1 + fee growth) |
| Merchandise gross profit | Net sales × merchandise gross margin |
| SG&A | Net sales × SG&A rate |
| Operating income | Merchandise gross profit + membership fees − SG&A |
| After-tax operating profit | Operating income × (1 − tax rate) |
| Change in operating working capital | Current-year operating working capital − prior-year operating working capital |
| Free cash flow to the firm (FCFF) | After-tax operating profit + D&A − capex − change in operating working capital |

### FY2027 first-pass operating forecast

Use the student-approved growth assumptions of **6% for merchandise sales** and **7% for membership fees**. Sales growth assumes continued expansion with less help from gasoline prices and foreign exchange than in FY2026. Fee growth assumes continued sign-ups and Executive upgrades as the benefit from the previous fee increase fades. These are project assumptions. Carry forward the exact FY2026 merchandise gross margin and SG&A rate for the FY2027 first pass.

| Line | Calculation | FY2027 result |
| --- | --- | ---: |
| Merchandise sales | 297,247 × 1.06 | 315,081.82 |
| Membership fees | 5,907 × 1.07 | 6,320.49 |
| Merchandise gross profit | 315,081.82 × (32,968 ÷ 297,247) | 34,946.08 |
| SG&A | 315,081.82 × (27,190 ÷ 297,247) | 28,821.40 |
| Operating income | 34,946.08 + 6,320.49 − 28,821.40 | 12,445.17 |

### FY2027 first-pass free cash flow

Use the FY2026 effective tax rate of 24.7% as a forecast proxy and keep D&A at its FY2026 share of merchandise sales. Use management's approximate $7,500 million capex guidance for Year 1. For this first pass, operating working capital includes receivables and merchandise inventory less accounts payable and deferred membership fees. Other operating balance-sheet items are excluded from the proxy.

| Line | Calculation | USD millions |
| --- | --- | ---: |
| FY2026 operating working capital | 3,959 + 19,324 − 22,591 − 3,006 | −2,314.00 |
| FY2027 operating working capital | (3,959 + 19,324 − 22,591) × 1.06 − 3,006 × 1.07 | −2,482.90 |
| Change in working capital | −2,482.90 − (−2,314.00) | −168.90 |
| After-tax operating profit | 12,445.17 × (1 − 0.247) | 9,371.21 |
| Depreciation and amortization | 2,674 × 1.06 | 2,834.44 |
| Capital expenditures | FY2027 management guidance | 7,500.00 |
| **Free cash flow to the firm** | **9,371.21 + 2,834.44 − 7,500.00 − (−168.90)** | **4,874.55** |

Receivables, inventory, and accounts payable grow with merchandise sales. Deferred membership fees grow with forecast fee revenue. Under this assumption, the decrease in net operating working capital releases $168.90 million of cash. [Costco FY2026 Form 10-K, Items 7 and 8](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm)

### Five-year working baseline

For FY2028–FY2031, carry forward 6% merchandise sales growth, 7% membership fee growth, and the FY2027 margin, tax, D&A, and working-capital conventions. After using management's FY2027 estimate, grow capex at the same 6% rate as merchandise sales. These later-year rates are provisional modeling assumptions. Calculations retain full precision before display.

| Fiscal year | Sales | Fees | EBIT | After-tax operating profit | D&A | Capex | Change in working capital | FCFF |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2027 | 315,081.82 | 6,320.49 | 12,445.17 | 9,371.21 | 2,834.44 | 7,500.00 | -168.90 | 4,874.55 |
| 2028 | 333,986.73 | 6,762.92 | 13,255.09 | 9,981.08 | 3,004.51 | 7,950.00 | -181.14 | 5,216.72 |
| 2029 | 354,025.93 | 7,236.33 | 14,118.02 | 10,630.87 | 3,184.78 | 8,427.00 | -194.26 | 5,582.90 |
| 2030 | 375,267.49 | 7,742.87 | 15,037.46 | 11,323.21 | 3,375.86 | 8,932.62 | -208.32 | 5,974.78 |
| 2031 | 397,783.54 | 8,284.87 | 16,017.14 | 12,060.91 | 3,578.42 | 9,468.58 | -223.40 | 6,394.14 |

## Discounting and price check

1. Discount each annual FCFF to the decision date using `FCFF / (1 + WACC)^t`, where `t` is the number of years from the decision date to the assumed cash-flow date.
2. Calculate terminal value at the end of FY2031 as `FY2031 FCFF × (1 + terminal growth) / (WACC − terminal growth)`. WACC must exceed terminal growth. Discount terminal value to the decision date.
3. Add the present values of forecast FCFF and terminal value to obtain enterprise value. Record the discounted terminal value as a share of enterprise value.
4. Add excess cash and investments and subtract debt and other financing claims under the documented lease convention. Divide the resulting equity value by 443.129349 million shares.
5. Multiply the base-case DCF value per share by 90% to obtain the maximum entry price. Compare that amount with the December 1 unadjusted close of **$1,077.06**.

The price rule implies a minimum DCF value of `1,077.06 / 0.90 = 1,196.7333…` per share, or approximately **$1,196.73**. Use unrounded values for the actual price check. [December 1 market quote and cross-check](project-settings.json)

### 1. Discount the cash flows

Use **8.0% WACC** and **2.5% perpetual growth** as provisional model assumptions. The WACC is a scenario input. Discount fiscal year-end cash flows using 0.75 years from December 1 to the first year-end as an approximation, then one-year increments.

| Fiscal year | FCFF, USD millions | Years to cash flow | Present value, USD millions |
| --- | ---: | ---: | ---: |
| 2027 | 4,874.55 | 0.75 | 4,601.15 |
| 2028 | 5,216.72 | 1.75 | 4,559.38 |
| 2029 | 5,582.90 | 2.75 | 4,517.98 |
| 2030 | 5,974.78 | 3.75 | 4,476.96 |
| 2031 | 6,394.14 | 4.75 | 4,436.28 |
| **Total forecast cash flows** | | | **22,591.76** |

Terminal value at FY2031 is `6,394.14 × 1.025 ÷ (0.08 − 0.025) = 119,163.52` million. Discounting that amount over 4.75 years gives **$82,676.19 million**. Enterprise value is **$105,267.95 million**, of which **78.54%** is discounted terminal value. The discounting starts with the displayed FCFF values above and retains precision through the calculation.

### 2. Bridge to equity value per share

Start with fiscal year-end cash and short-term investments as a cash proxy and subtract the two dividends that are outside a December 1 buyer's entitlement. The special dividend was payable December 4 to holders of record November 24. Estimate both distributions using the 10-K cover-page share count. This is a partial roll-forward of fiscal year-end balances, with remaining post-year-end balance changes and operating cash requirements unmodeled.

| Bridge item | Calculation | USD millions |
| --- | --- | ---: |
| Enterprise value | Forecast cash flows + discounted terminal value | 105,267.95 |
| Add cash and short-term investments | 20,207 + 1,094 | +21,301.00 |
| Subtract carrying debt | 2,248 + 3,914 | −6,162.00 |
| Subtract finance lease liabilities | 94 + 1,319 | −1,413.00 |
| Subtract regular dividend paid November 13 | 1.47 × 443.129349 | −651.40 |
| Subtract special dividend owed to November 24 holders | 30 × 443.129349 | −13,293.88 |
| **Equity value** | | **105,048.67** |

Operating lease costs remain in forecast operating expenses. The bridge deducts finance lease liabilities as financing claims. The simplified forecast uses reported operating margins without a separate adjustment for any finance lease interest embedded in merchandise costs. Divide equity value by **443.129349 million shares** to get **$237.06 per share**. [Costco FY2026 Form 10-K, balance sheet and Notes 4–5](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm) · [October regular dividend filing](https://d18rn0p25nwr6d.cloudfront.net/CIK-0000909832/369e0b8b-3a81-4948-b074-4b8a75594ca6.pdf#page=2) · [November special dividend filing](https://www.sec.gov/Archives/edgar/data/909832/000090983226000134/cost-20261107.htm)

### 3. Apply the entry rule

| Price check | Result |
| --- | ---: |
| Base DCF value per share | $237.06 |
| Maximum entry price (90% of unrounded DCF value) | $213.35 |
| December 1 unadjusted close | $1,077.06 |
| **Valuation eligibility** | **Fails entry rule** |

The working valuation flags COST as ineligible at the December 1 close under the configured rule. The [integrated baseline](committee-baseline-output.json) confirms that the hypothetical position passes its portfolio checks while the valuation rule blocks it. The system-readiness verdict remains pending.

## Locked changed-input test

The student-authored prediction was [committed to GitHub before the run](https://github.com/yu1260/Project-1-Corporate-Finance-Application/blob/65a71ddac7352b6afd91121d3b30ee2d4dff3e33/docs/locked-changed-input-prediction.md). The test changed annual membership-fee growth in FY2027–FY2031 from 7% to 5%. All other inputs, the market quote, and the portfolio analysis were held fixed.

| Output | 7% baseline | 5% changed case |
| --- | ---: | ---: |
| FY2027 membership revenue, USD millions | 6,320.49 | 6,202.35 |
| FY2027 working-capital cash release, USD millions | 168.90 | 108.78 |
| FY2027 FCFF, USD millions | 4,874.55 | 4,725.47 |
| DCF value per share | $237.06 | $214.56 |
| Maximum entry price | $213.35 | $193.11 |
| Recommended COST weight | 0% | 0% |

All three predicted decision outputs matched. The lower fee growth reduced operating income and the working-capital cash release. The entry ceiling remained below the fixed $1,077.06 close.

Run `python -B committee_decision.py` for the baseline and `python -B committee_decision.py --fee-growth 0.05` for the changed case. [Saved comparison with all five forecast years](locked-changed-input-output.json)
