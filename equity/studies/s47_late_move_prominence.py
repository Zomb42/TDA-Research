"""s47. The late move as a landscape on the peer map: do moves that stand out reverse more than moves in a ridge?

Asked December 8 after studies 45-46 (rings, yearly or intraday, say nothing about which late moves fail to
reverse). Here the topology is of the day's late moves themselves, not of correlations: 0-dimensional persistence
of a function on a graph (the idea behind the ToMATo clustering method, used here on late moves instead of a density).

Each day at 3:50:
  Map: every stock linked to its 5 closest stocks (the same 252-day SPY-removed correlation distance as the groups;
      links kept if either stock picks the other).
  Height: the stock's late move with the market's taken out and scaled by its volatility,
      f = (signal - beta x SPY's signal) / sigma.
  Prominence (persistence): add stocks from the highest f down. A stock that arrives with no linked stock already
      present starts a new hill (a "peak": no linked stock moved further). When a stock joins two hills, the lower
      hill dies; its prominence is its peak height minus that stock's height (the best "pass" to a higher peak).
      The highest hill gets its height minus the lowest f. Done for up-moves (f) and down-moves (-f); each stock
      takes the value in its own direction; non-peaks get 0. Units: daily volatilities.
  Plain version: the stock's lead over its biggest-moving linked neighbour in the same direction (0 if any
      neighbour moved further). It picks the same peaks; only the size differs.
  Idea: an isolated spike is one stock's order pressure and should reverse; a move that is part of a connected
      ridge is shared news and may not.

Data to December 4, 2026; tests on 2017 - November 9, 2026; November 10 - December 3 reported on its own.

Design fixed before results:
  Primary test: the recommended book (fast, official open) with every position's weight multiplied by 0.5-1.5 by
      the day's rank of its prominence (ties share a rank), both halves, minus the recommended book. Sharpe
      difference, 60-day blocks, 2,000 draws (diff_test). Predicted > 0.
  Secondary (Bonferroni 3): (a) the same with the plain lead instead of prominence, minus the recommended book;
      (b) prominence-weighted minus plain-weighted; (c) day level, "isolation" = sum of prominences / sum of |f|
      (high: moves stand alone; low: they come in ridges), rank correlation with that night's return. Predicted > 0.
  Added after seeing the results (post hoc, no test): peaks against non-peaks of the same move size (fifths of |f|).
  Reported without tests: night return per dollar of the recommended book in peaks and non-peaks, and in thirds
      of prominence among peaks; share of the book's dollars in peaks; isolation by thirds; a plain day-level
      measure (share of the variance of f explained by the TDA groups) against the night return.

    conda run -n tda python equity/studies/s47_late_move_prominence.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from tdaeq import data, evaluate, factors, late_day, plots, signals
from s33_day_night import diff_test
from s45_day_arm_and_rings import corr_test

STUDY = "s47_late_move_prominence"
K, WINDOW, BLOCK = 5, 252, 60


def neighbours(distance, k=K):
    order = np.argsort(distance + np.eye(len(distance)) * 9, axis=1)[:, :k]
    adj = [set() for _ in range(len(distance))]
    for i, row in enumerate(order):
        for j in row:
            adj[i].add(int(j))
            adj[int(j)].add(i)
    return adj


def prominence(g, adj):
    """Superlevel-set persistence of g on the graph: prominence of each peak, 0 for non-peaks."""
    n = len(g)
    parent, top = np.arange(n), np.arange(n)
    present = np.zeros(n, bool)
    prom = np.zeros(n)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in np.argsort(-g):
        present[i] = True
        roots = {find(j) for j in adj[i] if present[j]}
        if roots:
            best = max(roots, key=lambda r: g[top[r]])
            for r in roots - {best}:
                prom[top[r]] = g[top[r]] - g[i]
                parent[r] = best
            parent[i] = best
    for r in {find(i) for i in range(n)}:                   # hills that never die
        prom[top[r]] = g[top[r]] - g.min()
    return prom


def lead(g, adj):
    best = np.array([max((g[j] for j in adj[i]), default=-np.inf) for i in range(len(g))])
    return np.maximum(g - best, 0)


def main():
    ctx = late_day.load()
    p = ctx.panel
    out = plots.folder(STUDY)
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    shape = ctx.outcome.shape
    prom, plain, height = np.full(shape, np.nan), np.full(shape, np.nan), np.full(shape, np.nan)
    day = []
    for t in ctx.days:
        cols = p.eligible(t)
        f = (ctx.signal[t, cols] - ctx.beta[t, cols] * spy_signal[t]) / ctx.sigma[t, cols]
        ok = np.isfinite(f)
        cols, f = cols[ok], f[ok]
        if len(cols) < 50:
            continue
        geo = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t])
        adj = neighbours(geo.distance)
        up, down = prominence(f, adj), prominence(-f, adj)
        pr = np.where(f > 0, up, down)
        ld = np.where(f > 0, lead(f, adj), lead(-f, adj))
        prom[t, cols], plain[t, cols], height[t, cols] = pr, ld, f
        g = ctx.group[t, cols]
        grouped = g >= 0
        fg = f[grouped]
        means = pd.Series(fg).groupby(g[grouped]).transform("mean").to_numpy()
        explained = 1 - ((fg - means) ** 2).sum() / ((fg - fg.mean()) ** 2).sum() if grouped.sum() > 10 else np.nan
        day.append({"date": p.dates[t], "isolation": pr.sum() / np.abs(f).sum(), "peaks_pct": 100 * float((pr > 0).mean()),
                    "explained_by_groups": explained})
    day = pd.DataFrame(day).set_index("date")

    def multiplier(x):
        m = np.ones(shape)
        for t in ctx.days:
            ok = np.isfinite(x[t])
            if ok.sum() > 2:
                m[t, ok] = 1 + late_day.centred_ranks_ties(x[t, ok])
        return m

    tonight, _, _ = late_day.earnings_nights(ctx)
    nearest = late_day.nearest_peer_weight(ctx)
    fast, _ = late_day.official_outcomes(ctx)
    daily = lambda h: pd.Series(np.nansum(h[ctx.days] * fast[ctx.days], axis=1), index=ctx.dates)
    held = late_day.recommended(ctx, late_volume=False)
    books = {"recommended": held}
    for name, x in (("prominence", prom), ("plain lead", plain)):
        m = multiplier(x)
        books[name] = late_day.blend(late_day.holdings(ctx, "TDA", exclude=tonight, weight=nearest * m),
                                     late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=m))
    ret = {k: daily(h) for k, h in books.items()}
    seen = ctx.dates < data.FIRST_UNSEEN
    early = ctx.dates < data.SPLIT
    report = {"books": {}}
    for k, r in ret.items():
        sh, lo, hi = evaluate.sharpe_ci(r[seen].to_numpy())
        report["books"][k] = {"sharpe": sh, "low": lo, "high": hi, "bps_per_day": 1e4 * float(r[seen].mean()),
                              "before_2024": evaluate.sharpe(r[seen & early]), "from_2024": evaluate.sharpe(r[seen & ~early]),
                              "unseen_bps_per_day": 1e4 * float(r[~seen].mean())}
    report["PRIMARY_prominence_weighted_minus_recommended"] = diff_test(ret["prominence"][seen].to_numpy(), ret["recommended"][seen].to_numpy(), 1)
    report["a_plain_weighted_minus_recommended"] = diff_test(ret["plain lead"][seen].to_numpy(), ret["recommended"][seen].to_numpy(), 3)
    report["b_prominence_minus_plain_weighted"] = diff_test(ret["prominence"][seen].to_numpy(), ret["plain lead"][seen].to_numpy(), 3)
    for key in ("PRIMARY_prominence_weighted_minus_recommended", "a_plain_weighted_minus_recommended", "b_prominence_minus_plain_weighted"):
        a, b = {"PRIMARY_prominence_weighted_minus_recommended": ("prominence", "recommended"),
                "a_plain_weighted_minus_recommended": ("plain lead", "recommended"),
                "b_prominence_minus_plain_weighted": ("prominence", "plain lead")}[key]
        report[key]["before_2024"] = evaluate.sharpe(ret[a][seen & early]) - evaluate.sharpe(ret[b][seen & early])
        report[key]["from_2024"] = evaluate.sharpe(ret[a][seen & ~early]) - evaluate.sharpe(ret[b][seen & ~early])
    report["correlation_prominence_vs_plain_among_peaks"] = float(pd.Series(prom[np.isfinite(prom) & (prom > 0)]).corr(
        pd.Series(plain[np.isfinite(prom) & (prom > 0)]), method="spearman"))

    # mechanism: per dollar in peaks and non-peaks
    rows = []
    for t in ctx.days:
        if p.dates[t] >= data.FIRST_UNSEEN:
            continue
        h, o, x = held[t], fast[t], prom[t]
        live = (h != 0) & np.isfinite(x)
        if live.sum() < 30:
            continue
        peaks = live & (x > 0)
        cut = np.quantile(x[peaks], [1 / 3, 2 / 3]) if peaks.sum() >= 6 else None
        row = {"date": p.dates[t], "gross_in_peaks_pct": 100 * np.abs(h[peaks]).sum() / np.abs(h[live]).sum()}
        groups = {"non-peaks": live & (x == 0), "peaks": peaks}
        if cut is not None:
            groups.update({"peaks, lowest third": peaks & (x <= cut[0]), "peaks, middle third": peaks & (x > cut[0]) & (x <= cut[1]),
                           "peaks, highest third": peaks & (x > cut[1])})
        for name, mask in groups.items():
            g = np.abs(h[mask]).sum()
            row[name] = np.nan_to_num(h[mask] * o[mask]).sum() / g if g > 0 else np.nan
        # post hoc (added after seeing the results above): is "peak" just "big move"? Held stocks split into fifths
        # by the size of the move |f|; inside each fifth, per-dollar night return of peaks minus non-peaks.
        size = np.abs(height[t])
        fifth = np.digitize(size, np.quantile(size[live], [0.2, 0.4, 0.6, 0.8]))
        gaps = []
        for b in range(5):
            inside = live & (fifth == b)
            row[f"size fifth {b + 1}"] = np.nan_to_num(h[inside] * o[inside]).sum() / np.abs(h[inside]).sum()
            row[f"peaks share, fifth {b + 1}"] = 100 * float((x[inside] > 0).mean())
            pk, npk = inside & (x > 0), inside & (x == 0)
            if np.abs(h[pk]).sum() > 0 and np.abs(h[npk]).sum() > 0:
                gaps.append(np.nan_to_num(h[pk] * o[pk]).sum() / np.abs(h[pk]).sum()
                            - np.nan_to_num(h[npk] * o[npk]).sum() / np.abs(h[npk]).sum())
        row["same_size_peak_minus_non_peak"] = np.mean(gaps) if gaps else np.nan
        rows.append(row)
    mech = pd.DataFrame(rows).set_index("date")
    report["per_dollar_bps"] = {k: dict(zip(("mean", "low", "high"), [1e4 * v for v in evaluate.mean_ci(mech[k].dropna().to_numpy(), BLOCK, 2000)]))
                                for k in ("non-peaks", "peaks", "peaks, lowest third", "peaks, middle third", "peaks, highest third")}
    report["per_dollar_bps"]["peaks_minus_non_peaks"] = dict(zip(("mean", "low", "high"),
                                                                 [1e4 * v for v in evaluate.mean_ci((mech.peaks - mech["non-peaks"]).dropna().to_numpy(), BLOCK, 2000)]))
    report["per_dollar_bps"]["highest_minus_lowest_third"] = dict(zip(("mean", "low", "high"),
        [1e4 * v for v in evaluate.mean_ci((mech["peaks, highest third"] - mech["peaks, lowest third"]).dropna().to_numpy(), BLOCK, 2000)]))
    report["gross_in_peaks_pct"] = float(mech.gross_in_peaks_pct.mean())
    report["post_hoc_same_size"] = {
        "peak_minus_non_peak_bps": dict(zip(("mean", "low", "high"), [1e4 * v for v in evaluate.mean_ci(
            mech.same_size_peak_minus_non_peak.dropna().to_numpy(), BLOCK, 2000)])),
        "per_dollar_bps_by_size_fifth": {b: dict(zip(("mean", "low", "high"), [1e4 * v for v in evaluate.mean_ci(
            mech[f"size fifth {b}"].dropna().to_numpy(), BLOCK, 2000)])) for b in range(1, 6)},
        "peaks_share_pct_by_size_fifth": {b: float(mech[f"peaks share, fifth {b}"].mean()) for b in range(1, 6)}}

    day["night"] = ret["recommended"].reindex(day.index)
    d = day[day.index < data.FIRST_UNSEEN]
    report["c_isolation_vs_night_return"] = corr_test(d.isolation.to_numpy(), d.night.to_numpy(), 1 - 0.05 / 3)
    report["plain_explained_by_groups_vs_night_return"] = corr_test(d.explained_by_groups.to_numpy(), d.night.to_numpy())
    thirds = pd.qcut(d.isolation, 3, labels=["ridge days (lowest isolation)", "middle", "isolated days (highest)"])
    report["night_bps_by_isolation_third"] = {str(k): {"isolation": float(g.isolation.mean()), "night_bps": 1e4 * float(g.night.mean()),
                                                       "losing_nights_pct": 100 * float((g.night < 0).mean())}
                                              for k, g in d.groupby(thirds, observed=True)}
    report["describe"] = {"peaks_pct_of_stocks": float(d.peaks_pct.mean()), "isolation_median": float(d.isolation.median()),
                          "explained_by_groups_median": float(d.explained_by_groups.median())}

    fig, ax = plt.subplots(figsize=(7, 3.8))
    names = ["non-peaks", "peaks, lowest third", "peaks, middle third", "peaks, highest third"]
    vals = [report["per_dollar_bps"][k] for k in names]
    x = np.arange(len(names))
    ax.bar(x, [v["mean"] for v in vals], width=0.6, color=plots.BLUE)
    ax.errorbar(x, [v["mean"] for v in vals], yerr=[[v["mean"] - v["low"] for v in vals], [v["high"] - v["mean"] for v in vals]],
                fmt="none", ecolor=plots.INK_SOFT, capsize=4, lw=1)
    ax.set_xticks(x, ["not a peak", "peak, low\nprominence", "peak, middle", "peak, high\nprominence"])
    ax.axhline(0, color=plots.AXIS, lw=1)
    ax.set_ylabel("night return, bps per dollar held")
    ax.set_title("Do late moves that stand out on the peer map reverse more?")
    plots.save(fig, STUDY, "per_dollar_by_prominence.png")

    day.to_csv(out / "daily.csv")
    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 4)))
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
