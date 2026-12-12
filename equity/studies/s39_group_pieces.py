"""s39. Which co-movement should the TDA groups follow? Groups built from other pieces of each stock's return.

The groups have always come from 252 days of close-to-close returns. But the book holds overnight, it bets
against the late part of the day's move, and its other half already hedges 15 principal components. Each of
those suggests a different map of who moves with whom. Same TDA groups (H0 single linkage with persistence
selection, smallest group 2, rebuilt every day from the past 252 days, SPY's matching piece removed), built from:

  daily       close-to-close returns: the recommended book (studies 21-38)
  overnight   close -> next open (daily bars), the part of the day the book is held
  late move   the signal itself, log(3:50 price / average price since the open), with SPY's own late move
              removed: stocks whose late moves go together. Available from early 2018 (intraday data start 2017)
  leftover    close-to-close returns after removing 15 principal components: what the PCA half cannot see

The nearest-peer weight of the TDA half is taken from each variant's own correlations.

Data to December 4, 2026; results on early 2018 - November 9, 2026, the days on which every variant has groups.
The book is sold at the official opening-auction price (study 36).

Design fixed before results:
  Tests (fast timing), Bonferroni 3: the recommended blend with each variant's TDA half in place of the daily
      one, minus the recommended blend. 60-day blocks, 2,000 draws.
  Reported without tests: each TDA half alone, its correlation with the PCA half, the same at the ten-minute
      timing; the groups' sizes and how many of the daily groups' same-group pairs each variant keeps.

    conda run -n tda python equity/studies/s39_group_pieces.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import clusters, data, evaluate, factors, late_day, plots, signals
from s26_recommended import bar_prices
from s33_day_night import diff_test

STUDY = "s39_group_pieces"
WINDOW = 252


def piece_groups(ctx, name, series, market):
    """Days x stocks TDA groups from `series` (days x stocks) with SPY's `market` piece removed, and each
    stock's correlation with its nearest other stock in the same geometry. Cached."""
    cache = plots.RESULTS / "_cache" / f"groups_{name}_{data.LATEST}.npz"
    if cache.exists():
        s = np.load(cache)
        return s["group"], s["nearest"]
    p = ctx.panel
    group = np.full(p.returns.shape, signals.NOT_USED)
    nearest = np.full(p.returns.shape, np.nan)
    for t in ctx.days:
        cols = p.eligible(t)
        hist, mkt = series[t - WINDOW:t, cols], market[t - WINDOW:t]
        if np.isnan(mkt).mean() > 0.05 or np.isnan(hist).mean() > 0.05:
            continue                                                    # this piece has no full history yet
        geo = factors.geometry(np.nan_to_num(hist), np.nan_to_num(mkt))
        if name == "leftover":
            load = factors.principal_directions(geo, 15)
            resid = geo.residual - geo.residual @ np.linalg.pinv(load.T) @ load.T
            geo = factors.geometry(resid, np.nan_to_num(mkt))
        group[t, cols] = clusters.hdbscan_labels(geo.distance, min_cluster_size=2, min_samples=1)
        nearest[t, cols] = (geo.corr - 2 * np.eye(len(cols))).max(axis=1)
    np.savez(cache, group=group, nearest=nearest)
    return group, nearest


def nearest_rank_weight(ctx, group, nearest):
    """0.5..1.5 by the rank of each grouped stock's nearest-peer correlation (as late_day.nearest_peer_weight)."""
    out = np.ones(group.shape)
    for t in ctx.days:
        ok = np.isfinite(nearest[t]) & (group[t] >= 0)
        if ok.sum() > 2:
            out[t, ok] = 1 + late_day.centred_ranks(nearest[t, ok])
    return out


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    fast, nxt = late_day.official_outcomes(ctx)
    ctx = dataclasses.replace(ctx, outcome=fast)
    p, dates, days = ctx.panel, ctx.dates, ctx.days
    out = plots.folder(STUDY)
    n = p.returns.shape[1]
    lag = lambda a: np.vstack([np.full((1, n), np.nan), a[:-1]])
    night = np.log(p.open_adj / lag(p.close_adj))
    spy_night = np.log(p.market_open / np.r_[np.nan, p.market_close[:-1]])
    night = np.where(lag(data.corporate_actions(p).astype(float)) > 0, spy_night[:, None], night)   # as load_panel does
    spy_late = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])

    variants = {"daily": (ctx.group, None)}
    for name, series, market in (("overnight", night, spy_night), ("late move", ctx.signal, spy_late),
                                 ("leftover", p.returns, p.market)):
        g, near = piece_groups(ctx, name.replace(" ", "_"), series, market)
        variants[name] = (np.where(ctx.group == signals.NOT_USED, signals.NOT_USED, g), near)
    common = np.ones(len(days), bool)
    for g, _ in variants.values():
        common &= (g[days] >= 0).any(axis=1)
    seen = np.asarray(dates < data.FIRST_UNSEEN) & common
    unseen = np.asarray(dates >= data.FIRST_UNSEEN) & common
    early = np.asarray(dates < data.SPLIT)

    tonight, _, _ = late_day.earnings_nights(ctx)
    avg_340, _ = bar_prices(ctx)
    s340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    ten = (p.close_raw / avg_340) * (1 + nxt) - 1
    report = {"period": {"first": str(dates[common][0].date()), "seen_days": int(seen.sum()), "unseen_days": int(unseen.sum())},
              "groups": {}, "books": {}, "tests": {}}
    ret = {}
    for timing, sig, o in (("fast", None, fast), ("ten-minute", s340, ten)):
        pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight, signal=sig)
        ret[(timing, "PCA only")] = pd.Series(np.nansum(pca[days] * o[days], axis=1), index=dates)
        for name, (g, near) in variants.items():
            c = dataclasses.replace(ctx, group=g)
            w = late_day.nearest_peer_weight(ctx) if name == "daily" else nearest_rank_weight(ctx, g, near)
            tda = late_day.holdings(c, "TDA", exclude=tonight, signal=sig, weight=w)
            ret[(timing, f"{name} TDA half alone")] = pd.Series(np.nansum(tda[days] * o[days], axis=1), index=dates)
            ret[(timing, f"{name} + PCA")] = pd.Series(np.nansum(late_day.blend(tda, pca)[days] * o[days], axis=1), index=dates)
    for (timing, book), r in ret.items():
        sh, lo, hi = evaluate.sharpe_ci(r[seen].to_numpy())
        report["books"][f"{timing} | {book}"] = {
            "sharpe": sh, "low": lo, "high": hi, "bps_per_day": float(r[seen].mean() * 1e4),
            "before_2024": evaluate.sharpe(r[seen & early]), "from_2024": evaluate.sharpe(r[seen & ~early]),
            "unseen_bps_per_day": float(r[unseen].mean() * 1e4),
            "corr_with_pca_half": float(r[seen].corr(ret[(timing, "PCA only")][seen])) if "alone" in book else None}
    S = lambda k: ret[k][seen].to_numpy()
    for name in ("overnight", "late move", "leftover"):
        t = diff_test(S(("fast", f"{name} + PCA")), S(("fast", "daily + PCA")), 3)
        t["before_2024"] = evaluate.sharpe(S(("fast", f"{name} + PCA"))[early[seen]]) - evaluate.sharpe(S(("fast", "daily + PCA"))[early[seen]])
        t["from_2024"] = evaluate.sharpe(S(("fast", f"{name} + PCA"))[~early[seen]]) - evaluate.sharpe(S(("fast", "daily + PCA"))[~early[seen]])
        report["tests"][f"fast, {name} groups in the blend minus daily groups"] = t

    base = variants["daily"][0]
    for name, (g, _) in variants.items():
        sizes, kept, grouped = [], [], []
        for t in days[common][::21]:
            lab = g[t][g[t] != signals.NOT_USED]
            _, counts = np.unique(lab[lab >= 0], return_counts=True)
            sizes += counts.tolist()
            grouped.append((lab >= 0).mean())
            a, b = clusters.same_group(base[t][base[t] != signals.NOT_USED]), clusters.same_group(lab)
            kept.append((a & b).sum() / max(a.sum(), 1))
        report["groups"][name] = {"median_size": float(np.median(sizes)), "largest_median": float(np.quantile(sizes, 0.99)),
                                  "grouped_pct": float(100 * np.mean(grouped)), "daily_pairs_kept_pct": float(100 * np.mean(kept))}

    print(json.dumps(report["period"]))
    print(pd.DataFrame(report["groups"]).T.round(1).to_string())
    print(pd.DataFrame(report["books"]).T.round(2).to_string())
    print(pd.DataFrame(report["tests"]).T.round(3).to_string())
    pd.DataFrame({f"{a} | {b}": v for (a, b), v in ret.items()}).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
