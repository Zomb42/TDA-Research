"""s50. The late-volume weight (studies 48-49): % a year, how it sits with the price-move rank, and does TDA interact?

Asked December 11. Descriptive; all of it follows the after-the-fact weight of study 48, so nothing here is a clean
test. Fast timing, official open, 2017 - November 9, 2026, unless stated.

  1. % a year at 10x (study 26's `describe`: compounded), fast and worked, before costs; after the effective
     spread (simple, as in study 41's cost table); day + night (study 45's combination).
  2. The price-move rank and L: rank correlations (signed rank, its size, move size in volatilities, the nearest-
     peer weight); the tilt itself (weighted book minus book) as a stream: mean, risk, correlation with the book.
  3. TDA and the effect:
     (a) per-dollar gap (study 48: top minus bottom third of L, inside fifths of move size, market taken out)
         inside the TDA half's positions and inside the PCA half's;
     (b) on grouped stocks only, L split into its group's average and the stock's distance from it, with TDA groups,
         sectors (plain) and each stock's 5 closest stocks (plain, study 47's map); per-dollar gap of each part;
     (c) is a crowded last hour shared within groups? Share of the day's spread of L explained by TDA groups and by
         sectors, minus the same with members shuffled across the same group sizes (chance level); the late move
         itself for reference;
     (d) TDA half weighted by the stock's distance from its group's L instead of L itself.

    conda run -n tda python equity/studies/s50_late_volume_and_tda.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, factors, late_day, plots, volume
from s26_recommended import describe
from s33_day_night import diff_test
from s47_late_move_prominence import neighbours
from s48_volume_and_reversal import interval, matched_gap, multiplier

STUDY = "s50_late_volume_and_tda"
VOL_WINDOW, SHUFFLES = 126, 20


def explained(x, labels):
    """Share of the spread of x explained by the group averages (1 - within-group / total sum of squares)."""
    s = pd.Series(x)
    within = ((s - s.groupby(labels).transform("mean")) ** 2).sum()
    total = ((s - s.mean()) ** 2).sum()
    return 1 - within / total if total > 0 else np.nan


def main():
    ctx = late_day.load()
    p, days, dates = ctx.panel, ctx.days, ctx.dates
    out = plots.folder(STUDY)
    seen, unseen = np.asarray(dates < data.FIRST_UNSEEN), np.asarray(dates >= data.FIRST_UNSEEN)
    vol = volume.load(p)
    L = volume.abnormal(vol["late"] / vol["shares"])
    mL = multiplier(ctx, L)
    tonight, _, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)
    tda0 = late_day.holdings(ctx, "TDA", exclude=tonight, weight=near)
    pca0 = late_day.holdings(ctx, "PCA", 15, exclude=tonight)
    tdaL = late_day.holdings(ctx, "TDA", exclude=tonight, weight=near * mL)
    pcaL = late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=mL)
    R, W = late_day.blend(tda0, pca0), late_day.blend(tdaL, pcaL)
    fast, nxt = late_day.official_outcomes(ctx)
    daily = lambda h, o=fast: pd.Series(np.nansum(h[days] * o[days], axis=1), index=dates)
    report = {}

    # ---- 1. % a year at 10x ----
    from s41_headline import vwap_350_400
    from s35_day_night_costs import SEC_BPS, spread_tables, per_day
    v350 = vwap_350_400(ctx)
    worked = (p.close_raw / v350) * (1 + nxt) - 1
    entry_w = np.where(np.isfinite(v350), v350, ctx.intraday["price_10"])
    keep = ("sharpe", "low", "high", "before_2024", "from_2024", "bps_per_day", "pct_per_year_10x", "vol_pct_10x",
            "max_drawdown_pct_10x", "worst_day_pct_10x", "breakeven_cents", "yearly_pct_10x", "unseen_bps_per_day")
    report["1_pct_a_year"] = {}
    for timing, o, entry in (("fast", fast, ctx.intraday["price_10"]), ("worked", worked, entry_w)):
        for name, H in (("recommended", R), ("weighted", W)):
            _, d = describe(ctx, H, o, entry, seen, unseen)
            report["1_pct_a_year"][f"{timing}, {name}"] = {k: d[k] for k in keep}
    _, tables = spread_tables(p)
    half = per_day(tables, p, p.dates, ("close-10", "effective_half"))[days]
    for name, H in (("recommended", R), ("weighted", W)):
        net = (daily(H, worked) - np.nansum(np.abs(H[days]) * half, axis=1) / 1e4 - SEC_BPS / 1e4)[seen]
        report["1_pct_a_year"][f"worked after the effective spread, {name}"] = {
            "net_sharpe": evaluate.sharpe(net.to_numpy()), "pct_a_year_10x_simple": 100 * 10 * 252 * float(net.mean())}
    s36 = pd.read_csv(plots.RESULTS / "s36_day_night_pieces/daily_returns.csv", index_col=0, parse_dates=True)
    day_arm = s36["day signal whole move (study 35) | TDA + PCA"].reindex(dates).fillna(0)
    risk = lambda r: r.rolling(VOL_WINDOW, min_periods=60).std().shift(1)
    combine = lambda n, d: n + (risk(n) / risk(d)).fillna(1.0).clip(0.25, 4) * d
    for name, H in (("recommended", R), ("weighted", W)):
        c = combine(daily(H), day_arm)[seen]
        perf = evaluate.performance(10 * c.to_numpy())
        report["1_pct_a_year"][f"day + night, {name} night"] = {"sharpe": evaluate.sharpe(c.to_numpy()), "pct_per_year_10x": perf["cagr_pct"],
                                                                "vol_pct_10x": perf["vol_pct"], "max_drawdown_pct_10x": perf["max_drawdown_pct"]}

    # ---- 2. the price-move rank and L ----
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    size = np.abs((ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma)
    rows = []
    for t in days[seen]:
        live = (R[t] != 0) & np.isfinite(L[t])
        if live.sum() < 30:
            continue
        rk = late_day.centred_ranks(ctx.signal[t, live])
        sp = lambda a, b: pd.Series(a).corr(pd.Series(b), method="spearman")
        rows.append({"L vs signed price-move rank": sp(L[t, live], rk), "L vs size of the rank": sp(L[t, live], np.abs(rk)),
                     "L vs move size in volatilities": sp(L[t, live], size[t, live]),
                     "L vs nearest-peer weight (grouped stocks)": sp(L[t, live & (ctx.group[t] >= 0)], near[t, live & (ctx.group[t] >= 0)])})
    report["2_rank_correlations"] = {k: float(v) for k, v in pd.DataFrame(rows).mean().items()}
    rR, rW = daily(R)[seen], daily(W)[seen]
    tilt = rW - rR
    report["2_tilt_as_a_stream"] = {
        "gross_of_tilt": float(np.mean([np.abs(W[t] - R[t]).sum() for t in days[seen]])),
        "bps_per_day": 1e4 * float(tilt.mean()), "risk_bps_per_day": 1e4 * float(tilt.std()),
        "sharpe_of_tilt": evaluate.sharpe(tilt.to_numpy()), "correlation_with_book": float(np.corrcoef(tilt, rR)[0, 1])}

    # ---- 3. TDA and the effect ----
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    m_all = fast - ctx.beta * spy_night[:, None]
    parts = {k: np.full(L.shape, np.nan) for k in ("TDA group average", "distance from TDA group", "sector average",
                                                    "distance from sector", "5 closest average", "distance from 5 closest")}
    share_rows, gaps = [], []
    rng = np.random.default_rng(0)
    for t in days:
        g = ctx.group[t]
        ok = (g >= 0) & np.isfinite(L[t]) & np.isfinite(ctx.sigma[t])
        if ok.sum() < 30:
            continue
        idx = np.flatnonzero(ok)
        x = pd.Series(L[t, idx])
        for lab, key in ((g[idx], "TDA group"), (ctx.sector[idx], "sector")):
            avg = x.groupby(lab).transform("mean").to_numpy()
            parts[f"{key} average"][t, idx] = avg
            parts[f"distance from {key}"][t, idx] = x.to_numpy() - avg
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - 252:t, cols], p.market[t - 252:t])
        adj = neighbours(geo.distance)
        pos = {c: k for k, c in enumerate(cols)}
        for i in idx:
            if i not in pos:
                continue
            nb = [cols[j] for j in adj[pos[i]] if np.isfinite(L[t, cols[j]])]
            if nb:
                parts["5 closest average"][t, i] = np.mean(L[t, nb])
                parts["distance from 5 closest"][t, i] = L[t, i] - np.mean(L[t, nb])
        if p.dates[t] < data.FIRST_UNSEEN:
            f = ((ctx.signal[t] - ctx.beta[t] * spy_signal[t]) / ctx.sigma[t])[idx]
            row = {}
            for name, lab in (("TDA groups", g[idx]), ("sectors", ctx.sector[idx])):
                for what, v in (("L", x.to_numpy()), ("late move", f)):
                    real = explained(v, lab)
                    chance = np.mean([explained(v, rng.permutation(lab)) for _ in range(SHUFFLES)])
                    row[f"{what} | {name} | explained"] = real
                    row[f"{what} | {name} | chance"] = chance
            share_rows.append(row)
            h, m = R[t], m_all[t]
            live = (h != 0) & np.isfinite(m) & np.isfinite(size[t]) & (g >= 0)
            row = {"date": p.dates[t]}
            row["TDA half positions"] = matched_gap(tda0[t], m, L[t], size[t], (tda0[t] != 0) & np.isfinite(m) & np.isfinite(size[t]))[0]
            row["PCA half positions"] = matched_gap(pca0[t], m, L[t], size[t], (pca0[t] != 0) & np.isfinite(m) & np.isfinite(size[t]))[0]
            row["grouped stocks, L itself"] = matched_gap(h, m, L[t], size[t], live)[0]
            for k, v in parts.items():
                row[f"grouped stocks, {k}"] = matched_gap(h, m, v[t], size[t], live & np.isfinite(v[t]))[0]
            gaps.append(row)
    gp = pd.DataFrame(gaps).set_index("date")
    report["3a_3b_per_dollar_gap_bps"] = {k: interval(gp[k]) for k in gp.columns}
    sh = pd.DataFrame(share_rows).mean()
    report["3c_shared_within_groups"] = {
        f"{what} | {name}": {"explained_pct": 100 * float(sh[f"{what} | {name} | explained"]),
                             "chance_pct": 100 * float(sh[f"{what} | {name} | chance"]),
                             "above_chance_pct": 100 * float(sh[f"{what} | {name} | explained"] - sh[f"{what} | {name} | chance"])}
        for what in ("L", "late move") for name in ("TDA groups", "sectors")}
    mD = multiplier(ctx, parts["distance from TDA group"])
    tdaD = late_day.holdings(ctx, "TDA", exclude=tonight, weight=near * mD)
    a, b, c = daily(tdaD)[seen].to_numpy(), daily(tdaL)[seen].to_numpy(), daily(tda0)[seen].to_numpy()
    report["3d_TDA_half"] = {"unweighted": evaluate.sharpe(c), "weighted by L": evaluate.sharpe(b),
                             "weighted by distance from group's L": evaluate.sharpe(a),
                             "distance minus L": diff_test(a, b, 1), "distance minus unweighted": diff_test(a, c, 1)}

    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 4)))
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
