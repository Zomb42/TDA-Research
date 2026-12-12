"""s36. The day and the night, piece by piece, on all data before 23/5 trading.

Data: daily and intraday bars to Friday December 4, 2026 (data.LATEST, data.LATEST_INTRADAY), the last session
before overnight exchange trading began (December 6); prices outside the regular session and the official
auction prints (data.EXTENDED, read by tdaeq.extended). Results on 2017 - November 9, 2026 ("seen", as every study);
November 10 - December 3 reported on its own ("unseen"). The night of December 4 is not used.

Why: the daily bars' "open" is the first trade at 9:30, often a small trade away from the listing exchange, not
the opening auction the night book sells in. And no study has looked at when, between 3:50 pm and the next
open, the night book earns its money, or when during the day the day arm earns its own.

Design fixed before results:

  Part 0, data checks. The official open (the largest opening-auction print) against the daily bar's open:
      share found, share at the same price, mean and 90th-percentile gap, share from the listing exchange, share
      printed more than a minute after the open; by year and by listing exchange. The official close against
      the daily close. Share of stock-days with any trade after hours (to 8 pm), before 8 am, before 9:30, and
      on Blue Ocean (8 pm - 4 am, from September 2024).
  Part 1, the night books sold at the official open. Same holdings as studies 26, 33 and 35; only the exit
      price changes (the daily open where no auction print was found). Fast (3:50), ten-minute (3:40-3:50
      average), closing auction (3:50 signal). Paired Sharpe tests, 60-day blocks:
        A (Bonferroni 3): official minus daily open, TDA + PCA, each timing.
        B (Bonferroni 3): TDA + PCA minus PCA only, at the official open, each timing.
      Hedge ladder at the fast timing, both opens. Net results as in study 35: fast and ten-minute at the
      effective and quoted half-spread, the closing-auction book with the SEC fee only.
  Part 2, where the night book earns. Each stock's move from entry to the official open, split at checkpoints:
        3:50 -> close | close -> 8 pm | 8 pm -> 8 am | 8 am -> last trade before 9:30 | -> official open
      Each piece is a price difference divided by the entry price, so the pieces add up exactly to the trade.
      A checkpoint with no trade keeps the previous price (the move is counted where trading resumes).
      Book result per piece: mean, share of the total, Sharpe with 95% interval, by period. From September 2024
      8 pm -> 8 am is also split at 4 am (8 pm - 4 am is Blue Ocean). Fast book and closing-auction book.
      Added after the smoke test on part of the data: after hours also split at 4:30 pm, to see whether its gain
      sits in the first half hour after the close, where trades reported late could show earlier prices.
  Part 2b, added after the full bar run had been seen: after-hours last trades gained more than the whole night
      and the next hours gave part of it back, which is what prices hitting one side of a wide spread would do.
      So the same pieces are measured with the midpoint of the national best bid and offer (every 5th night;
      market_data/download_equity_night_quotes.py). A midpoint is used where the quoted spread is at most
      200 bps (wider quotes are stubs); otherwise the checkpoint keeps the previous price. Also: the half-spread
      at each checkpoint, weighted by the closing-auction book's positions, and what leaving the book at that
      checkpoint instead of the opening auction would have earned at the midpoint and after crossing the spread.
  Part 3, the day arm (study 35's version). (a) Its path through the day: entry at the 10:00-10:30 average,
      then each half hour to 3:30, then 3:50, as in part 2. (b) Its signal (yesterday's close -> 10:00) split
      into after hours (-> 8 pm), overnight and pre-market (-> last trade before 9:30), opening auction
      (-> official open), first half hour (-> 10:00); the day arm rebuilt on each piece alone, TDA + PCA and
      PCA only. Stocks with no trade in a window have a move of exactly 0, so ties are ranked together.
      Descriptive, with 95% intervals; no tests.
  Part 4, after 23/5 trading began: a later appendix, once there are enough nights.

    conda run -n tda python equity/studies/s36_day_night_pieces.py
"""
import dataclasses
import gzip
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from tdaeq import data, evaluate, extended, late_day, plots, signals
from s26_recommended import bar_prices
from s28_plain_blend import nearest_weight
from s33_day_night import diff_test
from s34_day_arm_checks import morning_bars
from s35_day_night_costs import SEC_BPS, per_day, spread_tables

STUDY = "s36_day_night_pieces"
LISTING = {"NYSE": {"N"}, "NASDAQ": {"Q", "T"}, "ARCA": {"P"}, "BATS": {"Z"}, "AMEX": {"A"}}
NIGHT = ["3:50 -> close", "close -> 8 pm", "8 pm -> 8 am", "8 am -> 9:30", "opening auction"]
MAX_SPREAD_BPS = 200
COLOURS = {"2017-19": plots.BLUE, "2020-22": plots.ORANGE, "2023 - Nov 9, 2026": plots.AQUA}


def half_hour_closes(panel):
    """Days x stocks x 12: close of the k-th half-hour bar of the day (10:00, 10:30, ..., 3:30). Cached."""
    cache = plots.RESULTS / "_cache" / f"half_hour_closes_{data.LATEST}.npy"
    if cache.exists():
        return np.load(cache)
    col = {s: i for i, s in enumerate(panel.symbols)}
    row = {str(d.date()): t for t, d in enumerate(panel.dates)}
    out = np.full((*panel.returns.shape, 12), np.nan)
    for path in sorted((data.dataset_folder(data.LATEST_INTRADAY) / "raw" / "half_hours").glob("*.json.gz")):
        day = path.name[:10]
        if day not in row:
            continue
        d = json.load(gzip.open(path))
        first = pd.Timestamp(f"{day} {d['open']}", tz="America/New_York").tz_convert("UTC").to_pydatetime()
        for symbol, bars in d["bars"].items():
            i = col.get(symbol)
            if i is None:
                continue
            for b in bars:
                k = round((datetime.fromisoformat(b["t"].replace("Z", "+00:00")) - first).total_seconds() / 1800)
                if 0 <= k < 12:
                    out[row[day], i, k] = b["c"]
    np.save(cache, out)
    return out


def carry(prices):
    """Fill each missing checkpoint with the price before it (list of days x stocks arrays, in time order)."""
    out = [prices[0]]
    for x in prices[1:]:
        out.append(np.where(np.isfinite(x), x, out[-1]))
    return out


def stat(x, mask):
    v = np.asarray(x, float)[np.asarray(mask)]
    if len(v) < 20 or v.std() == 0:
        return {"bps_per_day": float(v.mean() * 1e4) if len(v) else np.nan, "sharpe": np.nan, "low": np.nan, "high": np.nan}
    sh, lo, hi = evaluate.sharpe_ci(v)
    return {"bps_per_day": float(v.mean() * 1e4), "sharpe": sh, "low": lo, "high": hi}


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, dates, days = ctx.panel, ctx.dates, ctx.days
    ext = extended.load(p)
    out = plots.folder(STUDY)
    n = p.returns.shape[1]
    lag = lambda a: np.vstack([np.full((1, n), np.nan), a[:-1]])
    lead = lambda a: np.vstack([a[1:], np.full((1, n), np.nan)])
    seen = np.asarray(dates < data.FIRST_UNSEEN)
    early = np.asarray(dates < data.SPLIT)
    periods = {"2017-19": dates.year <= 2019, "2020-22": (dates.year >= 2020) & (dates.year <= 2022),
               "2023 - Nov 9, 2026": (dates.year >= 2023) & seen, "unseen (Nov 10 - Dec 3)": ~seen}
    periods = {k: np.asarray(v) for k, v in periods.items()}
    report = {"data": {}, "night_books": {}, "tests": {}, "net": {}, "night_pieces": {}, "day_path": {}, "day_signal_pieces": {}}

    # ---------------- Part 0: data checks ----------------
    f = p.close_adj / p.close_raw                                  # adjustment factor of each day's prices
    off = ext["official_open"]
    live = np.isfinite(p.close_raw) & np.isfinite(p.open_raw)
    have_file = np.isfinite(off).any(axis=1) | np.isfinite(ext["official_close"]).any(axis=1)
    assets = json.load(gzip.open(data.dataset_folder(data.LATEST) / "alpaca_active_assets.json.gz"))
    exchange = {a["symbol"]: a.get("exchange") for a in assets}
    exch = np.array([exchange.get(s, "?") for s in p.symbols])
    from_listing = np.array([[v in LISTING.get(e, set()) for v, e in zip(row, exch)] for row in ext["open_venue"]])
    gap = np.abs(np.log(off / p.open_raw)) * 1e4
    year = np.repeat(p.dates.year.to_numpy()[:, None], n, axis=1)

    def open_check(mask):
        m = mask & live & have_file[:, None]
        found = m & np.isfinite(off)
        return {"stock_days": int(m.sum()), "found_pct": 100 * found.sum() / max(m.sum(), 1),
                "same_price_pct": 100 * (np.abs(off - p.open_raw) < 0.005)[found].mean(),
                "mean_gap_bps": float(gap[found].mean()), "p90_gap_bps": float(np.quantile(gap[found], 0.9)) if found.any() else np.nan,
                "from_listing_exchange_pct": 100 * from_listing[found].mean(),
                "after_first_minute_pct": 100 * (ext["open_seconds"][found] > 60).mean()}
    report["data"]["open_by_year"] = {int(y): open_check(year == y) for y in np.unique(p.dates.year)}
    report["data"]["open_by_exchange"] = {e: open_check(np.broadcast_to(exch == e, live.shape)) for e in np.unique(exch)}
    report["data"]["open_all"] = open_check(np.ones_like(live))
    close_found = live & have_file[:, None] & np.isfinite(ext["official_close"])
    report["data"]["close"] = {"found_pct": 100 * close_found.sum() / (live & have_file[:, None]).sum(),
                               "same_price_pct": 100 * (np.abs(ext["official_close"] - p.close_raw) < 0.005)[close_found].mean()}
    report["data"]["days_with_auction_file"] = int(have_file.sum())
    worst = np.argwhere(np.where(live, gap, 0) > 300)
    report["data"]["open_gaps_over_3pct"] = [(str(p.dates[t].date()), p.symbols[i], float(p.open_raw[t, i]), float(off[t, i]),
                                              ext["open_venue"][t, i]) for t, i in worst[:40]]
    report["data"]["open_gaps_over_3pct_count"] = int(len(worst))
    report["data"]["adjustment_open_vs_close_max"] = float(np.nanmax(np.abs(p.open_adj / p.open_raw / f - 1)))
    cover = {"after hours (to 8 pm)": ext["ah_240"], "pre-market to 8 am": ext["pm_240"],
             "pre-market to 9:30": ext["pm_330"], "Blue Ocean 8 pm - 4 am": ext["on_480"]}
    report["data"]["traded_pct_by_year"] = {
        int(y): {k: 100 * float(np.isfinite(v)[(year == y) & live & np.isfinite(v).any(axis=1)[:, None]].mean())
                 if np.isfinite(v)[p.dates.year == y].any() else None for k, v in cover.items()}
        for y in np.unique(p.dates.year)}
    on_rows = np.isfinite(ext["on_480"]).mean(axis=1) > 0.5
    report["data"]["blue_ocean_first_day"] = str(p.dates[on_rows][0].date()) if on_rows.any() else None

    # ---------------- Part 1: night books at the official open ----------------
    open_off = np.where(np.isfinite(off), off * f, p.open_adj)           # adjusted; daily open where missing
    nxt = {"daily open": lead(p.open_adj) / p.close_adj - 1, "official open": lead(open_off) / p.close_adj - 1}
    nxt = {k: np.where(data.corporate_actions(p), np.nan, v) for k, v in nxt.items()}   # no split/spin-off nights (s37)
    tonight, _, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)
    avg_340, _ = bar_prices(ctx)
    s340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    at_close = dataclasses.replace(ctx, outcome=nxt["daily open"])
    sector = np.where(ctx.group == signals.NOT_USED, signals.NOT_USED, pd.factorize(p.sectors)[0][None, :])
    h = lambda c, kind, **kw: late_day.holdings(c, kind, exclude=tonight, **kw)
    blend = late_day.blend
    fast_t, fast_p = h(ctx, "TDA", weight=near), h(ctx, "PCA", k=15)
    ten_t, ten_p = h(ctx, "TDA", signal=s340, weight=near), h(ctx, "PCA", k=15, signal=s340)
    auc_t, auc_p = h(at_close, "TDA", weight=near), h(at_close, "PCA", k=15)
    books = {
        "fast": ({"TDA + PCA": blend(fast_t, fast_p), "PCA only": fast_p, "TDA only": fast_t,
                  "sectors only": h(dataclasses.replace(ctx, group=sector), "TDA", weight=nearest_weight(ctx, sector)),
                  "market only": h(ctx, "PCA", k=0)}, p.close_raw / ctx.intraday["price_10"]),
        "ten-minute": ({"TDA + PCA": blend(ten_t, ten_p), "PCA only": ten_p}, p.close_raw / avg_340),
        "closing auction": ({"TDA + PCA": blend(auc_t, auc_p), "PCA only": auc_p}, np.ones_like(p.close_raw)),
    }
    ret = {}
    for timing, (hold, entry) in books.items():
        for which, x in nxt.items():
            o = entry * (1 + x) - 1
            for hedge, H in hold.items():
                ret[(timing, which, hedge)] = pd.Series(np.nansum(H[days] * o[days], axis=1), index=dates)
    for (timing, which, hedge), r in ret.items():
        row = {"seen": stat(r, seen), "before_2024": evaluate.sharpe(r[seen & early]),
               "from_2024": evaluate.sharpe(r[seen & ~early]), "unseen_bps_per_day": float(r[~seen].mean() * 1e4)}
        report["night_books"][f"{timing} | {which} | {hedge}"] = row
    S = lambda k: ret[k][seen].to_numpy()
    for timing in books:
        report["tests"][f"A: {timing}, official minus daily open"] = diff_test(
            S((timing, "official open", "TDA + PCA")), S((timing, "daily open", "TDA + PCA")), 3)
    for timing in books:
        report["tests"][f"B: {timing}, official open, TDA + PCA minus PCA only"] = diff_test(
            S((timing, "official open", "TDA + PCA")), S((timing, "official open", "PCA only")), 3)

    _, tables = spread_tables(p)
    for timing, group in (("fast", "close-10"), ("ten-minute", "swap"), ("closing auction", None)):
        H = np.abs(books[timing][0]["TDA + PCA"][days])
        fills = (("quoted_half", "cross the spread"), ("effective_half", "effective spread")) if group else ((None, "auctions only"),)
        for kind, label in fills:
            spread = 0 if kind is None else np.nansum(H * per_day(tables, p, p.dates, (group, kind))[days], axis=1) / 1e4
            for which in nxt:
                net = ret[(timing, which, "TDA + PCA")] - spread - H.sum(axis=1) * SEC_BPS / 1e4
                report["net"][f"{timing} | {label} | {which}"] = {**stat(net, seen), "from_2024": evaluate.sharpe(net[seen & ~early]),
                                                                  "pct_a_year_at_10x": float(net[seen].mean() * 252 * 1000)}

    # ---------------- Part 2: where the night book earns ----------------
    fl = lead(f)
    E = ctx.intraday["price_10"] * f                                       # adjusted 3:50 price
    C, AH, ON, PM8, PM = carry([p.close_adj, ext["ah_240"] * f, lead(ext["on_480"]) * fl,
                                lead(ext["pm_240"]) * fl, lead(ext["pm_330"]) * fl])
    O = lead(open_off)
    AH30 = np.where(np.isfinite(ext["ah_30"]), ext["ah_30"] * f, C)
    blue_ocean = np.isfinite(lead(ext["on_480"]))[days].mean(axis=1) > 0.5
    series = {}
    for book, H, start in (("fast", books["fast"][0]["TDA + PCA"], E), ("closing auction", books["closing auction"][0]["TDA + PCA"], C)):
        marks = [start, C, AH, PM8, PM, O]                                 # the auction book's first piece is 0
        piece = {name: pd.Series(np.nansum(H[days] * ((b - a) / start)[days], axis=1), index=dates)
                 for name, a, b in zip(NIGHT, marks[:-1], marks[1:])}
        piece["8 pm -> 4 am (Blue Ocean)"] = pd.Series(np.nansum(H[days] * ((ON - AH) / start)[days], axis=1), index=dates)
        piece["4 am -> 8 am"] = piece["8 pm -> 8 am"] - piece["8 pm -> 4 am (Blue Ocean)"]
        piece["close -> 4:30"] = pd.Series(np.nansum(H[days] * ((AH30 - C) / start)[days], axis=1), index=dates)
        piece["4:30 -> 8 pm"] = piece["close -> 8 pm"] - piece["close -> 4:30"]
        total = sum(piece[k] for k in NIGHT)
        check = float((total - ret[(book, "official open", "TDA + PCA")]).abs().max())
        res = {"pieces_add_up_max_error": check}
        for pname, mask in {**periods, "all seen": seen, "Blue Ocean era (seen)": blue_ocean & seen}.items():
            tot = total[mask].mean()
            names = NIGHT if "Blue Ocean" not in pname else NIGHT[:2] + ["8 pm -> 4 am (Blue Ocean)", "4 am -> 8 am"] + NIGHT[3:]
            names = names + ["close -> 4:30", "4:30 -> 8 pm"]                   # a split of close -> 8 pm
            res[pname] = {"days": int(mask.sum()), "total": stat(total, mask)}
            for k in names:
                res[pname][k] = {**stat(piece[k], mask), "share_pct": float(100 * piece[k][mask].mean() / tot)}
        held = np.abs(H[days])
        res["traded_share_of_positions_pct"] = {
            pname: {k: float(100 * np.nansum(held[mask] * np.isfinite(v)[days][mask]) / held[mask].sum())
                    for k, v in (("after hours", ext["ah_240"]), ("Blue Ocean", lead(ext["on_480"])),
                                 ("pre-market to 8 am", lead(ext["pm_240"])), ("pre-market to 9:30", lead(ext["pm_330"])))}
            for pname, mask in {**periods, "Blue Ocean era (seen)": blue_ocean & seen}.items()}
        report["night_pieces"][book] = res
        series.update({f"night {book} | {k}": v for k, v in piece.items()})

    # ---------------- Part 2b: the same pieces at quote midpoints (every 5th night) ----------------
    nq = extended.load_night_quotes(p)
    sampled = nq["sampled"][days]
    quote = lambda m, factor: np.where(nq[f"spread_{m}"] <= MAX_SPREAD_BPS, nq[f"mid_{m}"], np.nan) * factor
    Q4 = quote("04:00", fl)
    _, M30, M240, M8, MO = carry([C, quote("close+30", f), quote("close+240", f), quote("08:00", fl), quote("open", fl)])
    M4 = np.where(np.isfinite(Q4), Q4, M240)
    mid_marks = {"close -> 4:30": (C, M30), "4:30 -> 8 pm": (M30, M240), "8 pm -> 8 am": (M240, M8),
                 "8 am -> 9:30": (M8, MO), "opening auction": (MO, O),
                 "8 pm -> 4 am (Blue Ocean)": (M240, M4), "4 am -> 8 am": (M4, M8)}
    trade_marks = {"close -> 4:30": (C, AH30), "4:30 -> 8 pm": (AH30, AH), "8 pm -> 8 am": (AH, PM8),
                   "8 am -> 9:30": (PM8, PM), "opening auction": (PM, O),
                   "8 pm -> 4 am (Blue Ocean)": (AH, ON), "4 am -> 8 am": (ON, PM8)}
    era = {k: v & sampled for k, v in {**periods, "all seen": seen, "Blue Ocean era (seen)": blue_ocean & seen}.items()}
    era = {k: v for k, v in era.items() if v.sum() >= 10}                # too few sampled nights to say anything
    report["night_pieces_midpoint"] = {}
    for book, start in (("closing auction", C), ("fast", E)):
        H = books[book][0]["TDA + PCA"][days]
        piece = lambda a, b: np.nansum(H * ((b - a) / start)[days], axis=1)
        res = {}
        for pname, mask in era.items():
            names = list(mid_marks)[:5] if "Blue Ocean" not in pname else list(mid_marks)
            res[pname] = {"nights": int(mask.sum())}
            for k in names:
                tr, md = piece(*trade_marks[k]), piece(*mid_marks[k])
                res[pname][k] = {"last_trade_bps": float(tr[mask].mean() * 1e4),
                                 "midpoint_bps": float(md[mask].mean() * 1e4),
                                 "midpoint_ci": [x * 1e4 for x in evaluate.mean_ci(md[mask], block=12)[1:]]}
        report["night_pieces_midpoint"][book] = res
    H = np.abs(books["closing auction"][0]["TDA + PCA"][days])
    Ha = books["closing auction"][0]["TDA + PCA"][days]
    exits = {"4:30 pm": ("close+30", M30), "8 pm": ("close+240", M240), "4 am (Blue Ocean)": ("04:00", M4),
             "8 am": ("08:00", M8), "just before the open": ("open", MO)}
    report["early_exit"] = {}
    for pname, mask in era.items():
        rows = {"opening auction (no spread)": {"gain_bps": float(np.nansum(Ha * ((O - C) / C)[days], axis=1)[mask].mean() * 1e4)}}
        for label, (m, mark) in exits.items():
            if label.startswith("4 am") and "Blue Ocean" not in pname:
                continue
            spread = np.where(nq[f"spread_{m}"] <= MAX_SPREAD_BPS, nq[f"spread_{m}"], np.nan)[days]
            have = np.isfinite(spread)
            half = np.nansum(H * spread / 2, axis=1) / np.maximum(np.sum(H * have, axis=1), 1e-12)
            gain = np.nansum(Ha * ((mark - C) / C)[days], axis=1)
            rows[label] = {"gain_at_midpoint_bps": float(gain[mask].mean() * 1e4),
                           "position_weighted_half_spread_bps": float(half[mask].mean()),
                           "net_crossing_bps": float((gain * 1e4 - half)[mask].mean()),
                           "positions_with_quote_pct": float(100 * (np.sum(H * have, axis=1) / H.sum(axis=1))[mask].mean())}
        report["early_exit"][pname] = rows

    # ---------------- Part 3: the day arm ----------------
    m = morning_bars(ctx)
    last_night = lag((tonight | data.corporate_actions(p)).astype(float)) > 0   # reporters and split/spin-off nights
    o_day = ctx.intraday["price_10"] / m["v1000"] - 1
    c_day = dataclasses.replace(ctx, outcome=o_day)
    sig_day = np.log(m["p1000"] * f / lag(p.close_adj))

    def day_book(sig):
        """(TDA + PCA, PCA only) day-arm holdings on signal `sig`."""
        pca = late_day.holdings(c_day, "PCA", 15, exclude=last_night, signal=sig, form="rank_ties")
        return blend(late_day.holdings(c_day, "TDA", exclude=last_night, signal=sig, form="rank_ties", weight=near), pca), pca
    D, D_pca = day_book(sig_day)
    hh = half_hour_closes(p)
    full_day = np.isfinite(hh[:, :, 11]).any(axis=1)[days]
    day_marks = carry([m["v1000"]] + [hh[:, :, k] for k in range(1, 12)] + [ctx.intraday["price_10"]])
    labels = ["10:00-10:30 avg"] + [f"{(10 * 60 + 30 * k) // 60 % 12 or 12}:{(30 * k) % 60:02d}" for k in range(1, 12)] + ["3:50"]
    day_piece = {f"{a} -> {b}": pd.Series(np.nansum(D[days] * ((y - x) / m["v1000"])[days], axis=1), index=dates)
                 for a, b, x, y in zip(labels[:-1], labels[1:], day_marks[:-1], day_marks[1:])}
    day_total = pd.Series(np.nansum(D[days] * o_day[days], axis=1), index=dates)
    report["day_path"]["pieces_add_up_max_error"] = float((sum(day_piece.values()) - day_total).abs().max())
    for pname, mask in {**periods, "all seen": seen}.items():
        mask = mask & full_day
        report["day_path"][pname] = {"days": int(mask.sum()), "total": stat(day_total, mask),
                                     **{k: stat(v, mask) for k, v in day_piece.items()}}
    series.update({f"day | {k}": v for k, v in day_piece.items()})

    prev = lag(p.close_adj)
    ah_prev = lag(np.where(np.isfinite(ext["ah_240"]), ext["ah_240"] * f, p.close_adj))
    pm_t = np.where(np.isfinite(ext["pm_330"]), ext["pm_330"] * f, ah_prev)
    sig_pieces = {"after hours": np.log(ah_prev / prev), "overnight and pre-market": np.log(pm_t / ah_prev),
                  "opening auction": np.log(open_off / pm_t), "first half hour": np.log(m["p1000"] * f / open_off),
                  "whole move (study 35)": sig_day}
    for name, sig in sig_pieces.items():
        both, pca = (D, D_pca) if name.startswith("whole") else day_book(sig)
        rows = {}
        for hedge, H in (("TDA + PCA", both), ("PCA only", pca)):
            r = pd.Series(np.nansum(H[days] * o_day[days], axis=1), index=dates)
            rows[hedge] = {"seen": stat(r, seen), "before_2024": evaluate.sharpe(r[seen & early]),
                           "from_2024": evaluate.sharpe(r[seen & ~early]), "unseen_bps_per_day": float(r[~seen].mean() * 1e4)}
            series[f"day signal {name} | {hedge}"] = r
        x = sig[days][seen]
        rows["median_cross_section_spread_bps"] = float(np.nanmedian(np.nanstd(x, axis=1)) * 1e4)
        rows["zero_move_pct"] = float(100 * np.mean(x[np.isfinite(x)] == 0))
        report["day_signal_pieces"][name] = rows

    # ---------------- figures ----------------
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    ticks = ["3:50 pm\nentry", "4:00\nclose", "8 pm", "8 am", "last trade\nbefore 9:30", "9:30\nofficial open"]
    for pname, colour in COLOURS.items():
        r = report["night_pieces"]["fast"][pname]
        y = np.cumsum([0] + [r[k]["bps_per_day"] for k in NIGHT])
        ax.plot(range(6), y, marker="o", color=colour, label=pname)
        ax.annotate(f"{y[-1]:.1f}", (5, y[-1]), xytext=(8, 0), textcoords="offset points", va="center", color=plots.INK_SOFT, fontsize=9)
    ax.axhline(0, color=plots.GRAY, lw=0.8)
    ax.set_xticks(range(6), ticks)
    ax.set_ylabel("cumulative gain, bps of the $1 book per night")
    ax.set_title("Night book (fast timing): where the gain from 3:50 pm to the next open comes from")
    ax.legend(loc="upper left")
    plots.save(fig, STUDY, "night_path.png")

    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    for pname, colour in COLOURS.items():
        r = report["day_path"][pname]
        y = np.cumsum([0] + [r[k]["bps_per_day"] for k in day_piece])
        ax.plot(range(len(y)), y, marker="o", markersize=4, color=colour, label=pname)
        ax.annotate(f"{y[-1]:.1f}", (len(y) - 1, y[-1]), xytext=(8, 0), textcoords="offset points", va="center", color=plots.INK_SOFT, fontsize=9)
    ax.axhline(0, color=plots.GRAY, lw=0.8)
    ax.set_xticks(range(len(labels)), [l.replace(" avg", "\naverage") for l in labels], fontsize=8)
    ax.set_ylabel("cumulative gain, bps of the $1 book per day")
    ax.set_title("Day arm: when the gain from the 10:00-10:30 entry to 3:50 pm comes")
    ax.legend(loc="upper left")
    plots.save(fig, STUDY, "day_path.png")

    # ---------------- print and save ----------------
    print(pd.DataFrame(report["data"]["open_by_year"]).T.round(1).to_string())
    print(pd.DataFrame(report["data"]["open_by_exchange"]).T.round(1).to_string())
    print("close", report["data"]["close"], "| gaps over 3%:", report["data"]["open_gaps_over_3pct_count"],
          "| Blue Ocean from", report["data"]["blue_ocean_first_day"])
    print(pd.DataFrame(report["data"]["traded_pct_by_year"]).T.round(1).to_string())
    print(pd.DataFrame({k: {"sharpe": v["seen"]["sharpe"], "low": v["seen"]["low"], "high": v["seen"]["high"],
                            "bps": v["seen"]["bps_per_day"], "pre24": v["before_2024"], "from24": v["from_2024"],
                            "unseen_bps": v["unseen_bps_per_day"]} for k, v in report["night_books"].items()}).T.round(2).to_string())
    print(pd.DataFrame(report["tests"]).T.round(3).to_string())
    print(pd.DataFrame(report["net"]).T.round(2).to_string())
    for book, res in report["night_pieces"].items():
        print(f"\nnight pieces, {book} (max add-up error {res['pieces_add_up_max_error']:.2e})")
        for pname in [*periods, "all seen", "Blue Ocean era (seen)"]:
            print(" ", pname, res[pname]["days"], "days, total", {k: round(v, 2) for k, v in res[pname]["total"].items()})
            print(pd.DataFrame({k: v for k, v in res[pname].items() if k not in ("days", "total")}).T.round(2).to_string())
        print(pd.DataFrame(res["traded_share_of_positions_pct"]).T.round(1).to_string())
    for book, res in report["night_pieces_midpoint"].items():
        print(f"\nnight pieces at the midpoint, {book}, every 5th night")
        for pname, r in res.items():
            print(" ", pname, r["nights"], "nights")
            print(pd.DataFrame({k: {"last trade": v["last_trade_bps"], "midpoint": v["midpoint_bps"], "low": v["midpoint_ci"][0],
                                    "high": v["midpoint_ci"][1]} for k, v in r.items() if k != "nights"}).T.round(2).to_string())
    for pname, rows in report["early_exit"].items():
        print("\nleaving the closing-auction book early,", pname)
        print(pd.DataFrame(rows).T.round(2).to_string())
    print(f"\nday path (max add-up error {report['day_path']['pieces_add_up_max_error']:.2e})")
    print(pd.DataFrame({pname: {k: v["bps_per_day"] for k, v in r.items() if isinstance(v, dict)}
                        for pname, r in report["day_path"].items() if isinstance(r, dict)}).round(2).to_string())
    print(pd.DataFrame({k: {**{f"{hd} {s}": v[hd]["seen"][s] for hd in ("TDA + PCA", "PCA only") for s in ("sharpe", "low", "high")},
                            "pre24": v["TDA + PCA"]["before_2024"], "from24": v["TDA + PCA"]["from_2024"],
                            "spread_bps": v["median_cross_section_spread_bps"], "zero_pct": v["zero_move_pct"]}
                        for k, v in report["day_signal_pieces"].items()}).T.round(2).to_string())
    pd.DataFrame({**{f"night {t} | {w} | {hd}": v for (t, w, hd), v in ret.items()}, **series}).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
