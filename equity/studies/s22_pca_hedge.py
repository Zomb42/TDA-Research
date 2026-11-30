"""s22. Does a principal-component hedge do as well as the TDA peer groups?

The standard quant hedge is not sectors but a factor model: make the book neutral
to SPY and to the top K principal components of past returns (Avellaneda and Lee,
2010). The early experiments (FINDINGS_V1) used 3 components, but on a different
strategy (whole-day surprise, open to close) that had no edge; this is the first
test on the late-day reversal.

Design, fixed before results were seen (November 29, 2026):

  Strategies   main    signal and trade at 3:50, ranked signal, 1/variance weights,
                       hedge rebuilt every day (study 21)
               current signal at 3:40, trade at 3:50, raw signal, rebuilt every 5 days
               Both sell at the next open; before costs.
  Hedges       every one also cash neutral and SPY-beta neutral; 252-day window,
               rebuilt on the strategy's schedule
    TDA peer groups                       neutral inside each group (reference)
    PCA K, TDA's stocks                   neutral to the top K components; trades only
                                          the stocks TDA groups (same stocks, only the hedge differs)
    PCA K, all stocks                     the same, trading every eligible stock
    TDA groups + PCA K                    both at once (does PCA add anything on top?)
    Sectors + PCA 10                      a common industry setup
    Sectors, Market only                  references
  K = 3, 5, 10, 15, 25, 40. TDA uses about 43 groups, so K = 40 gives PCA about
  as many hedge columns. K is capped at a third of the day's stocks (a few thin days).

Components are taken from the past 252 days of SPY-removed, standardised returns
of all eligible stocks (the same input the TDA distances come from), and turned
back into return units (tdaeq.factors.principal_directions).

    conda run -n tda python equity/studies/s22_pca_hedge.py
"""
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from s08_path_shape import centred_ranks
from tdaeq import data, evaluate, factors, plots, portfolio, signals
from tdaeq.data import MIN_HISTORY

STUDY = "s22_pca_hedge"
KS = (3, 5, 10, 15, 25, 40)
WINDOW = 252
LEVERAGE = 10


def pca_loadings(panel, refit, max_k=max(KS)):
    """Days x stocks x max_k loadings (NaN where not eligible), refit every `refit` days."""
    days, n = panel.returns.shape
    out = np.full((days, n, max_k), np.nan, dtype=np.float32)
    for start in range(MIN_HISTORY, days, refit):
        cols = panel.eligible(start)
        geo = factors.geometry(panel.returns[start - WINDOW:start, cols], panel.market[start - WINDOW:start])
        load = factors.principal_directions(geo, max_k)
        for t in range(start, min(start + refit, days)):
            out[t, cols] = load
    return out


def hedges():
    names = ["TDA peer groups", "Sectors", "Market only"]
    names += [f"PCA {k}, TDA's stocks" for k in KS] + [f"PCA {k}, all stocks" for k in KS]
    names += ["TDA groups + PCA 5", "TDA groups + PCA 10", "Sectors + PCA 10"]
    return names


def run_hedge(name, state, loadings, sig, sigma, outcome, days, form):
    warnings.filterwarnings("ignore")
    np.seterr(invalid="ignore", divide="ignore")
    k = int(name.split("PCA ")[1].split(",")[0]) if "PCA" in name else 0
    tda_only = name.startswith("TDA") or "TDA's stocks" in name
    r, capped = np.zeros(len(days)), 0
    for i, t in enumerate(days):
        ok = (state.group[t] != signals.NOT_USED) & np.isfinite(sig[t]) & np.isfinite(sigma[t]) & np.isfinite(outcome[t])
        if tda_only:
            ok &= state.group[t] >= 0
        st = np.flatnonzero(ok)
        if len(st) < 30:
            continue
        beta = state.beta[t, st]
        if name.startswith("TDA"):
            cols = [factors.group_exposures(state.group[t, st], beta)]
        elif name.startswith("Sectors"):
            cols = [factors.group_exposures(state.sector[st], beta)]
        else:
            cols = [np.column_stack([np.ones(len(st)), beta])]
        if k:          # never more components than a third of the day's stocks (a hedge with as many columns as stocks is degenerate)
            use = min(k, len(st) // 3)
            capped += use < k
            cols.append(loadings[t, st, :use].astype(float))
        s = sig[t, st]
        if form == "rank":
            s = centred_ranks(s[:, None])[:, 0]
        held, _ = portfolio.neutral_book(s, np.column_stack(cols), 1 / sigma[t, st] ** 2)
        r[i] = held @ outcome[t, st]
    if capped:
        print(f"{name}: components capped on {capped} of {len(days)} days", flush=True)
    return name, r


def main():
    np.seterr(invalid="ignore", divide="ignore")
    warnings.filterwarnings("ignore")
    panel = data.load_panel()
    intraday = data.load_intraday(panel)
    n = panel.returns.shape[1]
    nxt = np.vstack([panel.open_adj[1:] / panel.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    outcome = (panel.close_raw / intraday["price_10"]) * (1 + nxt) - 1
    sigma = np.maximum(pd.DataFrame(panel.returns).rolling(252).std(ddof=1).shift(1).to_numpy(), 1e-4)
    base = signals.build_state(panel, plain_groups=None)
    ready = np.isfinite(intraday["price_10"]).sum(axis=1) >= 50
    days = np.flatnonzero(ready & (base.group != signals.NOT_USED).any(axis=1))
    days = days[days < len(panel.dates) - 1]
    dates = panel.dates[days]
    out = plots.folder(STUDY)
    pd.set_option("display.width", 250)

    daily = signals.build_state(panel, refit=1, plain_groups=None)
    daily.group = np.where(base.group == signals.NOT_USED, signals.NOT_USED, daily.group)   # same eligible stocks
    strategies = {
        "main": (daily, np.log(intraday["price_10"] / intraday["vwap_10"]), "rank", 1),
        "current": (base, np.log(intraday["price_20"] / intraday["vwap_20"]), "raw", 5),
    }
    rows, yearly, all_returns = [], {}, {}
    for strat, (state, sig, form, refit) in strategies.items():
        loadings = pca_loadings(panel, refit)
        parts = Parallel(n_jobs=4)(delayed(run_hedge)(h, state, loadings, sig, sigma, outcome, days, form) for h in hedges())
        r = dict(parts)
        ref = r["TDA peer groups"]
        for h, x in r.items():
            all_returns[f"{strat} | {h}"] = x
            s, low, high = evaluate.sharpe_ci(x)
            diff, dl, dh = evaluate.sharpe_difference_ci(x, ref)
            rows.append({"strategy": strat, "hedge": h, "sharpe": s, "low": low, "high": high,
                         "before_2024": evaluate.sharpe(x[dates < data.SPLIT]), "from_2024": evaluate.sharpe(x[dates >= data.SPLIT]),
                         "minus_tda": diff, "diff_low": dl, "diff_high": dh, "corr_with_tda": np.corrcoef(x, ref)[0, 1],
                         "bps_per_day": x.mean() * 1e4, "vol_pct_1x": x.std() * np.sqrt(252) * 100,
                         "pct_per_year_10x": evaluate.performance(LEVERAGE * x)["cagr_pct"],
                         "years_tda_better": int((pd.Series(ref, index=dates).groupby(dates.year).apply(evaluate.sharpe)
                                                  > pd.Series(x, index=dates).groupby(dates.year).apply(evaluate.sharpe)).sum())})
        print(pd.DataFrame([x for x in rows if x["strategy"] == strat]).round(2).to_string(index=False), flush=True)
    table = pd.DataFrame(rows)
    table.to_csv(out / "hedges.csv", index=False)
    pd.DataFrame(all_returns, index=dates).to_parquet(out / "daily_returns.parquet")


if __name__ == "__main__":
    main()
