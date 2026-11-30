"""s24. Does the late-day move bounce back harder over a weekend or holiday?

The book holds from 3:50 pm to the next open. On a Friday that hold is 66 hours instead of
18, with two days of news in between. Design fixed before results (Nov 29, 2026):

  Nights   weeknight (next session is the next calendar day), weekend (3 calendar days),
           holiday gap (2 or 4+ calendar days).
  1  The main books (TDA and PCA hedge, reporters left out; study 23) by night type:
     profit per day, risk per day, and profit per unit of risk.
  2  Giveback: each day, regress every stock's 3:50-to-open move on its 3:50 signal, both
     relative to its TDA peer group. Minus the slope = the share of the late move given back
     overnight. Averaged by night type, for all stocks and for the largest moves (the fifth of
     stocks with the biggest late moves that day, either way).
  3  The whole Friday move, not just the late part: signal = move from the previous close to
     3:50 relative to peers. Does it reverse by Monday's open, and by Monday's close?
     (On weeknights study 9 found the early part of the day does not reverse.)

    conda run -n tda python equity/studies/s24_weekends.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots, signals

STUDY = "s24_weekends"


def night_type(dates_all, t):
    gap = (dates_all[t + 1] - dates_all[t]).days
    return "weeknight" if gap == 1 else ("weekend" if gap == 3 and dates_all[t].dayofweek == 4 else "holiday gap")


def slope(x, y, least=20):
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < least:
        return np.nan
    x, y = x[ok] - x[ok].mean(), y[ok] - y[ok].mean()
    return float(x @ y / (x @ x))


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, days, dates = ctx.panel, ctx.days, ctx.dates
    out = plots.folder(STUDY)
    tonight, _, _ = late_day.earnings_nights(ctx)
    kind = pd.Series([night_type(p.dates, t) for t in days], index=dates)
    report = {"nights": kind.value_counts().to_dict()}

    # 1. books by night type
    rows = []
    for hedge, k in (("TDA", 0), ("PCA", 15)):
        r = late_day.daily_returns(ctx, late_day.holdings(ctx, hedge, k, exclude=tonight))
        for night in ("weeknight", "weekend", "holiday gap"):
            for period, sel in (("2017-2026", np.ones(len(r), bool)), ("before 2024", dates < data.SPLIT), ("2024 on", dates >= data.SPLIT)):
                x = r[(kind == night).to_numpy() & sel]
                lo, hi = evaluate.mean_ci(x.to_numpy(), block=12)[1:]
                rows.append({"hedge": hedge, "night": night, "period": period, "days": len(x), "bps_per_day": x.mean() * 1e4,
                             "bps_low": lo * 1e4, "bps_high": hi * 1e4, "vol_bps_per_day": x.std() * 1e4,
                             "profit_per_unit_risk": x.mean() / x.std()})
    one = pd.DataFrame(rows)
    one.to_csv(out / "books_by_night.csv", index=False)
    print(one[one.period == "2017-2026"].round(3).to_string(index=False), flush=True)

    # 2. giveback by night type, peer-relative, all stocks and the largest moves
    n = p.returns.shape[1]
    spy_gap = np.r_[p.market_open[1:] / p.market_close[:-1] - 1, np.nan]
    spy_move = (p.market_close / ctx.intraday["spy_price_10"]) * (1 + spy_gap) - 1
    move = ctx.outcome - ctx.beta * spy_move[:, None]
    whole = ctx.intraday["price_10"] / np.vstack([np.full((1, n), np.nan), p.close_raw[:-1]]) - 1   # previous close to 3:50 (raw; splits are rare, filtered below)
    to_close = np.vstack([p.close_adj[1:] / p.close_adj[:-1], np.full((1, n), np.nan)]) * (p.close_raw / ctx.intraday["price_10"]) - 1  # 3:50 to the next close
    rows = []
    for t, night in zip(days, kind):
        ok = (ctx.group[t] >= 0) & ~tonight[t]
        sig = np.where(ok, signals.minus_group_mean(np.where(ok, ctx.signal[t], np.nan), ctx.group[t]), np.nan)
        nxt = np.where(ok, signals.minus_group_mean(np.where(ok, move[t], np.nan), ctx.group[t]), np.nan)
        big = np.abs(sig) >= np.nanquantile(np.abs(sig), 0.8) if np.isfinite(sig).sum() > 20 else np.zeros(n, bool)
        w = np.where(ok & (np.abs(whole[t]) < 0.25), whole[t], np.nan)        # a split day would look like a huge move
        w_rel = signals.minus_group_mean(w, ctx.group[t])
        nc = np.where(ok, signals.minus_group_mean(np.where(ok, to_close[t], np.nan), ctx.group[t]), np.nan)
        rows.append({"date": p.dates[t], "night": night, "giveback_all": -slope(sig, nxt), "giveback_largest_fifth": -slope(np.where(big, sig, np.nan), np.where(big, nxt, np.nan), least=10),
                     "giveback_whole_move_by_open": -slope(w_rel, nxt), "giveback_whole_move_by_next_close": -slope(w_rel, nc),
                     "giveback_late_move_by_next_close": -slope(sig, nc)})
    g = pd.DataFrame(rows).set_index("date")
    summary = []
    for night in ("weeknight", "weekend", "holiday gap"):
        part = g[g.night == night]
        row = {"night": night, "days": len(part)}
        for col in [c for c in g.columns if c.startswith("giveback")]:
            m, lo, hi = evaluate.mean_ci(part[col].dropna().to_numpy(), block=12)
            row.update({col: m, f"{col}_low": lo, f"{col}_high": hi})
        summary.append(row)
    two = pd.DataFrame(summary)
    two.to_csv(out / "giveback_by_night.csv", index=False)
    print(two.round(3).T.to_string(), flush=True)
    wk, we = g[g.night == "weeknight"].giveback_all.dropna(), g[g.night == "weekend"].giveback_all.dropna()
    diff = np.mean(we) - np.mean(wk)
    boot = [np.mean(np.random.default_rng(i).choice(we.to_numpy(), len(we))) - np.mean(np.random.default_rng(i + 999).choice(wk.to_numpy(), len(wk))) for i in range(2000)]
    report["weekend_minus_weeknight_giveback"] = [float(diff), *map(float, np.quantile(boot, [0.025, 0.975]))]
    print("weekend minus weeknight giveback:", report["weekend_minus_weeknight_giveback"])
    (out / "report.json").write_text(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
