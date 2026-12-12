"""s35. Spreads at the times the day and night arms trade, and what they cost.

Data: market_data/datasets/equity_spreads_2017_2026-12-02 (every 5th trading day; national best bid/offer and
trades in the seconds before 10:00, 10:15, 10:30, 3:45 and 3:50). Data to December 2; returns 2017 - Nov 9.

Design fixed before results:
  Spread per stock, quarter and time: the median over that quarter's sampled days (as study 12 did), applied to
  every day of the quarter. Morning = average of 10:00, 10:15 and 10:30; swap = average of 3:45 and 3:50.
  Books (all TDA + PCA, study 33/34 construction): night (ten-minute and fast), day arm A, and day + night
  (ten-minute, equal risk). Dollars traded per event:
      day entry 10:00-10:30      |D|                      at the morning spread
      3:40-3:50 handover         |N - D| (netted)         at the swap spread (fast night: 3:50 spread)
      night exit, next open      |N|                      opening auction: no spread
  Three ways of filling: half the quoted spread (crossing the market), the measured effective half-spread of
  round-lot trades (what trades actually paid), the midpoint (no spread). The SEC fee (0.206 bps of dollars
  sold, 2026 rate) in all three. Break-even per-share fee at $10M capital x 10 ($100M per arm).

Added after the first full run had been seen:
  The night book entered in the closing auction instead of at 3:40-3:50 (signal at 3:50 or 3:40; out in the
  opening auction), which pays no spread, only the SEC fee: study 12's version B, on the current book.
  Four paired Sharpe tests (60-day blocks, Bonferroni for 4): day arm added vs night alone at the effective
  spread (both timings); night fast at 3:50 vs the closing-auction book, at the effective and quoted spread.

    conda run -n tda python equity/studies/s35_day_night_costs.py
"""
import dataclasses
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots
from s26_recommended import bar_prices
from s33_day_night import diff_test
from s34_day_arm_checks import morning_bars

STUDY = "s35_day_night_costs"
SPREADS = data.REPO / "market_data/datasets/equity_spreads_2017_2026-12-02"
SEC_BPS = 0.206
GROUPS = {"morning": ["10:00", "10:15", "10:30"], "swap": ["close-15", "close-10"], "close-10": ["close-10"]}
FILLS = (("quoted_half", "cross the spread"), ("effective_half", "effective spread"), (None, "midpoint"))


def spread_tables(panel):
    """Per (quarter, stock, group): median quoted half-spread and median effective half-spread, in bps."""
    rows = []
    for path in sorted((SPREADS / "days").glob("*.json.gz")):
        d = json.load(gzip.open(path))
        for label, m in d["moments"].items():
            for s, v in m["symbols"].items():
                rows.append((d["date"], label, s, v["median_spread_bps"] / 2, v.get("effective_half_spread_bps", np.nan),
                             v.get("inside_share", np.nan), v.get("shares", 0)))
    t = pd.DataFrame(rows, columns=["date", "moment", "symbol", "quoted_half", "effective_half", "inside", "shares"])
    t["quarter"] = pd.PeriodIndex(pd.to_datetime(t.date), freq="Q")
    out = {}
    for g, labels in GROUPS.items():
        sub = t[t.moment.isin(labels)].groupby(["date", "quarter", "symbol"])[["quoted_half", "effective_half"]].mean().reset_index()
        q = sub.groupby(["quarter", "symbol"])[["quoted_half", "effective_half"]].median()
        out[g] = q
    return t, out


def per_day(tables, panel, dates, which):
    """Days x stocks half-spread (bps) for one moment group and kind; quarter-stock median, else the quarter's median stock."""
    q = tables[which[0]][which[1]].unstack("symbol").reindex(columns=panel.symbols)
    q = q.apply(lambda r: r.fillna(r.median()), axis=1)
    quarters = pd.PeriodIndex(dates, freq="Q")
    return q.reindex(quarters).ffill().bfill().to_numpy()


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, dates, days = ctx.panel, ctx.dates, ctx.days
    seen = dates < data.FIRST_UNSEEN
    early = dates[seen] < data.SPLIT
    out = plots.folder(STUDY)
    n = p.returns.shape[1]
    lag = lambda a: np.vstack([np.full((1, n), np.nan), a[:-1]])
    nxt = np.vstack([p.open_adj[1:] / p.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    adj = p.close_adj / p.close_raw
    tonight, _, _ = late_day.earnings_nights(ctx)
    last_night = lag(tonight.astype(float)) > 0
    near = late_day.nearest_peer_weight(ctx)
    m = morning_bars(ctx)
    avg_340, _ = bar_prices(ctx)
    s340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)

    o_day = ctx.intraday["price_10"] / m["v1000"] - 1
    c = dataclasses.replace(ctx, outcome=o_day)
    sig_day = np.log(m["p1000"] * adj / lag(p.close_adj))
    D = late_day.blend(late_day.holdings(c, "TDA", exclude=last_night, signal=sig_day, weight=near),
                       late_day.holdings(c, "PCA", 15, exclude=last_night, signal=sig_day))
    books = {"night ten": (late_day.recommended(ctx, signal=s340, late_volume=False), (p.close_raw / avg_340) * (1 + nxt) - 1),
             "night fast": (late_day.recommended(ctx, late_volume=False), ctx.outcome)}
    at_close = dataclasses.replace(ctx, outcome=nxt)          # eligibility and return: official close to next open
    auctions = {"night auction, 3:50 signal": late_day.recommended(at_close, late_volume=False),
                "night auction, 3:40 signal": late_day.recommended(at_close, signal=s340, late_volume=False)}
    gross = lambda h, o: pd.Series(np.nansum(h[days] * o[days], axis=1), index=dates)
    r_day = gross(D, o_day)
    vol = lambda r: r.rolling(126, min_periods=60).std().shift(1)

    raw, tables = spread_tables(p)

    hs = {(g, k): per_day(tables, p, p.dates, (g, k)) for g in GROUPS for k in ("quoted_half", "effective_half")}
    price = p.close_raw
    results, nets = {}, {}

    def score(name, ret, entry_day, swap, exit_night, swap_group):
        """Dollars traded per event (days x stocks) -> net results for each way of filling.
        swap_group None: the late-day trade is in the closing auction, so no fill pays a spread."""
        traded = entry_day.sum(1) + swap.sum(1) + exit_night.sum(1)
        sold = traded / 2                     # a dollar-neutral book sells about half of what it trades
        shares = np.nansum((entry_day + swap + exit_night) / price[days], axis=1)
        row = {"gross_sharpe": evaluate.sharpe(ret[seen]), "gross_bps_per_day": ret[seen].mean() * 1e4,
               "traded_per_day": float(traded[seen].mean())}
        for kind, label in (FILLS if swap_group else ((None, "auctions only"),)):
            spread_cost = 0 if kind is None else (np.nansum(entry_day * hs[("morning", kind)][days], 1)
                                                  + np.nansum(swap * hs[(swap_group, kind)][days], 1)) / 1e4
            net = ret - spread_cost - sold * SEC_BPS / 1e4
            nets[(name, label)] = net
            x = net[seen].to_numpy()
            sh, lo, hi = evaluate.sharpe_ci(x)
            row[label] = {"net_bps_per_day": x.mean() * 1e4, "cost_bps_per_day": (ret[seen] - net[seen]).mean() * 1e4,
                          "net_sharpe": sh, "low": lo, "high": hi, "before_2024": evaluate.sharpe(x[early]),
                          "from_2024": evaluate.sharpe(x[~early]), "pct_a_year_at_10x": x.mean() * 252 * 10 * 100,
                          "breakeven_cents_per_share": x.mean() / np.mean(shares[seen]) * 100}
        results[name] = row

    none = np.zeros((len(days), n))
    for night_name, (N, o_n) in books.items():
        r_n = gross(N, o_n)
        w = (vol(r_n) / vol(r_day)).fillna(1.0).clip(0.25, 4).to_numpy()
        swap_group = "swap" if night_name == "night ten" else "close-10"
        Nd, Dd = N[days], D[days] * w[:, None]
        score(f"{night_name} alone", r_n, none, np.abs(Nd), np.abs(Nd), swap_group)
        score(f"{night_name} + day", r_n + pd.Series(w, index=dates) * r_day, np.abs(Dd), np.abs(Nd - Dd), np.abs(Nd), swap_group)
    score("day alone", r_day, np.abs(D[days]), np.abs(D[days]), none, "close-10")
    for name, H in auctions.items():
        score(name, gross(H, nxt), none, np.abs(H[days]), np.abs(H[days]), None)

    tests = {"night ten + day minus night ten alone, effective spread": ("night ten + day", "night ten alone", "effective spread", "effective spread"),
             "night fast + day minus night fast alone, effective spread": ("night fast + day", "night fast alone", "effective spread", "effective spread"),
             "night fast at 3:50, effective spread, minus closing auction (3:50 signal)": ("night fast alone", "night auction, 3:50 signal", "effective spread", "auctions only"),
             "night fast at 3:50, crossing the spread, minus closing auction (3:50 signal)": ("night fast alone", "night auction, 3:50 signal", "cross the spread", "auctions only")}
    report = {"books": results, "tests": {k: diff_test(nets[(a, fa)][seen].to_numpy(), nets[(b, fb)][seen].to_numpy(), len(tests))
                                          for k, (a, b, fa, fb) in tests.items()}}
    med = raw.groupby("moment")[["quoted_half", "effective_half", "inside"]].median()
    report["median_stock_by_moment"] = med.round(3).to_dict(orient="index")
    yr = raw.assign(year=pd.to_datetime(raw.date).dt.year).groupby(["year", "moment"])[["quoted_half", "effective_half"]].median()
    report["median_stock_by_year_moment"] = {f"{a} {b}": v for (a, b), v in yr.round(2).to_dict(orient="index").items()}
    # position-weighted half-spreads actually faced by each arm (seen period)
    wavg = lambda H, S: float(np.nansum(np.abs(H) * S) / np.nansum(np.abs(H) * np.isfinite(S)))
    report["position_weighted_half_spread_bps"] = {
        "day entry, quoted": wavg(D[days][seen], hs[("morning", "quoted_half")][days][seen]),
        "day entry, effective": wavg(D[days][seen], hs[("morning", "effective_half")][days][seen]),
        "night ten entry, quoted": wavg(books["night ten"][0][days][seen], hs[("swap", "quoted_half")][days][seen]),
        "night ten entry, effective": wavg(books["night ten"][0][days][seen], hs[("swap", "effective_half")][days][seen]),
        "night fast entry, quoted": wavg(books["night fast"][0][days][seen], hs[("close-10", "quoted_half")][days][seen]),
        "night fast entry, effective": wavg(books["night fast"][0][days][seen], hs[("close-10", "effective_half")][days][seen])}
    report["sample"] = {"days": int(raw.date.nunique()), "first": raw.date.min(), "last": raw.date.max()}

    print(json.dumps(report["median_stock_by_moment"], indent=1))
    print(json.dumps(report["position_weighted_half_spread_bps"], indent=1))
    for k, v in results.items():
        print(k, {a: (round(b, 2) if not isinstance(b, dict) else {kk: round(vv, 2) for kk, vv in b.items()}) for a, b in v.items()})
    for k, v in report["tests"].items():
        print(k, {a: round(b, 3) for a, b in v.items()})
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))
    yr.to_csv(out / "spreads_by_year.csv")
    pd.DataFrame({f"{a} | {b}": v for (a, b), v in nets.items()}).to_csv(out / "daily_net_returns.csv")


if __name__ == "__main__":
    main()
