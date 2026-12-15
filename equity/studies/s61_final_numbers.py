"""s61. Final numbers through December 3, 2026: the one source for the report and the slides.

Asked December 13 (wrap-up: a report and new slides). Earlier studies end their results on November 9 and report
the 17 later sessions apart, and the day-arm fix (study 59) came after study 52. Quoting from several studies mixes
windows and versions. This study recomputes every trading number the report and the slides quote on one window
and writes them to numbers_200.json / numbers_rest.json; NUMBERS.md in the results folder lists them in words.

Nothing here is new design. The one choice is the end date, fixed before running. US exchanges began overnight
sessions on December 6, 2026. The last entry whose exit (the next official open) came before that is December 3, so
the window is every trading day from February 2017 to December 3, 2026: the study window plus the 17 sessions
November 10 - December 3 on which no setting was chosen. Those 17 sessions are also reported alone.
"Before 2024 / 2024 on" keeps its meaning (settings were chosen before 2024).

Parts (all with the late-volume weight, as the recommended book since December 11):
  1. Study 41's code with the weight (= study 52) on the new window: the four timings, the ladder, measured
     costs, TDA + PCA vs PCA only at the worked timing, the earnings calendars.
  2. The day arm with study 59's fix (who is traded at 10:00 is decided without knowing whether a 3:50 price
     exists) and the night + day books; TDA + PCA vs PCA only in the day arm and in night + day.
  3. Hedge comparison on the night book, fast and worked: the market alone, sectors, plain clustering, one cut
     of the H0 tree, TDA groups, fitted per-stock peers (study 60's daily series), PCA; alone and in the blend.
  4. The late-volume effect (study 48's measure), study 60's earnings decomposition and no-trade interval.
  5. (TDAEQ_UNIVERSE=rest) The other 303 stocks, a research sample, not the book: the book's Sharpe, per-stock
     peers against TDA groups, the late-volume effect.
Checks: cut at November 9, each part reproduces its source study.

    TDAEQ_UNIVERSE unset:  python equity/studies/s61_final_numbers.py
    TDAEQ_UNIVERSE=rest:   python equity/studies/s61_final_numbers.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots, signals, volume

STUDY = "s61_final_numbers"
LAST_ENTRY = pd.Timestamp("2026-12-03")
END = pd.Timestamp("2026-12-04")          # every entry before this date
NOV9 = pd.Timestamp("2026-11-10")         # the old cut (data.FIRST_UNSEEN)
RES = plots.RESULTS


def stats(r, mask, ci=True):
    """Sharpe (95% interval), before 2024 / 2024 on, bps a day, % a year at 10x compounded."""
    r = r[mask]
    x = r.to_numpy()
    sh, lo, hi = evaluate.sharpe_ci(x) if ci else (evaluate.sharpe(x), np.nan, np.nan)
    early = r.index < data.SPLIT
    perf = evaluate.performance(10 * x)
    return {"sharpe": sh, "low": lo, "high": hi, "before_2024": evaluate.sharpe(x[early]), "from_2024": evaluate.sharpe(x[~early]),
            "bps_per_day": 1e4 * float(x.mean()), "sd_bps": 1e4 * float(x.std(ddof=1)), "pct_per_year_10x": perf["cagr_pct"],
            "vol_pct_10x": perf["vol_pct"], "max_drawdown_pct_10x": perf["max_drawdown_pct"],
            "worst_day_pct_10x": 1e3 * float(x.min()), "worst_day": str(r.idxmin().date()), "days": int(len(x))}


def last17(r):
    x = r[r.index >= NOV9]
    return {"days": int(len(x)), "bps_per_day": 1e4 * float(x.mean()), "positive_days": int((x > 0).sum()),
            "largest_day": str(x.idxmax().date()), "largest_day_bps": 1e4 * float(x.max()), "total_bps": 1e4 * float(x.sum())}


def yearly(r):
    return {int(y): float(v) for y, v in (1 + 10 * r).groupby(r.index.year).prod().sub(1).mul(100).items()}


def pair(a, b, mask, tests=1):
    from s33_day_night import diff_test
    t = diff_test(a[mask].to_numpy(), b[mask].to_numpy(), tests)
    early = a.index < data.SPLIT
    t["before_2024"] = evaluate.sharpe(a[mask & early]) - evaluate.sharpe(b[mask & early])
    t["from_2024"] = evaluate.sharpe(a[mask & ~early]) - evaluate.sharpe(b[mask & ~early])
    return t


def combine(n, d):
    """Studies 33/45/52: the day arm scaled to the night book's trailing 126-day risk."""
    risk = lambda r: r.rolling(126, min_periods=60).std().shift(1)
    return n + (risk(n) / risk(d)).fillna(1.0).clip(0.25, 4) * d


# ---------------------------------------------------------------- part 2: the day arm with study 59's fix
def day_arm(c):
    """Study 59 (s59_day_check): eligibility at 10:00 from the 10:00 signal and last night's mask only; the exit is
    the 3:50 bar, restored from the raw file where an earlier hole hid it, else the close. Returns daily series."""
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
    books = {"TDA + PCA": late_day.blend(tda, pca), "PCA only": pca, "TDA only": tda}
    x, entry = c.intraday["price_10"], m["v1000"]
    restored = restore_exits(c, x, np.logical_or.reduce([h != 0 for h in books.values()]) & ~np.isfinite(x))
    price = np.where(~np.isfinite(restored) & np.isfinite(entry), p.close_raw, restored)
    return {k: pd.Series(np.nansum(h[c.days] * (price[c.days] / entry[c.days] - 1), axis=1), index=c.dates) for k, h in books.items()}


def main_200():
    import s41_headline
    from s28_plain_blend import nearest_weight, plain_groups
    from s30_merge_and_cut import build as merge_and_cut
    from s60_astra_leads import lead2, lead3
    np.seterr(invalid="ignore", divide="ignore")
    out = plots.folder(STUDY)
    N = {"window": "entries 2017-02-02 to 2026-12-03 (exits to the 2026-12-04 official open)", "universe": "200"}

    # ---- part 1: study 41's code with the weight, window to December 3
    data.FIRST_UNSEEN = END
    s41_headline.main(STUDY, late_volume=True)
    data.FIRST_UNSEEN = NOV9
    (out / "report.json").rename(out / "headline_report.json")
    night = pd.read_csv(out / "daily_returns.csv", index_col=0, parse_dates=True)
    old = pd.read_csv(RES / "s52_headline_late_volume/daily_returns.csv", index_col=0, parse_dates=True)
    check = {"night series identical to study 52 (max abs difference)": float((night - old.reindex(night.index)).abs().max().max())}
    assert night.index[-1] == LAST_ENTRY
    allm, cut = night.index < END, night.index < NOV9
    head = json.loads((out / "headline_report.json").read_text())
    names = {"fast": "3:50 signal / 3:50 fill", "worked": "3:50 signal / 3:50-4:00 average fill",
             "3:40 worked": "3:40 signal / 3:40-3:50 average fill", "3:40 signal, 3:50 fill": "3:40 signal / 3:50 fill"}
    N["night"] = {}
    for k, col in names.items():
        r = night[col].fillna(0)
        N["night"][k] = {**stats(r, allm), "break_even_cents": head["timings"][col]["breakeven_cents"],
                         "yearly_pct_10x": yearly(r), "last_17_sessions": last17(r)}
        check[f"night {k}, cut at November 9"] = evaluate.sharpe(r[cut])
    N["night costs"] = head["costs"]
    N["ladder (fast)"] = head["ladder"]
    N["tda_vs_pca_worked"] = head["tda_vs_pca_worked"]
    N["earnings calendars"] = head["earnings_calendars"]

    # ---- shared pieces
    ctx0 = late_day.load()
    fast, nxt = late_day.official_outcomes(ctx0)
    ctx = dataclasses.replace(ctx0, outcome=fast)
    p, days, dates = ctx.panel, ctx.days, ctx.dates
    worked = (p.close_raw / s41_headline.vwap_350_400(ctx)) * (1 + nxt) - 1
    tonight, _, _ = late_day.earnings_nights(ctx)
    m = late_day.late_volume_weight(ctx)
    near = late_day.nearest_peer_weight(ctx)
    gross = lambda h, o: pd.Series(np.nansum(h[days] * o[days], axis=1), index=dates)
    H = lambda kind, group=None, weight=None, k=15, exclude=tonight: late_day.holdings(
        ctx if group is None else dataclasses.replace(ctx, group=group), kind, k, exclude=exclude, weight=weight)
    tda, pca = H("TDA", weight=near * m), H("PCA", weight=m)
    book = late_day.blend(tda, pca)
    check["book equals late_day.recommended"] = bool(np.allclose(book, late_day.recommended(ctx)))

    # ---- part 2: day arm (fixed) and night + day
    d = day_arm(ctx0)
    s59 = pd.read_csv(RES / "s59_slide_check/day_recheck_daily.csv", header=[0, 1], index_col=0, parse_dates=True)
    check["fixed day arm equals study 59 (max abs difference, TDA + PCA / PCA only)"] = [
        float((d["TDA + PCA"].reindex(s59.index) - s59["H0+PCA", "day"]).abs().max()),
        float((d["PCA only"].reindex(s59.index) - s59["PCA", "day"]).abs().max())]
    nights = {"fast": {"TDA + PCA": night[names["fast"]].fillna(0), "PCA only": gross(pca, fast)},
              "worked": {"TDA + PCA": night[names["worked"]].fillna(0), "PCA only": gross(pca, worked)}}
    N["day arm"] = {k: stats(r, allm) for k, r in d.items()}
    N["day arm"]["TDA + PCA"]["last_17_sessions"] = last17(d["TDA + PCA"])
    N["day arm"]["TDA + PCA minus PCA only"] = pair(d["TDA + PCA"], d["PCA only"], allm)
    N["day arm"]["TDA only minus PCA only"] = pair(d["TDA only"], d["PCA only"], allm)
    N["night + day"] = {}
    series = {"day arm | TDA + PCA": d["TDA + PCA"], "day arm | PCA only": d["PCA only"]}
    for t, nn in nights.items():
        both = {h: combine(nn[h], d[h]) for h in nn}
        series.update({f"night {t} + day | {h}": v for h, v in both.items()})
        N["night + day"][t] = {**stats(both["TDA + PCA"], allm), "yearly_pct_10x": yearly(both["TDA + PCA"]),
                               "last_17_sessions": last17(both["TDA + PCA"]),
                               "night + day minus night alone": pair(both["TDA + PCA"], nn["TDA + PCA"], allm),
                               "TDA + PCA minus PCA only": pair(both["TDA + PCA"], both["PCA only"], allm),
                               "PCA only": stats(both["PCA only"], allm, ci=False),
                               "correlation night vs day": float(nn["TDA + PCA"][allm].corr(d["TDA + PCA"][allm]))}
        check[f"night {t} + fixed day, cut at November 9 (study 59: fast 5.287)"] = evaluate.sharpe(both["TDA + PCA"][cut])

    # ---- part 3: hedge comparison (everything with the late-volume weight)
    grouped = ctx.group >= 0
    sector_same = np.where(ctx.group == signals.NOT_USED, signals.NOT_USED,
                           np.where(grouped, pd.factorize(p.sectors)[0][None, :], signals.NO_GROUP))
    _, plain = plain_groups(ctx)                                   # cut to group as many stocks as TDA (study 57's fair rule)
    plain100, _ = plain_groups(ctx)
    one_cut, _, _ = merge_and_cut(ctx)
    books = {"market only, TDA's stocks": H("PCA", k=0, weight=near * m, exclude=tonight | ~grouped),
             "sectors, TDA's stocks": H("TDA", group=sector_same, weight=near * m),
             "plain clustering, matched count": H("TDA", group=plain, weight=nearest_weight(ctx, plain) * m),
             "plain clustering, 100 groups": H("TDA", group=plain100, weight=nearest_weight(ctx, plain100) * m),
             "H0 tree, one cut": H("TDA", group=one_cut, weight=nearest_weight(ctx, one_cut) * m),
             "TDA groups": tda, "PCA 15": pca, "TDA + PCA (the book)": book}
    books["plain matched + PCA"] = late_day.blend(books["plain clustering, matched count"], pca)
    loc = pd.read_csv(RES / "s60_astra_leads/daily_bps_200.csv", index_col=0, parse_dates=True) / 1e4
    N["hedges"] = {}
    for t, o in (("fast", fast), ("worked", worked)):
        r = {k: gross(h, o) for k, h in books.items()}
        for k, col in (("per-stock peers", "local half"), ("per-stock peers, TDA's stocks", "local half, same names"),
                       ("per-stock peers + PCA", "local + PCA"), ("per-stock peers on TDA's stocks + PCA", "local, same names + PCA")):
            r[k] = loc[f"{t} | {col}"].reindex(dates).fillna(0)
        check[f"study 60's book series equals this one ({t})"] = float((loc[f"{t} | book (TDA + PCA)"].reindex(dates) - r["TDA + PCA (the book)"]).abs().max())
        series.update({f"night {t} | {k}": v for k, v in r.items()})
        g = {"books": {k: stats(v, allm) for k, v in r.items()}}
        for label, a, b in (("TDA groups minus the market alone", "TDA groups", "market only, TDA's stocks"),
                            ("TDA groups minus sectors", "TDA groups", "sectors, TDA's stocks"),
                            ("TDA groups minus plain clustering (matched count)", "TDA groups", "plain clustering, matched count"),
                            ("TDA groups minus plain clustering (100 groups)", "TDA groups", "plain clustering, 100 groups"),
                            ("persistence selection minus one cut of the same tree", "TDA groups", "H0 tree, one cut"),
                            ("TDA groups minus PCA 15", "TDA groups", "PCA 15"),
                            ("the book (TDA + PCA) minus PCA 15", "TDA + PCA (the book)", "PCA 15"),
                            ("the book minus plain matched + PCA", "TDA + PCA (the book)", "plain matched + PCA"),
                            ("per-stock peers + PCA minus the book", "per-stock peers + PCA", "TDA + PCA (the book)"),
                            ("per-stock peers on TDA's stocks + PCA minus the book", "per-stock peers on TDA's stocks + PCA", "TDA + PCA (the book)"),
                            ("per-stock peers minus TDA groups, halves alone", "per-stock peers", "TDA groups")):
            g[label] = pair(r[a], r[b], allm)
        N["hedges"][t] = g
    check["the book minus PCA 15, fast, cut at November 9 (study 49: +0.35)"] = (
        evaluate.sharpe(series["night fast | TDA + PCA (the book)"][cut]) - evaluate.sharpe(series["night fast | PCA 15"][cut]))

    # ---- part 4: late-volume effect, earnings decomposition, no-trade interval
    v = pd.read_csv(RES / "s48_volume_and_reversal/daily.csv", index_col=0, parse_dates=True)
    from s48_volume_and_reversal import interval
    N["late-volume effect (bps per dollar, top minus bottom third of late concentration, same move size)"] = {
        "all": interval(v.gap_L[v.index < END]), "two-test (97.5%)": interval(v.gap_L[v.index < END], 0.975),
        "top third": interval(v.L_third_2[v.index < END]), "bottom third": interval(v.L_third_0[v.index < END]),
        "before_2024": 1e4 * float(v.gap_L[v.index < data.SPLIT].mean()), "from_2024": 1e4 * float(v.gap_L[(v.index >= data.SPLIT) & (v.index < END)].mean()),
        "last_17_sessions": 1e4 * float(v.gap_L[v.index >= NOV9].mean())}
    check["late-volume effect cut at November 9 (study 48: +1.34)"] = interval(v.gap_L[v.index < NOV9])["mean_bps"]
    allc = np.asarray(ctx0.dates < END)
    w0 = (p.close_raw / s41_headline.vwap_350_400(ctx0)) * (1 + late_day.official_outcomes(ctx0)[1]) - 1
    N["earnings decomposition (worked)"] = lead3(ctx0, allc, w0, tonight, late_day.recommended(ctx0))
    N["no-trade interval (worked)"], _ = lead2(ctx0, allc, w0)

    pd.DataFrame(series).to_csv(out / "daily_returns_more.csv", float_format="%.8g")
    N["checks"] = check
    (out / "numbers_200.json").write_text(json.dumps(N, indent=2, default=float))
    print(json.dumps(check, indent=1, default=float))


def main_rest():
    from s48_volume_and_reversal import interval, matched_gap, multiplier
    np.seterr(invalid="ignore", divide="ignore")
    out = plots.folder(STUDY)
    N = {"window": "entries 2017-02-02 to 2026-12-03", "universe": "the other 303 S&P 500 stocks: a research sample, not the book"}
    loc = pd.read_csv(RES / "s60_astra_leads/daily_bps_rest.csv", index_col=0, parse_dates=True) / 1e4
    allm, cut = loc.index < END, loc.index < NOV9
    r = {k: loc[k].fillna(0) for k in loc.columns}
    N["night"] = {t: stats(r[f"{t} | book (TDA + PCA)"], allm) for t in ("fast", "worked")}
    N["night"]["fast"]["last_17_sessions"] = last17(r["fast | book (TDA + PCA)"])
    N["hedges"] = {}
    for t in ("fast", "worked"):
        N["hedges"][t] = {"books": {k: stats(r[f"{t} | {k}"], allm) for k in ("PCA alone", "TDA half", "local half", "local half, same names", "local + PCA", "local, same names + PCA")},
                          "the book minus PCA alone": pair(r[f"{t} | book (TDA + PCA)"], r[f"{t} | PCA alone"], allm),
                          "per-stock peers + PCA minus the book": pair(r[f"{t} | local + PCA"], r[f"{t} | book (TDA + PCA)"], allm, 2),
                          "per-stock peers on TDA's stocks + PCA minus the book": pair(r[f"{t} | local, same names + PCA"], r[f"{t} | book (TDA + PCA)"], allm, 2)}
    check = {"night fast cut at November 9 (study 56: 5.777)": evaluate.sharpe(r["fast | book (TDA + PCA)"][cut])}

    # the late-volume effect, study 56's primary measure
    ctx = late_day.load()
    p = ctx.panel
    vol = volume.load(p)
    L = volume.abnormal(vol["late"] / vol["shares"])
    tonight, _, _ = late_day.earnings_nights(ctx)
    R = late_day.blend(late_day.holdings(ctx, "TDA", exclude=tonight, weight=late_day.nearest_peer_weight(ctx)),
                       late_day.holdings(ctx, "PCA", 15, exclude=tonight))
    fast, _ = late_day.official_outcomes(ctx)
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    m_all = fast - ctx.beta * spy_night[:, None]
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    size = np.abs((ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma)
    rows = []
    for t in ctx.days:
        live = (R[t] != 0) & np.isfinite(m_all[t]) & np.isfinite(size[t])
        if live.sum() >= 30:
            gap, lv = matched_gap(R[t], m_all[t], L[t], size[t], live)
            rows.append({"date": p.dates[t], "gap_L": gap, "top": lv[2], "bottom": lv[0]})
    g = pd.DataFrame(rows).set_index("date")
    N["late-volume effect (bps per dollar, top minus bottom third of late concentration, same move size)"] = {
        "all": interval(g.gap_L[g.index < END]), "top third": interval(g.top[g.index < END]), "bottom third": interval(g.bottom[g.index < END]),
        "before_2024": 1e4 * float(g.gap_L[g.index < data.SPLIT].mean()), "from_2024": 1e4 * float(g.gap_L[(g.index >= data.SPLIT) & (g.index < END)].mean())}
    check["late-volume effect cut at November 9 (study 56: +1.83)"] = interval(g.gap_L[g.index < NOV9])["mean_bps"]
    N["checks"] = check
    (out / "numbers_rest.json").write_text(json.dumps(N, indent=2, default=float))
    print(json.dumps(check, indent=1, default=float))


if __name__ == "__main__":
    main_rest() if data.UNIVERSE == "rest" else main_200()
