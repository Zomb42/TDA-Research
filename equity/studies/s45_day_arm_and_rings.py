"""s45. The day arm on the final data, and do H1 rings predict when the reversal fails?

Asked December 8. Part A brings the day arm (studies 32-35) up to date before costs: it does not use the open
price, so the official-open fix does not touch it, but the night book it is combined with changed. Part B tests
the idea that rings mark nights or days when the reversal does not happen.

Data to December 4, 2026; tests on 2017 - November 9, 2026; November 10 - December 3 reported on its own.

Design fixed before results:

  Part A (before costs). Day arm: study 35's version (signal = move from yesterday's close to 10:00, entry at
      the 10:00-10:30 average price, exit 3:50), TDA + PCA and PCA only (study 36's daily returns). Night books at
      the official open: fast (3:50) and worked (3:50-4:00 average fill) (studies 36, 41). Combination as in
      studies 33 and 37: the day arm scaled to the night book's risk with trailing 126-day volatilities (scale
      clipped to 0.25-4). Sharpe with 95% interval, bps a day, before / from 2024, unseen days. One test, repeated
      from study 33 on the final data: fast + day, TDA + PCA minus PCA only (diff_test, 60-day blocks).
  Part B. Day-level ring measures from study 38 (252-day windows ending the day before, so known before 3:50):
      the number of significant rings, and the share of the day's stocks on a ring.
      Primary test: rank correlation between the day's ring count and that night's return of the recommended
      book (fast, official open); 95% interval from 60-day block resamples, 2,000 draws. The idea predicts < 0.
      Secondary (Bonferroni 4, 98.75% intervals): (a) share of stocks on rings vs the night return; (b) change in
      the ring count over the previous 21 traded days vs the night return; (c) ring count vs the day arm's return
      (TDA + PCA); (d) stock level: per dollar held, the night book's return on ring stocks minus on other stocks.
      Descriptive: bps a day and share of losing nights by tercile of ring count, before and from 2024; ring
      count on the worst 5% of nights against other nights; (d) for the PCA half alone.
  Related earlier result: study 27 (T3b) sized the book by the total lifetime of all H1 bars: worse (-0.73).

    conda run -n tda python equity/studies/s45_day_arm_and_rings.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from tdaeq import data, evaluate, late_day, plots, signals
from s33_day_night import diff_test
from s38_rings import ring_days

STUDY = "s45_day_arm_and_rings"
VOL_WINDOW, DRAWS, BLOCK = 126, 2000, 60


def spearman(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    a, b = rankdata(x[ok]), rankdata(y[ok])
    return float(np.corrcoef(a, b)[0, 1])


def corr_test(x, y, level=0.95):
    x, y = np.asarray(x, float), np.asarray(y, float)
    boot = [spearman(x[b], y[b]) for b in evaluate.block_resamples(len(x), BLOCK, DRAWS, 0)]
    tail = (1 - level) / 2
    return {"rank_corr": spearman(x, y), "low": float(np.quantile(boot, tail)), "high": float(np.quantile(boot, 1 - tail)),
            "p_below_zero_share": float(np.mean(np.array(boot) < 0))}


def summary(r, seen, early):
    x = r[seen].to_numpy()
    sh, lo, hi = evaluate.sharpe_ci(x)
    return {"sharpe": sh, "low": lo, "high": hi, "bps_per_day": float(x.mean() * 1e4),
            "before_2024": evaluate.sharpe(r[seen & early]), "from_2024": evaluate.sharpe(r[seen & ~early]),
            "unseen_bps_per_day": float(r[~seen].mean() * 1e4), "unseen_days": int((~seen).sum())}


def main():
    out = plots.folder(STUDY)
    s36 = pd.read_csv(plots.RESULTS / "s36_day_night_pieces/daily_returns.csv", index_col=0, parse_dates=True)
    s41 = pd.read_csv(plots.RESULTS / "s41_headline/daily_returns.csv", index_col=0, parse_dates=True)
    seen = s36.index < data.FIRST_UNSEEN
    early = s36.index < data.SPLIT
    report = {}

    # ---------------- Part A: the day arm and day + night, before costs ----------------
    day = {"TDA + PCA": s36["day signal whole move (study 35) | TDA + PCA"].fillna(0),
           "PCA only": s36["day signal whole move (study 35) | PCA only"].fillna(0)}
    night = {"fast TDA + PCA": s36["night fast | official open | TDA + PCA"].fillna(0),
             "fast PCA only": s36["night fast | official open | PCA only"].fillna(0),
             "worked TDA + PCA": s41["3:50 signal / 3:50-4:00 average fill"].reindex(s36.index).fillna(0)}
    vol = lambda r: r.rolling(VOL_WINDOW, min_periods=60).std().shift(1)
    combine = lambda n, d: n + (vol(n) / vol(d)).fillna(1.0).clip(0.25, 4) * d
    books = {"day arm, TDA + PCA": day["TDA + PCA"], "day arm, PCA only": day["PCA only"]}
    for name, n in night.items():
        books[f"night {name}"] = n
    combos = {"fast + day, TDA + PCA": combine(night["fast TDA + PCA"], day["TDA + PCA"]),
              "fast + day, PCA only": combine(night["fast PCA only"], day["PCA only"]),
              "worked + day, TDA + PCA": combine(night["worked TDA + PCA"], day["TDA + PCA"])}
    books.update(combos)
    report["books"] = {k: summary(v, seen, early) for k, v in books.items()}
    report["correlation_day_vs_fast_night"] = float(np.corrcoef(day["TDA + PCA"][seen], night["fast TDA + PCA"][seen])[0, 1])
    report["TEST_fast_plus_day_TDA_PCA_minus_PCA_only"] = diff_test(combos["fast + day, TDA + PCA"][seen].to_numpy(),
                                                                    combos["fast + day, PCA only"][seen].to_numpy(), 1)
    report["day_arm_TDA_PCA_minus_PCA_only"] = diff_test(day["TDA + PCA"][seen].to_numpy(), day["PCA only"][seen].to_numpy(), 1)
    report["fast_plus_day_minus_fast"] = diff_test(combos["fast + day, TDA + PCA"][seen].to_numpy(),
                                                   night["fast TDA + PCA"][seen].to_numpy(), 1)

    # ---------------- Part B: rings and the nights when the reversal fails ----------------
    ctx = late_day.load()
    p = ctx.panel
    on_ring, rings = ring_days(ctx)
    held = late_day.recommended(ctx, late_volume=False)
    tonight, _, _ = late_day.earnings_nights(ctx)
    pca_half = late_day.holdings(ctx, "PCA", 15, exclude=tonight)
    fast, _ = late_day.official_outcomes(ctx)
    rows = []
    for t in ctx.days:
        date = p.dates[t]
        if str(date.date()) not in rings:
            continue
        universe = np.isfinite(ctx.sigma[t]) & (ctx.group[t] != signals.NOT_USED)
        r = on_ring[t]
        row = {"date": date, "rings": len(rings[str(date.date())]), "share_on_rings": r[universe].mean()}
        for name, h in (("book", held), ("pca", pca_half)):
            pnl = np.nan_to_num(h[t] * fast[t])
            for part, mask in (("ring", r), ("other", ~r)):
                gross = np.abs(h[t, mask]).sum()
                row[f"{name}_{part}_per_dollar"] = pnl[mask].sum() / gross if gross > 0 else np.nan
        rows.append(row)
    df = pd.DataFrame(rows).set_index("date")
    df["night"] = night["fast TDA + PCA"].reindex(df.index)
    df["day"] = day["TDA + PCA"].reindex(df.index)
    df["ring_change_21"] = df.rings - df.rings.shift(21)
    seen_b = df.index < data.FIRST_UNSEEN
    d = df[seen_b]
    report["rings"] = {
        "days": int(len(d)), "rings_per_day_mean": float(d.rings.mean()), "days_without_rings_pct": 100 * float((d.rings == 0).mean()),
        "PRIMARY_ring_count_vs_night_return": corr_test(d.rings, d.night),
        "a_share_on_rings_vs_night_return": corr_test(d.share_on_rings, d.night, 0.9875),
        "b_change_in_ring_count_vs_night_return": corr_test(d.ring_change_21.fillna(0), d.night, 0.9875),
        "c_ring_count_vs_day_arm_return": corr_test(d.rings, d.day, 0.9875)}
    gap = (d.book_ring_per_dollar - d.book_other_per_dollar).dropna()
    m, lo, hi = evaluate.mean_ci(gap.to_numpy(), BLOCK, DRAWS)
    boot = gap.to_numpy()[evaluate.block_resamples(len(gap), BLOCK, DRAWS, 0)].mean(axis=1)
    report["rings"]["d_ring_minus_other_stocks_bps_per_dollar"] = {
        "mean_bps": 1e4 * m, "low": 1e4 * float(np.quantile(boot, 0.00625)), "high": 1e4 * float(np.quantile(boot, 0.99375)),
        "days": int(len(gap)), "ring_bps_per_dollar": 1e4 * float(d.book_ring_per_dollar.mean()),
        "other_bps_per_dollar": 1e4 * float(d.book_other_per_dollar.mean())}
    pca_gap = (d.pca_ring_per_dollar - d.pca_other_per_dollar).dropna()
    report["rings"]["pca_half_ring_minus_other_bps_per_dollar"] = dict(zip(("mean_bps", "low", "high"),
                                                                           [1e4 * v for v in evaluate.mean_ci(pca_gap.to_numpy(), BLOCK, DRAWS)]))
    terciles = pd.qcut(d.rings.rank(method="first"), 3, labels=["fewest rings", "middle", "most rings"])
    table = {}
    for period, mask in (("all", np.ones(len(d), bool)), ("before 2024", d.index < data.SPLIT), ("from 2024", d.index >= data.SPLIT)):
        part = d[mask]
        tq = terciles[mask]
        table[period] = {str(k): {"rings_mean": float(g.rings.mean()), "night_bps": 1e4 * float(g.night.mean()),
                                  "losing_nights_pct": 100 * float((g.night < 0).mean()), "day_arm_bps": 1e4 * float(g.day.mean())}
                         for k, g in part.groupby(tq, observed=True)}
    report["rings"]["by_ring_count_tercile"] = table
    worst = d.night <= d.night.quantile(0.05)
    report["rings"]["worst_5pct_nights"] = {"rings_mean": float(d.rings[worst].mean()), "other_nights_rings_mean": float(d.rings[~worst].mean()),
                                            "share_on_rings_pct": 100 * float(d.share_on_rings[worst].mean()),
                                            "other_share_on_rings_pct": 100 * float(d.share_on_rings[~worst].mean())}
    df.to_csv(out / "daily_rings_and_returns.csv")
    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 4)))
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
