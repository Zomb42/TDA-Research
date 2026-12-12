"""s49. What the late-volume weight (study 48) actually does to the book.

Asked December 11 after study 48: check its effect on the day and night books, on the TDA and PCA halves, whether
capital stays constant, and what it changes. Descriptive (no new test of the weight itself; study 48 found it after
the fact). One exploratory idea is added and labelled: a morning version of the weight for the day arm.

The weight. L = log(share of the stock's open-3:50 volume traded 3:00-3:50) minus its median over the previous
20 days. Each day, held-eligible stocks get a multiplier m = 1 + centred rank of L, from 0.5 (lowest L) to 1.5
(highest); stocks without L get 1. In late_day.holdings the 1/variance weights become m/variance (times the
nearest-peer weight in the TDA half), and portfolio.neutral_book then (1) fits the day's signal with the hedge
columns by least squares using those weights, (2) holds minus weight x the unexplained part, (3) rescales so the
absolute positions add to 1. The halves are blended 50/50 and rescaled to $1 gross again.

Parts (recommended book = study 41's, fast timing, official open, 2017 - November 9, 2026 unless stated):
  1. Capital and neutrality, both books, every day: gross, net dollars, SPY-beta exposure; group sums (TDA half) and
     component exposures (PCA half).
  2. How much changes: share of the $1 moved, position similarity, positions that change side, effective number of
     positions, dollars by third of L.
  3. Return: mean, day-to-day risk, Sharpe; the change in mean with a block-bootstrap interval; by third of L,
     dollars x per-dollar return.
  4. Where in the night: 3:50 -> 4:00 close, close -> 4:30 pm (last after-hours trade), 4:30 pm -> official open.
  5. TDA half and PCA half, each with and without the weight; TDA + PCA minus PCA only, with and without.
  6. Day + night (study 45's combination: the day arm scaled to the night book's trailing 126-day risk).
  7. Exploratory: the day arm (signal at 10:00) weighted by abnormal 9:30-10:00 volume, the only volume known then.
  8. Which stocks: how long a stock stays high-L, how L relates to volatility, size, price, move size and direction.
  9. Trading: dollars traded are the same; participation in 3:00-3:50 dollar volume at $100M gross; the effective
     spread paid at the worked timing (study 41's method).

    conda run -n tda python equity/studies/s49_late_volume_weight.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, extended, factors, late_day, plots, signals, volume
from s33_day_night import diff_test
from s48_volume_and_reversal import multiplier

STUDY = "s49_late_volume_weight"
BLOCK, DRAWS, VOL_WINDOW, GROSS = 60, 2000, 126, 100e6


def ci(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    m, lo, hi = evaluate.mean_ci(x, BLOCK, DRAWS)
    return {"mean": m, "low": lo, "high": hi}


def book_stats(r):
    x = r.to_numpy()
    return {"sharpe": evaluate.sharpe(x), "bps_per_day": 1e4 * x.mean(), "risk_bps_per_day": 1e4 * x.std(ddof=1),
            "losing_days_pct": 100 * float((x < 0).mean())}


def main():
    ctx = late_day.load()
    p, days, dates = ctx.panel, ctx.days, ctx.dates
    out = plots.folder(STUDY)
    seen = np.asarray(dates < data.FIRST_UNSEEN)
    early = np.asarray(dates < data.SPLIT)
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

    # ---- 1. capital and neutrality ----
    def check(H, hedge):
        rows = []
        for t in days:
            h = H[t]
            if not np.any(h):
                continue
            row = {"gross": np.abs(h).sum(), "net_dollars": abs(h.sum()), "beta_exposure": abs(np.nansum(h * np.nan_to_num(ctx.beta[t])))}
            live = h != 0
            if hedge == "TDA":
                g = ctx.group[t, live]
                row["largest_group_net"] = float(np.max(np.abs(pd.Series(h[live]).groupby(g).sum())))
            elif hedge == "PCA":
                row["largest_component_exposure"] = float(np.max(np.abs(ctx.loadings[t, live, :15].astype(float).T @ h[live])))
            rows.append(row)
        df = pd.DataFrame(rows)
        return {"gross_min": df.gross.min(), "gross_max": df.gross.max(),
                **{f"{k}_max": float(df[k].max()) for k in df.columns if k != "gross"}}
    report["1_capital_and_neutrality"] = {
        "recommended book": check(R, None), "weighted book": check(W, None),
        "TDA half, weighted": check(tdaL, "TDA"), "PCA half, weighted": check(pcaL, "PCA")}

    # ---- 2. how much changes ----
    rows = []
    for t in days:
        r, w = R[t], W[t]
        if not np.any(r) or p.dates[t] >= data.FIRST_UNSEEN:
            continue
        live = (r != 0) | (w != 0)
        x = L[t]
        ok = live & np.isfinite(x)
        third = np.digitize(x, np.quantile(x[ok], [1 / 3, 2 / 3])) if ok.sum() >= 30 else None
        row = {"moved_share": 0.5 * np.abs(w - r).sum(), "cosine": float(r @ w / np.sqrt((r @ r) * (w @ w))),
               "side_changes_pct": 100 * float(np.mean(np.sign(r[live]) != np.sign(w[live]))),
               "effective_positions_rec": 1 / np.sum(r ** 2), "effective_positions_wtd": 1 / np.sum(w ** 2),
               "positions": int(live.sum()), "no_L_pct": 100 * float(np.mean(~np.isfinite(x[live]))),
               "multiplier_tda_min": float(np.min((near * mL)[t][tdaL[t] != 0])) if np.any(tdaL[t]) else np.nan,
               "multiplier_tda_max": float(np.max((near * mL)[t][tdaL[t] != 0])) if np.any(tdaL[t]) else np.nan}
        if third is not None:
            for k, lab in enumerate(("low", "middle", "high")):
                mask = ok & (third == k)
                row[f"rec_dollars_{lab}"] = np.abs(r[mask]).sum()
                row[f"wtd_dollars_{lab}"] = np.abs(w[mask]).sum()
                row[f"rec_pnl_{lab}"] = np.nansum(r[mask] * fast[t, mask])
                row[f"wtd_pnl_{lab}"] = np.nansum(w[mask] * fast[t, mask])
        rows.append(row)
    ch = pd.DataFrame(rows)
    report["2_how_much_changes"] = {k: float(ch[k].mean()) for k in ch.columns if not k.startswith(("rec_", "wtd_"))}
    report["2_how_much_changes"]["multiplier_tda_range"] = [float(ch.multiplier_tda_min.min()), float(ch.multiplier_tda_max.max())]

    # ---- 3. return ----
    rR, rW = daily(R), daily(W)
    report["3_return"] = {"recommended": book_stats(rR[seen]), "weighted": book_stats(rW[seen]),
                          "daily_return_correlation": float(np.corrcoef(rR[seen], rW[seen])[0, 1]),
                          "change_in_mean_bps": {k: 1e4 * v for k, v in ci((rW - rR)[seen]).items()},
                          "sharpe_change": diff_test(rW[seen].to_numpy(), rR[seen].to_numpy(), 1)}
    report["3_return"]["by_third_of_L"] = {
        lab: {"dollars_rec": float(ch[f"rec_dollars_{lab}"].mean()), "dollars_wtd": float(ch[f"wtd_dollars_{lab}"].mean()),
              "bps_per_day_rec": 1e4 * float(ch[f"rec_pnl_{lab}"].mean()), "bps_per_day_wtd": 1e4 * float(ch[f"wtd_pnl_{lab}"].mean()),
              "per_dollar_bps": 1e4 * float(ch[f"rec_pnl_{lab}"].sum() / ch[f"rec_dollars_{lab}"].sum())}
        for lab in ("low", "middle", "high")}

    # ---- 4. where in the night ----
    ext = extended.load(p)
    entry, close = ctx.intraday["price_10"], p.close_raw
    after = np.where(np.isfinite(ext["ah_30"]), ext["ah_30"], close)
    final = close * (1 + nxt)
    pieces = {"3:50 -> 4:00 close": (close - entry) / entry, "close -> 4:30 pm": (after - close) / entry,
              "4:30 pm -> official open": (final - after) / entry}
    report["4_where_in_the_night"] = {"pieces_add_up_max_error": float(np.nanmax(np.abs(sum(pieces.values()) - fast)))}
    for name, o in pieces.items():
        a, b = daily(R, o)[seen], daily(W, o)[seen]
        report["4_where_in_the_night"][name] = {"recommended_bps": 1e4 * float(a.mean()), "weighted_bps": 1e4 * float(b.mean()),
                                                 "change_bps": {k: 1e4 * v for k, v in ci((b - a).to_numpy()).items()},
                                                 "change_before_2024": 1e4 * float((b - a)[early[seen]].mean()),
                                                 "change_from_2024": 1e4 * float((b - a)[~early[seen]].mean())}

    # ---- 5. TDA and PCA halves ----
    halves = {"TDA half": (daily(tda0), daily(tdaL)), "PCA half": (daily(pca0), daily(pcaL))}
    report["5_halves"] = {k: {"unweighted": book_stats(a[seen]), "weighted": book_stats(b[seen]),
                              "sharpe_change": diff_test(b[seen].to_numpy(), a[seen].to_numpy(), 1)} for k, (a, b) in halves.items()}
    report["5_halves"]["TDA + PCA minus PCA only, unweighted"] = diff_test(rR[seen].to_numpy(), halves["PCA half"][0][seen].to_numpy(), 1)
    report["5_halves"]["TDA + PCA minus PCA only, both weighted"] = diff_test(rW[seen].to_numpy(), halves["PCA half"][1][seen].to_numpy(), 1)
    report["5_halves"]["correlation_of_halves"] = {"unweighted": float(np.corrcoef(halves["TDA half"][0][seen], halves["PCA half"][0][seen])[0, 1]),
                                                   "weighted": float(np.corrcoef(halves["TDA half"][1][seen], halves["PCA half"][1][seen])[0, 1])}

    # ---- 6. day + night ----
    s36 = pd.read_csv(plots.RESULTS / "s36_day_night_pieces/daily_returns.csv", index_col=0, parse_dates=True)
    day_both = s36["day signal whole move (study 35) | TDA + PCA"].reindex(dates).fillna(0)
    day_pca = s36["day signal whole move (study 35) | PCA only"].reindex(dates).fillna(0)
    risk = lambda r: r.rolling(VOL_WINDOW, min_periods=60).std().shift(1)
    combine = lambda n, d: n + (risk(n) / risk(d)).fillna(1.0).clip(0.25, 4) * d
    combos = {"night + day (study 45)": combine(rR, day_both), "weighted night + day": combine(rW, day_both),
              "night + day, PCA only": combine(halves["PCA half"][0], day_pca),
              "weighted night + day, PCA only": combine(halves["PCA half"][1], day_pca)}
    report["6_day_plus_night"] = {k: book_stats(v[seen]) for k, v in combos.items()}
    report["6_day_plus_night"]["day arm alone"] = book_stats(day_both[seen])
    report["6_day_plus_night"]["weighted minus unweighted night, in the combination"] = diff_test(
        combos["weighted night + day"][seen].to_numpy(), combos["night + day (study 45)"][seen].to_numpy(), 1)
    report["6_day_plus_night"]["TDA + PCA minus PCA only, weighted night"] = diff_test(
        combos["weighted night + day"][seen].to_numpy(), combos["weighted night + day, PCA only"][seen].to_numpy(), 1)
    report["6_day_plus_night"]["correlation_day_arm_vs_night"] = {"unweighted": float(np.corrcoef(day_both[seen], rR[seen])[0, 1]),
                                                                 "weighted": float(np.corrcoef(day_both[seen], rW[seen])[0, 1])}

    # ---- 7. exploratory: a morning weight for the day arm ----
    from s34_day_arm_checks import morning_bars
    m = morning_bars(ctx)
    lag = lambda a: np.vstack([np.full((1, a.shape[1]), np.nan), a[:-1]])
    last_night = lag((tonight | data.corporate_actions(p)).astype(float)) > 0
    f = p.close_adj / p.close_raw
    o_day = ctx.intraday["price_10"] / m["v1000"] - 1
    c_day = dataclasses.replace(ctx, outcome=o_day)
    sig_day = np.log(m["p1000"] * f / lag(p.close_adj))
    A_open = volume.abnormal(volume.opening(p))
    mO = multiplier(ctx, A_open)

    def day_book(weight):
        pca = late_day.holdings(c_day, "PCA", 15, exclude=last_night, signal=sig_day, form="rank_ties", weight=weight)
        tda = late_day.holdings(c_day, "TDA", exclude=last_night, signal=sig_day, form="rank_ties", weight=near * weight)
        return late_day.blend(tda, pca)
    d0 = daily(day_book(np.ones(ctx.outcome.shape)), o_day)
    dO = daily(day_book(mO), o_day)
    report["7_exploratory_day_arm_opening_volume"] = {
        "day arm rebuilt here": book_stats(d0[seen]), "check_against_study_36_corr": float(np.corrcoef(d0[seen], day_both[seen])[0, 1]),
        "weighted by abnormal 9:30-10:00 volume": book_stats(dO[seen]),
        "sharpe_change": diff_test(dO[seen].to_numpy(), d0[seen].to_numpy(), 1)}

    # ---- 8. which stocks ----
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    size = np.abs((ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma)
    dollars20 = pd.DataFrame(vol["dollars"]).rolling(20, min_periods=15).mean().shift(1).to_numpy()
    rank_rows, top_count, held_count = [], np.zeros(len(p.symbols)), np.zeros(len(p.symbols))
    prev = None
    for t in days:
        if p.dates[t] >= data.FIRST_UNSEEN:
            continue
        live = (R[t] != 0) & np.isfinite(L[t])
        if live.sum() < 30:
            continue
        rk = pd.Series(L[t][live]).rank(pct=True).to_numpy()
        held_count[live] += 1
        top_count[np.flatnonzero(live)[rk > 2 / 3]] += 1
        sp = lambda x: pd.Series(L[t][live]).corr(pd.Series(x[live]), method="spearman")
        cur = pd.Series(rk, index=np.flatnonzero(live))
        rank_rows.append({"vs_volatility": sp(ctx.sigma[t]), "vs_dollars_traded": sp(dollars20[t]), "vs_price": sp(entry[t]),
                          "vs_move_size": sp(size[t]), "vs_signal_signed": sp(ctx.signal[t]),
                          "vs_yesterday": cur.corr(prev.reindex(cur.index), method="spearman") if prev is not None else np.nan})
        prev = cur
    rr = pd.DataFrame(rank_rows)
    share_top = top_count[held_count > 250] / held_count[held_count > 250]
    report["8_which_stocks"] = {**{f"rank_corr_L_{k}": float(rr[k].mean()) for k in rr.columns},
                                "share_of_days_in_top_third_by_stock": {"p5": float(np.quantile(share_top, 0.05)), "median": float(np.median(share_top)),
                                                                        "p95": float(np.quantile(share_top, 0.95))}}

    # ---- 9. trading ----
    late_dollars = vol["late"] * entry
    part = lambda H: np.array([np.nansum(np.abs(H[t]) * GROSS / late_dollars[t] * np.abs(H[t])) / np.abs(H[t]).sum()
                               for t in days[seen] if np.any(H[t])])
    from s41_headline import vwap_350_400
    from s35_day_night_costs import spread_tables, per_day
    worked = (p.close_raw / vwap_350_400(ctx)) * (1 + nxt) - 1
    _, tables = spread_tables(p)
    half = per_day(tables, p, p.dates, ("close-10", "effective_half"))[days]
    paid = lambda H: pd.Series(np.nansum(np.abs(H[days]) * half, axis=1), index=dates)[seen]
    report["9_trading"] = {
        "dollars_traded": "the same: $1 in at 3:50 and $1 out at the open, every day, for both books",
        "participation_in_3pm_to_350_dollar_volume_at_100M_pct": {"recommended": 100 * float(np.mean(part(R))), "weighted": 100 * float(np.mean(part(W)))},
        "effective_half_spread_paid_bps_per_day": {"recommended": float(paid(R).mean()), "weighted": float(paid(W).mean())},
        "worked_gross_bps_per_day": {"recommended": 1e4 * float(daily(R, worked)[seen].mean()), "weighted": 1e4 * float(daily(W, worked)[seen].mean())}}

    pd.DataFrame({"recommended": rR, "weighted": rW, **{f"{k}": v for k, v in combos.items()},
                  "day arm": day_both, "day arm, opening-volume weight": dO}).to_csv(out / "daily_returns.csv")
    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 4)))
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
