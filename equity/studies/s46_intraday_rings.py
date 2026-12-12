"""s46. Rings built from intraday co-movement: do they mark the stocks or nights where the reversal fails?

Asked December 8 after study 45: rings from a year of daily returns change too slowly to see the news of the day,
so build them from intraday data instead. The intraday data has 30-minute bars for the whole day and 10-minute bars
for the last half hour, so one day alone (12 returns) is far too short for 200 stocks; a rolling window of the
last 10 trading days gives 120 returns. Only ring counts on six dates were looked at before this design (no returns).

Data to December 4, 2026; tests on 2017 - November 9, 2026; November 10 - December 3 reported on its own.

Design fixed before results:

  Rings. Each traded day t, at 3:50: the 12 intraday returns of each of the last 10 trading days (t-9 .. t):
      10:00 -> 10:30, ..., 3:00 -> 3:30 (30-minute bar closes) and 3:30 -> 3:50 (the book's 3:50 price). Time points
      kept if SPY and at least 95% of stocks have them (half days drop out); stocks kept if complete on those
      points. SPY removed by regression; correlation distance as everywhere else. A ring counts if its lifetime
      beats the longest ring in 20 copies that keep each stock's link to SPY and to its sector and scramble the rest
      (study 38's ceiling, from the intraday window, refreshed every 21 traded days). Members: topology.rings.
  Plain measure of the same idea: a stock's "cross-group pull", its highest intraday correlation (same window)
      with any stock outside its yearly TDA group (any stock, if it has no group).
  Outcomes: the recommended book (fast, official open; study 41). Per dollar held, its night return on ring stocks
      and on other stocks; its daily return; the day arm's daily return (study 45).
  Primary test: night return per dollar, intraday-ring stocks minus other stocks; mean over days, 95% interval from
      60-day blocks, 2,000 draws. The idea predicts < 0 (ring stocks reverse less).
  Secondary (Bonferroni 3): (a) rank correlation of the day's ring count with that night's return; (b) the book
      with intraday-ring stocks left out (both halves) minus the recommended book; (c) rank correlation of the
      previous day's ring count with the day arm's return.
  Reported without tests: the same per-dollar gap for the day's top cross-group-pull stocks (as many as are on
      rings that day); the ring gap inside thirds of cross-group pull; the day-level plain measure (average intraday
      correlation) against the night return; rings per day, size, sectors, how much they overlap the yearly rings
      (study 38), day-to-day stability; the gap for rings that overlap a same-day yearly ring (Jaccard >= 0.3)
      and for those that do not.

    conda run -n tda python equity/studies/s46_intraday_rings.py
"""
import gzip
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import clusters, data, evaluate, factors, late_day, plots, signals, topology
from s33_day_night import diff_test
from s36_day_night_pieces import half_hour_closes
from s38_rings import ring_days
from s45_day_arm_and_rings import corr_test

STUDY = "s46_intraday_rings"
DAYS_BACK, REFRESH, DRAWS, BLOCK = 10, 21, 20, 60


def spy_half_hours(panel):
    """Days x 12: SPY's 30-minute bar closes (10:00 ... 3:30). Cached."""
    cache = plots.RESULTS / "_cache" / f"spy_half_hours_{data.LATEST_INTRADAY}.npy"
    if cache.exists():
        return np.load(cache)
    row = {str(d.date()): t for t, d in enumerate(panel.dates)}
    out = np.full((len(panel.dates), 12), np.nan)
    for path in sorted((data.dataset_folder(data.LATEST_INTRADAY) / "raw" / "half_hours").glob("*.json.gz")):
        day = path.name[:10]
        if day not in row:
            continue
        d = json.load(gzip.open(path))
        first = pd.Timestamp(f"{day} {d['open']}", tz="America/New_York").tz_convert("UTC").to_pydatetime()
        for b in d["bars"].get("SPY", []):
            k = round((datetime.fromisoformat(b["t"].replace("Z", "+00:00")) - first).total_seconds() / 1800)
            if 0 <= k < 12:
                out[row[day], k] = b["c"]
    np.save(cache, out)
    return out


def gap_stats(ring, other, level=0.95):
    g = (ring - other).dropna().to_numpy()
    boot = g[evaluate.block_resamples(len(g), BLOCK, 2000, 0)].mean(axis=1)
    tail = (1 - level) / 2
    return {"gap_bps_per_dollar": 1e4 * float(g.mean()), "low": 1e4 * float(np.quantile(boot, tail)),
            "high": 1e4 * float(np.quantile(boot, 1 - tail)), "p_below_zero_share": float(np.mean(boot < 0)), "days": int(len(g)),
            "ring_bps_per_dollar": 1e4 * float(ring.mean()), "other_bps_per_dollar": 1e4 * float(other.mean())}


def per_dollar(h, outcome, mask):
    gross = np.abs(h[mask]).sum()
    return np.nan_to_num(h[mask] * outcome[mask]).sum() / gross if gross > 0 else np.nan


def main():
    ctx = late_day.load()
    p = ctx.panel
    out = plots.folder(STUDY)
    symbols, sectors = np.array(p.symbols), np.array(p.sectors)
    stock = np.concatenate([half_hour_closes(p), ctx.intraday["price_10"][:, :, None]], axis=2)
    spy = np.concatenate([spy_half_hours(p), ctx.intraday["spy_price_10"][:, None]], axis=1)
    ret, spy_ret = stock[:, :, 1:] / stock[:, :, :-1] - 1, spy[:, 1:] / spy[:, :-1] - 1        # days x stocks x 12, days x 12

    # ---------------- rings from the intraday window, every traded day ----------------
    cache = plots.RESULTS / "_cache" / f"intraday_rings_{data.LATEST}.npz"
    if cache.exists():
        saved = np.load(cache, allow_pickle=False)
        on_ring, pull, mean_corr = saved["on_ring"], saved["pull"], saved["mean_corr"]
        rings = json.loads(str(saved["rings"]))
    else:
        rng = np.random.default_rng(0)
        on_ring = np.zeros(p.returns.shape, bool)
        pull, mean_corr = np.full(p.returns.shape, np.nan), np.full(len(p.dates), np.nan)
        rings, ceiling = {}, None
        for k, t in enumerate(ctx.days):
            if t < DAYS_BACK:
                continue
            x = np.concatenate([ret[r] for r in range(t - DAYS_BACK + 1, t + 1)], axis=1).T            # points x stocks
            m = np.concatenate([spy_ret[r] for r in range(t - DAYS_BACK + 1, t + 1)])
            usable = ctx.group[t] != signals.NOT_USED
            keep = np.isfinite(m) & (np.isfinite(x[:, usable]).mean(axis=1) >= 0.95)
            cols = np.flatnonzero(usable & np.isfinite(x[keep]).all(axis=0))
            x, m = x[keep][:, cols], m[keep]
            if len(cols) < 50 or len(m) < 60:
                continue
            if ceiling is None or k % REFRESH == 0:
                labels = clusters.factorize(sectors[cols])
                ceiling = max(topology.lifetimes(topology.diagrams(
                    factors.geometry(topology.market_and_groups(x, m, labels, rng), m).distance)[1]).max() for _ in range(DRAWS))
            geo = factors.geometry(x, m)
            found = topology.rings(geo.distance, ceiling)
            rings[str(p.dates[t].date())] = [(b, d, ceiling, [symbols[cols[i]] for i in members]) for b, d, members in found]
            for _, _, members in found:
                on_ring[t, cols[members]] = True
            corr = geo.corr - 2 * np.eye(len(cols))
            g = ctx.group[t, cols]
            outside = ~((g[:, None] == g[None, :]) & (g[:, None] >= 0))
            pull[t, cols] = np.where(outside, corr, -2).max(axis=1)
            mean_corr[t] = geo.corr[np.triu_indices(len(cols), 1)].mean()
        np.savez(cache, on_ring=on_ring, pull=pull, mean_corr=mean_corr, rings=json.dumps(rings))

    # ---------------- outcomes ----------------
    held = late_day.recommended(ctx, late_volume=False)
    fast, _ = late_day.official_outcomes(ctx)
    _, yearly = ring_days(ctx)
    col = {s: i for i, s in enumerate(symbols)}
    rows = []
    for t in ctx.days:
        date = str(p.dates[t].date())
        if date not in rings:
            continue
        r = on_ring[t]
        held_t = held[t] != 0
        row = {"date": p.dates[t], "rings": len(rings[date]), "share_on_rings": r[np.isfinite(pull[t])].mean(),
               "mean_corr": mean_corr[t], "ring_stocks_held": int((r & held_t).sum()),
               "ring": per_dollar(held[t], fast[t], r), "other": per_dollar(held[t], fast[t], ~r)}
        # plain: the same number of top cross-group-pull stocks
        n = int(r.sum())
        if n:
            order = np.argsort(-np.nan_to_num(pull[t], nan=-9))[:n]
            top = np.zeros(len(r), bool)
            top[order] = True
            row["pull_top"], row["pull_rest"] = per_dollar(held[t], fast[t], top), per_dollar(held[t], fast[t], ~top)
            year_sets = [set(m) for _, _, _, m in yearly.get(date, [])]
            known, new = np.zeros(len(r), bool), np.zeros(len(r), bool)
            for _, _, _, members in rings[date]:
                s = set(members)
                target = known if any(len(s & y) / len(s | y) >= 0.3 for y in year_sets) else new
                target[[col[m] for m in members]] = True
            row["known"] = per_dollar(held[t], fast[t], known) if known.any() else np.nan
            row["new"] = per_dollar(held[t], fast[t], new & ~known) if (new & ~known).any() else np.nan
            row["yearly_overlap"] = float(np.mean([any(m in y for y in year_sets) for _, _, _, ms in rings[date] for m in ms]))
            thirds = pd.qcut(pd.Series(pull[t]).rank(method="first"), 3, labels=False).to_numpy()
            for q in range(3):
                inside = thirds == q
                row[f"ring_pull{q}"] = per_dollar(held[t], fast[t], r & inside) if (r & inside).any() else np.nan
                row[f"other_pull{q}"] = per_dollar(held[t], fast[t], ~r & inside)
        rows.append(row)
    df = pd.DataFrame(rows).set_index("date")
    s45 = pd.read_csv(plots.RESULTS / "s45_day_arm_and_rings" / "daily_rings_and_returns.csv", index_col=0, parse_dates=True)
    df["night"] = s45["night"].reindex(df.index)
    df["day_next"] = s45["day"].shift(-1).reindex(df.index)                # the day arm of the next traded day
    seen = df.index < data.FIRST_UNSEEN
    d = df[seen]

    exclude = late_day.earnings_nights(ctx)[0] | on_ring
    tda = late_day.holdings(ctx, "TDA", exclude=exclude, weight=late_day.nearest_peer_weight(ctx))
    pca = late_day.holdings(ctx, "PCA", 15, exclude=exclude)
    without = pd.Series(np.nansum(late_day.blend(tda, pca)[ctx.days] * fast[ctx.days], axis=1), index=ctx.dates)
    base = pd.Series(np.nansum(held[ctx.days] * fast[ctx.days], axis=1), index=ctx.dates)
    ok = (ctx.dates < data.FIRST_UNSEEN) & ctx.dates.isin(df.index)

    sets = [frozenset(m) for v in rings.values() for _, _, _, m in v]
    by_day = [set().union(*[set(m) for _, _, _, m in rings[k]]) if rings[k] else set() for k in sorted(rings)]
    overlap = [len(a & b) / len(a | b) for a, b in zip(by_day[:-1], by_day[1:]) if a | b]
    places = Counter(sectors[col[s]] for v in rings.values() for _, _, _, m in v for s in m)
    universe = Counter()
    for t in ctx.days:
        universe.update(sectors[np.isfinite(pull[t])])
    lift = {s: (places[s] / sum(places.values())) / (universe[s] / sum(universe.values())) for s in universe}
    report = {
        "describe": {"days": int(len(d)), "rings_per_day_mean": float(d.rings.mean()), "days_without_rings_pct": 100 * float((d.rings == 0).mean()),
                     "stocks_per_ring_median": float(np.median([len(s) for s in sets])), "share_of_stocks_on_rings_pct": 100 * float(d.share_on_rings.mean()),
                     "ring_stocks_also_on_a_yearly_ring_pct": 100 * float(d.yearly_overlap.mean()),
                     "day_to_day_overlap_of_ring_stocks_pct": 100 * float(np.mean(overlap)),
                     "sector_lift": dict(sorted(((k, float(v)) for k, v in lift.items()), key=lambda kv: -kv[1])),
                     "mean_intraday_corr": float(d.mean_corr.mean())},
        "PRIMARY_ring_minus_other_night_per_dollar": gap_stats(d.ring, d.other),
        "a_ring_count_vs_night_return": corr_test(d.rings.to_numpy(), d.night.to_numpy(), 1 - 0.05 / 3),
        "b_book_without_intraday_ring_stocks_minus_recommended": diff_test(without[ok].to_numpy(), base[ok].to_numpy(), 3),
        "c_ring_count_vs_next_day_arm_return": corr_test(d.rings.to_numpy(), d.day_next.to_numpy(), 1 - 0.05 / 3),
        "plain_top_pull_minus_rest_night_per_dollar": gap_stats(d.pull_top, d.pull_rest),
        "ring_minus_other_inside_pull_thirds": {f"third {q + 1} (1 = least pull)": gap_stats(d[f"ring_pull{q}"], d[f"other_pull{q}"]) for q in range(3)},
        "known_rings_minus_other": gap_stats(d.known, d.other),
        "new_rings_minus_other": gap_stats(d.new, d.other),
        "plain_mean_corr_vs_night_return": corr_test(d.mean_corr.to_numpy(), d.night.to_numpy()),
        "book_sharpes": {"recommended": evaluate.sharpe(base[ok]), "without_intraday_ring_stocks": evaluate.sharpe(without[ok])},
        "unseen": {"ring_bps_per_dollar": 1e4 * float(df.ring[~seen].mean()), "other_bps_per_dollar": 1e4 * float(df.other[~seen].mean()),
                   "days": int((~seen).sum())}}
    by_period = {}
    for name, mask in (("before 2024", d.index < data.SPLIT), ("from 2024", d.index >= data.SPLIT)):
        by_period[name] = {"ring": 1e4 * float(d.ring[mask].mean()), "other": 1e4 * float(d.other[mask].mean())}
    report["by_period_bps_per_dollar"] = by_period
    df.to_csv(out / "daily.csv")
    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 4)))
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
