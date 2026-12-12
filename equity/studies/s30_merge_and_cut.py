"""s30. Which part of the TDA groups matters: the merge rule or the cut rule?

TDA groups = single linkage (the H0 tree) + HDBSCAN's persistence selection. The plain competitor =
average linkage + one cut into 100 groups. They differ in both choices, so this study fills in the 2 x 2:

                       one fixed cut                         persistence selection
  single linkage       NEW: cut matched each day to          TDA groups (as used)
                       TDA's number of grouped stocks
  average linkage      plain 100 (study 28), and plain       NEW: the same selection run on the
                       matched to TDA's grouped count        average-linkage tree

Persistence selection is HDBSCAN's "excess of mass" rule with min_cluster_size 2, written here for any
merge tree (`persistence_groups`). On the single-linkage tree it must reproduce sklearn's HDBSCAN
(min_samples 1) exactly; that is checked on every day before anything else.

Design fixed before results. Every grouping is used exactly like the TDA half (neutral inside each group
+ SPY beta; 1/variance times the nearest-peer multiplier ranked among that grouping's grouped stocks;
reporters out), alone and blended with the PCA-15 half at 50% and 20%. Main questions (fast timing,
2017 - November 9, 2026):
  Q1  TDA half minus single-linkage fixed cut       what the persistence selection adds to the H0 tree
  Q2  TDA half minus average-linkage persistence    whether the merge rule matters once selection is persistence-based
  Q3  average persistence minus average fixed 100   whether the selection helps average linkage

    conda run -n tda python equity/studies/s30_merge_and_cut.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.spatial.distance import squareform
from sklearn.metrics import adjusted_rand_score

from tdaeq import clusters, data, evaluate, factors, late_day, plots, signals
from tdaeq.data import MIN_HISTORY
from s26_recommended import bar_prices
from s28_plain_blend import nearest_weight, plain_groups

STUDY = "s30_merge_and_cut"


def persistence_groups(z, n, min_size=2):
    """HDBSCAN's excess-of-mass selection on a scipy merge tree `z` over n points.

    Walking down from the root (distance shrinking, lambda = 1 / distance growing), a cluster either
    splits into two children of at least `min_size` (both become new clusters), loses a small child
    (its points fall out but stay members), or ends. Stability = sum over members of
    (lambda when the point leaves - lambda when the cluster was born). A cluster is kept if its
    stability is at least the summed value of its kept descendants. The root is never kept.
    Returns labels, -1 for stocks in no kept cluster.
    """
    left, right = z[:, 0].astype(int), z[:, 1].astype(int)
    lam = 1 / np.maximum(z[:, 2], 1e-12)
    size = np.r_[np.ones(n, int), z[:, 3].astype(int)]
    leaves_cache = {}

    def leaves(node):
        if node < n:
            return [node]
        if node not in leaves_cache:
            leaves_cache[node] = leaves(left[node - n]) + leaves(right[node - n])
        return leaves_cache[node]

    birth, stab, kids, top = [], [], [], []           # per cluster: birth lambda, stability, child clusters, birth node
    def new(node, born):
        birth.append(born); stab.append(0.0); kids.append([]); top.append(node)
        return len(birth) - 1

    root = new(2 * n - 2, 0.0)
    stack = [(root, 2 * n - 2)]
    while stack:
        c, node = stack.pop()
        while True:
            i = node - n
            a, b, l = left[i], right[i], lam[i]
            sa, sb = size[a], size[b]
            if sa >= min_size and sb >= min_size:     # true split: every point leaves c here
                stab[c] += (sa + sb) * (l - birth[c])
                for child in (a, b):
                    k = new(child, l); kids[c].append(k); stack.append((k, child))
                break
            if sa < min_size and sb < min_size:       # cluster ends
                stab[c] += (sa + sb) * (l - birth[c])
                break
            small, big = (a, b) if sa < min_size else (b, a)
            stab[c] += size[small] * (l - birth[c])   # small child falls out
            node = big
    value, keep = stab[:], [True] * len(birth)
    for c in reversed(range(len(birth))):              # children were created after parents
        if not kids[c]:
            continue
        sub = sum(value[k] for k in kids[c])
        if sub > stab[c] or c == root:
            value[c], keep[c] = sub, False
        else:
            todo = list(kids[c])
            while todo:
                k = todo.pop(); keep[k] = False; todo += kids[k]
    labels = np.full(n, -1)
    for c in range(len(birth)):
        if keep[c] and c != root:
            labels[leaves(top[c])] = c
    return labels


def build(ctx):
    """Days x stocks labels for the two new cells, plus daily checks and shape statistics. Cached."""
    cache = plots.RESULTS / "_cache" / f"merge_and_cut_{data.LATEST}.npz"
    if cache.exists():
        s = np.load(cache, allow_pickle=True)
        return s["single_fixed"], s["average_persist"], s["check"].item()
    p = ctx.panel
    single_fixed = np.full(ctx.group.shape, signals.NOT_USED)
    average_persist = np.full(ctx.group.shape, signals.NOT_USED)
    worst_ari, worst_ari_daily = 1.0, 1.0
    for t in range(MIN_HISTORY, len(p.dates)):
        cols = p.eligible(t)
        geo = factors.geometry(p.returns[t - late_day.WINDOW:t, cols], p.market[t - late_day.WINDOW:t])
        n = len(cols)
        zs = linkage(squareform(geo.distance, checks=False), "single")
        za = linkage(squareform(geo.distance, checks=False), "average")
        mine = persistence_groups(zs, n)
        sk = clusters.hdbscan_labels(geo.distance, min_cluster_size=2, min_samples=1)
        worst_ari = min(worst_ari, adjusted_rand_score(sk, mine) if (sk >= 0).any() else 1.0)
        if ctx.group[t, cols[0]] != signals.NOT_USED:
            worst_ari_daily = min(worst_ari_daily, adjusted_rand_score(ctx.group[t, cols], mine))
        target = (ctx.group[t, cols] >= 0).sum() if (ctx.group[t, cols] != signals.NOT_USED).any() else (mine >= 0).sum()
        ks = list(range(2, n))
        cuts = cut_tree(zs, n_clusters=ks)
        lab = [signals.drop_singletons(cuts[:, i]) for i in range(len(ks))]
        best = min(range(len(ks)), key=lambda i: abs((lab[i] >= 0).sum() - target))
        single_fixed[t, cols] = lab[best]
        average_persist[t, cols] = persistence_groups(za, n)
    used = ctx.group == signals.NOT_USED
    single_fixed[used], average_persist[used] = signals.NOT_USED, signals.NOT_USED
    check = {"worst_ARI_mine_vs_sklearn_same_day": worst_ari, "worst_ARI_mine_vs_cached_TDA_groups": worst_ari_daily}
    np.savez(cache, single_fixed=single_fixed, average_persist=average_persist, check=np.array(check, dtype=object))
    return single_fixed, average_persist, check


def shapes(ctx, labels):
    """Median over traded days: grouped stocks, groups, largest group, share of grouped stocks in the largest
    group, and average within-group pair correlation (past 252 days)."""
    p = ctx.panel
    out = []
    for t in ctx.days[::5]:
        cols = p.eligible(t)
        lab = labels[t, cols]
        if (lab == signals.NOT_USED).all():
            continue
        geo = factors.geometry(p.returns[t - late_day.WINDOW:t, cols], p.market[t - late_day.WINDOW:t])
        ok = lab >= 0
        sizes = np.bincount(lab[ok]) if ok.any() else np.array([0])
        sizes = sizes[sizes > 0]
        same = (lab[:, None] == lab[None, :]) & ok[:, None] & ~np.eye(len(cols), dtype=bool)
        out.append([ok.sum(), len(sizes), sizes.max(), sizes.max() / max(ok.sum(), 1), geo.corr[same].mean()])
    m = np.median(np.array(out), axis=0)
    return dict(zip(["grouped_stocks", "groups", "largest_group", "largest_share", "within_group_corr"], m.round(3).tolist()))


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    dates, days = ctx.dates, ctx.days
    seen, unseen = dates < data.FIRST_UNSEEN, dates >= data.FIRST_UNSEEN
    early = dates[seen] < data.SPLIT
    out = plots.folder(STUDY)
    single_fixed, average_persist, check = build(ctx)
    print("implementation check:", check, flush=True)
    avg_fixed, avg_matched = plain_groups(ctx)
    groupings = {"single + persistence (TDA)": ctx.group, "single + fixed cut (matched)": single_fixed,
                 "average + persistence": average_persist, "average + fixed cut 100": avg_fixed,
                 "average + fixed cut (matched)": avg_matched}
    report = {"check": check, "shapes": {k: shapes(ctx, v) for k, v in groupings.items()}}
    print(pd.DataFrame(report["shapes"]).T.to_string(), flush=True)

    tonight, _, _ = late_day.earnings_nights(ctx)
    p = ctx.panel
    n = p.returns.shape[1]
    nxt = np.vstack([p.open_adj[1:] / p.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    avg_340, _ = bar_prices(ctx)
    signal_340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    timings = {"fast (3:50 / 3:50)": (None, ctx.outcome),
               "ten minutes (3:40 / 3:40-3:50 average)": (signal_340, (p.close_raw / avg_340) * (1 + nxt) - 1)}
    series = {}
    for timing, (signal, outcome) in timings.items():
        ret = lambda h: pd.Series(np.nansum(h[days] * outcome[days], axis=1), index=dates)
        pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight, signal=signal)
        r = {"PCA 15 alone": ret(pca)}
        for name, g in groupings.items():
            half = late_day.holdings(dataclasses.replace(ctx, group=g), "TDA", exclude=tonight, signal=signal,
                                     weight=nearest_weight(ctx, g))
            r[f"{name} | half"] = ret(half)
            r[f"{name} | blend 50%"] = ret(late_day.blend(half, pca, 0.5))
            r[f"{name} | blend 20%"] = ret(late_day.blend(half, pca, 0.2))
        rows = {}
        for k, s in r.items():
            x = s[seen].to_numpy()
            sh, lo, hi = evaluate.sharpe_ci(x)
            rows[k] = {"sharpe": sh, "low": lo, "high": hi, "before_2024": evaluate.sharpe(x[early]),
                       "from_2024": evaluate.sharpe(x[~early]), "bps_per_day": x.mean() * 1e4,
                       "unseen_bps_per_day": s[unseen].mean() * 1e4}
        T, S, A, F, M = groupings
        comps = {}
        for label, a, b in [("Q1 selection on single linkage", T, S), ("Q2 merge rule given selection", T, A),
                            ("Q3 selection on average linkage (vs 100)", A, F),
                            ("Q3b selection on average linkage (vs matched)", A, M),
                            ("TDA vs plain 100 (study 28)", T, F)]:
            for form in ("half", "blend 50%", "blend 20%"):
                x, y = r[f"{a} | {form}"][seen].to_numpy(), r[f"{b} | {form}"][seen].to_numpy()
                d, lo, hi = evaluate.sharpe_difference_ci(x, y, repetitions=2000)
                comps[f"{label} | {form}"] = {"diff": d, "low": lo, "high": hi,
                                              "before_2024": evaluate.sharpe(x[early]) - evaluate.sharpe(y[early]),
                                              "from_2024": evaluate.sharpe(x[~early]) - evaluate.sharpe(y[~early])}
        report[timing] = {"books": rows, "comparisons": comps}
        series.update({f"{timing} | {k}": v for k, v in r.items()})
        print("\n" + timing)
        print(pd.DataFrame(rows).T.round(2).to_string())
        print(pd.DataFrame(comps).T.round(2).to_string(), flush=True)
    pd.DataFrame(series).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
