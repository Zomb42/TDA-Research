"""GET-only quoted and effective spreads at five moments of the day, for the 200-stock panel plus SPY.

For every sampled trading day and each moment (10:00, 10:15, 10:30, close - 15 min, close - 10 min):
  quotes  all national best bid/offer updates in the 6 seconds before the moment
  trades  all trades in the 5 seconds before the moment
Saved per symbol and moment:
  quoted spread    median and last (ask - bid) / midpoint, in bps
  effective spread for round-lot regular trades: |price - midpoint| / midpoint, in bps, where the midpoint
                   is the best bid/offer standing at the trade's time; size-weighted mean (a "half-spread")
  inside share     share of those trades' shares that printed strictly between the bid and the ask
Crossed or zero-width quotes are dropped. Regular trades: conditions only from {@, space, F, E}, size >= 100.

Uses the local paper credentials for Alpaca market data only (feed sip = all US exchanges). No account,
position, order, subscription or payment endpoint is requested, and the credentials are never printed.
Resumable: a day already saved is skipped.

    python market_data/download_equity_spreads.py --probe          # one day, prints counts and timing
    python market_data/download_equity_spreads.py --every 5        # every 5th trading day
"""
import argparse
import csv
import gzip
import json
import os
import statistics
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
DAILY = HERE / "datasets/equity_daily_expanded_2016_2026-12-02"
OUT = HERE / "datasets/equity_spreads_2017_2026-12-02"
NY = ZoneInfo("America/New_York")
HOST = "https://data.alpaca.markets/v2/stocks/"
SPACING = 0.34                                  # about 175 requests a minute, under the 200 limit
REGULAR = {"@", " ", "F", "E"}
_lock, _next = threading.Lock(), [0.0]


def wait_for_slot():
    with _lock:
        now = time.time()
        slot = max(now, _next[0])
        _next[0] = slot + SPACING
    if slot > now:
        time.sleep(slot - now)


def get(headers, kind, params):
    url = HOST + kind + "?" + urllib.parse.urlencode(params)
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


def nanos(stamp):
    """RFC 3339 UTC time stamp -> integer nanoseconds of the day (fraction may have any number of digits)."""
    clock = stamp[11:].rstrip("Z")
    hms, _, frac = clock.partition(".")
    h, m, s = map(int, hms.split(":"))
    return ((h * 60 + m) * 60 + s) * 10 ** 9 + int((frac + "000000000")[:9])


def fetch_all(headers, kind, symbols, start, end):
    params = {"symbols": ",".join(symbols), "start": start.isoformat(), "end": end.isoformat(), "feed": "sip", "limit": 10000}
    out, token, pages = {}, None, 0
    while True:
        page = get(headers, kind, {**params, **({"page_token": token} if token else {})})
        pages += 1
        for symbol, rows in (page.get(kind) or {}).items():
            out.setdefault(symbol, []).extend(rows)
        token = page.get("next_page_token")
        if not token:
            return out, pages


def summarize(quotes, trades):
    q = sorted(((nanos(r["t"]), r.get("bp", 0), r.get("ap", 0)) for r in quotes), key=lambda x: x[0])
    q = [(t, b, a) for t, b, a in q if b > 0 and a > b]
    if not q:
        return None
    spreads = [(a - b) / ((a + b) / 2) * 1e4 for _, b, a in q]
    res = {"quotes": len(q), "median_spread_bps": statistics.median(spreads), "last_spread_bps": spreads[-1]}
    times = [t for t, _, _ in q]
    eff_num = shares = inside = 0.0
    n = 0
    import bisect
    for r in trades:
        size, cond = r.get("s", 0), set(r.get("c") or [" "])
        if size < 100 or not cond <= REGULAR:
            continue
        k = bisect.bisect_right(times, nanos(r["t"])) - 1
        if k < 0:
            continue
        _, bid, ask = q[k]
        mid = (bid + ask) / 2
        eff_num += abs(r["p"] - mid) / mid * 1e4 * size
        shares += size
        inside += size * (bid < r["p"] < ask)
        n += 1
    if shares:
        res.update({"trades": n, "shares": shares, "effective_half_spread_bps": eff_num / shares, "inside_share": inside / shares})
    return res


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--every", type=int, default=5)
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--credentials-file", type=Path, default=HERE / ".alpaca-paper.local.json")
    args = parser.parse_args()
    local = json.loads(args.credentials_file.read_text()) if args.credentials_file.exists() else {}
    key = os.environ.get("APCA_API_KEY_ID") or local.get("APCA_API_KEY_ID")
    secret = os.environ.get("APCA_API_SECRET_KEY") or local.get("APCA_API_SECRET_KEY")
    if not key or not key.startswith("PK") or not secret:
        parser.error("Existing paper credentials required; never printed")
    headers = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret}
    with (DAILY / "universe.csv").open() as stream:
        symbols = sorted({row["symbol"] for row in csv.DictReader(stream)} | {"SPY"})
    calendar = [d for d in json.loads((DAILY / "calendar.json").read_text()) if "2017-01-03" <= d["date"]]
    days = calendar[::args.every]
    if args.probe:
        days = [calendar[-1]]
    (OUT / "days").mkdir(parents=True, exist_ok=True)
    print(f"{len(symbols)} symbols, {len(days)} days", flush=True)
    started, total_pages = time.time(), [0]

    def fetch(day):
        path = OUT / "days" / f"{day['date']}.json.gz"
        if path.exists() and not args.probe:
            return
        close = datetime.fromisoformat(f"{day['date']}T{day['close']}:00").replace(tzinfo=NY)
        moments = {"10:00": close.replace(hour=10, minute=0), "10:15": close.replace(hour=10, minute=15),
                   "10:30": close.replace(hour=10, minute=30), "close-15": close - timedelta(minutes=15),
                   "close-10": close - timedelta(minutes=10)}
        saved = {}
        for label, moment in moments.items():
            quotes, p1 = fetch_all(headers, "quotes", symbols, moment - timedelta(seconds=6), moment - timedelta(microseconds=1))
            trades, p2 = fetch_all(headers, "trades", symbols, moment - timedelta(seconds=5), moment - timedelta(microseconds=1))
            total_pages[0] += p1 + p2
            saved[label] = {"moment": moment.isoformat(), "quote_pages": p1, "trade_pages": p2,
                            "symbols": {s: v for s in quotes if (v := summarize(quotes[s], trades.get(s, [])))}}
        with gzip.open(path.with_suffix(".part"), "wt") as stream:
            json.dump({"date": day["date"], "moments": saved}, stream)
        path.with_suffix(".part").rename(path)

    with ThreadPoolExecutor(6) as pool:
        for k, _ in enumerate(pool.map(fetch, days)):
            if (k + 1) % 25 == 0 or args.probe:
                print(f"{k + 1}/{len(days)} days, {total_pages[0]} requests, {time.time() - started:.0f}s", flush=True)
    if args.probe:
        d = json.load(gzip.open(OUT / "days" / f"{days[0]['date']}.json.gz"))
        for label, m in d["moments"].items():
            v = list(m["symbols"].values())
            eff = [x["effective_half_spread_bps"] for x in v if "effective_half_spread_bps" in x]
            print(label, "pages", m["quote_pages"], m["trade_pages"], "symbols", len(v),
                  "median quoted", round(statistics.median(x["median_spread_bps"] for x in v), 2),
                  "median effective half", round(statistics.median(eff), 2) if eff else None)
        return
    (OUT / "manifest.json").write_text(json.dumps({
        "source": "Alpaca /v2/stocks/quotes and /v2/stocks/trades, feed sip",
        "moments": ["10:00", "10:15", "10:30", "close-15", "close-10"],
        "windows": "quotes: 6 s before each moment; trades: 5 s before",
        "every_nth_trading_day": args.every, "days": len(list((OUT / "days").glob("*.json.gz"))),
        "first_day": days[0]["date"], "last_day": days[-1]["date"], "symbols": len(symbols), "requests": total_pages[0],
        "finished_at": datetime.now().astimezone().isoformat()}, indent=2))
    print("done", flush=True)


if __name__ == "__main__":
    main()
