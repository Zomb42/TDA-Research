"""s29. One regression instead of two halves: TDA groups and principal components in the same equation.

The recommended book (study 26) builds two books, each from its own regression (TDA groups + SPY beta;
PCA-15 + SPY beta + cash), and adds them 50/50. Here a single book is neutral to everything at once:

  columns  cash, SPY beta, top K principal components, one 0/1 column per TDA group
  stocks   every eligible stock; stocks with no peer have no group column, so they are hedged by the
           components only; grouped stocks are also dollar-neutral inside their group
  signal   3:50 (or 3:40) late move, ranked once across all the day's stocks
  weights  1/variance times the nearest-peer multiplier (1 for stocks with no peer); reporters out

Design fixed before results. Main test: joint K = 15 minus the recommended blend, fast timing,
2017 - November 9, 2026. Checks: K = 5 and 10, no multiplier, grouped stocks only. Study 22's
"TDA groups + PCA 5" (3.56 against 3.24) was this idea on the old book.

    conda run -n tda python equity/studies/s29_joint_regression.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, factors, late_day, plots, portfolio, signals
from s26_recommended import bar_prices

STUDY = "s29_joint_regression"


def joint(ctx, k, exclude, signal=None, weight=None, grouped_only=False):
    signal = ctx.signal if signal is None else signal
    held = np.zeros(ctx.outcome.shape)
    for t in ctx.days:
        ok = ((ctx.group[t] != signals.NOT_USED) & np.isfinite(signal[t]) & np.isfinite(ctx.sigma[t])
              & np.isfinite(ctx.outcome[t]) & ~exclude[t])
        labels, counts = np.unique(ctx.group[t, ok & (ctx.group[t] >= 0)], return_counts=True)
        has_peer = np.isin(ctx.group[t], labels[counts >= 2])            # exclusions can leave a group of one
        if grouped_only:
            ok &= has_peer
        st = np.flatnonzero(ok)
        if len(st) < 30:
            continue
        g = np.where(has_peer[st], ctx.group[t, st], -1)
        groups = factors.group_exposures(g[g >= 0], ctx.beta[t, st][g >= 0])[:, :-1] if (g >= 0).any() else None
        parts = [ctx.beta[t, st, None], ctx.loadings[t, st, :min(k, len(st) // 3)].astype(float)]
        if groups is not None:
            ind = np.zeros((len(st), groups.shape[1]))
            ind[g >= 0] = groups
            parts.append(ind)
        if (g < 0).any():                    # cash column only if some stock has no group (else the groups already span it)
            parts.insert(0, np.ones((len(st), 1)))
        x = np.hstack(parts)
        s = late_day.centred_ranks(signal[t, st])
        w = 1 / ctx.sigma[t, st] ** 2 * (1 if weight is None else weight[t, st])
        held[t, st], _ = portfolio.neutral_book(s, x, w)
    return held


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    dates, days = ctx.dates, ctx.days
    seen, unseen = dates < data.FIRST_UNSEEN, dates >= data.FIRST_UNSEEN
    early = dates[seen] < data.SPLIT
    out = plots.folder(STUDY)
    tonight, _, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)

    p = ctx.panel
    n = p.returns.shape[1]
    nxt = np.vstack([p.open_adj[1:] / p.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    avg_340, _ = bar_prices(ctx)
    signal_340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    timings = {"fast (3:50 / 3:50)": (None, ctx.outcome),
               "ten minutes (3:40 / 3:40-3:50 average)": (signal_340, (p.close_raw / avg_340) * (1 + nxt) - 1)}

    report, series = {}, {}
    for timing, (signal, outcome) in timings.items():
        ret = lambda h: pd.Series(np.nansum(h[days] * outcome[days], axis=1), index=dates)
        books = {"recommended blend": late_day.recommended(ctx, signal=signal, late_volume=False),
                 "PCA 15 alone": late_day.holdings(ctx, "PCA", 15, exclude=tonight, signal=signal),
                 "joint K=15": joint(ctx, 15, tonight, signal, near),
                 "joint K=10": joint(ctx, 10, tonight, signal, near),
                 "joint K=5": joint(ctx, 5, tonight, signal, near),
                 "joint K=15, no multiplier": joint(ctx, 15, tonight, signal),
                 "joint K=15, grouped stocks only": joint(ctx, 15, tonight, signal, near, grouped_only=True)}
        r = {k: ret(h) for k, h in books.items()}
        rows = {}
        for k, s in r.items():
            x = s[seen].to_numpy()
            sh, lo, hi = evaluate.sharpe_ci(x)
            rows[k] = {"sharpe": sh, "low": lo, "high": hi, "before_2024": evaluate.sharpe(x[early]),
                       "from_2024": evaluate.sharpe(x[~early]), "bps_per_day": x.mean() * 1e4,
                       "unseen_bps_per_day": s[unseen].mean() * 1e4,
                       "stocks_held_median": float(np.median((books[k][days][seen] != 0).sum(axis=1))),
                       "return_corr_with_blend": float(s.corr(r["recommended blend"]))}
        comps = {}
        for a in [k for k in r if k.startswith("joint")]:
            for b in ("recommended blend", "PCA 15 alone"):
                d, lo, hi = evaluate.sharpe_difference_ci(r[a][seen].to_numpy(), r[b][seen].to_numpy())
                comps[f"{a} minus {b}"] = {"diff": d, "low": lo, "high": hi,
                                           "before_2024": rows[a]["before_2024"] - rows[b]["before_2024"],
                                           "from_2024": rows[a]["from_2024"] - rows[b]["from_2024"]}
        report[timing] = {"books": rows, "comparisons": comps}
        series.update({f"{timing} | {k}": v for k, v in r.items()})
        print(timing)
        print(pd.DataFrame(rows).T.round(2).to_string())
        print(pd.DataFrame(comps).T.round(2).to_string(), flush=True)
    pd.DataFrame(series).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
