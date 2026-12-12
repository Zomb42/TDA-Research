"""GET-only prices outside the regular session, and the official auction prints, for the 200-stock panel plus SPY.

Kinds, one file per trading day d under <out>/raw/<kind>/<d>.json.gz:

  after_hours     30-minute bars from d's close to 4 hours after it (16:00-20:00 on a normal day); feed sip
  pre_market      30-minute bars from 4:00 to d's open (9:30); feed sip
  overnight       30-minute bars from Blue Ocean ATS (feed "boats"), 20:00 the calendar day before d to 4:00 on d.
                  Alpaca's Blue Ocean history starts in September 2024, so earlier days are skipped.
  auction_prints  trades carrying an opening condition (O or Q) in the first minute after d's open, and a closing
                  condition (6 or M) in the first minute after d's close. The largest opening print is the listing
                  exchange's opening auction; a symbol whose largest print is not from its listing exchange is searched
                  again from 1 to 10 minutes after the open (NYSE sometimes opens a stock late). Also saves each
                  symbol's first regular trade, which is what the daily bars use as the "open".
                  Saved under open_prints ({symbol: {prints, first}}) and close_prints ({symbol: [prints]}).

Before December 6, 2026 the consolidated feed carried no trades between 20:00 and 4:00; from then on it does
(23/5 trading). Prices are unadjusted; they are only compared within one night.

Uses the local paper credentials for Alpaca market data only. No account, position, order, subscription or
payment endpoint is requested, and the credentials are never printed. Resumable: a saved day is skipped.

    python market_data/download_equity_extended_hours.py --probe
    python market_data/download_equity_extended_hours.py --kinds after_hours,pre_market,overnight
    python market_data/download_equity_extended_hours.py --kinds auction_prints --every 5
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
OUT = HERE / "datasets/equity_extended_hours_2017_2026-12-04"
NY = ZoneInfo("America/New_York")
HOST = "https://data.alpaca.markets/v2/stocks/"
SPACING = 0.34                                   # about 175 requests a minute, under the 200 limit
BOATS_FROM = "2024-09-01"
LISTING = {"NYSE": {"N"}, "NASDAQ": {"Q", "T"}, "ARCA": {"P"}, "BATS": {"Z"}, "AMEX": {"A"}}
_lock, _next = threading.Lock(), [0.0]
requests = [0]


def wait_for_slot():
    with _lock:
        now = time.time()
        slot = max(now, _next[0])
        _next[0] = slot + SPACING
        requests[0] += 1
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


def fetch_all(headers, kind, params):
    out, token = {}, None
    while True:
        page = get(headers, kind, {**params, **({"page_token": token} if token else {})})
        for symbol, rows in (page.get(kind) or {}).items():
            out.setdefault(symbol, []).extend(rows)
        token = page.get("next_page_token")
        if not token:
            return out


def bars(headers, symbols, start, end, feed):
    return fetch_all(headers, "bars", {"symbols": ",".join(symbols), "timeframe": "30Min", "start": start.isoformat(),
                                       "end": (end - timedelta(microseconds=1)).isoformat(), "feed": feed,
                                       "adjustment": "raw", "limit": 10000, "sort": "asc"})


def prints(headers, symbols, start, seconds, wanted):
    """Trades in [start, start + seconds) whose conditions include one of `wanted`, plus each symbol's first trade."""
    raw = fetch_all(headers, "trades", {"symbols": ",".join(symbols), "start": start.isoformat(),
                                        "end": (start + timedelta(seconds=seconds, microseconds=-1)).isoformat(),
                                        "feed": "sip", "limit": 10000})
    keep = lambda r: {"t": r["t"], "x": r.get("x"), "p": r["p"], "s": r.get("s"), "c": r.get("c")}
    return {s: {"prints": [keep(r) for r in rows if set(r.get("c") or []) & wanted],
                "first": keep(rows[0]) if rows else None} for s, rows in raw.items()}


def largest(rows):
    return max(rows, key=lambda r: r["s"] or 0) if rows else None


def fetch(headers, symbols, listing, day, kind, out):
    path = out / "raw" / kind / f"{day['date']}.json.gz"
    if path.exists():
        return 0
    at = lambda d, clock: datetime.fromisoformat(f"{d}T{clock}:00").replace(tzinfo=NY)
    open_, close = at(day["date"], day["open"]), at(day["date"], day["close"])
    if kind == "after_hours":
        data = {"bars": bars(headers, symbols, close, close + timedelta(hours=4), "sip")}
    elif kind == "pre_market":
        data = {"bars": bars(headers, symbols, at(day["date"], "04:00"), open_, "sip")}
    elif kind == "overnight":
        if day["date"] < BOATS_FROM:
            return 0
        evening = (datetime.fromisoformat(day["date"]) - timedelta(days=1)).date().isoformat()
        data = {"bars": bars(headers, symbols, at(evening, "20:00"), at(day["date"], "04:00"), "boats")}
    else:
        def auction(at_time, wanted, key):
            """Prints in the first minute; symbols whose largest `key` print is not from the listing exchange are
            searched again from 1 to 10 minutes after."""
            first = prints(headers, symbols, at_time, 60, wanted)
            late = [s for s in symbols if (b := largest([r for r in first.get(s, {}).get("prints", []) if key in (r["c"] or [])]))
                    is None or b["x"] not in LISTING.get(listing.get(s), set())]
            later = prints(headers, late, at_time + timedelta(seconds=60), 540, wanted) if late else {}
            return {s: {"prints": first.get(s, {}).get("prints", []) + later.get(s, {}).get("prints", []),
                        "first": first.get(s, {}).get("first")} for s in symbols}, late
        opening, late_open = auction(open_, {"O", "Q"}, "O")
        closing, late_close = auction(close, {"6", "M"}, "6")
        data = {"open_prints": opening, "close_prints": {s: v["prints"] for s, v in closing.items()},
                "searched_late": {"open": late_open, "close": late_close}}     # "open"/"close" keep the session times
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path.with_suffix(".part"), "wt") as stream:
        json.dump({"date": day["date"], "open": day["open"], "close": day["close"], **data}, stream)
    path.with_suffix(".part").rename(path)
    return 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="2017-01-03")
    parser.add_argument("--end", default="2026-12-04")
    parser.add_argument("--kinds", default="after_hours,pre_market,overnight")
    parser.add_argument("--every", type=int, default=1)
    parser.add_argument("--probe", action="store_true", help="one early and one recent day, every kind")
    parser.add_argument("--daily", type=Path, default=DAILY)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--credentials-file", type=Path, default=HERE / ".alpaca-paper.local.json")
    args = parser.parse_args()
    local = json.loads(args.credentials_file.read_text()) if args.credentials_file.exists() else {}
    key = os.environ.get("APCA_API_KEY_ID") or local.get("APCA_API_KEY_ID")
    secret = os.environ.get("APCA_API_SECRET_KEY") or local.get("APCA_API_SECRET_KEY")
    if not key or not key.startswith("PK") or not secret:
        parser.error("Existing paper credentials required; never printed")
    headers = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret}
    daily, out = args.daily.resolve(), args.out.resolve()
    with (daily / "universe.csv").open() as stream:
        symbols = sorted({row["symbol"] for row in csv.DictReader(stream)} | {"SPY"})
    assets = json.load(gzip.open(daily / "alpaca_active_assets.json.gz"))
    listing = {a["symbol"]: a.get("exchange") for a in assets if a.get("symbol") in symbols}
    days = [d for d in json.loads((daily / "calendar.json").read_text()) if args.start <= d["date"] <= args.end][::args.every]
    kinds = args.kinds.split(",")
    if args.probe:
        days, kinds, out = [days[0], days[-1]], ["after_hours", "pre_market", "overnight", "auction_prints"], out.parent / (out.name + "_probe")
    days = [day for offset in range(5) for day in days[offset::5]]      # a partial download is an even sample
    jobs = [(day, kind) for day in days for kind in kinds]
    print(f"{len(symbols)} symbols, {len(days)} days, {len(jobs)} files", flush=True)
    started, done = time.time(), 0
    with ThreadPoolExecutor(6) as pool:
        for _ in pool.map(lambda job: fetch(headers, symbols, listing, *job, out), jobs):
            done += 1
            if done % 250 == 0 or done == len(jobs):
                print(f"{done}/{len(jobs)} files, {requests[0]} requests, {time.time() - started:.0f}s", flush=True)
    if args.probe:
        return
    manifest = out / "manifest.json"
    info = json.loads(manifest.read_text()) if manifest.exists() else {}
    info.update({"source": "Alpaca /v2/stocks/bars (30Min, raw) and /v2/stocks/trades; feed sip, overnight feed boats",
                 "symbols": len(symbols), "daily_dataset": daily.name,
                 "files": {k: len(list((out / "raw" / k).glob("*.json.gz"))) for k in
                           ("after_hours", "pre_market", "overnight", "auction_prints")},
                 f"run_{'_'.join(kinds)}": {"first_day": min(d["date"] for d in days), "last_day": max(d["date"] for d in days),
                                            "every_nth_trading_day": args.every, "requests": requests[0],
                                            "finished_at": datetime.now().astimezone().isoformat()}})
    manifest.write_text(json.dumps(info, indent=2))
    print("done", flush=True)


if __name__ == "__main__":
    main()
