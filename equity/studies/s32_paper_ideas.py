"""s32. Three ideas from published papers, tested on our book.

Design fixed before results (data to November 9, before costs, both night timings):

T1 Overnight move reverses during the next day (Della Corte, Kosowski & Wang; gross Sharpe 24 in their paper).
   Signal: log(today's open / yesterday's close), adjusted. Entry: average traded price 9:30-10:00 (the open
   price is only known after the opening auction, so it cannot be traded on). Exit: 3:50 price. Hedged exactly
   like the recommended book (50/50 TDA + PCA-15, ranked, 1/variance, nearest-peer weight). Stocks that
   reported earnings last night are left out (main); kept (check). Upper bound, not tradable: entry at the open.
T2 Reversal before earnings (So & Wang 2014: reversals are larger in the days before an announcement).
   "Pre-earnings" = reports on one of the next 1-5 nights (dates are scheduled weeks ahead). In the
   recommended book: profit per dollar of pre-earnings stocks vs others; weight them 2x; leave them out.
T3 The move up to 3:30 reverses before the close (Baltussen, Da & Soebhag).
   Signal: log(3:30 price / yesterday's close), adjusted. Entry: average price 3:40-3:50. Exit: official close.
   Same hedge; stocks reporting during the session left out.

Main score: each new leg's Sharpe, its daily correlation with the night book, and night + leg (equal dollars)
minus night alone.

    conda run -n tda python equity/studies/s32_paper_ideas.py
"""
import dataclasses
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots
from s26_recommended import bar_prices

STUDY = "s32_paper_ideas"


def morning(ctx):
    """Days x stocks from the half-hour bars: average price 9:30-10:00, price at 10:00, average price
    10:00-10:30. Cached."""
    cache = plots.RESULTS / "_cache" / f"morning_{data.LATEST}.npz"
    if cache.exists():
        s = np.load(cache)
        return s["vwap"], s["price"], s["vwap2"]
    p = ctx.panel
    col = {s: i for i, s in enumerate(p.symbols)}
    row = {str(d.date()): t for t, d in enumerate(p.dates)}
    vwap, price, vwap2 = (np.full(p.returns.shape, np.nan) for _ in range(3))
    folder = data.dataset_folder(data.LATEST_INTRADAY) / "raw" / "half_hours"
    for path in sorted(folder.glob("*.json.gz")):
        day = path.name[:10]
        if day not in row:
            continue
        d = json.load(gzip.open(path))
        first = pd.Timestamp(f"{day} {d['open']}", tz="America/New_York").tz_convert("UTC")
        for symbol, bars in d["bars"].items():
            i = col.get(symbol)
            if i is None or not bars or pd.Timestamp(bars[0]["t"]) != first:
                continue                                   # first bar missing: leave the day out
            vwap[row[day], i], price[row[day], i] = bars[0]["vw"], bars[0]["c"]
            if len(bars) > 1 and pd.Timestamp(bars[1]["t"]) == first + pd.Timedelta(minutes=30):
                vwap2[row[day], i] = bars[1]["vw"]
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache, vwap=vwap, price=price, vwap2=vwap2)
    return vwap, price, vwap2


def five_minute_entries(ctx):
    """On the ~496 days with 5-minute bars (every 5th day): candidate entry prices after the open. Cached."""
    cache = plots.RESULTS / "_cache" / f"morning_5min_{data.LATEST}.npz"
    if cache.exists():
        return dict(np.load(cache))
    p = ctx.panel
    col = {s: i for i, s in enumerate(p.symbols)}
    row = {str(d.date()): t for t, d in enumerate(p.dates)}
    names = ["vwap_0930_1000", "vwap_0935_1000", "vwap_0935_0945", "price_0935", "price_0940", "price_0945"]
    out = {k: np.full(p.returns.shape, np.nan) for k in names}
    folder = data.dataset_folder(data.INTRADAY) / "raw" / "five_minutes"
    for path in sorted(folder.glob("*.json.gz")):
        day = path.name[:10]
        if day not in row:
            continue
        d = json.load(gzip.open(path))
        first = pd.Timestamp(f"{day} {d['open']}", tz="America/New_York").tz_convert("UTC")
        for symbol, bars in d["bars"].items():
            i = col.get(symbol)
            if i is None:
                continue
            by = {round((pd.Timestamp(b["t"]) - first).total_seconds() / 300): b for b in bars}
            if not all(k in by for k in range(6)):
                continue                                   # need every bar 9:30-10:00
            avg = lambda ks: sum(by[k]["v"] * by[k]["vw"] for k in ks) / sum(by[k]["v"] for k in ks)
            t = row[day]
            out["vwap_0930_1000"][t, i], out["vwap_0935_1000"][t, i] = avg(range(6)), avg(range(1, 6))
            out["vwap_0935_0945"][t, i] = avg(range(1, 3))
            out["price_0935"][t, i], out["price_0940"][t, i], out["price_0945"][t, i] = by[0]["c"], by[1]["c"], by[2]["c"]
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache, **out)
    return out


def book(ctx, signal, outcome, exclude, near):
    """The recommended 50/50 construction with any signal; the outcome only decides which stocks are tradable."""
    c = dataclasses.replace(ctx, outcome=outcome)
    tda = late_day.holdings(c, "TDA", exclude=exclude, signal=signal, weight=near)
    pca = late_day.holdings(c, "PCA", 15, exclude=exclude, signal=signal)
    return late_day.blend(tda, pca)


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, dates, days = ctx.panel, ctx.dates, ctx.days
    seen = dates < data.FIRST_UNSEEN
    early = dates[seen] < data.SPLIT
    out = plots.folder(STUDY)
    tonight, during, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)
    n = p.returns.shape[1]
    lag = lambda a: np.vstack([np.full((1, n), np.nan), a[:-1]])
    nxt = np.vstack([p.open_adj[1:] / p.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    adj = p.close_adj / p.close_raw                                     # today's split/dividend factor
    last_night = lag(tonight.astype(float)) > 0                         # reported after yesterday's 3:50 or before today's open

    # night book, both timings (the recommended book)
    avg_340, _ = bar_prices(ctx)
    s340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    night_out = {"fast": ctx.outcome, "ten minutes": (p.close_raw / avg_340) * (1 + nxt) - 1}
    night_sig = {"fast": None, "ten minutes": s340}
    ret = lambda h, o: pd.Series(np.nansum(h[days] * o[days], axis=1), index=dates)[seen]
    night = {k: late_day.recommended(ctx, signal=night_sig[k], late_volume=False) for k in night_out}
    night_r = {k: ret(night[k], night_out[k]) for k in night_out}

    # T1: overnight move, traded 9:30-10:00 average -> 3:50
    m_vwap, m_price, m_vwap2 = morning(ctx)
    on_sig = np.log(p.open_adj / lag(p.close_adj))
    day_out = ctx.intraday["price_10"] / m_vwap - 1
    open_out = ctx.intraday["price_10"] / p.open_raw - 1
    legs = {"T1 day leg (overnight move, 10:00 avg -> 3:50)": ret(book(ctx, on_sig, day_out, last_night, near), day_out),
            "T1 check: reporters kept": ret(book(ctx, on_sig, day_out, None, near), day_out),
            "T1 upper bound: entry at the open (not tradable)": ret(book(ctx, on_sig, open_out, last_night, near), open_out)}
    # T1 checks: later entries, a signal that never uses the open price, earlier exit, each hedge alone
    sig_10 = np.log(m_price * adj / lag(p.close_adj))                    # move from yesterday's close to 10:00
    for label, sig, o in [("T1 check: entry at the 10:00 price", on_sig, ctx.intraday["price_10"] / m_price - 1),
                          ("T1 check: entry 10:00-10:30 average (30 min later)", on_sig, ctx.intraday["price_10"] / m_vwap2 - 1),
                          ("T1 check: signal to 10:00 (no open price), entry 10:00-10:30 average", sig_10, ctx.intraday["price_10"] / m_vwap2 - 1),
                          ("T1 check: exit at 3:30 instead of 3:50", on_sig, ctx.intraday["price_30"] / m_vwap - 1)]:
        legs[label] = ret(book(ctx, sig, o, last_night, near), o)
    c1 = dataclasses.replace(ctx, outcome=day_out)
    for label, h in [("T1 hedge: TDA half alone", late_day.holdings(c1, "TDA", exclude=last_night, signal=on_sig, weight=near)),
                     ("T1 hedge: PCA half alone", late_day.holdings(c1, "PCA", 15, exclude=last_night, signal=on_sig)),
                     ("T1 hedge: SPY only", late_day.holdings(c1, "PCA", 0, exclude=last_night, signal=on_sig))]:
        legs[label] = ret(h, day_out)
    five = five_minute_entries(ctx)
    have = np.isfinite(five["vwap_0930_1000"]).sum(axis=1) > 100
    sub = have[days][seen]
    report_five = {"days": int(sub.sum())}
    for name, entry in five.items():
        o = ctx.intraday["price_10"] / entry - 1
        x = ret(book(ctx, on_sig, o, last_night, near), o)[sub].to_numpy()
        sh, lo, hi = evaluate.sharpe_ci(x)
        report_five[f"entry {name}"] = {"sharpe": sh, "low": lo, "high": hi, "bps_per_day": x.mean() * 1e4}
    unseen = dates >= data.FIRST_UNSEEN
    t1_all = pd.Series(np.nansum(book(ctx, on_sig, day_out, last_night, near)[days] * day_out[days], axis=1), index=dates)
    report_years = {str(y): evaluate.sharpe(v.to_numpy()) for y, v in t1_all[seen].groupby(t1_all[seen].index.year)}
    report_unseen = {"bps_per_day": float(t1_all[unseen].mean() * 1e4), "days": int(unseen.sum()),
                     "days_up": int((t1_all[unseen] > 0).sum())}

    # T3: move to 3:30, traded 3:40-3:50 average -> close
    eod_sig = np.log(ctx.intraday["price_30"] * adj / lag(p.close_adj))
    eod_out = p.close_raw / avg_340 - 1
    legs["T3 end-of-day leg (move to 3:30, 3:40-3:50 avg -> close)"] = ret(book(ctx, eod_sig, eod_out, during, near), eod_out)

    report = {"legs": {}, "combined": {}, "pre_earnings": {}, "T1_by_year": report_years, "T1_five_minute_days": report_five, "T1_unseen": report_unseen}
    for k, r in legs.items():
        x = r.to_numpy()
        sh, lo, hi = evaluate.sharpe_ci(x)
        report["legs"][k] = {"sharpe": sh, "low": lo, "high": hi, "before_2024": evaluate.sharpe(x[early]),
                             "from_2024": evaluate.sharpe(x[~early]), "bps_per_day": x.mean() * 1e4,
                             "corr_with_night_fast": float(r.corr(night_r["fast"])),
                             "corr_with_night_ten": float(r.corr(night_r["ten minutes"]))}
    for timing, nr in night_r.items():
        base = nr.to_numpy()
        for name, extra in [("+ T1 day leg", legs["T1 day leg (overnight move, 10:00 avg -> 3:50)"]),
                            ("+ T3 end-of-day leg", legs["T3 end-of-day leg (move to 3:30, 3:40-3:50 avg -> close)"]),
                            ("+ T1 + T3", legs["T1 day leg (overnight move, 10:00 avg -> 3:50)"] + legs["T3 end-of-day leg (move to 3:30, 3:40-3:50 avg -> close)"])]:
            x = (nr + extra).to_numpy()
            d, lo, hi = evaluate.sharpe_difference_ci(x, base)
            report["combined"][f"night {timing} {name}"] = {
                "night_alone": evaluate.sharpe(base), "combined": evaluate.sharpe(x), "diff": d, "low": lo, "high": hi,
                "before_2024": evaluate.sharpe(x[early]) - evaluate.sharpe(base[early]),
                "from_2024": evaluate.sharpe(x[~early]) - evaluate.sharpe(base[~early]), "bps_per_day": x.mean() * 1e4}

    # T2: pre-earnings stocks in the night book
    pre = np.zeros(tonight.shape, bool)
    for j in range(1, 6):
        pre[:-j] |= tonight[j:]
    pre &= ~tonight
    for timing in night_out:
        h, o = night[timing], night_out[timing]
        pnl = np.nan_to_num(h * o)
        on = lambda mask: pd.Series((pnl * mask)[days].sum(axis=1) / np.abs(h * mask)[days].sum(axis=1), index=dates)[seen]
        a, b = on(pre), on(~pre & (h != 0))
        both = a.notna() & b.notna()
        diff = (a - b)[both].to_numpy()
        mean, lo, hi = evaluate.mean_ci(diff)
        share = float(np.abs(h * pre)[days][seen].sum() / np.abs(h)[days][seen].sum())
        rows = {"share_of_dollars": share, "bps_per_dollar_pre": a[both].mean() * 1e4, "bps_per_dollar_other": b[both].mean() * 1e4,
                "difference_bps": mean * 1e4, "low": lo * 1e4, "high": hi * 1e4}
        base = ret(h, o).to_numpy()
        for label, mult in [("pre-earnings weighted 2x", np.where(pre, 2.0, 1.0)), ("pre-earnings left out", None)]:
            sig = night_sig[timing]
            if mult is None:
                hh = late_day.blend(late_day.holdings(ctx, "TDA", exclude=tonight | pre, signal=sig, weight=near),
                                    late_day.holdings(ctx, "PCA", 15, exclude=tonight | pre, signal=sig))
            else:
                hh = late_day.blend(late_day.holdings(ctx, "TDA", exclude=tonight, signal=sig, weight=near * mult),
                                    late_day.holdings(ctx, "PCA", 15, exclude=tonight, signal=sig, weight=mult))
            x = ret(hh, o).to_numpy()
            d, l2, h2 = evaluate.sharpe_difference_ci(x, base)
            rows[label] = {"sharpe": evaluate.sharpe(x), "vs_recommended": d, "low": l2, "high": h2,
                           "before_2024": evaluate.sharpe(x[early]) - evaluate.sharpe(base[early]),
                           "from_2024": evaluate.sharpe(x[~early]) - evaluate.sharpe(base[~early])}
        report["pre_earnings"][timing] = rows

    print(pd.DataFrame(report["legs"]).T.round(2).to_string())
    print(pd.DataFrame({k: v for k, v in report_five.items() if k != "days"}).T.round(2).to_string(), report_five["days"], "days")
    print("T1 by year", {k: round(v, 2) for k, v in report_years.items()}, "unseen", report_unseen)
    print(pd.DataFrame(report["combined"]).T.round(2).to_string())
    print(json.dumps(report["pre_earnings"], indent=1, default=lambda v: round(float(v), 3)))
    # One book running all three (night ten-minute, clean day leg, end-of-day leg): trading after netting.
    # 10:00-10:30 enter day; 3:40-3:50 day -> night + end-of-day (one trade per stock); close: end-of-day out; open: night out.
    D = book(ctx, sig_10, ctx.intraday["price_10"] / m_vwap2 - 1, last_night, near)
    E = book(ctx, eod_sig, eod_out, during, near)
    N = night["ten minutes"]
    g = lambda h: np.abs(h[days]).sum(axis=1)
    report["one_book"] = {"traded_per_day_separate": float(np.mean(2 * g(D) + 2 * g(N) + 2 * g(E))),
                          "traded_per_day_netted": float(np.mean(g(D) + np.abs(N + E - D)[days].sum(axis=1) + g(E) + g(N))),
                          "peak_gross_350_400": float(np.mean(g(N + E)))}
    print(report["one_book"])
    pd.DataFrame({**{f"night {k}": v for k, v in night_r.items()}, **legs}).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
