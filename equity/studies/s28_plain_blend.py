"""s28. Is the blend gain TDA's, or would any return-based peer groups give it?

Study 26's recommended book is half a TDA-group book + half a PCA-15 book. Study 11 found plain
average-linkage groups tie TDA groups as a single hedge, but the blend was never run with plain
groups. Here the TDA half is replaced by a plain half, everything else unchanged.

Design (fixed before results):
  Plain groups  average linkage on the same 252-day SPY-removed correlation distances, rebuilt
                daily, groups of one dropped, same eligible stocks as TDA.
                Main: cut into 100 groups (study 11's competitor, unchanged).
                Check: cut each day so the number of stocks with a peer is closest to TDA's that day.
  Plain half    same as the TDA half: neutral inside every group + SPY, 1/variance weights times
                the nearest-peer multiplier (ranked among that half's grouped stocks), reporters out.
  Book          50/50 with the PCA-15 half, rescaled to $1 gross.
  Main score    Sharpe difference, recommended (TDA + PCA) minus plain + PCA, 2017 - November 9, 2026,
                fast timing (3:50 signal and fill); the ten-minute timing (3:40 signal, filled at the
                3:40-3:50 average) is also reported.

    conda run -n tda python equity/studies/s28_plain_blend.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cut_tree

from tdaeq import clusters, data, evaluate, factors, late_day, plots, signals
from tdaeq.data import MIN_HISTORY
from s26_recommended import bar_prices

STUDY = "s28_plain_blend"
CUTS = range(20, 200)        # candidate group counts for the matched check


def plain_groups(ctx):
    """Days x stocks average-linkage labels: (cut at 100, cut matched to TDA's grouped count). Cached."""
    cache = plots.RESULTS / "_cache" / f"plain_groups_daily_{data.LATEST}.npz"
    if cache.exists():
        s = np.load(cache)
        return s["fixed"], s["matched"]
    p = ctx.panel
    fixed = np.full(ctx.group.shape, signals.NOT_USED)
    matched = np.full(ctx.group.shape, signals.NOT_USED)
    for t in range(MIN_HISTORY, len(p.dates)):
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - late_day.WINDOW:t, cols], p.market[t - late_day.WINDOW:t])
        tree = clusters.tree(geo.distance, "average")
        ks = [k for k in CUTS if k < len(cols)]
        cuts = cut_tree(tree, n_clusters=ks)
        labels = {k: signals.drop_singletons(cuts[:, i]) for i, k in enumerate(ks)}
        fixed[t, cols] = labels[100]
        target = (ctx.group[t, cols] >= 0).sum()
        best = min(ks, key=lambda k: abs((labels[k] >= 0).sum() - target))
        matched[t, cols] = labels[best]
    used = ctx.group == signals.NOT_USED
    fixed[used], matched[used] = signals.NOT_USED, signals.NOT_USED
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache, fixed=fixed, matched=matched)
    return fixed, matched


def nearest_weight(ctx, group):
    """late_day.nearest_peer_weight, but ranked among the stocks grouped by `group`."""
    late_day.nearest_peer_weight(ctx)                       # makes sure the cache exists
    nearest = np.load(plots.RESULTS / "_cache" / f"nearest_peer_{data.LATEST}.npy")
    out = np.ones(nearest.shape)
    for t in ctx.days:
        ok = np.isfinite(nearest[t]) & (group[t] >= 0)
        if ok.sum() > 2:
            out[t, ok] = 1 + late_day.centred_ranks(nearest[t, ok])
    return out


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    dates, days = ctx.dates, ctx.days
    seen, unseen = dates < data.FIRST_UNSEEN, dates >= data.FIRST_UNSEEN
    out = plots.folder(STUDY)
    fixed, matched = plain_groups(ctx)
    tonight, _, _ = late_day.earnings_nights(ctx)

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
        pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight, signal=signal)
        halves = {"TDA": ctx.group, "plain 100": fixed, "plain matched": matched}
        books = {"PCA half alone": pca}
        for name, group in halves.items():
            c = dataclasses.replace(ctx, group=group)
            half = late_day.holdings(c, "TDA", exclude=tonight, signal=signal, weight=nearest_weight(ctx, group))
            books[f"{name} half alone"] = half
            books[f"{name} + PCA"] = late_day.blend(half, pca)
        r = {k: ret(h) for k, h in books.items()}
        rows = {}
        for k, s in r.items():
            x = s[seen].to_numpy()
            sh, lo, hi = evaluate.sharpe_ci(x)
            rows[k] = {"sharpe": sh, "low": lo, "high": hi,
                       "before_2024": evaluate.sharpe(x[dates[seen] < data.SPLIT]),
                       "from_2024": evaluate.sharpe(x[dates[seen] >= data.SPLIT]),
                       "bps_per_day": x.mean() * 1e4, "unseen_bps_per_day": s[unseen].mean() * 1e4,
                       "stocks_held_median": float(np.median((books[k][days][seen] != 0).sum(axis=1)))}
        diff = lambda a, b: evaluate.sharpe_difference_ci(r[a][seen].to_numpy(), r[b][seen].to_numpy())
        split = lambda a, b, m: evaluate.sharpe(r[a][seen][m].to_numpy()) - evaluate.sharpe(r[b][seen][m].to_numpy())
        early = dates[seen] < data.SPLIT
        comparisons = {}
        for a, b in [("TDA + PCA", "plain 100 + PCA"), ("TDA + PCA", "plain matched + PCA"),
                     ("TDA + PCA", "PCA half alone"), ("plain 100 + PCA", "PCA half alone"),
                     ("plain matched + PCA", "PCA half alone"), ("TDA half alone", "plain 100 half alone"),
                     ("TDA half alone", "plain matched half alone")]:
            d, lo, hi = diff(a, b)
            comparisons[f"{a} minus {b}"] = {"diff": d, "low": lo, "high": hi,
                                             "before_2024": split(a, b, early), "from_2024": split(a, b, ~early)}
        corr = {f"{k} half vs PCA half": float(r[f"{k} half alone"].corr(r["PCA half alone"])) for k in halves}
        corr["TDA half vs plain 100 half"] = float(r["TDA half alone"].corr(r["plain 100 half alone"]))
        corr["TDA half vs plain matched half"] = float(r["TDA half alone"].corr(r["plain matched half alone"]))
        corr["TDA+PCA vs plain 100+PCA"] = float(r["TDA + PCA"].corr(r["plain 100 + PCA"]))
        report[timing] = {"books": rows, "comparisons": comparisons, "daily_return_correlations": corr}
        series.update({f"{timing} | {k}": v for k, v in r.items()})
        print(timing)
        print(pd.DataFrame(rows).T.round(2).to_string())
        print(pd.DataFrame(comparisons).T.round(2).to_string())
        print(json.dumps(corr, indent=1, default=lambda v: round(v, 3)), flush=True)

    t = (ctx.group[days] >= 0).sum(axis=1), (fixed[days] >= 0).sum(axis=1), (matched[days] >= 0).sum(axis=1)
    g = lambda lab: np.median([len(np.unique(row[row >= 0])) for row in lab[days]])
    report["group_shapes_median"] = {"grouped_stocks": {"TDA": float(np.median(t[0])), "plain 100": float(np.median(t[1])), "plain matched": float(np.median(t[2]))},
                                     "groups": {"TDA": g(ctx.group), "plain 100": g(fixed), "plain matched": g(matched)}}
    print(json.dumps(report["group_shapes_median"], indent=1, default=float))
    pd.DataFrame(series).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
