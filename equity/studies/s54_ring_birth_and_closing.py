"""s54. How rings are born and how they close: the links, the process, and what closing predicts.

Asked December 11 (after study 53): look at the process, not at "ring stocks" or ring counts. In this filtration one
link (a pair of stocks) arrives each time the correlation bar is lowered. An H1 bar is born when a link closes a loop
and dies when a link across the loop fills it in. So every ring names two pairs: its birth link and its closing link.
Unlike the loop drawn through a ring (studies 38-53; two valid drawings share only 74% of their stocks, study 43), both
links are unique. Over calendar time a ring closes when the pair across it comes together ("converged": the user's
"industries moving together as their correlation rises") or when a link of the loop weakens ("broke"). Added while the
design was being written: take liquidity into account, and other mean-reversion effects over longer horizons.

Data to December 4, 2026; everything on 2017 - November 9 (seen). Rings: study 38's significant rings (lifetime above
the market-plus-sectors ceiling) of the 252-day SPY-removed correlation distance. Links: topology.bars_with_links.

Design fixed before results (only the links of 61 rings on 25 sample dates were looked at: are they unique, and is the
closing link on the drawn loop):

  Part A, the links (descriptive). For every significant ring: the correlation of its birth and closing links; whether
      each link joins two TDA groups and two sectors; whether the closing link's stocks are on the drawn loop; sector
      pairs against chance (all pairs of eligible stocks), by period; the links seen most often. Stability against the
      drawn loop: (i) the next traded day and 21 traded days later, the share of rings whose birth link (closing link)
      is again a significant ring's birth link (closing link), against the share whose loop is found again (Jaccard
      >= 0.5, study 44's rule); (ii) on the first traded day of each year, the 252 days resampled in 10-day blocks,
      20 times (study 43), the same three shares.
  Part B, the closing process (descriptive). Every bar of the full H1 diagram, every day, followed to the next traded
      day: a bar continues if one there has the same birth link or the same closing link (the nearest in birth and
      death if several; one to one). For chains significant on at least one day: how long they exist; how they end:
      "closed" (last lifetime below a quarter of the ceiling), "lost track", or still alive at the end of the data.
      For closed chains, from the last significant day to the end, the lifetime lost (in correlation) is split into
      the closing correlation rising ("converged") and the birth correlation falling ("broke"); converged if more
      than half. By year; quarter by quarter against the change in the market's average SPY-removed correlation; the
      sector pairs and named closing links of converged chains, 2025-26.
  Part C, does a closing link predict that its two stocks come together? (primary test)
      Formation dates every 5th traded day while the next 63 traded days are seen. For each significant ring, its
      closing link (i, j). Outcome: the correlation of i and j over the next 63 traded days (SPY removed in that window).
      Controls: the 20 pairs of the same day nearest on five plain measures, each divided by its spread across the
      day's pairs: (1) correlation now (the 252 days); (2) the correlation implied by the top 15 principal components of
      the same days (where the overall structure says the pair should be: if a hole is partly noise, this predicts it
      fills); (3) the strongest two-step connection, max over k of min(corr(i,k), corr(k,j)) (the plain network
      measure of a square or triangle about to close); (4) the change in the pair's correlation over the last 63 days
      (recent trend); (5) liquidity, log of the smaller of the two stocks' 20-day dollar volume. Same-sector status
      matched exactly; the birth and closing links of that day's significant rings are not used as controls.
      Statistic: mean over closing links of (outcome - mean of its 20 controls); 95% interval from blocks of 24
      formation dates (120 traded days), 2,000 draws; two-sided. The user's idea predicts above zero.
      Reported, not tested: unmatched and matched on correlation now only (what the plain measures explain); by ring
      strength (lifetime / ceiling above or below the median; if weak holes are partly noise, their links should come
      together more); the same for birth links (does the loop's weakest link weaken?); by period.
  Part D, mean reversion over several horizons (one test family, Bonferroni 4). Books built like the recommended book
      (half TDA with the nearest-peer weight, half PCA-15, ranked signal, 1/variance weights, cash and beta neutral):
        night  the recommended book (3:50 -> official open, with the late-volume weight);
        1, 5, 21 days  signal = the stock's return over the past h traded days up to 3:50 (its h-day return to the
          close less its last ten minutes), bought or sold at the close and held h traded days; stocks reporting
          earnings while held are left out (the night book's rule, extended).
      Baselines (not tests): Sharpe ratio of the staggered book (1/h of the capital formed each day), bps a day, and
      bps per dollar held by liquidity thirds (20-day dollar volume; Amihud price impact, the 21-day average of
      |return| / dollar volume).
      Test: per held stock and formation day, the return in the bet's direction with the market taken out (bps over
      the holding), weighted by dollars, regressed within each day on three flags: closing-link stock (an end of a
      significant ring's closing link that day), birth-link stock, loop-only stock (on a drawn loop, neither), and
      controls: the size of the move (rank of |signal - beta x SPY's| / volatility), dollar-volume and Amihud ranks,
      and the plain measure of the same idea (the stock's highest correlation with a stock outside its TDA group, and
      its change over 21 traded days). The coefficient on closing-link stock, bps per dollar, at each horizon; 60-day
      blocks, 2,000 draws; Bonferroni 4. Prediction (the user's idea as a mechanism): below zero, more so at longer
      horizons. A stock that is coming together with another group has moved for a lasting reason, so its move away
      from its own peers should reverse less.
  Other secondary tests (Bonferroni 3):
      C1b the closing link's two stocks are in one TDA group 63 days later, against the same controls;
      C2  study 53's lead at the links: in study 53's regression (night book without the weight), the late-volume
          interaction for link stocks (an end of a birth or closing link) minus that for loop-only stocks;
      C3  the original papers' idea, market-wide. "Closing pressure" on day t: over the rings significant 21 traded
          days earlier, the mean change since then in their closing link's correlation less the change in their birth
          link's (holes narrowing). Outcome: the average SPY-removed correlation over the next 21 traded days less that
          over the past 21. Plain: the 21-day change in the 252-day average correlation, its level, and the change in
          the 21-day average correlation over the 21 days before. Standardized coefficient on closing pressure;
          formation every 5th traded day; blocks of 12 formation dates. The original papers' idea predicts above zero.

Changed after the first run (December 11), each reported both ways:
  Part B: the pre-set rule (a bar continues if it keeps its birth or closing link) lost track of 94% of bars, because
      the links change often from day to day. Replaced by the standard way to follow bars through a changing
      filtration: consecutive diagrams matched by the optimal (Wasserstein) matching, a "vineyard"; a bar ends when it
      is matched to the diagonal, i.e. has shrunk to nothing.
  Part C: measure (2) was first computed rescaled, as the correlation between the two stocks' common parts (0.36 for
      closing links, against their actual 0.18), not the factor model's correlation the design names. Corrected; the
      first run's result is kept alongside.
  follow_up() holds the checks added after seeing Part D (not tests).
  follow_up_2() and follow_up_3() hold later checks: look-alike pairs, the 1-day split, other horizons for Part C,
  and books of ring stocks only. Each is run on its own: python -c "import s54_ring_birth_and_closing as s; s.follow_up_3()".

    conda run -n tda python equity/studies/s54_ring_birth_and_closing.py
"""
import dataclasses
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.stats import spearmanr

from tdaeq import data, evaluate, factors, late_day, plots, topology, volume
from s38_rings import ring_days, WINDOW
from s53_ring_volume_lead import Panel, base_matrices

STUDY = "s54_ring_birth_and_closing"
EVERY, AHEAD, NEAR = 5, 63, 20
BLOCK, DRAWS = 60, 2000
HORIZONS = (1, 5, 21)
BAR_COLS = ["t", "birth", "death", "b1", "b2", "c1", "c2"]
rank = late_day.centred_ranks_ties
corr_of = lambda d: 1 - np.asarray(d, float) ** 2 / 2


# ---------------------------------------------------------------- building blocks

def only_200():
    """Study 54's own outputs belong to the 200 stocks; study 55 reuses its functions on the new stocks."""
    if data.UNIVERSE:
        raise RuntimeError("study 54's main and follow-ups run on the 200 stocks only (unset TDAEQ_UNIVERSE)")


def ceilings(ctx, rings):
    """The significance ceiling in force on each traded day (study 38 refreshes it every 21 traded days)."""
    row = {str(d.date()): t for t, d in enumerate(ctx.panel.dates)}
    known = {row[day]: found[0][2] for day, found in rings.items() if found}
    out = np.full(len(ctx.panel.dates), np.nan)
    for k0 in range(0, len(ctx.days), 21):
        block = ctx.days[k0:k0 + 21]
        vals = {known[t] for t in block if t in known}
        if vals:
            assert len(vals) == 1
            out[block] = vals.pop()
    return out


def link_table(ctx):
    """Every H1 bar of every traded day with its birth and closing links (panel columns), the day's average
    SPY-removed correlation, and each stock's highest correlation with a stock outside its TDA group. Cached."""
    cache = plots.RESULTS / "_cache" / f"ring_links_{data.LATEST}.npz"
    if cache.exists():
        s = np.load(cache)
        return pd.DataFrame(s["bars"], columns=BAR_COLS), s["avg_corr"], s["pull"]
    p = ctx.panel
    bars, avg_corr, pull = [], np.full(len(p.dates), np.nan), np.full(p.returns.shape, np.nan)
    for t in ctx.days:
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t])
        b, d, bl, cl = topology.bars_with_links(geo.distance)
        gb = np.where(bl >= 0, cols[np.maximum(bl, 0)], -1)
        gc = np.where(cl >= 0, cols[np.maximum(cl, 0)], -1)
        bars.append(np.column_stack([np.full(len(b), t), b, d, gb, gc]))
        avg_corr[t] = geo.corr[np.triu_indices(len(cols), 1)].mean()
        g = ctx.group[t, cols]
        C = geo.corr.copy()
        C[(g[:, None] == g[None, :]) & (g[:, None] >= 0)] = -2
        np.fill_diagonal(C, -2)
        pull[t, cols] = C.max(axis=1)
    bars = np.vstack(bars)
    np.savez(cache, bars=bars, avg_corr=avg_corr, pull=pull)
    return pd.DataFrame(bars, columns=BAR_COLS), avg_corr, pull


def liquidity(ctx):
    """Days x stocks, known before day t: 20-day average dollar volume and the 21-day Amihud price impact."""
    p = ctx.panel
    bars = data.load_bar_fields(p, fields=("v", "vw"), vintage=data.LATEST)
    dollars = bars["v"] * bars["vw"]
    dv = pd.DataFrame(dollars).rolling(20).mean().shift(1).to_numpy()
    impact = np.abs(np.expm1(p.returns)) / np.where(dollars > 0, dollars, np.nan)
    amihud = pd.DataFrame(impact).rolling(21, min_periods=15).mean().shift(1).to_numpy()
    return dv, amihud


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else np.nan


def link_key(a, b):
    return (int(min(a, b)), int(max(a, b)))


def boot_ratio(S, N, block, draws=DRAWS, seed=0):
    """Pooled mean sum(S) / sum(N) over formation dates, with a block-bootstrap distribution over dates."""
    S, N = np.asarray(S, float), np.asarray(N, float)
    idx = evaluate.block_resamples(len(S), block, draws, seed)
    return float(S.sum() / N.sum()), S[idx].sum(1) / N[idx].sum(1)


def interval(point, boot, tests=1):
    """Point value with its 95% interval and, for a family of `tests` tests, the Bonferroni interval."""
    out = {"value": point, "low": float(np.quantile(boot, 0.025)), "high": float(np.quantile(boot, 0.975))}
    if tests > 1:
        a = 0.05 / tests
        out.update(bonf_low=float(np.quantile(boot, a / 2)), bonf_high=float(np.quantile(boot, 1 - a / 2)))
    return out


def stock_regression(ctx, held, y, regressors, keep=None, block=BLOCK, draws=DRAWS, tests=1, diff=None):
    """Per traded (seen) day: held stocks; outcome sign(held) x y weighted by |held|; regressors (name, days x stocks,
    binary); continuous ones become the day's centred ranks; all demeaned within the day. Coefficients with intervals;
    diff=(name1, name2) adds name1 minus name2 with its interval."""
    p = ctx.panel
    A, b = [], []
    for t in ctx.days:
        if p.dates[t] >= data.FIRST_UNSEEN or (keep is not None and not keep(t)):
            continue
        h = held[t]
        live = (h != 0) & np.isfinite(y[t])
        for _, Z, _ in regressors:
            live &= np.isfinite(Z[t])
        if live.sum() < 30:
            continue
        X = np.column_stack([Z[t, live].astype(float) if binary else rank(Z[t, live]) for _, Z, binary in regressors])
        w, yy = np.abs(h[live]), np.sign(h[live]) * y[t, live]
        X = X - (w[:, None] * X).sum(0) / w.sum()
        A.append(X.T @ (w[:, None] * X))
        b.append(X.T @ (w * (yy - (w * yy).sum() / w.sum())))
    A, b = np.array(A), np.array(b)
    beta = np.linalg.solve(A.sum(0), b.sum(0))
    boot = np.array([np.linalg.solve(A[s].sum(0), b[s].sum(0)) for s in evaluate.block_resamples(len(A), block, draws, 0)])
    res = {name: interval(float(beta[k]), boot[:, k], tests) for k, (name, _, _) in enumerate(regressors)}
    if diff:
        i, j = [[n for n, _, _ in regressors].index(x) for x in diff]
        res[f"{diff[0]} minus {diff[1]}"] = interval(float(beta[i] - beta[j]), boot[:, i] - boot[:, j], tests)
    return res


def per_dollar(ctx, held, y, split=None):
    """Average over seen days of the dollar-weighted return in the bet's direction (bps); by thirds of `split`."""
    p = ctx.panel
    out = defaultdict(list)
    for t in ctx.days:
        if p.dates[t] >= data.FIRST_UNSEEN:
            continue
        h = held[t]
        live = (h != 0) & np.isfinite(y[t])
        if live.sum() < 30:
            continue
        r = np.sign(h[live]) * y[t, live]
        w = np.abs(h[live])
        out["all"].append((w * r).sum() / w.sum())
        if split is not None:
            s = split[t, live]
            ok = np.isfinite(s)
            q = np.full(len(s), -1)
            q[ok] = np.minimum((rank(s[ok]) + 0.5) * 3, 2.999).astype(int)
            for k, name in enumerate(("lowest third", "middle third", "highest third")):
                m = q == k
                if m.any():
                    out[name].append((w[m] * r[m]).sum() / w[m].sum())
    return {k: float(np.mean(v)) for k, v in out.items()}


def setup(ctx):
    """Significant rings with their links and drawn loops (study 38), the full link table and per-day numbers."""
    p = ctx.panel
    first_unseen = int(np.searchsorted(p.dates, data.FIRST_UNSEEN))
    on_ring, rings = ring_days(ctx)
    ceil = ceilings(ctx, rings)
    tab, avg_corr, pull = link_table(ctx)
    tab = tab.astype({"t": int, "b1": int, "b2": int, "c1": int, "c2": int})
    tab["life"] = (tab.death.to_numpy(np.float32) - tab.birth.to_numpy(np.float32)).astype(float)
    tab["ceiling"] = ceil[tab.t]
    tab["sig"] = tab.life > tab.ceiling
    row = {str(d.date()): t for t, d in enumerate(p.dates)}
    col = {s: i for i, s in enumerate(p.symbols)}
    loops = defaultdict(list)
    for day, found in rings.items():
        for b, d, c, members in found:
            loops[row[day]].append((b, d, frozenset(col[s] for s in members)))
    sig = tab[tab.sig].copy()
    def loop_of(r):
        for b, d, m in loops.get(r.t, []):
            if abs(b - r.birth) < 1e-6 and abs(d - r.death) < 1e-6:
                return m
        return None
    sig["loop"] = [loop_of(r) for r in sig.itertuples()]
    sig["strength"] = sig.life / sig.ceiling
    sig["seen"] = sig.t < first_unseen
    match = {"significant_bars": int(len(sig)), "study_38_rings": int(sum(len(v) for v in rings.values())),
             "bars_with_a_drawn_loop": int(sig.loop.notna().sum()),
             "birth_link_tied_or_missing": int((sig.b1 < 0).sum()), "closing_link_tied_or_missing": int((sig.c1 < 0).sum())}
    S = sig[sig.seen & (sig.b1 >= 0) & (sig.c1 >= 0)].copy()
    return SimpleNamespace(first_unseen=first_unseen, rings=rings, ceil=ceil, tab=tab, avg_corr=avg_corr, pull=pull,
                           sig=sig, S=S, match=match)


def stock_flags(ctx, sig):
    """Days x stocks 0/1: an end of a significant ring's closing link; of its birth link; on its drawn loop; loop only."""
    T, N = ctx.panel.returns.shape
    closing_stock, birth_stock, loop_stock = np.zeros((T, N)), np.zeros((T, N)), np.zeros((T, N))
    for r in sig.itertuples():
        if r.c1 >= 0:
            closing_stock[r.t, [r.c1, r.c2]] = 1
        if r.b1 >= 0:
            birth_stock[r.t, [r.b1, r.b2]] = 1
        if r.loop is not None:
            loop_stock[r.t, list(r.loop)] = 1
    return closing_stock, birth_stock, loop_stock, loop_stock * (1 - np.maximum(closing_stock, birth_stock))


def horizon_books(ctx):
    """Part D's books: the night book (recommended) and the 1-, 5- and 21-day books; each one's outcome in bps with the
    market taken out, and its move size. Books cached."""
    p = ctx.panel
    T, N = p.returns.shape
    fast, nxt = late_day.official_outcomes(ctx)
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    ys = {"night": 1e4 * (fast - ctx.beta * spy_night[:, None])}
    sizes = {"night": np.abs((ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma)}
    ret = p.returns
    rsum = lambda x, h: pd.DataFrame(x).rolling(h, min_periods=h).sum().to_numpy()
    cache = plots.RESULTS / "_cache" / f"s54_books_{data.LATEST}.npz"
    saved = dict(np.load(cache)) if cache.exists() else {}
    books = {"night": saved["night"] if "night" in saved else late_day.recommended(ctx)}
    if not saved:
        tonight, during, _ = late_day.earnings_nights(ctx)
        near_w = late_day.nearest_peer_weight(ctx)
    def window_any(mask, a, L):
        cs = np.vstack([np.zeros((1, N)), np.cumsum(mask.astype(float), axis=0)])
        idx = np.arange(T)
        return (cs[np.minimum(idx + a + L, T)] - cs[np.minimum(idx + a, T)]) > 0
    last_ten = np.log(p.close_raw / ctx.intraday["price_10"])
    for h in HORIZONS:
        name = f"{h} day" + ("s" if h > 1 else "")
        fwd = np.vstack([rsum(ret, h)[h:], np.full((h, N), np.nan)])           # returns t+1 .. t+h
        mkt = pd.Series(p.market).rolling(h).sum().to_numpy()
        mfwd = np.r_[mkt[h:], np.full(h, np.nan)]
        outcome = np.expm1(fwd)
        ys[name] = 1e4 * (outcome - ctx.beta * np.expm1(mfwd)[:, None])
        sizes[name] = np.abs((rsum(ret, h) - ctx.beta * mkt[:, None]) / ctx.sigma)
        if name in saved:
            books[name] = saved[name]
            continue
        signal_h = rsum(ret, h) - last_ten
        held_out = window_any(tonight, 0, h) | window_any(during, 1, h)
        ctx_h = dataclasses.replace(ctx, outcome=outcome)
        tda = late_day.holdings(ctx_h, "TDA", exclude=held_out, signal=signal_h, weight=near_w)
        pca = late_day.holdings(ctx_h, "PCA", 15, exclude=held_out, signal=signal_h)
        books[name] = late_day.blend(tda, pca)
    if not saved:
        np.savez(cache, **books)
    return books, ys, sizes, fast, spy_night


def match_diagrams(P, Q):
    """The optimal one-to-one matching of two diagrams (rows: birth, death), as in the Wasserstein distance: a point may
    go to the diagonal instead (cost half its lifetime); between points the cost is the larger of the birth and death
    moves. Returns {i: j} for points matched to points; the others were matched to the diagonal."""
    n, m = len(P), len(Q)
    C = np.zeros((n + m, n + m))
    C[:n, :m] = np.maximum(np.abs(P[:, None, 0] - Q[None, :, 0]), np.abs(P[:, None, 1] - Q[None, :, 1]))
    C[:n, m:] = 1e6
    C[n:, :m] = 1e6
    C[np.arange(n), m + np.arange(n)] = (P[:, 1] - P[:, 0]) / 2
    C[n + np.arange(m), np.arange(m)] = (Q[:, 1] - Q[:, 0]) / 2
    r, c = linear_sum_assignment(C)
    return {int(i): int(j) for i, j in zip(r, c) if i < n and j < m}


def vineyard(ctx, su):
    """Part B: every H1 bar followed from one traded day to the next by the optimal matching of the two diagrams (a
    'vineyard'). A bar ends when it is matched to the diagonal, i.e. it has shrunk to nothing."""
    p, days = ctx.panel, ctx.days
    tab = su.tab
    seen_t = lambda t: t < su.first_unseen
    last_seen_day = max(t for t in days if seen_t(t))
    by_t = {t: grp for t, grp in tab.groupby("t")}
    vine = np.full(len(tab), -1)
    nid, prev = 0, None
    moves, shared = [], []
    for t in days:
        cur = by_t.get(t)
        if cur is None:
            prev = None
            continue
        ids = np.full(len(cur), -1)
        if prev is not None:
            mt = match_diagrams(prev[["birth", "death"]].to_numpy(), cur[["birth", "death"]].to_numpy())
            pidx = prev.index.to_numpy()
            psig = prev.sig.to_numpy()
            for i, j in mt.items():
                ids[j] = vine[pidx[i]]
                if psig[i]:
                    a, b = prev.iloc[i], cur.iloc[j]
                    moves.append(max(abs(a.birth - b.birth), abs(a.death - b.death)))
                    shared.append(bool({a.b1, a.b2, a.c1, a.c2} & {b.b1, b.b2, b.c1, b.c2}))
        for j in range(len(cur)):
            if ids[j] < 0:
                ids[j] = nid
                nid += 1
        vine[cur.index.to_numpy()] = ids
        prev = cur
    tab = tab.assign(vine=vine)
    pos = {t: k for k, t in enumerate(days)}
    rows = []
    for vid, grp in tab[tab.vine >= 0].groupby("vine"):
        if not grp.sig.any():
            continue
        grp = grp.sort_values("t")
        if not seen_t(grp[grp.sig].t.iloc[0]):
            continue
        last = grp.iloc[-1]
        s_row = grp[grp.sig].iloc[-1]
        d_birth = float(corr_of(last.birth) - corr_of(s_row.birth))
        d_close = float(corr_of(last.death) - corr_of(s_row.death))
        conv, broke = max(d_close, 0.0), max(-d_birth, 0.0)
        after = grp[grp.t >= s_row.t]
        rows.append({"vine": int(vid), "start": int(grp.t.iloc[0]), "end": int(last.t), "days": int(len(grp)),
                     "days_significant": int(grp.sig.sum()), "peak_strength": float((grp.life / grp.ceiling).max()),
                     "status": "alive at the end" if last.t >= last_seen_day else "closed",
                     "last_life_over_ceiling": float(last.life / last.ceiling),
                     "days_from_last_significant_to_end": int(pos[last.t] - pos[s_row.t]),
                     "d_birth_corr": d_birth, "d_closing_corr": d_close,
                     "converged_share": conv / (conv + broke) if conv + broke > 0 else np.nan,
                     "closing_links_seen": int(len({link_key(a, b) for a, b in zip(grp.c1, grp.c2)})),
                     "birth_links_seen": int(len({link_key(a, b) for a, b in zip(grp.b1, grp.b2)})),
                     "closing_links_after_last_significant": int(len({link_key(a, b) for a, b in zip(after.c1, after.c2)})),
                     "closing_link_at_end": link_key(last.c1, last.c2), "birth_link_at_end": link_key(last.b1, last.b2),
                     "closing_link_at_last_significant": link_key(s_row.c1, s_row.c2),
                     "birth_link_at_last_significant": link_key(s_row.b1, s_row.b2)})
    vines = pd.DataFrame(rows)
    sym, sec = np.asarray(p.symbols), np.asarray(p.sectors)
    pair_name = lambda a, b: " - ".join(sorted((sec[a], sec[b])))
    link_name = lambda k: f"{sym[k[0]]}-{sym[k[1]]}" if k[0] >= 0 else "tied or missing"
    closed = vines[vines.status == "closed"].copy()
    closed["converged"] = closed.converged_share > 0.5
    closed["year"] = p.dates[closed.end.to_numpy()].year
    B = {"rule": "consecutive diagrams matched optimally (vineyard); the pre-set rule (same birth or closing link) lost track of 94% of bars",
         "check_significant_bars_daily_move_median": float(np.median(moves)), "check_daily_move_p90": float(np.quantile(moves, 0.9)),
         "check_matched_bar_shares_a_link_stock_pct": 100 * float(np.mean(shared)),
         "vines_significant_at_least_once": int(len(vines)),
         "status_pct": {k: 100 * float(v) for k, v in vines.status.value_counts(normalize=True).items()},
         "days_in_full_diagram_median": float(vines.days.median()), "days_in_full_diagram_p90": float(vines.days.quantile(0.9)),
         "days_significant_median": float(vines.days_significant.median()),
         "distinct_closing_links_per_vine_median": float(vines.closing_links_seen.median()),
         "distinct_birth_links_per_vine_median": float(vines.birth_links_seen.median()),
         "closed": {"count": int(len(closed)), "converged_pct": 100 * float(closed.converged.mean()),
                    "last_life_over_ceiling_median": float(closed.last_life_over_ceiling.median()),
                    "median_days_from_last_significant_to_end": float(closed.days_from_last_significant_to_end.median()),
                    "median_change_closing_corr": float(closed.d_closing_corr.median()),
                    "median_change_birth_corr": float(closed.d_birth_corr.median()),
                    "mean_change_closing_corr": float(closed.d_closing_corr.mean()),
                    "mean_change_birth_corr": float(closed.d_birth_corr.mean()),
                    "closing_link_changed_after_last_significant_pct": 100 * float((closed.closing_links_after_last_significant > 1).mean())},
         "converged_pct_by_year": {int(y): 100 * float(v) for y, v in closed.groupby("year").converged.mean().items()},
         "closed_by_year": {int(y): int(v) for y, v in closed.groupby("year").size().items()}}
    closed["quarter"] = pd.Series(p.dates[closed.end.to_numpy()]).dt.to_period("Q").to_numpy()
    qt = closed.groupby("quarter").agg(converged=("converged", "sum"), closed=("converged", "size"))
    ac = pd.Series(su.avg_corr[days], index=p.dates[days])
    ac = ac[ac.index < data.FIRST_UNSEEN]
    acq = ac.groupby(ac.index.to_period("Q")).agg(["first", "last"])
    qt["broke"] = qt.closed - qt.converged
    qt["avg_corr_change"] = (acq["last"] - acq["first"]).reindex(qt.index)
    qt["avg_corr_end"] = acq["last"].reindex(qt.index)
    qt["converged_share"] = qt.converged / qt.closed
    B["quarterly_converged_share_vs_avg_corr_change_rank_corr"] = float(spearmanr(qt.converged_share, qt.avg_corr_change, nan_policy="omit")[0])
    B["quarterly_converged_count_vs_avg_corr_change_rank_corr"] = float(spearmanr(qt.converged, qt.avg_corr_change, nan_policy="omit")[0])
    B["quarterly_broke_count_vs_avg_corr_change_rank_corr"] = float(spearmanr(qt.broke, qt.avg_corr_change, nan_policy="omit")[0])
    conv = closed[closed.converged]
    for period, m in (("2017-2023", conv.year < 2024), ("2024 - Nov 9, 2026", conv.year >= 2024)):
        cnt = Counter(pair_name(*c) for c in conv[m].closing_link_at_end if c[0] >= 0)  # -1: tied or missing link
        B[f"converged_closing_link_sector_pairs_{period}"] = [{"sectors": k, "count": int(v)} for k, v in cnt.most_common(8)]
    top = conv[conv.year >= 2025].sort_values("days_significant", ascending=False).head(15)
    B["converged_2025_26_longest_significant"] = [
        {"closing_link_at_end": link_name(r.closing_link_at_end), "birth_link_at_end": link_name(r.birth_link_at_end),
         "in_diagram_from": str(p.dates[r.start].date()), "closed": str(p.dates[r.end].date()), "days_significant": int(r.days_significant),
         "closing_corr_change": round(r.d_closing_corr, 3), "birth_corr_change": round(r.d_birth_corr, 3)} for r in top.itertuples()]
    return B, vines, qt


def links_description(ctx, su):
    """Part A: what the birth and closing links are, their sectors, and how often each is found again (day to day,
    21 days later, in resampled windows), against the drawn loop. Adds birth_corr and closing_corr to su.S."""
    p, days = ctx.panel, ctx.days
    first_unseen = su.first_unseen
    seen_t = lambda t: t < first_unseen
    ceil, sig, S = su.ceil, su.sig, su.S
    sym, sec = np.asarray(p.symbols), np.asarray(p.sectors)
    g = ctx.group
    same_group = lambda t, a, b: (g[np.asarray(t), np.asarray(a)] == g[np.asarray(t), np.asarray(b)]) & (g[np.asarray(t), np.asarray(a)] >= 0)
    S["birth_corr"], S["closing_corr"] = corr_of(S.birth), corr_of(S.death)
    on_loop = [((c1 in m) + (c2 in m)) if m is not None else -1 for c1, c2, m in zip(S.c1, S.c2, S.loop)]
    birth_on_loop = [((b1 in m) and (b2 in m)) if m is not None else None for b1, b2, m in zip(S.b1, S.b2, S.loop)]
    A = {
        "rings": int(len(S)),
        "birth_link_correlation": {"median": float(S.birth_corr.median()), "p10": float(S.birth_corr.quantile(0.1)), "p90": float(S.birth_corr.quantile(0.9))},
        "closing_link_correlation": {"median": float(S.closing_corr.median()), "p10": float(S.closing_corr.quantile(0.1)), "p90": float(S.closing_corr.quantile(0.9))},
        "birth_link_within_one_tda_group_pct": 100 * float(np.mean(same_group(S.t, S.b1, S.b2))),
        "closing_link_within_one_tda_group_pct": 100 * float(np.mean(same_group(S.t, S.c1, S.c2))),
        "birth_link_within_one_sector_pct": 100 * float(np.mean(sec[S.b1.to_numpy()] == sec[S.b2.to_numpy()])),
        "closing_link_within_one_sector_pct": 100 * float(np.mean(sec[S.c1.to_numpy()] == sec[S.c2.to_numpy()])),
        "birth_link_on_drawn_loop_pct": 100 * float(np.mean([x for x in birth_on_loop if x is not None])),
        "closing_link_stocks_on_drawn_loop_pct": {k: 100 * float(np.mean(np.array([x for x in on_loop if x >= 0]) == n))
                                                  for k, n in (("both", 2), ("one", 1), ("neither", 0))},
    }
    # sector pairs against chance
    pair_name = lambda a, b: " - ".join(sorted((sec[a], sec[b])))
    def chance(ts):
        counts = Counter()
        for t in ts[::21]:
            c = Counter(sec[p.eligible(t)])
            n = sum(c.values())
            for a in c:
                for b in c:
                    if a < b:
                        counts[f"{a} - {b}"] += c[a] * c[b] / (n * (n - 1) / 2)
                    elif a == b:
                        counts[f"{a} - {a}"] += c[a] * (c[a] - 1) / 2 / (n * (n - 1) / 2)
        tot = sum(counts.values())
        return {k: v / tot for k, v in counts.items()}
    sectors_table = {}
    split_t = np.searchsorted(p.dates, data.SPLIT)
    for period, m in (("2017-2023", S.t < split_t), ("2024 - Nov 9, 2026", S.t >= split_t)):
        base = chance(np.unique(S.t[m]))
        for kind, a, b in (("birth", "b1", "b2"), ("closing", "c1", "c2")):
            cnt = Counter(pair_name(x, y) for x, y in zip(S[a][m], S[b][m]))
            n = sum(cnt.values())
            sectors_table[f"{kind} links, {period}"] = [
                {"sectors": k, "share_pct": 100 * v / n, "times_chance": (v / n) / base.get(k, np.nan)} for k, v in cnt.most_common(8)]
    A["sector_pairs_most_common"] = sectors_table
    A["links_seen_on_most_days"] = {
        kind: [{"link": f"{sym[x]}-{sym[y]}", "days": int(v)} for (x, y), v in Counter(zip(S[a], S[b])).most_common(12)]
        for kind, a, b in (("birth", "b1", "b2"), ("closing", "c1", "c2"))}
    recent = S[p.dates[S.t.to_numpy()].year >= 2025]
    A["links_seen_on_most_days_2025_26"] = {
        kind: [{"link": f"{sym[x]}-{sym[y]}", "sectors": pair_name(x, y), "days": int(v)} for (x, y), v in Counter(zip(recent[a], recent[b])).most_common(12)]
        for kind, a, b in (("birth", "b1", "b2"), ("closing", "c1", "c2"))}

    # stability (i): day to day and 21 days later
    by_t = {t: grp for t, grp in S.groupby("t")}
    pos = {t: k for k, t in enumerate(days)}
    stab = {}
    for lag in (1, 21):
        hits = {"birth link": [], "closing link": [], "drawn loop": []}
        for t, grp in by_t.items():
            k = pos[t] + lag
            if k >= len(days) or not seen_t(days[k]):
                continue
            nxt = by_t.get(days[k])
            B_ = {link_key(a, b) for a, b in zip(nxt.b1, nxt.b2)} if nxt is not None else set()
            C_ = {link_key(a, b) for a, b in zip(nxt.c1, nxt.c2)} if nxt is not None else set()
            L_ = [m for m in nxt.loop if m is not None] if nxt is not None else []
            for r in grp.itertuples():
                hits["birth link"].append(link_key(r.b1, r.b2) in B_)
                hits["closing link"].append(link_key(r.c1, r.c2) in C_)
                if r.loop is not None:
                    hits["drawn loop"].append(any(jaccard(set(r.loop), set(m)) >= 0.5 for m in L_))
        stab[f"{lag} traded day(s) later"] = {k: 100 * float(np.mean(v)) for k, v in hits.items()}
    # stability (ii): resampled windows
    rng = np.random.default_rng(0)
    yearly = []
    for y in sorted({p.dates[t].year for t in S.t}):
        cand = [t for t in days if p.dates[t].year == y and seen_t(t) and np.isfinite(ceil[t])]
        if cand:
            yearly.append(cand[0])
    hits = {"birth link": [], "closing link": [], "drawn loop": []}
    for t in yearly:
        cols = p.eligible(t)
        hist, mkt = p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t]
        orig = sig[(sig.t == t) & (sig.b1 >= 0) & (sig.c1 >= 0)]
        for _ in range(20):
            starts = rng.integers(0, WINDOW, WINDOW // 10 + 1)
            idx = np.concatenate([(s0 + np.arange(10)) % WINDOW for s0 in starts])[:WINDOW]
            dist = factors.geometry(hist[idx], mkt[idx]).distance
            b, d, bl, cl = topology.bars_with_links(dist)
            keep = (d.astype(np.float32) - b.astype(np.float32)) > ceil[t]
            B_ = {link_key(cols[x], cols[y]) for x, y in bl[keep] if x >= 0}
            C_ = {link_key(cols[x], cols[y]) for x, y in cl[keep] if x >= 0}
            L_ = [set(cols[m]) for _, _, m in topology.rings(dist, ceil[t])]
            for r in orig.itertuples():
                hits["birth link"].append(link_key(r.b1, r.b2) in B_)
                hits["closing link"].append(link_key(r.c1, r.c2) in C_)
                if r.loop is not None:
                    hits["drawn loop"].append(any(jaccard(set(r.loop), m) >= 0.5 for m in L_))
    stab["resampled windows (first day of each year, 20 resamples)"] = {k: 100 * float(np.mean(v)) for k, v in hits.items()}
    A["found_again_pct"] = stab
    return A


# ---------------------------------------------------------------- main

def main():
    only_200()
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, days = ctx.panel, ctx.days
    out = plots.folder(STUDY)
    first_unseen = int(np.searchsorted(p.dates, data.FIRST_UNSEEN))
    seen_t = lambda t: t < first_unseen
    su = setup(ctx)
    ceil, tab, avg_corr, pull, sig, S = su.ceil, su.tab, su.avg_corr, su.pull, su.sig, su.S
    sym = np.asarray(p.symbols)
    sec = np.asarray(p.sectors)
    report = {"match_with_study_38": su.match}

    # ---------------- Part A: the links ----------------
    A = links_description(ctx, su)
    g = ctx.group                                   # used by Part C below
    report["A_links"] = A
    print(json.dumps(A["found_again_pct"], indent=1, default=float))

    # ---------------- Part B: the closing process ----------------
    B, vines, qt = vineyard(ctx, su)
    report["B_process"] = B
    qt.to_csv(out / "closings_by_quarter.csv")
    vines.to_csv(out / "vines.csv", index=False)
    print(json.dumps(B, indent=1, default=float)[:3000])

    # ---------------- Part C: does a closing link predict that its stocks come together? ----------------
    dv, amihud = liquidity(ctx)
    form = [t for t in days[::EVERY] if t + AHEAD <= first_unseen and t - AHEAD - WINDOW >= 0]
    recs = []
    for f_idx, t in enumerate(form):
        cols = p.eligible(t)
        ok = np.isfinite(p.returns[t:t + AHEAD, cols]).all(0) & np.isfinite(p.returns[t - AHEAD - WINDOW:t - AHEAD, cols]).all(0) & np.isfinite(dv[t, cols])
        keep = cols[ok]
        local = {c: k for k, c in enumerate(keep)}
        geo = factors.geometry(p.returns[t - WINDOW:t, keep], p.market[t - WINDOW:t])
        old = factors.geometry(p.returns[t - AHEAD - WINDOW:t - AHEAD, keep], p.market[t - AHEAD - WINDOW:t - AHEAD])
        fut = factors.geometry(p.returns[t:t + AHEAD, keep], p.market[t:t + AHEAD])
        _, sv, vt = np.linalg.svd(geo.z, full_matrices=False)
        C15 = (vt[:15].T * sv[:15] ** 2) @ vt[:15] / (len(geo.z) - 1)
        implied = C15                            # the factor model's correlation: the part of corr(i, j) the 15 components explain
        dd = np.sqrt(np.diag(C15))
        implied_first = C15 / np.outer(dd, dd)   # first run: rescaled to the correlation of the common parts (not the stated measure)
        R = geo.corr.copy()
        np.fill_diagonal(R, -np.inf)
        two = np.full(R.shape, -np.inf)
        for k in range(len(keep)):
            two = np.maximum(two, np.minimum(R[:, k][:, None], R[k, :][None, :]))
        liq = np.log(dv[t, keep])
        iu = np.triu_indices(len(keep), 1)
        feats = np.column_stack([geo.corr[iu], implied[iu], two[iu], (geo.corr - old.corr)[iu], np.minimum(liq[:, None], liq[None, :])[iu]])
        feats = feats / feats.std(0)
        feats_first = feats.copy()
        feats_first[:, 1] = implied_first[iu] / implied_first[iu].std()
        same_sec = (sec[keep][:, None] == sec[keep][None, :])[iu]
        y = fut.corr[iu]
        later = g[t + AHEAD, keep]
        merged = ((later[:, None] == later[None, :]) & (later[:, None] >= 0))[iu]
        pair_index = {(int(a), int(b)): k for k, (a, b) in enumerate(zip(*iu))}
        today = S[S.t == t]
        flagged = np.zeros(len(y), bool)
        links = []
        for r in today.itertuples():
            for kind, a, b in (("closing", r.c1, r.c2), ("birth", r.b1, r.b2)):
                if a in local and b in local:
                    k = pair_index[link_key(local[a], local[b])]
                    flagged[k] = True
                    links.append((kind, k, r.strength))
        for kind, k, strength in links:
            pool = np.flatnonzero(~flagged & (same_sec == same_sec[k]))
            near = pool[np.argsort(((feats[pool] - feats[k]) ** 2).sum(1))[:NEAR]]
            near1 = pool[np.argsort(np.abs(feats[pool, 0] - feats[k, 0]))[:NEAR]]
            near_first = pool[np.argsort(((feats_first[pool] - feats_first[k]) ** 2).sum(1))[:NEAR]]
            recs.append({"f": f_idx, "t": t, "kind": kind, "strength": strength, "corr_now": geo.corr[iu][k],
                         "corr_implied": implied[iu][k], "two_step": two[iu][k], "corr_change_63": (geo.corr - old.corr)[iu][k],
                         "y": y[k], "y_controls": y[near].mean(), "y_controls_first_run": y[near_first].mean(),
                         "y_controls_corr_only": y[near1].mean(), "y_all": y[~flagged].mean(),
                         "merged": merged[k], "merged_controls": merged[near].mean(), "controls_corr_now": geo.corr[iu][near].mean(),
                         "controls_implied": implied[iu][near].mean(), "controls_two_step": two[iu][near].mean()})
    pr = pd.DataFrame(recs)
    pr["late"] = p.dates[pr.t.to_numpy()] >= data.SPLIT
    nform = len(form)
    def pooled(df, a, b=None, block=24, tests=1):
        d = df[a] - (df[b] if b else 0)
        Ssum = np.bincount(df.f, weights=d, minlength=nform)
        Nsum = np.bincount(df.f, minlength=nform)
        point, boot = boot_ratio(Ssum, Nsum, block)
        return interval(point, boot, tests)
    cl = pr[pr.kind == "closing"]
    bl = pr[pr.kind == "birth"]
    med = cl.strength.median()
    C = {"formation_dates": nform, "closing_links": int(len(cl)), "birth_links": int(len(bl)),
         "closing_links_now": {k: float(cl[k].mean()) for k in ("corr_now", "corr_implied", "two_step", "corr_change_63")},
         "their_controls_now": {k: float(cl[f"controls_{k}"].mean()) for k in ("corr_now", "implied", "two_step")},
         "closing_link_next_63_days_corr": float(cl.y.mean()), "controls_next_63_days_corr": float(cl.y_controls.mean()),
         "all_pairs_next_63_days_corr": float(cl.y_all.mean()),
         "PRIMARY_closing_link_minus_controls": pooled(cl, "y", "y_controls"),
         "first_run_rescaled_implied_closing_link_minus_controls": pooled(cl, "y", "y_controls_first_run"),
         "closing_link_minus_all_pairs (unmatched)": pooled(cl, "y", "y_all"),
         "closing_link_minus_pairs_matched_on_correlation_now_only": pooled(cl, "y", "y_controls_corr_only"),
         "closing_link_change_vs_now": pooled(cl, "y", "corr_now"),
         "stronger_half_minus_controls": pooled(cl[cl.strength >= med], "y", "y_controls"),
         "weaker_half_minus_controls": pooled(cl[cl.strength < med], "y", "y_controls"),
         "before_2024_minus_controls": pooled(cl[~cl.late], "y", "y_controls"),
         "2024_on_minus_controls": pooled(cl[cl.late], "y", "y_controls"),
         "birth_link_minus_controls": pooled(bl, "y", "y_controls"),
         "birth_link_change_vs_now": pooled(bl, "y", "corr_now"),
         "C1b_merged_in_one_group_63_days_later_pct": {"closing_links": 100 * float(cl.merged.mean()), "controls": 100 * float(cl.merged_controls.mean()),
                                                       "difference_points": {k: 100 * v for k, v in pooled(cl, "merged", "merged_controls", tests=3).items()}}}
    report["C_convergence"] = C
    print(json.dumps(C, indent=1, default=float))
    pr.to_csv(out / "link_pairs.csv", index=False)

    # ---------------- Part D: mean reversion over several horizons ----------------
    closing_stock, birth_stock, loop_stock, loop_only = stock_flags(ctx, sig)
    N = p.returns.shape[1]
    dpull = pull - np.vstack([np.full((21, N), np.nan), pull[:-21]])      # traded days are consecutive rows from 2017 on
    books, ys, sizes, fast, spy_night = horizon_books(ctx)
    ret = p.returns
    size_night = sizes["night"]
    D = {"baselines": {}, "TEST_closing_link_stock_bps_per_dollar": {}, "full_fits": {}}
    seen_days = np.array([t for t in days if seen_t(t)])
    daily_simple = np.expm1(ret)
    for name, H in books.items():
        if name == "night":
            pnl = np.nansum(H[seen_days] * fast[seen_days], axis=1)
            hold = 1
        else:
            hold = int(name.split()[0])
            pnl = np.zeros(len(seen_days))
            for j in range(1, hold + 1):
                pnl += np.nansum(H[seen_days - j] * daily_simple[seen_days], axis=1) / hold
        pnl = pnl[hold:]
        sh = evaluate.sharpe_ci(pnl, 60, 2000, 0)
        early = p.dates[seen_days[hold:]] < data.SPLIT
        D["baselines"][name] = {"sharpe": sh[0], "low": sh[1], "high": sh[2], "bps_per_day": 1e4 * float(pnl.mean()),
                                "sharpe_before_2024": evaluate.sharpe(pnl[early]), "sharpe_2024_on": evaluate.sharpe(pnl[~early]),
                                "bps_per_dollar_by_dollar_volume": per_dollar(ctx, H, ys[name], dv),
                                "bps_per_dollar_by_amihud": per_dollar(ctx, H, ys[name], amihud)}
        regs = [("closing-link stock", closing_stock, True), ("birth-link stock", birth_stock, True), ("loop-only stock", loop_only, True),
                ("move size", sizes[name], False), ("dollar volume", dv, False), ("amihud", amihud, False),
                ("highest correlation outside own group", pull, False), ("its change over 21 days", dpull, False)]
        fit = stock_regression(ctx, H, ys[name], regs, block=120 if hold == 21 else BLOCK, tests=4)
        D["TEST_closing_link_stock_bps_per_dollar"][name] = fit["closing-link stock"]
        D["full_fits"][name] = fit
        D["baselines"][name]["share_of_dollars_closing_link_stocks_pct"] = 100 * float(np.mean([np.abs(H[t])[closing_stock[t] > 0].sum() for t in seen_days]))
        D["baselines"][name]["share_of_dollars_loop_stocks_pct"] = 100 * float(np.mean([np.abs(H[t])[loop_stock[t] > 0].sum() for t in seen_days]))
    # liquidity of flagged vs other held stocks (night book)
    H = books["night"]
    liq_rows = defaultdict(list)
    for t in seen_days:
        live = (H[t] != 0) & np.isfinite(dv[t]) & np.isfinite(amihud[t])
        if live.sum() < 30:
            continue
        r_dv, r_am = rank(dv[t, live]), rank(amihud[t, live])
        for nm, flag in (("closing-link stocks", closing_stock[t, live] > 0), ("loop-only stocks", loop_only[t, live] > 0),
                         ("other held stocks", (closing_stock[t, live] + birth_stock[t, live] + loop_stock[t, live]) == 0)):
            if flag.any():
                liq_rows[nm].append((r_dv[flag].mean(), r_am[flag].mean()))
    D["liquidity_rank_of_flagged_stocks"] = {k: {"dollar_volume_rank": float(np.mean([a for a, _ in v])), "amihud_rank": float(np.mean([b for _, b in v]))}
                                             for k, v in liq_rows.items()}
    report["D_mean_reversion"] = D
    print(json.dumps(D, indent=1, default=float))

    # ---------------- C2: study 53's lead at the links ----------------
    vol = volume.load(p)
    Lc = volume.abnormal(vol["late"] / vol["shares"])
    R0 = late_day.recommended(ctx, late_volume=False)
    base = Panel(ctx, R0, fast - ctx.beta * spy_night[:, None], Lc, size_night)
    link_stock = np.maximum(closing_stock, birth_stock)
    feats2 = [("link stock", link_stock, True), ("loop-only stock", loop_only, True)]
    Am, bm = base_matrices(base, feats2)
    beta2 = np.linalg.solve(Am.sum(0), bm.sum(0))
    boot2 = np.array([np.linalg.solve(Am[s].sum(0), bm[s].sum(0)) for s in evaluate.block_resamples(len(Am), BLOCK, DRAWS, 0)])
    report["C2_study_53_lead_at_links"] = {
        "L x link stock": interval(float(beta2[3]), boot2[:, 3]), "L x loop-only stock": interval(float(beta2[6]), boot2[:, 6]),
        "difference": interval(float(beta2[3] - beta2[6]), boot2[:, 3] - boot2[:, 6], 3)}
    print(json.dumps(report["C2_study_53_lead_at_links"], indent=1, default=float))

    # ---------------- C3: closing pressure, market-wide ----------------
    short_ac = {}
    def short_avg(t0, t1):
        if (t0, t1) not in short_ac:
            cols = p.eligible(t0)
            cols = cols[np.isfinite(p.returns[t0:t1, cols]).all(0)]
            gg = factors.geometry(p.returns[t0:t1, cols], p.market[t0:t1])
            short_ac[(t0, t1)] = gg.corr[np.triu_indices(len(cols), 1)].mean()
        return short_ac[(t0, t1)]
    def corr_now(t):
        cols = p.eligible(t)
        loc = {c: k for k, c in enumerate(cols)}
        geo = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t])
        return lambda pairs: np.array([geo.corr[loc[a], loc[b]] if a in loc and b in loc else np.nan for a, b in pairs])
    rows3 = []
    for k, t in enumerate(days):
        if k % EVERY or k < 42 or t + 21 > first_unseen:
            continue
        s0 = days[k - 21]
        old_rings = S[S.t == s0]
        if old_rings.empty:
            continue
        cpairs = list(zip(old_rings.c1, old_rings.c2))
        bpairs = list(zip(old_rings.b1, old_rings.b2))
        at = corr_now(t)
        dc = at(cpairs) - corr_of(old_rings.death.to_numpy())
        db = at(bpairs) - corr_of(old_rings.birth.to_numpy())
        rows3.append({"t": t, "pressure": float(np.nanmean(dc - db)), "d_avg_corr_252": avg_corr[t] - avg_corr[s0],
                      "avg_corr_252": avg_corr[t], "past_short_change": short_avg(t - 21, t) - short_avg(t - 42, t - 21),
                      "outcome": short_avg(t, t + 21) - short_avg(t - 21, t)})
    c3 = pd.DataFrame(rows3).dropna()
    Z = c3[["pressure", "d_avg_corr_252", "avg_corr_252", "past_short_change"]]
    Z = (Z - Z.mean()) / Z.std()
    X = np.column_stack([np.ones(len(Z)), Z.to_numpy()])
    yv = ((c3.outcome - c3.outcome.mean()) / c3.outcome.std()).to_numpy()
    coef = np.linalg.lstsq(X, yv, rcond=None)[0]
    bs = []
    for s_idx in evaluate.block_resamples(len(X), 12, DRAWS, 0):
        bs.append(np.linalg.lstsq(X[s_idx], yv[s_idx], rcond=None)[0])
    bs = np.array(bs)
    report["C3_closing_pressure_market_wide"] = {
        "formation_dates": int(len(c3)),
        "pressure_coefficient": interval(float(coef[1]), bs[:, 1], 3),
        "plain_coefficients": {n: float(c) for n, c in zip(["d_avg_corr_252", "avg_corr_252", "past_short_change"], coef[2:])},
        "pressure_alone_rank_corr_with_outcome": float(spearmanr(c3.pressure, c3.outcome)[0]),
        "pressure_rank_corr_with_d_avg_corr_252": float(spearmanr(c3.pressure, c3.d_avg_corr_252)[0])}
    print(json.dumps(report["C3_closing_pressure_market_wide"], indent=1, default=float))

    # named closing links, for reading
    S_out = S[["t", "birth", "death", "b1", "b2", "c1", "c2", "strength"]].copy()
    S_out.insert(0, "date", p.dates[S_out.t.to_numpy()].date)
    for c_ in ("b1", "b2", "c1", "c2"):
        S_out[c_] = sym[S_out[c_].to_numpy()]
    S_out["birth_corr"], S_out["closing_corr"] = corr_of(S_out.birth), corr_of(S_out.death)
    S_out.drop(columns=["t", "birth", "death"]).rename(columns={"b1": "birth_link_1", "b2": "birth_link_2", "c1": "closing_link_1", "c2": "closing_link_2"}).to_csv(out / "ring_links.csv", index=False)
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()


# ---------------------------------------------------------------- after seeing Part D

def stock_average_corr(ctx):
    """Days x stocks: each stock's average SPY-removed correlation with all other stocks (252 days). Cached."""
    cache = plots.RESULTS / "_cache" / f"avg_stock_corr_{data.LATEST}.npy"
    if cache.exists():
        return np.load(cache)
    p = ctx.panel
    out = np.full(p.returns.shape, np.nan)
    for t in ctx.days:
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t])
        out[t, cols] = (geo.corr.sum(1) - 1) / (len(cols) - 1)
    np.save(cache, out)
    return out


class Permuted:
    """The closing-link coefficient refitted cheaply when the flag is shuffled (Frisch-Waugh): the outcome and the flag
    are each cleaned of the other regressors with one pooled fit, all demeaned within the day and weighted by dollars."""

    def __init__(self, ctx, held, y, others):
        p = ctx.panel
        self.rows, M = [], 0
        for t in ctx.days:
            if p.dates[t] >= data.FIRST_UNSEEN:
                continue
            h = held[t]
            live = (h != 0) & np.isfinite(y[t])
            for _, Z, _ in others:
                live &= np.isfinite(Z[t])
            if live.sum() < 30:
                continue
            w = np.abs(h[live])
            yy = np.sign(h[live]) * y[t, live]
            X = np.column_stack([Z[t, live].astype(float) if b else rank(Z[t, live]) for _, Z, b in others])
            X = X - (w[:, None] * X).sum(0) / w.sum()
            yy = yy - (w * yy).sum() / w.sum()
            M = M + X.T @ (w[:, None] * X)
            self.rows.append([t, live, w, X, yy])
        self.Minv = np.linalg.inv(M)
        gy = self.Minv @ sum(X.T @ (w * yy) for _, _, w, X, yy in self.rows)
        for r in self.rows:
            r[4] = r[4] - r[3] @ gy

    def coef(self, flag):
        fs = []
        g = 0
        for t, live, w, X, _ in self.rows:
            f = flag[t, live].astype(float)
            f = f - (w * f).sum() / w.sum()
            fs.append(f)
            g = g + X.T @ (w * f)
        gf = self.Minv @ g
        num = den = 0.0
        for (t, live, w, X, yr), f in zip(self.rows, fs):
            fr = f - X @ gf
            num += (w * fr * yr).sum()
            den += (w * fr * fr).sum()
        return num / den


def follow_up():
    """Checks added after seeing Part D (not tests). Closing-link stocks reversed MORE per dollar at night and over one
    day, the opposite of the prediction. Bps per dollar are larger for more volatile stocks, and the design's controls
    left volatility out; the ends of a closing link may also simply be stocks on the edge of the structure.
      F1 the same regressions plus the stock's volatility rank; and the outcome per unit of risk (divided by volatility);
      F2 F1 plus plain measures of a stock on the edge: correlation with its nearest stock, in no TDA group, average
         correlation with all stocks;
      F3 block permutation of the closing-link flag with F2's model: stocks' columns shuffled once per 60-day block
         (the same shuffle for every day in it, so how long flags last is kept), 500 times; night and one day;
      F4 F2's model by period, without 2020, for strong and weak rings, and for ends on and off the drawn loop;
      F5 which stocks are closing-link ends, and how they differ from other held stocks;
      F6 sensitivity only, in sample: the night book with closing-link stocks' weights x1.5 and x2, against the book."""
    only_200()
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, days = ctx.panel, ctx.days
    su = setup(ctx)
    sig, pull = su.sig, su.pull
    closing_stock, birth_stock, loop_stock, loop_only = stock_flags(ctx, sig)
    N = p.returns.shape[1]
    dpull = pull - np.vstack([np.full((21, N), np.nan), pull[:-21]])
    books, ys, sizes, fast, spy_night = horizon_books(ctx)
    dv, amihud = liquidity(ctx)
    vol = ctx.sigma
    nearest = np.load(plots.RESULTS / "_cache" / f"nearest_peer_{data.LATEST}.npy")
    ungrouped = (ctx.group == -1).astype(float)
    avg_c = stock_average_corr(ctx)
    flags = [("closing-link stock", closing_stock, True), ("birth-link stock", birth_stock, True), ("loop-only stock", loop_only, True)]
    design = lambda name: [("move size", sizes[name], False), ("dollar volume", dv, False), ("amihud", amihud, False),
                           ("highest correlation outside own group", pull, False), ("its change over 21 days", dpull, False)]
    edge = [("volatility", vol, False), ("correlation with nearest stock", nearest, False), ("no TDA group", ungrouped, True),
            ("average correlation with all stocks", avg_c, False)]
    hold = {"night": 1, "1 day": 1, "5 days": 5, "21 days": 21}
    out = {"F1_volatility": {}, "F1_per_unit_of_risk": {}, "F2_edge_measures": {}, "F2_full_fit_night_and_1_day": {}}
    for name, H in books.items():
        blk = 120 if hold[name] == 21 else BLOCK
        out["F1_volatility"][name] = stock_regression(ctx, H, ys[name], flags + design(name) + edge[:1], block=blk)["closing-link stock"]
        scaled = ys[name] / (vol * np.sqrt(hold[name]) * 1e4)          # return per unit of daily volatility (x sqrt days)
        out["F1_per_unit_of_risk"][name] = stock_regression(ctx, H, scaled, flags + design(name) + edge[:1], block=blk)["closing-link stock"]
        fit = stock_regression(ctx, H, ys[name], flags + design(name) + edge, block=blk)
        out["F2_edge_measures"][name] = fit["closing-link stock"]
        if name in ("night", "1 day"):
            out["F2_full_fit_night_and_1_day"][name] = fit
    print(json.dumps(out, indent=1, default=float)[:4000])
    # F3
    rng = np.random.default_rng(3)
    out["F3_block_permutation"] = {}
    for name in ("night", "1 day"):
        others = flags[1:] + design(name) + edge
        pm = Permuted(ctx, books[name], ys[name], others)
        real = pm.coef(closing_stock)
        perms = []
        for _ in range(500):
            Z = np.zeros_like(closing_stock)
            for start in range(0, len(Z), 60):
                Z[start:start + 60] = closing_stock[start:start + 60][:, rng.permutation(N)]
            perms.append(pm.coef(Z))
        perms = np.array(perms)
        out["F3_block_permutation"][name] = {"real": float(real), "share_at_least_real_abs": float(np.mean(np.abs(perms) >= abs(real))),
                                             "share_at_least_real": float(np.mean(perms >= real)), "p975": float(np.quantile(perms, 0.975)),
                                             "mean": float(perms.mean()), "sd": float(perms.std())}
        print(name, out["F3_block_permutation"][name])
    # F4
    split_keep = {"before 2024": lambda t: p.dates[t] < data.SPLIT, "2024 on": lambda t: p.dates[t] >= data.SPLIT,
                  "without 2020": lambda t: p.dates[t].year != 2020}
    strength = np.zeros(closing_stock.shape)
    on_loop_end, off_loop_end = np.zeros(closing_stock.shape), np.zeros(closing_stock.shape)
    for r in sig.itertuples():
        if r.c1 >= 0:
            for c in (r.c1, r.c2):
                strength[r.t, c] = max(strength[r.t, c], r.strength)
                if r.loop is not None and c in r.loop:
                    on_loop_end[r.t, c] = 1
                else:
                    off_loop_end[r.t, c] = 1
    cut = float(np.median(sig.strength))
    strong_end = (strength >= cut).astype(float) * closing_stock
    weak_end = closing_stock - strong_end
    out["F4"] = {}
    for name in ("night", "1 day"):
        H, y = books[name], ys[name]
        base = flags + design(name) + edge
        res = {k: stock_regression(ctx, H, y, base, keep=f)["closing-link stock"] for k, f in split_keep.items()}
        sw = stock_regression(ctx, H, y, [("strong-ring end", strong_end, True), ("weak-ring end", weak_end, True)] + base[1:])
        res["strong-ring ends"], res["weak-ring ends"] = sw["strong-ring end"], sw["weak-ring end"]
        lo = stock_regression(ctx, H, y, [("end on the drawn loop", on_loop_end, True), ("end off the drawn loop", off_loop_end, True)] + base[1:])
        res["ends on the drawn loop"], res["ends off the drawn loop"] = lo["end on the drawn loop"], lo["end off the drawn loop"]
        out["F4"][name] = res
    # F5
    H = books["night"]
    seen_days = np.array([t for t in days if t < su.first_unseen])
    cnt = Counter()
    desc = defaultdict(lambda: defaultdict(list))
    for t in seen_days:
        live = H[t] != 0
        for c in np.flatnonzero(live & (closing_stock[t] > 0)):
            cnt[p.symbols[c]] += 1
        ok = live & np.isfinite(vol[t]) & np.isfinite(nearest[t]) & np.isfinite(avg_c[t])
        if ok.sum() < 30:
            continue
        ranks = {"volatility": rank(vol[t, ok]), "correlation with nearest stock": rank(nearest[t, ok]),
                 "average correlation with all stocks": rank(avg_c[t, ok]), "no TDA group": ungrouped[t, ok]}
        for grp_name, m in (("closing-link ends", closing_stock[t, ok] > 0), ("loop-only stocks", loop_only[t, ok] > 0),
                            ("other held stocks", (closing_stock[t, ok] + birth_stock[t, ok] + loop_stock[t, ok]) == 0)):
            if m.any():
                for k, v in ranks.items():
                    desc[grp_name][k].append(float(v[m].mean()))
    out["F5"] = {"most_often_closing_link_ends_held": cnt.most_common(20),
                 "average_rank_or_share": {g: {k: float(np.mean(v)) for k, v in d.items()} for g, d in desc.items()}}
    # F6
    tonight, _, _ = late_day.earnings_nights(ctx)
    near_w = late_day.nearest_peer_weight(ctx)
    m = late_day.late_volume_weight(ctx)
    seen = np.asarray(ctx.dates < data.FIRST_UNSEEN)
    daily = lambda h: pd.Series(np.nansum(h[days] * fast[days], axis=1), index=ctx.dates)[seen].to_numpy()
    rW = daily(books["night"])
    out["F6_book_sensitivity_fast"] = {"book": {"sharpe": evaluate.sharpe(rW), "bps_per_day": 1e4 * float(rW.mean())}}
    from s33_day_night import diff_test
    for mult in (1.5, 2.0):
        x = np.where(closing_stock > 0, mult, 1.0)
        Hm = late_day.blend(late_day.holdings(ctx, "TDA", exclude=tonight, weight=near_w * m * x),
                            late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=m * x))
        r = daily(Hm)
        out["F6_book_sensitivity_fast"][f"closing-link stocks x{mult}"] = {"sharpe": evaluate.sharpe(r), "bps_per_day": 1e4 * float(r.mean()),
                                                                           "minus_book": diff_test(r, rW, 1)}
    print(json.dumps({k: out[k] for k in ("F4", "F5", "F6_book_sensitivity_fast")}, indent=1, default=float))
    (plots.RESULTS / STUDY / "follow_up.json").write_text(json.dumps(out, indent=2, default=float))


# ---------------------------------------------------------------- figures (from saved outputs; no tests)

def figures():
    """how_a_ring_is_born_and_closes.png: one real ring at three correlation bars.
    how_rings_fade.png: rings that faded by converging or by breaking, by year, above the market's average correlation.
    what_closing_predicts.png: Part C and Part D (with follow_up's controls)."""
    only_200()
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p = ctx.panel
    out = plots.folder(STUDY)
    rep = json.loads((out / "report.json").read_text())
    su = setup(ctx)
    sym, sec = np.asarray(p.symbols), np.asarray(p.sectors)
    short = {"Information Technology": "Tech", "Communication Services": "Communication", "Consumer Discretionary": "Discretionary",
             "Consumer Staples": "Staples", "Health Care": "Health", "Real Estate": "Real estate"}

    # 1. one ring at three bars: the strongest 2025-26 ring of at most 7 stocks whose closing link is on its drawn loop
    S = su.S
    cand = S[(p.dates[S.t.to_numpy()].year >= 2025) & S.loop.notna()]
    cand = cand[[len(m) <= 7 and r.c1 in m and r.c2 in m for r, m in zip(cand.itertuples(), cand.loop)]]
    r = cand.sort_values("strength", ascending=False).iloc[0]
    t = int(r.t)
    cols = p.eligible(t)
    geo = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t])
    loc = {c: k for k, c in enumerate(cols)}
    members = sorted(r.loop)
    Rm = geo.corr[np.ix_([loc[c] for c in members], [loc[c] for c in members])]
    rb, rd = float(corr_of(r.birth)), float(corr_of(r.death))
    # order the stocks around the loop: walk links at the birth bar, starting from one end of the birth link
    adj = (Rm >= rb - 1e-9) & ~np.eye(len(members), dtype=bool)
    start = members.index(int(r.b1))
    order, prev_k = [start], None
    while len(order) < len(members):
        here = order[-1]
        options = [k for k in np.flatnonzero(adj[here]) if k not in order and not (here == start and k == members.index(int(r.b2)) and len(order) == 1)]
        nxt = max(options, key=lambda k: Rm[here, k]) if options else next(k for k in range(len(members)) if k not in order)
        order.append(nxt)
    names = [members[k] for k in order]
    Rm = geo.corr[np.ix_([loc[c] for c in names], [loc[c] for c in names])]
    n = len(names)
    ang = np.pi / 2 - 2 * np.pi * np.arange(n) / n
    xy = np.column_stack([np.cos(ang), np.sin(ang)])
    birth, closing = {int(r.b1), int(r.b2)}, {int(r.c1), int(r.c2)}
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.9))
    rim = sorted(Rm[i, (i + 1) % n] for i in range(n))                 # the loop's links, weakest first (the birth link)
    above = (rim[0] + rim[1]) / 2
    panels = [(above, f"Bar just above {rb:.2f}:\nthe chain is still open"),
              (rb, f"Bar at {rb:.2f}:\nthe birth link closes the loop"),
              (rd, f"Bar at {rd:.2f}:\nthe closing link fills it in")]
    for ax, (level, title) in zip(axes, panels):
        present = (Rm >= level - 1e-9) & ~np.eye(n, dtype=bool)
        if level == rd:
            for i in range(n):
                for j in range(i + 1, n):
                    for k in range(j + 1, n):
                        if present[i, j] and present[j, k] and present[i, k]:
                            ax.add_patch(Polygon(xy[[i, j, k]], closed=True, facecolor=plots.AQUA, alpha=0.12, lw=0))
        for i in range(n):
            for j in range(i + 1, n):
                if present[i, j]:
                    pair = {names[i], names[j]}
                    colour, lw, z = (plots.BLUE, 3, 3) if pair == birth else (plots.ORANGE, 3, 3) if pair == closing else (plots.GRAY, 1.2, 2)
                    ax.plot(*xy[[i, j]].T, color=colour, lw=lw, zorder=z, solid_capstyle="round")
        ax.scatter(*xy.T, s=80, color=plots.INK, zorder=4, edgecolor=plots.SURFACE, linewidth=2)
        for (x, y), c in zip(xy, names):
            ax.text(1.42 * x, 1.3 * y + (0.12 if y > 0.9 else -0.12 if y < -0.9 else 0), f"{sym[c]}\n{short.get(sec[c], sec[c])}",
                    ha="center", va="center", fontsize=8, color=plots.INK_SOFT)
        ax.set_title(title, fontsize=9.5)
        ax.set_xlim(-1.85, 1.85)
        ax.set_ylim(-1.75, 1.75)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.text(0.01, 0.0, f"{p.dates[t].date()}: a ring of {n} stocks (252-day correlations, SPY removed; lifetime {r.strength:.2f} x the noise ceiling). "
             f"A link is drawn when the pair's correlation is at least the bar.\nBlue: birth link {sym[int(r.b1)]}-{sym[int(r.b2)]} ({rb:.2f}). "
             f"Orange: closing link {sym[int(r.c1)]}-{sym[int(r.c2)]} ({rd:.2f}). Shaded: triangles, which fill the hole. Links among these stocks only.",
             fontsize=8, color=plots.INK_SOFT, va="top")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.08, wspace=0.05)
    plots.save(fig, STUDY, "how_a_ring_is_born_and_closes.png")

    # 2. how rings fade, by year, above the market's average correlation
    vines = pd.read_csv(out / "vines.csv")
    closed = vines[vines.status == "closed"].copy()
    closed["year"] = p.dates[closed.end.to_numpy()].year
    closed["converged"] = closed.converged_share > 0.5
    yr = closed.groupby("year").converged.agg(["sum", "size"])
    yr["broke"] = yr["size"] - yr["sum"]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 5.2), sharex=True, gridspec_kw={"height_ratios": [1.3, 1]})
    x = yr.index.to_numpy()
    a1.bar(x - 0.2, yr["broke"], width=0.38, color=plots.BLUE, label="faded by breaking (a link of the loop weakened)")
    a1.bar(x + 0.2, yr["sum"], width=0.38, color=plots.ORANGE, label="faded by converging (the pair across it came together)")
    a1.set_ylabel("rings that faded")
    a1.set_title("How significant rings faded, by year (2017 - Nov 9, 2026)")
    a1.set_ylim(0, 1.45 * yr[["broke", "sum"]].to_numpy().max())
    a1.legend(loc="upper left", fontsize=8)
    a1.grid(axis="x", visible=False)
    days = ctx.days[ctx.days < su.first_unseen]
    dt = p.dates[days]
    a2.plot(dt.year + (dt.dayofyear - 1) / 365.25, su.avg_corr[days], color=plots.GRAY, lw=1.5)
    a2.set_ylabel("average correlation")
    a2.set_title("The market's average correlation between stocks (signed, SPY removed, 252 days)", fontsize=10)
    a2.set_xticks(x)
    fig.text(0.01, -0.02, "A ring 'faded' when it dropped back to nothing in the persistence diagram (followed day to day by optimal matching). "
             "Converging vs breaking: which of its two correlations did more of the work, from its last significant day to the end.",
             fontsize=8, color=plots.INK_SOFT, wrap=True)
    fig.tight_layout()
    plots.save(fig, STUDY, "how_rings_fade.png")

    # 3. what closing predicts
    fu = json.loads((out / "follow_up.json").read_text()) if (out / "follow_up.json").exists() else None
    C = rep["C_convergence"]
    fig, (b1, b2) = plt.subplots(1, 2, figsize=(10.5, 3.8), gridspec_kw={"width_ratios": [1, 1.25]})
    rows_c = [("against all pairs", C["closing_link_minus_all_pairs (unmatched)"]),
              ("against pairs with the\nsame correlation now", C["closing_link_minus_pairs_matched_on_correlation_now_only"]),
              ("against look-alike pairs\n(all five plain measures)", C["PRIMARY_closing_link_minus_controls"])]
    for k, (lab, v) in enumerate(rows_c):
        b1.plot([v["low"], v["high"]], [k, k], color=plots.ORANGE, lw=2, solid_capstyle="round")
        b1.scatter([v["value"]], [k], color=plots.ORANGE, s=40, zorder=3, edgecolor=plots.SURFACE, linewidth=1.5)
        b1.text(v["high"] + 0.004, k, f"{v['value']:+.3f}", va="center", fontsize=8.5, color=plots.INK_SOFT)
    b1.axvline(0, color=plots.AXIS, lw=1)
    b1.set_yticks(range(len(rows_c)), [lab for lab, _ in rows_c], fontsize=8.5)
    b1.set_xlabel("closing link's correlation over the next 63 days,\nminus the comparison pairs' (95% interval)")
    b1.set_title("Part C: do the two stocks come together?", fontsize=10)
    b1.invert_yaxis()
    f7 = json.loads((out / "follow_up_2.json").read_text())["F7_lookalike_ends"]
    names = list(f7)
    for k, nm in enumerate(names):
        for off, key, colour, lab in ((-0.13, "closing-link stock", plots.ORANGE, "ends of closing links"),
                                      (0.13, "look-alike end", plots.GRAY, "ends of the most similar ordinary pairs")):
            v = f7[nm][key]
            b2.plot([v["low"], v["high"]], [k + off, k + off], color=colour, lw=2, solid_capstyle="round")
            b2.scatter([v["value"]], [k + off], color=colour, s=40, zorder=3, edgecolor=plots.SURFACE, linewidth=1.5,
                       label=lab if k == 0 else None)
    b2.axvline(0, color=plots.AXIS, lw=1)
    b2.set_xscale("symlog", linthresh=10)
    b2.set_xticks([-20, -10, -5, 0, 5, 10, 20, 50])
    b2.set_xticklabels(["-20", "-10", "-5", "0", "5", "10", "20", "50"])
    b2.set_yticks(range(len(names)), [{"night": "night\n(3:50 -> open)"}.get(nm, nm) for nm in names], fontsize=8.5)
    b2.set_xlabel("extra return per dollar against other held stocks, bps\n(95% interval; scale stretched past +/-10)")
    b2.set_title("Part D: do their moves reverse more?", fontsize=10)
    b2.invert_yaxis()
    b2.legend(loc="center right", bbox_to_anchor=(1.0, 0.505), fontsize=7.5)
    fig.text(0.01, -0.03, "Part C: 1,301 closing links, 2017 - Aug 2026, next 63 traded days. Part D: same regression for both groups of stocks, "
             "with liquidity, volatility, move size and edge-of-structure controls (the comparison pairs were added after the fact).",
             fontsize=8, color=plots.INK_SOFT)
    fig.tight_layout()
    plots.save(fig, STUDY, "what_closing_predicts.png")


def lookalike_ends(ctx, su, dv):
    """Days x stocks: 1 at the two ends of the one most similar ordinary pair for each significant ring's closing link
    (Part C's five measures, same-sector status matched, the day's ring links excluded); 0 elsewhere; NaN on days the
    comparison cannot be built. Cached (follow_up_2 F7, study 55)."""
    p, days, sig = ctx.panel, ctx.days, su.sig
    sec = np.asarray(p.sectors)
    cache = plots.RESULTS / "_cache" / f"s54_lookalike_{data.LATEST}.npy"
    if cache.exists():
        look = np.load(cache)
    else:
        look = np.full(p.returns.shape, np.nan)        # NaN on days the comparison cannot be built
        sig_ok = sig[(sig.c1 >= 0) & (sig.b1 >= 0)]
        by_t = {t: g for t, g in sig_ok.groupby("t")}
        for t in days:
            if t - AHEAD - WINDOW < 0:
                continue
            cols = p.eligible(t)
            ok = np.isfinite(p.returns[t - AHEAD - WINDOW:t - AHEAD, cols]).all(0) & np.isfinite(dv[t, cols])
            keep = cols[ok]
            look[t] = 0
            today = by_t.get(t)
            if today is None:
                continue
            local = {c: k for k, c in enumerate(keep)}
            geo = factors.geometry(p.returns[t - WINDOW:t, keep], p.market[t - WINDOW:t])
            old = factors.geometry(p.returns[t - AHEAD - WINDOW:t - AHEAD, keep], p.market[t - AHEAD - WINDOW:t - AHEAD])
            _, sv, vt = np.linalg.svd(geo.z, full_matrices=False)
            implied = (vt[:15].T * sv[:15] ** 2) @ vt[:15] / (len(geo.z) - 1)
            R = geo.corr.copy()
            np.fill_diagonal(R, -np.inf)
            two = np.full(R.shape, -np.inf)
            for k in range(len(keep)):
                two = np.maximum(two, np.minimum(R[:, k][:, None], R[k, :][None, :]))
            liq = np.log(dv[t, keep])
            iu = np.triu_indices(len(keep), 1)
            feats = np.column_stack([geo.corr[iu], implied[iu], two[iu], (geo.corr - old.corr)[iu], np.minimum(liq[:, None], liq[None, :])[iu]])
            feats = feats / feats.std(0)
            same_sec = (sec[keep][:, None] == sec[keep][None, :])[iu]
            pair_index = {(int(a), int(b)): k for k, (a, b) in enumerate(zip(*iu))}
            flagged = np.zeros(len(feats), bool)
            mine = []
            for r in today.itertuples():
                for a, b in ((r.c1, r.c2), (r.b1, r.b2)):
                    if a in local and b in local:
                        flagged[pair_index[link_key(local[a], local[b])]] = True
                if r.c1 in local and r.c2 in local:
                    mine.append(pair_index[link_key(local[r.c1], local[r.c2])])
            for k in mine:
                pool = np.flatnonzero(~flagged & (same_sec == same_sec[k]))
                j = pool[np.argmin(((feats[pool] - feats[k]) ** 2).sum(1))]
                look[t, keep[iu[0][j]]] = 1
                look[t, keep[iu[1][j]]] = 1
        np.save(cache, look)
    return look


def follow_up_2():
    """More checks after seeing Part D (not tests).
      F7 the plain competitor at the level of pairs: for every significant ring's closing link, every traded day, the one
         most similar ordinary pair of that day (Part C's five measures, same-sector status matched; links of the day's
         rings excluded); its two stocks are "look-alike ends". Do they also reverse more? Same model as follow_up F2,
         with both flags; closing-link ends minus look-alike ends with its interval.
      F8 the 1-day book's closing-link effect split into close -> next official open and next open -> next close."""
    only_200()
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, days = ctx.panel, ctx.days
    su = setup(ctx)
    sig, S, pull = su.sig, su.S, su.pull
    closing_stock, birth_stock, loop_stock, loop_only = stock_flags(ctx, sig)
    N = p.returns.shape[1]
    dpull = pull - np.vstack([np.full((21, N), np.nan), pull[:-21]])
    books, ys, sizes, fast, spy_night = horizon_books(ctx)
    dv, amihud = liquidity(ctx)
    nearest = np.load(plots.RESULTS / "_cache" / f"nearest_peer_{data.LATEST}.npy")
    ungrouped = (ctx.group == -1).astype(float)
    avg_c = stock_average_corr(ctx)
    sec = np.asarray(p.sectors)
    look = lookalike_ends(ctx, su, dv)
    design = lambda name: [("move size", sizes[name], False), ("dollar volume", dv, False), ("amihud", amihud, False),
                           ("highest correlation outside own group", pull, False), ("its change over 21 days", dpull, False),
                           ("volatility", ctx.sigma, False), ("correlation with nearest stock", nearest, False),
                           ("no TDA group", ungrouped, True), ("average correlation with all stocks", avg_c, False)]
    out = {"F7_lookalike_ends": {}, "share_of_book_dollars_pct": {}}
    seen_days = [t for t in days if t < su.first_unseen]
    for name in books:
        regs = [("closing-link stock", closing_stock, True), ("look-alike end", look, True), ("birth-link stock", birth_stock, True),
                ("loop-only stock", loop_only, True)] + design(name)
        fit = stock_regression(ctx, books[name], ys[name], regs, block=120 if name == "21 days" else BLOCK,
                               diff=("closing-link stock", "look-alike end"))
        out["F7_lookalike_ends"][name] = {k: fit[k] for k in ("closing-link stock", "look-alike end", "closing-link stock minus look-alike end")}
        H = books[name]
        out["share_of_book_dollars_pct"][name] = {
            "closing-link ends": 100 * float(np.mean([np.abs(H[t])[closing_stock[t] > 0].sum() for t in seen_days])),
            "look-alike ends": 100 * float(np.mean([np.abs(H[t])[look[t] > 0].sum() for t in seen_days]))}
    print(json.dumps(out, indent=1, default=float))
    # F8: the 1-day effect, overnight and next day
    _, nxt = late_day.official_outcomes(ctx)
    R1 = np.vstack([np.expm1(p.returns[1:]), np.full((1, N), np.nan)])           # close t -> close t+1
    day_part = (1 + R1) / (1 + nxt) - 1
    spy_co = np.r_[p.market_open[1:] / p.market_close[:-1] - 1, np.nan]
    spy_cc = np.r_[np.expm1(p.market[1:]), np.nan]
    spy_oc = (1 + spy_cc) / (1 + spy_co) - 1
    pieces = {"close -> next official open": 1e4 * (nxt - ctx.beta * spy_co[:, None]),
              "next open -> next close": 1e4 * (day_part - ctx.beta * spy_oc[:, None])}
    regs = lambda: [("closing-link stock", closing_stock, True), ("birth-link stock", birth_stock, True), ("loop-only stock", loop_only, True)] + design("1 day")
    out["F8_one_day_pieces"] = {k: stock_regression(ctx, books["1 day"], y, regs())["closing-link stock"] for k, y in pieces.items()}
    print(json.dumps(out["F8_one_day_pieces"], indent=1, default=float))
    (plots.RESULTS / STUDY / "follow_up_2.json").write_text(json.dumps(out, indent=2, default=float))


def convergence(ctx, su, dv, H):
    """Part C's primary comparison over the next H traded days: each closing link's correlation minus the average of
    its 20 look-alike pairs (same five measures and matching), pooled by formation date (follow_up_3 F9, study 55)."""
    p, days, S, first_unseen = ctx.panel, ctx.days, su.S, su.first_unseen
    sec = np.asarray(p.sectors)
    form = [t for t in days[::EVERY] if t + H <= first_unseen and t - AHEAD - WINDOW >= 0]
    Ssum, Nsum = np.zeros(len(form)), np.zeros(len(form))
    y_all = []
    for f_idx, t in enumerate(form):
        today = S[S.t == t]
        if today.empty:
            continue
        cols = p.eligible(t)
        ok = (np.isfinite(p.returns[t:t + H, cols]).all(0) & np.isfinite(p.returns[t - AHEAD - WINDOW:t - AHEAD, cols]).all(0)
              & np.isfinite(dv[t, cols]))
        keep = cols[ok]
        local = {c: k for k, c in enumerate(keep)}
        geo = factors.geometry(p.returns[t - WINDOW:t, keep], p.market[t - WINDOW:t])
        old = factors.geometry(p.returns[t - AHEAD - WINDOW:t - AHEAD, keep], p.market[t - AHEAD - WINDOW:t - AHEAD])
        fut = factors.geometry(p.returns[t:t + H, keep], p.market[t:t + H])
        _, sv, vt = np.linalg.svd(geo.z, full_matrices=False)
        implied = (vt[:15].T * sv[:15] ** 2) @ vt[:15] / (len(geo.z) - 1)
        R = geo.corr.copy()
        np.fill_diagonal(R, -np.inf)
        two = np.full(R.shape, -np.inf)
        for k in range(len(keep)):
            two = np.maximum(two, np.minimum(R[:, k][:, None], R[k, :][None, :]))
        liq = np.log(dv[t, keep])
        iu = np.triu_indices(len(keep), 1)
        feats = np.column_stack([geo.corr[iu], implied[iu], two[iu], (geo.corr - old.corr)[iu], np.minimum(liq[:, None], liq[None, :])[iu]])
        feats = feats / feats.std(0)
        same_sec = (sec[keep][:, None] == sec[keep][None, :])[iu]
        y = fut.corr[iu]
        pair_index = {(int(a), int(b)): k for k, (a, b) in enumerate(zip(*iu))}
        flagged = np.zeros(len(y), bool)
        mine = []
        for r in today.itertuples():
            for kind, a, b in (("closing", r.c1, r.c2), ("birth", r.b1, r.b2)):
                if a in local and b in local:
                    k = pair_index[link_key(local[a], local[b])]
                    flagged[k] = True
                    if kind == "closing":
                        mine.append(k)
        for k in mine:
            pool = np.flatnonzero(~flagged & (same_sec == same_sec[k]))
            near = pool[np.argsort(((feats[pool] - feats[k]) ** 2).sum(1))[:NEAR]]
            Ssum[f_idx] += y[k] - y[near].mean()
            Nsum[f_idx] += 1
            y_all.append((y[k], y[near].mean()))
    point, boot = boot_ratio(Ssum, Nsum, 24)
    ya = np.array(y_all)
    return {"closing_links": int(Nsum.sum()), "closing_link_corr": float(ya[:, 0].mean()),
            "lookalike_corr": float(ya[:, 1].mean()), "closing_link_minus_lookalikes": interval(point, boot)}


def ring_only_books(ctx, su, books, ys, groups, names=("night", "1 day"), draws=200, seed=0):
    """Books of ring stocks only (follow_up_3 F10, study 55). Each day, the book's positions on one group of stocks
    (groups: label -> days x stocks flag; the first is the one tested), scaled to $1 gross; return = sum of position x
    outcome with the market taken out. Also the same number of held stocks as the first group, drawn at random."""
    p, days, first_unseen = ctx.panel, ctx.days, su.first_unseen
    seen = np.array([t for t in days if t < first_unseen])
    late = p.dates[seen] >= data.SPLIT
    rng = np.random.default_rng(seed)
    labels = list(groups)
    out = {}
    for name in names:
        Hb, Y = books[name][seen], ys[name][seen]
        held = (np.abs(Hb) > 0) & np.isfinite(Y)
        def sub_book(mask):
            m = mask & held
            gross = np.where(m, np.abs(Hb), 0).sum(1)
            pnl = np.where(m, Hb * np.nan_to_num(Y), 0).sum(1)
            return np.where(gross > 0, pnl / np.where(gross > 0, gross, 1), 0.0), m.sum(1)
        full, _ = sub_book(np.ones_like(held))
        res = {"full_book": {"sharpe": evaluate.sharpe_ci(full / 1e4), "bps_a_day": float(full.mean())}}
        series = {}
        for label in labels:
            r, n = sub_book(np.nan_to_num(groups[label])[seen] > 0)
            series[label] = r
            active = n > 0
            res[label] = {"sharpe": evaluate.sharpe_ci(r / 1e4), "sharpe_before_2024": float(evaluate.sharpe(r[~late] / 1e4)),
                          "sharpe_2024_on": float(evaluate.sharpe(r[late] / 1e4)), "bps_a_day": float(r.mean()),
                          "bps_on_active_days": float(r[active].mean()), "active_days_pct": 100 * float(active.mean()),
                          "stocks_on_active_days_median": float(np.median(n[active])),
                          "correlation_with_full_book": float(np.corrcoef(r, full)[0, 1])}
        res[f"{labels[0]} minus {labels[1]} sharpe"] = evaluate.sharpe_difference_ci(series[labels[0]] / 1e4, series[labels[1]] / 1e4)
        _, n_first = sub_book(np.nan_to_num(groups[labels[0]])[seen] > 0)
        sharpes = []
        for _ in range(draws):
            score = np.where(held, rng.random(held.shape), np.inf)
            order = np.argsort(score, axis=1)
            pick = np.zeros_like(held)
            for t in np.flatnonzero(n_first):
                pick[t, order[t, :n_first[t]]] = True
            r, _ = sub_book(pick)
            sharpes.append(evaluate.sharpe(r / 1e4))
        sharpes = np.array(sharpes)
        res["random_stocks_same_count"] = {"sharpe_median": float(np.median(sharpes)), "p2.5": float(np.quantile(sharpes, 0.025)),
                                           "p97.5": float(np.quantile(sharpes, 0.975)),
                                           "share_of_draws_at_or_above": float(np.mean(sharpes >= res[labels[0]]["sharpe"][0]))}
        out[name] = res
    return out


def follow_up_3():
    """Checks asked for after the write-up (December 11; after the fact, not tests).
      F9  "Does closing forecast nothing?" Part C's primary comparison at other horizons: the closing link's correlation
          over the next 21 and 126 traded days against the same 20 look-alike pairs (63 repeated as a check).
      F10 A book that trades only ring stocks: each day, the recommended night book's (or the 1-day book's) positions on
          closing-link ends only, scaled to $1 gross; return = sum of position x outcome with the market taken out.
          Same construction on look-alike ends, birth-link ends and loop-only stocks, and on the same number of held
          stocks drawn at random each day (200 draws). Built on the data the effect was found in, so in sample."""
    only_200()
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    su = setup(ctx)
    dv, _ = liquidity(ctx)
    out = {"F9_other_horizons": {f"{H} days": convergence(ctx, su, dv, H) for H in (21, 63, 126)}}
    print(json.dumps(out, indent=1, default=float))
    closing_stock, birth_stock, loop_stock, loop_only = stock_flags(ctx, su.sig)
    books, ys, *_ = horizon_books(ctx)
    groups = {"closing-link ends": closing_stock, "look-alike ends": lookalike_ends(ctx, su, dv),
              "birth-link ends": birth_stock, "loop-only stocks": loop_only}
    out["F10_ring_only_books"] = ring_only_books(ctx, su, books, ys, groups)
    print(json.dumps(out["F10_ring_only_books"], indent=1, default=float))
    (plots.RESULTS / STUDY / "follow_up_3.json").write_text(json.dumps(out, indent=2, default=float))
