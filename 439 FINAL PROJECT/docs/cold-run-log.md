# README cold-run record

## Clean-copy preflight

| Field | Record |
| --- | --- |
| Environment | Windows, Python 3.13.15, temporary copy with the price snapshot and no API key |
| README command | `python -B app.py` |
| First failure | The server printed its startup URL. A separate test process timed out when connecting to port 8501 in the automation environment. |
| Response | Started the same HTTP handler from the clean copy in a same-process test. It returned HTTP 200 in 0.19 seconds including setup. |
| Visible output | Costco allocation review, December 1 market close of $1,077.06, entry ceiling of $213.35, and 0% COST. |
| Disposition | Clean-copy handler verified. Independent README-only cold run pending. |

## Independent reviewer

Give the reviewer only the README and project access. Record their environment, exact command, elapsed time, first failure and response, and whether they reached the named output. Preserve the first attempt if a repair is needed, then record the fresh run.
