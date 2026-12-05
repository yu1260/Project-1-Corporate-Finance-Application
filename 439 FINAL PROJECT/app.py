"""Local reviewer app. Run with Python 3.13 and open http://127.0.0.1:8501."""

import json
import os
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen

from committee_decision import committee_decision
from compare_portfolios import ROOT, compare

FILING = "https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm"
GENAI_ENDPOINT = "https://genai.rcac.purdue.edu/api/chat/completions"
GENAI_MODEL = "gpt-oss:120b"
SOURCES = {
    "renewal": "Our worldwide renewal rate is adversely impacted by membership growth in certain international markets and a higher penetration of memberships sold online, including through digital membership promotions, which renew at a slightly lower rate on average.",
    "pricing": "The fee income increase accounted for approximately 30% and 40% of membership income growth during 2026 and 2025.",
}
PROMPT = (
    "You are reviewing a 7% annual Costco membership-fee growth assumption. "
    "Using only the excerpts below, identify one reason to challenge the assumption. "
    "Explain why the passage matters without inventing a forecast or asserting causation "
    "beyond the excerpt. Return a JSON object with exactly three string fields: "
    "source_id, quote, and challenge. Copy the supporting quote verbatim.\n\n"
    + "\n".join(f"{key}: {value}" for key, value in SOURCES.items())
)

STYLE = """
* { box-sizing: border-box; }
body { margin: 0; background: #f3f5f2; color: #192a24; font: 16px/1.55 system-ui, sans-serif; }
main { max-width: 1050px; margin: auto; padding: 40px 22px 70px; }
h1 { font-size: clamp(2.5rem, 7vw, 4.5rem); line-height: 1; letter-spacing: -.06em; margin: 12px 0; }
h2 { margin-top: 0; font-size: 1.35rem; }
a { color: #23584a; }
.hero, section { border-radius: 18px; padding: clamp(18px, 4vw, 32px); margin: 20px 0; }
.hero { background: #17382f; color: white; }
.hero p { margin: 8px 0; }
section { background: white; border: 1px solid #dce3dc; }
.metrics { display: grid; grid-template-columns: repeat(auto-fit,minmax(155px,1fr)); gap: 12px; }
.metrics div { background: #edf3ee; border-radius: 10px; padding: 12px; }
.metrics strong { display: block; font-size: 1.45rem; }
.checks { display: flex; flex-wrap: wrap; gap: 10px 24px; margin-top: 16px; }
.jump-links, .scenario { display: flex; flex-wrap: wrap; gap: 8px; margin: 16px 0; }
.jump-links a, .scenario a { display: inline-block; padding: 7px 13px; border-radius: 8px; }
.jump-links a { background: #e7efe8; }
.scenario a { border: 1px solid #b4c7ba; text-decoration: none; }
.scenario a[aria-current="page"] { background: #17382f; color: white; border-color: #17382f; }
.intro { max-width: 68ch; }
button, summary { cursor: pointer; }
:focus-visible { outline: 3px solid #b86d19; outline-offset: 3px; }
.muted { color: #52665e; }
.scroll { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; }
th, td { border-bottom: 1px solid #e0e7e1; padding: 10px; text-align: left; }
label { display: block; margin-top: 14px; font-weight: 600; }
textarea { display: block; width: 100%; margin-top: 6px; padding: 12px; font: inherit; }
button { margin-top: 14px; background: #17382f; color: white; padding: 10px 17px; border: 0; border-radius: 8px; font: inherit; cursor: pointer; }
pre { white-space: pre-wrap; overflow-wrap: anywhere; background: #edf3ee; padding: 12px; }
blockquote { margin-left: 0; padding-left: 14px; border-left: 3px solid #45806e; }
"""


def validate_ai_response(raw):
    """Check provenance and quotation; the reviewer assesses the interpretation."""
    try:
        response = json.loads(raw)
    except json.JSONDecodeError as error:
        raise ValueError("Paste a valid JSON object from the model.") from error
    fields = {"source_id", "quote", "challenge"}
    if not isinstance(response, dict) or set(response) != fields:
        raise ValueError("Use exactly source_id, quote, and challenge.")
    if any(not isinstance(response[key], str) or not response[key].strip() for key in fields):
        raise ValueError("Each field needs a nonempty text value.")
    passage = SOURCES.get(response["source_id"])
    if passage is None or response["quote"].strip() != passage:
        raise ValueError("The source ID and verbatim quote must match a full filing excerpt.")
    return response


def request_purdue_review():
    """Send the filing review prompt to Purdue and return the exact model text."""
    key = os.environ.get("GENAI_API_KEY", "").strip()
    if not key:
        raise ValueError("Add GENAI_API_KEY to the project's .env file, then restart the app.")
    model = os.environ.get("GENAI_MODEL", GENAI_MODEL)
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": PROMPT}],
        "stream": False,
    }).encode("utf-8")
    request = Request(GENAI_ENDPOINT, data=payload, headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }, method="POST")
    try:
        with urlopen(request, timeout=60) as response:
            result = json.load(response)
        raw = result["choices"][0]["message"]["content"]
    except HTTPError as error:
        raise ValueError(f"Purdue GenAI Studio returned HTTP {error.code}. Check your key and model access.") from error
    except (URLError, TimeoutError) as error:
        raise ValueError("Could not reach Purdue GenAI Studio. Try again or use the manual route.") from error
    except (ValueError, KeyError, IndexError, TypeError) as error:
        raise ValueError("Purdue GenAI Studio returned an unexpected response.") from error
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Purdue GenAI Studio returned an empty review.")
    return raw


def render_page(settings, portfolios, scenario, raw="", review=None, error=""):
    decision = committee_decision(settings, portfolios, scenario)
    mix_rows = ""
    for key, label in (("original", "Original ETF mix"), ("hypothetical", "Hypothetical COST mix")):
        mix = portfolios["base"][key]
        weights = " · ".join(f"{ticker} {weight:.0%}" for ticker, weight in mix["weights"].items() if weight)
        mix_rows += (f"<tr><th scope='row'>{label}</th><td>{weights}</td>"
                     f"<td>{mix['net']:.2%}</td><td>{mix['volatility']:.2%}</td></tr>")
    stress_rows = ""
    for label, stress in portfolios["stresses"].items():
        cells = ""
        for key in ("original", "hypothetical"):
            case = stress[key]
            failures = escape(", ".join(case["failures"]))
            verdict = f"Fail — {failures}" if failures else "Pass"
            cells += f"<td><strong>{case['net']:.2%}</strong><br>{verdict}</td>"
        stress_rows += f"<tr><th scope='row'>{escape(label)}</th>{cells}</tr>"
    forecast_rows = ""
    for year in decision["forecast"]:
        forecast_rows += (
            f"<tr><th scope='row'>{year['fiscal_year']}</th>"
            f"<td>{year['membership_fee_revenue_usd_m']:,.2f}</td>"
            f"<td>{year['operating_income_usd_m']:,.2f}</td>"
            f"<td>{year['working_capital_change_usd_m']:,.2f}</td>"
            f"<td>{year['fcff_usd_m']:,.2f}</td></tr>"
        )
    if error:
        review_html = f"<p role='alert'><strong>Review rejected.</strong> {escape(error)}</p>"
    elif review:
        review_html = (
            f"<p role='status'><strong>Citation matched. Analyst review required.</strong></p>"
            f"<blockquote>{escape(review['quote'])}</blockquote>"
            f"<p>{escape(review['challenge'])}</p>"
        )
    else:
        review_html = "<p><strong>Review pending.</strong> Paste a response to check its filing citation.</p>"
    reasons = " ".join(decision["blocking_reasons"]) or "Valuation and portfolio checks passed."
    action_title = (
        "Keep Costco at 0%" if decision["recommended_cost_weight"] == 0
        else f"Consider a {decision['recommended_cost_weight']:.0%} Costco allocation"
    )
    baseline_current = ' aria-current="page"' if scenario == .07 else ""
    changed_current = ' aria-current="page"' if scenario == .05 else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Costco allocation review</title><style>{STYLE}</style></head><body><main>
<p class="muted">Analysis built with OpenAI Codex assistance. Education, not investment advice.</p>
<header class="hero"><p>Reserve portfolio committee · {decision['as_of']} market close</p>
<h1>Costco allocation review</h1>
<p><strong>{action_title}</strong></p>
<p class="intro">{escape(reasons)}</p>
<div class="checks"><span>Valuation eligibility: <strong>{'Pass' if decision['valuation_pass'] else 'Fail'}</strong></span>
<span>Hypothetical portfolio checks: <strong>{'Pass' if decision['portfolio_pass'] else 'Fail'}</strong></span></div>
</header>
<nav class="jump-links" aria-label="On this page">
<a href="#valuation">Valuation</a><a href="#portfolio">Portfolios</a><a href="#filing-review">AI filing review</a>
</nav>
<section id="valuation"><h2>Valuation</h2>
<nav class="scenario" aria-label="Membership-fee growth scenario">
<a href="/#valuation"{baseline_current}>7% baseline</a>
<a href="/?scenario=5#valuation"{changed_current}>5% locked test</a>
</nav>
<p class="intro">The maximum entry price is 90% of the estimated value per share. The market close must be at or below that price to pass.</p>
<div class="metrics"><div>Market close<strong>${decision['market_close_usd']:,.2f}</strong></div>
<div>DCF value<strong>${decision['base_dcf_usd']:,.2f}</strong></div>
<div>Maximum entry price<strong>${decision['maximum_entry_price_usd']:,.2f}</strong></div>
<div>Price check<strong>{'Pass' if decision['valuation_pass'] else 'Fail'}</strong></div></div>
<details><summary>Five-year cash-flow forecast (USD millions)</summary>
<div class="scroll"><table><thead><tr><th>Fiscal year</th><th>Membership fees</th><th>Operating income</th>
<th>Change in working capital</th><th>Free cash flow</th></tr></thead><tbody>{forecast_rows}</tbody></table></div>
</details></section>
<section id="portfolio"><h2>Portfolio comparison</h2>
<p class="intro">The hypothetical mix moves 5 percentage points from VT to Costco. Net return subtracts the model’s annual cost. The mandate requires at least 6.00% net return.</p>
<p class="muted">Prices through {portfolios['last_price_date']} · {portfolios['monthly_returns']} monthly returns.</p>
<div class="scroll"><table><thead><tr><th>Mix</th><th>Weights</th><th>Net annual return</th><th>Annual volatility</th></tr></thead>
<tbody>{mix_rows}</tbody></table></div>
<div class="scroll"><table><thead><tr><th>Fixed-weight stress</th><th>Original net return and verdict</th><th>Hypothetical net return and verdict</th></tr></thead>
<tbody>{stress_rows}</tbody></table></div></section>
<section id="filing-review"><h2>AI filing review</h2>
<p class="intro">Check whether the AI’s challenge to the 7% growth assumption is supported by Costco’s filing.</p>
<form method="post" action="/review#filing-review">
<input type="hidden" name="scenario" value="{5 if scenario == .05 else 7}">
<button type="submit" name="route" value="purdue">Run Purdue AI review</button>
</form>
<p>Review the result against the <a href="{FILING}">Costco FY2026 Form 10-K</a> before relying on it.
If the API is unavailable, send the prompt to a generative AI tool and paste its response below.</p>
<details><summary>Exact prompt and filing excerpts</summary><pre>{escape(PROMPT)}</pre></details>
<form method="post" action="/review#filing-review"><input type="hidden" name="scenario" value="{5 if scenario == .05 else 7}">
<label for="response">Model response (JSON)</label><textarea id="response" name="response" rows="6" maxlength="12000" spellcheck="false" required>{escape(raw)}</textarea>
<button type="submit">Check citation</button></form>{review_html}</section>
</main></body></html>"""


class ReviewerHandler(BaseHTTPRequestHandler):
    def send_page(self, scenario, raw="", review=None, error=""):
        content = render_page(self.server.settings, self.server.portfolios, scenario, raw, review, error)
        body = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/":
            self.send_error(404)
            return
        self.send_page(.05 if parse_qs(url.query).get("scenario") == ["5"] else .07)

    def do_POST(self):
        if self.path != "/review":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 50000:
                raise ValueError
            form = parse_qs(self.rfile.read(length).decode(), max_num_fields=4)
        except ValueError:
            self.send_error(400)
            return
        scenario = .05 if form.get("scenario") == ["5"] else .07
        raw = form.get("response", [""])[0]
        try:
            if form.get("route") == ["purdue"]:
                raw = request_purdue_review()
            review = validate_ai_response(raw)
        except ValueError as error:
            self.send_page(scenario, raw=raw, error=str(error))
        else:
            self.send_page(scenario, raw=raw, review=review)


def load_local_api_key():
    """Load the local API key when the launching environment has no key."""
    if os.environ.get("GENAI_API_KEY", "").strip():
        return
    env_file = ROOT / ".env"
    if not env_file.is_file():
        return
    for line in env_file.read_text(encoding="utf-8-sig").splitlines():
        name, separator, value = line.partition("=")
        if separator and name.strip() == "GENAI_API_KEY":
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
                value = value[1:-1].strip()
            if value:
                os.environ["GENAI_API_KEY"] = value
            return


def main():
    load_local_api_key()
    settings = json.loads((ROOT / "docs" / "project-settings.json").read_text(encoding="utf-8"))
    portfolios = compare(ROOT / "data" / "monthly-adjusted-prices.csv", settings)
    if "base" not in portfolios:
        raise SystemExit(portfolios["status"])
    with HTTPServer(("127.0.0.1", 8501), ReviewerHandler) as server:
        server.settings = settings
        server.portfolios = portfolios
        print("Costco allocation review: http://127.0.0.1:8501", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
