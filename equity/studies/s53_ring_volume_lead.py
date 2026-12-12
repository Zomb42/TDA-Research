"""s53. The yearly-ring x late-volume lead (study 51): is it real, is it TDA's, and is it worth anything?

Asked December 11: study 51 found that the late-volume effect is about 3.5 times as large on stocks on a yearly H1
ring (+3.92 bps per dollar, 95% interval 0.78 to 7.21), just short of certain after its 6-test correction
(-0.01 to 8.74). Everything here comes after seeing that, on the same data, so it can raise or lower belief in the
lead but cannot confirm it; only new data can. What would count as support was written down before running:

  C1 It is the ring's, not a plain fact about ring stocks. Ring stocks sit between groups: loosely tied to their own
     group and close to another (study 43). On grouped stocks, add the same interaction for three plain measures from
     the same 252 days (study 43's): correlation with the own group's other members, the highest correlation with
     another group's average, and the past hedge error against the own group. Support: the ring's interaction stays
     above zero (95% interval) with them in the model.
  C2 Not chance in the cross-section. Ring labels shuffled among each day's held stocks (same number per day),
     1,000 times, and within sectors, 500 times. Support: the real interaction beats 97.5% of shuffles.
  C3 Dose-response. Each ring stock's strongest ring: its H1 lifetime divided by the day's significance ceiling
     (study 38: the longest ring in a market-plus-sectors world). Ring stocks split at the median ratio. Support: the
     interaction is larger on the more persistent half.
  C4 Robust. Positive with 20- and 120-day blocks, without 2020, on the raw outcome, at the worked timing; and
     reported for 3:50 -> 4:00 and 4:00 -> official open separately.
  Book (sensitivity, in sample, nothing adopted): the weight's steepness on ring stocks, 1 (the book), 2, and
     "quiet ring stocks out" (ring stocks in the day's bottom third of late concentration get no weight), against
     the book; how many dollars are on ring stocks and what the most the interaction could add is.

Method as in study 51: per held stock-night of the book without the weight (study 41), the night return in the bet's
direction with the market taken out, weighted by dollars; regressors are centred ranks (or yes/no flags), demeaned
within each day; intervals from 60-day blocks, 2,000 draws.

    conda run -n tda python equity/studies/s53_ring_volume_lead.py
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

STUDY = "s53_ring_volume_lead"
BLOCK, DRAWS = 60, 2000
rank = late_day.centred_ranks_ties


def plain_measures(ctx):
    """Days x stocks, for grouped stocks: correlation with the own group's other members, highest correlation with
    another group's average, log past hedge error (study 43's definitions), all from the 252 days before day t."""
    cache = plots.RESULTS / "_cache" / f"ring_plain_{data.LATEST}.npz"
    if cache.exists():
        return dict(np.load(cache))
    p = ctx.panel
    out = {k: np.full(p.returns.shape, np.nan) for k in ("corr_own", "corr_best_other", "log_past_error")}
    for t in ctx.days:
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - 252:t, cols], p.market[t - 252:t])
        g = ctx.group[t, cols]
        labels, counts = np.unique(g[g >= 0], return_counts=True)
        big = labels[counts >= 2]
        if len(big) < 2:
            continue
        past = geo.residual
        zs = (past - past.mean(0)) / past.std(0)
        means = np.column_stack([past[:, g == c].mean(axis=1) for c in big])
        zm = (means - means.mean(0)) / means.std(0)
        corr_to_group = zs.T @ zm / len(past)
        for c_idx, c in enumerate(big):
            members = np.flatnonzero(g == c)
            m = len(members)
            total = past[:, members].sum(1)
            for i in members:
                others = (total - past[:, i]) / (m - 1)
                out["corr_own"][t, cols[i]] = np.corrcoef(past[:, i], others)[0, 1]
                out["corr_best_other"][t, cols[i]] = np.delete(corr_to_group[i], c_idx).max()
                out["log_past_error"][t, cols[i]] = np.log(np.mean((past[:, i] - others) ** 2) / geo.sigma[i] ** 2)
    np.savez(cache, **out)
    return out


def ring_strength(ctx, rings):
    """Days x stocks: lifetime / ceiling of the strongest ring the stock is on (NaN if on none)."""
    p = ctx.panel
    col = {s: i for i, s in enumerate(p.symbols)}
    row = {str(d.date()): t for t, d in enumerate(p.dates)}
    out = np.full(p.returns.shape, np.nan)
    for day, found in rings.items():
        t = row[day]
        for birth, death, ceiling, members in found:
            ratio = (death - birth) / ceiling
            for s in members:
                i = col[s]
                out[t, i] = ratio if not np.isfinite(out[t, i]) else max(out[t, i], ratio)
    return out


class Panel:
    """Per-day rows of the book (held stocks), so that many regressions can be run cheaply."""

    def __init__(self, ctx, held, outcome, L, size, extra_mask=None):
        self.rows = []
        p = ctx.panel
        for t in ctx.days:
            if p.dates[t] >= data.FIRST_UNSEEN:
                continue
            h = held[t]
            live = (h != 0) & np.isfinite(outcome[t]) & np.isfinite(L[t]) & np.isfinite(size[t])
            if extra_mask is not None:
                live &= extra_mask[t]
            if live.sum() < 30:
                continue
            self.rows.append({"t": t, "date": p.dates[t], "live": live, "w": np.abs(h[live]),
                              "y": 1e4 * np.sign(h[live]) * outcome[t, live],
                              "Lr": rank(L[t, live]), "sr": rank(size[t, live]), "sector": ctx.sector[live]})
        self.dates = pd.DatetimeIndex([r["date"] for r in self.rows])

    def fit(self, features, keep=None, block=BLOCK, draws=DRAWS, permute=None, rng=None):
        """features: list of (name, days x stocks array, is_binary). Columns: L, size, then Z, L x Z, size x Z for
        each feature. Returns {name: (coef, low, high)} for L and each L x Z (or the coefficients only if permute)."""
        A, b = [], []
        for k, r in enumerate(self.rows):
            if keep is not None and not keep[k]:
                continue
            cols = [r["Lr"], r["sr"]]
            for _, Z, binary in features:
                z = Z[r["t"], r["live"]].astype(float)
                if permute == "day":
                    z = rng.permutation(z)
                elif permute == "sector":
                    z = z.copy()
                    for s in np.unique(r["sector"]):
                        idx = np.flatnonzero(r["sector"] == s)
                        z[idx] = rng.permutation(z[idx])
                if not binary:
                    z = rank(z)
                cols += [z, r["Lr"] * z, r["sr"] * z]
            X = np.column_stack(cols)
            w, y = r["w"], r["y"]
            X = X - (w[:, None] * X).sum(0) / w.sum()
            A.append(X.T @ (w[:, None] * X))
            b.append(X.T @ (w * (y - (w * y).sum() / w.sum())))
        A, b = np.array(A), np.array(b)
        beta = np.linalg.solve(A.sum(0), b.sum(0))
        idx = {"L": 0, **{f"L x {name}": 3 + 3 * j for j, (name, _, _) in enumerate(features)}}
        if permute:
            return {k: float(beta[i]) for k, i in idx.items()}
        boot = np.array([np.linalg.solve(A[s].sum(0), b[s].sum(0)) for s in evaluate.block_resamples(len(A), block, draws, 0)])
        return {k: {"coef_bps": float(beta[i]), "low": float(np.quantile(boot[:, i], 0.025)),
                    "high": float(np.quantile(boot[:, i], 0.975))} for k, i in idx.items()}


def main():
    ctx = late_day.load()
    p, days = ctx.panel, ctx.days
    out = plots.folder(STUDY)
    vol = volume.load(p)
    L = volume.abnormal(vol["late"] / vol["shares"])
    R = late_day.recommended(ctx, late_volume=False)
    fast, nxt = late_day.official_outcomes(ctx)
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    m_all = fast - ctx.beta * spy_night[:, None]
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    size = np.abs((ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma)
    ring, rings = ring_days(ctx)
    ringf = ring.astype(float)
    report = {}

    base = Panel(ctx, R, m_all, L, size)
    report["reproduce_study_51"] = base.fit([("ring", ringf, True)])

    # C1: plain measures, on grouped stocks
    pm = plain_measures(ctx)
    grouped = np.isfinite(pm["corr_own"]) & np.isfinite(pm["corr_best_other"]) & np.isfinite(pm["log_past_error"])
    gp = Panel(ctx, R, m_all, L, size, grouped)
    plain = [("corr_own", pm["corr_own"], False), ("corr_best_other", pm["corr_best_other"], False), ("log_past_error", pm["log_past_error"], False)]
    report["C1_plain_competitor"] = {
        "ring alone, grouped stocks": gp.fit([("ring", ringf, True)]),
        "plain measures alone": gp.fit(plain),
        "ring with the plain measures": gp.fit([("ring", ringf, True)] + plain)}
    rows = []
    for r in gp.rows:
        z = ring[r["t"], r["live"]]
        rows.append({k: (np.nanmean(pm[k][r["t"], r["live"]][z]), np.nanmean(pm[k][r["t"], r["live"]][~z])) for k in ("corr_own", "corr_best_other", "log_past_error")})
    report["C1_ring_vs_other_stocks_mean"] = {k: [float(np.nanmean([x[k][0] for x in rows])), float(np.nanmean([x[k][1] for x in rows]))] for k in rows[0]}

    # C2: permutations
    real = report["reproduce_study_51"]["L x ring"]["coef_bps"]
    rng = np.random.default_rng(0)
    perm_day = [base.fit([("ring", ringf, True)], permute="day", rng=rng)["L x ring"] for _ in range(1000)]
    perm_sec = [base.fit([("ring", ringf, True)], permute="sector", rng=rng)["L x ring"] for _ in range(500)]
    report["C2_permutation"] = {
        "real": real,
        "shuffled within day": {"share_at_least_real": float(np.mean(np.array(perm_day) >= real)), "p95": float(np.quantile(perm_day, 0.95)),
                                "p975": float(np.quantile(perm_day, 0.975)), "mean": float(np.mean(perm_day))},
        "shuffled within sector": {"share_at_least_real": float(np.mean(np.array(perm_sec) >= real)), "p975": float(np.quantile(perm_sec, 0.975)),
                                   "mean": float(np.mean(perm_sec))}}

    # C3: dose-response
    strength = ring_strength(ctx, rings)
    cut = float(np.nanmedian(strength[days][ring[days]]))
    strong = (ring & (strength >= cut)).astype(float)
    weak = (ring & (strength < cut)).astype(float)
    report["C3_dose_response"] = {"median_lifetime_over_ceiling": cut,
                                  "fit": base.fit([("strong ring", strong, True), ("weak ring", weak, True)])}

    # C4: robustness
    c4 = {}
    for blk in (20, 120):
        c4[f"block {blk}"] = base.fit([("ring", ringf, True)], block=blk)["L x ring"]
    c4["without 2020"] = base.fit([("ring", ringf, True)], keep=base.dates.year != 2020)["L x ring"]
    from s41_headline import vwap_350_400
    worked = (p.close_raw / vwap_350_400(ctx)) * (1 + nxt) - 1
    entry = ctx.intraday["price_10"]
    for name, o in (("raw outcome, fast", fast), ("raw outcome, worked", worked),
                    ("3:50 -> 4:00 close only", p.close_raw / entry - 1),
                    ("4:00 close -> official open only", p.close_raw * nxt / entry)):
        c4[name] = Panel(ctx, R, o, L, size).fit([("ring", ringf, True)])["L x ring"]
    report["C4_robustness"] = c4

    # book sensitivity
    seen = np.asarray(ctx.dates < data.FIRST_UNSEEN)
    tonight, _, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)
    m = late_day.late_volume_weight(ctx)
    daily = lambda h: pd.Series(np.nansum(h[days] * fast[days], axis=1), index=ctx.dates)[seen]
    def book(mult):
        return late_day.blend(late_day.holdings(ctx, "TDA", exclude=tonight, weight=near * mult),
                              late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=mult))
    quiet = np.zeros(L.shape, bool)
    for t in days:
        ok = np.isfinite(L[t])
        if ok.sum() > 2:
            quiet[t, ok] = rank(L[t, ok]) < -1 / 6
    W = late_day.recommended(ctx)
    variants = {"weight as in the book (steepness 1)": W,
                "steepness 2 on ring stocks": book(np.where(ring, 1 + 2 * (m - 1), m)),
                "quiet ring stocks out": book(np.where(ring & quiet, 1e-6, m))}
    rW = daily(W)
    report["book"] = {}
    for name, H in variants.items():
        r = daily(H)
        ring_dollars = np.mean([np.abs(H[t][ring[t]]).sum() for t in days[seen]])
        report["book"][name] = {"sharpe": evaluate.sharpe(r.to_numpy()), "bps_per_day": 1e4 * float(r.mean()),
                                "risk_bps_per_day": 1e4 * float(r.std()), "dollars_on_ring_stocks": float(ring_dollars),
                                "minus_book": diff_test(r.to_numpy(), rW.to_numpy(), 1)}
    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 3)))
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()


def follow_up():
    """Added after seeing main()'s results (not tests):
      F1 a fairer permutation: rings last weeks, so shuffling labels independently each day makes chance look too
         narrow. Here the stocks' columns are shuffled once per 60-day block (the same shuffle for every day in the
         block), which keeps how long ring membership lasts; 500 shuffles.
      F2 dose-response in thirds of ring strength (lifetime / ceiling);
      F3 strong rings by period, and strong minus weak with its interval;
      F4 strong rings, 3:50 -> 4:00 and 4:00 -> official open."""
    ctx = late_day.load()
    p, days = ctx.panel, ctx.days
    vol = volume.load(p)
    L = volume.abnormal(vol["late"] / vol["shares"])
    R = late_day.recommended(ctx, late_volume=False)
    fast, nxt = late_day.official_outcomes(ctx)
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    m_all = fast - ctx.beta * spy_night[:, None]
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    size = np.abs((ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma)
    ring, rings = ring_days(ctx)
    base = Panel(ctx, R, m_all, L, size)
    real = base.fit([("ring", ring.astype(float), True)], permute="point")["L x ring"]
    rng = np.random.default_rng(1)
    n = ring.shape[1]
    perms = []
    for _ in range(500):
        Z = np.zeros(ring.shape)
        for start in range(0, ring.shape[0], 60):
            Z[start:start + 60] = ring[start:start + 60][:, rng.permutation(n)]
        perms.append(base.fit([("ring", Z, True)], permute="point")["L x ring"])
    perms = np.array(perms)
    out = {"F1_block_permutation": {"real": real, "share_at_least_real": float(np.mean(perms >= real)),
                                    "p975": float(np.quantile(perms, 0.975)), "p995": float(np.quantile(perms, 0.995)),
                                    "mean": float(perms.mean()), "sd": float(perms.std())}}
    strength = ring_strength(ctx, rings)
    vals = strength[days][ring[days]]
    q1, q2 = np.quantile(vals, [1 / 3, 2 / 3])
    tiers = [("weakest third", ring & (strength < q1)), ("middle third", ring & (strength >= q1) & (strength < q2)),
             ("strongest third", ring & (strength >= q2))]
    out["F2_thirds"] = {"cuts": [float(q1), float(q2)],
                        "fit": base.fit([(k, v.astype(float), True) for k, v in tiers])}
    cut = float(np.nanmedian(vals))
    strong, weak = (ring & (strength >= cut)).astype(float), (ring & (strength < cut)).astype(float)
    A_feats = [("strong ring", strong, True), ("weak ring", weak, True)]
    out["F3_strong_by_period"] = {
        "before 2024": base.fit(A_feats, keep=base.dates < data.SPLIT)["L x strong ring"],
        "2024 on": base.fit(A_feats, keep=base.dates >= data.SPLIT)["L x strong ring"]}
    # strong minus weak: bootstrap the difference directly
    rows = evaluate.block_resamples(len(base.rows), BLOCK, DRAWS, 0)
    A, b = base_matrices(base, A_feats)
    beta = np.linalg.solve(A.sum(0), b.sum(0))
    boot = np.array([np.linalg.solve(A[s].sum(0), b[s].sum(0)) for s in rows])
    d = boot[:, 3] - boot[:, 6]
    out["F3_strong_minus_weak"] = {"diff_bps": float(beta[3] - beta[6]), "low": float(np.quantile(d, 0.025)), "high": float(np.quantile(d, 0.975))}
    entry = ctx.intraday["price_10"]
    out["F4_strong_rings_pieces"] = {
        name: Panel(ctx, R, o, L, size).fit(A_feats)["L x strong ring"]
        for name, o in (("3:50 -> 4:00 close", p.close_raw / entry - 1), ("4:00 close -> official open", p.close_raw * nxt / entry))}
    out["share_of_book_dollars_on_strong_rings"] = float(np.mean([np.abs(R[t][strong[t] > 0]).sum() for t in days if p.dates[t] < data.FIRST_UNSEEN]))
    print(json.dumps(out, indent=1, default=lambda v: round(float(v), 3)))
    (plots.RESULTS / STUDY / "follow_up.json").write_text(json.dumps(out, indent=2, default=float))


def base_matrices(panel, features):
    A, b = [], []
    for r in panel.rows:
        cols = [r["Lr"], r["sr"]]
        for _, Z, binary in features:
            z = Z[r["t"], r["live"]].astype(float)
            cols += [z, r["Lr"] * z, r["sr"] * z]
        X = np.column_stack(cols)
        w, y = r["w"], r["y"]
        X = X - (w[:, None] * X).sum(0) / w.sum()
        A.append(X.T @ (w[:, None] * X))
        b.append(X.T @ (w * (y - (w * y).sum() / w.sum())))
    return np.array(A), np.array(b)


def follow_up_auction():
    """Added after follow_up() (not a test): the ring effect sits overnight (close -> official open), so the one book
    where it should matter is the auction book (in at the closing auction, out at the opening auction; studies 35,
    41, 52), which holds only that part. Two variants named by the results so far, nothing else tried: steepness 2
    on all yearly-ring stocks, and on strong-ring stocks only (lifetime / ceiling at or above the median)."""
    import dataclasses
    ctx = late_day.load()
    p, days = ctx.panel, ctx.days
    fast, nxt = late_day.official_outcomes(ctx)
    at_close = dataclasses.replace(ctx, outcome=nxt)
    ring, rings = ring_days(ctx)
    strength = ring_strength(ctx, rings)
    cut = float(np.nanmedian(strength[days][ring[days]]))
    strong = ring & (strength >= cut)
    tonight, _, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)
    m = late_day.late_volume_weight(ctx)
    seen = np.asarray(ctx.dates < data.FIRST_UNSEEN)
    early = np.asarray(ctx.dates < data.SPLIT)
    daily = lambda h: pd.Series(np.nansum(h[days] * nxt[days], axis=1), index=ctx.dates)
    book = lambda mult: late_day.blend(late_day.holdings(at_close, "TDA", exclude=tonight, weight=near * mult),
                                       late_day.holdings(at_close, "PCA", 15, exclude=tonight, weight=mult))
    books = {"auction book, no volume weight": late_day.recommended(at_close, late_volume=False),
             "auction book, volume weight (study 52)": late_day.recommended(at_close),
             "steepness 2 on ring stocks": book(np.where(ring, 1 + 2 * (m - 1), m)),
             "steepness 2 on strong-ring stocks": book(np.where(strong, 1 + 2 * (m - 1), m))}
    r = {k: daily(h) for k, h in books.items()}
    base = r["auction book, volume weight (study 52)"]
    out = {}
    for k, x in r.items():
        out[k] = {"sharpe_before_costs": evaluate.sharpe(x[seen].to_numpy()), "bps_per_day": 1e4 * float(x[seen].mean()),
                  "before_2024": evaluate.sharpe(x[seen & early].to_numpy()), "from_2024": evaluate.sharpe(x[seen & ~early].to_numpy())}
        if k.startswith("steepness"):
            out[k]["minus_weighted_auction_book"] = diff_test(x[seen].to_numpy(), base[seen].to_numpy(), 2)
    print(json.dumps(out, indent=1, default=lambda v: round(float(v), 3)))
    (plots.RESULTS / STUDY / "follow_up_auction.json").write_text(json.dumps(out, indent=2, default=float))
