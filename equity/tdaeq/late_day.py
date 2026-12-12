"""The late-day reversal book (studies 21-27) as reusable pieces, on the latest data (data.LATEST).

From study 37 on, no stock is held through a night with a split, spin-off or special dividend, and those
days' returns are replaced by SPY's in the history (data.corporate_actions).

Main version (study 21): at 3:50 pm, signal = log(last trade / average traded price since
the open), turned into a rank within the day; bet against it with 1/variance weights,
cash and SPY-beta neutral, buy or sell at the 3:50 price, sell everything at the next open.
Two hedges:

  "TDA"  neutral inside every TDA peer group (H0 single linkage, groups rebuilt daily,
         252-day window); trades only stocks that have a peer
  "PCA"  neutral to the top k principal components of the same 252 days of SPY-removed
         returns (rebuilt daily); trades every eligible stock

`exclude` (days x stocks, True = leave out that day) lets a study drop stocks before the
book is built, so the book stays exactly neutral. `weight` multiplies the 1/variance weights.

`recommended(ctx)` is the recommended book: half the TDA book, its weights multiplied by
nearest-peer closeness (study 27), plus half the PCA-15 book, with stocks reporting earnings
that night left out (study 26), and from study 51 on every weight also multiplied by the
late-volume weight (studies 48-51; `late_volume_weight`). `recommended(ctx, late_volume=False)`
is the book of studies 26-50; studies before 51 call it that way, so they reproduce.
"""
import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import clusters, data, factors, plots, portfolio, signals
from .data import MIN_HISTORY

MAX_K = 40
WINDOW = 252


@dataclass
class Context:
    panel: data.Panel
    intraday: dict
    outcome: np.ndarray    # days x stocks, 3:50 price to the next day's open in the daily bars (an early trade, not the auction: study 36)
    signal: np.ndarray     # days x stocks, log(3:50 last trade / average price since the open)
    sigma: np.ndarray      # days x stocks, past 252-day volatility of daily returns
    group: np.ndarray      # days x stocks, TDA peer group (daily rebuild); NOT_USED / NO_GROUP as in signals
    beta: np.ndarray       # days x stocks, SPY beta
    sector: np.ndarray     # stocks
    loadings: np.ndarray   # days x stocks x MAX_K, principal directions (daily rebuild)
    days: np.ndarray       # rows that can be traded (have a next open)
    dates: pd.DatetimeIndex


def _pca(panel):
    days, n = panel.returns.shape
    out = np.full((days, n, MAX_K), np.nan, dtype=np.float32)
    for t in range(MIN_HISTORY, days):
        cols = panel.eligible(t)
        geo = factors.geometry(panel.returns[t - WINDOW:t, cols], panel.market[t - WINDOW:t])
        out[t, cols] = factors.principal_directions(geo, MAX_K)
    return out


def load():
    """Everything the late-day studies need. The slow parts (daily groups, components) are cached."""
    np.seterr(invalid="ignore", divide="ignore")
    warnings.filterwarnings("ignore")
    panel = data.load_panel(data.LATEST, vix_file=data.LATEST_VIX, fix_corporate_actions=True)
    intraday = data.load_intraday(panel, vintage=data.LATEST_INTRADAY)
    n = panel.returns.shape[1]
    nxt = np.vstack([panel.open_adj[1:] / panel.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    outcome = (panel.close_raw / intraday["price_10"]) * (1 + nxt) - 1
    outcome[data.corporate_actions(panel)] = np.nan            # never held through a split or spin-off night
    sigma = np.maximum(pd.DataFrame(panel.returns).rolling(252).std(ddof=1).shift(1).to_numpy(), 1e-4)
    cache = plots.RESULTS / "_cache" / f"late_day_{data.LATEST}.npz"
    if cache.exists():
        saved = np.load(cache)
        group, beta, loadings = saved["group"], saved["beta"], saved["loadings"]
    else:
        base = signals.build_state(panel, plain_groups=None)                 # eligibility as in every study
        daily = signals.build_state(panel, refit=1, plain_groups=None)
        group = np.where(base.group == signals.NOT_USED, signals.NOT_USED, daily.group)
        beta, loadings = daily.beta, _pca(panel)
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.savez(cache, group=group, beta=beta, loadings=loadings)
    ready = np.isfinite(intraday["price_10"]).sum(axis=1) >= 50
    days = np.flatnonzero(ready & (group != signals.NOT_USED).any(axis=1) & np.isfinite(outcome).any(axis=1))
    return Context(panel, intraday, outcome, np.log(intraday["price_10"] / intraday["vwap_10"]), sigma,
                   group, beta, clusters.factorize(panel.sectors), loadings, days, panel.dates[days])


def centred_ranks(x):
    order = x.argsort().argsort()
    return (order + 0.5) / len(x) - 0.5


def centred_ranks_ties(x):
    """As centred_ranks, but equal values share their average rank (for signals where many stocks did not
    trade, so their move is exactly 0)."""
    from scipy.stats import rankdata
    return (rankdata(x) - 0.5) / len(x) - 0.5


def holdings(ctx, hedge="TDA", k=15, exclude=None, signal=None, form="rank", weight=None):
    """Days x stocks holdings, each day's absolute positions adding to 1 (0 on days not traded)."""
    signal = ctx.signal if signal is None else signal
    held = np.zeros(ctx.outcome.shape)
    for t in ctx.days:
        ok = (ctx.group[t] != signals.NOT_USED) & np.isfinite(signal[t]) & np.isfinite(ctx.sigma[t]) & np.isfinite(ctx.outcome[t])
        if exclude is not None:
            ok &= ~exclude[t]
        if hedge == "TDA":
            ok &= ctx.group[t] >= 0
            labels, counts = np.unique(ctx.group[t, ok], return_counts=True)
            ok &= np.isin(ctx.group[t], labels[counts >= 2])                     # exclusions can leave a group of one
        st = np.flatnonzero(ok)
        if len(st) < 30:
            continue
        beta = ctx.beta[t, st]
        if hedge == "TDA":
            cols = factors.group_exposures(ctx.group[t, st], beta)
        else:
            use = min(k, len(st) // 3)
            cols = np.column_stack([np.ones(len(st)), beta, ctx.loadings[t, st, :use].astype(float)])
        s = signal[t, st]
        s = centred_ranks(s) if form == "rank" else centred_ranks_ties(s) if form == "rank_ties" else s
        w = 1 / ctx.sigma[t, st] ** 2 * (1 if weight is None else weight[t, st])
        held[t, st], _ = portfolio.neutral_book(s, cols, w)
    return held


def nearest_peer_weight(ctx):
    """Days x stocks multiplier 0.5..1.5: rank, among the day's grouped stocks, of each stock's
    correlation with its nearest other stock (its H0 merge height), from the past 252 days."""
    cache = plots.RESULTS / "_cache" / f"nearest_peer_{data.LATEST}.npy"
    if cache.exists():
        nearest = np.load(cache)
    else:
        p = ctx.panel
        nearest = np.full(ctx.outcome.shape, np.nan)
        for t in range(MIN_HISTORY, len(p.dates)):
            cols = p.eligible(t)
            geo = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t])
            nearest[t, cols] = (geo.corr - 2 * np.eye(len(cols))).max(axis=1)
        np.save(cache, nearest)
    out = np.ones(nearest.shape)
    for t in ctx.days:
        ok = np.isfinite(nearest[t]) & (ctx.group[t] >= 0)
        if ok.sum() > 2:
            out[t, ok] = 1 + centred_ranks(nearest[t, ok])
    return out


def blend(tda, pca, w=0.5):
    """w x TDA holdings + (1 - w) x PCA holdings, rescaled to $1 gross each day."""
    h = w * tda + (1 - w) * pca
    gross = np.abs(h).sum(axis=1, keepdims=True)
    return np.divide(h, gross, out=np.zeros_like(h), where=gross > 0)


def late_volume_weight(ctx, until="3:50"):
    """Days x stocks multiplier 0.5..1.5 (studies 48-51): the day's rank of late concentration L, the stock's
    share of today's volume traded in the last part of the session against its median share over the previous
    20 days. until="3:50": share of open-3:50 volume traded 3:00-3:50 (for the 3:50 signal). until="3:40":
    share of open-3:40 volume traded 3:00-3:40 (for the 3:40 signal, so nothing after 3:40 is used).
    Ties share a rank; stocks without L get 1. Trades only: the data has no order-book depth."""
    from . import volume
    vol = volume.load(ctx.panel)
    late, shares = (vol["late"], vol["shares"]) if until == "3:50" else (vol["late_340"], vol["shares_340"])
    L = volume.abnormal(late / shares)
    out = np.ones(L.shape)
    for t in ctx.days:
        ok = np.isfinite(L[t])
        if ok.sum() > 2:
            out[t, ok] = 1 + centred_ranks_ties(L[t, ok])
    return out


def recommended(ctx, signal=None, late_volume=True, volume_until="3:50"):
    """The recommended book. `signal` replaces the 3:50 signal (e.g. the 3:40 one; then pass volume_until="3:40").
    late_volume=False gives the book of studies 26-50 (no late-volume weight)."""
    tonight, _, _ = earnings_nights(ctx)
    m = late_volume_weight(ctx, volume_until) if late_volume else None
    tda = holdings(ctx, "TDA", exclude=tonight, signal=signal, weight=nearest_peer_weight(ctx) * (1 if m is None else m))
    pca = holdings(ctx, "PCA", 15, exclude=tonight, signal=signal, weight=m)
    return blend(tda, pca)


def official_outcomes(ctx):
    """(3:50 price -> next official open, close -> next official open), days x stocks. The official open is the
    listing exchange's opening auction price (study 36); the daily bar's open where no auction print was found."""
    from . import extended
    p = ctx.panel
    found = extended.load(p)["official_open"]
    open_ = np.where(np.isfinite(found), found * p.close_adj / p.close_raw, p.open_adj)
    nxt = np.vstack([open_[1:] / p.close_adj[:-1] - 1, np.full((1, p.returns.shape[1]), np.nan)])
    nxt[data.corporate_actions(p)] = np.nan
    return (p.close_raw / ctx.intraday["price_10"]) * (1 + nxt) - 1, nxt


def daily_returns(ctx, held):
    return pd.Series(np.nansum(held[ctx.days] * ctx.outcome[ctx.days], axis=1), index=ctx.dates)


def earnings_nights(ctx):
    """Days x stocks: True if the stock's earnings came out while the book holds it
    (after 3:50 pm on day t and before the open of the next trading day). Original 8-Ks only.
    Also returns days x stocks 'reported during day t's session' and the per-stock coverage flag."""
    e = pd.read_csv(data.EARNINGS)
    e = e[e.form == "8-K"]
    ny = pd.to_datetime(e.accepted_ny.str[:19])
    col = {s: i for i, s in enumerate(ctx.panel.symbols)}
    dates = ctx.panel.dates
    overnight = np.zeros(ctx.outcome.shape, bool)
    during = np.zeros(ctx.outcome.shape, bool)
    for symbol, stamp in zip(e.symbol, ny):
        i = col.get(symbol)
        if i is None:
            continue
        day = stamp.normalize()
        minutes = stamp.hour * 60 + stamp.minute
        t = dates.searchsorted(day)                    # first trading day on or after the filing date
        if t < len(dates) and dates[t] == day and 9 * 60 + 30 <= minutes < 15 * 60 + 50:
            during[t, i] = True
        elif t < len(dates) and dates[t] == day and minutes >= 15 * 60 + 50:
            overnight[t, i] = True                     # after the 3:50 entry on day t
        else:                                          # before the open (or a non-trading day): night before day t
            if 0 < t <= len(dates):
                overnight[t - 1, i] = True
    covered = np.isin(ctx.panel.symbols, ["XOM", "BLK"], invert=True)   # these two do not file earnings as item 2.02
    return overnight, during, covered
