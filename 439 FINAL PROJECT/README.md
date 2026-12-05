OpenAI Codex assisted with the Python application, financial calculations, and validation record. The student makes the final analysis and decision. Education, not investment advice.

# Costco allocation review

## Start the app

Use Python 3.13. In VS Code, open the `439 FINAL PROJECT` folder inside the repository. In its PowerShell terminal, run:

```powershell
python -B app.py
```

Open [http://127.0.0.1:8501](http://127.0.0.1:8501). The visible output is **Costco allocation review**. The first screen should show the December 1, 2026 market close of $1,077.06, the $213.35 maximum entry price, and a 0% COST recommendation. Stop the server with Ctrl+C.

The app uses the standard library and the aligned price file in `data/monthly-adjusted-prices.csv`. In a fresh GitHub checkout, fetch the local input before starting the app:

```powershell
python -B fetch_monthly_prices.py
python -B app.py
```

The fetch requires internet access. The [data note](docs/portfolio-data-source.md) documents the original snapshot and the possibility of provider revisions.

Switch to **5% locked test** to reproduce the changed-input view and expand the forecast to see how it flows into cash. The **Portfolio comparison** shows the two mixes and the net return and verdict for each fixed-weight stress.

## Purdue GenAI Studio review

Create an API key in GenAI Studio under **Settings → Account → API Keys**. In the project's local `.env` file, paste the key after `GENAI_API_KEY=`, save, and restart the app. Git ignores this local file. The app also accepts a key set in the launching terminal:

```powershell
$env:GENAI_API_KEY = Read-Host 'Purdue GenAI Studio API key' -MaskInput
python -B app.py
```

Select **Run Purdue AI review**. The app sends the filing prompt to Purdue and checks that the returned source ID and quotation match the supplied excerpt. Review the interpretation against the filing yourself. The default model is `gpt-oss:120b`. If your account requires another model, set `GENAI_MODEL` to its exact model ID before starting the app. Each reviewer can use their own key. [Purdue API documentation](https://docs.rcac.purdue.edu/services/genai/api/)

If the API is unavailable, copy the exact prompt into a generative AI tool and paste the JSON response. Record the route, exact response, and analyst disposition. [Recorded manual review](docs/ai-filing-review.json)

## README-only cold run

An independent reviewer should use their own computer and follow this README without coaching. The decision screen works without an API key. The live Purdue review uses the reviewer's own key when available.

1. Start a timer, open the project folder, and follow **Start the app**.
2. Open the local URL and verify the **Costco allocation review** title and the December 1 market close, entry ceiling, and **0% COST** recommendation listed above.
3. Select **5% locked test** and verify the $193.11 entry ceiling and the unchanged 0% COST recommendation.
4. Record the following in the [cold-run log](docs/cold-run-log.md). If something fails, keep the first attempt and record any fix and fresh attempt.

| Record | Your result |
| --- | --- |
| Environment (OS and Python version) | |
| Exact command or commands | |
| Elapsed time to visible output | |
| First failure, if any | |
| What you did next | |
| Visible-output URL and result reached | |

## Evidence

- [DCF calculations](docs/costco-dcf-calculations.md)
- [December portfolio comparison](docs/december-portfolio-output.json)
- [Locked changed-input evidence](docs/locked-changed-input-output.json)
- [Stale quote test](docs/stale-quote-test.json)
- [Live Purdue review and analyst disposition](docs/purdue-api-run.md)
- [Evidence graph](docs/evidence-graph.csv)
