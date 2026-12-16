"""GET-only night data for the nights after overnight exchange trading began (December 6, 2026).

For each night that starts on trading day d (December 4 to December 14) and ends at the open of the next
trading day d1, saves two files:

  data/equity_extended_hours_2017_2026-12-15/raw/night_sip/<d1>.json.gz
      30-minute bars on the consolidated feed (feed sip) from 20:00 the calendar day before d1 to 04:00 on d1,
      in the same format as the "overnight" (Blue Ocean) files, so tdaeq.extended's reader works on them.
      Before December 6 this feed carried nothing in these hours.
  data/night_quotes_2017_2026-12-15/raw/<d>.json.gz
      the national best bid and offer at the night's checkpoints, in the same format as
      market_data/download_equity_night_quotes.py, with three more moments:
        close+30, close+240 (8 pm) on d;  00:00, 04:00, 08:00, open on d1   (feed sip)
        04:00_boats                       (Blue Ocean, the only night venue before December 6, for comparison)

Reuses the request functions of market_data/download_equity_night_quotes.py and
download_equity_extended_hours.py (rate limited, retries). Alpaca market data only, read only; the paper
credentials are read in place and never printed. Resumable: a saved file is skipped.

    python after_dec6/get_night_data.py
"""
import gzip
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "market_data"))
import download_equity_extended_hours as ext      # noqa: E402
import download_equity_night_quotes as nq         # noqa: E402

NY = ZoneInfo("America/New_York")
DAILY = HERE / "data/equity_daily_expanded_2016_2026-12-15"
EXT = HERE / "data/equity_extended_hours_2017_2026-12-15"
QUOTES = HERE / "data/night_quotes_2017_2026-12-15"
FIRST, LAST = "2026-12-04", "2026-12-14"          # nights starting on these trading days


def headers():
    local_file = HERE.parent / "market_data/.alpaca-paper.local.json"
    local = json.loads(local_file.read_text()) if local_file.exists() else {}
    key = os.environ.get("APCA_API_KEY_ID") or local.get("APCA_API_KEY_ID")
    secret = os.environ.get("APCA_API_SECRET_KEY") or local.get("APCA_API_SECRET_KEY")
    if not key or not key.startswith("PK") or not secret:
        raise SystemExit("Existing paper credentials required; never printed")
    return {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret}


def save(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path.with_suffix(".part"), "wt") as stream:
        json.dump(payload, stream)
    path.with_suffix(".part").rename(path)


def main():
    h = headers()
    symbols = sorted({line.split(",")[0] for line in (DAILY / "universe.csv").read_text().splitlines()[1:]} | {"SPY"})
    calendar = json.loads((DAILY / "calendar.json").read_text())
    at = lambda d, clock: datetime.fromisoformat(f"{d}T{clock}:00").replace(tzinfo=NY)
    for day, nxt in zip(calendar, calendar[1:]):
        if not FIRST <= day["date"] <= LAST:
            continue
        evening = (datetime.fromisoformat(nxt["date"]) - timedelta(days=1)).date().isoformat()
        bars_path = EXT / "raw/night_sip" / f"{nxt['date']}.json.gz"
        if not bars_path.exists():
            got = ext.bars(h, symbols, at(evening, "20:00"), at(nxt["date"], "04:00"), "sip")
            save(bars_path, {"date": nxt["date"], "open": nxt["open"], "close": nxt["close"], "bars": got})
            print(f"night bars {evening} 20:00 -> {nxt['date']} 04:00: {sum(map(len, got.values()))} bars, {len(got)} symbols", flush=True)
        quotes_path = QUOTES / "raw" / f"{day['date']}.json.gz"
        if quotes_path.exists():
            continue
        close = at(day["date"], day["close"])
        moments = {"close+30": (close + timedelta(minutes=30), 10, "sip"),
                   "close+240": (close + timedelta(hours=4), 10, "sip"),
                   "00:00": (at(nxt["date"], "00:00"), 10, "sip"),
                   "04:00": (at(nxt["date"], "04:00"), 10, "sip"),
                   "04:00_boats": (at(nxt["date"], "04:00"), 10, "boats"),
                   "08:00": (at(nxt["date"], "08:00"), 10, "sip"),
                   "open": (at(nxt["date"], nxt["open"]), 2, "sip")}
        saved = {}
        for label, (moment, seconds, feed) in moments.items():
            got = nq.last_quotes(h, symbols, moment, seconds, feed)
            missing = [s for s in symbols if s not in got]
            if missing:
                got |= nq.last_quotes(h, missing, moment, 300, feed)
            keep = lambda r: {k: r.get(k) for k in ("t", "bp", "ap", "bs", "as", "bx", "ax")}
            saved[label] = {"at": moment.isoformat(), "feed": feed, "searched_5_minutes": missing,
                            "symbols": {s: {**keep(q), "n": n} for s, (q, n) in got.items()}}
            print(f"quotes {day['date']} {label}: {len(got)} symbols", flush=True)
        save(quotes_path, {"date": day["date"], "next": nxt["date"], "moments": saved})
    print("done", flush=True)


if __name__ == "__main__":
    main()
