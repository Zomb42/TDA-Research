"""GET-only national best bid and offer at the night's checkpoints, for the 200-stock panel plus SPY.

For every 5th trading day d from January 3, 2017 (the days of the spreads dataset) and the next trading day d1:

  close+30   d, 30 minutes after the close (4:30 pm on a normal day)
  close+240  d, 4 hours after the close (8:00 pm; the end of after-hours trading)
  04:00      d1, 4:00 am, Blue Ocean ATS quotes (feed boats), nights from September 2024 only
  08:00      d1, 8:00 am
  open       d1, just before the opening auction (9:30)

Saved per symbol and moment: the last valid quote before the moment (time, bid, ask, sizes, venues) and the
number of valid quotes seen. Window: the 10 seconds before the moment (2 seconds before the open, where quotes
are dense); symbols with no valid quote there are searched again over the 5 minutes before. Crossed or
zero-width quotes are dropped. Midpoints at these moments let study 36 measure the night's pieces without the
noise of which side of a wide spread the last trade happened to hit.

Before December 6, 2026 the consolidated feed carried no quotes between 8 pm and 4 am.
Uses the local paper credentials for Alpaca market data only; no account, position, order, subscription or
payment endpoint is requested, and the credentials are never printed. Resumable: a saved night is skipped.

    python market_data/download_equity_night_quotes.py --probe
    python market_data/download_equity_night_quotes.py --spacing 3     # slow, alongside another download
"""
import argparse
import csv
import gzip
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
DAILY = HERE / "datasets/equity_daily_expanded_2016_2026-12-04"
OUT = HERE / "datasets/equity_night_quotes_2017_2026-12-04"
NY = ZoneInfo("America/New_York")
HOST = "https://data.alpaca.markets/v2/stocks/quotes"
BOATS_FROM = "2024-09-01"
_lock, _next, spacing = threading.Lock(), [0.0], [0.34]
requests = [0]


def wait_for_slot():
    with _lock:
        now = time.time()
        slot = max(now, _next[0])
        _next[0] = slot + spacing[0]
        requests[0] += 1
    if slot > now:
        time.sleep(slot - now)


def get(headers, params):
    url = HOST + "?" + urllib.parse.urlencode(params)
    for attempt in range(7):
        wait_for_slot()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers, method="GET"), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as exc:
            print(f"  retry: HTTP {exc.code} (attempt {attempt + 1})", flush=True)
            if exc.code in (429, 500, 502, 503, 504) and attempt < 6:
                time.sleep(min(2 ** attempt, 30))
                continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
            print(f"  retry: {type(exc).__name__} (attempt {attempt + 1})", flush=True)
            if attempt < 6:
                time.sleep(min(2 ** attempt, 30))
                continue
            raise


def last_quotes(headers, symbols, moment, seconds, feed):
    """{symbol: (last valid quote, valid quotes seen)} over [moment - seconds, moment)."""
    params = {"symbols": ",".join(symbols), "start": (moment - timedelta(seconds=seconds)).isoformat(),
              "end": (moment - timedelta(microseconds=1)).isoformat(), "feed": feed, "limit": 10000}
    out, token = {}, None
    while True:
        page = get(headers, {**params, **({"page_token": token} if token else {})})
        for symbol, rows in (page.get("quotes") or {}).items():
            valid = [r for r in rows if (r.get("bp") or 0) > 0 and (r.get("ap") or 0) > r["bp"]]
            if valid:                                    # rows come in time order, pages too
                out[symbol] = (valid[-1], out.get(symbol, (None, 0))[1] + len(valid))
        token = page.get("next_page_token")
        if not token:
            return out


def fetch(headers, symbols, day, nxt, out):
    path = out / "raw" / f"{day['date']}.json.gz"
    if path.exists():
        return 0
    at = lambda d, clock: datetime.fromisoformat(f"{d}T{clock}:00").replace(tzinfo=NY)
    close = at(day["date"], day["close"])
    moments = {"close+30": (close + timedelta(minutes=30), 10, "sip"), "close+240": (close + timedelta(hours=4), 10, "sip"),
               "08:00": (at(nxt["date"], "08:00"), 10, "sip"), "open": (at(nxt["date"], nxt["open"]), 2, "sip")}
    if day["date"] >= BOATS_FROM:
        moments["04:00"] = (at(nxt["date"], "04:00"), 10, "boats")
    saved = {}
    for label, (moment, seconds, feed) in moments.items():
        got = last_quotes(headers, symbols, moment, seconds, feed)
        missing = [s for s in symbols if s not in got]
        if missing:
            got |= last_quotes(headers, missing, moment, 300, feed)
        keep = lambda r: {k: r.get(k) for k in ("t", "bp", "ap", "bs", "as", "bx", "ax")}
        saved[label] = {"at": moment.isoformat(), "feed": feed, "searched_5_minutes": missing,
                        "symbols": {s: {**keep(q), "n": n} for s, (q, n) in got.items()}}
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path.with_suffix(".part"), "wt") as stream:
        json.dump({"date": day["date"], "next": nxt["date"], "moments": saved}, stream)
    path.with_suffix(".part").rename(path)
    return 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--every", type=int, default=5)
    parser.add_argument("--end", default="2026-12-03")           # the last night before 23/5 trading: Dec 3 -> Dec 4
    parser.add_argument("--spacing", type=float, default=0.34, help="seconds between requests (0.34 = 175 a minute)")
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--daily", type=Path, default=DAILY)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--credentials-file", type=Path, default=HERE / ".alpaca-paper.local.json")
    args = parser.parse_args()
    spacing[0] = args.spacing
    local = json.loads(args.credentials_file.read_text()) if args.credentials_file.exists() else {}
    key = os.environ.get("APCA_API_KEY_ID") or local.get("APCA_API_KEY_ID")
    secret = os.environ.get("APCA_API_SECRET_KEY") or local.get("APCA_API_SECRET_KEY")
    if not key or not key.startswith("PK") or not secret:
        parser.error("Existing paper credentials required; never printed")
    headers = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret}
    daily, out = args.daily.resolve(), args.out.resolve()
    with (daily / "universe.csv").open() as stream:
        symbols = sorted({row["symbol"] for row in csv.DictReader(stream)} | {"SPY"})
    calendar = [d for d in json.loads((daily / "calendar.json").read_text()) if d["date"] >= "2017-01-03"]
    nights = [(calendar[i], calendar[i + 1]) for i in range(0, len(calendar) - 1, args.every) if calendar[i]["date"] <= args.end]
    if args.probe:
        nights, out = [nights[0], nights[-1]], out.parent / (out.name + "_probe")
    nights = [n for offset in range(5) for n in nights[offset::5]]       # a partial download is an even sample
    print(f"{len(symbols)} symbols, {len(nights)} nights", flush=True)
    started, done = time.time(), 0
    with ThreadPoolExecutor(3) as pool:
        for _ in pool.map(lambda n: fetch(headers, symbols, *n, out), nights):
            done += 1
            if done % 25 == 0 or done == len(nights):
                print(f"{done}/{len(nights)} nights, {requests[0]} requests, {time.time() - started:.0f}s", flush=True)
    if args.probe:
        for path in sorted((out / "raw").glob("*.json.gz")):
            d = json.load(gzip.open(path))
            for label, m in d["moments"].items():
                spreads = sorted((q["ap"] - q["bp"]) / ((q["ap"] + q["bp"]) / 2) * 1e4 for q in m["symbols"].values())
                print(d["date"], label, "symbols", len(m["symbols"]), "searched 5 min", len(m["searched_5_minutes"]),
                      "median spread bps", round(spreads[len(spreads) // 2], 1) if spreads else None)
        print(requests[0], "requests")
        return
    (out / "manifest.json").write_text(json.dumps({
        "source": "Alpaca /v2/stocks/quotes, feed sip (04:00: feed boats)", "symbols": len(symbols),
        "daily_dataset": daily.name, "every_nth_trading_day": args.every,
        "nights": len(list((out / "raw").glob("*.json.gz"))), "first_night": min(n[0]["date"] for n in nights),
        "last_night": max(n[0]["date"] for n in nights), "requests": requests[0],
        "finished_at": datetime.now().astimezone().isoformat()}, indent=2))
    print("done", flush=True)


if __name__ == "__main__":
    main()
