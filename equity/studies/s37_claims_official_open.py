"""s37. Every TDA claim again, with the book sold at the official opening-auction price.

Study 36 found that the daily bars' "open" is often a small early trade, not the opening auction the book sells
in. Every night result so far used the daily open. This study recomputes each row of RESULTS.md's "How
certain is TDA's contribution?" table twice, with identical holdings and definitions: once at the daily open
and once at the official open (the daily open where no auction print was found). So any change in a row is
due to the exit price alone. The day arm does not use the open; its row is repeated for completeness.

Data to December 4, 2026; results on 2017 - November 9, 2026. Fast timing (3:50) unless stated.

Data fix made in this study: the vendor adjusts some spin-offs wrongly (RTX's fake -71% night on April 2, 2020
moved the plain-groups row by 0.2). From here on no stock is held through a night where its price adjustment
changes by more than 3%, and those days' returns are replaced by SPY's in the history (data.corporate_actions).
Both columns below use the fixed data.
Paired Sharpe differences, 60-day blocks, 2,000 draws (studies 33-36's diff_test). Nothing here is new design:
the comparisons and book constructions are those of studies 22, 26-31 and 33-35 ("same stocks" books:
only stocks in a TDA group, with the same nearest-peer weight, so only the hedge differs).

    conda run -n tda python equity/studies/s37_claims_official_open.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots, signals
from s26_recommended import bar_prices
from s28_plain_blend import nearest_weight, plain_groups
from s30_merge_and_cut import build as merge_and_cut
from s33_day_night import diff_test
from s34_day_arm_checks import morning_bars

STUDY = "s37_claims_official_open"
VOL_WINDOW = 126


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, dates, days = ctx.panel, ctx.dates, ctx.days
    seen = np.asarray(dates < data.FIRST_UNSEEN)
    early = np.asarray(dates < data.SPLIT)
    out = plots.folder(STUDY)
    n = p.returns.shape[1]
    lag = lambda a: np.vstack([np.full((1, n), np.nan), a[:-1]])
    fast_off, nxt_off = late_day.official_outcomes(ctx)
    nxt_daily = np.vstack([p.open_adj[1:] / p.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    nxt_daily[data.corporate_actions(p)] = np.nan                       # as late_day.load (no split/spin-off nights)
    avg_340, _ = bar_prices(ctx)
    s340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    outcomes = {"daily open": {"fast": ctx.outcome, "ten": (p.close_raw / avg_340) * (1 + nxt_daily) - 1},
                "official open": {"fast": fast_off, "ten": (p.close_raw / avg_340) * (1 + nxt_off) - 1}}

    tonight, _, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)
    grouped = ctx.group >= 0
    sector_same = np.where(ctx.group == signals.NOT_USED, signals.NOT_USED,
                           np.where(grouped, pd.factorize(p.sectors)[0][None, :], signals.NO_GROUP))
    plain, _ = plain_groups(ctx)
    single_cut, average_persist, _ = merge_and_cut(ctx)
    H = lambda kind, sig=None, group=None, weight=None, k=15, exclude=tonight: late_day.holdings(
        ctx if group is None else dataclasses.replace(ctx, group=group), kind, k, exclude=exclude, signal=sig, weight=weight)
    blend = late_day.blend
    half = H("TDA", weight=near)
    pca = H("PCA")
    books = {
        "TDA half": half, "PCA 15 alone": pca, "TDA + PCA (recommended)": blend(half, pca),
        "TDA unweighted + PCA": blend(H("TDA"), pca),
        "market only, same stocks": H("PCA", k=0, weight=near, exclude=tonight | ~grouped),
        "sectors, same stocks": H("TDA", group=sector_same, weight=near),
        "plain half": (ph := H("TDA", group=plain, weight=nearest_weight(ctx, plain))),
        "plain + PCA": blend(ph, pca), "plain 20% + PCA": blend(ph, pca, 0.2),
        "single linkage, one cut": H("TDA", group=single_cut, weight=nearest_weight(ctx, single_cut)),
        "average linkage, persistence": H("TDA", group=average_persist, weight=nearest_weight(ctx, average_persist)),
        "TDA 20% + PCA": blend(half, pca, 0.2),
    }
    ten_half, ten_pca = H("TDA", sig=s340, weight=near), H("PCA", sig=s340)
    ten_books = {"TDA + PCA": blend(ten_half, ten_pca), "PCA only": ten_pca}

    m = morning_bars(ctx)
    last_night = lag((tonight | data.corporate_actions(p)).astype(float)) > 0   # reporters and split/spin-off nights
    o_day = ctx.intraday["price_10"] / m["v1000"] - 1
    c_day = dataclasses.replace(ctx, outcome=o_day)
    sig_day = np.log(m["p1000"] * p.close_adj / p.close_raw / lag(p.close_adj))
    d_pca = late_day.holdings(c_day, "PCA", 15, exclude=last_night, signal=sig_day)
    day_books = {"TDA + PCA": blend(late_day.holdings(c_day, "TDA", exclude=last_night, signal=sig_day, weight=near), d_pca),
                 "PCA only": d_pca}
    gross = lambda h, o: pd.Series(np.nansum(h[days] * o[days], axis=1), index=dates)
    day_ret = {k: gross(h, o_day) for k, h in day_books.items()}

    rows = [("Peer groups vs. the market alone, same stocks", "TDA half", "market only, same stocks"),
            ("TDA groups vs. sectors, same stocks", "TDA half", "sectors, same stocks"),
            ("TDA groups vs. plain clustering, alone", "TDA half", "plain half"),
            ("TDA groups vs. plain clustering, in the 50/50 blend", "TDA + PCA (recommended)", "plain + PCA"),
            ("Persistence selection vs. one cut, both on the H0 tree", "TDA half", "single linkage, one cut"),
            ("Single vs. average linkage, both with persistence selection", "TDA half", "average linkage, persistence"),
            ("TDA groups vs. PCA 15, alone", "TDA half", "PCA 15 alone"),
            ("Adding a 20% TDA share to PCA", "TDA 20% + PCA", "PCA 15 alone"),
            ("Adding a 50% TDA share to PCA", "TDA + PCA (recommended)", "PCA 15 alone"),
            ("...the same with plain groups, 20% share", "plain 20% + PCA", "PCA 15 alone"),
            ("Nearest-peer (H0 merge height) weighting, in the blend", "TDA + PCA (recommended)", "TDA unweighted + PCA")]
    report = {"books": {}, "rows": {}}
    series = {}
    vol = lambda r: r.rolling(VOL_WINDOW, min_periods=60).std().shift(1)
    for which, o in outcomes.items():
        ret = {k: gross(h, o["fast"]) for k, h in books.items()}
        ten = {k: gross(h, o["ten"]) for k, h in ten_books.items()}
        combo = {}
        for k in ten:                                                     # study 33: day arm scaled to the night's risk
            w = (vol(ten[k]) / vol(day_ret[k])).fillna(1.0).clip(0.25, 4)
            combo[k] = ten[k] + w * day_ret[k]
        for k, r in {**ret, **{f"ten-minute {k}": v for k, v in ten.items()}, **{f"ten-minute + day {k}": v for k, v in combo.items()}}.items():
            x = r[seen].to_numpy()
            sh, lo, hi = evaluate.sharpe_ci(x)
            report["books"][f"{which} | {k}"] = {"sharpe": sh, "low": lo, "high": hi, "bps_per_day": float(x.mean() * 1e4),
                                                 "before_2024": evaluate.sharpe(x[early[seen]]), "from_2024": evaluate.sharpe(x[~early[seen]])}
            series[f"{which} | {k}"] = r
        pairs = [(label, ret[a], ret[b]) for label, a, b in rows]
        pairs.append(("Day + night book (ten-minute), TDA + PCA vs. PCA only", combo["TDA + PCA"], combo["PCA only"]))
        pairs.append(("Day arm alone, TDA + PCA vs. PCA only (no open price involved)", day_ret["TDA + PCA"], day_ret["PCA only"]))
        for label, a, b in pairs:
            t = diff_test(a[seen].to_numpy(), b[seen].to_numpy(), 1)
            t["before_2024"] = evaluate.sharpe(a[seen & early]) - evaluate.sharpe(b[seen & early])
            t["from_2024"] = evaluate.sharpe(a[seen & ~early]) - evaluate.sharpe(b[seen & ~early])
            report["rows"].setdefault(label, {})[which] = t

    table = pd.DataFrame({label: {f"{w} {k}": v[w][k] for w in outcomes for k in ("diff", "low", "high")}
                          for label, v in report["rows"].items()}).T
    print(table.round(2).to_string())
    print(pd.DataFrame({k: {"sharpe": v["sharpe"], "bps": v["bps_per_day"]} for k, v in report["books"].items()}).T.round(2).to_string())
    pd.DataFrame(series).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
