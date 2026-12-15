"""s55. Does study 54's closing-link effect hold on stocks it was not found on?

The design was fixed on December 11, 2026, before any data on the new stocks was downloaded:
results/s55_replication_new_stocks/DESIGN.md (its hash and time in DESIGN.sha256; later changes listed in it).

Study 54 found that a stock at either end of a significant H1 ring's closing link earns more per dollar in the
reversal book than other held stocks (+2.95 bps at night, +6.82 over one day, on the 200 stocks). The direction was
the opposite of the prediction, so the test is repeated on the rest of the S&P 500: 303 stocks, none in the 200,
with every setting unchanged and everything (groups, components, books, rings, links) rebuilt on them alone.

  Primary (Bonferroni 2): the closing-link coefficient of study 54's Part D regression in the night book (P1) and in
  the 1-day book (P2). Replicates at a horizon if its Bonferroni-2 interval lies above zero.
  Secondary: look-alike-pair ends (study 54 F7), stronger against weaker rings, study 54's extra controls, the book of
  closing-link stocks only against random stocks (F10), and Part C over 63 days.
  Description (added before results, not part of the design): the books' Sharpe ratios on the new stocks.

    TDAEQ_UNIVERSE=rest python equity/studies/s55_replication_new_stocks.py    # the new stocks
    python equity/studies/s55_replication_new_stocks.py                        # the 200: must reproduce study 54

Writes report_rest.json or report_200.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from tdaeq import data, evaluate, late_day, plots
from s54_ring_birth_and_closing import (BLOCK, convergence, horizon_books, liquidity, lookalike_ends, ring_only_books,
                                        setup, stock_average_corr, stock_flags, stock_regression)

STUDY = "s55_replication_new_stocks"


def main():
    np.seterr(invalid="ignore", divide="ignore")
    universe = data.UNIVERSE or "200"
    ctx = late_day.load()
    p, days = ctx.panel, ctx.days
    su = setup(ctx)
    sig, pull = su.sig, su.pull
    N = p.returns.shape[1]
    seen_days = np.array([t for t in days if t < su.first_unseen])
    closing_stock, birth_stock, loop_stock, loop_only = stock_flags(ctx, sig)
    dpull = pull - np.vstack([np.full((21, N), np.nan), pull[:-21]])
    books, ys, sizes, fast, spy_night = horizon_books(ctx)
    books = {k: books[k] for k in ("night", "1 day")}
    dv, amihud = liquidity(ctx)
    report = {"universe": universe, "latest": data.LATEST, "stocks": N, "match_with_study_38_rules": su.match}

    # description
    seen_rings = sig[sig.seen]
    per_day = seen_rings.groupby("t").size().reindex(seen_days, fill_value=0)
    desc = {"traded_days": int(len(seen_days)), "stocks_eligible_median": float(np.median([len(p.eligible(t)) for t in seen_days])),
            "significant_rings_per_day_median": float(per_day.median()), "days_with_a_significant_ring_pct": 100 * float((per_day > 0).mean()),
            "books": {}}
    daily_simple = np.expm1(p.returns)
    for name, H in books.items():
        if name == "night":
            pnl = np.nansum(H[seen_days] * fast[seen_days], axis=1)[1:]     # first day dropped, as in study 54
        else:
            pnl = np.nansum(H[seen_days - 1] * daily_simple[seen_days], axis=1)[1:]
        early = p.dates[seen_days[-len(pnl):]] < data.SPLIT
        sh = evaluate.sharpe_ci(pnl, 60, 2000, 0)
        desc["books"][name] = {"sharpe": sh, "bps_per_day": 1e4 * float(pnl.mean()),
                               "sharpe_before_2024": evaluate.sharpe(pnl[early]), "sharpe_2024_on": evaluate.sharpe(pnl[~early]),
                               "share_of_dollars_closing_link_stocks_pct": 100 * float(np.mean([np.abs(H[t])[closing_stock[t] > 0].sum() for t in seen_days]))}
    report["description"] = desc
    print(json.dumps(report, indent=1, default=float))

    # primary: study 54's Part D regression, unchanged, Bonferroni 2
    flags = [("closing-link stock", closing_stock, True), ("birth-link stock", birth_stock, True), ("loop-only stock", loop_only, True)]
    design = lambda name: [("move size", sizes[name], False), ("dollar volume", dv, False), ("amihud", amihud, False),
                           ("highest correlation outside own group", pull, False), ("its change over 21 days", dpull, False)]
    primary, fits = {}, {}
    for key, name in (("P1_night", "night"), ("P2_1_day", "1 day")):
        fits[name] = stock_regression(ctx, books[name], ys[name], flags + design(name), block=BLOCK, tests=2)
        primary[key] = fits[name]["closing-link stock"]
        primary[key]["replicates"] = bool(primary[key]["bonf_low"] > 0)
    report["PRIMARY_closing_link_stock_bps_per_dollar"] = primary
    report["primary_full_fits"] = fits
    print(json.dumps(primary, indent=1, default=float))

    # secondary
    nearest = np.load(plots.RESULTS / "_cache" / f"nearest_peer_{data.LATEST}.npy")
    ungrouped = (ctx.group == -1).astype(float)
    avg_c = stock_average_corr(ctx)
    edge = [("volatility", ctx.sigma, False), ("correlation with nearest stock", nearest, False), ("no TDA group", ungrouped, True),
            ("average correlation with all stocks", avg_c, False)]
    look = lookalike_ends(ctx, su, dv)
    strength = np.zeros(closing_stock.shape)
    for r in sig.itertuples():
        if r.c1 >= 0:
            for c in (r.c1, r.c2):
                strength[r.t, c] = max(strength[r.t, c], r.strength)
    strong_end = (strength >= float(np.median(sig.strength))).astype(float) * closing_stock
    weak_end = closing_stock - strong_end
    sec = {"extra_controls": {}, "lookalike_ends": {}, "stronger_vs_weaker_rings": {}}
    for name in books:
        H, y = books[name], ys[name]
        base = flags + design(name) + edge
        sec["extra_controls"][name] = stock_regression(ctx, H, y, base)["closing-link stock"]
        fit = stock_regression(ctx, H, y, [flags[0], ("look-alike end", look, True)] + flags[1:] + design(name) + edge,
                               diff=("closing-link stock", "look-alike end"))
        sec["lookalike_ends"][name] = {k: fit[k] for k in ("closing-link stock", "look-alike end", "closing-link stock minus look-alike end")}
        sw = stock_regression(ctx, H, y, [("strong-ring end", strong_end, True), ("weak-ring end", weak_end, True)] + base[1:],
                              diff=("strong-ring end", "weak-ring end"))
        sec["stronger_vs_weaker_rings"][name] = {k: sw[k] for k in ("strong-ring end", "weak-ring end", "strong-ring end minus weak-ring end")}
    print(json.dumps(sec, indent=1, default=float))
    groups = {"closing-link ends": closing_stock, "look-alike ends": look, "birth-link ends": birth_stock, "loop-only stocks": loop_only}
    sec["ring_only_books"] = ring_only_books(ctx, su, books, ys, groups)
    sec["part_C_63_days"] = convergence(ctx, su, dv, 63)
    report["secondary"] = sec
    print(json.dumps({k: sec[k] for k in ("ring_only_books", "part_C_63_days")}, indent=1, default=float))
    out = plots.folder(STUDY)
    (out / f"report_{universe}.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
