"""s21. Stack the small improvements found one at a time (studies 16, 18, 19, 20), and price
the result under an institutional fee model.

Fixed (clearly right in s16/s20): average since the open, k = 1, smallest group 2, stocks with
no peer left out. Grid, 48 versions:
  timing   signal 3:40 and trade 3:50 (current) / signal and trade both at 3:50
  rebuild  groups rebuilt every 1 or 5 days;  window 252 or 126 days
  form     raw / clipped at 3 sd / rank within the day;  weights 1/variance or 1/volatility
Exit at the next official open. Before costs, with fills at the 3:50 last trade; a midpoint
check on the 491 days with 3:50 quotes follows.

Fee model (user's, Nov 29 2026): $10M capital at 10x = $100M gross, fills at the midpoint,
1 cent per share or less, plus the SEC fee ($20.60 per million sold, 2026 rate). Shares come
from each day's positions and 3:50 prices. Financing and price impact are NOT charged.

    conda run -n tda python equity/studies/s21_combined_tuning.py
"""
import gzip
import itertools
import json
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from s08_path_shape import centred_ranks
from s12_late_day_costs import QUOTES
from tdaeq import data, evaluate, factors, plots, portfolio, signals

STUDY = "s21_combined_tuning"
TIMINGS = ["3:40", "3:50"]
FORMS = ["raw", "clip", "rank"]
WEIGHTS = ["1/var", "1/vol"]
CAPITAL, LEVERAGE, SEC = 10e6, 10, 20.60e-6
CENTS = (0, 0.1, 0.2, 0.3, 0.5, 1.0)
CURRENT = "3:40 | rebuild 5 | window 252 | raw | 1/var"
MAIN = "3:50 | rebuild 1 | window 252 | rank | 1/var"


def day_book(group, beta, sig, sigma, form, weights):
    """Holdings for one day's eligible stocks (the same construction as studies 11 and 16)."""
    s = sig.copy()
    if form == "clip":
        s = np.clip(s, s.mean() - 3 * s.std(), s.mean() + 3 * s.std())
    elif form == "rank":
        s = centred_ranks(s[:, None])[:, 0]
    w = 1 / sigma ** 2 if weights == "1/var" else 1 / sigma
    return portfolio.neutral_book(s, factors.group_exposures(group, beta), w)[0]


def run_state(panel, window, refit, sig, sigma, outcome, price, days, base_group):
    warnings.filterwarnings("ignore")
    np.seterr(invalid="ignore", divide="ignore")
    state = signals.build_state(panel, window=window, refit=refit, plain_groups=None)
    group = np.where(base_group == signals.NOT_USED, signals.NOT_USED, state.group)   # same eligible stocks as current
    returns, shares = {}, {}
    for timing, form, weights in itertools.product(TIMINGS, FORMS, WEIGHTS):
        r, per_dollar = np.zeros(len(days)), np.zeros(len(days))
        for k, t in enumerate(days):
            ok = (group[t] >= 0) & np.isfinite(sig[timing][t]) & np.isfinite(sigma[t]) & np.isfinite(outcome[t])
            st = np.flatnonzero(ok)
            if len(st) < 30:
                continue
            held = day_book(group[t, st], state.beta[t, st], sig[timing][t, st], sigma[t, st], form, weights)
            r[k] = held @ outcome[t, st]
            per_dollar[k] = (np.abs(held) / price[t, st]).sum()       # shares per $1 of gross, each way
        key = f"{timing} | rebuild {refit} | window {window} | {form} | {weights}"
        returns[key], shares[key] = r, per_dollar
    return returns, shares


def midpoint_check(panel, intraday, sigma, base, nxt):
    """Current and main version on quote days: last trade against midpoint for signal and fill."""
    mid = np.full(panel.returns.shape, np.nan)
    column = {s: i for i, s in enumerate(panel.symbols)}
    row = {str(d.date()): t for t, d in enumerate(panel.dates)}
    for path in sorted((QUOTES / "days").glob("*.json.gz")):
        day = json.load(gzip.open(path))
        t = row.get(day["date"])
        for symbol, q in day["symbols"].items():
            if t is not None and symbol in column:
                mid[t, column[symbol]] = (q["last_bid"] + q["last_ask"]) / 2
    mid = np.where(np.abs(np.log(mid / intraday["price_10"])) < 0.01, mid, np.nan)      # drop stale or bad quotes
    have = np.isfinite(mid) & np.isfinite(intraday["price_10"])
    out_of = lambda p: (panel.close_raw / p) * (1 + nxt) - 1
    days = np.flatnonzero((have.sum(axis=1) >= 50) & (base.group >= 0).any(axis=1))
    days = days[days < len(panel.dates) - 1]
    daily = signals.build_state(panel, refit=1, plain_groups=None)
    versions = {
        "current, fill at 3:50 last trade": (base, intraday["price_20"] / intraday["vwap_20"], out_of(intraday["price_10"]), "raw"),
        "current, fill at 3:50 midpoint": (base, intraday["price_20"] / intraday["vwap_20"], out_of(mid), "raw"),
        "main, signal and fill at 3:50 last trade": (daily, intraday["price_10"] / intraday["vwap_10"], out_of(intraday["price_10"]), "rank"),
        "main, signal and fill at 3:50 midpoint": (daily, mid / intraday["vwap_10"], out_of(mid), "rank"),
    }
    rows = []
    for name, (state, ratio, out, form) in versions.items():
        sig, group = np.log(ratio), np.where(base.group == signals.NOT_USED, signals.NOT_USED, state.group)
        r = np.zeros(len(days))
        for k, t in enumerate(days):
            st = np.flatnonzero((group[t] >= 0) & have[t] & np.isfinite(sig[t]) & np.isfinite(sigma[t]) & np.isfinite(out[t]))
            labels, counts = np.unique(group[t, st], return_counts=True)
            st = st[np.isin(group[t, st], labels[counts >= 2])]          # a missing quote can leave a group of one
            r[k] = day_book(group[t, st], state.beta[t, st], sig[t, st], sigma[t, st], form, "1/var") @ out[t, st]
        s, low, high = evaluate.sharpe_ci(r, block=12)
        rows.append({"version": name, "days": len(r), "bps_per_day": r.mean() * 1e4, "sharpe": s, "low": low, "high": high})
    return pd.DataFrame(rows)


def main():
    np.seterr(invalid="ignore", divide="ignore")
    warnings.filterwarnings("ignore")
    panel = data.load_panel()
    intraday = data.load_intraday(panel)
    n = panel.returns.shape[1]
    nxt = np.vstack([panel.open_adj[1:] / panel.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    outcome = (panel.close_raw / intraday["price_10"]) * (1 + nxt) - 1
    sigma = np.maximum(pd.DataFrame(panel.returns).rolling(252).std(ddof=1).shift(1).to_numpy(), 1e-4)
    sig = {"3:40": np.log(intraday["price_20"] / intraday["vwap_20"]),
           "3:50": np.log(intraday["price_10"] / intraday["vwap_10"])}
    base = signals.build_state(panel, plain_groups=None)
    ready = np.isfinite(intraday["price_10"]).sum(axis=1) >= 50
    days = np.flatnonzero(ready & (base.group != signals.NOT_USED).any(axis=1))
    days = days[days < len(panel.dates) - 1]
    dates = panel.dates[days]
    out = plots.folder(STUDY)
    pd.set_option("display.width", 250)

    parts = Parallel(n_jobs=4)(delayed(run_state)(panel, w, f, sig, sigma, outcome, intraday["price_10"], days, base.group)
                               for w in (252, 126) for f in (1, 5))
    r = pd.DataFrame({k: v for p, _ in parts for k, v in p.items()}, index=dates)
    sh = pd.DataFrame({k: v for _, p in parts for k, v in p.items()}, index=dates)
    r.to_parquet(out / "daily_returns.parquet")
    years = dates.year.to_numpy()
    gross = CAPITAL * LEVERAGE

    rows = []
    for k in r.columns:
        x, s_ = r[k].to_numpy(), sh[k].to_numpy()
        s, low, high = evaluate.sharpe_ci(x)
        row = {"version": k, "sharpe": s, "low": low, "high": high,
               "before_2024": evaluate.sharpe(x[dates < data.SPLIT]), "from_2024": evaluate.sharpe(x[dates >= data.SPLIT]),
               "bps_per_day": x.mean() * 1e4, "share_price_traded": 1 / s_.mean(),
               "breakeven_cents_per_share": (x.mean() - SEC) / (2 * s_.mean()) * 100}
        for c in CENTS:                       # yearly return on capital at 10x, after c cents a share + SEC fee
            net = x - (2 * s_ * c / 100 + SEC if c else 0)
            row[f"pct_per_year_{c}c"] = evaluate.performance(LEVERAGE * net)["cagr_pct"]
        rows.append(row)
    table = pd.DataFrame(rows).sort_values("sharpe", ascending=False)
    table.to_csv(out / "all_versions.csv", index=False)
    print(table.round(2).to_string(index=False))

    blend = r[[c for c in r.columns if c.startswith("3:50")]].mean(axis=1)
    wf = pd.Series(np.nan, index=r.index)
    for y in range(2019, 2027):
        past = r[years < y]
        best = (past.mean() / past.std()).idxmax()
        wf[years == y] = r.loc[years == y, best]
        print(f"walk-forward pick for {y}: {best}")
    print(f"walk-forward 2019 on: Sharpe {evaluate.sharpe(wf.dropna().to_numpy()):.2f}; "
          f"current on the same days {evaluate.sharpe(r[CURRENT][years >= 2019].to_numpy()):.2f}")
    print(f"blend of all 24 3:50 versions: Sharpe {evaluate.sharpe(blend.to_numpy()):.2f}")
    print("main minus current, Sharpe (95% interval):", np.round(evaluate.sharpe_difference_ci(r[MAIN].to_numpy(), r[CURRENT].to_numpy()), 2))
    yearly = pd.DataFrame({k: (1 + LEVERAGE * r[k]).groupby(years).prod().sub(1).mul(100) for k in (CURRENT, MAIN)})
    yearly.to_csv(out / "yearly_pct_10x_before_fees.csv")
    print(yearly.round(1).to_string())
    for k in (CURRENT, MAIN):
        p = evaluate.performance(LEVERAGE * r[k].to_numpy())
        print(f"{k}: at 10x before fees {p['cagr_pct']:.0f}%/yr, vol {p['vol_pct']:.0f}%, worst drawdown {p['max_drawdown_pct']:.0f}%; "
              f"fees at 1c ${(2 * sh[k].mean() * 0.01 + SEC) * gross * 252 / 1e6:.1f}M/yr against gross profit ${r[k].mean() * gross * 252 / 1e6:.1f}M/yr")

    mid = midpoint_check(panel, intraday, sigma, base, nxt)
    mid.to_csv(out / "midpoint_check.csv", index=False)
    print(mid.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
