"""Independent checks of the final equity book. Run in the project's tda environment.

Keep study 41's universe, dates, corporate-action convention, hedge settings and
opening prices. Vary earnings information and entry price independently. All positions
are formed before inspecting the following bar or auction size. Output is descriptive.
"""
import dataclasses
import gzip
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tdaeq import clusters, data, evaluate, extended, factors, late_day, plots, signals
from s02_peer_groups import HORIZON, WINDOW, nearest_peer_correlation, peer_correlation
from s28_plain_blend import nearest_weight, plain_groups
from s35_day_night_costs import SEC_BPS, per_day, spread_tables

STUDY = "s42_independent_review"
NEW_YORK = ZoneInfo("America/New_York")


def final_bar_and_open_volume(panel):
    """The last full pre-close bar and the size on study 36's selected O opening print."""
    raw = data.dataset_folder(data.LATEST_INTRADAY) / "raw" / "last_half_hour"
    auctions = data.EXTENDED / "raw" / "auction_prints"
    prices = np.full(panel.close_raw.shape, np.nan)
    volumes = np.full_like(prices, np.nan)
    listing_volume = np.full_like(prices, np.nan)
    universe = pd.read_csv(data.dataset_folder(data.LATEST) / "universe.csv").set_index("symbol")
    exchanges = {"NYSE": {"N"}, "NASDAQ": {"Q", "T"}, "ARCA": {"P"}, "BATS": {"Z"}, "AMEX": {"A"}}
    venue = {s: exchanges.get(universe.loc[s, "asset_exchange"], set()) for s in panel.symbols}
    rows = {str(d.date()): i for i, d in enumerate(panel.dates)}
    cols = {s: i for i, s in enumerate(panel.symbols)}
    for path in sorted(raw.glob("*.json.gz")):
        with gzip.open(path) as stream:
            bars = json.load(stream)
        day = bars["date"]
        t = rows[day]
        close = datetime.fromisoformat(f"{day}T{bars['close']}").replace(tzinfo=NEW_YORK)
        start = (close - timedelta(minutes=10)).astimezone(timezone.utc)
        stamp = start.strftime("%Y-%m-%dT%H:%M:%SZ")
        for symbol, candles in bars["bars"].items():
            if symbol in cols:
                candle = next((b for b in candles if b["t"] == stamp), None)
                if candle and candle["v"] > 0 and candle["vw"] > 0:
                    prices[t, cols[symbol]] = candle["vw"]
        with gzip.open(auctions / path.name) as stream:
            opening = json.load(stream)["open_prints"]
        for symbol, records in opening.items():
            if symbol in cols:
                trade = extended._largest(records["prints"], "O")
                if trade and trade["s"] > 0:
                    volumes[t, cols[symbol]] = trade["s"]
                    if trade["x"] in venue[symbol]:
                        listing_volume[t, cols[symbol]] = trade["s"]
    return prices, volumes, listing_volume


def prior_year_window(dates, filings):
    """An as-of earnings proxy: 52 weeks after last year's filing-night, +/- 7 calendar days."""
    windows = np.zeros_like(filings)
    for i in range(filings.shape[1]):
        for night in dates[filings[:, i]]:
            start = dates.searchsorted(night + pd.Timedelta(days=357))
            end = dates.searchsorted(night + pd.Timedelta(days=371), side="right")
            windows[start:end, i] = True
    return windows


def performance_rows(series, seen):
    periods = {"history": seen, "before 2024": seen & (series.index < data.SPLIT),
               "from 2024": seen & (series.index >= data.SPLIT), "extension": ~seen}
    rows = []
    for period, selected in periods.items():
        part = series.loc[selected].dropna()
        if len(part) == 0:
            continue
        sh = evaluate.sharpe(part)
        mean = part.mean() * 1e4
        rows.append({"period": period, "days": len(part), "mean_bps": mean,
                     "sd_bps": part.std() * 1e4, "sharpe": sh})
    return rows


def issuer_ids(panel):
    with gzip.open(data.EARNINGS.parent / "raw/company_tickers.json.gz") as stream:
        tickers = {r["ticker"]: r["cik_str"] for r in json.load(stream).values()}
    return [tickers[s.replace(".", "-")] for s in panel.symbols]


def matched_peers():
    """Repeat s02 on its own vintage with one common scoring set for both methods."""
    panel = data.load_panel()
    industry = {}
    for cik in set(issuer_ids(panel)):
        path = data.EARNINGS.parent / "raw/submissions" / f"CIK{cik:010d}.json.gz"
        with gzip.open(path) as stream:
            industry[cik] = json.load(stream)["sic"]
    codes = np.array([industry[cik] for cik in issuer_ids(panel)])
    assert all(len(code) == 4 and code.isdigit() for code in codes)
    records, sensitivity = [], []
    industries = []
    for t in range(data.MIN_HISTORY, len(panel.dates) - HORIZON, HORIZON):
        later = panel.is_later(t + 1)
        if later != panel.is_later(t + HORIZON):
            continue
        cols = panel.eligible(t)
        geo = factors.geometry(panel.returns[t - WINDOW:t, cols], panel.market[t - WINDOW:t])
        future_slice = slice(t + 1, t + HORIZON + 1)
        future = panel.returns[future_slice, cols] - geo.alpha - np.outer(panel.market[future_slice], geo.beta)
        top = peer_correlation(clusters.hdbscan_labels(geo.distance, 2, 1), future)
        avg = peer_correlation(clusters.tree_labels(geo.distance, "average", 100), future)
        sec = peer_correlation(clusters.factorize(panel.sectors[cols]), future)
        nearest = nearest_peer_correlation(geo.distance, future)
        both = np.isfinite(top) & np.isfinite(avg) & np.isfinite(sec)
        period = "from 2024" if later else "before 2024"
        tda_filled = np.where(np.isfinite(top), top, nearest)
        avg_filled = np.where(np.isfinite(avg), avg, nearest)
        records.append({"period": period, "both_coverage": both.mean(),
                        "tda_coverage": np.isfinite(top).mean(), "average_coverage": np.isfinite(avg).mean(),
                        "TDA": top[both].mean(), "average": avg[both].mean(), "sector": sec[both].mean(),
                        "nearest_three_on_common": nearest[both].mean(),
                        "all_stocks_TDA_then_nearest_three": tda_filled.mean(),
                        "all_stocks_average_then_nearest_three": avg_filled.mean(),
                        "all_stocks_nearest_three": nearest.mean()})
        for k in (80, 100, 120):
            rival = avg if k == 100 else peer_correlation(clusters.tree_labels(geo.distance, "average", k), future)
            intersection = np.isfinite(top) & np.isfinite(rival)
            sensitivity.append({"period": period, "k": k, "coverage": intersection.mean(),
                                "difference": (top[intersection] - rival[intersection]).mean()})
        for digits in (3, 4):
            labels = clusters.factorize([code[:digits] for code in codes[cols]])
            sic = peer_correlation(labels, future)
            common = np.isfinite(top) & np.isfinite(sic)
            industries.append({"period": period, "digits": digits, "coverage": common.mean(),
                               "industry_coverage": np.isfinite(sic).mean(),
                               "tda": top[common].mean(), "industry": sic[common].mean(),
                               "sector": sec[common].mean()})
    out = {}
    for period, group in pd.DataFrame(records).groupby("period"):
        out[period] = dict(group.mean(numeric_only=True))
        out[period]["paired_TDA_minus_average"] = evaluate.mean_ci(group.TDA - group.average, block=6)
        out[period]["all_stocks_paired_with_fallback"] = evaluate.mean_ci(
            group.all_stocks_TDA_then_nearest_three - group.all_stocks_average_then_nearest_three, block=6)
    for (period, k), group in pd.DataFrame(sensitivity).groupby(["period", "k"]):
        out[period][f"common_with_average_{k}"] = {"coverage": group.coverage.mean(),
                                                   "paired_difference": evaluate.mean_ci(group.difference, block=6)}
    for (period, digits), group in pd.DataFrame(industries).groupby(["period", "digits"]):
        summary = dict(group.drop(columns=["digits"]).mean(numeric_only=True))
        summary["paired_difference"] = evaluate.mean_ci(group.tda - group.industry, block=6)
        out[period][f"industry_{digits}_digits"] = summary
    return out


def quarterly_controls():
    """Compare each s40 quarterly day with ordinary days of the same weekday on either side."""
    returns = pd.read_csv(plots.RESULTS / "s40_flow_days/daily_returns.csv", index_col=0, parse_dates=True)
    returns = returns.loc[returns.index < data.FIRST_UNSEEN]
    ordinary = returns.loc[~returns[["month-end", "options expiry", "quarterly", "Russell"]].any(axis=1)]
    gaps = []
    for event, row in returns.loc[returns.quarterly].iterrows():
        weekday = ordinary.loc[ordinary.index.weekday == event.weekday()]
        previous, following = weekday.loc[weekday.index < event], weekday.loc[weekday.index > event]
        if not previous.empty and not following.empty:
            control = (previous.iloc[-1].total + following.iloc[0].total) / 2
            gaps.append((row.total - control) * 1e4)
    return {"pairs": len(gaps), "mean_bps_and_95pct_interval": evaluate.mean_ci(gaps, block=4)}


def issuer_filings(panel, report_nights):
    """Propagate the stored filing night to each security of the same SEC issuer."""
    groups = {}
    for i, cik in enumerate(issuer_ids(panel)):
        groups.setdefault(cik, []).append(i)
    corrected = report_nights.copy()
    for members in groups.values():
        if len(members) > 1:
            corrected[:, members] = report_nights[:, members].any(axis=1, keepdims=True)
    return corrected


def peer_figure(scores):
    import matplotlib.pyplot as plt

    published = pd.read_csv(plots.RESULTS / "s02_peer_groups/paired_vs_rivals.csv")
    published = published.loc[published.rival == "Average linkage K=100"].set_index("period")
    fig, ax = plt.subplots(figsize=(7.6, 3.0))
    for i, (period, original) in enumerate((("before 2024", "before 2024"), ("from 2024", "2024 on"))):
        row = published.loc[original]
        pairs = [(row.difference, row.low, row.high), scores[period]["paired_TDA_minus_average"]]
        for offset, (value, low, high), color, label in zip(
                (-0.13, 0.13), pairs, (plots.GRAY, plots.BLUE), ("Published scoring", "Same stocks for both")):
            y = 1 - i - offset
            ax.errorbar(value, y, xerr=[[value - low], [high - value]], fmt="o", capsize=3,
                        color=color, label=label if i == 0 else None)
            ax.text(high + .001, y, f"{value:+.3f}", va="center", fontsize=9, color=color)
    ax.axvline(0, color=plots.AXIS, lw=1)
    ax.set_xlim(-.04, .032)
    ax.set_ylim(-.4, 1.5)
    ax.set_yticks([1, 0], ["Before 2024", "2024 onward"])
    ax.yaxis.grid(False)
    ax.set_xlabel("Future peer correlation difference (TDA minus 100-group average linkage)")
    ax.set_title("Using the same stocks changes which method leads")
    ax.legend(loc="lower center", bbox_to_anchor=(.5, -.5), ncol=2)
    plots.save(fig, STUDY, "matched_peers.png")


def main():
    ctx = late_day.load()
    p, days, dates = ctx.panel, ctx.days, ctx.dates
    fast, night = late_day.official_outcomes(ctx)
    action = data.corporate_actions(p)
    report_nights, _, _ = late_day.earnings_nights(ctx)
    corrected = issuer_filings(p, report_nights)
    calendar = prior_year_window(p.dates, report_nights)
    seen = np.asarray(dates < data.FIRST_UNSEEN)
    eligible = (ctx.group != signals.NOT_USED) & np.isfinite(ctx.signal) & np.isfinite(ctx.sigma) & ~action
    # Holdings normally require a known outcome. Expose only eligibility at 3:50,
    # apart from the original paper's corporate-action calendar assumption.
    assert np.isfinite(fast[days][eligible[days]]).all()
    decision = dataclasses.replace(ctx, outcome=np.where(action, np.nan, 0.0))
    prices, volume, listing_volume = final_bar_and_open_volume(p)
    plain, _ = plain_groups(ctx)
    tda_weight = late_day.nearest_peer_weight(ctx)
    plain_weight = nearest_weight(ctx, plain)
    _, tables = spread_tables(p)
    effective = per_day(tables, p, p.dates, ("close-10", "effective_half"))[days]
    quoted = per_day(tables, p, p.dates, ("close-10", "quoted_half"))[days]
    entry = ctx.intraday["price_10"][days]
    fill = prices[days]
    # A stock without a following bar gets no fill. Preserve the cash and original weights.
    invested = np.isfinite(fill)
    next_open = (p.close_raw * (1 + night))[days]  # next open in day-t raw price units
    worked = np.divide(next_open, fill) - 1
    worked_close = np.divide(p.close_raw[days], fill) - 1
    performance, daily, comparisons, capacity = [], {}, [], {}
    original = pd.read_csv(plots.RESULTS / "s41_headline/daily_returns.csv", index_col=0, parse_dates=True)
    original37 = pd.read_csv(plots.RESULTS / "s37_claims_official_open/daily_returns.csv", index_col=0, parse_dates=True)
    for label, exclude in (("filed", report_nights), ("all", None), ("prior year", calendar), ("issuer filed", corrected)):
        pca = late_day.holdings(decision, "PCA", 15, exclude=exclude)
        tda = late_day.holdings(decision, "TDA", exclude=exclude, weight=tda_weight)
        plain_half = late_day.holdings(dataclasses.replace(decision, group=plain), "TDA",
                                       exclude=exclude, weight=plain_weight)
        books = {"PCA": pca, "plain blend": late_day.blend(plain_half, pca), "TDA blend": late_day.blend(tda, pca)}
        for name, book in books.items():
            h = book[days]
            w = np.abs(h)
            assert np.allclose(w.sum(axis=1), 1) and np.max(abs(h.sum(axis=1))) < 1e-9
            assert np.isfinite(effective[w > 0]).all() and np.isfinite(quoted[w > 0]).all()
            fast_pnl = np.nansum(h * fast[days], axis=1)
            next_pnl = np.nansum(h * worked, axis=1)
            close_pnl = np.nansum(h * worked_close, axis=1)
            filled_weight = (w * invested).sum(axis=1)
            costs = {}
            for cost_name, half_spread in (("effective", effective), ("quoted", quoted)):
                # 3:50 snapshots proxy the following interval; realized execution costs are unknown.
                costs[cost_name] = (np.sum(w * invested * half_spread, axis=1) + SEC_BPS * filled_weight) / 1e4
            series = {"same print": fast_pnl, "following VWAP": next_pnl, "following VWAP to close": close_pnl,
                      "following VWAP to close after effective spread and fee": close_pnl - costs["effective"],
                      "following VWAP after effective spread and fee": next_pnl - costs["effective"],
                      "following VWAP after quoted spread and fee": next_pnl - costs["quoted"]}
            for timing, values in series.items():
                key = (label, name, timing)
                r = pd.Series(values, index=dates)
                daily[key] = r
                for row in performance_rows(r, seen):
                    performance.append({"earnings": label, "hedge": name, "timing": timing, **row})
            if label == "filed":
                col = {"TDA blend": "TDA + PCA (recommended)", "plain blend": "plain + PCA", "PCA": "PCA 15 alone"}[name]
                np.testing.assert_allclose(fast_pnl, original37.loc[dates, "official open | " + col], rtol=0, atol=1e-12)
                if name == "TDA blend":
                    np.testing.assert_allclose(fast_pnl, original.loc[dates].iloc[:, 0], rtol=0, atol=1e-12)
                    # Gross is $100M. An exit unwinds the actual entry shares. O and Q are
                    # price alternatives in s36; only O is used here as a matched-size print.
                    shares = 1e8 * w[seen] / entry[seen]
                    prints = volume[days[seen] + 1]
                    valid = np.isfinite(prints) & (w[seen] > 0)
                    participation = shares[valid] / prints[valid]
                    weight = w[seen][valid]
                    capacity = {"opening_O_gross_coverage": weight.sum() / seen.sum(),
                                "orders": int(valid.sum()), "order_median": np.median(participation),
                                "order_p95": np.quantile(participation, .95), "order_p99": np.quantile(participation, .99),
                                "gross_above_10pct_of_print_among_measured": weight[participation > .10].sum() / weight.sum(),
                                "gross_above_entire_print_among_measured": weight[participation > 1].sum() / weight.sum(),
                                "following_bar_missing_gross": (1 - filled_weight[seen]).mean(),
                                "following_bar_missing_names": int((~invested[seen] & (w[seen] > 0)).sum())}
                    for period, mask in (("history", seen), ("from 2024", seen & (dates >= data.SPLIT))):
                        primary = listing_volume[days[mask] + 1]
                        covered = np.isfinite(primary) & (w[mask] > 0)
                        use = w[mask][covered]
                        ratio = (1e8 * w[mask] / entry[mask])[covered] / primary[covered]
                        capacity["listing_exchange_" + period] = {
                            "gross_coverage": use.sum() / mask.sum(), "median": np.median(ratio),
                            "p95": np.quantile(ratio, .95), "gross_above_10pct": use[ratio > .10].sum() / use.sum()}
    def contrast(a, b, metric):
        x, y = daily[a][seen].to_numpy(), daily[b][seen].to_numpy()
        v = (evaluate.mean_ci((x - y) * 1e4) if metric == "mean_bps" else evaluate.sharpe_difference_ci(x, y))
        comparisons.append({"a": " | ".join(a), "b": " | ".join(b), "metric": metric,
                            "difference": v[0], "low": v[1], "high": v[2]})
    for timing in ("same print", "following VWAP", "following VWAP after effective spread and fee"):
        for rival in ("PCA", "plain blend"):
            for metric in ("mean_bps", "sharpe"):
                contrast(("filed", "TDA blend", timing), ("filed", rival, timing), metric)
        for label in ("all", "prior year", "issuer filed"):
            contrast(("filed", "TDA blend", timing), (label, "TDA blend", timing), "sharpe")
    contrast(("filed", "TDA blend", "following VWAP"), ("filed", "TDA blend", "same print"), "mean_bps")
    elig = eligible[days][seen]
    actual, proxy = report_nights[days][seen] & elig, calendar[days][seen] & elig
    info = {"seen_days": int(seen.sum()), "extension_days": int((~seen).sum()),
            "issuer_extra_eligible_stock_nights": int(((corrected & ~report_nights)[days][seen] & elig).sum()),
            "matched_peer_scores": matched_peers(), "quarterly_controls": quarterly_controls(),
            "earnings_proxy": {"actual_exclusion": actual.sum() / elig.sum(), "proxy_exclusion": proxy.sum() / elig.sum(),
                               "recall": (actual & proxy).sum() / actual.sum(), "precision": (actual & proxy).sum() / proxy.sum()},
            "capacity": capacity}
    out = plots.folder(STUDY)
    pd.DataFrame(performance).to_csv(out / "performance.csv", index=False)
    pd.DataFrame(comparisons).to_csv(out / "paired.csv", index=False)
    (out / "diagnostics.json").write_text(json.dumps(info, indent=2, allow_nan=False, default=float) + "\n")
    peer_figure(info["matched_peer_scores"])
    print(json.dumps(info, indent=2, default=float))


if __name__ == "__main__":
    main()
