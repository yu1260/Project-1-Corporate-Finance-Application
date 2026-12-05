# December portfolio data

Yahoo Finance chart data supplies daily USD adjusted closes for SGOV, GOVT, IGIB, VT, and COST. The [fetch script](../fetch_monthly_prices.py) selects the last common trading observation in each completed calendar month. The file contains 62 observations from October 29, 2021 through November 30, 2026, producing 61 monthly returns as of the December 1 cutoff. The December 1 unadjusted COST quote is a separate valuation input.

The local price file is `data/monthly-adjusted-prices.csv`. Its SHA-256 is `084C596B73C81E4C5D0D185E247B4D95E79D74956D7EF548D20ADE5FE09C761D`. The downloaded adjusted closes are a provider snapshot and can be revised later. The code requests observations through November 30. Verify redistribution rights before publishing the raw file.

Run `python -B compare_portfolios.py data/monthly-adjusted-prices.csv` from the project folder. The [frozen output](december-portfolio-output.json) records the base and four stress comparisons. The stress comparison keeps each mix's weights fixed, so it answers a different question from the archived engine's reoptimization and drift test.
