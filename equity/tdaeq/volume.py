"""Shares traded and intraday volatility up to 10 minutes before the close (study 48).

Built from the same raw bars as data.load_intraday, with the same completeness rule: a stock-day is
missing unless every 30-minute bar from the open to 30 minutes before the close and the two 10-minute
bars after it are present. Only bars that end by 10 minutes before the close (3:50 pm on a full day)
are used, so every value is known when the book is built.

  shares      shares traded from the open to 3:50
  late        shares traded from 3:00 to 3:50 (the last 30-minute bar plus the 3:30 and 3:40 bars)
  trades      number of trades from the open to 3:50
  dollars     dollars traded from the open to 3:50
  rv          sum of squared log returns between bar closes, open to 3:50 (the first bar from its open):
              12 thirty-minute returns plus two ten-minute ones on a full day
  shares_340, late_340   the same as shares and late, but up to 3:40 (for the 3:40 signal; study 51)

Only trades: the bars are Alpaca's SIP bars (all US exchanges and off-exchange prints), which carry prices,
shares, trade counts and average prices. There is no order-book depth in this data.
"""
import gzip
import json
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from . import data, plots

NAMES = ("shares", "late", "trades", "dollars", "rv", "shares_340", "late_340")


def load(panel, vintage=data.LATEST_INTRADAY):
    folder = data.dataset_folder(vintage)
    files = sorted((folder / "raw" / "last_half_hour").glob("*.json.gz"))
    cache = plots.RESULTS / "_cache" / f"volume2_{vintage}_{len(files)}.npz"
    if cache.exists():
        saved = np.load(cache)
        return {k: saved[k] for k in saved.files}
    column = {s: i for i, s in enumerate(panel.symbols)}
    row = {str(d.date()): t for t, d in enumerate(panel.dates)}
    out = {k: np.full(panel.returns.shape, np.nan) for k in NAMES}
    ny = ZoneInfo("America/New_York")
    for path in files:
        day = path.name[:10]
        early_path = folder / "raw" / "half_hours" / path.name
        if day not in row or not early_path.exists():
            continue
        late, early = json.load(gzip.open(path)), json.load(gzip.open(early_path))
        close = pd.Timestamp(f"{day} {late['close']}", tz=ny).tz_convert("UTC")
        open_ = pd.Timestamp(f"{day} {late['open']}", tz=ny).tz_convert("UTC")
        expected = round((close - open_).total_seconds() / 1800) - 1
        for symbol, bars in late["bars"].items():
            i = column.get(symbol)
            before = early["bars"].get(symbol, [])
            if i is None or not before:
                continue
            starts = {round((pd.Timestamp(b["t"]) - close).total_seconds() / 60): b for b in bars}
            if len(before) != expected or not {-30, -20} <= set(starts):
                continue
            used = before + [starts[-30], starts[-20]]
            closes = np.array([b["c"] for b in used], float)
            rets = np.concatenate([[np.log(used[0]["c"] / used[0]["o"])], np.diff(np.log(closes))])
            t = row[day]
            out["shares"][t, i] = sum(b["v"] for b in used)
            out["late"][t, i] = before[-1]["v"] + starts[-30]["v"] + starts[-20]["v"]
            out["trades"][t, i] = sum(b["n"] for b in used)
            out["dollars"][t, i] = sum(b["v"] * b["vw"] for b in used)
            out["rv"][t, i] = float((rets ** 2).sum())
            out["shares_340"][t, i] = sum(b["v"] for b in before) + starts[-30]["v"]
            out["late_340"][t, i] = before[-1]["v"] + starts[-30]["v"]
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, **out)
    return out


def abnormal(x, window=20, minimum=15):
    """log(x on day t) minus the median of log(x) over the previous `window` days (at least `minimum` present)."""
    lx = pd.DataFrame(np.log(np.where(x > 0, x, np.nan)))
    norm = lx.rolling(window, min_periods=minimum).median().shift(1)
    return (lx - norm).to_numpy()


def opening(panel, vintage=data.LATEST_INTRADAY):
    """Days x stocks: shares traded in the first 30-minute bar (9:30-10:00, opening auction included), known at
    10:00 when the day arm reads its signal (study 49). NaN where the bar is missing."""
    folder = data.dataset_folder(vintage)
    files = sorted((folder / "raw" / "half_hours").glob("*.json.gz"))
    cache = plots.RESULTS / "_cache" / f"opening_volume_{vintage}_{len(files)}.npy"
    if cache.exists():
        return np.load(cache)
    column = {s: i for i, s in enumerate(panel.symbols)}
    row = {str(d.date()): t for t, d in enumerate(panel.dates)}
    out = np.full(panel.returns.shape, np.nan)
    ny = ZoneInfo("America/New_York")
    for path in files:
        day = path.name[:10]
        if day not in row:
            continue
        d = json.load(gzip.open(path))
        first = pd.Timestamp(f"{day} {d['open']}", tz=ny).tz_convert("UTC")
        for symbol, bars in d["bars"].items():
            i = column.get(symbol)
            for b in bars if i is not None else ():
                if pd.Timestamp(b["t"]) == first:
                    out[row[day], i] = b["v"]
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.save(cache, out)
    return out
