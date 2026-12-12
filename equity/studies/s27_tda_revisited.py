"""s27. Topological ideas that were only ever tested on the old (whole-day, open-to-close) strategy
or never tested, now on the late-day book. Design and pass rule fixed before results (Nov 29, 2026).

Base books (tdaeq.late_day, data to November 9 for scoring; earnings reporters left out):
  TDA book     study 26's TDA half;   Blend   study 26's recommended book.

  T1  Coarser TDA groups for stocks with no close peer (about 30%, now skipped). Neutrality inside
      small groups already implies neutrality inside the larger groups that contain them, so the
      only new use of the tree's higher levels is for these stocks: trade them, hedged inside an
      HDBSCAN group with smallest size 5 (T1a) or 10 (T1b), k = 1, rebuilt daily.
      Plain reference: hedge them inside their sector (study 16 found this hurts).
  T2  Weight positions by hedge quality: weights x (1 + rank), rank centred in -0.5..0.5, by
        a  correlation with the nearest other stock (the H0 merge height of the stock)
        b  average correlation with the other members of its group
        c  group stability: share of today's group-mates who were group-mates 21 trading days ago
        d  as a, but drop the loosest third instead of weighting
  T3  Size the Blend by one market-shape measure (study 25's rule: thirds fitted before 2024,
      size = mean / variance in each third; scored on 2024 on, where it was not fitted).
      Measures from study 7, each from the 120 days before the trade (study 7's window; this line said 252 until
      Astra's review, December 8):
        H0 mean merge height, total H1 ring lifetime, number of groups, share with no peer,
        5-day change of the H1 diagram.  Plain reference: average absolute correlation.
  T4  The group-wide part of the late move, which the hedge removes: a second book betting against
      each group's average late move, cash and SPY neutral, mixed with the TDA book at equal risk
      (T4a TDA groups, T4b sectors).

PASS RULE. 13 tests, so a 95% interval would let about one through by luck. A test passes only if
  (1) its Sharpe gain has a Bonferroni interval, 1 - 0.05/13 = 99.6%, above zero
      (2017 - Nov 9 for T1, T2, T4; 2024 on for T3, the part not fitted), and
  (2) the gain is positive both before 2024 and from 2024 on.
Intervals: circular block bootstrap, 60-day blocks, 4,000 resamples.

    conda run -n tda python equity/studies/s27_tda_revisited.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from s25_sizing import normalise, tercile_rule
from s26_recommended import blend
from tdaeq import data, evaluate, factors, late_day, plots, portfolio, signals
from tdaeq.data import MIN_HISTORY

STUDY = "s27_tda_revisited"
TESTS = 13
LEVEL = 1 - 0.05 / TESTS


def sharpe_gain(a, b, reps=4000, block=60, seed=0):
    a, b = np.asarray(a), np.asarray(b)
    rows = evaluate.block_resamples(len(a), block, reps, seed)
    ratio = lambda x: x.mean(axis=1) / x.std(axis=1, ddof=1) * np.sqrt(252)
    diff = ratio(a[rows]) - ratio(b[rows])
    q = [(1 - LEVEL) / 2, 0.025, 0.975, 1 - (1 - LEVEL) / 2]
    lo_b, lo, hi, hi_b = np.quantile(diff, q)
    return evaluate.sharpe(a) - evaluate.sharpe(b), lo, hi, lo_b, hi_b


def judge(name, r, ref, dates, scored):
    early, late = scored & (dates < data.SPLIT), scored & (dates >= data.SPLIT)
    d, lo, hi, lo_b, hi_b = sharpe_gain(r[scored], ref[scored])
    d_early = evaluate.sharpe(r[early]) - evaluate.sharpe(ref[early])
    d_late = evaluate.sharpe(r[late]) - evaluate.sharpe(ref[late])
    return {"test": name, "sharpe": evaluate.sharpe(r[scored]), "reference": evaluate.sharpe(ref[scored]), "gain": d,
            "ci95_low": lo, "ci95_high": hi, "bonferroni_low": lo_b, "bonferroni_high": hi_b,
            "gain_before_2024": d_early, "gain_2024_on": d_late,
            "passes": bool(lo_b > 0 and d_early > 0 and d_late > 0)}


def peer_quality(ctx):
    """Days x stocks: nearest-peer correlation, average correlation inside the group, group stability."""
    cache = plots.RESULTS / "_cache" / f"peer_quality_{data.LATEST}.npz"
    if cache.exists():
        s = np.load(cache)
        return s["nearest"], s["cohesion"], s["stability"]
    p = ctx.panel
    shape = ctx.outcome.shape
    nearest, cohesion, stability = np.full(shape, np.nan), np.full(shape, np.nan), np.full(shape, np.nan)
    for t in range(MIN_HISTORY, len(p.dates)):
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - late_day.WINDOW:t, cols], p.market[t - late_day.WINDOW:t])
        corr = geo.corr - 2 * np.eye(len(cols))
        nearest[t, cols] = corr.max(axis=1)
        g = ctx.group[t, cols]
        same = (g[:, None] == g[None, :]) & (g[:, None] >= 0)
        np.fill_diagonal(same, False)
        with np.errstate(invalid="ignore"):
            cohesion[t, cols] = np.where(same.any(1), (np.where(same, geo.corr, 0)).sum(1) / same.sum(1), np.nan)
        if t >= MIN_HISTORY + 21:
            g_old = ctx.group[t - 21, cols]
            kept = same & (g_old[:, None] == g_old[None, :]) & (g_old[:, None] >= 0)
            stability[t, cols] = np.where(same.any(1), kept.sum(1) / np.maximum(same.sum(1), 1), np.nan)
    np.savez(cache, nearest=nearest, cohesion=cohesion, stability=stability)
    return nearest, cohesion, stability


def coarse_groups(ctx, smallest):
    cache = plots.RESULTS / "_cache" / f"coarse_groups_{smallest}_{data.LATEST}.npy"
    if cache.exists():
        return np.load(cache)
    state = signals.build_state(ctx.panel, refit=1, plain_groups=None, min_cluster_size=smallest, min_samples=1)
    g = np.where(ctx.group == signals.NOT_USED, signals.NOT_USED, state.group)
    np.save(cache, g)
    return g


def tda_book(ctx, exclude, labels=None, weight=None):
    """The TDA book with optional replacement labels (any label >= 0 is traded) and weight multipliers."""
    labels = ctx.group if labels is None else labels
    held = np.zeros(ctx.outcome.shape)
    for t in ctx.days:
        ok = (labels[t] >= 0) & np.isfinite(ctx.signal[t]) & np.isfinite(ctx.sigma[t]) & np.isfinite(ctx.outcome[t]) & ~exclude[t]
        if weight is not None:
            ok &= np.isfinite(weight[t]) & (weight[t] > 0)
        u, c = np.unique(labels[t, ok], return_counts=True)
        ok &= np.isin(labels[t], u[c >= 2])
        st = np.flatnonzero(ok)
        if len(st) < 30:
            continue
        w = 1 / ctx.sigma[t, st] ** 2 * (1 if weight is None else weight[t, st])
        held[t, st], _ = portfolio.neutral_book(late_day.centred_ranks(ctx.signal[t, st]),
                                                factors.group_exposures(labels[t, st], ctx.beta[t, st]), w)
    return held


def rank_weight(x, ctx):
    out = np.full(x.shape, np.nan)
    for t in ctx.days:
        ok = np.isfinite(x[t]) & (ctx.group[t] >= 0)
        if ok.sum() > 2:
            out[t, ok] = 1 + late_day.centred_ranks(x[t, ok])
    return out


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    dates = ctx.dates
    out = plots.folder(STUDY)
    tonight, _, _ = late_day.earnings_nights(ctx)
    seen = (dates < data.FIRST_UNSEEN)
    ret = lambda h: late_day.daily_returns(ctx, h).to_numpy()
    tda = late_day.holdings(ctx, "TDA", exclude=tonight)
    pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight)
    r_tda, r_blend = ret(tda), ret(blend(tda, pca)[0])
    rows, extra = [], {}
    print(f"base: TDA book {evaluate.sharpe(r_tda[seen]):.2f}, Blend {evaluate.sharpe(r_blend[seen]):.2f}", flush=True)

    # T1: coarser groups for stocks with no fine peer
    for tag, smallest in (("T1a", 5), ("T1b", 10)):
        coarse = coarse_groups(ctx, smallest)
        labels = np.where(ctx.group >= 0, ctx.group, np.where(coarse >= 0, 100_000 + coarse, -1))
        h = tda_book(ctx, tonight, labels)
        r = ret(h)
        rows.append(judge(f"{tag} no-peer stocks hedged in TDA groups of 5+ (smallest {smallest})", r, r_tda, dates, seen))
        extra[f"{tag}_share_of_stocks_added"] = float(((ctx.group[ctx.days] == -1) & (coarse[ctx.days] >= 0)).sum() / (ctx.group[ctx.days] >= 0).sum())
        extra[f"{tag}_blend_sharpe"] = evaluate.sharpe(ret(blend(h, pca)[0])[seen])
        print(rows[-1], flush=True)
    sector_labels = np.where(ctx.group >= 0, ctx.group, np.where(ctx.group == -1, 100_000 + ctx.sector[None, :], -1))
    extra["T1_reference_no_peer_in_sector_sharpe"] = evaluate.sharpe(ret(tda_book(ctx, tonight, sector_labels))[seen])

    # T2: weight by hedge quality
    nearest, cohesion, stability = peer_quality(ctx)
    for tag, x, label in (("T2a", nearest, "nearest-peer correlation (H0 merge height)"), ("T2b", cohesion, "average correlation inside the group"),
                          ("T2c", stability, "group stability over 21 days")):
        r = ret(tda_book(ctx, tonight, weight=rank_weight(x, ctx)))
        rows.append(judge(f"{tag} weight by {label}", r, r_tda, dates, seen))
        print(rows[-1], flush=True)
    loose = rank_weight(nearest, ctx)
    drop = np.where(loose < 1 - 1 / 6, 0, 1.0)
    rows.append(judge("T2d drop the loosest third by nearest-peer correlation", ret(tda_book(ctx, tonight, weight=drop)), r_tda, dates, seen))
    print(rows[-1], flush=True)

    # T3: size the blend by a market-shape measure (fitted before 2024, judged on 2024 on)
    shape = pd.read_csv(plots.RESULTS / "s07_market_shape/daily_measures.csv", index_col=0, parse_dates=True).reindex(dates)
    early, late = (dates < data.SPLIT), seen & (dates >= data.SPLIT)
    for tag, col in (("T3a", "h0_mean_death"), ("T3b", "h1_total"), ("T3c", "groups"), ("T3d", "no_peer_share"), ("T3e", "ring_change_5d"), ("ref", "mean_abs_corr")):
        x = shape[col].to_numpy()
        m = normalise(np.nan_to_num(tercile_rule(x, r_blend, early & np.isfinite(x)), nan=1.0))
        row = judge(f"{tag} size the Blend by {col}", m * r_blend, r_blend, dates, late)
        row["gain_before_2024"] = evaluate.sharpe((m * r_blend)[early]) - evaluate.sharpe(r_blend[early])   # fitted there: in-sample
        row["passes"] = bool(row["bonferroni_low"] > 0 and row["gain_before_2024"] > 0 and row["gain_2024_on"] > 0) if tag != "ref" else None
        rows.append(row)
        print(rows[-1], flush=True)

    # T4: the group-wide part of the late move
    for tag, labels in (("T4a", "TDA"), ("T4b", "Sector")):
        held = np.zeros(ctx.outcome.shape)
        for t in ctx.days:
            ok = (ctx.group[t] >= 0) & np.isfinite(ctx.signal[t]) & np.isfinite(ctx.sigma[t]) & np.isfinite(ctx.outcome[t]) & ~tonight[t]
            lab = ctx.group[t] if labels == "TDA" else ctx.sector
            st = np.flatnonzero(ok)
            if len(st) < 30:
                continue
            g = lab[st]
            mean = pd.Series(ctx.signal[t, st]).groupby(g).transform("mean").to_numpy()
            held[t, st], _ = portfolio.neutral_book(mean, np.column_stack([np.ones(len(st)), ctx.beta[t, st]]), 1 / ctx.sigma[t, st] ** 2)
        r4 = ret(held)
        mix = r_tda / r_tda[seen].std() + r4 / r4[seen].std()
        row = judge(f"{tag} add a book against the {labels}-group-wide late move (equal risk)", mix, r_tda, dates, seen)
        row["own_sharpe"], row["corr_with_tda_book"] = evaluate.sharpe(r4[seen]), float(np.corrcoef(r4[seen], r_tda[seen])[0, 1])
        rows.append(row)
        print(rows[-1], flush=True)

    table = pd.DataFrame(rows)
    table.to_csv(out / "tests.csv", index=False)
    (out / "extra.json").write_text(json.dumps(extra, indent=2, default=float))
    pd.set_option("display.width", 250)
    print(table[["test", "sharpe", "reference", "gain", "ci95_low", "ci95_high", "bonferroni_low", "bonferroni_high",
                 "gain_before_2024", "gain_2024_on", "passes"]].round(2).to_string(index=False))
    print(extra)


if __name__ == "__main__":
    main()
