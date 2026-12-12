"""s44. How often are stocks peers, how long do groups and rings last, and does a long bar mean a lasting group?

Asked December 8 (after studies 42-43): make the TDA structure explainable. Mostly descriptive, with one pre-set
test. Study 27 already tried trading on group stability and tightness (T2b, T2c: no gain), so no trading test here.

Data to December 4, 2026; only dates before November 10 (data.FIRST_UNSEEN) are used, except the one-day picture.
Groups: the book's daily TDA groups (HDBSCAN on the H0 tree of 252-day SPY-removed correlation distances, smallest
group 2; late_day cache). Rings: study 38's (cache). "k days later" counts traded days.

Design fixed before results:

  Part A, how often are two stocks peers? For every pair, the share of days (among days both are in the universe,
      at least 252) on which they share a group. Distribution; the stocks most and least often in any group.
      "Lasting pairs": peers on at least 80% of days. How many share a sector, a 4-digit or 2-digit SEC industry
      code (SIC, a 2026 snapshot); families = connected pieces of the lasting-pair graph; lasting pairs that share
      neither sector nor 2-digit code. GOOG/GOOGL (one company) is flagged.
  Part B, does a long bar mean a lasting group? Formation dates every 5th traded day. Each group's bar in the
      single-linkage (H0) tree: from the distance at which all its members are linked (the tree node holding
      exactly its members) to the distance at which it joins another group (that node's parent). The plain
      description of the same group: its average within-group correlation and its size.
      Outcomes: (1) the next 20 days' peer correlation, averaged over members (study 2's measure);
      (2) the share of its pairs in one group again 252 traded days later (windows share no data);
      (3) whether a group with mostly the same members (Jaccard >= 0.5) exists k = 1, 5, 21, 63, 126, 252 days later.
      Test (one): does the bar improve a least-squares forecast of (1) beyond within-group correlation and log size?
      Fitted on formation dates whose outcome ends before 2024, scored from 2024 on; mean squared error per formation
      date, plain minus bar model; 95% interval from blocks of 12 formation dates, 2,000 draws.
      Reported without a test (one-year outcomes overlap heavily): outcome (2) in a 3 x 3 table (terciles of
      within-group correlation, and inside each, terciles of the bar); the same forecast comparison for (2) as a
      point estimate; by year, the rank correlation of the bar with (2) after removing the plain fit.
      A group made only of GOOG and GOOGL (one company) is left out of Part B, the pair analysis and the figures.
      Pairs: for pairs grouped on a formation date, the share of the past 252 days they were grouped (new vs
      established) against outcome (2) and their next-20-day correlation, with their current correlation alongside.
  Part C, what do the H1 rings connect, and how long do they last? Sectors over- and under-represented on rings
      (share of ring places against share of the universe); most common sector sets; outcome (3) for rings;
      ring chains (each ring linked to the best-matching ring the next traded day, Jaccard >= 0.5) and the longest
      chains; rank correlations of surviving 21 days with the bar (lifetime, and lifetime / ceiling) and with the
      birth correlation, for rings and for groups.
  Figures: the persistence diagram of groups and rings on December 3, 2026, named; lasting-pair families;
      survival curves for pairs, groups (longest- and shortest-bar thirds) and rings.

    conda run -n tda python equity/studies/s44_peer_lifetimes.py
"""
import gzip
import json
import sys
import textwrap
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from tdaeq import clusters, data, evaluate, factors, late_day, plots, signals
from s02_peer_groups import peer_correlation
from s38_rings import ring_days, WINDOW
from s42_independent_review import issuer_ids

STUDY = "s44_peer_lifetimes"
EVERY, HORIZON, YEAR, LASTING = 5, 20, 252, 0.8
LAGS = (1, 5, 21, 63, 126, 252)
ONE_COMPANY = {"GOOG", "GOOGL"}
SHORT = {"Information Technology": "Tech", "Communication Services": "Communication", "Consumer Discretionary": "Discretionary",
         "Consumer Staples": "Staples", "Health Care": "Health", "Real Estate": "Real estate"}


def industries(panel):
    codes, names = [], []
    for cik in issuer_ids(panel):
        with gzip.open(data.EARNINGS.parent / "raw/submissions" / f"CIK{cik:010d}.json.gz") as stream:
            record = json.load(stream)
        codes.append(record["sic"])
        names.append(record.get("sicDescription", ""))
    return np.array(codes), np.array(names)


def jaccard(a, b):
    return len(a & b) / len(a | b)


def best_match(members, candidates):
    return max((jaccard(members, c) for c in candidates), default=0.0)


def group_sets(row):
    """Groups on one day as sets of global stock indices."""
    return [frozenset(np.flatnonzero(row == c)) for c in np.unique(row[row >= 0])]


def group_bars(distance, labels):
    """Per group (label): (members as local indices, distance when all linked, distance when it joins another group).
    None for a group that is not exactly one node of the single-linkage tree."""
    z = clusters.tree(distance, "single")
    m = len(labels)
    leaves = [frozenset([i]) for i in range(m)]
    parent = np.full(2 * m - 1, -1)
    height = np.r_[np.zeros(m), z[:, 2]]
    for k, (a, b) in enumerate(z[:, :2].astype(int)):
        leaves.append(leaves[a] | leaves[b])
        parent[a] = parent[b] = m + k
    node = {s: i for i, s in enumerate(leaves)}
    out = {}
    for c in np.unique(labels[labels >= 0]):
        members = frozenset(np.flatnonzero(labels == c))
        i = node.get(members)
        out[c] = None if i is None or parent[i] < 0 else (members, height[i], height[parent[i]])
    return out


def rho(d):
    return 1 - d ** 2 / 2


def forecast(df, outcome, plain, extra, train, test, with_interval=True):
    design = lambda d, cols: np.column_stack([np.ones(len(d))] + [d[c].to_numpy(float) for c in cols])
    fit = lambda d, cols: np.linalg.lstsq(design(d, cols), d[outcome].to_numpy(), rcond=None)[0]
    tr, te = df[train], df[test]
    dates = np.array(sorted(te.t.unique()))
    per_date = lambda l: pd.Series(l, index=te.t.to_numpy()).groupby(level=0).mean().reindex(dates).to_numpy()
    loss = lambda cols: per_date((te[outcome].to_numpy() - design(te, cols) @ fit(tr, cols)) ** 2)
    base, full = loss(plain), loss(plain + extra)
    gain = base - full
    out = {"groups_train": int(len(tr)), "groups_test": int(len(te)), "formation_dates_test": int(len(dates)),
           "plain_mse": float(base.mean()), "mse_gain": float(gain.mean()), "gain_pct": float(100 * gain.mean() / base.mean()),
           "coefficients": dict(zip(["const"] + plain + extra, map(float, fit(tr, plain + extra))))}
    resid = te[outcome].to_numpy() - design(te, plain) @ fit(tr, plain)
    out["plain_r2_test"] = float(1 - (resid ** 2).sum() / ((te[outcome] - te[outcome].mean()) ** 2).sum())
    if with_interval:
        boot = np.array([gain[b].mean() for b in evaluate.block_resamples(len(gain), 12, 2000, 0)])
        out.update(low=float(np.quantile(boot, 0.025)), high=float(np.quantile(boot, 0.975)), p_one_sided=float(np.mean(boot <= 0)))
    return out


def main():
    ctx = late_day.load()
    p = ctx.panel
    out = plots.folder(STUDY)
    symbols, sectors = np.array(p.symbols), np.array(p.sectors)
    sic, sic_name = industries(p)
    seen = np.array([t for t in ctx.days if p.dates[t] < data.FIRST_UNSEEN])
    where = {t: i for i, t in enumerate(seen)}
    later = lambda t, k: seen[where[t] + k] if where[t] + k < len(seen) else None
    report = {"data": {"seen_days": int(len(seen)), "first": str(p.dates[seen[0]].date()), "last": str(p.dates[seen[-1]].date())}}
    n = len(symbols)

    # ---------------- Part A: how often are two stocks peers? ----------------
    together, both = np.zeros((n, n)), np.zeros((n, n))
    present, grouped = np.zeros(n), np.zeros(n)
    for t in seen:
        row = ctx.group[t]
        idx = np.flatnonzero(row != signals.NOT_USED)
        both[np.ix_(idx, idx)] += 1
        together[np.ix_(idx, idx)] += clusters.same_group(row[idx])
        present[idx] += 1
        grouped[idx[row[idx] >= 0]] += 1
    prevalence = np.where(both >= YEAR, together / np.maximum(both, 1), np.nan)
    iu = np.triu_indices(n, 1)
    pv = prevalence[iu]
    ok = np.isfinite(pv)
    ever = ok & (pv > 0)
    bins = [0, 0.1, 0.5, 0.8, 0.9, 1.01]
    share_grouped = grouped / np.maximum(present, 1)
    order = np.argsort(share_grouped)
    lasting = [(int(a), int(b)) for a, b, v in zip(*iu, pv) if np.isfinite(v) and v >= LASTING]
    same = lambda arr, a, b: arr[a] == arr[b]
    graph = nx.Graph()
    graph.add_edges_from(lasting)
    families = sorted(nx.connected_components(graph), key=len, reverse=True)
    cross = sorted([(a, b) for a, b in lasting if not same(sectors, a, b) and sic[a][:2] != sic[b][:2]],
                   key=lambda e: -prevalence[e])
    report["prevalence"] = {
        "pairs_scored": int(ok.sum()), "pairs_ever_peers": int(ever.sum()),
        "pairs_ever_peers_pct": 100 * float(ever.sum() / ok.sum()),
        "ever_peers_by_share_of_days_pct": {f"{lo:.0%}-{min(hi, 1):.0%}": 100 * float(v) for lo, hi, v in
                                            zip(bins[:-1], bins[1:], np.histogram(pv[ever], bins)[0] / ever.sum())},
        "mean_share_of_days_with_any_peer_pct": 100 * float(share_grouped[present > 0].mean()),
        "most_often_grouped": {symbols[i]: round(100 * share_grouped[i], 1) for i in order[::-1][:12]},
        "least_often_grouped": {symbols[i]: round(100 * share_grouped[i], 1) for i in order[:12]},
        "lasting_pairs": len(lasting),
        "lasting_same_sector_pct": 100 * float(np.mean([same(sectors, a, b) for a, b in lasting])),
        "lasting_same_sic4_pct": 100 * float(np.mean([same(sic, a, b) for a, b in lasting])),
        "lasting_same_sic2_pct": 100 * float(np.mean([sic[a][:2] == sic[b][:2] for a, b in lasting])),
        "all_pairs_same_sector_pct": 100 * float(np.mean([same(sectors, a, b) for a, b in zip(*iu)])),
        "all_pairs_same_sic4_pct": 100 * float(np.mean([same(sic, a, b) for a, b in zip(*iu)])),
        "families": [{"size": len(f), "members": sorted(symbols[list(f)]),
                      "sectors": dict(Counter(sectors[list(f)]))} for f in families],
        "lasting_pairs_list": sorted([[symbols[a], symbols[b], round(100 * prevalence[a, b], 1)] for a, b in lasting], key=lambda r: -r[2]),
        "lasting_cross_industry": [[symbols[a], symbols[b], round(100 * prevalence[a, b], 1), sectors[a], sectors[b],
                                    sic_name[a], sic_name[b]] for a, b in cross],
        "note": "GOOG/GOOGL are two share classes of one company"}

    # ---------------- Part B: does a long bar mean a lasting group? ----------------
    form = [t for t in seen[::EVERY] if t + HORIZON <= len(p.dates) and p.dates[t + HORIZON - 1] < data.FIRST_UNSEEN]
    day_groups = {}
    groups_on = lambda t: day_groups.setdefault(t, group_sets(ctx.group[t]))
    rows, pair_rows, mismatched = [], [], 0
    for t in form:
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - WINDOW:t, cols], p.market[t - WINDOW:t])
        labels = ctx.group[t, cols]
        fut = p.returns[t:t + HORIZON, cols] - geo.alpha - np.outer(p.market[t:t + HORIZON], geo.beta)
        full = np.isfinite(fut).all(axis=0)
        peer = peer_correlation(np.where(full, labels, -1), fut)
        year_later = later(t, YEAR)
        past_rows = ctx.group[seen[where[t] - YEAR:where[t]]] if where[t] >= YEAR else None
        for c, bar in group_bars(geo.distance, labels).items():
            if bar is None:
                mismatched += 1
                continue
            members, d_in, d_out = bar
            local = np.array(sorted(members))
            if set(symbols[cols[local]]) <= ONE_COMPANY:
                continue
            glob = frozenset(cols[local])
            pairs = [(a, b) for k, a in enumerate(local) for b in local[k + 1:]]
            row = {"t": t, "size": len(local), "log_size": np.log(len(local)),
                   "within": float(np.mean([geo.corr[a, b] for a, b in pairs])),
                   "bar": d_out - d_in, "rho_linked": rho(d_in), "rho_joins": rho(d_out),
                   "peer_20": float(np.nanmean(peer[local])) if np.isfinite(peer[local]).sum() >= 2 else np.nan}
            if year_later is not None:
                g2 = ctx.group[year_later]
                ok2 = [(cols[a], cols[b]) for a, b in pairs if g2[cols[a]] != signals.NOT_USED and g2[cols[b]] != signals.NOT_USED]
                row["together_252"] = float(np.mean([g2[a] == g2[b] and g2[a] >= 0 for a, b in ok2])) if ok2 else np.nan
            for k in LAGS:
                t2 = later(t, k)
                row[f"match_{k}"] = (best_match(glob, groups_on(t2)) >= 0.5) if t2 is not None else np.nan
            rows.append(row)
            if past_rows is not None:
                for a, b in pairs:
                    if {symbols[cols[a]], symbols[cols[b]]} <= ONE_COMPANY:
                        continue
                    ga, gb = past_rows[:, cols[a]], past_rows[:, cols[b]]
                    pr = {"t": t, "past": float(np.mean((ga == gb) & (ga >= 0))), "corr_now": float(geo.corr[a, b]),
                          "corr_20": float(np.corrcoef(fut[:, a], fut[:, b])[0, 1]) if full[a] and full[b] else np.nan}
                    if year_later is not None:
                        g2 = ctx.group[year_later]
                        pr["together_252"] = float(g2[cols[a]] == g2[cols[b]] and g2[cols[a]] >= 0) \
                            if g2[cols[a]] != signals.NOT_USED and g2[cols[b]] != signals.NOT_USED else np.nan
                    for k in LAGS:
                        t2 = later(t, k)
                        pr[f"match_{k}"] = float(ctx.group[t2, cols[a]] == ctx.group[t2, cols[b]] and ctx.group[t2, cols[a]] >= 0) \
                            if t2 is not None else np.nan
                    pair_rows.append(pr)
    df, pairs_df = pd.DataFrame(rows), pd.DataFrame(pair_rows)
    df.to_csv(out / "groups.csv", index=False)
    start = np.array([p.dates[t] for t in df.t])
    end20 = np.array([p.dates[t + HORIZON - 1] for t in df.t])
    plain = ["within", "log_size"]
    scored = df[np.isfinite(df.peer_20)]
    s_start, s_end = start[np.isfinite(df.peer_20)], end20[np.isfinite(df.peer_20)]
    test_20 = forecast(scored, "peer_20", plain, ["bar"], s_end < data.SPLIT, s_start >= data.SPLIT)
    yr = df[np.isfinite(df.together_252)]
    y_start = np.array([p.dates[t] for t in yr.t])
    y_end = np.array([p.dates[later(t, YEAR)] for t in yr.t])
    test_252 = forecast(yr, "together_252", plain, ["bar"], y_end < data.SPLIT, y_start >= data.SPLIT, with_interval=False)

    yr = yr.assign(w3=pd.qcut(yr.within, 3, labels=["loosest third", "middle", "tightest third"]))
    yr["b3"] = yr.groupby("w3", observed=True).bar.transform(lambda s: pd.qcut(s, 3, labels=["short", "middle", "long"]))
    table = yr.pivot_table(index="w3", columns="b3", values="together_252", aggfunc="mean", observed=True) * 100
    table_20 = yr.pivot_table(index="w3", columns="b3", values="peer_20", aggfunc="mean", observed=True)
    counts = yr.pivot_table(index="w3", columns="b3", values="together_252", aggfunc="size", observed=True)
    by_year = {}
    yr["year"] = [p.dates[t].year for t in yr.t]
    for y, part in yr.groupby("year"):
        x = np.column_stack([np.ones(len(part)), part.within, part.log_size])
        res = part.together_252 - x @ np.linalg.lstsq(x, part.together_252, rcond=None)[0]
        by_year[int(y)] = float(spearmanr(part.bar, res)[0])
    bar_third = pd.qcut(df.bar, 3, labels=["short", "middle", "long"])
    report["bars"] = {
        "groups": int(len(df)), "formation_dates": len(form), "groups_not_one_tree_node": mismatched,
        "bar_median": float(df.bar.median()), "bar_p10_p90": [float(df.bar.quantile(0.1)), float(df.bar.quantile(0.9))],
        "rho_linked_median": float(df.rho_linked.median()), "rho_joins_median": float(df.rho_joins.median()),
        "spearman_bar_within": float(spearmanr(df.bar, df.within)[0]),
        "spearman_bar_size": float(spearmanr(df.bar, df["size"])[0]),
        "TEST_bar_beyond_plain_for_next_20_day_peer_correlation": test_20,
        "bar_beyond_plain_for_together_a_year_later_point_estimate": test_252,
        "together_a_year_later_pct_by_within_and_bar_thirds": {str(k): {str(c): float(v) for c, v in r.items()} for k, r in table.iterrows()},
        "next_20_day_peer_correlation_by_within_and_bar_thirds": {str(k): {str(c): float(v) for c, v in r.items()} for k, r in table_20.iterrows()},
        "cell_counts": {str(k): {str(c): int(v) for c, v in r.items()} for k, r in counts.iterrows()},
        "by_year_rank_corr_bar_with_unexplained_year_later": by_year,
        "group_still_there_pct": {str(k): 100 * float(df[f"match_{k}"].dropna().astype(float).mean()) for k in LAGS},
        "group_still_there_pct_by_bar_third": {str(b): {str(k): 100 * float(part[f"match_{k}"].dropna().astype(float).mean()) for k in LAGS}
                                               for b, part in df.groupby(bar_third, observed=True)},
        "spearman_still_there_21_days": {"bar": float(spearmanr(df.bar, df.match_21.astype(float), nan_policy="omit")[0]),
                                         "within": float(spearmanr(df.within, df.match_21.astype(float), nan_policy="omit")[0])}}

    pairs_df["past_bin"] = pd.cut(pairs_df.past, [-0.01, 0.2, 0.5, 0.8, 1.0], labels=["new (<20%)", "20-50%", "50-80%", "established (>80%)"])
    pairs_df["corr3"] = pd.qcut(pairs_df.corr_now, 3, labels=["lowest third", "middle", "highest third"])
    summary = pairs_df.groupby("past_bin", observed=True).agg(pairs=("past", "size"), corr_now=("corr_now", "mean"),
                                                             corr_20=("corr_20", "mean"), together_252=("together_252", "mean"))
    two_way = pairs_df.pivot_table(index="past_bin", columns="corr3", values="together_252", aggfunc="mean", observed=True) * 100
    two_way_20 = pairs_df.pivot_table(index="past_bin", columns="corr3", values="corr_20", aggfunc="mean", observed=True)
    report["pairs"] = {
        "pair_dates": int(len(pairs_df)),
        "by_past_year_share": {str(k): {c: float(v) for c, v in r.items()} for k, r in summary.iterrows()},
        "together_a_year_later_pct_by_past_share_and_current_corr": {str(k): {str(c): float(v) for c, v in r.items()} for k, r in two_way.iterrows()},
        "next_20_day_corr_by_past_share_and_current_corr": {str(k): {str(c): float(v) for c, v in r.items()} for k, r in two_way_20.iterrows()},
        "pair_still_together_pct": {str(k): 100 * float(pairs_df[f"match_{k}"].dropna().mean()) for k in LAGS},
        "any_pair_together_on_a_day_pct": 100 * float(np.nanmean(together[iu] / np.maximum(both[iu], 1)))}

    # ---------------- Part C: what do the rings connect, and how long do they last? ----------------
    _, rings = ring_days(ctx)
    position = {str(p.dates[t].date()): t for t in seen}
    ring_sets = {t: [frozenset(np.flatnonzero(np.isin(symbols, r[3]))) for r in rings.get(str(p.dates[t].date()), [])] for t in seen}
    sector_of = dict(zip(symbols, sectors))
    places, themes, ring_rows = Counter(), Counter(), []
    for date, found in rings.items():
        if date not in position:
            continue
        t = position[date]
        for birth, death, ceiling, members in found:
            places.update(sector_of[m] for m in members)
            themes[tuple(sorted({SHORT.get(sector_of[m], sector_of[m]) for m in members}))] += 1
            if t in where and where[t] % EVERY == 0:
                glob = frozenset(np.flatnonzero(np.isin(symbols, members)))
                r = {"t": t, "life": death - birth, "life_over_ceiling": (death - birth) / ceiling, "rho_birth": rho(birth),
                     "sectors": len({sector_of[m] for m in members})}
                for k in LAGS:
                    t2 = later(t, k)
                    r[f"match_{k}"] = (best_match(glob, ring_sets[t2]) >= 0.5) if t2 is not None else np.nan
                ring_rows.append(r)
    rings_df = pd.DataFrame(ring_rows)
    universe = Counter()
    for t in seen:
        universe.update(sectors[ctx.group[t] != signals.NOT_USED])
    total_places, total_universe = sum(places.values()), sum(universe.values())
    lift = {s: (places[s] / total_places) / (universe[s] / total_universe) for s in universe}

    chains, active = [], []                                           # active: [start t, last t, current set, Counter, days]
    for t in seen:
        today = list(ring_sets[t])
        taken, nxt = set(), []
        for chain in active:
            scores = [(jaccard(chain[2], r), j) for j, r in enumerate(today) if j not in taken]
            best = max(scores, default=(0, -1))
            if best[0] >= 0.5:
                taken.add(best[1])
                chain[1], chain[2] = t, today[best[1]]
                chain[3].update(today[best[1]])
                chain[4] += 1
                nxt.append(chain)
            else:
                chains.append(chain)
        for j, r in enumerate(today):
            if j not in taken:
                nxt.append([t, t, r, Counter(r), 1])
        active = nxt
    chains += active
    lengths = np.array([c[4] for c in chains])
    longest = sorted(chains, key=lambda c: -c[4])[:8]
    report["rings"] = {
        "ring_days": int(sum(len(v) for v in ring_sets.values())),
        "sector_lift_on_rings": dict(sorted(((s, float(v)) for s, v in lift.items()), key=lambda kv: -kv[1])),
        "most_common_sector_sets": [[list(k), v, 100 * v / sum(themes.values())] for k, v in themes.most_common(10)],
        "ring_still_there_pct": {str(k): 100 * float(rings_df[f"match_{k}"].dropna().astype(float).mean()) for k in LAGS},
        "chains": int(len(chains)), "chain_days_median": float(np.median(lengths)),
        "chain_days_p90": float(np.quantile(lengths, 0.9)), "chains_lasting_21_days_or_more_pct": 100 * float(np.mean(lengths >= 21)),
        "longest_chains": [{"days": c[4], "from": str(p.dates[c[0]].date()), "to": str(p.dates[c[1]].date()),
                            "core": sorted(symbols[i] for i, v in c[3].items() if v >= 0.5 * c[4]),
                            "core_sectors": sorted({SHORT.get(sectors[i], sectors[i]) for i, v in c[3].items() if v >= 0.5 * c[4]})}
                           for c in longest],
        "spearman_still_there_21_days": {k: float(spearmanr(rings_df[k], rings_df.match_21.astype(float), nan_policy="omit")[0])
                                         for k in ("life", "life_over_ceiling", "rho_birth", "sectors")}}

    # ---------------- Figures ----------------
    last = ctx.days[-1]
    cols = p.eligible(last)
    geo = factors.geometry(p.returns[last - WINDOW:last, cols], p.market[last - WINDOW:last])
    bars = [v for v in group_bars(geo.distance, ctx.group[last, cols]).values()
            if v is not None and not set(symbols[cols[sorted(v[0])]]) <= ONE_COMPANY]
    today_rings = rings.get(str(p.dates[last].date()), [])
    fig, ax = plt.subplots(figsize=(7.4, 6.4))
    lo, hi = 0.38, 1.42
    ax.plot([lo, hi], [lo, hi], color=plots.GRAY, lw=1)
    bx, by = np.array([b[1] for b in bars]), np.array([b[2] for b in bars])
    ax.scatter(bx, by, s=26, color=plots.BLUE, label="H0: a TDA group (linked → joins another group)", zorder=3)
    ax.scatter([r[0] for r in today_rings], [r[1] for r in today_rings], s=40, marker="D", color=plots.ORANGE,
               label="H1: a ring (opens → fills in)", zorder=3)
    name = lambda m: ", ".join(symbols[cols[sorted(m)]][:3]) + (f" +{len(m) - 3}" if len(m) > 3 else "")
    longest = sorted(sorted(bars, key=lambda b: b[1] - b[2])[:5], key=lambda b: -b[2])
    tightest = sorted(bars, key=lambda b: b[1])[:2]
    spots = [(0.40, 1.37 - 0.045 * k) for k in range(len(longest))] + [(0.62, 0.62 - 0.045 * k) for k in range(len(tightest))]
    for b, (tx, ty) in zip(longest + tightest, spots):
        ax.annotate(name(b[0]) + (" (one of the tightest)" if tx > 0.5 else ""), (b[1], b[2]), xytext=(tx, ty),
                    textcoords="data", fontsize=7.5, color=plots.INK_SOFT,
                    arrowprops=dict(arrowstyle="-", color=plots.GRAY, lw=0.6, shrinkA=0, shrinkB=3))
    ax.annotate("longest bars", (0.40, 1.37 + 0.04), fontsize=8, color=plots.INK, weight="bold")
    for r in today_rings:
        secs = sorted({SHORT.get(sector_of[m], sector_of[m]) for m in r[3]})
        ax.annotate("ring: " + ", ".join(secs[:3]) + (" …" if len(secs) > 3 else ""), (r[0], r[1]), xytext=(6, -8),
                    textcoords="offset points", fontsize=7.5, color=plots.INK_SOFT)
    ticks = np.array([0.4, 0.6, 0.8, 1.0, 1.2, 1.4])
    labels = [f"{d:.1f}\n(ρ {rho(d):.2f})" for d in ticks]
    ax.set_xticks(ticks, labels)
    ax.set_yticks(ticks, [l.replace("\n", " ") for l in labels])
    ax.set_xlim(lo, hi), ax.set_ylim(lo, hi)
    ax.set_xlabel("distance at which it appears (correlation in brackets)")
    ax.set_ylabel("distance at which it disappears")
    ax.set_title(f"Groups and rings on {p.dates[last].date()}: height above the diagonal = how long it lasts")
    ax.legend(loc="lower right")
    plots.save(fig, STUDY, "persistence_diagram_named.png")

    fig, ax = plt.subplots(figsize=(12, 9.5))
    comps = [f for f in families if len(f) >= 2]
    cols_n = 6
    for k, comp in enumerate(comps):
        sub = graph.subgraph(comp)
        pos = nx.spring_layout(sub, seed=0, k=0.9)
        cx, cy = (k % cols_n) * 3.0, -(k // cols_n) * 3.1
        pos = {v: (cx + 0.9 * x, cy + 0.9 * y) for v, (x, y) in pos.items()}
        for a, b in sub.edges():
            ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=plots.BLUE, lw=1.6, zorder=1)
        for v, (x, y) in pos.items():
            ax.scatter(x, y, s=18, color=plots.INK_SOFT, zorder=2)
            ax.annotate(symbols[v], (x, y), xytext=(3, 3), textcoords="offset points", fontsize=7.5, color=plots.INK)
        top, shared = Counter(sic_name[list(comp)]).most_common(1)[0]
        caption = textwrap.fill(top.title(), 24) if shared >= 2 else "SEC codes differ"
        ax.annotate(caption, (cx, cy - 1.12), ha="center", va="top", fontsize=6.8, color=plots.GRAY)
    ax.set_axis_off()
    ax.set_title(f"Lasting peers: pairs in the same TDA group on at least {LASTING:.0%} of days, 2017 – November 2026\n"
                 "all within one sector; grey = the SEC industry code at least two members share")
    plots.save(fig, STUDY, "lasting_peer_families.png")

    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    x = np.array(LAGS)
    lines = [("peer pairs", report["pairs"]["pair_still_together_pct"], plots.BLUE),
             ("groups, longest-bar third", report["bars"]["group_still_there_pct_by_bar_third"]["long"], plots.AQUA),
             ("groups, shortest-bar third", report["bars"]["group_still_there_pct_by_bar_third"]["short"], plots.YELLOW),
             ("H1 rings", report["rings"]["ring_still_there_pct"], plots.ORANGE)]
    for label, values, colour in lines:
        y = [values[str(k)] for k in LAGS]
        ax.plot(x, y, color=colour, marker="o", ms=4)
        ax.annotate(label, (x[-1], y[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=8.5, color=plots.INK_SOFT)
    ax.axhline(report["pairs"]["any_pair_together_on_a_day_pct"], color=plots.GRAY, lw=1, ls="--")
    ax.annotate("any two stocks", (1, report["pairs"]["any_pair_together_on_a_day_pct"]), xytext=(0, 4),
                textcoords="offset points", fontsize=8, color=plots.GRAY)
    ax.set_xscale("log")
    ax.set_xticks(x, [str(k) for k in LAGS])
    ax.set_xlim(0.8, 700)
    ax.set_ylim(0, 100)
    ax.set_xlabel("traded days later (252 = a year, no shared data)")
    ax.set_ylabel("% still there")
    ax.set_title("How long the structure lasts")
    plots.save(fig, STUDY, "how_long_it_lasts.png")

    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 4))[:20000])
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
