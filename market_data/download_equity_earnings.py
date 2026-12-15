"""Earnings announcement times for the 200-stock panel, from SEC EDGAR (free, public, no key).

A US company announces quarterly results with a press release and files it with the
SEC as Form 8-K, item 2.02 ("Results of Operations and Financial Condition"). EDGAR
records the moment each filing was accepted. That timestamp tells us whether the
results came out before the open, during the session, or after the close.

For every stock: map ticker to the SEC's company number (CIK), fetch the company's
filing history (data.sec.gov/submissions, plus the older-filings pages), and keep
every 8-K or 8-K/A whose items include 2.02. Raw responses are saved, then one table:

  earnings_8k.csv   symbol, cik, form, accession, filing_date, report_date,
                    accepted_utc, accepted_ny (New York time), session
  session:          "before open" (before 9:30), "during" (9:30-16:00), "after close"

Rate: under the SEC's limit of 10 requests a second. The SEC asks automated clients
to name themselves in the User-Agent; a generic research name is used.

    python market_data/download_equity_earnings.py
    python market_data/download_equity_earnings.py --out market_data/datasets/equity_earnings_sec_<date>   # a later refresh
"""
import argparse
import csv
import gzip
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

HERE = Path(__file__).resolve().parent
DAILY = HERE / "datasets/equity_daily_expanded_2016_2026-11-09"
OUT = HERE / "datasets/equity_earnings_sec_2026-11-29"
AGENT = "TDA-Research academic script research@example.com"
NY = ZoneInfo("America/New_York")
SPACING = 0.15


def get(url, _last=[0.0]):
    wait = _last[0] + SPACING - time.time()
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read()
        if response.headers.get("Content-Encoding") == "gzip":
            body = gzip.decompress(body)
    return json.loads(body)


def cached(path, url):
    if path.exists():
        return json.load(gzip.open(path))
    payload = get(url)
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt") as stream:
        json.dump(payload, stream)
    return payload


def session(ny):
    minutes = ny.hour * 60 + ny.minute
    return "before open" if minutes < 9 * 60 + 30 else ("after close" if minutes >= 16 * 60 else "during")


def main():
    global OUT, DAILY
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=OUT, help="dataset folder (a new folder for a refresh)")
    parser.add_argument("--daily", type=Path, default=DAILY, help="daily dataset that supplies the symbols")
    args = parser.parse_args()
    OUT, DAILY = args.out.resolve(), args.daily.resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    with (DAILY / "universe.csv").open() as stream:
        symbols = sorted(r["symbol"] for r in csv.DictReader(stream) if r["role"] == "equity")
    tickers = cached(OUT / "raw/company_tickers.json.gz", "https://www.sec.gov/files/company_tickers.json")
    cik_of = {v["ticker"].upper(): int(v["cik_str"]) for v in tickers.values()}
    rows, missing = [], []
    for symbol in symbols:
        cik = cik_of.get(symbol) or cik_of.get(symbol.replace(".", "-"))
        if cik is None:
            missing.append(symbol)
            continue
        main_page = cached(OUT / f"raw/submissions/CIK{cik:010d}.json.gz", f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
        pages = [main_page["filings"]["recent"]]
        for extra in main_page["filings"].get("files", []):
            pages.append(cached(OUT / f"raw/submissions/{extra['name']}.gz", f"https://data.sec.gov/submissions/{extra['name']}"))
        for page in pages:
            for i, form in enumerate(page["form"]):
                if form not in ("8-K", "8-K/A") or "2.02" not in page["items"][i].split(","):
                    continue
                accepted = datetime.fromisoformat(page["acceptanceDateTime"][i].replace("Z", "+00:00")).astimezone(timezone.utc)
                if accepted.year < 2015:
                    continue
                ny = accepted.astimezone(NY)
                rows.append({"symbol": symbol, "cik": cik, "form": form, "accession": page["accessionNumber"][i],
                             "filing_date": page["filingDate"][i], "report_date": page["reportDate"][i],
                             "accepted_utc": accepted.isoformat(), "accepted_ny": ny.isoformat(), "session": session(ny)})
        print(f"{symbol}: {sum(r['symbol'] == symbol for r in rows)} earnings filings", flush=True)
    table = pd.DataFrame(rows).drop_duplicates("accession").sort_values(["symbol", "accepted_utc"])
    table.to_csv(OUT / "earnings_8k.csv", index=False)
    (OUT / "manifest.json").write_text(json.dumps({
        "source": "SEC EDGAR data.sec.gov/submissions (+ older pages), forms 8-K and 8-K/A with item 2.02",
        "symbols": len(symbols), "symbols_without_cik": missing, "filings": len(table),
        "first": table.accepted_ny.min(), "last": table.accepted_ny.max(),
        "user_agent": AGENT, "retrieved_at": datetime.now().astimezone().isoformat()}, indent=2))
    print(f"{len(table)} filings; no CIK for {missing}")


if __name__ == "__main__":
    main()
