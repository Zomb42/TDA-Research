"""s51. Does the late-volume effect (studies 48-50) interact with the topology: H1 rings, H0 tightness, groups, peaks?

Asked December 11: "test how this processing of volume interacts with H1 or other TDA components".

Data note: the volume is from trades only. The bars are Alpaca's SIP bars (every US exchange plus off-exchange
prints): prices, shares, trade counts and average prices. There is no order-book depth in the data.

L = late concentration: log(share of open-3:50 volume traded 3:00-3:50) minus its median over the previous 20 days.

Method (design fixed before results). Unweighted recommended book (study 41: fast, official open), 2017 - November 9,
2026. One row per held stock-night: y = the night return in the bet's direction with the market taken out (bps),
weight = dollars held. Regressors, each a centred rank among the day's held stocks (-0.5 to 0.5) unless binary:
Lr = rank of L; Z = the topological feature; Lr x Z; sr = rank of the move size (volatilities); sr x Z. Each day's
rows are demeaned (dollar-weighted), so only differences between stocks on the same day count. Least squares
weighted by dollars; 95% intervals by resampling 60-day blocks of days (2,000 draws), Bonferroni-widened for 6 tests.
The coefficient on Lr x Z says how much the volume effect changes with Z: for a yes/no Z, the effect on Z = 1
stocks minus on Z = 0 stocks; for a rank, top minus bottom. Lr's own coefficient is the top-minus-bottom gap in bps
per dollar.

  Tests (Bonferroni 6, all two-sided; no direction is predicted with confidence):
   1. Z = on a yearly H1 ring (study 38; 252-day correlations, known before the day).
   2. Z = on an intraday H1 ring (study 46; last 10 days of 30-minute returns, known at 3:50).
   3. Z = nearest-peer closeness (the H0 merge height: correlation with the closest other stock), rank.
      Idea: against a close twin the remaining move is purer stock-specific pressure, so volume may matter more.
   4. Z = has a TDA group (against stocks TDA leaves without a peer, which only the PCA half trades).
   5. Z = the late move is a peak on the 5-closest map (study 47's 0-dimensional persistence: no linked stock
      moved further). Both peaks and high L are meant to mark one stock's own pressure: do they overlap or add?
   6. Book: a topological version of the volume measure. Prominence of L on the same 5-closest map (study 47's
      method applied to L: how far a stock's crowded last hour stands above its linked stocks'; non-peaks 0), as
      the weight in both halves, minus the L-weighted book (Sharpe difference).
  Described, no tests: the share of high-L stocks among ring stocks, peaks and no-peer stocks; per-dollar returns in
  the high/low-L x yes/no cells.

    conda run -n tda python equity/studies/s51_volume_and_topology.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, factors, late_day, plots, volume
from s33_day_night import diff_test
from s38_rings import ring_days
from s47_late_move_prominence import neighbours, prominence
from s48_volume_and_reversal import multiplier

STUDY = "s51_volume_and_topology"
BLOCK, DRAWS, TESTS = 60, 2000, 6
NAMES = ["L", "Z", "L x Z", "size", "size x Z"]


def centred(x):
    return late_day.centred_ranks_ties(x)


def solve(A, b):
    return np.linalg.solve(A, b)


def main():
    ctx = late_day.load()
    p, days, dates = ctx.panel, ctx.days, ctx.dates
    out = plots.folder(STUDY)
    vol = volume.load(p)
    L = volume.abnormal(vol["late"] / vol["shares"])
    tonight, _, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)
    R = late_day.recommended(ctx, late_volume=False)
    fast, _ = late_day.official_outcomes(ctx)
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    m_all = fast - ctx.beta * spy_night[:, None]
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    f_all = (ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma

    yearly_ring, _ = ring_days(ctx)
    saved = np.load(plots.RESULTS / "_cache" / f"intraday_rings_{data.LATEST}.npz", allow_pickle=False)
    intraday_ring = saved["on_ring"]
    nearest = np.load(plots.RESULTS / "_cache" / f"nearest_peer_{data.LATEST}.npy")

    peak = np.zeros(L.shape, bool)
    L_prom = np.full(L.shape, np.nan)
    for t in days:
        cols = p.eligible(t)
        ok = np.isfinite(f_all[t, cols])
        cols = cols[ok]
        if len(cols) < 50:
            continue
        geo = factors.geometry(p.returns[t - 252:t, cols], p.market[t - 252:t])
        adj = neighbours(geo.distance)
        f = f_all[t, cols]
        pr = np.where(f > 0, prominence(f, adj), prominence(-f, adj))
        peak[t, cols] = pr > 0
        x = L[t, cols]
        have = np.isfinite(x)
        if have.sum() > 50:                                     # prominence of L on the map, among stocks with L
            sub = np.flatnonzero(have)
            pos = {c: k for k, c in enumerate(sub)}
            sub_adj = [{pos[j] for j in adj[i] if j in pos} for i in sub]
            L_prom[t, cols[sub]] = prominence(x[sub], sub_adj)

    features = {"1 yearly H1 ring": yearly_ring.astype(float), "2 intraday H1 ring": intraday_ring.astype(float),
                "3 nearest-peer closeness (rank)": nearest, "4 has a TDA group": (ctx.group >= 0).astype(float),
                "5 late move is a peak": peak.astype(float)}
    binary = {k: not k.startswith("3") for k in features}
    seen_days = [t for t in days if p.dates[t] < data.FIRST_UNSEEN]
    report = {"tests": {}, "described": {}}
    cells_all = {}
    for name, Zall in features.items():
        A, b, cells = [], [], []
        for t in seen_days:
            h = R[t]
            live = (h != 0) & np.isfinite(m_all[t]) & np.isfinite(L[t]) & np.isfinite(f_all[t]) & np.isfinite(Zall[t])
            if live.sum() < 30:
                continue
            w = np.abs(h[live])
            y = 1e4 * np.sign(h[live]) * m_all[t, live]
            Lr, sr = centred(L[t, live]), centred(np.abs(f_all[t, live]))
            Z = Zall[t, live] if binary[name] else centred(Zall[t, live])
            X = np.column_stack([Lr, Z, Lr * Z, sr, sr * Z])
            X = X - (w[:, None] * X).sum(0) / w.sum()
            yc = y - (w * y).sum() / w.sum()
            A.append(X.T @ (w[:, None] * X))
            b.append(X.T @ (w * yc))
            if binary[name]:
                hi = Lr > 1 / 6
                lo = Lr < -1 / 6
                z = Zall[t, live] > 0
                cell = {}
                for zl, zm in (("yes", z), ("no", ~z)):
                    for ll, lm in (("high L", hi), ("low L", lo)):
                        mask = zm & lm
                        cell[f"{zl}, {ll}"] = (w[mask] * y[mask]).sum() / w[mask].sum() if w[mask].sum() > 0 else np.nan
                    cell[f"{zl}, share of dollars"] = w[zm].sum() / w.sum()
                    cell[f"{zl}, share high L"] = float(hi[zm].mean()) if zm.any() else np.nan
                cells.append(cell)
        A, b = np.array(A), np.array(b)
        beta = solve(A.sum(0), b.sum(0))
        rows = evaluate.block_resamples(len(A), BLOCK, DRAWS, 0)
        boot = np.array([solve(A[r].sum(0), b[r].sum(0)) for r in rows])
        tail = 0.05 / TESTS / 2
        res = {}
        for k, nm in enumerate(NAMES):
            res[nm] = {"coef_bps": float(beta[k]), "low": float(np.quantile(boot[:, k], 0.025)), "high": float(np.quantile(boot[:, k], 0.975))}
        res["L x Z"].update(bonf_low=float(np.quantile(boot[:, 2], tail)), bonf_high=float(np.quantile(boot[:, 2], 1 - tail)))
        if binary[name]:
            eff1 = boot[:, 0] + boot[:, 2]
            res["L effect where Z = 1"] = {"coef_bps": float(beta[0] + beta[2]), "low": float(np.quantile(eff1, 0.025)), "high": float(np.quantile(eff1, 0.975))}
            cdf = pd.DataFrame(cells)
            report["described"][name] = {k: float(cdf[k].mean()) for k in cdf.columns}
        report["tests"][name] = res
        report["tests"][name]["days"] = int(len(A))

    # reference: L alone, same method
    A, b = [], []
    for t in seen_days:
        h = R[t]
        live = (h != 0) & np.isfinite(m_all[t]) & np.isfinite(L[t]) & np.isfinite(f_all[t])
        if live.sum() < 30:
            continue
        w = np.abs(h[live])
        y = 1e4 * np.sign(h[live]) * m_all[t, live]
        X = np.column_stack([centred(L[t, live]), centred(np.abs(f_all[t, live]))])
        X = X - (w[:, None] * X).sum(0) / w.sum()
        A.append(X.T @ (w[:, None] * X))
        b.append(X.T @ (w * (y - (w * y).sum() / w.sum())))
    A, b = np.array(A), np.array(b)
    boot = np.array([solve(A[r].sum(0), b[r].sum(0)) for r in evaluate.block_resamples(len(A), BLOCK, DRAWS, 0)])
    beta = solve(A.sum(0), b.sum(0))
    report["reference_L_alone_bps"] = {"coef_bps": float(beta[0]), "low": float(np.quantile(boot[:, 0], 0.025)), "high": float(np.quantile(boot[:, 0], 0.975))}

    # 6. book: prominence of L as the weight, against L itself
    seen = np.asarray(dates < data.FIRST_UNSEEN)
    daily = lambda h: pd.Series(np.nansum(h[days] * fast[days], axis=1), index=dates)
    mL, mP = multiplier(ctx, L), multiplier(ctx, L_prom)
    WL = late_day.blend(late_day.holdings(ctx, "TDA", exclude=tonight, weight=near * mL), late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=mL))
    WP = late_day.blend(late_day.holdings(ctx, "TDA", exclude=tonight, weight=near * mP), late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=mP))
    rR, rL, rP = daily(R)[seen].to_numpy(), daily(WL)[seen].to_numpy(), daily(WP)[seen].to_numpy()
    report["tests"]["6 prominence of L as the weight, minus L"] = {**diff_test(rP, rL, TESTS), "book": evaluate.sharpe(rR),
                                                                   "L weighted": evaluate.sharpe(rL), "prominence of L weighted": evaluate.sharpe(rP)}
    report["described"]["L peaks share of stocks pct"] = 100 * float(np.nanmean([(L_prom[t][np.isfinite(L_prom[t])] > 0).mean() for t in days if np.isfinite(L_prom[t]).any()]))

    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 3)))
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()


def post_hoc():
    """Added after seeing the results (not a test): the yearly-ring interaction (test 1, the largest) by period and
    by year, the same split for the intraday rings, and the yearly-ring result with the market taken out or not."""
    ctx = late_day.load()
    p, days = ctx.panel, ctx.days
    vol = volume.load(p)
    L = volume.abnormal(vol["late"] / vol["shares"])
    R = late_day.recommended(ctx, late_volume=False)
    fast, _ = late_day.official_outcomes(ctx)
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    m_all = fast - ctx.beta * spy_night[:, None]
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    f_all = (ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma
    yearly, _ = ring_days(ctx)
    intraday = np.load(plots.RESULTS / "_cache" / f"intraday_rings_{data.LATEST}.npz", allow_pickle=False)["on_ring"]
    out = {}
    for ring_name, ring in (("yearly H1 ring", yearly), ("intraday H1 ring", intraday)):
        A, b, when = [], [], []
        for t in days:
            if p.dates[t] >= data.FIRST_UNSEEN:
                continue
            h = R[t]
            live = (h != 0) & np.isfinite(m_all[t]) & np.isfinite(L[t]) & np.isfinite(f_all[t])
            if live.sum() < 30:
                continue
            w = np.abs(h[live])
            y = 1e4 * np.sign(h[live]) * m_all[t, live]
            Lr, sr, Z = centred(L[t, live]), centred(np.abs(f_all[t, live])), ring[t, live].astype(float)
            X = np.column_stack([Lr, Z, Lr * Z, sr, sr * Z])
            X = X - (w[:, None] * X).sum(0) / w.sum()
            A.append(X.T @ (w[:, None] * X))
            b.append(X.T @ (w * (y - (w * y).sum() / w.sum())))
            when.append(p.dates[t])
        A, b, when = np.array(A), np.array(b), pd.DatetimeIndex(when)
        res = {}
        for label, mask in (("before 2024", when < data.SPLIT), ("2024 on", when >= data.SPLIT)):
            beta = solve(A[mask].sum(0), b[mask].sum(0))
            res[label] = {"interaction": float(beta[2]), "L effect off rings": float(beta[0]), "L effect on rings": float(beta[0] + beta[2])}
        yearly_int = {}
        for y in sorted(set(when.year)):
            mask = when.year == y
            try:
                yearly_int[int(y)] = float(solve(A[mask].sum(0), b[mask].sum(0))[2])
            except np.linalg.LinAlgError:
                yearly_int[int(y)] = float("nan")
        res["interaction_by_year"] = yearly_int
        res["years_positive"] = int(sum(v > 0 for v in yearly_int.values()))
        out[ring_name] = res
    # the obvious book version (after the fact, not adopted): on yearly ring stocks the volume multiplier runs 0-2
    # instead of 0.5-1.5; everywhere else as before. Against the book with the plain weight.
    seen = np.asarray(ctx.dates < data.FIRST_UNSEEN)
    tonight, _, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)
    m = late_day.late_volume_weight(ctx)
    m_ring = np.where(yearly, 1 + 2 * (m - 1), m)
    daily = lambda h: pd.Series(np.nansum(h[days] * fast[days], axis=1), index=ctx.dates)[seen].to_numpy()
    W = late_day.recommended(ctx)
    WR = late_day.blend(late_day.holdings(ctx, "TDA", exclude=tonight, weight=near * m_ring),
                        late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=m_ring))
    out["book: stronger weight on yearly ring stocks, minus the weighted book"] = {
        **diff_test(daily(WR), daily(W), 1), "weighted book": evaluate.sharpe(daily(W)), "ring-boosted": evaluate.sharpe(daily(WR))}
    print(json.dumps(out, indent=1, default=lambda v: round(float(v), 2)))
    (plots.RESULTS / STUDY / "post_hoc.json").write_text(json.dumps(out, indent=2, default=float))
