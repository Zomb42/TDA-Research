"""s38. Rings (H1) stock by stock: are stocks on a ring hedged worse by the TDA groups?

Study 1 found 2 to 5 rings per date that beat a market-plus-sectors world, and studies 7 and 27 used only
market-wide ring totals. A ring is a loop of stocks, each linked to the next, with no links across. The rings
that beat the scrambled data close at correlations of about 0.25-0.35: they are loops of groups around the
market. A stock on one is pulled two ways, towards neighbours that are not linked to each other. One H0
group can hedge only one of those directions; principal components can hedge both.

Data to December 4, 2026; results on 2017 - November 9 ("seen"), November 10 - December 3 reported on its own.
The book is sold at the official opening-auction price (study 36).

Design fixed before results (only ring counts and members on eight dates were looked at, no returns):

  Rings. Every trading day, the 252-day window of SPY-removed returns used for the groups. A ring counts if its
      lifetime beats the market-plus-sectors ceiling of study 1 (the longest ring in 20 scrambled copies that
      keep each stock's link to SPY and to its sector). The ceiling is recomputed every 21 trading days and
      used until the next refresh. Each ring's stocks: one loop that forms it (topology.rings).
  Part A, what the rings are: rings per day, stocks on them, the correlation at which they close, how many
      groups and sectors a loop passes through, how stable the set of ring stocks is from day to day and month
      to month. Do the rings survive removing 15 principal components? (rings above the pure-noise ceiling,
      every 21st day, with and without the components removed). A picture of the last day's rings.
  Part B, mechanism: each grouped stock's overnight move, less (a) the 1/variance-weighted average of its
      group's other members or (b) its 1/variance-weighted fit on SPY beta and 15 components across the day's
      stocks, fitted without the stock itself (so a stock with unusual exposures is not fitted more closely);
      each error divided by the stock's volatility. (Corrected December 8 after Astra's review: the first run
      scaled returns but not the component exposures.) The
      ratio of mean squares (a) / (b) for ring stocks against other grouped stocks; 95% interval from
      resampling 60-day blocks of days. Prediction: higher for ring stocks.
  Part C, the book (one test): the recommended book (fast timing) with ring stocks left out of its TDA half
      (the PCA half still trades them), minus the recommended book; 60-day blocks, 2,000 draws. Secondary,
      Bonferroni 2: the same at the ten-minute and closing-auction timings.

    conda run -n tda python equity/studies/s38_rings.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from tdaeq import clusters, data, evaluate, factors, late_day, plots, signals, topology
from s26_recommended import bar_prices
from s33_day_night import diff_test

STUDY = "s38_rings"
WINDOW, REFRESH, DRAWS = 252, 21, 20


def ring_days(ctx):
    """Per traded day: ring stocks (days x stocks bool) and a list of rings (birth, death, ceiling, members). Cached."""
    cache = plots.RESULTS / "_cache" / f"rings_{data.LATEST}.npz"
    p = ctx.panel
    if cache.exists():
        s = np.load(cache, allow_pickle=False)
        return s["on_ring"], json.loads(str(s["rings"]))
    rng = np.random.default_rng(0)
    on_ring = np.zeros(p.returns.shape, bool)
    rings, ceiling = {}, None
    for k, t in enumerate(ctx.days):
        cols = p.eligible(t)
        hist, mkt = p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t]
        if k % REFRESH == 0:
            labels = clusters.factorize(p.sectors[cols])
            ceiling = max(topology.lifetimes(topology.diagrams(
                factors.geometry(topology.market_and_groups(hist, mkt, labels, rng), mkt).distance)[1]).max()
                for _ in range(DRAWS))
        found = topology.rings(factors.geometry(hist, mkt).distance, ceiling)
        rings[str(p.dates[t].date())] = [(b, d, ceiling, [p.symbols[cols[m]] for m in members]) for b, d, members in found]
        for _, _, members in found:
            on_ring[t, cols[members]] = True
    np.savez(cache, on_ring=on_ring, rings=json.dumps(rings))
    return on_ring, rings


def components_check(ctx, rng):
    """Every 21st day: rings above the pure-noise ceiling, with SPY removed and with SPY + 15 components removed."""
    p, rows = ctx.panel, []
    for t in ctx.days[::REFRESH]:
        cols = p.eligible(t)
        hist, mkt = p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t]
        geo = factors.geometry(hist, mkt)
        load = factors.principal_directions(geo, 15)
        resid = geo.residual - geo.residual @ np.linalg.pinv(load.T) @ load.T   # each day's fit on the 15 patterns removed
        out = {"date": str(p.dates[t].date())}
        for name, x, m in (("SPY removed", hist, mkt), ("SPY + 15 components removed", resid, mkt)):
            real = topology.lifetimes(topology.diagrams(factors.geometry(x, m).distance)[1])
            ceil = max(topology.lifetimes(topology.diagrams(factors.geometry(topology.shuffle_each_stock(x, rng), m).distance)[1]).max()
                       for _ in range(DRAWS // 2))
            out[name] = int((real > ceil).sum())
        rows.append(out)
    return pd.DataFrame(rows)


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    fast, nxt = late_day.official_outcomes(ctx)
    ctx = dataclasses.replace(ctx, outcome=fast)
    p, dates, days = ctx.panel, ctx.dates, ctx.days
    seen = np.asarray(dates < data.FIRST_UNSEEN)
    early = np.asarray(dates < data.SPLIT)
    out = plots.folder(STUDY)
    on_ring, rings = ring_days(ctx)
    report = {"rings": {}, "mechanism": {}, "book": {}, "tests": {}}

    # ---------------- Part A: what the rings are ----------------
    flat = [(day, b, d, c, m) for day, rs in rings.items() for b, d, c, m in rs]
    per_day = pd.Series({day: len(rs) for day, rs in rings.items()})
    stocks = on_ring[days].sum(axis=1)
    grouped = ctx.group[days] >= 0
    col = {s: i for i, s in enumerate(p.symbols)}
    row = {str(d.date()): t for t, d in enumerate(p.dates)}
    groups_per_ring = [len({ctx.group[row[day], col[s]] for s in m if ctx.group[row[day], col[s]] >= 0}) for day, _, _, _, m in flat]
    sectors_per_ring = [len({p.sectors[col[s]] for s in m}) for *_, m in flat]
    sets = [set(np.flatnonzero(on_ring[t])) for t in days]
    jac = lambda a, b: len(a & b) / len(a | b) if a | b else np.nan
    sector_share = pd.Series(p.sectors[np.nonzero(on_ring[days])[1]]).value_counts(normalize=True)
    universe_share = pd.Series(p.sectors[np.nonzero(ctx.group[days] != signals.NOT_USED)[1]]).value_counts(normalize=True)
    report["rings"] = {
        "rings_per_day": {"mean": float(per_day.mean()), "median": float(per_day.median()), "share_days_none": float((per_day == 0).mean())},
        "stocks_on_rings_per_day": {"mean": float(stocks.mean()), "median": float(np.median(stocks)),
                                    "share_of_tradable_pct": float(100 * stocks.mean() / (ctx.group[days] != signals.NOT_USED).sum(1).mean())},
        "loop_size": {"mean": float(np.mean([len(m) for *_, m in flat])), "median": float(np.median([len(m) for *_, m in flat]))},
        "closing_correlation": {"median": float(np.median([1 - b ** 2 / 2 for _, b, *_ in flat])),
                                "p10": float(np.quantile([1 - b ** 2 / 2 for _, b, *_ in flat], 0.1)),
                                "p90": float(np.quantile([1 - b ** 2 / 2 for _, b, *_ in flat], 0.9))},
        "lifetime_over_ceiling_median": float(np.median([(d - b) / c for _, b, d, c, _ in flat])),
        "groups_per_loop_median": float(np.median(groups_per_ring)), "sectors_per_loop_median": float(np.median(sectors_per_ring)),
        "ring_stocks_in_an_h0_group_pct": float(100 * (on_ring[days] & grouped).sum() / on_ring[days].sum()),
        "all_tradable_in_an_h0_group_pct": float(100 * grouped.sum() / (ctx.group[days] != signals.NOT_USED).sum()),
        "same_ring_stocks_next_day_jaccard": float(np.nanmean([jac(a, b) for a, b in zip(sets[:-1], sets[1:])])),
        "same_ring_stocks_21_days_later_jaccard": float(np.nanmean([jac(a, b) for a, b in zip(sets[:-21], sets[21:])])),
        "sector_share_on_rings_vs_universe": {k: [float(sector_share.get(k, 0)), float(universe_share.get(k, 0))] for k in universe_share.index},
        "most_often_on_a_ring": pd.Series(np.asarray(p.symbols)[np.nonzero(on_ring[days])[1]]).value_counts().head(15).to_dict(),
    }
    checks = components_check(ctx, np.random.default_rng(1))
    report["rings"]["above_pure_noise_every_21st_day"] = checks.drop(columns="date").mean().to_dict()
    checks.to_csv(out / "components_check.csv", index=False)

    # ---------------- Part B: mechanism ----------------
    # Both hedges as the book fits them: raw returns, 1/variance weights, the stock itself left out; each error
    # then divided by the stock's volatility. (The first version divided returns by volatility but fitted the
    # components with raw-return exposures; corrected after Astra's review, December 8.)
    r_all, s_all = ctx.outcome, ctx.sigma
    num = {"ring": [], "other": []}
    for t in days:
        ok = (ctx.group[t] >= 0) & np.isfinite(r_all[t]) & np.isfinite(ctx.beta[t])
        st = np.flatnonzero(ok)
        labels, counts = np.unique(ctx.group[t, st], return_counts=True)
        st = st[np.isin(ctx.group[t, st], labels[counts >= 2])]
        g, rr, ww = ctx.group[t, st], r_all[t, st], 1 / s_all[t, st] ** 2
        wsum = pd.Series(ww * rr).groupby(g).transform("sum").to_numpy()
        wtot = pd.Series(ww).groupby(g).transform("sum").to_numpy()
        tda_left = (rr - (wsum - ww * rr) / (wtot - ww)) / s_all[t, st]       # less the other members' weighted average
        allst = np.flatnonzero((ctx.group[t] != signals.NOT_USED) & np.isfinite(r_all[t]) & np.isfinite(ctx.beta[t]))
        X = np.column_stack([np.ones(len(allst)), ctx.beta[t, allst], ctx.loadings[t, allst, :15].astype(float)]) / s_all[t, allst, None]
        y = r_all[t, allst] / s_all[t, allst]                                   # weighted problem: rows divided by volatility
        inv = np.linalg.pinv(X.T @ X)
        lever = np.sum(X * (X @ inv), axis=1)                                   # each stock's pull on its own fit
        left = (y - X @ (inv @ X.T @ y)) / (1 - lever)                          # leave-one-out leftover, in volatility units
        pca_left = pd.Series(left, index=allst).reindex(st).to_numpy()
        r = on_ring[t, st]
        for key, m in (("ring", r), ("other", ~r)):
            num[key].append((np.sum(tda_left[m] ** 2), np.sum(pca_left[m] ** 2), m.sum()))
    arr = {k: np.array(v) for k, v in num.items()}                              # days x (tda, pca, count)
    use = np.flatnonzero(seen)
    ratio = lambda a, rows: a[rows, 0].sum() / a[rows, 1].sum()
    diff = lambda rows: ratio(arr["ring"], rows) - ratio(arr["other"], rows)
    boot = [diff(use[b]) for b in evaluate.block_resamples(len(use), 60, 2000, 0)]
    report["mechanism"] = {"ratio_group_to_components_ring": ratio(arr["ring"], use), "ratio_group_to_components_other": ratio(arr["other"], use),
                           "difference": diff(use), "low": float(np.quantile(boot, 0.025)), "high": float(np.quantile(boot, 0.975)),
                           "ring_stock_days": int(arr["ring"][use, 2].sum()), "other_stock_days": int(arr["other"][use, 2].sum())}

    # ---------------- Part C: the book ----------------
    tonight, _, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)
    avg_340, _ = bar_prices(ctx)
    s340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    timings = {"fast": (ctx, None, fast),
               "ten-minute": (ctx, s340, (p.close_raw / avg_340) * (1 + nxt) - 1),
               "closing auction": (dataclasses.replace(ctx, outcome=nxt), None, nxt)}
    ret = {}
    for name, (c, sig, o) in timings.items():
        pca = late_day.holdings(c, "PCA", 15, exclude=tonight, signal=sig)
        for variant, excl in (("recommended", tonight), ("ring stocks out of the TDA half", tonight | on_ring)):
            H = late_day.blend(late_day.holdings(c, "TDA", exclude=excl, signal=sig, weight=near), pca)
            ret[(name, variant)] = pd.Series(np.nansum(H[days] * o[days], axis=1), index=dates)
            if variant == "recommended":
                report["book"][f"{name}: dollars in ring stocks pct"] = float(100 * np.abs(H[days] * on_ring[days]).sum() / np.abs(H[days]).sum())
    for (name, variant), r in ret.items():
        sh, lo, hi = evaluate.sharpe_ci(r[seen].to_numpy())
        report["book"][f"{name} | {variant}"] = {"sharpe": sh, "low": lo, "high": hi, "bps_per_day": float(r[seen].mean() * 1e4),
                                                 "before_2024": evaluate.sharpe(r[seen & early]), "from_2024": evaluate.sharpe(r[seen & ~early]),
                                                 "unseen_bps_per_day": float(r[~seen].mean() * 1e4)}
    S = lambda k: ret[k][seen].to_numpy()
    report["tests"]["PRIMARY: fast, ring stocks out of the TDA half minus recommended"] = diff_test(
        S(("fast", "ring stocks out of the TDA half")), S(("fast", "recommended")), 1)
    for name in ("ten-minute", "closing auction"):
        report["tests"][f"{name}, ring stocks out of the TDA half minus recommended"] = diff_test(
            S((name, "ring stocks out of the TDA half")), S((name, "recommended")), 2)

    # ---------------- figure: the last day's rings on a map of the stocks ----------------
    t = days[-1]
    cols = p.eligible(t)
    D = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t]).distance
    J = np.eye(len(D)) - 1 / len(D)
    vals, vecs = np.linalg.eigh(-0.5 * J @ (D ** 2) @ J)                     # classical scaling to two dimensions
    xy = vecs[:, -2:] * np.sqrt(vals[-2:])
    fig, ax = plt.subplots(figsize=(7.6, 6.4))
    ax.scatter(xy[:, 0], xy[:, 1], s=14, color=plots.GRAY, alpha=0.5, label="stock")
    for k, (b, d, c, members) in enumerate(rings[str(p.dates[t].date())][:4]):
        loop = topology.rings(D, c)[k][2]                                     # same loop, in this day's column order
        order = _loop_order(D, loop)
        pts = xy[order + order[:1]]
        colour = plots.SERIES[k]
        ax.plot(pts[:, 0], pts[:, 1], color=colour, lw=1.6, label=f"ring {k + 1}: closes at correlation {1 - b ** 2 / 2:.2f}")
        for m in order:
            ax.annotate(p.symbols[cols[m]], xy[m], fontsize=7.5, color=plots.INK_SOFT, xytext=(3, 3), textcoords="offset points")
    ax.set_xticks([]), ax.set_yticks([])
    ax.set_title(f"Rings that beat a market-plus-sectors world, {p.dates[t].date()}\n(stocks placed so that close stocks are near each other)")
    ax.legend(loc="lower left", fontsize=8)
    plots.save(fig, STUDY, "rings_map.png")

    # ---------------- print and save ----------------
    print(json.dumps({k: v for k, v in report["rings"].items() if k not in ("sector_share_on_rings_vs_universe",)}, indent=1, default=float))
    print(json.dumps(report["mechanism"], indent=1, default=float))
    print(pd.DataFrame({k: v for k, v in report["book"].items() if isinstance(v, dict)}).T.round(2).to_string())
    print({k: round(v, 2) for k, v in report["book"].items() if not isinstance(v, dict)})
    print(pd.DataFrame(report["tests"]).T.round(3).to_string())
    pd.DataFrame({f"{a} | {b}": v for (a, b), v in ret.items()}).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


def _loop_order(D, members):
    """Order a loop's stocks so each is followed by a neighbour on the loop (nearest unvisited, starting anywhere)."""
    left, order = list(members[1:]), [members[0]]
    while left:
        nxt = min(left, key=lambda m: D[order[-1], m])
        order.append(nxt)
        left.remove(nxt)
    return order


if __name__ == "__main__":
    main()
