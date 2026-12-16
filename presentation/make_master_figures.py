"""Figures and numbers for the master talk (TDA_master.pptx, built by build_master.js).

Writes figures/master/*.png (geometry pictures only) and figures/master/data.json (series for the native charts and
every number on the slides). Trading numbers come from study 61 (equity/results/s61_final_numbers: entries
2017-02-02 to 2026-12-03); pictures of the market use the 252 trading days before December 3, 2026. Old results
shown as history (the first PCA test, the random-groups test, the Apple example) are read from their own files.

    /Users/derickshi/anaconda3/envs/tda/bin/python presentation/make_master_figures.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "equity"))
sys.path.insert(0, str(ROOT / "equity" / "studies"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import squareform

from tdaeq import data, evaluate, factors, late_day, signals

OUT = Path(__file__).resolve().parent / "figures" / "master"
OUT.mkdir(parents=True, exist_ok=True)
OLD = Path(__file__).resolve().parent / "figures"
S61 = ROOT / "equity/results/s61_final_numbers"
S62 = ROOT / "equity/results/s62_night_day_costs"
LAST, END = pd.Timestamp("2026-12-03"), pd.Timestamp("2026-12-04")

INK, MUTED, GRID = "#222222", "#6b6b6b", "#e6e6e6"
BLUE, ORANGE, TEAL, GREY, LIGHT = "#257de0", "#f47230", "#0f766e", "#b5b5b5", "#d9d9d9"
NAMED = [("Refiners", ["MPC", "PSX", "VLO"], "#f47230"), ("Big banks", ["JPM", "BAC", "WFC", "C"], "#257de0"),
         ("Chip equipment", ["AMAT", "KLAC", "LRCX"], "#0f766e"), ("Card networks", ["MA", "V"], "#8e44ad"),
         ("Utilities", ["AEP", "DUK", "SO"], "#c08a00")]
plt.rcParams.update({"font.family": "Arial", "font.size": 13, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": False})
weekly = slice(None, None, 5)


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, transparent=True)
    plt.close(fig)


def cum10(r):
    """Total return at 10x, simple sum, in %, sampled weekly."""
    c = (10 * r).cumsum() * 100
    return {"dates": [d.strftime("%Y") for d in c.index[weekly]], "values": c.iloc[weekly].round(1).tolist(), "final": float(c.iloc[-1])}


def market_pictures(ctx, t, out):
    p = ctx.panel
    sym = np.array(p.symbols)
    col = {s: i for i, s in enumerate(sym)}
    # slide 2: one stock's daily moves
    a = col["AAPL"]
    r = pd.Series(np.expm1(p.returns[t - 59:t + 1, a]) * 100, index=p.dates[t - 59:t + 1])
    out["aapl_moves"] = {"dates": [d.strftime("%b %-d") for d in r.index], "values": r.round(2).tolist(),
                         "share_over_1pct": float((r.abs() > 1).mean()), "days": int(len(r))}
    # slide 2: every stock's price over the last three months, Apple highlighted
    now = p.eligible(t)
    px = p.close_adj[t - 62:t + 1][:, now]
    px = px / px[0] * 100
    fig, ax = plt.subplots(figsize=(7.4, 5.0))
    ax.plot(px, color="#c9c9c9", lw=0.7, alpha=0.75)
    j = list(sym[now]).index("AAPL")
    ax.plot(px[:, j], color=TEAL, lw=2.8)
    ax.annotate("Apple", (len(px) - 1, px[-1, j]), xytext=(6, 0), textcoords="offset points", color=TEAL, fontsize=15, weight="bold", va="center")
    ax.axhline(100, color=GREY, lw=0.8)
    ax.set_xticks([0, len(px) - 1], [p.dates[t - 62].strftime("%b %-d"), p.dates[t].strftime("%b %-d, %Y")])
    ax.set_xlim(0, len(px) + 7)
    ax.set_ylabel("price, start = 100", fontsize=12, color=MUTED)
    ax.set_title(f"Each grey line: one of {len(now)} large US stocks", loc="left", fontsize=13, color=MUTED)
    fig.tight_layout()
    save(fig, "many_stocks.png")
    out["many_stocks"] = {"stocks": int(len(now)), "days": int(len(px) - 1), "start": str(p.dates[t - 62].date()), "end": str(p.dates[t].date())}
    # slide 5: groups after removing the market, beta fitted on the year BEFORE the one shown (Astra's fix:
    # fitting on the same year forces every line to end at zero)
    groups = [("Oil refiners", ["MPC", "PSX", "VLO"]), ("Big banks", ["JPM", "BAC", "WFC"]),
              ("Chip equipment", ["AMAT", "KLAC", "LRCX"]), ("One from each group", ["MPC", "JPM", "AMAT"])]
    colors = [BLUE, ORANGE, TEAL]
    fig, axes = plt.subplots(1, 4, figsize=(15, 4.2), sharey=True)
    out["group_corr"] = {}
    for ax, (name, names) in zip(axes, groups):
        res = []
        for x in names:
            j = col[x]
            m0, r0 = p.market[t - 504:t - 252], p.returns[t - 504:t - 252, j]
            beta = np.polyfit(m0, r0, 1)[0]
            res.append(p.returns[t - 252:t, j] - beta * p.market[t - 252:t])
        res = np.array(res)
        for k, x in enumerate(names):
            ax.plot(np.cumsum(res[k]) * 100, color=colors[k], lw=2, label=x)
        ax.axhline(0, color=GREY, lw=0.8)
        ax.set_title(name, loc="left", fontsize=17, color=MUTED if name.startswith("One") else INK)
        ax.legend(frameon=False, fontsize=12, loc="upper left")
        ax.set_xticks([0, 251], [p.dates[t - 252].strftime("%b %Y"), p.dates[t - 1].strftime("%b %Y")])
        c = np.corrcoef(res)
        out["group_corr"][name] = float(np.mean([c[0, 1], c[0, 2], c[1, 2]]))
    axes[0].set_ylabel("return with SPY's part removed (%)", fontsize=11, color=MUTED)
    fig.tight_layout()
    save(fig, "group_lines.png")

    # slide 11: how much of a typical stock's daily variance the market and 15 shared factors explain
    cols = p.eligible(t)
    h, m = p.returns[t - 252:t, cols], p.market[t - 252:t]
    geo = factors.geometry(h, m)
    total = h.var(axis=0, ddof=1)
    resid_var = geo.residual.var(axis=0, ddof=1)
    u, s, vt = np.linalg.svd(geo.z, full_matrices=False)
    curve = []
    for k in range(1, 21):
        fit = u[:, :k] @ np.diag(s[:k]) @ vt[:k]
        curve.append(float(1 - ((geo.z - fit) ** 2).sum() / (geo.z ** 2).sum()))
    fit15 = u[:, :15] @ np.diag(s[:15]) @ vt[:15]
    r2_15 = 1 - ((geo.z - fit15) ** 2).sum(axis=0) / (geo.z ** 2).sum(axis=0)
    mkt_share = 1 - resid_var / total
    fac_share = (1 - mkt_share) * r2_15
    out["variance"] = {"market": float(np.mean(mkt_share)), "factors_15": float(np.mean(fac_share)),
                       "own": float(np.mean(1 - mkt_share - fac_share)), "residual_explained_by_k": curve, "stocks": int(len(cols))}
    return geo, cols


def stock_map(ctx, t, geo, cols, out):
    """Slides 12-14: the stocks as points (2-D map), links growing with the distance, and the H0 tree."""
    from sklearn.manifold import MDS
    p = ctx.panel
    sym = np.array(p.symbols)[cols]
    D = geo.distance.copy()
    np.fill_diagonal(D, 0)
    try:
        xy = MDS(n_components=2, dissimilarity="precomputed", random_state=0, n_init=4, normalized_stress="auto").fit_transform(D)
    except TypeError:
        xy = MDS(n_components=2, metric="precomputed", random_state=0, n_init=4).fit_transform(D)
    g = ctx.group[t, cols]
    labels, counts = np.unique(g[g >= 0], return_counts=True)
    size = dict(zip(labels, counts))
    in_group = np.array([x >= 0 and size.get(x, 0) >= 2 for x in g])
    out["groups_today"] = {"date": str(p.dates[t].date()), "groups": int(sum(c >= 2 for c in counts)),
                           "grouped_share": float(in_group.mean()), "largest": int(max(counts)), "stocks": int(len(cols))}
    color = np.array([LIGHT] * len(cols), dtype=object)
    named_groups = {}
    for name, members, c in NAMED:
        idx = [list(sym).index(x) for x in members if x in sym]
        lab = [g[i] for i in idx if g[i] >= 0]
        if lab:
            gl = max(set(lab), key=lab.count)
            sel = np.flatnonzero(g == gl)
            color[sel] = c
            named_groups[name] = {"label": int(gl), "members": sym[sel].tolist(), "color": c}
    out["named_groups"] = named_groups

    # the map
    fig, ax = plt.subplots(figsize=(7.2, 6.2))
    grey = color == LIGHT
    ax.scatter(xy[grey, 0], xy[grey, 1], s=28, color="#c9c9c9", lw=0)
    ax.scatter(xy[~grey, 0], xy[~grey, 1], s=60, color=list(color[~grey]), lw=0, zorder=3)
    for name, v in named_groups.items():
        sel = [list(sym).index(x) for x in v["members"]]
        cx, cy = xy[sel].mean(axis=0)
        ax.annotate(name, (cx, cy), xytext=(10, 8), textcoords="offset points", fontsize=14, color=v["color"], weight="bold",
                    bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
    for s in ("AAPL",):
        if s in sym:
            i = list(sym).index(s)
            ax.annotate(s, xy[i], xytext=(6, -12), textcoords="offset points", fontsize=12, color=MUTED)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    fig.tight_layout()
    save(fig, "stock_map.png")

    # links growing with the distance (Rips filtration), on the same map
    thresholds = [0.80, 0.95, 1.10]
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.0))
    out["filtration"] = []
    for ax, thr in zip(axes, thresholds):
        A = (D < thr) & ~np.eye(len(cols), dtype=bool)
        ncomp, lab = connected_components(A, directed=False)
        sizes = np.bincount(lab)
        clumped = sizes[lab] >= 2
        ii, jj = np.nonzero(np.triu(A))
        for i, j in zip(ii, jj):
            ax.plot(xy[[i, j], 0], xy[[i, j], 1], color=TEAL, lw=0.7, alpha=0.45, zorder=1)
        ax.scatter(xy[~clumped, 0], xy[~clumped, 1], s=16, color="#c9c9c9", lw=0, zorder=2)
        ax.scatter(xy[clumped, 0], xy[clumped, 1], s=22, color=TEAL, lw=0, zorder=3)
        rho = 1 - thr ** 2 / 2
        ax.set_title(f"distance < {thr:.2f}  (correlation > {rho:.2f})", loc="left", fontsize=15, color=INK)
        ax.text(0.0, -0.06, f"{int((sizes >= 2).sum())} clumps, largest {int(sizes.max())} stocks; {int((~clumped).sum())} alone",
                transform=ax.transAxes, fontsize=13, color=MUTED, va="top")
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        out["filtration"].append({"threshold": thr, "corr": rho, "clumps": int((sizes >= 2).sum()), "largest": int(sizes.max()),
                                  "alone": int((~clumped).sum()), "links": int(len(ii))})
    fig.tight_layout()
    save(fig, "filtration.png")

    # the H0 tree of all the day's stocks, links coloured when both sides are in one HDBSCAN group
    z = linkage(squareform(D, checks=False), "single")
    n = len(cols)
    leaves = {i: {i} for i in range(n)}
    for k, (a, b, _, _) in enumerate(z):
        leaves[n + k] = leaves[int(a)] | leaves[int(b)]
    gcol = {v["label"]: v["color"] for v in named_groups.values()}

    def link_color(k):
        grp = {g[i] for i in leaves[k]}
        if len(grp) == 1 and min(grp) >= 0 and size.get(min(grp), 0) >= 2:
            return gcol.get(min(grp), TEAL)
        return "#bdbdbd"
    fig, ax = plt.subplots(figsize=(14, 4.8))
    dn = dendrogram(z, ax=ax, link_color_func=link_color, no_labels=True)
    for line in ax.collections:
        line.set_linewidth(1.4)
    order = dn["leaves"]
    pos = {leaf: 10 * k + 5 for k, leaf in enumerate(order)}
    for name, v in named_groups.items():
        sel = [list(sym).index(x) for x in v["members"]]
        x = np.mean([pos[i] for i in sel])
        top = max(D[i, j] for i in sel for j in sel if i != j)
        ax.annotate(name, (x, top), xytext=(0, 10), textcoords="offset points", ha="center", fontsize=12, color=v["color"], weight="bold",
                    bbox=dict(fc="white", ec="none", alpha=0.9, pad=1.5), zorder=5)
    ax.set_ylabel("merge distance", fontsize=12, color=MUTED)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", length=0)
    fig.tight_layout()
    save(fig, "tree.png")
    # the first merge
    d = D + np.eye(n) * 9
    i, j = np.unravel_index(np.argmin(d), d.shape)
    out["first_merge"] = [str(sym[i]), str(sym[j]), float(d[i, j])]


def persistence(ctx, t, out):
    """Slide 16 (H0) and slide 33 (H1): real stocks against the same stocks with their links scrambled."""
    from ripser import ripser
    p = ctx.panel
    hist, mkt = p.returns[t - late_day.WINDOW:t], p.market[t - late_day.WINDOW:t]
    ok = np.isfinite(hist).all(axis=0)
    geo = factors.geometry(hist[:, ok], mkt)
    rng = np.random.default_rng(0)
    shuffled = geo.residual.copy()
    for j in range(shuffled.shape[1]):
        shuffled[:, j] = rng.permutation(shuffled[:, j])
    noise = factors.geometry(shuffled + geo.beta[None, :] * mkt[:, None], mkt)
    dg = {k: ripser(g.distance, distance_matrix=True, maxdim=1)["dgms"] for k, g in (("real", geo), ("scrambled", noise))}
    stats = {}
    for dim, name, color, marker, label in ((0, "persistence_h0.png", TEAL, "o", "H0: two clumps merge"),
                                            (1, "persistence_h1.png", ORANGE, "^", "H1: a ring forms, then fills in")):
        fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.9), sharex=True, sharey=True)
        for ax, key, title in zip(axes, ("real", "scrambled"), ("Real stocks", "Same stocks, links scrambled")):
            d = dg[key][dim]
            d = d[np.isfinite(d[:, 1])]
            ax.plot([0, 1.6], [0, 1.6], color=GREY, lw=1)
            ax.scatter(d[:, 0], d[:, 1], s=26, color=color, marker=marker, label=label, zorder=3)
            ax.set_title(title, loc="left", fontsize=18, color=INK, pad=10)
            ax.set_xlabel("birth distance", fontsize=13, color=MUTED)
            ax.set_xlim(-0.03, 1.55); ax.set_ylim(-0.03, 1.55)
            life = d[:, 1] - d[:, 0]
            stats.setdefault(key, {})[f"h{dim}"] = {"count": int(len(d)), "min_death": float(d[:, 1].min()) if len(d) else None,
                                                    "below_1": int((d[:, 1] < 1).sum()), "max_life": float(life.max()) if len(d) else 0.0,
                                                    "median_death": float(np.median(d[:, 1])) if len(d) else None}
        axes[0].set_ylabel("death distance", fontsize=13, color=MUTED)
        axes[0].legend(loc="lower right", fontsize=12, frameon=False)
        fig.tight_layout()
        save(fig, name)
    out["persistence"] = stats


def fair_value_illustration():
    """Slide 3: an ILLUSTRATION (not data) of a price drifting away from an unseen fair value and coming back."""
    rng = np.random.default_rng(3)
    x = np.linspace(0, 10, 400)
    fair = 100 + 0.25 * x + 0.3 * np.sin(x / 1.7)
    dev = 2.0 * np.exp(-((x - 3.0) / 0.7) ** 2) - 1.7 * np.exp(-((x - 7.2) / 0.75) ** 2)
    price = fair + dev + np.convolve(rng.normal(0, 0.12, len(x)), np.ones(8) / 8, mode="same")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.fill_between(x, fair, price, where=price > fair, color=ORANGE, alpha=0.15, lw=0, interpolate=True)
    ax.fill_between(x, fair, price, where=price < fair, color=BLUE, alpha=0.15, lw=0, interpolate=True)
    ax.plot(x, fair, color=GREY, lw=2, ls="--")
    ax.plot(x, price, color=INK, lw=2)
    i, k = int(np.argmax(dev)), int(np.argmin(dev))
    ax.scatter([x[i]], [price[i]], s=70, color=ORANGE, zorder=4)
    ax.scatter([x[k]], [price[k]], s=70, color=BLUE, zorder=4)
    ax.annotate("overhyped: sell", (x[i], price[i]), xytext=(12, 2), textcoords="offset points", color=ORANGE, fontsize=15, weight="bold")
    ax.annotate("undervalued for no reason: buy", (x[k], price[k]), xytext=(0, -12), textcoords="offset points", ha="center", va="top",
                color=BLUE, fontsize=15, weight="bold")
    ax.text(0.2, price[0] + 0.55, "price", color=INK, fontsize=13)
    ax.set_ylim(price.min() - 0.9, price.max() + 0.4)
    ax.text(4.7, fair[188] - 0.55, "fair value (never seen directly)", color=MUTED, fontsize=12, ha="center")
    ax.set_xticks([]); ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("time: minutes to days", color=MUTED, fontsize=13)
    ax.set_title("Illustration", loc="left", fontsize=15, color=MUTED)
    fig.tight_layout()
    save(fig, "fair_value.png")


def coarse_illustration():
    """Slide 8: an ILLUSTRATION (not data) of why a daily view hides a short-lived late push."""
    rng = np.random.default_rng(7)
    x = np.linspace(9.5, 16, 79)
    path = 100 + np.cumsum(rng.normal(0, 0.05, len(x)))
    path -= np.linspace(0, path[-1] - 100.2, len(x))
    late = x >= 15.0
    path[late] += np.linspace(0, 1.1, late.sum())
    x2 = np.linspace(16, 16.5, 6)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(x, path, color=INK, lw=2)
    ax.plot([16, 17.5], [path[-1], path[-1] - 0.55], color=ORANGE, lw=2.2, ls="--")
    ax.axvspan(15.0, 16.0, color=ORANGE, alpha=0.10, lw=0)
    ax.axvspan(16.0, 17.5, color="#2e3e3d", alpha=0.08, lw=0)
    ax.text(15.05, path.min() + 0.05, "late push\n(flow, not news)", fontsize=13, color=ORANGE, va="bottom")
    ax.text(16.1, path[-1] - 0.85, "next morning:\npart of it comes back", fontsize=13, color=ORANGE, va="top")
    ax.scatter([9.5, 16], [path[0], path[-1]], s=70, color=BLUE, zorder=4)
    ax.text(9.55, path[0] + 0.12, "open", fontsize=12, color=BLUE)
    ax.text(15.3, path[-1] + 0.15, "close", fontsize=12, color=BLUE)
    ax.set_xticks([9.5, 12, 15, 16, 17.5], ["9:30", "noon", "3:00", "4:00", "next\nopen"])
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_title("Illustration: one stock, one day", loc="left", fontsize=15, color=MUTED)
    fig.tight_layout()
    save(fig, "coarse.png")


def deciles(ctx, out):
    """Slide 10: late move (market part removed) in tenths, against the move by the next official open (market part
    removed); both measured against the day's average stock, so overnight drift common to all stocks drops out."""
    p = ctx.panel
    fast, _ = late_day.official_outcomes(ctx)
    tonight, _, _ = late_day.earnings_nights(ctx)
    spy_sig = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    late = ctx.signal - ctx.beta * spy_sig[:, None]
    night = fast - ctx.beta * spy_night[:, None]
    L, N = [[] for _ in range(10)], [[] for _ in range(10)]
    for t in ctx.days[ctx.dates < END]:
        ok = np.isfinite(late[t]) & np.isfinite(night[t]) & (ctx.group[t] != signals.NOT_USED) & ~tonight[t]
        s = np.flatnonzero(ok)
        if len(s) < 50:
            continue
        lt, nt = late[t, s] - late[t, s].mean(), night[t, s] - night[t, s].mean()     # against the day's average stock
        b = np.argsort(np.argsort(lt)) * 10 // len(s)
        for k in range(10):
            L[k].extend(lt[b == k]); N[k].extend(nt[b == k])
    lb, nb = [1e4 * np.mean(x) for x in L], [1e4 * np.mean(x) for x in N]
    out["deciles"] = {"late_bps": lb, "next_bps": nb, "comes_back": float(-(nb[9] - nb[0]) / (lb[9] - lb[0]))}


def ring_example(ctx, out):
    """Slide 34: the 6-stock ring of April 10, 2025 (study 54's figure), its correlations for native drawing."""
    p = ctx.panel
    names = ["MRNA", "ADI", "TEL", "ITW", "JNJ", "PFE"]           # order around the loop, as in study 54's figure
    t = int(np.flatnonzero(p.dates == pd.Timestamp("2025-04-10"))[0])
    cols = p.eligible(t)
    geo = factors.geometry(p.returns[t - late_day.WINDOW:t, cols], p.market[t - late_day.WINDOW:t])
    sym = list(np.array(p.symbols)[cols])
    k = [sym.index(s) for s in names]
    C = geo.corr[np.ix_(k, k)]
    sec = {s: p.sectors[list(p.symbols).index(s)] for s in names}
    out["ring"] = {"date": "April 10, 2025", "names": names, "sectors": sec, "corr": np.round(C, 4).tolist(),
                   "birth": ["MRNA", "PFE", float(C[0, 5])], "closing": ["ADI", "PFE", float(C[1, 5])]}


def pca_example(ctx, t, out):
    """December 3 through both halves of the night book (the PCA-half slides and the weights slide).

    Rebuilds that night's two halves exactly as late_day.recommended does, and keeps, for the step-2 stocks, the
    rank, the part the regression explains, the leftover and the position. Loadings are shown as the stock's % move
    on a day the pattern moves one standard deviation (loading x s_k / sqrt(251)); rescaling a column changes
    neither the fit's leftovers nor the hedge."""
    from tdaeq import portfolio, volume
    p, sym = ctx.panel, np.array(ctx.panel.symbols)
    tonight, _, _ = late_day.earnings_nights(ctx)
    mvol, mnear = late_day.late_volume_weight(ctx), late_day.nearest_peer_weight(ctx)
    ok = ((ctx.group[t] != signals.NOT_USED) & np.isfinite(ctx.signal[t]) & np.isfinite(ctx.sigma[t])
          & np.isfinite(ctx.outcome[t]) & ~tonight[t])
    st = np.flatnonzero(ok)
    k = min(15, len(st) // 3)
    X = np.column_stack([np.ones(len(st)), ctx.beta[t, st], ctx.loadings[t, st, :k].astype(float)])
    r = late_day.centred_ranks(ctx.signal[t, st])
    h, e = portfolio.neutral_book(r, X, mvol[t, st] / ctx.sigma[t, st] ** 2)
    okt = ok & (ctx.group[t] >= 0)
    labels, counts = np.unique(ctx.group[t, okt], return_counts=True)
    okt &= np.isin(ctx.group[t], labels[counts >= 2])
    stt = np.flatnonzero(okt)
    rt = late_day.centred_ranks(ctx.signal[t, stt])
    ht, et = portfolio.neutral_book(rt, factors.group_exposures(ctx.group[t, stt], ctx.beta[t, stt]),
                                    mnear[t, stt] * mvol[t, stt] / ctx.sigma[t, stt] ** 2)
    cols = p.eligible(t)
    geo = factors.geometry(p.returns[t - late_day.WINDOW:t, cols], p.market[t - late_day.WINDOW:t])
    s = np.linalg.svd(geo.z, compute_uv=False)
    share = s ** 2 / np.sum(s ** 2)
    sd = s[:k] / np.sqrt(len(geo.z) - 1)
    ip, it = {x: i for i, x in enumerate(sym[st])}, {x: i for i, x in enumerate(sym[stt])}
    rows = {}
    for name in ["MPC", "VLO", "PSX", "MA", "V"]:
        i, j = ip[name], it[name]
        rows[name] = {"beta": float(ctx.beta[t, st[i]]), "loading_1sd_pct": (100 * X[i, 2:6] * sd[:4]).tolist(),
                      "pca": {"r": r[i], "fit": r[i] - e[i], "e": e[i], "h_pct": 100 * h[i]},
                      "tda": {"r": rt[j], "fit": rt[j] - et[j], "e": et[j], "h_pct": 100 * ht[j]}}
    ends = {}
    for c in range(4):
        o = np.argsort(X[:, 2 + c])
        ends[c + 1] = {"low": sym[st][o[:6]].tolist(), "high": sym[st][o[-6:]].tolist()}
    # the two weights for three stocks: a near-twin, the median grouped stock, an ungrouped stock
    vol = volume.load(p)
    late = vol["late"] / vol["shares"]
    L = volume.abnormal(late)
    corr = geo.corr - 2 * np.eye(len(cols))
    ic = {x: i for i, x in enumerate(sym[cols])}
    weights = {}
    for name in ["MPC", "JPM", "NVDA"]:
        g, c = int(np.flatnonzero(sym == name)[0]), ic[name]
        weights[name] = {"nearest": str(sym[cols][corr[c].argmax()]), "rho": float(corr[c].max()), "grouped": bool(ctx.group[t, g] >= 0),
                         "m_near": float(mnear[t, g]), "late_pct": 100 * float(late[t, g]),
                         "usual_pct": 100 * float(np.exp(np.median(np.log(late[t - 20:t, g])))), "L": float(L[t, g]), "m_vol": float(mvol[t, g])}
    out["pca_example"] = {"date": str(p.dates[t].date()), "n_pca": int(len(st)), "n_tda": int(len(stt)), "groups": int(len(np.unique(ctx.group[t, stt]))),
                          "k": int(k), "share": share[:4].tolist(), "share_15": float(share[:15].sum()), "ends": ends, "rows": rows, "weights": weights,
                          "max_exposure": float(np.abs(X.T @ h).max())}


def from_s61(out):
    N = json.loads((S61 / "numbers_200.json").read_text())
    R = json.loads((S61 / "numbers_rest.json").read_text())
    night = pd.read_csv(S61 / "daily_returns.csv", index_col=0, parse_dates=True).fillna(0)
    more = pd.read_csv(S61 / "daily_returns_more.csv", index_col=0, parse_dates=True)
    fast, worked = night["3:50 signal / 3:50 fill"], night["3:50 signal / 3:50-4:00 average fill"]
    nd, day = more["night fast + day | TDA + PCA"], more["day arm | TDA + PCA"]
    out["cum_night"] = {"fast": cum10(fast), "worked": cum10(worked)}
    out["cum_day"] = {"night": cum10(fast), "day": cum10(day), "both": cum10(nd)}
    out["night"] = {k: {a: N["night"][k][a] for a in ("sharpe", "low", "high", "before_2024", "from_2024", "bps_per_day",
                                                      "pct_per_year_10x", "worst_day_pct_10x", "max_drawdown_pct_10x", "break_even_cents")}
                    for k in ("fast", "worked")}
    for k, r in (("fast", fast), ("worked", worked)):
        out["night"][k]["up_days"] = float((r > 0).mean())
        out["night"][k]["profit_musd_10m"] = float(10 * r.sum() * 10)
    out["night"]["last17"] = N["night"]["fast"]["last_17_sessions"]
    out["years"] = {"fast": N["night"]["fast"]["yearly_pct_10x"], "worked": N["night"]["worked"]["yearly_pct_10x"],
                    "night_day": N["night + day"]["fast"]["yearly_pct_10x"]}
    out["profit_night_day_musd"] = float(10 * nd.sum() * 10)
    out["night_day"] = {k: N["night + day"]["fast"][k] for k in ("sharpe", "low", "high", "pct_per_year_10x", "before_2024", "from_2024")}
    out["night_day"]["tda_gain"] = N["night + day"]["fast"]["TDA + PCA minus PCA only"]
    out["night_day"]["corr"] = N["night + day"]["fast"]["correlation night vs day"]
    out["night_day_minus_night"] = N["night + day"]["fast"]["night + day minus night alone"]
    out["day"] = {k: N["day arm"]["TDA + PCA"][k] for k in ("sharpe", "low", "high", "pct_per_year_10x")}
    out["day"]["pca_only"] = N["day arm"]["PCA only"]["sharpe"]
    out["day"]["tda_gain"] = N["day arm"]["TDA + PCA minus PCA only"]
    hb = N["hedges"]["fast"]["books"]
    out["hedges"] = {k: {"sharpe": hb[k]["sharpe"], "pct": hb[k]["pct_per_year_10x"]} for k in hb}
    out["hedge_diffs"] = {k: v for k, v in N["hedges"]["fast"].items() if k != "books"}
    out["hedge_diffs_worked"] = {k: v for k, v in N["hedges"]["worked"].items() if k != "books"}
    out["ladder"] = N["ladder (fast)"]
    out["costs"] = N["night costs"]
    out["tda_vs_pca_worked"] = N["tda_vs_pca_worked"]
    v = N["late-volume effect (bps per dollar, top minus bottom third of late concentration, same move size)"]
    w = R["late-volume effect (bps per dollar, top minus bottom third of late concentration, same move size)"]
    out["volume"] = {"200": {"top": v["top third"]["mean_bps"], "bottom": v["bottom third"]["mean_bps"], "gap": v["all"]},
                     "303": {"top": w["top third"]["mean_bps"], "bottom": w["bottom third"]["mean_bps"], "gap": w["all"]}}
    out["earnings"] = N["earnings calendars"]
    out["rest"] = {"fast": R["night"]["fast"]["sharpe"], "fast_bps": R["night"]["fast"]["bps_per_day"],
                   "book_minus_pca": R["hedges"]["fast"]["the book minus PCA alone"],
                   "local_same": R["hedges"]["fast"]["per-stock peers on TDA's stocks + PCA minus the book"]}
    # S&P 500 (SPY) over the same window, for the Sharpe yardstick
    return N


def from_s62(out):
    """Night + day after costs (study 62, same window as study 61). % a year at 10x compounded, as on every slide."""
    rep = json.loads((S62 / "report.json").read_text())
    nets = pd.read_csv(S62 / "daily_net_returns.csv", index_col=0, parse_dates=True)
    cagr = lambda col: evaluate.performance(10 * nets[col].to_numpy())["cagr_pct"]
    books = {"night fast + day": "night fast + day | TDA + PCA", "night fast": "night fast | TDA + PCA",
             "night worked + day": "night worked + day | TDA + PCA", "night worked": "night worked | TDA + PCA", "day arm": "day arm | TDA + PCA"}
    out["costs_nd"] = {}
    for name, key in books.items():
        b = rep["books"][key]
        out["costs_nd"][name] = {"gross": b["gross_sharpe"], "traded": b["traded_per_day"], "gross_bps": b["gross_bps_per_day"]}
        for fill in ("midpoint", "effective spread", "cross the spread"):
            out["costs_nd"][name][fill] = {**{k: b[fill][k] for k in ("net_sharpe", "low", "high", "net_bps_per_day", "cost_bps_per_day", "from_2024")},
                                           "pct": cagr(f"{key} | {fill}")}
    t = rep["tests"]
    out["costs_nd"]["day_added"] = t["fast, effective spread: night + day minus night alone"]
    out["costs_nd"]["day_added_worked"] = t["worked, effective spread: night + day minus night alone"]
    out["costs_nd"]["tda_gain"] = t["fast, effective spread: night + day, TDA + PCA minus PCA only"]
    print("costs, night + day", json.dumps({k: (v if not isinstance(v, dict) else {a: (round(b, 2) if not isinstance(b, dict) else
          {c: round(d, 2) for c, d in b.items()}) for a, b in v.items()}) for k, v in out["costs_nd"].items()}, indent=1))


def bootstrap(out, first):
    """How the 95% intervals are made (evaluate.block_resamples: 60-day blocks, seed 0), shown on two examples.
    1. The first try's Sharpe: 1,000 re-runs from 60-day blocks, and the same with single days.
    2. Night + day, TDA + PCA minus PCA only: 2,000 re-runs on the same days for both (study 61's diff_test),
       and the same with each book re-run on its own days."""
    ratio = lambda x: x.mean(axis=1) / x.std(axis=1, ddof=1) * np.sqrt(252)
    hist = lambda v, lo, hi, step: np.histogram(v, bins=np.round(np.arange(lo, hi + step / 2, step), 3))[0].tolist()
    r = first.to_numpy()
    rows = evaluate.block_resamples(len(r), 60, 1000, 0)
    sh = ratio(r[rows])
    one = ratio(r[np.random.default_rng(0).integers(len(r), size=(1000, len(r)))])
    est, lo, hi = evaluate.sharpe_ci(r)
    starts = rows[0, ::60] / len(r)                     # where each block of the first re-run starts, as a share of history
    out["boot_first"] = {"days": len(r), "blocks": int(np.ceil(len(r) / 60)), "start": str(first.index[0].date()), "end": str(first.index[-1].date()),
                         "sharpe": est, "low": lo, "high": hi, "single_low": float(np.quantile(one, 0.025)), "single_high": float(np.quantile(one, 0.975)),
                         "lo": -1.8, "step": 0.1, "counts": hist(sh, -1.8, 2.4, 0.1), "starts": starts.tolist(),
                         "years": [float((first.index < pd.Timestamp(f"{y}-01-01")).mean()) for y in (2018, 2020, 2022, 2024, 2026)]}
    more = pd.read_csv(S61 / "daily_returns_more.csv", index_col=0, parse_dates=True)
    a, b = more["night fast + day | TDA + PCA"].to_numpy(), more["night fast + day | PCA only"].to_numpy()
    rows = evaluate.block_resamples(len(a), 60, 2000, 0)
    paired = ratio(a[rows]) - ratio(b[rows])
    apart = ratio(a[rows]) - ratio(b[evaluate.block_resamples(len(a), 60, 2000, 1)])
    out["boot_pair"] = {"days": len(a), "diff": evaluate.sharpe(a) - evaluate.sharpe(b), "corr": float(np.corrcoef(a, b)[0, 1]),
                        "low": float(np.quantile(paired, 0.025)), "high": float(np.quantile(paired, 0.975)),
                        "apart_low": float(np.quantile(apart, 0.025)), "apart_high": float(np.quantile(apart, 0.975)),
                        "lo": -1.6, "step": 0.1, "paired": hist(paired, -1.6, 2.6, 0.1), "apart": hist(apart, -1.6, 2.6, 0.1),
                        "starts": (rows[0, ::60] / len(a)).tolist(),
                        "years": [float((more.index < pd.Timestamp(f"{y}-01-01")).mean()) for y in (2018, 2020, 2022, 2024, 2026)]}
    print("bootstrap", {k: round(v, 3) for k, v in out["boot_first"].items() if isinstance(v, float)},
          {k: round(v, 3) for k, v in out["boot_pair"].items() if isinstance(v, float)})


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p = ctx.panel
    t = int(np.flatnonzero(p.dates == LAST)[0])
    out = {"picture_date": str(LAST.date())}
    spy = pd.Series(np.expm1(p.market), index=p.dates)
    spy = spy[(spy.index >= pd.Timestamp("2017-02-02")) & (spy.index < END)]
    out["spy_sharpe"] = evaluate.sharpe(spy.to_numpy())
    out["aapl"] = json.loads((OLD / "data_story.json").read_text())["intuition"]["aapl_day"]
    out["aapl"]["beta_fit"] = json.loads((OLD / "data_story.json").read_text())["intuition"]["aapl_reg"]["beta"]

    geo, cols = market_pictures(ctx, t, out)
    stock_map(ctx, t, geo, cols, out)
    persistence(ctx, t, out)
    fair_value_illustration()
    coarse_illustration()
    deciles(ctx, out)
    ring_example(ctx, out)
    pca_example(ctx, t, out)

    # the first test (October 2026): residual reversal against SPY + 3 PCA factors, close to close, 200 stocks
    f = pd.read_csv(ROOT / "_archive/equity_v1/experiments/equity_expanded_pca_reversal/daily_gross_returns.csv", parse_dates=["date"])
    f = f[(f.universe == "expanded200") & (f.window == 120) & (f.model == "SPY_PCA3")].set_index("date").sort_index()
    r = f.gross_return
    out["first_test"] = {**cum10(r), "sharpe": evaluate.sharpe(r.to_numpy()), "bps_per_day": 1e4 * float(r.mean()),
                         "pct_per_year_10x": float(r.mean() * 252 * 10 * 100), "start": str(r.index[0].date()), "end": str(r.index[-1].date())}
    # the random-groups test (study 19, first version of the late-day book, old data)
    sh = pd.read_csv(ROOT / "equity/results/s19_grouping_checks/shuffles.csv")
    ref = pd.read_csv(ROOT / "equity/results/s19_grouping_checks/reference_books.csv").set_index("book")["all"]
    within = sh[sh.shuffle == "within sector"]["all"].to_numpy()
    edges = np.round(np.arange(0.8, 2.41, 0.1), 2)
    counts, _ = np.histogram(within, bins=edges)
    out["random_groups"] = {"bins": [f"{a:.1f}" for a in edges[:-1]], "counts": counts.tolist(), "median": float(np.median(within)),
                            "max": float(within.max()), "n": int(len(within)), "tda": float(ref["TDA peer groups (current)"]),
                            "sectors": float(ref["Sectors"])}
    from_s61(out)
    from_s62(out)
    bootstrap(out, r)
    (OUT / "data.json").write_text(json.dumps(out, indent=1, default=float))
    show = {k: v for k, v in out.items() if k not in ("aapl_moves", "cum_night", "cum_day", "first_test", "costs", "earnings", "costs_nd", "boot_first", "boot_pair",
                                                         "hedge_diffs", "hedge_diffs_worked")}
    print(json.dumps(show, indent=1, default=lambda z: round(float(z), 3))[:9000])
    print("first test", {k: out["first_test"][k] for k in ("sharpe", "bps_per_day", "pct_per_year_10x", "start", "end", "final")})


if __name__ == "__main__":
    main()
