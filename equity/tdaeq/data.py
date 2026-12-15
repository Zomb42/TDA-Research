"""Load the daily equity panel.

Everything is aligned to one list of trading dates. Row t of every array is
the same day. Stocks that listed after 2016 have NaN before their first day.
"""
import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
CURRENT = "equity_daily_expanded_2016_2026-11-09"
OLD_VINTAGE = "equity_daily_expanded_2016_2026-10-27"
VIX_FILE = REPO / "market_data/datasets/mean_reversion_context_2026-11-04/vix_daily.csv"
# Data used by late_day.load. Studies 23-33 ran on the extension to November 27, 2026
# (equity_daily_expanded_2016_2026-11-27, equity_intraday_2017_2026-11-27, earnings 2026-11-29);
# studies 34-35 on the extension to December 2; studies 36 on use the extension to Friday December 4,
# the last session before 23/5 trading began (December 6, 2026). Earlier studies keep the November 9 data (CURRENT).
LATEST = "equity_daily_expanded_2016_2026-12-04"
LATEST_INTRADAY = "equity_intraday_2017_2026-12-04"
LATEST_VIX = REPO / "market_data/datasets/vix_cboe_2026-11-29/vix_daily.csv"     # ends Nov 27; VIX is not used from study 26 on
EARNINGS = REPO / "market_data/datasets/equity_earnings_sec_2026-12-07/earnings_8k.csv"
# Outside-regular-hours bars and official auction prints (market_data/download_equity_extended_hours.py), study 36 on.
EXTENDED = REPO / "market_data/datasets/equity_extended_hours_2017_2026-12-04"
LAST_BEFORE_23_5 = pd.Timestamp("2026-12-04")   # last regular session before overnight exchange trading
FIRST_UNSEEN = pd.Timestamp("2026-11-10")   # no study before s23 saw any date from here on

# Which stocks. Unset: the 200-stock panel (the trading book). TDAEQ_UNIVERSE=rest: the rest of the S&P 500 in the same
# October 27, 2026 snapshot (303 stocks, none in the 200; market_data/download_equity_rest.py), a research sample first
# used by study 55. TDAEQ_UNIVERSE=all: the two daily datasets side by side (503 stocks), for describing structure only
# (study 57): it has no intraday data, earnings or auction prints, so anything that trades fails. Every cache name
# carries LATEST, so the universes never share a cache.
ALL = "equity_daily_all_2016_2026-12-04"
ALL_PARTS = ("equity_daily_expanded_2016_2026-12-04", "equity_daily_rest_2016_2026-12-04")
UNIVERSE = os.environ.get("TDAEQ_UNIVERSE", "")
if UNIVERSE == "rest":
    LATEST = "equity_daily_rest_2016_2026-12-04"
    LATEST_INTRADAY = "equity_intraday_rest_2017_2026-12-04"
    EARNINGS = REPO / "market_data/datasets/equity_earnings_sec_rest_2026-12-11/earnings_8k.csv"
    EXTENDED = REPO / "market_data/datasets/equity_extended_hours_rest_2017_2026-12-04"
elif UNIVERSE == "all":
    LATEST = ALL
    LATEST_INTRADAY = EARNINGS = EXTENDED = None
elif UNIVERSE:
    raise ValueError(f"Unknown TDAEQ_UNIVERSE {UNIVERSE!r}; use 'rest', 'all' or leave it unset")

# Explore on dates before SPLIT, confirm once on dates from SPLIT onward.
SPLIT = pd.Timestamp("2024-01-01")
# A stock may be used on day t only if it has this many returns before t.
MIN_HISTORY = 272


@dataclass
class Panel:
    dates: pd.DatetimeIndex
    symbols: list
    returns: np.ndarray      # days x stocks, daily log returns (adjusted close to close)
    market: np.ndarray       # days, SPY daily log return
    market_open: np.ndarray  # days, SPY adjusted open
    market_close: np.ndarray # days, SPY adjusted close
    open_raw: np.ndarray     # days x stocks, unadjusted open
    close_raw: np.ndarray    # days x stocks, unadjusted close
    open_adj: np.ndarray     # days x stocks, split/dividend adjusted open
    close_adj: np.ndarray    # days x stocks, split/dividend adjusted close
    sectors: np.ndarray      # stocks, sector name (snapshot taken Oct 2026)
    vix: np.ndarray          # days, VIX close on that day (NaN if not available)

    def eligible(self, t, history=MIN_HISTORY):
        """Columns of the stocks that have a full `history` days before day t."""
        return np.flatnonzero(np.isfinite(self.returns[t - history:t]).all(axis=0))

    def is_later(self, t):
        return self.dates[t] >= SPLIT


def dataset_folder(vintage):
    for base in (REPO / "market_data/datasets", REPO / "_archive/data"):
        if (base / vintage).exists():
            return base / vintage
    raise FileNotFoundError(vintage)


def corporate_actions(panel):
    """Days x stocks: True on row t if the price adjustment changes by more than 3% between day t's close and
    day t+1: a split, spin-off or special dividend (regular dividends are smaller; a few large ones are caught
    too). The data vendor adjusts some spin-offs wrongly: RTX on April 3, 2020 (Carrier and Otis) shows a fake
    70% overnight loss, MMM (Solventum), WDC (Sandisk), TT and TDG fake moves of 6-12% (study 37). Such events
    are announced weeks ahead, so a desk would know to avoid them."""
    f = panel.close_adj / panel.close_raw
    out = np.zeros(f.shape, bool)
    out[:-1] = np.abs(np.log(f[1:] / f[:-1])) > 0.03
    return out


def load_panel(vintage=CURRENT, vix_file=VIX_FILE, fix_corporate_actions=False):
    """fix_corporate_actions: replace the return of each corporate-action day (see corporate_actions) with SPY's,
    so a badly adjusted spin-off does not distort volatility and correlations for a year (studies 37 on).
    vintage=ALL joins the ALL_PARTS datasets side by side (the 200's columns first)."""
    if vintage == ALL:
        parts = [load_panel(v, vix_file, fix_corporate_actions) for v in ALL_PARTS]
        a, b = parts
        assert a.dates.equals(b.dates) and np.allclose(a.market, b.market, equal_nan=True)
        assert not set(a.symbols) & set(b.symbols)
        join = lambda f: np.hstack([getattr(a, f), getattr(b, f)])
        return Panel(dates=a.dates, symbols=a.symbols + b.symbols, returns=join("returns"), market=a.market,
                     market_open=a.market_open, market_close=a.market_close, open_raw=join("open_raw"),
                     close_raw=join("close_raw"), open_adj=join("open_adj"), close_adj=join("close_adj"),
                     sectors=np.concatenate([a.sectors, b.sectors]), vix=a.vix)
    folder = dataset_folder(vintage)
    universe = pd.read_csv(folder / "universe.csv").query("role == 'equity'").set_index("symbol")
    symbols = universe.index.tolist()
    returns = pd.read_csv(folder / "returns_log.csv", index_col="date", parse_dates=True).iloc[1:]
    dates = returns.index

    prices = {}
    for mode in ("raw", "all"):
        bars = pd.read_csv(folder / f"bars_{mode}.csv", usecols=["symbol", "date", "o", "c"],
                           parse_dates=["date"])
        for field in ("o", "c"):
            table = bars.pivot(index="date", columns="symbol", values=field)
            prices[mode, field] = table.reindex(index=dates, columns=symbols).to_numpy()
            if mode == "all":
                prices["spy", field] = table["SPY"].reindex(dates).to_numpy()

    vix = pd.read_csv(vix_file, index_col="date", parse_dates=True)["close"].reindex(dates)

    panel = Panel(
        dates=dates, symbols=symbols,
        returns=returns[symbols].to_numpy(), market=returns["SPY"].to_numpy(),
        market_open=prices["spy", "o"], market_close=prices["spy", "c"],
        open_raw=prices["raw", "o"], close_raw=prices["raw", "c"],
        open_adj=prices["all", "o"], close_adj=prices["all", "c"],
        sectors=universe["sector_snapshot"].to_numpy(), vix=vix.to_numpy(),
    )
    if fix_corporate_actions:
        event = np.vstack([np.zeros((1, len(symbols)), bool), corporate_actions(panel)[:-1]])   # the day it shows
        panel.returns = np.where(event & np.isfinite(panel.returns), panel.market[:, None], panel.returns)
    return panel


def load_bar_fields(panel, fields=("h", "l", "v", "vw"), symbols=None, vintage=CURRENT):
    """Extra daily fields, split/dividend adjusted, each days x stocks and aligned to the panel.

    h = high, l = low, v = shares traded, vw = volume-weighted average price.
    Pass symbols=["SPY"] to get the same fields for the market (one column).
    """
    bars = pd.read_csv(dataset_folder(vintage) / "bars_all.csv", usecols=["symbol", "date", *fields],
                       parse_dates=["date"])
    return {field: bars.pivot(index="date", columns="symbol", values=field)
            .reindex(index=panel.dates, columns=symbols or panel.symbols).to_numpy() for field in fields}


INTRADAY = "equity_intraday_2017_2026-11-09"


def load_intraday(panel, vintage=INTRADAY):
    """Prices around the close, each days x stocks and aligned to the panel (NaN where missing).

    Times are counted back from that day's close (16:00, or 13:00 on a half day):

      price_30, price_20, price_10   last traded price 30, 20 and 10 minutes before the close
      vwap_30, vwap_20, vwap_10      average traded price from the open up to that time
      last_trade                     last traded price in regular hours, just before the closing auction

    "spy_..." holds the same for SPY (one value per day). Prices are unadjusted,
    so only compare them with other prices from the same day (e.g. panel.close_raw).
    Built from the raw files by market_data/download_equity_intraday.py and cached.

    A stock-day is left missing (NaN) unless every bar up to 10 minutes before
    the close is present: all 30-minute bars from the open to 30 minutes before
    the close, and the two 10-minute bars after that. About 0.2% of stock-days
    fail, mostly on six days when the data provider's feed has holes in the last
    half hour. Filling those from an earlier price would make a stale price look
    like a late-day move. `last_trade` also needs the final 10-minute bar; it can
    be missing on a day the other prices are present. (Requiring that bar for
    every price would use information from after 3:50 pm to choose the stocks.)
    """
    import gzip
    import json
    from zoneinfo import ZoneInfo

    folder = dataset_folder(vintage)
    files = sorted((folder / "raw" / "last_half_hour").glob("*.json.gz"))
    cache = folder / "compiled_v3.npz"                    # v3: completeness checked only up to 10 minutes before the close
    if cache.exists():
        saved = np.load(cache)
        if int(saved["files"]) == len(files):
            return {key: saved[key] for key in saved.files if key != "files"}
    names = ["price_30", "price_20", "price_10", "vwap_30", "vwap_20", "vwap_10", "last_trade"]
    column = {symbol: i for i, symbol in enumerate(panel.symbols)}
    row = {str(day.date()): t for t, day in enumerate(panel.dates)}
    out = {name: np.full(panel.returns.shape, np.nan) for name in names}
    out.update({f"spy_{name}": np.full(len(panel.dates), np.nan) for name in names})
    for path in files:
        day = path.name[:10]
        early_path = folder / "raw" / "half_hours" / path.name
        if day not in row or not early_path.exists():
            continue
        late, early = json.load(gzip.open(path)), json.load(gzip.open(early_path))
        close = pd.Timestamp(f"{day} {late['close']}", tz=ZoneInfo("America/New_York")).tz_convert("UTC")
        open_ = pd.Timestamp(f"{day} {late['open']}", tz=ZoneInfo("America/New_York")).tz_convert("UTC")
        expected = round((close - open_).total_seconds() / 1800) - 1      # 30-minute bars before the last half hour
        for symbol, bars in late["bars"].items():
            before = early["bars"].get(symbol, [])
            if not before or (symbol not in column and symbol != "SPY"):
                continue
            starts = {round((pd.Timestamp(bar["t"]) - close).total_seconds() / 60) for bar in bars}
            if len(before) != expected or not {-30, -20} <= starts:
                continue                                   # incomplete up to 10 minutes before the close: leave missing
            value = sum(bar["v"] * bar["vw"] for bar in before)
            shares = sum(bar["v"] for bar in before)
            price = before[-1]["c"]
            got = {"price_30": price, "vwap_30": value / shares}
            for bar in bars:
                minutes = round((pd.Timestamp(bar["t"]) - close).total_seconds() / 60)
                if minutes >= 0:
                    break                                  # the closing auction and after-hours trades
                value, shares, price = value + bar["v"] * bar["vw"], shares + bar["v"], bar["c"]
                if minutes == -30:
                    got.update(price_20=price, vwap_20=value / shares)
                elif minutes == -20:
                    got.update(price_10=price, vwap_10=value / shares)
            if -10 in starts:
                got["last_trade"] = price
            for name, number in got.items():
                if symbol == "SPY":
                    out[f"spy_{name}"][row[day]] = number
                else:
                    out[name][row[day], column[symbol]] = number
    np.savez_compressed(cache, files=len(files), **out)
    return out
