"""s25. Can the book be sized up on favourable days and down on bad ones?

Every study so far holds the same gross every day. Here the gross on day t is multiplied by
m_t, chosen from information known at 3:50 pm. Design fixed before results (Nov 29, 2026):

  Book       "Blend": half the TDA book and half the PCA-15 book, holdings added, reporters
             left out (studies 22-23). The TDA book alone is a check.
  Inputs     vol        recent volatility of the book (exponentially weighted, half-life 20 days)
             vix        VIX close the day before
             spread     how spread out today's late moves are (cross-sectional sd of the signal)
             weekend    the hold crosses a weekend or holiday (study 24)
             reporters  number of stocks reporting earnings tonight
             trend      the book's own average return over the last 20 days
             spy_day    size of SPY's own late move (3:50 price against its average since the open)
  Rules
    Volatility target   m = 1 / recent volatility
    One input           split days into thirds of the input (weekend: yes / no) using days
                        before 2024; in each part m = mean / variance of the book's return
                        there (the size that maximises growth for a given risk); scored
                        on 2024 on, where it was not fitted
    All inputs          linear forecasts of the return and of its square from all inputs,
                        refit every January on all earlier years (scored 2019 on);
                        m = forecast mean / forecast variance
  Every m is divided by its average over the previous 252 days (so the average leverage stays
  about 1) and capped at 2.5. Sharpe is unchanged by a constant scale, so the comparison is fair.

    conda run -n tda python equity/studies/s25_sizing.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots, signals

STUDY = "s25_sizing"
CAP = 2.5


def normalise(m):
    """Divide by the trailing 252-day average (known before the day), cap; first year uses its own mean."""
    m = pd.Series(m).clip(lower=0)
    scale = m.shift(1).rolling(252, min_periods=60).mean().fillna(m.iloc[:252].mean())
    return (m / scale).clip(upper=CAP).fillna(0).to_numpy()


def inputs(ctx, r, tonight):
    p, days = ctx.panel, ctx.days
    elig = ctx.group[days] != signals.NOT_USED
    spread = np.array([np.nanstd(np.where(e, s, np.nan)) for e, s in zip(elig, ctx.signal[days])])
    gaps = np.array([(p.dates[t + 1] - p.dates[t]).days for t in days])
    spy_day = np.abs(np.log(ctx.intraday["spy_price_10"][days] / ctx.intraday["spy_vwap_10"][days]))
    past = r.shift(1)
    return pd.DataFrame({
        "vol": np.sqrt((past ** 2).ewm(halflife=20, min_periods=20).mean()).to_numpy(),
        "vix": np.r_[np.nan, p.vix[:-1]][days],
        "spread": spread,
        "weekend": (gaps > 1).astype(float),
        "reporters": tonight[days].sum(axis=1).astype(float),
        "trend": past.rolling(20).mean().to_numpy(),
        "spy_day": spy_day,
    }, index=r.index)


def tercile_rule(x, r, fit):
    """m in each third of x (cut and scored on the `fit` days) = mean / variance of r there."""
    if set(np.unique(x[np.isfinite(x)])) <= {0.0, 1.0}:
        parts = x
    else:
        cuts = np.nanquantile(x[fit], [1 / 3, 2 / 3])
        parts = np.where(np.isfinite(x), np.searchsorted(cuts, x), np.nan)
    m = np.full(len(x), np.nan)
    for b in np.unique(parts[np.isfinite(parts)]):
        inside = parts == b
        mu, var = r[inside & fit].mean(), r[inside & fit].var()
        m[inside] = max(mu, 0) / var
    return np.nan_to_num(m, nan=np.nanmean(m))


def walk_forward(feats, r, years):
    """Linear forecasts of r and r^2 from all inputs, refit each January from 2019."""
    m = np.full(len(r), np.nan)
    X = feats.copy()
    X["vol"] = X["vol"] ** 2
    X = X.fillna(X.median()).to_numpy()
    for y in range(2019, years.max() + 1):
        train, test = years < y, years == y
        mu_x, sd_x = X[train].mean(0), X[train].std(0) + 1e-12
        Z = np.c_[np.ones(len(X)), (X - mu_x) / sd_x]
        ridge = lambda target: np.linalg.solve(Z[train].T @ Z[train] + 5 * np.eye(Z.shape[1]), Z[train].T @ target[train])
        mean_hat = Z[test] @ ridge(r)
        var_hat = np.maximum(Z[test] @ ridge(r ** 2), 0.25 * np.var(r[train]))
        m[test] = np.maximum(mean_hat, 0) / var_hat
    return m


def score(name, m, r, dates, scored, ref):
    sized = pd.Series(normalise(m) * r, index=dates)[scored]
    base = pd.Series(ref, index=dates)[scored]
    lev = normalise(m)[scored]
    d, lo, hi = evaluate.sharpe_difference_ci(sized.to_numpy(), base.to_numpy())
    return {"rule": name, "scored_days": int(scored.sum()), "sharpe": evaluate.sharpe(sized.to_numpy()),
            "constant_size_sharpe": evaluate.sharpe(base.to_numpy()), "minus_constant": d, "diff_low": lo, "diff_high": hi,
            "average_leverage": lev.mean(), "leverage_95th_pct": np.quantile(lev, 0.95),
            "pct_per_year_at_avg_10x": evaluate.performance(10 * sized.to_numpy() / lev.mean())["cagr_pct"],
            "worst_day_pct_at_avg_10x": 10 * sized.min() / lev.mean() * 100}


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    dates = ctx.dates
    out = plots.folder(STUDY)
    tonight, _, _ = late_day.earnings_nights(ctx)
    tda = late_day.holdings(ctx, "TDA", exclude=tonight)
    pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight)
    books = {"Blend": late_day.daily_returns(ctx, (tda + pca) / 2), "TDA": late_day.daily_returns(ctx, tda)}
    years = dates.year.to_numpy()
    early, late = (dates < data.SPLIT), (dates >= data.SPLIT)
    rows, multipliers = [], {}
    for book, r in books.items():
        feats = inputs(ctx, r, tonight)
        x = r.to_numpy()
        ones = np.ones(len(x))
        rules = {"Constant (reference)": ones, "Volatility target": 1 / feats["vol"].to_numpy()}
        for col in ("vix", "spread", "weekend", "reporters", "trend", "spy_day"):
            rules[f"Thirds of {col} (fitted before 2024)"] = tercile_rule(feats[col].to_numpy(), x, early)
        rules["Volatility target x thirds of spread"] = rules["Volatility target"] * rules["Thirds of spread (fitted before 2024)"]
        wf = walk_forward(feats, x, years)
        for name, m in rules.items():
            m = np.nan_to_num(m, nan=1.0, posinf=1.0)
            for label, scored in (("2017-2026", np.ones(len(x), bool)), ("2024 on (not fitted)", late)):
                rows.append({"book": book, "period": label, **score(name, m, x, dates, scored, x)})
            multipliers[f"{book} | {name}"] = normalise(m)
        scored = years >= 2019
        rows.append({"book": book, "period": "2019 on (walk-forward)",
                     **score("All inputs, refit each year", np.nan_to_num(wf, nan=1.0), x, dates, scored, x)})
        multipliers[f"{book} | All inputs, refit each year"] = normalise(np.nan_to_num(wf, nan=1.0))
        rows.append({"book": book, "period": "2019 on (walk-forward)", **score("Constant (reference)", ones, x, dates, scored, x)})
        print(book, "input correlations with next return (before 2024):",
              {c: round(float(np.corrcoef(feats[c][early].fillna(feats[c].median()), x[early])[0, 1]), 3) for c in feats}, flush=True)
    table = pd.DataFrame(rows)
    table.to_csv(out / "sizing.csv", index=False)
    pd.DataFrame(multipliers, index=dates).to_parquet(out / "multipliers.parquet")
    pd.set_option("display.width", 250)
    print(table.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
