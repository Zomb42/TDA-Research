"""s43. Does sitting on an H1 ring forecast that a stock's peers will hedge it badly?

Proposed in Astra's review (equity/ASTRA_AUDIT.md, study 42). Study 38 found a hint that stocks on rings are
hedged a little worse by their group (+7%, borderline; +9%, just certain, after its December 8 units fix) but no trading use. A stock on a ring sits between groups,
so a plain explanation exists: it is about as close to a second group as to its own. This study asks whether
the ring flag adds anything to a forecast of future hedge error once that plain explanation is in the model.

Data to December 4, 2026; formation dates 2017 - November 9, 2026 (20-day outcomes end before November 10).
Rings: study 38's (cache), from the same 252-day SPY-removed correlation distances as the groups.

Design fixed before results:

  Part A, are the traced loops really the rings? For every formation date (every 5th traded day), Ripser's
      representative cocycle of each counted bar. A loop goes around the bar's hole if it crosses the cocycle an
      odd number of times (Astra's check). Two loops per bar: study 38's (closing link + shortest path by
      distance through shorter links) and an alternative (the same, shortest by number of links). Share of
      loops that pass the check, and how much the two stock lists overlap.
  Part B, are the flags stable? On the first formation date of each year, the 252 days behind it resampled in
      blocks of 10 days (all stocks together), 20 times, rings recomputed with that date's ceiling. For the stocks
      flagged on the real data: the share of resamples that flag them again, against the share for any stock.
  Part C, the forecast (one test). Stocks in an H0 group of 2 or more on each formation date t. Outcome: the
      log of the mean squared hedge error over days t to t+19, the hedge being the average of the other group
      members' SPY-removed returns (as in study 2), divided by the stock's variance over the 252 days before t.
      Plain features, all from the 252 days before t: log volatility, log group size, log past hedge error
      (the same hedge, same window), correlation with the own group's other members, and the highest
      correlation with any other group's average (Astra's list). Ring model: the same plus the ring flag.
      Least squares fitted on formation dates whose outcome ends before 2024, scored on formation dates from
      2024 on. Test: mean squared forecast error, plain minus ring model, averaged per formation date;
      95% interval from resampling blocks of 12 formation dates (60 trading days), 2,000 draws.
      Secondary (Bonferroni 2): the flag from the alternative loop; the flag from loops that pass the check.
      Reported without tests: the raw gap in the outcome between ring and other stocks, and the ring
      coefficient in the fitted model with an interval from resampling blocks of training dates.

    conda run -n tda python equity/studies/s43_ring_hedge_forecast.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from ripser import ripser
from scipy.sparse.csgraph import shortest_path

from tdaeq import data, evaluate, factors, late_day, plots, topology
from s38_rings import ring_days, WINDOW

STUDY = "s43_ring_hedge_forecast"
EVERY, HORIZON, RESAMPLES, BLOCK = 5, 20, 20, 10


def trace(off, birth, hops):
    """Ordered loop (list of stocks) for a bar born at `birth`: the closing link plus the shortest path between its
    two stocks through links that already exist, by distance or by number of links. None if it cannot be traced."""
    for i, j in np.argwhere(np.triu(off == np.float32(birth))):
        for below in (off < off[i, j], off <= off[i, j]):
            graph = np.where(below, 1.0 if hops else off, 0).astype(float)
            graph[i, j] = graph[j, i] = 0
            _, before = shortest_path(graph, directed=False, unweighted=hops, indices=i, return_predecessors=True)
            if before[j] >= 0:
                path, k = [j], j
                while k != i:
                    k = before[k]
                    path.append(k)
                return path                                            # j ... i; the closing link is (i, j)
    return None


def crosses_oddly(path, cocycle):
    edges = {frozenset((int(a), int(b))) for a, b, _ in cocycle}
    loop = [frozenset((path[k], path[k + 1])) for k in range(len(path) - 1)] + [frozenset((path[-1], path[0]))]
    return sum(e in edges for e in loop) % 2 == 1


def loops_on(distance, ceiling):
    """Counted bars on one date: [(primary loop, alternative loop, primary passes, alternative passes)]."""
    res = ripser(distance, distance_matrix=True, maxdim=1, do_cocycles=True)
    bars, cocycles = res["dgms"][1], res["cocycles"][1]
    off = distance.astype(np.float32) + np.diag(np.full(len(distance), np.inf, dtype=np.float32))
    out = []
    for (birth, death), cocycle in zip(bars, cocycles):
        if death - birth <= ceiling:
            continue
        a, b = trace(off, birth, False), trace(off, birth, True)
        if a is not None and b is not None:
            out.append((a, b, crosses_oddly(a, cocycle), crosses_oddly(b, cocycle)))
    return out


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, days = ctx.panel, ctx.days
    out = plots.folder(STUDY)
    on_ring, rings = ring_days(ctx)
    n = p.returns.shape[1]
    ceiling = {day: rs[0][2] for day, rs in rings.items() if rs}
    report = {"loops": {}, "stability": {}, "forecast": {}}

    # ---------------- Part A: loops and their check, every formation date ----------------
    form = [t for t in days[::EVERY] if t + HORIZON <= len(p.dates) and p.dates[t + HORIZON - 1] < data.FIRST_UNSEEN]
    flags = {k: np.zeros((len(p.dates), n), bool) for k in ("alternative", "checked")}
    n_loops, pass_a, pass_b, jac, match = 0, 0, 0, [], []
    for t in form:
        day = str(p.dates[t].date())
        if day not in ceiling:
            match.append(not on_ring[t].any())
            continue
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t])
        primary = np.zeros(len(cols), bool)
        for a, b, ok_a, ok_b in loops_on(geo.distance, ceiling[day]):
            n_loops += 1
            pass_a += ok_a
            pass_b += ok_b
            jac.append(len(set(a) & set(b)) / len(set(a) | set(b)))
            primary[a] = True
            flags["alternative"][t, cols[b]] = True
            if ok_a:
                flags["checked"][t, cols[a]] = True
        match.append(bool((primary == on_ring[t, cols]).all()))
    report["loops"] = {"formation_dates": len(form), "loops": n_loops,
                       "primary_loops_passing_pct": 100 * pass_a / max(n_loops, 1),
                       "alternative_loops_passing_pct": 100 * pass_b / max(n_loops, 1),
                       "primary_vs_alternative_overlap_mean": float(np.mean(jac)) if jac else np.nan,
                       "identical_stock_lists_pct": 100 * float(np.mean(np.array(jac) == 1)) if jac else np.nan,
                       "same_flags_as_study_38_pct": 100 * float(np.mean(match))}

    # ---------------- Part B: stability of the flags under resampled days ----------------
    rng = np.random.default_rng(0)
    yearly = [t for t in form if str(p.dates[t].date()) in ceiling]
    yearly = [next(t for t in yearly if p.dates[t].year == y) for y in sorted({p.dates[t].year for t in yearly})]
    again, base, any_ring = [], [], []
    for t in yearly:
        cols = p.eligible(t)
        hist, mkt = p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t]
        flagged = on_ring[t, cols]
        hits = np.zeros(len(cols))
        for _ in range(RESAMPLES):
            starts = rng.integers(0, WINDOW, WINDOW // BLOCK + 1)
            idx = np.concatenate([(s + np.arange(BLOCK)) % WINDOW for s in starts])[:WINDOW]
            found = topology.rings(factors.geometry(hist[idx], mkt[idx]).distance, ceiling[str(p.dates[t].date())])
            now = np.zeros(len(cols), bool)
            for _, _, members in found:
                now[members] = True
            hits += now
            any_ring.append(bool(found))
        again.append(hits[flagged].mean() / RESAMPLES)
        base.append(hits.mean() / RESAMPLES)
    report["stability"] = {"dates": [str(p.dates[t].date()) for t in yearly],
                           "flagged_stocks_flagged_again_pct": [100 * x for x in again],
                           "any_stock_flagged_pct": [100 * x for x in base],
                           "mean_flagged_again_pct": 100 * float(np.mean(again)), "mean_any_stock_pct": 100 * float(np.mean(base)),
                           "resamples_with_a_ring_pct": 100 * float(np.mean(any_ring))}

    # ---------------- Part C: the forecast ----------------
    rows = []
    for k, t in enumerate(form):
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t])
        fut = p.returns[t:t + HORIZON, cols] - geo.alpha - np.outer(p.market[t:t + HORIZON], geo.beta)
        g = ctx.group[t, cols].copy()
        g[~np.isfinite(fut).all(axis=0)] = -1                                  # no full outcome: not scored, not a peer
        labels, counts = np.unique(g[g >= 0], return_counts=True)
        big = labels[counts >= 2]
        past = geo.residual
        means = np.column_stack([past[:, g == c].mean(axis=1) for c in big])   # each group's average, past window
        zs = (past - past.mean(0)) / past.std(0)
        zm = (means - means.mean(0)) / means.std(0)
        corr_to_group = zs.T @ zm / len(past)                                  # stocks x groups
        for c_idx, c in enumerate(big):
            members = np.flatnonzero(g == c)
            m = len(members)
            for i in members:
                others_past = (past[:, members].sum(1) - past[:, i]) / (m - 1)
                others_fut = (fut[:, members].sum(1) - fut[:, i]) / (m - 1)
                var = geo.sigma[i] ** 2
                other_groups = np.delete(corr_to_group[i], c_idx)
                rows.append({"t": t, "y": np.log(np.mean((fut[:, i] - others_fut) ** 2) / var),
                             "log_vol": np.log(geo.sigma[i]), "log_size": np.log(m),
                             "log_past_error": np.log(np.mean((past[:, i] - others_past) ** 2) / var),
                             "corr_own": np.corrcoef(past[:, i], others_past)[0, 1],
                             "corr_best_other": other_groups.max() if len(other_groups) else 0.0,
                             "ring": on_ring[t, cols[i]], "ring_alternative": flags["alternative"][t, cols[i]],
                             "ring_checked": flags["checked"][t, cols[i]]})
    df = pd.DataFrame(rows)
    end = np.array([p.dates[t + HORIZON - 1] for t in df.t])
    start = np.array([p.dates[t] for t in df.t])
    train, test = end < data.SPLIT, start >= data.SPLIT
    plain = ["log_vol", "log_size", "log_past_error", "corr_own", "corr_best_other"]
    design = lambda d, extra: np.column_stack([np.ones(len(d))] + [d[c].to_numpy(float) for c in plain + extra])
    fit = lambda d, extra: np.linalg.lstsq(design(d, extra), d.y.to_numpy(), rcond=None)[0]
    loss = lambda d, extra, coef: (d.y.to_numpy() - design(d, extra) @ coef) ** 2
    tr, te = df[train], df[test]
    test_dates = np.array(sorted(te.t.unique()))
    per_date = lambda l: pd.Series(l, index=te.t.to_numpy()).groupby(level=0).mean().reindex(test_dates).to_numpy()
    base_loss = per_date(loss(te, [], fit(tr, [])))
    report["forecast"] = {"stock_dates_train": int(len(tr)), "stock_dates_test": int(len(te)),
                          "formation_dates_train": int(tr.t.nunique()), "formation_dates_test": int(len(test_dates)),
                          "ring_share_pct": {k: 100 * float(df[k].mean()) for k in ("ring", "ring_alternative", "ring_checked")},
                          "plain_mse_test": float(base_loss.mean()),
                          "plain_r2_test": float(1 - loss(te, [], fit(tr, [])).sum() / ((te.y - te.y.mean()) ** 2).sum()),
                          "plain_coefficients": dict(zip(["const"] + plain, map(float, fit(tr, []))))}
    for k, flag in enumerate(("ring", "ring_alternative", "ring_checked")):
        coef = fit(tr, [flag])
        gain = base_loss - per_date(loss(te, [flag], coef))                    # > 0: the flag helps
        draws = evaluate.block_resamples(len(gain), 12, 2000, 0)
        boot = np.array([gain[b].mean() for b in draws])
        tr_dates = np.array(sorted(tr.t.unique()))
        coef_boot = []
        for b in evaluate.block_resamples(len(tr_dates), 12, 500, 1):
            pick = pd.concat([tr[tr.t == d] for d in tr_dates[b]])
            coef_boot.append(fit(pick, [flag])[-1])
        report["forecast"][flag] = {
            "test": "primary" if k == 0 else "secondary (Bonferroni 2)",
            "mse_gain": float(gain.mean()), "gain_pct_of_plain_mse": float(100 * gain.mean() / base_loss.mean()),
            "low": float(np.quantile(boot, 0.025 if k == 0 else 0.0125)), "high": float(np.quantile(boot, 0.975 if k == 0 else 0.9875)),
            "p_one_sided": float(np.mean(boot <= 0)),
            "coefficient": float(coef[-1]), "coefficient_low": float(np.quantile(coef_boot, 0.025)),
            "coefficient_high": float(np.quantile(coef_boot, 0.975)),
            "raw_gap_test": float(te.y[te[flag]].mean() - te.y[~te[flag]].mean()),
            "raw_gap_train": float(tr.y[tr[flag]].mean() - tr.y[~tr[flag]].mean()),
            "ring_vs_other_corr_best_other": [float(df.corr_best_other[df[flag]].mean()), float(df.corr_best_other[~df[flag]].mean())],
            "ring_vs_other_corr_own": [float(df.corr_own[df[flag]].mean()), float(df.corr_own[~df[flag]].mean())]}

    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 4)))
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
