"""s56. The book's other claims on the 303 new stocks: the late-volume weight, the yearly-ring lead, and TDA's gain.

The design was fixed on December 12, 2026, after study 55 and before any of these numbers was computed on the new
stocks: results/s56_new_stocks_book_claims/DESIGN.md (hash and time in DESIGN.sha256; later changes listed in it).

  Primary (Bonferroni 4; a claim replicates if its 4-test interval lies above zero):
    P1 study 48's late-concentration gap (heaviest third minus lightest, inside move-size fifths), bps per dollar;
    P2 study 51's late concentration x yearly-ring interaction;
    P3 Sharpe, weighted TDA + PCA minus weighted PCA only, fast night (study 49);
    P4 Sharpe, weighted fast night + day arm, TDA + PCA minus PCA only (studies 45, 49).
  Secondary S1-S8 as listed in the design.

Every function that defines a measure is imported from the study that first used it, so the definitions are the same.

    python equity/studies/s56_new_stocks_book_claims.py                        # the 200: must reproduce the studies
    TDAEQ_UNIVERSE=rest python equity/studies/s56_new_stocks_book_claims.py    # the new stocks, once

Writes report_200.json or report_rest.json. group_shapes() (added after the results, description) writes
group_shapes_200.json or group_shapes_rest.json.
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots, volume
from s28_plain_blend import nearest_weight, plain_groups
from s33_day_night import diff_test
from s34_day_arm_checks import morning_bars
from s38_rings import ring_days
from s41_headline import vwap_350_400
from s48_volume_and_reversal import matched_gap, multiplier
from s53_ring_volume_lead import Panel, base_matrices, plain_measures, ring_strength

STUDY = "s56_new_stocks_book_claims"
BLOCK, DRAWS, VOL_WINDOW, TESTS = 60, 2000, 126, 4
ALPHA = 0.05 / TESTS


def summary(value, boot):
    """Value with its 95% interval and its interval corrected for TESTS tests, from bootstrap draws."""
    lo, hi = np.quantile(boot, [0.025, 0.975])
    blo, bhi = np.quantile(boot, [ALPHA / 2, 1 - ALPHA / 2])
    return {"value": float(value), "low": float(lo), "high": float(hi), "bonf_low": float(blo), "bonf_high": float(bhi)}


def mean_of_days(values):
    """Mean over days (bps) with 60-day block draws, as study 48's interval()."""
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    boot = v[evaluate.block_resamples(len(v), BLOCK, DRAWS, 0)].mean(axis=1)
    return summary(1e4 * v.mean(), 1e4 * boot)


def coefficients(panel, features):
    """Study 53's regression (binary features), all coefficients with block-bootstrap draws."""
    A, b = base_matrices(panel, features)
    beta = np.linalg.solve(A.sum(0), b.sum(0))
    boot = np.array([np.linalg.solve(A[s].sum(0), b[s].sum(0)) for s in evaluate.block_resamples(len(A), BLOCK, DRAWS, 0)])
    return beta, boot


def stats(r, seen, early):
    x = r[seen].to_numpy()
    sh, lo, hi = evaluate.sharpe_ci(x)
    return {"sharpe": sh, "low": lo, "high": hi, "bps_per_day": 1e4 * float(x.mean()),
            "before_2024": evaluate.sharpe(r[seen & early].to_numpy()), "from_2024": evaluate.sharpe(r[seen & ~early].to_numpy())}


def main():
    np.seterr(invalid="ignore", divide="ignore")
    universe = data.UNIVERSE or "200"
    ctx = late_day.load()
    p, days, dates = ctx.panel, ctx.days, ctx.dates
    seen, early = np.asarray(dates < data.FIRST_UNSEEN), np.asarray(dates < data.SPLIT)
    report = {"universe": universe, "latest": data.LATEST, "stocks": int(p.returns.shape[1])}

    # the pieces, as in studies 48, 49 and 53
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
    worked = (p.close_raw / vwap_350_400(ctx)) * (1 + nxt) - 1
    daily = lambda h, o=fast: pd.Series(np.nansum(h[days] * o[days], axis=1), index=dates)
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    m_all = fast - ctx.beta * spy_night[:, None]
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    size = np.abs((ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma)

    # the day arm, as in studies 36 and 49
    m = morning_bars(ctx)
    lag = lambda a: np.vstack([np.full((1, a.shape[1]), np.nan), a[:-1]])
    last_night = lag((tonight | data.corporate_actions(p)).astype(float)) > 0
    f = p.close_adj / p.close_raw
    o_day = ctx.intraday["price_10"] / m["v1000"] - 1
    c_day = dataclasses.replace(ctx, outcome=o_day)
    sig_day = np.log(m["p1000"] * f / lag(p.close_adj))
    day_h = lambda c, kind, **kw: late_day.holdings(c, kind, exclude=last_night, signal=sig_day, form="rank_ties", **kw)
    day_pca_h = day_h(c_day, "PCA", k=15)
    day_both = daily(late_day.blend(day_h(c_day, "TDA", weight=near), day_pca_h), o_day)
    day_pca = daily(day_pca_h, o_day)
    risk = lambda r: r.rolling(VOL_WINDOW, min_periods=60).std().shift(1)
    combine = lambda n, d: n + (risk(n) / risk(d)).fillna(1.0).clip(0.25, 4) * d

    rR, rW, rP = daily(R), daily(W), daily(pcaL)
    report["description"] = {
        "stocks_eligible_median": float(np.median([len(p.eligible(t)) for t in days[seen]])),
        "night fast, weighted": stats(rW, seen, early), "night worked, weighted": stats(daily(W, worked), seen, early),
        "day arm, TDA + PCA": stats(day_both, seen, early),
        "night fast weighted + day arm": stats(combine(rW, day_both), seen, early)}

    # ---------------- primary ----------------
    rows = []
    for t in days:
        h, mm = R[t], m_all[t]
        live = (h != 0) & np.isfinite(mm) & np.isfinite(size[t])
        if live.sum() < 30:
            continue
        gap, levels = matched_gap(h, mm, L[t], size[t], live)
        rows.append({"date": p.dates[t], "gap_L": gap, **{f"L_third_{k}": levels[k] for k in range(3)}})
    d = pd.DataFrame(rows).set_index("date")
    s = d[d.index < data.FIRST_UNSEEN]
    P1 = mean_of_days(s.gap_L)
    P1.update(before_2024=1e4 * float(s.gap_L[s.index < data.SPLIT].mean()), from_2024=1e4 * float(s.gap_L[s.index >= data.SPLIT].mean()))

    ring, rings = ring_days(ctx)
    ringf = ring.astype(float)
    base = Panel(ctx, R, m_all, L, size)
    beta, boot = coefficients(base, [("ring", ringf, True)])
    P2 = summary(beta[3], boot[:, 3])
    P2["L alone"] = summary(beta[0], boot[:, 0])

    P3 = diff_test(rW[seen].to_numpy(), rP[seen].to_numpy(), TESTS)
    night_day, night_day_pca = combine(rW, day_both), combine(rP, day_pca)
    P4 = diff_test(night_day[seen].to_numpy(), night_day_pca[seen].to_numpy(), TESTS)
    primary = {"P1_late_concentration_gap_bps_per_dollar": P1, "P2_late_concentration_x_yearly_ring_bps": P2,
               "P3_night_TDA_PCA_minus_PCA_only_sharpe": P3, "P4_night_plus_day_TDA_PCA_minus_PCA_only_sharpe": P4}
    for v in primary.values():
        v["replicates"] = bool(v["bonf_low"] > 0)
    report["PRIMARY"] = primary

    # ---------------- secondary ----------------
    sec = {}
    sec["S1_late_volume_weight_in_the_book"] = {
        timing: {"without": stats(daily(R, o), seen, early), "with": stats(daily(W, o), seen, early),
                 "change_in_mean_bps": dict(zip(("mean", "low", "high"), (1e4 * x for x in evaluate.mean_ci((daily(W, o) - daily(R, o))[seen].to_numpy(), BLOCK, DRAWS)))),
                 "sharpe_change": diff_test(daily(W, o)[seen].to_numpy(), daily(R, o)[seen].to_numpy(), 1)}
        for timing, o in (("fast", fast), ("worked", worked))}
    sec["S2_levels_by_late_concentration_third_bps"] = {k: mean_of_days(s[f"L_third_{i}"]) for i, k in enumerate(("light", "middle", "heavy"))}

    strength = ring_strength(ctx, rings)
    cut = float(np.nanmedian(strength[days][ring[days]]))
    strong, weak = (ring & (strength >= cut)).astype(float), (ring & (strength < cut)).astype(float)
    beta, boot = coefficients(base, [("strong ring", strong, True), ("weak ring", weak, True)])
    sec["S3_ring_dose_response"] = {"median_lifetime_over_ceiling": cut, "strong ring": summary(beta[3], boot[:, 3]),
                                    "weak ring": summary(beta[6], boot[:, 6]),
                                    "strong minus weak": summary(beta[3] - beta[6], boot[:, 3] - boot[:, 6]),
                                    "share_of_night_book_dollars_on_ring_stocks": float(np.mean([np.abs(W[t][ring[t]]).sum() for t in days[seen]]))}

    real = base.fit([("ring", ringf, True)], permute="point")["L x ring"]
    rng = np.random.default_rng(1)
    n = ring.shape[1]
    perms = []
    for _ in range(500):
        Z = np.zeros(ring.shape)
        for start in range(0, ring.shape[0], 60):
            Z[start:start + 60] = ring[start:start + 60][:, rng.permutation(n)]
        perms.append(base.fit([("ring", Z, True)], permute="point")["L x ring"])
    perms = np.array(perms)
    sec["S4_ring_block_shuffle"] = {"real": float(real), "share_at_least_real": float(np.mean(perms >= real)),
                                    "p975": float(np.quantile(perms, 0.975)), "mean": float(perms.mean())}

    pm = plain_measures(ctx)
    grouped = np.isfinite(pm["corr_own"]) & np.isfinite(pm["corr_best_other"]) & np.isfinite(pm["log_past_error"])
    gp = Panel(ctx, R, m_all, L, size, grouped)
    plain_feats = [("corr_own", pm["corr_own"], False), ("corr_best_other", pm["corr_best_other"], False),
                   ("log_past_error", pm["log_past_error"], False)]
    sec["S5_ring_with_plain_between_group_measures"] = {
        "ring alone, grouped stocks": gp.fit([("ring", ringf, True)])["L x ring"],
        "ring with the plain measures": gp.fit([("ring", ringf, True)] + plain_feats)}

    sec["S6_day_arm"] = {"TDA + PCA": stats(day_both, seen, early), "PCA only": stats(day_pca, seen, early),
                         "TDA + PCA minus PCA only": diff_test(day_both[seen].to_numpy(), day_pca[seen].to_numpy(), 1),
                         "correlation_with_night": float(np.corrcoef(day_both[seen], rW[seen])[0, 1])}

    fixed, matched = plain_groups(ctx)
    s7 = {"grouped_stocks_per_day_median": {"TDA": float(np.median((ctx.group[days[seen]] >= 0).sum(1)))}}
    for name, g in (("plain, as many stocks grouped as TDA", matched), ("plain, 100 groups", fixed)):
        s7["grouped_stocks_per_day_median"][name] = float(np.median((g[days[seen]] >= 0).sum(1)))
        nw = nearest_weight(ctx, g)
        night_plain = daily(late_day.blend(late_day.holdings(dataclasses.replace(ctx, group=g), "TDA", exclude=tonight, weight=nw * mL), pcaL))
        day_plain = daily(late_day.blend(day_h(dataclasses.replace(c_day, group=g), "TDA", weight=nw), day_pca_h), o_day)
        both_plain = combine(night_plain, day_plain)
        s7[name] = {"night": stats(night_plain, seen, early), "night + day": stats(both_plain, seen, early),
                    "night, TDA minus plain": diff_test(rW[seen].to_numpy(), night_plain[seen].to_numpy(), 1),
                    "night, plain minus PCA only": diff_test(night_plain[seen].to_numpy(), rP[seen].to_numpy(), 1),
                    "night + day, TDA minus plain": diff_test(night_day[seen].to_numpy(), both_plain[seen].to_numpy(), 1),
                    "night + day, plain minus PCA only": diff_test(both_plain[seen].to_numpy(), night_day_pca[seen].to_numpy(), 1)}
    sec["S7_plain_competitor"] = s7

    no_near = daily(late_day.blend(late_day.holdings(ctx, "TDA", exclude=tonight, weight=mL), pcaL))
    sec["S8_halves_and_nearest_peer_weight"] = {
        "TDA half, weighted": stats(daily(tdaL), seen, early), "PCA half, weighted": stats(rP, seen, early),
        "TDA half minus PCA half": diff_test(daily(tdaL)[seen].to_numpy(), rP[seen].to_numpy(), 1),
        "halves_correlation": float(np.corrcoef(daily(tdaL)[seen], rP[seen])[0, 1]),
        "book minus the book without the nearest-peer weight": diff_test(rW[seen].to_numpy(), no_near[seen].to_numpy(), 1)}
    report["secondary"] = sec

    out = plots.folder(STUDY)
    print(json.dumps(report["PRIMARY"], indent=1, default=lambda v: round(float(v), 3)))
    (out / f"report_{universe}.json").write_text(json.dumps(report, indent=2, default=float))


def shape_of_groups(p, G, seen, sample, geos):
    """Median over the days `seen` of: stocks eligible and grouped, number of groups, group sizes, share of grouped stocks
    in pairs, groups inside one sector; and the average correlation inside a group on the days `sample` (geos: the
    day's factors.geometry). G: days x stocks labels (-1 ungrouped, signals.NOT_USED not eligible)."""
    from tdaeq import signals
    sector = np.asarray(p.sectors)
    rows = []
    for t in seen:
        g = G[t]
        lab, cnt = np.unique(g[g >= 0], return_counts=True)
        rows.append([(g != signals.NOT_USED).sum(), (g >= 0).sum(), len(lab), np.median(cnt), cnt.max(),
                     cnt.max() / cnt.sum(), cnt[cnt == 2].sum() / cnt.sum(), np.mean([len(set(sector[g == l])) == 1 for l in lab])])
    out = dict(zip(["eligible", "grouped", "groups", "median_size", "largest", "largest_share_of_grouped",
                    "share_of_grouped_in_pairs", "groups_inside_one_sector"], np.median(np.array(rows, float), 0).tolist()))
    within = []
    for t in sample:
        g, c = G[t, p.eligible(t)], geos[t].corr
        within.append(np.nanmean([c[np.ix_(g == l, g == l)][np.triu_indices((g == l).sum(), 1)].mean()
                                  for l in np.unique(g[g >= 0]) if (g == l).sum() >= 2]))
    out["average_correlation_inside_a_group"] = float(np.mean(within))
    return out


def group_shapes():
    """Added December 12 after the results (description, not a test), asked by the user: were the TDA groups built
    the same way, and do they have the same shape on the new stocks? Per traded day: stocks grouped, number of groups,
    group sizes, groups inside one sector; on every 42nd day the average correlation inside a group; and the share of
    variance the top 15 principal components explain. For TDA (HDBSCAN on the H0 tree, smallest group 2) and for the
    two plain average-linkage versions of study 56."""
    from tdaeq import factors, signals
    np.seterr(invalid="ignore", divide="ignore")
    universe = data.UNIVERSE or "200"
    ctx = late_day.load()
    p = ctx.panel
    fixed, matched = plain_groups(ctx)
    seen = [t for t in ctx.days if p.dates[t] < data.FIRST_UNSEEN]
    sample = seen[::42]
    geos = {t: factors.geometry(p.returns[t - late_day.WINDOW:t, p.eligible(t)], p.market[t - late_day.WINDOW:t]) for t in sample}

    shape = lambda G: shape_of_groups(p, G, seen, sample, geos)

    share = [np.cumsum(np.sort(np.linalg.eigvalsh(geos[t].corr))[::-1])[14] / len(geos[t].corr) for t in sample]
    report = {"universe": universe, "TDA (HDBSCAN on the H0 tree)": shape(ctx.group),
              "plain, as many stocks grouped as TDA": shape(matched), "plain, 100 groups": shape(fixed),
              "PCA: share of variance in the top 15 components": float(np.mean(share))}
    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 3)))
    (plots.RESULTS / STUDY / f"group_shapes_{universe}.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
