"""s48. Do late moves on heavy trading volume reverse more? (price pressure against news)

Asked December 10, 2026, after reading Liu and Stentoft, "Intraday Characteristics and the Cross-Section of
Intraday Stock Returns" (SSRN 7758639, December 9, 2026). Across 2,099 stocks and 5-minute returns they find
that profits after the spread rise far more with the compensation and risk of liquidity provision (realized
spread, volatility of order imbalance) than with measures of informed trading. Their reading: the tradeable part
is temporary price pressure that liquidity providers absorb and are paid back by a reversal. Study 40 saw the
same at the day level: the reversal is three times as strong on quarterly index days, when flow is heavy.

Here the stock-level version, with volume (the only flow measure in these bars; no buy/sell sign, no book):
  Older theory points the same way. Campbell, Grossman and Wang (1993): returns on high-volume days reverse more,
  for indexes and large stocks, because the volume is mostly liquidity trading. Llorente, Michaely, Saar and Wang
  (2002): high-volume moves reverse when trading is for liquidity and continue when it is informed; large liquid
  stocks are the liquidity case. Tetlock (2009 conference paper) reports the opposite for large stocks, so the
  prediction is not certain. A move on company news (heavy volume) could also stick.

Measures, known at 3:50 (tdaeq.volume; only bars that end by 3:50):
  A  abnormal volume: log(shares traded open-3:50 today) minus the median of the same over the previous 20 days.
  L  late concentration: log(share of open-3:50 volume traded 3:00-3:50) minus its median over the previous 20 days.
  Move size |f|, as in study 47: f = (signal - beta x SPY's signal) / sigma.

Outcome: the recommended book (fast, sold at the official open, reporters out), 2017 - November 9, 2026; the 17
days from November 10 reported on their own. Per stock-night, the book's position times the night return with
the market taken out (minus beta x SPY's 3:50-to-open return). Per dollar = sum(position x return) / sum|position|.

Design fixed before results:
  PRIMARY. Each day, held stocks are split into thirds of A and fifths of |f|. Inside each size fifth: per-dollar
    return of the heavy-volume third minus the light-volume third; the day's value is the average over fifths.
    Mean over days, 95% interval from 60-day blocks (2,000 draws). Predicted > 0 (heavy-volume moves reverse more).
  Robustness of the primary (same test, not counted separately): leave out stocks that reported earnings since
    yesterday's 3:50 (their volume is high for a known reason). Before 2024 / 2024 on.
  Secondary (Bonferroni for 2 tests, 97.5% intervals):
    (a) the recommended book with every position's weight multiplied by 0.5-1.5 by the day's rank of A (both
        halves), minus the recommended book: Sharpe difference. Predicted > 0.
    (b) the primary's gap with L instead of A. Predicted > 0.
  Descriptive, no tests (the paper's "where does it live" sorts, inside the 200 largest stocks): per-dollar
    return and the Sharpe of that slice's daily per-dollar return by thirds of: volatility (252-day), price at 3:50,
    average dollars traded over the previous 20 days, today's intraday volatility to 3:50; and long positions
    (late losers) against short positions (late winners).

    conda run -n tda python equity/studies/s48_volume_and_reversal.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots, volume
from s33_day_night import diff_test

STUDY = "s48_volume_and_reversal"
BLOCK, DRAWS = 60, 2000


def interval(values, level=0.95):
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    boot = v[evaluate.block_resamples(len(v), BLOCK, DRAWS, 0)].mean(axis=1)
    tail = (1 - level) / 2
    return {"mean_bps": 1e4 * float(v.mean()), "low": 1e4 * float(np.quantile(boot, tail)),
            "high": 1e4 * float(np.quantile(boot, 1 - tail)), "p_below_zero": float((boot <= 0).mean()), "days": int(len(v))}


def per_dollar(h, m, mask):
    g = np.abs(h[mask]).sum()
    return float((h[mask] * m[mask]).sum() / g) if g > 0 else np.nan


def thirds(x, mask):
    cut = np.quantile(x[mask], [1 / 3, 2 / 3])
    return np.digitize(x, cut)                  # 0 light, 1 middle, 2 heavy


def matched_gap(h, m, x, size, live):
    """Per-dollar return by third of x inside fifths of move size: (gap heavy - light averaged over fifths,
    and each third's level averaged over fifths)."""
    ok = live & np.isfinite(x)
    if ok.sum() < 30:
        return np.nan, [np.nan] * 3
    third = thirds(x, ok)
    fifth = np.digitize(size, np.quantile(size[ok], [0.2, 0.4, 0.6, 0.8]))
    gaps, levels = [], [[], [], []]
    for b in range(5):
        cell = [per_dollar(h, m, ok & (fifth == b) & (third == k)) for k in range(3)]
        for k in range(3):
            levels[k].append(cell[k])
        if np.isfinite(cell[0]) and np.isfinite(cell[2]):
            gaps.append(cell[2] - cell[0])
    return (np.mean(gaps) if gaps else np.nan), [np.nanmean(v) for v in levels]


def main():
    ctx = late_day.load()
    p, shape = ctx.panel, ctx.outcome.shape
    out = plots.folder(STUDY)
    vol = volume.load(p)
    A = volume.abnormal(vol["shares"])
    L = volume.abnormal(vol["late"] / vol["shares"])
    dollars20 = pd.DataFrame(vol["dollars"]).rolling(20, min_periods=15).mean().shift(1).to_numpy()
    intraday_vol = np.sqrt(vol["rv"])
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    size = np.abs((ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma)

    fast, _ = late_day.official_outcomes(ctx)
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    m_all = fast - ctx.beta * spy_night[:, None]                      # night return with the market taken out
    tonight, during, _ = late_day.earnings_nights(ctx)
    recent = during | np.vstack([np.zeros((1, shape[1]), bool), tonight[:-1]])   # reported since yesterday's 3:50

    held = late_day.recommended(ctx, late_volume=False)
    weighted = late_day.blend(
        late_day.holdings(ctx, "TDA", exclude=tonight, weight=late_day.nearest_peer_weight(ctx) * multiplier(ctx, A)),
        late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=multiplier(ctx, A)))

    rows = []
    descr = {"volatility": ctx.sigma, "price": ctx.intraday["price_10"], "dollars traded (20 days)": dollars20,
             "intraday volatility today": intraday_vol, "abnormal volume A": A}
    for t in ctx.days:
        h, m = held[t], m_all[t]
        live = (h != 0) & np.isfinite(m) & np.isfinite(size[t])
        if live.sum() < 30:
            continue
        row = {"date": p.dates[t]}
        row["gap_A"], lv = matched_gap(h, m, A[t], size[t], live)
        row.update({f"A_third_{k}": lv[k] for k in range(3)})
        row["gap_A_no_recent_reporters"], _ = matched_gap(h, m, A[t], size[t], live & ~recent[t])
        row["gap_L"], lv = matched_gap(h, m, L[t], size[t], live)
        row.update({f"L_third_{k}": lv[k] for k in range(3)})
        row["all"] = per_dollar(h, m, live)
        row["long (late losers)"] = per_dollar(h, m, live & (h > 0))
        row["short (late winners)"] = per_dollar(h, m, live & (h < 0))
        for name, x in descr.items():
            ok = live & np.isfinite(x[t])
            if ok.sum() >= 30:
                k = thirds(x[t], ok)
                for j in range(3):
                    row[f"{name}|{j}"] = per_dollar(h, m, ok & (k == j))
        ok = live & np.isfinite(A[t])
        row["corr_A_size"] = pd.Series(A[t][ok]).corr(pd.Series(size[t][ok]), method="spearman")
        row["recent_share_of_heavy_third"] = float(recent[t][ok & (thirds(A[t], ok) == 2)].mean()) if ok.sum() >= 30 else np.nan
        rows.append(row)
    d = pd.DataFrame(rows).set_index("date")
    seen, early = d.index < data.FIRST_UNSEEN, d.index < data.SPLIT
    s = d[seen]

    report = {"note": "bps per dollar held, night return with the market taken out; fast timing, official open"}
    report["PRIMARY_gap_A_heavy_minus_light"] = interval(s.gap_A)
    report["PRIMARY_gap_A_heavy_minus_light"].update(
        before_2024=1e4 * float(d.gap_A[seen & early].mean()), from_2024=1e4 * float(d.gap_A[seen & ~early].mean()),
        unseen=1e4 * float(d.gap_A[~seen].mean()))
    report["robust_no_recent_reporters"] = interval(s.gap_A_no_recent_reporters)
    report["b_gap_L"] = interval(s.gap_L, 0.975)
    report["b_gap_L"].update(before_2024=1e4 * float(d.gap_L[seen & early].mean()), from_2024=1e4 * float(d.gap_L[seen & ~early].mean()))
    report["levels_by_A_third_matched"] = {k: interval(s[f"A_third_{i}"]) for i, k in enumerate(("light", "middle", "heavy"))}
    report["levels_by_L_third_matched"] = {k: interval(s[f"L_third_{i}"]) for i, k in enumerate(("light", "middle", "heavy"))}

    daily = lambda h: pd.Series(np.nansum(h[ctx.days] * fast[ctx.days], axis=1), index=ctx.dates)
    rec, wtd = daily(held), daily(weighted)
    sn = ctx.dates < data.FIRST_UNSEEN
    report["a_A_weighted_minus_recommended"] = diff_test(wtd[sn].to_numpy(), rec[sn].to_numpy(), 2)
    report["a_A_weighted_minus_recommended"].update(
        recommended=evaluate.sharpe(rec[sn]), weighted=evaluate.sharpe(wtd[sn]),
        before_2024=evaluate.sharpe(wtd[sn & (ctx.dates < data.SPLIT)]) - evaluate.sharpe(rec[sn & (ctx.dates < data.SPLIT)]),
        from_2024=evaluate.sharpe(wtd[sn & (ctx.dates >= data.SPLIT)]) - evaluate.sharpe(rec[sn & (ctx.dates >= data.SPLIT)]),
        bps_per_day_recommended=1e4 * float(rec[sn].mean()), bps_per_day_weighted=1e4 * float(wtd[sn].mean()))

    def slice_stats(col):
        x = s[col].dropna()
        return {**interval(x), "slice_sharpe": evaluate.sharpe(x)}
    report["descriptive"] = {"all held": slice_stats("all"), "long (late losers)": slice_stats("long (late losers)"),
                             "short (late winners)": slice_stats("short (late winners)")}
    for name in descr:
        report["descriptive"][name] = {lab: slice_stats(f"{name}|{j}") for j, lab in enumerate(("low third", "middle", "high third"))}
    report["describe"] = {"rank_corr_A_with_move_size": float(s.corr_A_size.mean()),
                          "recent_reporters_share_of_heavy_A_third_pct": 100 * float(s.recent_share_of_heavy_third.mean()),
                          "A_median": float(np.nanmedian(A[ctx.days])), "A_p90": float(np.nanquantile(A[ctx.days], 0.9))}

    # ---- Added after seeing the results above (post hoc; no test counted). Late concentration L passed (b) while
    # A did not. Is L only a quirk of the signal? Heavy late volume pulls the average price toward the late price,
    # shrinking the signal, so at equal signal size a high-L stock may have moved more late. Checks:
    #   (1) match on the size of the actual 3:30-3:50 move (market out, in daily volatilities) instead of |f|;
    #   (2) split L into its two parts: abnormal late shares, and abnormal shares traded before 3:00 (quiet morning);
    #   (3) L's gap without stocks that reported since yesterday's 3:50;
    #   (4) the book weighted 0.5-1.5 by the day's rank of L, minus the recommended book, and by halves.
    spy_late = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_price_30"])
    late_size = np.abs((np.log(ctx.intraday["price_10"] / ctx.intraday["price_30"]) - ctx.beta * spy_late[:, None]) / ctx.sigma)
    late_shares = volume.abnormal(vol["late"])
    early_shares = volume.abnormal(vol["shares"] - vol["late"])
    post = []
    rng = np.random.default_rng(0)
    for t in ctx.days:
        h, m = held[t], m_all[t]
        live = (h != 0) & np.isfinite(m) & np.isfinite(size[t]) & np.isfinite(late_size[t])
        if live.sum() < 30 or p.dates[t] >= data.FIRST_UNSEEN:
            continue
        post.append({"date": p.dates[t],
                     "L matched on the 3:30-3:50 move": matched_gap(h, m, L[t], late_size[t], live)[0],
                     "abnormal late shares": matched_gap(h, m, late_shares[t], size[t], live)[0],
                     "abnormal shares before 3:00": matched_gap(h, m, early_shares[t], size[t], live)[0],
                     "L without recent reporters": matched_gap(h, m, L[t], size[t], live & ~recent[t])[0],
                     "placebo: yesterday's L": matched_gap(h, m, L[t - 1], size[t], live)[0],
                     "placebo: L shuffled across stocks": matched_gap(h, m, shuffled(L[t], rng), size[t], live)[0],
                     "corr L, 3:30-3:50 move size": pd.Series(L[t][live]).corr(pd.Series(late_size[t][live]), method="spearman"),
                     "corr L, signal size": pd.Series(L[t][live]).corr(pd.Series(size[t][live]), method="spearman")})
    post = pd.DataFrame(post).set_index("date")
    report["post_hoc"] = {k: interval(post[k]) for k in post.columns if not k.startswith("corr")}
    report["post_hoc"].update({k: float(post[k].mean()) for k in post.columns if k.startswith("corr")})
    # (6) is it a few days? Ordinary days only (study 40's calendar), by year, trimmed.
    from s40_flow_days import flow_days
    g = s.gap_L.dropna()
    flow = np.zeros(len(g), bool)
    for v in flow_days(pd.DatetimeIndex(g.index)).values():
        flow |= np.asarray(v)
    trimmed = g.sort_values().iloc[int(0.01 * len(g)):-int(0.01 * len(g))]
    report["post_hoc"]["gap_L_spread_over_time"] = {
        "ordinary_days_only": interval(g[~flow]), "flow_days_mean_bps": 1e4 * float(g[flow].mean()), "flow_days": int(flow.sum()),
        "by_year_bps": {int(y): 1e4 * float(v) for y, v in g.groupby(g.index.year).mean().items()},
        "without_best_and_worst_1pct_of_days_bps": 1e4 * float(trimmed.mean()), "median_day_bps": 1e4 * float(g.median())}
    mL = multiplier(ctx, L)
    tda_L = late_day.holdings(ctx, "TDA", exclude=tonight, weight=late_day.nearest_peer_weight(ctx) * mL)
    pca_L = late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=mL)
    tda_0 = late_day.holdings(ctx, "TDA", exclude=tonight, weight=late_day.nearest_peer_weight(ctx))
    pca_0 = late_day.holdings(ctx, "PCA", 15, exclude=tonight)
    wL = daily(late_day.blend(tda_L, pca_L))
    report["post_hoc"]["L_weighted_minus_recommended"] = diff_test(wL[sn].to_numpy(), rec[sn].to_numpy(), 1)
    report["post_hoc"]["L_weighted_minus_recommended"].update(
        weighted=evaluate.sharpe(wL[sn]), bps_per_day=1e4 * float(wL[sn].mean()), unseen_bps_per_day=1e4 * float(wL[~sn].mean()),
        unseen_recommended_bps_per_day=1e4 * float(rec[~sn].mean()),
        before_2024=evaluate.sharpe(wL[sn & (ctx.dates < data.SPLIT)]) - evaluate.sharpe(rec[sn & (ctx.dates < data.SPLIT)]),
        from_2024=evaluate.sharpe(wL[sn & (ctx.dates >= data.SPLIT)]) - evaluate.sharpe(rec[sn & (ctx.dates >= data.SPLIT)]))
    for half, (a, b) in {"TDA half": (tda_L, tda_0), "PCA half": (pca_L, pca_0)}.items():
        ra, rb = daily(a), daily(b)
        report["post_hoc"][f"L_weighted_minus_plain, {half}"] = diff_test(ra[sn].to_numpy(), rb[sn].to_numpy(), 1)
    # (5) the same comparison at the realistic worked timing (3:50 signal, filled at the 3:50-4:00 average price,
    # study 41), before costs and after the effective spread (study 35's method; a rough sensitivity only).
    from s41_headline import vwap_350_400
    from s35_day_night_costs import SEC_BPS, spread_tables, per_day
    _, nxt = late_day.official_outcomes(ctx)
    worked = (p.close_raw / vwap_350_400(ctx)) * (1 + nxt) - 1
    _, tables = spread_tables(p)
    half = per_day(tables, p, p.dates, ("close-10", "effective_half"))[ctx.days]
    gross_w = lambda h: pd.Series(np.nansum(h[ctx.days] * worked[ctx.days], axis=1), index=ctx.dates)
    net_w = lambda h: gross_w(h) - np.nansum(np.abs(h[ctx.days]) * half, axis=1) / 1e4 - SEC_BPS / 1e4
    L_book = late_day.blend(tda_L, pca_L)
    for label, f in (("worked, before costs", gross_w), ("worked, after the effective spread", net_w)):
        a, b = f(L_book)[sn].to_numpy(), f(held)[sn].to_numpy()
        report["post_hoc"][f"L_weighted_minus_recommended, {label}"] = {**diff_test(a, b, 1),
                                                                        "recommended": evaluate.sharpe(b), "weighted": evaluate.sharpe(a)}
    pd.DataFrame({"recommended": rec, "A_weighted": wtd, "L_weighted": wL}).to_csv(out / "daily_returns.csv")

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True)
    panels = (("levels_by_A_third_matched", "Volume today, open to 3:50\n(against the stock's last 20 days)", ("light", "middle", "heavy")),
              ("levels_by_L_third_matched", "Share of it traded 3:00 to 3:50\n(against the stock's last 20 days)", ("low", "middle", "high")))
    for ax, (key, title, labels) in zip(axes, panels):
        vals = [report[key][k] for k in ("light", "middle", "heavy")]
        x = np.arange(3)
        ax.bar(x, [v["mean_bps"] for v in vals], width=0.6, color=plots.BLUE)
        ax.errorbar(x, [v["mean_bps"] for v in vals], yerr=[[v["mean_bps"] - v["low"] for v in vals], [v["high"] - v["mean_bps"] for v in vals]],
                    fmt="none", ecolor=plots.INK_SOFT, capsize=4, lw=1)
        ax.set_xticks(x, [f"{l} third" for l in labels])
        ax.axhline(0, color=plots.AXIS, lw=1)
        ax.set_title(title, fontsize=10)
    axes[0].set_ylabel("night return, bps per dollar held\n(compared at the same move size)")
    plots.save(fig, STUDY, "per_dollar_by_volume.png")

    d.to_csv(out / "daily.csv")
    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 4)))
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


def shuffled(x, rng):
    """x with its finite values permuted across stocks (a placebo: same values, random stocks)."""
    x = x.copy()
    ok = np.flatnonzero(np.isfinite(x))
    x[ok] = rng.permutation(x[ok])
    return x


def multiplier(ctx, x):
    mult = np.ones(ctx.outcome.shape)
    for t in ctx.days:
        ok = np.isfinite(x[t])
        if ok.sum() > 2:
            mult[t, ok] = 1 + late_day.centred_ranks_ties(x[t, ok])
    return mult


if __name__ == "__main__":
    main()
