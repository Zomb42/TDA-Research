"""Prices outside the regular session, and the official auction prices, aligned to the panel (study 36 on).

Built from the files of market_data/download_equity_extended_hours.py (data.EXTENDED) and cached. All prices
are unadjusted. Each array is days x stocks; row t holds:

  ah[k]   after-hours of day t: last trade from the close up to k minutes after it (k = 30, 60, ..., 240;
          16:30 ... 20:00 on a normal day)
  on[k]   the night before day t, Blue Ocean ATS only: last trade from 20:00 the evening before up to k minutes
          after 20:00 (k = 60, 120, ..., 480; 21:00 ... 04:00). Alpaca has this from September 2024; NaN before.
  pm[k]   pre-market of day t: last trade from 4:00 up to k minutes after 4:00 (k = 30, 60, ..., 330; 4:30 ... 9:30)
  official_open   the listing exchange's opening auction price: the largest print with condition O
                  (a print with condition Q if there is none)
  open_seconds    seconds after the open at which that print happened
  open_venue      exchange code of that print (N = NYSE, Q or T = Nasdaq, P = NYSE Arca)
  official_close  the closing auction price (largest print with condition 6, else M): a check on the daily close
  first_trade     the first trade after the open, any size: what the daily bars mostly use as the "open"

NaN where nothing traded in that window up to that time.
"""
import gzip
import json
from datetime import datetime, timedelta

import numpy as np

from . import data, plots

AH = list(range(30, 241, 30))
ON = list(range(60, 481, 60))
PM = list(range(30, 331, 30))


def _minutes(stamp, start):
    """Minutes from `start` (a New York datetime) to a bar's UTC time stamp."""
    t = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return (t - start).total_seconds() / 60


def _last_before(bars, start, checkpoints):
    """For each checkpoint (minutes after `start`), the close of the last 30-minute bar that starts before it."""
    out, i, last = [], 0, np.nan
    times = [(_minutes(b["t"], start), b["c"]) for b in bars]
    times.sort()
    for c in checkpoints:
        while i < len(times) and times[i][0] < c:
            last = times[i][1]
            i += 1
        out.append(last)
    return out


def _largest(rows, condition):
    rows = [r for r in rows if condition in (r.get("c") or [])]
    return max(rows, key=lambda r: r.get("s") or 0) if rows else None


def load(panel, folder=None):
    from zoneinfo import ZoneInfo
    ny = ZoneInfo("America/New_York")
    folder = folder or data.EXTENDED
    raw = folder / "raw"
    counts = {k: len(list((raw / k).glob("*.json.gz"))) for k in ("after_hours", "pre_market", "overnight", "auction_prints")}
    cache = plots.RESULTS / "_cache" / f"extended_{folder.name}_{data.LATEST}_{'_'.join(map(str, counts.values()))}.npz"
    if cache.exists():
        saved = np.load(cache, allow_pickle=False)
        return {k: saved[k] for k in saved.files}
    shape = panel.close_raw.shape
    col = {s: i for i, s in enumerate(panel.symbols)}
    row = {str(d.date()): t for t, d in enumerate(panel.dates)}
    out = {f"ah_{k}": np.full(shape, np.nan) for k in AH}
    out |= {f"on_{k}": np.full(shape, np.nan) for k in ON}
    out |= {f"pm_{k}": np.full(shape, np.nan) for k in PM}
    out |= {k: np.full(shape, np.nan) for k in ("official_open", "open_seconds", "official_close", "first_trade")}
    out["open_venue"] = np.full(shape, "", dtype="<U1")
    at = lambda day, clock: datetime.fromisoformat(f"{day}T{clock}:00").replace(tzinfo=ny)
    windows = {"after_hours": ("ah", AH, lambda d: at(d["date"], d["close"])),
               "pre_market": ("pm", PM, lambda d: at(d["date"], "04:00")),
               "overnight": ("on", ON, lambda d: at(d["date"], "20:00") - timedelta(days=1))}   # the evening before
    for kind, (prefix, checkpoints, start_of) in windows.items():
        names = [f"{prefix}_{k}" for k in checkpoints]
        for path in sorted((raw / kind).glob("*.json.gz")):
            d = json.load(gzip.open(path))
            t = row.get(d["date"])
            if t is None:
                continue
            start = start_of(d)
            for symbol, bars in d["bars"].items():
                i = col.get(symbol)
                if i is None or not bars:
                    continue
                for name, value in zip(names, _last_before(bars, start, checkpoints)):
                    out[name][t, i] = value
    for path in sorted((raw / "auction_prints").glob("*.json.gz")):
        d = json.load(gzip.open(path))
        t = row.get(d["date"])
        if t is None:
            continue
        opened = at(d["date"], d["open"])
        for symbol, v in d["open_prints"].items():
            i = col.get(symbol)
            if i is None:
                continue
            best = _largest(v["prints"], "O") or _largest(v["prints"], "Q")
            if best:
                out["official_open"][t, i] = best["p"]
                out["open_venue"][t, i] = best.get("x") or ""
                out["open_seconds"][t, i] = _minutes(best["t"], opened) * 60
            if v.get("first"):
                out["first_trade"][t, i] = v["first"]["p"]
        for symbol, rows in d["close_prints"].items():
            i = col.get(symbol)
            best = _largest(rows, "6") or _largest(rows, "M")
            if i is not None and best:
                out["official_close"][t, i] = best["p"]
    cache.parent.mkdir(parents=True, exist_ok=True)
    for old in cache.parent.glob(f"extended_{folder.name}_{data.LATEST}_*.npz"):
        old.unlink()                                    # built from a partial download
    np.savez_compressed(cache, **out)
    return out


NIGHT_QUOTES = data.REPO / "market_data/datasets/equity_night_quotes_2017_2026-12-04"
QUOTE_MOMENTS = ("close+30", "close+240", "04:00", "08:00", "open")


def load_night_quotes(panel, folder=NIGHT_QUOTES):
    """Best bid and offer at the night's checkpoints (market_data/download_equity_night_quotes.py), every 5th night.

    Row t is the night that starts on day t: close+30 and close+240 are on day t, 04:00 (Blue Ocean, from
    September 2024), 08:00 and open (just before the opening auction) on the next trading day. For each moment m:
    mid_m (unadjusted midpoint) and spread_m (ask - bid over the midpoint, bps). NaN where no quote or no file."""
    files = sorted((folder / "raw").glob("*.json.gz"))
    cache = plots.RESULTS / "_cache" / f"night_quotes_{folder.name}_{data.LATEST}_{len(files)}.npz"
    if cache.exists():
        saved = np.load(cache)
        return {k: saved[k] for k in saved.files}
    col = {s: i for i, s in enumerate(panel.symbols)}
    row = {str(d.date()): t for t, d in enumerate(panel.dates)}
    out = {f"{kind}_{m}": np.full(panel.close_raw.shape, np.nan) for m in QUOTE_MOMENTS for kind in ("mid", "spread")}
    out["sampled"] = np.zeros(len(panel.dates), bool)
    for path in files:
        d = json.load(gzip.open(path))
        t = row.get(d["date"])
        if t is None:
            continue
        out["sampled"][t] = True
        for m, v in d["moments"].items():
            for symbol, q in v["symbols"].items():
                i = col.get(symbol)
                if i is not None:
                    mid = (q["bp"] + q["ap"]) / 2
                    out[f"mid_{m}"][t, i], out[f"spread_{m}"][t, i] = mid, (q["ap"] - q["bp"]) / mid * 1e4
    cache.parent.mkdir(parents=True, exist_ok=True)
    for old in cache.parent.glob(f"night_quotes_{folder.name}_{data.LATEST}_*.npz"):
        old.unlink()
    np.savez_compressed(cache, **out)
    return out
