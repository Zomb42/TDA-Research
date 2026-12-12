"""s33. A day arm plus the night book, and whether TDA is statistically significant in the combination.

Design fixed before results (data to November 9, 2026; before costs):

  Night arm   the recommended book (late_day.recommended), fast and ten-minute timings.
  Day arm     study 32's clean version: signal = log(10:00 price / yesterday's close), adjusted; entry at
              the 10:00-10:30 average price; exit at the 3:50 price; last night's reporters left out;
              the same construction as the night book (50/50 TDA + PCA-15, ranked, 1/variance,
              nearest-peer weight). No close arm (it overlaps the night arm at 3:40-4:00).
  Combination day arm scaled to the night arm's risk using each arm's volatility over the previous 126
              days (known before the day); check: equal dollars. The arms never hold at the same time
              except 3:40-3:50 at the ten-minute timing, so one pool of capital serves both.

  Primary TDA test (one test, fixed in advance):
      ten-minute night + day, both hedged TDA + PCA, minus both hedged with PCA only.
  Secondary tests (reported with 95% and Bonferroni-widened intervals, and one-sided bootstrap p-values):
      the same at the fast timing; each arm alone; TDA + PCA vs plain average-linkage groups + PCA;
      TDA groups vs sectors (day arm); 30% TDA share vs PCA only.

    conda run -n tda python equity/studies/s33_day_night.py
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
from s32_paper_ideas import morning

STUDY = "s33_day_night"
REPS = 2000
VOL_WINDOW = 126


def diff_test(a, b, tests):
    """Sharpe(a) - Sharpe(b) on the same days: 95% interval, Bonferroni interval for `tests` tests,
    and the one-sided bootstrap p-value (share of resamples where a does not beat b)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rows = evaluate.block_resamples(len(a), 60, REPS, 0)
    ratio = lambda x: x.mean(axis=1) / x.std(axis=1, ddof=1) * np.sqrt(252)
    d = ratio(a[rows]) - ratio(b[rows])
    alpha = 0.05 / tests
    lo, hi = np.quantile(d, [0.025, 0.975])
    blo, bhi = np.quantile(d, [alpha / 2, 1 - alpha / 2])
    return {"diff": evaluate.sharpe(a) - evaluate.sharpe(b), "low": lo, "high": hi,
            "bonf_low": blo, "bonf_high": bhi, "p_one_sided": float((d <= 0).mean())}


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, dates, days = ctx.panel, ctx.dates, ctx.days
    seen = dates < data.FIRST_UNSEEN
    unseen = ~seen
    early = dates[seen] < data.SPLIT
    out = plots.folder(STUDY)
    n = p.returns.shape[1]
    lag = lambda a: np.vstack([np.full((1, n), np.nan), a[:-1]])
    nxt = np.vstack([p.open_adj[1:] / p.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    adj = p.close_adj / p.close_raw
    tonight, _, _ = late_day.earnings_nights(ctx)
    last_night = lag(tonight.astype(float)) > 0
    near = late_day.nearest_peer_weight(ctx)
    fixed, _ = plain_groups(ctx)
    near_plain = nearest_weight(ctx, fixed)
    sector = np.where(ctx.group == signals.NOT_USED, signals.NOT_USED, pd.factorize(p.sectors)[0][None, :])
    near_sector = nearest_weight(ctx, sector)

    avg_340, _ = bar_prices(ctx)
    s340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    _, m_price, m_vwap2 = morning(ctx)
    arms = {   # name: (signal, outcome, excluded stocks)
        "night fast": (ctx.signal, ctx.outcome, tonight),
        "night ten": (s340, (p.close_raw / avg_340) * (1 + nxt) - 1, tonight),
        "day": (np.log(m_price * adj / lag(p.close_adj)), ctx.intraday["price_10"] / m_vwap2 - 1, last_night),
    }

    def hedges(sig, o, excl):
        c = dataclasses.replace(ctx, outcome=o)
        h = lambda cc, kind, **kw: late_day.holdings(cc, kind, exclude=excl, signal=sig, **kw)
        tda = h(c, "TDA", weight=near)
        pca = h(c, "PCA", k=15)
        plain = h(dataclasses.replace(c, group=fixed), "TDA", weight=near_plain)
        return {"TDA + PCA": late_day.blend(tda, pca), "PCA only": pca, "plain + PCA": late_day.blend(plain, pca),
                "30% TDA + PCA": late_day.blend(tda, pca, 0.3), "TDA only": tda,
                "sectors only": h(dataclasses.replace(c, group=sector), "TDA", weight=near_sector),
                "market only": h(c, "PCA", k=0)}

    held, ret = {}, {}
    for arm, (sig, o, excl) in arms.items():
        held[arm] = hedges(sig, o, excl)
        ret[arm] = {k: pd.Series(np.nansum(h[days] * o[days], axis=1), index=dates) for k, h in held[arm].items()}

    def combine(night, day, how):
        if how == "equal dollars":
            return night + day, pd.Series(1.0, index=dates)
        vol = lambda r: r.rolling(VOL_WINDOW, min_periods=60).std().shift(1)
        w = (vol(night) / vol(day)).fillna(1.0).clip(0.25, 4)
        return night + w * day, w

    report = {"arms": {}, "combined": {}, "tests": {}, "hedge_ladder_day": {}, "costs": {}}
    stat = lambda x: {"sharpe": evaluate.sharpe(x[seen]), **dict(zip(["low", "high"], evaluate.sharpe_ci(x[seen].to_numpy())[1:])),
                      "before_2024": evaluate.sharpe(x[seen][early]), "from_2024": evaluate.sharpe(x[seen][~early]),
                      "bps_per_day": x[seen].mean() * 1e4, "unseen_bps_per_day": x[unseen].mean() * 1e4,
                      "worst_day_bps": x[seen].min() * 1e4, "days_up_pct": float((x[seen] > 0).mean() * 100)}
    for arm in arms:
        report["arms"][arm] = stat(ret[arm]["TDA + PCA"])
        report["arms"][arm]["corr_with_day"] = float(ret[arm]["TDA + PCA"][seen].corr(ret["day"]["TDA + PCA"][seen]))
    combos = {}
    for night in ("night ten", "night fast"):
        for how in ("equal risk", "equal dollars"):
            for hedge in ("TDA + PCA", "PCA only", "plain + PCA", "30% TDA + PCA"):
                r, w = combine(ret[night][hedge], ret["day"][hedge], how)
                combos[(night, how, hedge)] = (r, w)
            r = combos[(night, how, "TDA + PCA")][0]
            report["combined"][f"{night} + day, {how}"] = stat(r)
            report["combined"][f"{night} + day, {how}"]["night_alone"] = evaluate.sharpe(ret[night]["TDA + PCA"][seen])
            report["combined"][f"{night} + day, {how}"]["yearly_pct_at_10x_simple"] = (r[seen] * 10).groupby(dates[seen].year).sum().mul(100).round(0).to_dict()
        d = diff_test(combos[(night, "equal risk", "TDA + PCA")][0][seen], ret[night]["TDA + PCA"][seen], 1)
        report["combined"][f"{night} + day, equal risk"]["gain_over_night_alone"] = d

    # TDA significance
    sec = []
    S = lambda r: r[seen].to_numpy()
    primary = combos[("night ten", "equal risk", "TDA + PCA")][0], combos[("night ten", "equal risk", "PCA only")][0]
    report["tests"]["PRIMARY: ten-minute night + day, TDA + PCA minus PCA only"] = diff_test(S(primary[0]), S(primary[1]), 1)
    sec.append(("fast night + day, TDA + PCA minus PCA only", combos[("night fast", "equal risk", "TDA + PCA")][0], combos[("night fast", "equal risk", "PCA only")][0]))
    for arm in arms:
        sec.append((f"{arm} alone, TDA + PCA minus PCA only", ret[arm]["TDA + PCA"], ret[arm]["PCA only"]))
    sec.append(("ten-minute night + day, TDA + PCA minus plain + PCA", primary[0], combos[("night ten", "equal risk", "plain + PCA")][0]))
    sec.append(("day alone, TDA + PCA minus plain + PCA", ret["day"]["TDA + PCA"], ret["day"]["plain + PCA"]))
    sec.append(("day alone, TDA only minus sectors only", ret["day"]["TDA only"], ret["day"]["sectors only"]))
    sec.append(("ten-minute night + day, 30% TDA minus PCA only", combos[("night ten", "equal risk", "30% TDA + PCA")][0], primary[1]))
    for name, a, b in sec:
        t = diff_test(S(a), S(b), len(sec))
        t["before_2024"] = evaluate.sharpe(S(a)[early]) - evaluate.sharpe(S(b)[early])
        t["from_2024"] = evaluate.sharpe(S(a)[~early]) - evaluate.sharpe(S(b)[~early])
        report["tests"][name] = t
    report["tests"]["_secondary_count"] = len(sec)

    for k in ("market only", "sectors only", "TDA only", "PCA only", "plain + PCA", "TDA + PCA"):
        report["hedge_ladder_day"][k] = evaluate.sharpe(S(ret["day"][k]))

    # trading and costs for the main combination (ten-minute night + day, equal risk): positions net at 3:40-3:50
    _, w = combos[("night ten", "equal risk", "TDA + PCA")]
    N, Dh = held["night ten"]["TDA + PCA"][days], held["day"]["TDA + PCA"][days] * w.to_numpy()[:, None]
    g = lambda h: np.abs(h).sum(axis=1)
    traded = g(Dh) + np.abs(N - Dh).sum(axis=1) + g(N)
    comb = combos[("night ten", "equal risk", "TDA + PCA")][0]
    report["costs"] = {"traded_per_day_netted": float(traded[seen].mean()), "traded_night_alone": float((2 * g(N))[seen].mean()),
                       "day_weight_median": float(w[seen].median()),
                       "bps_per_dollar_traded_combined": float(comb[seen].mean() / traded[seen].mean() * 1e4),
                       "bps_per_dollar_traded_night": float(ret["night ten"]["TDA + PCA"][seen].mean() / (2 * g(N))[seen].mean() * 1e4),
                       "peak_gross": float(np.maximum(g(N), g(Dh))[seen].mean())}

    print(pd.DataFrame(report["arms"]).T.round(2).to_string())
    print(pd.DataFrame({k: {kk: vv for kk, vv in v.items() if not isinstance(vv, dict)} for k, v in report["combined"].items()}).T.round(2).to_string())
    print({k: v["gain_over_night_alone"] for k, v in report["combined"].items() if "gain_over_night_alone" in v})
    print(pd.DataFrame({k: v for k, v in report["tests"].items() if isinstance(v, dict)}).T.round(3).to_string())
    print("day hedge ladder", {k: round(v, 2) for k, v in report["hedge_ladder_day"].items()})
    print(json.dumps(report["costs"], indent=1))
    print(json.dumps(report["combined"]["night ten + day, equal risk"]["yearly_pct_at_10x_simple"]))
    series = {f"{arm} | {k}": v for arm in arms for k, v in ret[arm].items()}
    series.update({f"combined {a} {b} | {c}": v[0] for (a, b, c), v in combos.items()})
    pd.DataFrame(series).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
