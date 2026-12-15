"""s62. The night + day book after trading costs, on study 61's window (entries to December 3, 2026).

Asked December 15 for the slides: once night + day is introduced, its numbers should be the ones quoted, costs
included. NUMBERS.md had costs for the night book only. The day arm's cost (study 35) was on an older book, before
the late-volume weight and study 59's day-arm fix, and ended November 9.

Nothing here is new design: study 61's books and study 35's cost rules, fixed before running.
  Books: the night book (fast and worked) with the late-volume weight; study 59's fixed day arm; night + day with
  the day arm scaled to the night's trailing 126-day risk (study 61's combine). TDA + PCA and PCA only.
  Dollars traded per event (study 35):
      day entry 10:00-10:30      |w D|                    at the morning spread (average of 10:00, 10:15, 10:30)
      3:50 handover              |N - w D| (netted)       at the 3:50 spread (study 41 uses it for both timings)
      night exit, next open      |N|                      opening auction: no spread
  The SEC fee (0.206 bps of dollars sold; a dollar-neutral book sells about half of what it trades) in every case.
  Spreads: quarter-median measured spreads per stock (study 35's data, sampled every 5th day to December 2).
  Paired tests (60-day blocks, 2,000 draws): night + day minus the night alone, and TDA + PCA minus PCA only in
  night + day, each after the effective spread.
Checks: the gross series equal study 61's; the night alone after costs equals study 61's (NUMBERS.md section 2).

    conda run -n tda python equity/studies/s62_night_day_costs.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots

STUDY = "s62_night_day_costs"
END = pd.Timestamp("2026-12-04")          # every entry before this date (study 61)
RES = plots.RESULTS


def day_holdings(c):
    """Study 61's day_arm, returning the holdings as well as the daily series."""
    from s28_plain_blend import nearest_weight
    from s34_day_arm_checks import morning_bars
    from s59_day_check import restore_exits
    p = c.panel
    m = morning_bars(c)
    skip = np.roll(late_day.earnings_nights(c)[0] | data.corporate_actions(p), 1, axis=0)
    sig = np.log(m["p1000"] * (p.close_adj / p.close_raw) / np.roll(p.close_adj, 1, axis=0))
    live = dataclasses.replace(c, outcome=np.zeros_like(sig))
    at10 = lambda kind, weight=None: late_day.holdings(live, kind, signal=sig, form="rank_ties", exclude=skip, weight=weight)
    pca, tda = at10("PCA"), at10("TDA", nearest_weight(c, c.group))
    books = {"TDA + PCA": late_day.blend(tda, pca), "PCA only": pca}
    x, entry = c.intraday["price_10"], m["v1000"]
    restored = restore_exits(c, x, np.logical_or.reduce([h != 0 for h in books.values()]) & ~np.isfinite(x))
    price = np.where(~np.isfinite(restored) & np.isfinite(entry), p.close_raw, restored)
    series = {k: pd.Series(np.nansum(h[c.days] * (price[c.days] / entry[c.days] - 1), axis=1), index=c.dates) for k, h in books.items()}
    return books, series


def main():
    import s41_headline
    from s33_day_night import diff_test
    from s35_day_night_costs import SEC_BPS, per_day, spread_tables
    np.seterr(invalid="ignore", divide="ignore")
    out = plots.folder(STUDY)
    ctx0 = late_day.load()
    fast, nxt = late_day.official_outcomes(ctx0)
    ctx = dataclasses.replace(ctx0, outcome=fast)
    p, days, dates = ctx.panel, ctx.days, ctx.dates
    worked = (p.close_raw / s41_headline.vwap_350_400(ctx)) * (1 + nxt) - 1
    tonight, _, _ = late_day.earnings_nights(ctx)
    m = late_day.late_volume_weight(ctx)
    N = {"TDA + PCA": late_day.recommended(ctx), "PCA only": late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=m)}
    D, d = day_holdings(ctx0)
    gross = lambda h, o: pd.Series(np.nansum(h[days] * o[days], axis=1), index=dates)
    keep = dates < END

    # checks against study 61's saved series
    s61 = RES / "s61_final_numbers"
    night61 = pd.read_csv(s61 / "daily_returns.csv", index_col=0, parse_dates=True)
    more61 = pd.read_csv(s61 / "daily_returns_more.csv", index_col=0, parse_dates=True)
    diff = lambda a, b: float((a[keep] - b.reindex(dates[keep])).abs().max())
    check = {"night fast equals study 61": diff(gross(N["TDA + PCA"], fast), night61["3:50 signal / 3:50 fill"].fillna(0)),
             "night worked equals study 61": diff(gross(N["TDA + PCA"], worked), night61["3:50 signal / 3:50-4:00 average fill"].fillna(0)),
             "day arm equals study 61": diff(d["TDA + PCA"], more61["day arm | TDA + PCA"]),
             "day arm PCA only equals study 61": diff(d["PCA only"], more61["day arm | PCA only"])}

    _, tables = spread_tables(p)
    half = {(g, k): per_day(tables, p, p.dates, (g, k))[days] for g in ("morning", "close-10") for k in ("quoted_half", "effective_half")}
    fills = (("midpoint", None), ("effective spread", "effective_half"), ("cross the spread", "quoted_half"))
    risk = lambda r: r.rolling(126, min_periods=60).std().shift(1)
    zero = np.zeros((len(days), p.returns.shape[1]))
    report, nets, gross_series = {"books": {}}, {}, {}

    def score(name, ret, entry_day, swap, exit_night):
        traded = np.nansum(entry_day, 1) + np.nansum(swap, 1) + np.nansum(exit_night, 1)
        sold = traded / 2
        row = {"gross_sharpe": evaluate.sharpe(ret[keep].to_numpy()), "gross_bps_per_day": float(ret[keep].mean() * 1e4),
               "traded_per_day": float(traded[keep].mean())}
        for label, kind in fills:
            spread = 0 if kind is None else (np.nansum(entry_day * half[("morning", kind)], 1)
                                             + np.nansum(swap * half[("close-10", kind)], 1)) / 1e4
            net = ret - spread - sold * SEC_BPS / 1e4
            nets[(name, label)] = net
            x = net[keep].to_numpy()
            sh, lo, hi = evaluate.sharpe_ci(x)
            early = dates[keep] < data.SPLIT
            row[label] = {"net_sharpe": sh, "low": lo, "high": hi, "net_bps_per_day": float(x.mean() * 1e4),
                          "cost_bps_per_day": float((ret[keep] - net[keep]).mean() * 1e4),
                          "before_2024": evaluate.sharpe(x[early]), "from_2024": evaluate.sharpe(x[~early]),
                          "pct_a_year_at_10x_simple": float(x.mean() * 252 * 10 * 100)}
        report["books"][name] = row

    for h in ("TDA + PCA", "PCA only"):
        Dd = D[h][days]
        score(f"day arm | {h}", d[h], np.abs(Dd), np.abs(Dd), zero)
        for t, o in (("fast", fast), ("worked", worked)):
            r_n = gross(N[h], o)
            w = (risk(r_n) / risk(d[h])).fillna(1.0).clip(0.25, 4)
            Nd, Dw = N[h][days], Dd * w.to_numpy()[:, None]
            score(f"night {t} | {h}", r_n, zero, np.abs(Nd), np.abs(Nd))
            gross_series[f"night {t} + day | {h}"] = r_n + w * d[h]
            score(f"night {t} + day | {h}", gross_series[f"night {t} + day | {h}"], np.abs(Dw), np.abs(Nd - Dw), np.abs(Nd))
    for t in ("fast", "worked"):
        check[f"night {t} + day equals study 61"] = diff(gross_series[f"night {t} + day | TDA + PCA"], more61[f"night {t} + day | TDA + PCA"])

    report["tests"] = {}
    for t in ("fast", "worked"):
        for label in ("effective spread", "midpoint"):
            a = lambda name: nets[(name, label)][keep].to_numpy()
            report["tests"][f"{t}, {label}: night + day minus night alone"] = diff_test(a(f"night {t} + day | TDA + PCA"), a(f"night {t} | TDA + PCA"), 1)
            report["tests"][f"{t}, {label}: night + day, TDA + PCA minus PCA only"] = diff_test(a(f"night {t} + day | TDA + PCA"), a(f"night {t} + day | PCA only"), 1)
    report["checks"] = check
    report["window"] = f"entries {dates[keep][0].date()} to {dates[keep][-1].date()}"

    for k, v in report["books"].items():
        print(f"{k:38s} gross {v['gross_sharpe']:.2f}  traded {v['traded_per_day']:.2f}  " + "  ".join(
            f"{f}: {v[f]['net_sharpe']:.2f} ({v[f]['low']:.2f} to {v[f]['high']:.2f}) {v[f]['net_bps_per_day']:.2f} bps" for f, _ in fills))
    for k, v in report["tests"].items():
        print(f"{k:60s} {v['diff']:+.2f} ({v['low']:+.2f} to {v['high']:+.2f})")
    print(json.dumps(check, indent=1))
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))
    pd.DataFrame({f"{a} | {b}": v[keep] for (a, b), v in nets.items()}).to_csv(out / "daily_net_returns.csv")


if __name__ == "__main__":
    main()
