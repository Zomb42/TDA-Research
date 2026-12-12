"""s26. The recommended late-day book, in full: returns, risk, fees, capacity, the 12 trading
days after November 9, 2026 that no earlier study saw, and how much time the trade can be given.

The book (tdaeq.late_day.recommended):
  Signal   log(last trade / average traded price since the open), ranked within the day
  Book     half the TDA book (neutral inside each TDA peer group; 1/variance weights multiplied
           by 0.5-1.5 according to how close each stock's nearest peer is, study 27) + half the
           PCA-15 book (neutral to the top 15 principal components; 1/variance weights); both
           cash and SPY neutral, groups and components rebuilt daily from 252 days; holdings
           added and rescaled to $1 gross; stocks reporting earnings that night left out
  Exit     the next opening auction
  Size     constant (study 25); a volatility-targeted version is shown for risk

Three timings (the 50/50 split and the timings were fixed before results):
  "3:50 / 3:50"         signal at 3:50, filled at the 3:50 price (assumed at the midpoint; study 21)
  "3:40 / 3:50"         signal at 3:40, filled at the 3:50 price: ten minutes to prepare
  "3:40 / 3:40-3:50"    signal at 3:40, filled at the average traded price from 3:40 to 3:50:
                        the orders are worked over ten minutes

Money: $10M capital at 10x = $100M gross; per-share fee scenarios plus the SEC fee.

    conda run -n tda python equity/studies/s26_recommended.py
"""
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots

STUDY = "s26_recommended"
CAPITAL, LEVERAGE, SEC = 10e6, 10, 20.60e-6
CENTS = (0, 0.1, 0.2, 0.3, 0.5, 1.0)


def bar_prices(ctx):
    """Days x stocks: average traded price 3:40-3:50 pm, and dollars traded 3:50-4:00 pm. Cached."""
    cache = plots.RESULTS / "_cache" / f"bars_late_{data.LATEST_INTRADAY}.npz"
    if cache.exists():
        s = np.load(cache)
        return s["avg_340_350"], s["dollars_350_400"]
    p = ctx.panel
    avg, dollars = np.full(ctx.outcome.shape, np.nan), np.full(ctx.outcome.shape, np.nan)
    col = {s: i for i, s in enumerate(p.symbols)}
    row = {str(d.date()): t for t, d in enumerate(p.dates)}
    for path in sorted((data.dataset_folder(data.LATEST_INTRADAY) / "raw" / "last_half_hour").glob("*.json.gz")):
        day = json.load(gzip.open(path))
        if day["date"] not in row:
            continue
        t = row[day["date"]]
        close = pd.Timestamp(f"{day['date']} {day['close']}", tz="America/New_York").tz_convert("UTC")
        for symbol, bars in day["bars"].items():
            if symbol not in col:
                continue
            for b in bars:
                minutes = round((pd.Timestamp(b["t"]) - close).total_seconds() / 60)
                if minutes == -20:
                    avg[t, col[symbol]] = b["vw"]
                elif minutes == -10:
                    dollars[t, col[symbol]] = b["v"] * b["vw"]
    np.savez(cache, avg_340_350=avg, dollars_350_400=dollars)
    return avg, dollars


def describe(ctx, held, outcome, entry, seen, unseen):
    """Everything reported for one version."""
    dates, days = ctx.dates, ctx.days
    r = pd.Series(np.nansum(held[days] * outcome[days], axis=1), index=dates)
    x = r[seen].to_numpy()
    s, lo, hi = evaluate.sharpe_ci(x)
    perf = evaluate.performance(LEVERAGE * x)
    per_dollar = pd.Series([(np.abs(held[t]) / np.where(held[t] != 0, entry[t], np.inf)).sum() for t in days], index=dates)
    fees = {}
    for c in CENTS:
        net = r - (2 * per_dollar * c / 100 + SEC if c else 0)
        fees[f"{c}c"] = evaluate.performance(LEVERAGE * net[seen].to_numpy())["cagr_pct"]
    vol = np.sqrt((r.shift(1) ** 2).ewm(halflife=20, min_periods=20).mean())
    m = (1 / vol).fillna(1.0)
    m = (m / m.shift(1).rolling(252, min_periods=60).mean().fillna(m.iloc[:252].mean())).clip(upper=2.5)
    vt = (m * r)[seen]
    return r, {
        "sharpe": s, "low": lo, "high": hi,
        "before_2024": evaluate.sharpe(x[dates[seen] < data.SPLIT]), "from_2024": evaluate.sharpe(x[dates[seen] >= data.SPLIT]),
        "bps_per_day": x.mean() * 1e4, "pct_per_year_10x": perf["cagr_pct"], "vol_pct_10x": perf["vol_pct"],
        "max_drawdown_pct_10x": perf["max_drawdown_pct"], "worst_day_pct_10x": 10 * x.min() * 100, "worst_day": str(r[seen].idxmin().date()),
        "share_of_profit_from_2020": float(r[seen][dates[seen].year == 2020].sum() / x.sum()),
        "typical_share_price": float(1 / per_dollar[seen].mean()), "breakeven_cents": float((x.mean() - SEC) / (2 * per_dollar[seen].mean()) * 100),
        "pct_per_year_10x_after_fee": fees,
        "vol_target_sharpe": evaluate.sharpe(vt.to_numpy()), "vol_target_worst_day_pct_10x": 10 * vt.min() * 100,
        "unseen_bps_per_day": float(r[unseen].mean() * 1e4), "unseen_positive_days": int((r[unseen] > 0).sum()),
        "unseen_days": int(unseen.sum()),
        "yearly_pct_10x": {int(y): v for y, v in (1 + LEVERAGE * r[seen]).groupby(dates[seen].year).prod().sub(1).mul(100).items()}}


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    dates, days = ctx.dates, ctx.days
    out = plots.folder(STUDY)
    seen, unseen = dates < data.FIRST_UNSEEN, dates >= data.FIRST_UNSEEN
    p = ctx.panel
    n = p.returns.shape[1]
    nxt = np.vstack([p.open_adj[1:] / p.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    from_price = lambda price: (p.close_raw / price) * (1 + nxt) - 1
    avg_340, dollars = bar_prices(ctx)
    signal_340 = np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"])
    held_350 = late_day.recommended(ctx, late_volume=False)
    held_340 = late_day.recommended(ctx, signal=np.where(np.isfinite(avg_340), signal_340, np.nan), late_volume=False)   # same stocks for both 3:40 fills
    versions = {"3:50 signal / 3:50 fill": (held_350, ctx.outcome, ctx.intraday["price_10"]),
                "3:40 signal / 3:50 fill": (held_340, ctx.outcome, ctx.intraday["price_10"]),
                "3:40 signal / 3:40-3:50 average fill": (held_340, from_price(avg_340), avg_340)}
    report, series = {}, {}
    for name, (held, outcome, entry) in versions.items():
        series[name], report[name] = describe(ctx, held, outcome, entry, seen, unseen)
        print(name, json.dumps({k: v for k, v in report[name].items() if k != "yearly_pct_10x"}, default=lambda v: round(float(v), 3)), flush=True)
    a, b = series["3:50 signal / 3:50 fill"][seen].to_numpy(), series["3:40 signal / 3:40-3:50 average fill"][seen].to_numpy()
    report["slow_minus_fast"] = evaluate.sharpe_difference_ci(b, a)

    # checks on the main version
    tonight, _, _ = late_day.earnings_nights(ctx)
    tda_w = late_day.holdings(ctx, "TDA", exclude=tonight, weight=late_day.nearest_peer_weight(ctx))
    tda = late_day.holdings(ctx, "TDA", exclude=tonight)
    pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight)
    s_ = lambda h: evaluate.sharpe(late_day.daily_returns(ctx, h)[seen].to_numpy())
    report["checks"] = {"without nearest-peer weighting (study 26 before study 27)": s_(late_day.blend(tda, pca)),
                        "TDA half alone": s_(tda_w), "PCA half alone": s_(pca),
                        "corr_TDA_and_PCA_halves": float(late_day.daily_returns(ctx, tda_w).corr(late_day.daily_returns(ctx, pca))),
                        "reporters kept": s_(late_day.blend(late_day.holdings(ctx, "TDA", weight=late_day.nearest_peer_weight(ctx)), late_day.holdings(ctx, "PCA", 15)))}
    for w in (0.2, 0.3, 0.5, 0.7):
        report["checks"][f"TDA share {w}"] = s_(late_day.blend(tda_w, pca, w))
    pos = np.abs(held_350) * CAPITAL * LEVERAGE
    share = (pos / dollars)[(pos > 0) & np.isfinite(dollars)]
    report["capacity_100m_gross"] = {"stocks_held_median": float(np.median((held_350[days] != 0).sum(axis=1))),
                                     "median_position_dollars": float(np.median(pos[pos > 0])),
                                     "position_share_of_350_400_dollars_median": float(np.median(share)), "p95": float(np.quantile(share, 0.95))}
    report["unseen_by_day_bps"] = {str(d.date()): round(v * 1e4, 2) for d, v in series["3:50 signal / 3:50 fill"][unseen].items()}
    pd.DataFrame(series).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))
    print(json.dumps({k: report[k] for k in ("slow_minus_fast", "checks", "capacity_100m_gross")}, indent=1, default=lambda v: round(float(v), 3)))
    print(pd.DataFrame({k: v["yearly_pct_10x"] for k, v in report.items() if isinstance(v, dict) and "yearly_pct_10x" in v}).round(1).to_string())


if __name__ == "__main__":
    main()
