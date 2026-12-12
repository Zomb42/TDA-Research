"""s41. The headline numbers of RESULTS.md, on the final data.

Two corrections to the data, found in studies 36 and 37, apply here:
  - the book sells at the official opening-auction price (study 36), not the daily bar's "open", which is often
    a small early trade; the daily open is used only where no auction print was found;
  - no stock is held through a night where its price adjustment changes by more than 3% (split, spin-off,
    special dividend), and those days' returns are replaced by SPY's in the history (data.corporate_actions).
    The vendor adjusts some spin-offs wrongly; RTX's fake -71% night on April 2, 2020 cost the old book 77 bps.

Nothing here is new design. The book is study 26's (tdaeq.late_day.recommended) at its three timings, scored
by study 26's describe(); the ladder repeats the steps of studies 21-27; the costs repeat study 35's night
books (quarter-median measured spreads, the SEC fee, no spread at the auctions). Data to December 4, 2026;
results on 2017 - November 9, 2026; "unseen" = November 10 - December 3 (no setting was chosen on them).
"% a year at 10x" compounds daily returns in the timing table and is 252 x the mean daily return in the cost table.

Added December 8 after Astra's review (study 42), fixed before running:
  4. A fourth timing: the 3:50 signal, orders worked from 3:50 to 4:00 (filled at that window's average traded
     price, before the closing auction), with the 3:50 spreads. TDA + PCA minus PCA only at this timing, before
     and after the effective spread (60-day blocks, 2,000 draws).
  5. How much the earnings exclusion depends on knowing the earnings night in advance. The SEC filing times are
     only known afterwards. Calendars a researcher could have built at the time: each of last year's earnings
     nights moved forward 52 weeks (same weekday), widened by 0, 1, 2 or 5 trading days on each side. Each
     calendar's share of eligible stock-nights left out, the share of actual reporters it catches, and the book's
     Sharpe at the fast and the worked timing, before and after the effective spread. Descriptive.

    conda run -n tda python equity/studies/s41_headline.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots, signals
from s26_recommended import bar_prices, describe
from s33_day_night import diff_test
from s35_day_night_costs import SEC_BPS, spread_tables, per_day

STUDY = "s41_headline"
WIDTHS = (0, 1, 2, 5)


def vwap_350_400(ctx):
    """Days x stocks: average traded price from 3:50 to 4:00 pm (the last 10-minute bar before the close). Cached."""
    import gzip
    cache = plots.RESULTS / "_cache" / f"vwap_350_400_{data.LATEST_INTRADAY}.npy"
    if cache.exists():
        return np.load(cache)
    p = ctx.panel
    out = np.full(ctx.outcome.shape, np.nan)
    col = {s: i for i, s in enumerate(p.symbols)}
    row = {str(d.date()): t for t, d in enumerate(p.dates)}
    for path in sorted((data.dataset_folder(data.LATEST_INTRADAY) / "raw" / "last_half_hour").glob("*.json.gz")):
        day = json.load(gzip.open(path))
        if day["date"] not in row:
            continue
        close = pd.Timestamp(f"{day['date']} {day['close']}", tz="America/New_York").tz_convert("UTC")
        for symbol, bars in day["bars"].items():
            for b in bars if symbol in col else ():
                if round((pd.Timestamp(b["t"]) - close).total_seconds() / 60) == -10 and b.get("v", 0) > 0:
                    out[row[day["date"]], col[symbol]] = b["vw"]
    np.save(cache, out)
    return out


def calendar_proxy(dates, nights, width):
    """Days x stocks: the trading days within `width` of each of last year's earnings nights moved forward 364 days."""
    out = np.zeros_like(nights)
    for i in range(nights.shape[1]):
        for night in dates[nights[:, i]]:
            j = dates.searchsorted(night + pd.Timedelta(days=364))
            if j < len(dates):
                out[max(j - width, 0): j + width + 1, i] = True
    return out


def main(study=STUDY, late_volume=False):
    """late_volume=True: the book with the late-volume weight (study 52), every piece weighted the same way."""
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    fast, nxt = late_day.official_outcomes(ctx)
    ctx = dataclasses.replace(ctx, outcome=fast)
    p, dates, days = ctx.panel, ctx.dates, ctx.days
    out = plots.folder(study)
    seen, unseen = np.asarray(dates < data.FIRST_UNSEEN), np.asarray(dates >= data.FIRST_UNSEEN)
    early = np.asarray(dates[seen] < data.SPLIT)
    avg_340, _ = bar_prices(ctx)
    s340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    ten = (p.close_raw / avg_340) * (1 + nxt) - 1
    held_350 = late_day.recommended(ctx, late_volume=late_volume)
    held_340 = late_day.recommended(ctx, signal=s340, late_volume=late_volume, volume_until="3:40")
    m = late_day.late_volume_weight(ctx) if late_volume else np.ones(ctx.outcome.shape)
    report, series = {"timings": {}}, {}

    # 1. the recommended book at study 26's three timings
    v350 = vwap_350_400(ctx)
    worked = (p.close_raw / v350) * (1 + nxt) - 1                                # no 3:50-4:00 trade: not filled (cash)
    versions = {"3:50 signal / 3:50 fill": (held_350, fast, ctx.intraday["price_10"]),
                "3:40 signal / 3:50 fill": (held_340, fast, ctx.intraday["price_10"]),
                "3:40 signal / 3:40-3:50 average fill": (held_340, ten, avg_340),
                "3:50 signal / 3:50-4:00 average fill": (held_350, worked, np.where(np.isfinite(v350), v350, ctx.intraday["price_10"]))}
    for name, (held, outcome, entry) in versions.items():
        series[name], report["timings"][name] = describe(ctx, held, outcome, entry, seen, unseen)
    report["slow_minus_fast"] = dict(zip(("diff", "low", "high"), evaluate.sharpe_difference_ci(series["3:40 signal / 3:40-3:50 average fill"][seen].to_numpy(),
                                                              series["3:50 signal / 3:50 fill"][seen].to_numpy())))

    # 2. how the gains add up (fast timing)
    tonight, _, _ = late_day.earnings_nights(ctx)
    tda_all, tda = late_day.holdings(ctx, "TDA"), late_day.holdings(ctx, "TDA", exclude=tonight)
    pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=m)                     # the PCA-only comparison, weighted alike
    ladder = {"tuned TDA book (3:50, daily rebuild, ranked)": tda_all, "earnings reporters left out": tda,
              "blended 50/50 with the PCA book": late_day.blend(tda, late_day.holdings(ctx, "PCA", 15, exclude=tonight)),
              "nearest-peer weighting in the TDA half": late_day.recommended(ctx, late_volume=False)}
    if late_volume:
        ladder["late-volume weight in both halves (study 48)"] = held_350
    report["ladder"] = {k: evaluate.sharpe(late_day.daily_returns(ctx, h)[seen].to_numpy()) for k, h in ladder.items()}

    # 3. after measured spreads (study 35's night books)
    _, tables = spread_tables(p)
    half = {(g, k): per_day(tables, p, p.dates, (g, k))[days] for g in ("swap", "close-10") for k in ("quoted_half", "effective_half")}
    at_close = dataclasses.replace(ctx, outcome=nxt)
    books = {"fast (3:50)": (held_350, fast, "close-10"), "ten minutes (3:40-3:50)": (held_340, ten, "swap"),
             "worked 3:50-4:00": (held_350, worked, "close-10"),
             "closing auction in, 3:50 signal": (late_day.recommended(at_close, late_volume=late_volume), nxt, None),
             "closing auction in, 3:40 signal": (late_day.recommended(at_close, signal=s340, late_volume=late_volume, volume_until="3:40"), nxt, None)}
    report["costs"] = {}
    for name, (H, o, group) in books.items():
        gross = pd.Series(np.nansum(H[days] * o[days], axis=1), index=dates)
        shares = np.nansum(2 * np.abs(H[days]) / p.close_raw[days], axis=1)       # in at about the close, out at the open
        fills = (("midpoint", None), ("effective spread", "effective_half"), ("cross the spread", "quoted_half")) if group else (("auctions only", None),)
        report["costs"][name] = {}
        for label, kind in fills:
            spread = 0 if kind is None else np.nansum(np.abs(H[days]) * half[(group, kind)], axis=1) / 1e4
            x = (gross - spread - SEC_BPS / 1e4)[seen].to_numpy()
            sh, lo, hi = evaluate.sharpe_ci(x)
            report["costs"][name][label] = {"net_sharpe": sh, "low": lo, "high": hi, "net_bps_per_day": x.mean() * 1e4,
                                            "before_2024": evaluate.sharpe(x[early]), "from_2024": evaluate.sharpe(x[~early]),
                                            "pct_a_year_at_10x_simple": x.mean() * 252 * 10 * 100,
                                            "breakeven_cents_per_share": x.mean() / np.mean(shares[seen]) * 100}

    # 4. what TDA adds at the worked timing, before and after the effective spread
    near = late_day.nearest_peer_weight(ctx)
    net = lambda H, o: (pd.Series(np.nansum(H[days] * o[days], axis=1), index=dates)
                        - np.nansum(np.abs(H[days]) * np.isfinite(o[days]) * (half[("close-10", "effective_half")] + SEC_BPS), axis=1) / 1e4)
    gross_of = lambda H, o: pd.Series(np.nansum(H[days] * o[days], axis=1), index=dates)
    report["tda_vs_pca_worked"] = {
        "before costs": diff_test(gross_of(held_350, worked)[seen].to_numpy(), gross_of(pca, worked)[seen].to_numpy(), 1),
        "after effective spread": diff_test(net(held_350, worked)[seen].to_numpy(), net(pca, worked)[seen].to_numpy(), 1),
        "pca_only_sharpe": {"before costs": evaluate.sharpe(gross_of(pca, worked)[seen].to_numpy()),
                            "after effective spread": evaluate.sharpe(net(pca, worked)[seen].to_numpy())}}

    # 5. earnings calendars a researcher could have built at the time
    eligible = (ctx.group != signals.NOT_USED) & np.isfinite(ctx.signal) & np.isfinite(fast)
    elig = eligible[days][seen]
    calendars = {"SEC filing times (known afterwards)": tonight, "none: reporters kept": np.zeros_like(tonight)}
    calendars.update({f"last year's night +/- {w} trading days": calendar_proxy(p.dates, tonight, w) for w in WIDTHS})
    report["earnings_calendars"] = {}
    for name, cal in calendars.items():
        H = late_day.blend(late_day.holdings(ctx, "TDA", exclude=cal, weight=near * m), late_day.holdings(ctx, "PCA", 15, exclude=cal, weight=m))
        actual, flagged = tonight[days][seen] & elig, cal[days][seen] & elig
        report["earnings_calendars"][name] = {
            "left_out_pct": 100 * flagged.sum() / elig.sum(), "reporters_caught_pct": 100 * (actual & flagged).sum() / actual.sum(),
            "fast": evaluate.sharpe(gross_of(H, fast)[seen].to_numpy()),
            "worked": evaluate.sharpe(gross_of(H, worked)[seen].to_numpy()),
            "worked_after_effective_spread": evaluate.sharpe(net(H, worked)[seen].to_numpy())}

    for name, v in report["timings"].items():
        print(name, json.dumps({k: v[k] for k in ("sharpe", "low", "high", "before_2024", "from_2024", "bps_per_day", "pct_per_year_10x",
                                                  "worst_day_pct_10x", "worst_day", "breakeven_cents", "unseen_bps_per_day",
                                                  "unseen_positive_days", "unseen_days")}, default=lambda z: round(float(z), 2) if not isinstance(z, str) else z))
        print("   fees:", {k: round(z, 1) for k, z in v["pct_per_year_10x_after_fee"].items()},
              "years:", {k: round(z) for k, z in v["yearly_pct_10x"].items()})
    print("slow minus fast", {k: round(z, 2) for k, z in report["slow_minus_fast"].items()})
    print("ladder", {k: round(z, 2) for k, z in report["ladder"].items()})
    for name, v in report["costs"].items():
        print(name, {k: {a: round(b, 2) for a, b in z.items()} for k, z in v.items()})
    print("TDA + PCA minus PCA only, worked 3:50-4:00:", {k: {a: round(b, 3) for a, b in v.items()} for k, v in report["tda_vs_pca_worked"].items()})
    print(pd.DataFrame(report["earnings_calendars"]).T.round(2).to_string())
    pd.DataFrame(series).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
