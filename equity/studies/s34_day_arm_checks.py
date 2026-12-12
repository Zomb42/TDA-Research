"""s34. Does the day arm depend on its exact times? And the day + night book on data to December 2.

Design fixed before results (data vintage to December 2, 2026; before costs). Every version uses study 33's
construction: 50/50 TDA + PCA-15, ranked signal, 1/variance, nearest-peer weight, last night's reporters out.

  A  baseline (study 33)   signal = move from yesterday's close to 10:00; entry 10:00-10:30 average; exit 3:50
  B  later signal          move to 10:30; entry 10:30-11:00 average; exit 3:50
  C  earlier exit          as A, exit at 3:30
  D  both                  as B, exit at 3:30

Scores: each version's Sharpe (2017 - Nov 9, 2026), its TDA + PCA minus PCA-only difference, the day +
night combination (ten-minute night, equal risk as in study 33), and the 16 unseen trading days
(Nov 10 - Dec 2; the night arm has 15, because Dec 2's night needs Dec 3's open).

    conda run -n tda python equity/studies/s34_day_arm_checks.py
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

STUDY = "s34_day_arm_checks"


def morning_bars(ctx):
    """Days x stocks from the half-hour bars: price at 10:00, 10:30; average price 10:00-10:30, 10:30-11:00."""
    cache = plots.RESULTS / "_cache" / f"morning4_{data.LATEST}.npz"
    if cache.exists():
        return dict(np.load(cache))
    p = ctx.panel
    col = {s: i for i, s in enumerate(p.symbols)}
    row = {str(d.date()): t for t, d in enumerate(p.dates)}
    out = {k: np.full(p.returns.shape, np.nan) for k in ("p1000", "v1000", "p1030", "v1030")}
    for path in sorted((data.dataset_folder(data.LATEST_INTRADAY) / "raw" / "half_hours").glob("*.json.gz")):
        day = path.name[:10]
        if day not in row:
            continue
        d = json.load(gzip.open(path))
        first = pd.Timestamp(f"{day} {d['open']}", tz="America/New_York").tz_convert("UTC")
        for symbol, bars in d["bars"].items():
            i = col.get(symbol)
            if i is None:
                continue
            by = {round((pd.Timestamp(b["t"]) - first).total_seconds() / 1800): b for b in bars}
            if 0 in by:
                out["p1000"][row[day], i] = by[0]["c"]
            if 0 in by and 1 in by:
                out["v1000"][row[day], i], out["p1030"][row[day], i] = by[1]["vw"], by[1]["c"]
            if 0 in by and 1 in by and 2 in by:
                out["v1030"][row[day], i] = by[2]["vw"]
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache, **out)
    return out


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
    m = morning_bars(ctx)
    move = lambda price: np.log(price * adj / lag(p.close_adj))
    versions = {
        "A baseline": (move(m["p1000"]), ctx.intraday["price_10"] / m["v1000"] - 1),
        "B later signal (10:30)": (move(m["p1030"]), ctx.intraday["price_10"] / m["v1030"] - 1),
        "C earlier exit (3:30)": (move(m["p1000"]), ctx.intraday["price_30"] / m["v1000"] - 1),
        "D both": (move(m["p1030"]), ctx.intraday["price_30"] / m["v1030"] - 1),
    }
    avg_340, _ = bar_prices(ctx)
    s340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    night_out = (p.close_raw / avg_340) * (1 + nxt) - 1
    series = lambda h, o: pd.Series(np.nansum(h[days] * o[days], axis=1), index=dates)
    night = series(late_day.recommended(ctx, signal=s340, late_volume=False), night_out)
    night_pca = series(late_day.holdings(ctx, "PCA", 15, exclude=tonight, signal=s340), night_out)
    night_fast = series(late_day.recommended(ctx, late_volume=False), ctx.outcome)

    def combine(nr, dr):
        vol = lambda r: r.rolling(126, min_periods=60).std().shift(1)
        return nr + (vol(nr) / vol(dr)).fillna(1.0).clip(0.25, 4) * dr

    report, saved = {"versions": {}, "night": {}}, {"night ten": night, "night fast": night_fast}
    for name, (sig, o) in versions.items():
        c = dataclasses.replace(ctx, outcome=o)
        tda = late_day.holdings(c, "TDA", exclude=last_night, signal=sig, weight=near)
        pca = late_day.holdings(c, "PCA", 15, exclude=last_night, signal=sig)
        r, r_pca = series(late_day.blend(tda, pca), o), series(pca, o)
        comb, comb_pca = combine(night, r), combine(night_pca, r_pca)
        x = r[seen].to_numpy()
        sh, lo, hi = evaluate.sharpe_ci(x)
        report["versions"][name] = {
            "sharpe": sh, "low": lo, "high": hi, "before_2024": evaluate.sharpe(x[early]), "from_2024": evaluate.sharpe(x[~early]),
            "bps_per_day": x.mean() * 1e4, "unseen_bps_per_day": r[unseen].mean() * 1e4, "unseen_days_up": int((r[unseen] > 0).sum()),
            "unseen_days": int(unseen.sum()), "corr_with_night": float(r[seen].corr(night[seen])),
            "tda_vs_pca_only": diff_test(x, r_pca[seen].to_numpy(), 4),
            "combined_sharpe": evaluate.sharpe(comb[seen]), "combined_vs_night": diff_test(comb[seen].to_numpy(), night[seen].to_numpy(), 4),
            "combined_tda_vs_pca_only": diff_test(comb[seen].to_numpy(), comb_pca[seen].to_numpy(), 4),
            "combined_unseen_bps_per_day": comb[unseen].mean() * 1e4}
        saved[f"day {name}"], saved[f"combined {name}"] = r, comb
    has_next = unseen & np.isfinite(night.where(night != 0))
    report["night"] = {"ten_sharpe_seen": evaluate.sharpe(night[seen]), "fast_sharpe_seen": evaluate.sharpe(night_fast[seen]),
                       "ten_unseen_bps_per_day": night[unseen & (night != 0)].mean() * 1e4,
                       "fast_unseen_bps_per_day": night_fast[unseen & (night_fast != 0)].mean() * 1e4,
                       "unseen_nights": int((unseen & (night_fast != 0)).sum()), "last_date": str(dates[-1].date())}
    rows = {k: {kk: vv for kk, vv in v.items() if not isinstance(vv, dict)} for k, v in report["versions"].items()}
    print(pd.DataFrame(rows).T.round(2).to_string())
    for k, v in report["versions"].items():
        print(k, "| TDA vs PCA:", {a: round(b, 3) for a, b in v["tda_vs_pca_only"].items()},
              "| combined vs night:", round(v["combined_vs_night"]["diff"], 2), round(v["combined_vs_night"]["low"], 2),
              "| combined TDA vs PCA:", round(v["combined_tda_vs_pca_only"]["diff"], 2), round(v["combined_tda_vs_pca_only"]["low"], 2),
              round(v["combined_tda_vs_pca_only"]["p_one_sided"], 3))
    print(report["night"])
    pd.DataFrame(saved).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
