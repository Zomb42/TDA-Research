"""s60. Closing the leads from Astra's audit (studies 58-59).

Design fixed December 13, 2026, before any of these numbers was computed: results/s60_astra_leads/DESIGN.md
(hash and time in DESIGN.sha256; later changes listed in it).

  Lead 1 (the test): study 58's fitted local peers (10 nearest stocks, nonnegative ridge weights) as the book's
         first half, in place of the TDA groups. P1: local + PCA minus the book; P2: the same with the local half
         restricted to the stocks the TDA half holds. Bonferroni 2, gross Sharpe, fast night.
  Lead 2: the break-even trading cost of study 58's no-trade interval (common width), on the 200 and the 303.
  Lead 3: why the prior-year earnings calendar lowers the Sharpe (the 200; description).

    python equity/studies/s60_astra_leads.py                        # the 200 (Leads 1-3)
    TDAEQ_UNIVERSE=rest python equity/studies/s60_astra_leads.py    # the 303, research only (Leads 1-2; run second)
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, factors, late_day, plots, signals
from s33_day_night import diff_test
from s35_day_night_costs import SEC_BPS, per_day, spread_tables
from s41_headline import calendar_proxy, vwap_350_400
from s58_costs import threshold_halves
from s58_geometry import local_weights

STUDY = "s60_astra_leads"
K, TESTS, BLOCK, DRAWS, WINDOW = 10, 2, 60, 2000, 252
DIVISORS = (6, 4, 9)          # 6 is study 58's frozen rule; 4 and 9 are a sensitivity check only


# ---------------------------------------------------------------- Lead 1
def local_halves(ctx, exclude, tilt, same_as):
    """Two local halves (days x stocks, $1 gross): on every stock the PCA half may hold, and on the stocks
    `same_as` holds. Each stock is bet against its distance from its fitted basket (e = s - W s) and hedged dollar
    for dollar with that basket (h = b - W'b); then cash and SPY beta are removed and the half scaled to $1."""
    p = ctx.panel
    out = {"all": np.zeros(ctx.outcome.shape), "same names": np.zeros(ctx.outcome.shape)}
    for t in ctx.days:
        ok = ((ctx.group[t] != signals.NOT_USED) & np.isfinite(ctx.signal[t]) & np.isfinite(ctx.sigma[t])
              & np.isfinite(ctx.outcome[t]) & ~exclude[t])                       # exactly the PCA half's list
        cols = p.eligible(t)
        geo = None
        for name, use in (("all", ok), ("same names", ok & (same_as[t] != 0))):
            st = np.flatnonzero(use)
            if len(st) < 30:
                continue
            if geo is None:
                geo = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t])
            pos = np.searchsorted(cols, st)
            assert np.array_equal(cols[pos], st)
            C = geo.corr[np.ix_(pos, pos)]
            off = C - 3 * np.eye(len(st))
            W = local_weights(C, list(np.argsort(-off, axis=1)[:, :K]))
            s = late_day.centred_ranks(ctx.signal[t, st])
            e = s - W @ s
            v = tilt[t, st] / ctx.sigma[t, st] ** 2 * (1 + late_day.centred_ranks(off.max(axis=1)))
            b = -v * e
            h = b - W.T @ b
            X = np.column_stack([np.ones(len(st)), ctx.beta[t, st]])
            h -= X @ np.linalg.lstsq(X, h, rcond=None)[0]
            h /= np.abs(h).sum()
            assert abs(h.sum()) < 1e-9 and abs(h @ ctx.beta[t, st]) < 1e-9
            out[name][t, st] = h
    return out


def stats(r, seen, early):
    x = r[seen].to_numpy()
    sh, lo, hi = evaluate.sharpe_ci(x)
    return {"sharpe": sh, "low": lo, "high": hi, "bps_per_day": 1e4 * float(x.mean()), "daily_sd_bps": 1e4 * float(x.std(ddof=1)),
            "before_2024": evaluate.sharpe(r[seen & early].to_numpy()), "from_2024": evaluate.sharpe(r[seen & ~early].to_numpy())}


# ---------------------------------------------------------------- Lead 2
def risk_matched(gross, base):
    """Study 58's trailing scaling: each book's size = base's trailing 126-day risk / its own, capped at $1."""
    risk = gross.rolling(126, min_periods=60).std().shift(1)
    return risk.rdiv(risk[base], axis=0).clip(upper=1).fillna(1)


def breakeven(g_alt, g_base, scale, block=BLOCK, draws=DRAWS):
    """c* = -(mean scaled gross difference) / (1 - mean scale): the round-trip cost per gross dollar (bps a day)
    above which the scaled alternative beats the base at matched risk, if both pay the same cost per dollar."""
    d, k = (scale * g_alt - g_base).to_numpy(), scale.to_numpy()
    rows = evaluate.block_resamples(len(d), block, draws, 0)
    boot = -d[rows].mean(1) / (1 - k[rows].mean(1))
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return {"breakeven_bps_per_gross_dollar": float(-d.mean() / (1 - k.mean())), "low": float(lo), "high": float(hi),
            "scaled_gross_difference_bps": float(d.mean()), "average_scale": float(k.mean())}


def lead2(ctx, seen, worked, widths=None):
    p, days = ctx.panel, ctx.days
    cal = calendar_proxy(p.dates, late_day.earnings_nights(ctx)[0], 1) | data.corporate_actions(p)
    costs = None
    if widths is None:                                   # the 200: study 58's daily median forecast cost
        _, table = spread_tables(p)
        q = table["close-10"]["effective_half"].unstack("symbol").reindex(columns=p.symbols)
        q = q.apply(lambda r: r.fillna(r.median()), axis=1)
        predicted = q.reindex(p.dates.to_period("Q") - 1).fillna(.75).to_numpy()
        cost = predicted + SEC_BPS + 20 / ctx.intraday["price_10"]
        widths = np.full(len(p.dates), np.nan)
        for t in days:
            valid = (ctx.group[t] != signals.NOT_USED) & np.isfinite(ctx.signal[t]) & np.isfinite(ctx.sigma[t]) & ~cal[t]
            widths[t] = np.median(cost[t, valid])
        eff = per_day(table, p, p.dates, ("close-10", "effective_half"))
        costs = lambda H: pd.Series(np.nansum(np.abs(H[days]) * np.isfinite(worked[days]) * (eff[days] + SEC_BPS), axis=1), index=ctx.dates)
    dummy = dataclasses.replace(ctx, outcome=np.zeros_like(ctx.outcome))        # as study 58: no outcome in eligibility
    m = late_day.late_volume_weight(dummy)
    books = {"original": late_day.blend(late_day.holdings(dummy, "TDA", exclude=cal, weight=late_day.nearest_peer_weight(dummy) * m),
                                        late_day.holdings(dummy, "PCA", exclude=cal, weight=m))}
    for div in DIVISORS:
        a, b = threshold_halves(ctx, cal, np.repeat(widths[:, None], len(p.symbols), axis=1) * 6 / div)
        books[f"interval, cost / {div}"] = late_day.blend(a, b)
    gross = pd.DataFrame({k: np.nansum(h[days] * worked[days], axis=1) * 1e4 for k, h in books.items()}, index=ctx.dates)
    scale = risk_matched(gross, "original")
    g, sc = gross[seen], scale[seen]
    out = {"width_rank_units_median": float(np.nanmedian(widths[days]) / 6),
           "books": {k: {"gross_bps": float(g[k].mean()), "gross_sharpe": evaluate.sharpe(g[k].to_numpy()),
                         "stocks_median": float(np.median((np.abs(books[k][days][seen]) > 1e-10).sum(1))),
                         "average_scale": float(sc[k].mean())} for k in books}}
    for k in books:
        if k != "original":
            out["books"][k]["breakeven"] = breakeven(g[k], g["original"], sc[k])
    if costs is not None:
        c = pd.DataFrame({k: costs(h) for k, h in books.items()})[seen]
        out["measured_cost_bps_per_gross_dollar_effective_and_fee"] = {k: float(c[k].mean()) for k in books}
        for k in books:
            if k != "original":
                d = (sc[k] * (g[k] - c[k]) - (g["original"] - c["original"])).to_numpy()
                lo, hi = evaluate.mean_ci(d, block=BLOCK, repetitions=DRAWS)[1:]
                out["books"][k]["net_gain_at_matched_risk_effective_and_fee_bps"] = {"value": float(d.mean()), "low": lo, "high": hi}
    return out, widths


# ---------------------------------------------------------------- Lead 3
def lead3(ctx, seen, worked, tonight, book):
    """Stock-nights the prior-year proxy holds but the filing-time book skips: how far each was from last year's
    filing + 364 days, and the Sharpe when each kind is also skipped (books rebuilt, so they stay neutral)."""
    p, days = ctx.panel, ctx.days
    proxy = calendar_proxy(p.dates, tonight, 1)
    missed = tonight & ~proxy
    gap = np.full(missed.shape, np.nan)
    for i in range(missed.shape[1]):
        nights = p.dates[tonight[:, i]]
        for t in np.flatnonzero(missed[:, i]):
            last = nights[(nights < p.dates[t] - pd.Timedelta(days=300)) & (nights > p.dates[t] - pd.Timedelta(days=430))]
            if len(last):
                gap[t, i] = np.abs((last + pd.Timedelta(days=364) - p.dates[t]).days).min()
    moved = missed & (gap <= 14)
    irregular = missed & ~moved
    cal = data.corporate_actions(p)
    dummy = dataclasses.replace(ctx, outcome=np.zeros_like(ctx.outcome))
    m = late_day.late_volume_weight(dummy)
    near = late_day.nearest_peer_weight(dummy)
    build = lambda ex: late_day.blend(late_day.holdings(dummy, "TDA", exclude=ex, weight=near * m),
                                      late_day.holdings(dummy, "PCA", exclude=ex, weight=m))
    daily = lambda h: pd.Series(np.nansum(h[days] * worked[days], axis=1), index=ctx.dates)[seen]
    P = build(proxy | cal)
    books = {"filing times (study 52)": book, "prior-year proxy (study 58)": P,
             "proxy, also skipping rescheduled reports": build(proxy | cal | moved),
             "proxy, also skipping irregular filings": build(proxy | cal | irregular),
             "proxy and filing times together": build(proxy | cal | tonight)}
    held = (P != 0)[days][seen]
    pnl = lambda mask: pd.Series(np.nansum((P * worked * mask)[days], axis=1), index=ctx.dates)[seen]
    rp = daily(P)
    out = {"held stock-nights the proxy misses": int((held & missed[days][seen]).sum()),
           "of which rescheduled (within 14 days of last year + 364)": int((held & moved[days][seen]).sum()),
           "of which irregular or no filing a year earlier": int((held & irregular[days][seen]).sum()),
           "gap_days_quantiles_held": {q: float(np.nanquantile(gap[days][seen][held & missed[days][seen]], q)) for q in (.25, .5, .75, .9)},
           "proxy book daily variance (bps^2)": float((1e4 * rp).var()),
           "variance without the missed nights' P&L": float((1e4 * (rp - pnl(missed))).var()),
           "variance without the rescheduled nights' P&L": float((1e4 * (rp - pnl(moved))).var()),
           "variance without the irregular nights' P&L": float((1e4 * (rp - pnl(irregular))).var()),
           "books": {k: {"sharpe": evaluate.sharpe(daily(h).to_numpy()), "bps": 1e4 * float(daily(h).mean()),
                         "sd_bps": 1e4 * float(daily(h).std(ddof=1))} for k, h in books.items()}}
    return out


def main():
    np.seterr(invalid="ignore", divide="ignore")
    universe = data.UNIVERSE or "200"
    ctx = late_day.load()
    p, days, dates = ctx.panel, ctx.days, ctx.dates
    seen, early = np.asarray(dates < data.FIRST_UNSEEN), np.asarray(dates < data.SPLIT)
    out = plots.folder(STUDY)
    report = {"universe": universe, "latest": data.LATEST}

    tonight, _, _ = late_day.earnings_nights(ctx)
    mL = late_day.late_volume_weight(ctx)
    tda = late_day.holdings(ctx, "TDA", exclude=tonight, weight=late_day.nearest_peer_weight(ctx) * mL)
    pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=mL)
    book = late_day.blend(tda, pca)
    assert np.allclose(book, late_day.recommended(ctx))
    fast, nxt = late_day.official_outcomes(ctx)
    worked = (p.close_raw / vwap_350_400(ctx)) * (1 + nxt) - 1
    daily = lambda h, o=fast: pd.Series(np.nansum(h[days] * o[days], axis=1), index=dates)

    # Lead 1
    local = local_halves(ctx, tonight, mL, tda)
    books = {"book (TDA + PCA)": book, "local + PCA": late_day.blend(local["all"], pca),
             "local, same names + PCA": late_day.blend(local["same names"], pca), "PCA alone": pca,
             "TDA half": tda, "local half": local["all"], "local half, same names": local["same names"]}
    fast_r = {k: daily(h) for k, h in books.items()}
    worked_r = {k: daily(h, worked) for k, h in books.items()}
    B = fast_r["book (TDA + PCA)"][seen].to_numpy()
    L1 = {"code_check_book_fast": evaluate.sharpe(B), "code_check_book_worked": evaluate.sharpe(worked_r["book (TDA + PCA)"][seen].to_numpy()),
          "PRIMARY": {"P1 local + PCA minus the book": diff_test(fast_r["local + PCA"][seen].to_numpy(), B, TESTS),
                      "P2 local (same names) + PCA minus the book": diff_test(fast_r["local, same names + PCA"][seen].to_numpy(), B, TESTS)},
          "fast": {k: stats(r, seen, early) for k, r in fast_r.items()},
          "worked": {k: stats(r, seen, early) for k, r in worked_r.items()},
          "stocks_held_median": {k: float(np.median((np.abs(h[days][seen]) > 1e-12).sum(1))) for k, h in books.items()}}
    sec = {}
    for o_name, R in (("fast", fast_r), ("worked", worked_r)):
        for a, b in (("local + PCA", "book (TDA + PCA)"), ("local, same names + PCA", "book (TDA + PCA)"),
                     ("local + PCA", "PCA alone"), ("book (TDA + PCA)", "PCA alone"), ("local half", "TDA half"),
                     ("local half, same names", "TDA half")):
            sec[f"{o_name}: {a} minus {b}"] = diff_test(R[a][seen].to_numpy(), R[b][seen].to_numpy(), 1)
    if universe == "200":
        _, table = spread_tables(p)
        eff = per_day(table, p, p.dates, ("close-10", "effective_half"))
        net = lambda h: daily(h, worked) - np.nansum(np.abs(h[days]) * np.isfinite(worked[days]) * (eff[days] + SEC_BPS), axis=1) / 1e4
        nets = {k: net(books[k]) for k in ("book (TDA + PCA)", "local + PCA", "local, same names + PCA", "PCA alone")}
        L1["code_check_book_worked_after_effective_spread"] = evaluate.sharpe(nets["book (TDA + PCA)"][seen].to_numpy())
        L1["worked_after_effective_spread"] = {k: stats(r, seen, early) for k, r in nets.items()}
        for a in ("local + PCA", "local, same names + PCA", "PCA alone"):
            sec[f"worked after effective spread: {a} minus the book"] = diff_test(nets[a][seen].to_numpy(), nets["book (TDA + PCA)"][seen].to_numpy(), 1)
    L1["secondary"] = sec
    report["lead1_local_peers_as_the_hedge"] = L1
    print(json.dumps({k: L1[k] for k in L1 if k.startswith("code") or k == "PRIMARY"}, indent=1, default=float))

    # Lead 2
    width_file = out / "interval_widths_200.npy"
    if universe == "200":
        report["lead2_no_trade_interval"], widths = lead2(ctx, seen, worked)
        np.save(width_file, widths)
    else:
        widths_200 = np.load(width_file)
        all_dates = data.load_panel(data.ALL_PARTS[0]).dates
        assert all_dates.equals(p.dates)
        report["lead2_no_trade_interval"], _ = lead2(ctx, seen, worked, widths_200)
    print(json.dumps(report["lead2_no_trade_interval"], indent=1, default=float)[:3000])

    # Lead 3
    if universe == "200":
        report["lead3_earnings_calendar"] = lead3(ctx, seen, worked, tonight, book)
        print(json.dumps(report["lead3_earnings_calendar"], indent=1, default=float))

    (out / f"report_{universe}.json").write_text(json.dumps(report, indent=2, default=float))
    pd.DataFrame({**{f"fast | {k}": 1e4 * v for k, v in fast_r.items()}, **{f"worked | {k}": 1e4 * v for k, v in worked_r.items()}}).to_csv(
        out / f"daily_bps_{universe}.csv", float_format="%.6g")


if __name__ == "__main__":
    main()
