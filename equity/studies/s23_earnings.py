"""s23. Earnings announcements and the late-day reversal: a risk to remove, and a signal to use?

Data: SEC EDGAR acceptance times of every original 8-K with item 2.02 (the earnings press
release), 2016 - November 2026 (market_data/download_equity_earnings.py). A stock "reports
tonight" on day t if its filing lands after 3:50 pm on day t or before the next open.
ExxonMobil and BlackRock do not file earnings this way and count as unknown.

Main book: study 21's version with the TDA hedge (tdaeq.late_day). Before costs. Choices are
made on dates before 2024 and confirmed on 2024 on. Design fixed before results (Nov 29, 2026):

  A  Check: SPY-removed overnight moves on report nights against other nights.
  B  Cost: share of the main book's profit, risk and worst days that sits in reporters.
  C  Does the late move of a reporter reverse, or continue (informed trading before the news)?
     Rank correlation of signal with the 3:50-to-open move, both relative to the stock's
     peer group (as the book trades them), reporters against others.
  D  Book changes: leave out reporters / leave out their whole peer group / bet WITH the
     late move for reporters (only if C shows continuation before 2024).
  E  Projection: when a stock reports overnight, its opening jump is known at 9:30. Do its
     peers that did not report keep moving the same way during the day (slow spreading of
     news)? Signal for a peer = average SPY-removed opening jump of its reporting
     group-mates. Book: long peers of good news, short peers of bad, cash and SPY neutral,
     bought at the 10:00 price (the jump is known at 9:30), sold at 3:50. Peers defined
     three ways: TDA group, sector, and the plain competitor: the 5 stocks with the highest
     past correlation (same 252-day SPY-removed returns as TDA).
  F  Days just after earnings: profit per dollar of the main book in stocks that reported
     0, 1-5 or more than 5 trading days ago.

    conda run -n tda python equity/studies/s23_earnings.py
"""
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from tdaeq import data, evaluate, factors, late_day, plots, portfolio, signals

STUDY = "s23_earnings"


def price_at_ten(ctx):
    """Close of the first 30-minute bar (the 10:00 am price), raw. Cached."""
    cache = plots.RESULTS / "_cache" / f"price_1000_{data.LATEST_INTRADAY}.npy"
    if cache.exists():
        return np.load(cache)
    out = np.full(ctx.outcome.shape, np.nan)
    col = {s: i for i, s in enumerate(ctx.panel.symbols)}
    row = {str(d.date()): t for t, d in enumerate(ctx.panel.dates)}
    folder = data.dataset_folder(data.LATEST_INTRADAY) / "raw" / "half_hours"
    for path in sorted(folder.glob("*.json.gz")):
        day = json.load(gzip.open(path))
        t = row.get(day["date"])
        for symbol, bars in day["bars"].items():
            if t is not None and symbol in col and bars:
                first = bars[0]
                if pd.Timestamp(first["t"]).tz_convert("America/New_York").strftime("%H:%M") == day["open"]:
                    out[t, col[symbol]] = first["c"]
    np.save(cache, out)
    return out


def split_sharpe(r, dates):
    return evaluate.sharpe(r[dates < data.SPLIT]), evaluate.sharpe(r[dates >= data.SPLIT])


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, days, dates = ctx.panel, ctx.days, ctx.dates
    out = plots.folder(STUDY)
    tonight, during, covered = late_day.earnings_nights(ctx)
    n = p.returns.shape[1]
    gap = np.vstack([np.full((1, n), np.nan), p.open_adj[1:] / p.close_adj[:-1] - 1])     # overnight INTO day t
    spy_gap = np.r_[np.nan, p.market_open[1:] / p.market_close[:-1] - 1]
    resid_gap = gap - ctx.beta * spy_gap[:, None]
    report = {}

    # A. check
    nxt_gap = np.vstack([resid_gap[1:], np.full((1, n), np.nan)])         # overnight after day t
    on, off = np.abs(nxt_gap[days][tonight[days]]), np.abs(nxt_gap[days][~tonight[days] & covered[None, :]])
    report["A"] = {"report_nights": int(np.isfinite(on).sum()), "median_abs_move_report_pct": float(np.nanmedian(on) * 100),
                   "median_abs_move_other_pct": float(np.nanmedian(off) * 100),
                   "share_of_report_nights_moving_over_3pct": float(np.nanmean(on > 0.03)),
                   "share_of_other_nights_moving_over_3pct": float(np.nanmean(off > 0.03))}
    print("A", report["A"], flush=True)

    # B. what earnings nights do to the main book
    held = late_day.holdings(ctx, "TDA")
    pnl = held[days] * np.nan_to_num(ctx.outcome[days])
    base = pd.Series(pnl.sum(axis=1), index=dates)
    rep = tonight[days]
    worst = base.nsmallest(10).index
    report["B"] = {"share_of_gross_in_reporters": float(np.abs(held[days])[rep].sum() / np.abs(held[days]).sum()),
                   "reporter_bps_per_dollar": float(pnl[rep].sum() / np.abs(held[days])[rep].sum() * 1e4),
                   "other_bps_per_dollar": float(pnl[~rep].sum() / np.abs(held[days])[~rep].sum() * 1e4),
                   "share_of_daily_variance_from_reporters": float(1 - np.var((pnl * ~rep).sum(axis=1)) / np.var(base.values)),
                   "share_of_10_worst_days_loss_from_reporters": float(sum((pnl[dates.get_loc(d)] * rep[dates.get_loc(d)]).sum() for d in worst) / base[worst].sum())}
    print("B", report["B"], flush=True)

    # C. reversal or continuation for reporters (signal against the 3:50-to-open move, both relative to SPY)
    move = ctx.outcome - ctx.beta * np.c_[np.nan_to_num(p.market_close / ctx.intraday["spy_price_10"]) * (1 + np.r_[spy_gap[1:], np.nan]) - 1]
    rel_sig, rel_move = np.full(move.shape, np.nan), np.full(move.shape, np.nan)
    for t in days:                                    # each value minus the average of the other members of its peer group
        rel_sig[t] = signals.minus_group_mean(ctx.signal[t], ctx.group[t])
        rel_move[t] = signals.minus_group_mean(move[t], ctx.group[t])
    rows = []
    for who, mask in (("reporters", tonight), ("others", ~tonight & covered[None, :])):
        for period, sel in (("before 2024", dates < data.SPLIT), ("2024 on", dates >= data.SPLIT)):
            m = mask[days][sel] & np.isfinite(rel_sig[days][sel]) & np.isfinite(rel_move[days][sel])
            rho = spearmanr(rel_sig[days][sel][m], rel_move[days][sel][m]).statistic
            rows.append({"stocks": who, "period": period, "stock_days": int(m.sum()), "rank_corr_signal_vs_next_move": rho})
    report["C"] = rows
    print(pd.DataFrame(rows).round(4).to_string(index=False), flush=True)
    continuation = next(r for r in rows if r["stocks"] == "reporters" and r["period"] == "before 2024")["rank_corr_signal_vs_next_move"] > 0

    # D. book changes
    same_group = np.zeros_like(tonight)
    for t in days:
        g = ctx.group[t]
        bad = np.unique(g[tonight[t] & (g >= 0)])
        same_group[t] = np.isin(g, bad) & (g >= 0)
    versions = {"Main book (no earnings information)": held,
                "Leave out reporters": late_day.holdings(ctx, "TDA", exclude=tonight),
                "Leave out reporters' whole peer group": late_day.holdings(ctx, "TDA", exclude=same_group)}
    if continuation:
        flipped = np.where(tonight, -ctx.signal, ctx.signal)
        versions["Bet with the late move for reporters"] = late_day.holdings(ctx, "TDA", signal=flipped)
    versions["PCA book (study 22)"] = late_day.holdings(ctx, "PCA", 15)
    versions["PCA book, leave out reporters"] = late_day.holdings(ctx, "PCA", 15, exclude=tonight)
    rows = []
    for name, h in versions.items():
        r = late_day.daily_returns(ctx, h).to_numpy()
        ref = base.values if not name.startswith("PCA") else late_day.daily_returns(ctx, versions["PCA book (study 22)"]).to_numpy()
        s, lo, hi = evaluate.sharpe_ci(r)
        d, dl, dh = evaluate.sharpe_difference_ci(r, ref)
        early, late = split_sharpe(r, dates)
        rows.append({"version": name, "sharpe": s, "low": lo, "high": hi, "before_2024": early, "from_2024": late,
                     "minus_reference": d, "diff_low": dl, "diff_high": dh, "bps_per_day": r.mean() * 1e4,
                     "worst_day_bps": r.min() * 1e4, "pct_per_year_10x": evaluate.performance(10 * r)["cagr_pct"]})
    report["D"] = rows
    print(pd.DataFrame(rows).round(2).to_string(index=False), flush=True)

    # E. projection: reporters' opening jump -> peers' move from 10:00 to 3:50
    ten = price_at_ten(ctx)
    day_move = ctx.intraday["price_10"] / ten - 1
    spy_day = ctx.intraday["spy_price_10"] / price_at_ten_spy(ctx) - 1
    resid_day = day_move - ctx.beta * spy_day[:, None]
    reported_into = np.vstack([np.zeros((1, n), bool), tonight[:-1]])        # news arrived before day t's open
    rows, series = [], {}
    nearest = nearest_neighbours(ctx, days, reported_into)
    for peers in ("TDA group", "Sector", "Nearest 5 by correlation"):
        r = np.full(len(days), np.nan)
        info = []
        for k, t in enumerate(days):
            rep_t = reported_into[t] & np.isfinite(resid_gap[t]) & (ctx.group[t] != signals.NOT_USED)
            if not rep_t.any():
                continue
            sig = np.full(n, np.nan)
            if peers == "Nearest 5 by correlation":
                for j, near in nearest.get(t, {}).items():
                    hits = near[rep_t[near]]
                    if len(hits) and not reported_into[t, j]:
                        sig[j] = resid_gap[t, hits].mean()
            else:
                label = ctx.group[t] if peers == "TDA group" else ctx.sector
                for g in np.unique(label[rep_t]):
                    if peers == "TDA group" and g < 0:
                        continue
                    members = (label == g) & ~reported_into[t] & (ctx.group[t] != signals.NOT_USED)
                    sig[members] = resid_gap[t, rep_t & (label == g)].mean()
            ok = np.isfinite(sig) & np.isfinite(resid_day[t]) & np.isfinite(ctx.sigma[t]) & np.isfinite(resid_gap[t])
            st = np.flatnonzero(ok)
            if len(st) < 10 or np.ptp(sig[st]) == 0:
                continue
            cols = np.column_stack([np.ones(len(st)), ctx.beta[t, st]])
            h, _ = portfolio.neutral_book(-sig[st], cols, 1 / ctx.sigma[t, st] ** 2)         # minus: neutral_book bets against
            r[k] = h @ day_move[t, st]
            info.append({"rho_peer_move": spearmanr(sig[st], resid_day[t, st]).statistic,
                         "rho_peer_own_gap": spearmanr(sig[st], resid_gap[t, st]).statistic})
        traded = np.isfinite(r)
        x = r[traded]
        s, lo, hi = evaluate.sharpe_ci(x)
        early, late = split_sharpe(x, dates[traded])
        info = pd.DataFrame(info)
        series[peers] = pd.Series(r, index=dates)
        rows.append({"peers": peers, "days_traded": int(traded.sum()), "sharpe_on_days_traded": s, "low": lo, "high": hi,
                     "before_2024": early, "from_2024": late, "bps_per_trading_day": x.mean() * 1e4,
                     "median_rank_corr_with_peer_move_10_to_350": info.rho_peer_move.median(),
                     "median_rank_corr_with_peer_own_opening_jump": info.rho_peer_own_gap.median()})
    report["E"] = rows
    print(pd.DataFrame(rows).round(3).to_string(index=False), flush=True)
    both = pd.concat([series["TDA group"], series["Sector"]], axis=1).dropna()
    report["E_tda_minus_sector"] = evaluate.sharpe_difference_ci(both.iloc[:, 0].to_numpy(), both.iloc[:, 1].to_numpy())
    combined = base.add(series["TDA group"].fillna(0) * 0.5, fill_value=0)
    report["E_corr_with_main"] = float(series["TDA group"].corr(base))
    report["E_main_plus_half_projection_sharpe"] = evaluate.sharpe(combined.to_numpy())
    print("E extras", {k: report[k] for k in ("E_tda_minus_sector", "E_corr_with_main", "E_main_plus_half_projection_sharpe")}, flush=True)

    # F. days since the last report
    since = np.full(ctx.outcome.shape, 999)
    last = np.full(n, -10_000)
    for t in range(len(p.dates)):
        last = np.where(reported_into[t], t, last)
        since[t] = t - last
    rows = []
    gross = np.abs(held[days])
    for name, lo_, hi_ in (("first day after the report", 0, 0), ("1 to 5 days after", 1, 5), ("6 to 20 days after", 6, 20), ("more than 20 days", 21, 998)):
        m = (since[days] >= lo_) & (since[days] <= hi_) & covered[None, :] & ~rep
        for period, sel in (("before 2024", dates < data.SPLIT), ("2024 on", dates >= data.SPLIT)):
            mm = m & sel[:, None]
            rows.append({"bucket": name, "period": period, "share_of_gross": gross[mm].sum() / gross[sel].sum(),
                         "bps_per_dollar": pnl[mm].sum() / gross[mm].sum() * 1e4})
    report["F"] = rows
    print(pd.DataFrame(rows).round(2).to_string(index=False), flush=True)
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


def nearest_neighbours(ctx, days, reported_into, count=5):
    """{day: {stock: its `count` most correlated other eligible stocks}} on days with a reporter."""
    p, out = ctx.panel, {}
    for t in days:
        if not reported_into[t].any():
            continue
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - late_day.WINDOW:t, cols], p.market[t - late_day.WINDOW:t])
        corr = geo.corr - 2 * np.eye(len(cols))
        top = np.argsort(-corr, axis=1)[:, :count]
        out[t] = {int(cols[i]): cols[top[i]] for i in range(len(cols))}
    return out


def price_at_ten_spy(ctx):
    """SPY's 10:00 am price (close of its first 30-minute bar)."""
    cache = plots.RESULTS / "_cache" / f"spy_1000_{data.LATEST_INTRADAY}.npy"
    if cache.exists():
        return np.load(cache)
    out = np.full(len(ctx.panel.dates), np.nan)
    row = {str(d.date()): t for t, d in enumerate(ctx.panel.dates)}
    for path in sorted((data.dataset_folder(data.LATEST_INTRADAY) / "raw" / "half_hours").glob("*.json.gz")):
        day = json.load(gzip.open(path))
        bars = day["bars"].get("SPY", [])
        if day["date"] in row and bars:
            out[row[day["date"]]] = bars[0]["c"]
    np.save(cache, out)
    return out


if __name__ == "__main__":
    main()
