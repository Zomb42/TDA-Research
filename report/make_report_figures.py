"""Figures for the report (report.md -> report.pdf). Vector PDFs in paper style (Computer Modern, 9 pt, 6.5 in wide).

Numbers come from the same sources as the slides:
  equity/results/s61_final_numbers   daily series and numbers_200.json (entries 2017-02-02 to 2026-12-03)
  equity/results/s62_night_day_costs night + day after costs
  equity/results/s31_best_book       the TDA-share curve (an earlier version of the book, data to November 9)
  equity/results/s19_grouping_checks random groupings (the first version of the book)
  presentation/figures/master/data.json  deciles, the bootstrap examples, the late-volume thirds, the ring
Pictures of the market use the 252 trading days before December 3, 2026, as on the slides.

    /Users/derickshi/anaconda3/envs/tda/bin/python report/make_report_figures.py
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

from tdaeq import factors, late_day

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)
RES = ROOT / "equity/results"
S61, S62 = RES / "s61_final_numbers", RES / "s62_night_day_costs"
DECK = json.loads((ROOT / "presentation/figures/master/data.json").read_text())
LAST = pd.Timestamp("2026-12-03")

INK, MUTED, GRID = "#222222", "#6b6b6b", "#e6e6e6"
BLUE, ORANGE, TEAL, GREY, LIGHT, DARK, PURPLE = "#257de0", "#f47230", "#0f766e", "#a8a8a8", "#d9d9d9", "#15302e", "#8e44ad"
NAMED = [("Refiners", ["MPC", "PSX", "VLO"], ORANGE), ("Large banks", ["JPM", "BAC", "WFC", "C"], BLUE),
         ("Chip equipment", ["AMAT", "KLAC", "LRCX"], TEAL), ("Card networks", ["MA", "V"], PURPLE),
         ("Utilities", ["AEP", "DUK", "SO"], "#c08a00")]
W = 6.5
plt.rcParams.update({"font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm", "axes.unicode_minus": False,
                     "axes.formatter.use_mathtext": True, "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
                     "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "pdf.fonttype": 42, "axes.grid": False, "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white"})


def num(v, signed=False):
    """A number in math mode, so a negative sign prints as a true minus."""
    return f"${v:+.2f}$" if signed else f"${v:.2f}$"


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("wrote", name)


def panel_label(ax, s):
    ax.set_title(s, loc="left", fontsize=9, color=INK)


def cum10(r):
    """Total gain at 10x leverage, % of capital, not reinvested."""
    return (10 * r).cumsum() * 100


def year_axis(ax, index):
    years = sorted({d.year for d in index})
    ticks = [index[index.year == y][0] for y in years if y % 2 == 1 or y == years[0]]
    ax.set_xticks(ticks, [str(d.year) for d in ticks])


# ---------------------------------------------------------------------------------------------- Section 4
def groups_figure(ctx, t):
    p = ctx.panel
    col = {s: i for i, s in enumerate(p.symbols)}
    groups = [("(a) Oil refiners", ["MPC", "PSX", "VLO"]), ("(b) Large banks", ["JPM", "BAC", "WFC"]),
              ("(c) Chip equipment", ["AMAT", "KLAC", "LRCX"]), ("(d) One from each group", ["MPC", "JPM", "AMAT"])]
    fig, axes = plt.subplots(2, 2, figsize=(W, 3.3), sharex=True, sharey=True)
    for ax, (name, names) in zip(axes.flat, groups):
        res = []
        for x in names:
            j = col[x]
            beta = np.polyfit(p.market[t - 504:t - 252], p.returns[t - 504:t - 252, j], 1)[0]   # beta from the year before
            res.append(p.returns[t - 252:t, j] - beta * p.market[t - 252:t])
        for k, x in enumerate(names):
            ax.plot(np.cumsum(res[k]) * 100, color=(BLUE, ORANGE, TEAL)[k], lw=0.9, label=x)
        ax.axhline(0, color=GREY, lw=0.5)
        c = np.corrcoef(np.array(res))
        panel_label(ax, f"{name}: mean correlation {num(np.mean([c[0, 1], c[0, 2], c[1, 2]]))}")
        ax.legend(frameon=False, fontsize=7.5, loc="upper left", ncol=3, handlelength=1.4, columnspacing=1.0, borderaxespad=0.2)
    ax.set_ylim(-40, 125)                                       # head room above the lines for the legend
    for ax in axes[1]:
        ax.set_xticks([0, 125, 251], [p.dates[t - 252].strftime("%b %Y"), p.dates[t - 127].strftime("%b %Y"), p.dates[t - 1].strftime("%b %Y")])
        for lab, ha in zip(ax.get_xticklabels(), ("left", "center", "right")):
            lab.set_ha(ha)
    for ax in axes[:, 0]:
        ax.set_ylabel("cumulative %")
    fig.tight_layout(h_pad=0.8, w_pad=1.2)
    save(fig, "fig_groups.pdf")


# ---------------------------------------------------------------------------------------------- Section 5
def inference_figure():
    f = pd.read_csv(ROOT / "_archive/equity_v1/experiments/equity_expanded_pca_reversal/daily_gross_returns.csv", parse_dates=["date"])
    f = f[(f.universe == "expanded200") & (f.window == 120) & (f.model == "SPY_PCA3")].set_index("date").sort_index()
    B, P = DECK["boot_first"], DECK["boot_pair"]
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.1), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axes[0]
    c = cum10(f.gross_return)
    ax.plot(c.index, c.values, color=GREY, lw=0.8)
    ax.axhline(0, color=MUTED, lw=0.4)
    year_axis(ax, c.index)
    ax.set_ylabel(r"total gain at 10$\times$ (%)")
    panel_label(ax, "(a) First attempt: daily residual reversal")

    def hist(ax, counts, lo, step, low, high, color, label=None, fill=True):
        edges = lo + step * np.arange(len(counts) + 1)
        mids = (edges[:-1] + edges[1:]) / 2
        inside = (mids >= low) & (mids <= high)
        if fill:
            ax.bar(mids[inside], np.array(counts)[inside], width=step * 0.92, color=color, lw=0, label=label)
            ax.bar(mids[~inside], np.array(counts)[~inside], width=step * 0.92, color=LIGHT, lw=0)
        else:
            ax.step(edges[:-1], counts, where="post", color=color, lw=0.9, label=label)
    ax = axes[1]
    hist(ax, B["counts"], B["lo"], B["step"], B["low"], B["high"], TEAL)
    ax.axvline(0, color=ORANGE, lw=0.8, ls="--")
    y = max(B["counts"]) * 1.14                                  # above the tallest bar, so the range line crosses none
    ax.set_ylim(0, max(B["counts"]) * 1.24)
    ax.plot([B["single_low"], B["single_high"]], [y, y], color=MUTED, lw=1.2)
    ax.text(B["single_high"] + 0.08, y, "single\ndays", fontsize=7, color=MUTED, ha="left", va="center")
    ax.set_xlabel("Sharpe ratio of each resample")
    ax.set_ylabel("resamples (of 1,000)")
    panel_label(ax, "(b) First attempt: 60-day blocks")
    fig.tight_layout(w_pad=0.8)
    save(fig, "fig_inference.pdf")
    # the paired comparison, shown in Section 11 once both books are known
    fig, ax = plt.subplots(figsize=(3.8, 2.0))
    hist(ax, P["paired"], P["lo"], P["step"], P["low"], P["high"], TEAL, "same days")
    hist(ax, P["apart"], P["lo"], P["step"], P["apart_low"], P["apart_high"], MUTED, "own days", fill=False)
    ax.axvline(0, color=ORANGE, lw=0.8, ls="--")
    ax.set_xlabel("difference in Sharpe ratio")
    ax.set_ylabel("resamples (of 2,000)")
    ax.legend(frameon=False, loc="upper right", fontsize=7)
    save(fig, "fig_paired.pdf")


# ---------------------------------------------------------------------------------------------- Section 6
def late_figure():
    rng = np.random.default_rng(7)                                   # the slides' illustration, same seed
    x = np.linspace(9.5, 16, 79)
    path = 100 + np.cumsum(rng.normal(0, 0.05, len(x)))
    path -= np.linspace(0, path[-1] - 100.2, len(x))
    late = x >= 15.0
    path[late] += np.linspace(0, 1.1, late.sum())
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.1), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axes[0]
    ax.plot(x, path, color=INK, lw=0.9)
    ax.plot([16, 17.5], [path[-1], path[-1] - 0.55], color=ORANGE, lw=1.0, ls="--")
    ax.axvspan(15.0, 16.0, color=ORANGE, alpha=0.10, lw=0)
    ax.axvspan(16.0, 17.5, color=DARK, alpha=0.07, lw=0)
    ax.text(15.05, path.min() + 0.02, "late push\n(flow, not news)", fontsize=7, color=ORANGE, va="bottom")
    ax.text(16.08, path[-1] - 0.7, "next open:\npartial\nreversal", fontsize=7, color=ORANGE, va="top")
    ax.set_xticks([9.5, 12, 15, 16, 17.5], ["9:30", "noon", "3:00", "4:00", "next\nopen"])
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    panel_label(ax, "(a) Illustration: one stock, one day")
    ax = axes[1]
    d = DECK["deciles"]
    ax.bar(np.arange(1, 11), d["next_bps"], color=[BLUE if v > 0 else ORANGE for v in d["next_bps"]], width=0.72, lw=0)
    ax.axhline(0, color=MUTED, lw=0.5)
    ax.set_xticks(range(1, 11))
    ax.set_xlabel("late-move decile (1 = fell most)")
    ax.set_ylabel("move by the next open (bps)")
    panel_label(ax, "(b) The late move partly reverses")
    fig.tight_layout(w_pad=1.0)
    save(fig, "fig_late.pdf")


# ---------------------------------------------------------------------------------------------- Section 7
def topology_figures(ctx, t):
    from ripser import ripser
    from sklearn.manifold import MDS
    p = ctx.panel
    cols = p.eligible(t)
    sym = np.array(p.symbols)[cols]
    geo = factors.geometry(p.returns[t - 252:t, cols], p.market[t - 252:t])
    D = geo.distance.copy()
    np.fill_diagonal(D, 0)
    try:
        xy = MDS(n_components=2, dissimilarity="precomputed", random_state=0, n_init=4, normalized_stress="auto").fit_transform(D)
    except TypeError:
        xy = MDS(n_components=2, metric="precomputed", random_state=0, n_init=4).fit_transform(D)
    g = ctx.group[t, cols]
    labels, counts = np.unique(g[g >= 0], return_counts=True)
    size = dict(zip(labels, counts))
    named = {}
    for name, members, c in NAMED:
        idx = [list(sym).index(x) for x in members if x in sym]
        lab = [g[i] for i in idx if g[i] >= 0]
        if lab:
            gl = max(set(lab), key=lab.count)
            named[name] = {"label": gl, "members": np.flatnonzero(g == gl), "color": c}
    # the filtration on a 2-D map of the stocks
    fig, axes = plt.subplots(1, 3, figsize=(W, 2.35))
    for ax, (thr, tag) in zip(axes, ((0.80, "(a)"), (0.95, "(b)"), (1.10, "(c)"))):
        A = (D < thr) & ~np.eye(len(cols), dtype=bool)
        _, lab = connected_components(A, directed=False)
        sizes = np.bincount(lab)
        clumped = sizes[lab] >= 2
        for i, j in zip(*np.nonzero(np.triu(A))):
            ax.plot(xy[[i, j], 0], xy[[i, j], 1], color=TEAL, lw=0.3, alpha=0.45, zorder=1)
        ax.scatter(xy[~clumped, 0], xy[~clumped, 1], s=4, color="#bdbdbd", lw=0, zorder=2)
        ax.scatter(xy[clumped, 0], xy[clumped, 1], s=5, color=TEAL, lw=0, zorder=3)
        panel_label(ax, f"{tag} $d < {thr:.2f}$  ($\\rho > {1 - thr ** 2 / 2:.2f}$)")
        ax.text(0, -0.04, f"{int((sizes >= 2).sum())} clusters, largest {int(sizes.max())}; {int((~clumped).sum())} isolated",
                transform=ax.transAxes, fontsize=7, color=MUTED, va="top")
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.tight_layout(w_pad=0.5)
    save(fig, "fig_filtration.pdf")
    # the H0 tree, links coloured when both sides are in one HDBSCAN group
    z = linkage(squareform(D, checks=False), "single")
    n = len(cols)
    leaves = {i: {i} for i in range(n)}
    for k, (a, b, _, _) in enumerate(z):
        leaves[n + k] = leaves[int(a)] | leaves[int(b)]
    gcol = {v["label"]: v["color"] for v in named.values()}

    def link_color(k):
        grp = {g[i] for i in leaves[k]}
        if len(grp) == 1 and min(grp) >= 0 and size.get(min(grp), 0) >= 2:
            return gcol.get(min(grp), TEAL)
        return "#c4c4c4"
    fig, ax = plt.subplots(figsize=(W, 2.2))
    dn = dendrogram(z, ax=ax, link_color_func=link_color, no_labels=True)
    for line in ax.collections:
        line.set_linewidth(0.6)
    pos = {leaf: 10 * k + 5 for k, leaf in enumerate(dn["leaves"])}
    for name, v in named.items():
        sel = v["members"]
        top = max(D[i, j] for i in sel for j in sel if i != j)
        ax.annotate(name, (np.mean([pos[i] for i in sel]), top), xytext=(0, 5), textcoords="offset points", ha="center",
                    fontsize=7, color=v["color"], bbox=dict(fc="white", ec="none", alpha=0.9, pad=0.8), zorder=5)
    ax.set_ylabel("merge distance $d$")
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", length=0)
    save(fig, "fig_tree.pdf")
    # persistence diagrams, real against scrambled (each stock's history shuffled in time), as on the slides
    rng = np.random.default_rng(0)
    hist, mkt = p.returns[t - 252:t], p.market[t - 252:t]
    ok = np.isfinite(hist).all(axis=0)
    real = factors.geometry(hist[:, ok], mkt)
    shuffled = real.residual.copy()
    for j in range(shuffled.shape[1]):
        shuffled[:, j] = rng.permutation(shuffled[:, j])
    noise = factors.geometry(shuffled + real.beta[None, :] * mkt[:, None], mkt)
    dg = {k: ripser(v.distance, distance_matrix=True, maxdim=1)["dgms"] for k, v in (("real", real), ("scrambled", noise))}
    fig, axes = plt.subplots(1, 4, figsize=(W, 1.85), sharex=True, sharey=True)
    for ax, (dim, key, tag) in zip(axes, ((0, "real", "(a) H0, real"), (0, "scrambled", "(b) H0, shuffled"),
                                          (1, "real", "(c) H1, real"), (1, "scrambled", "(d) H1, shuffled"))):
        d = dg[key][dim]
        d = d[np.isfinite(d[:, 1])]
        ax.plot([0, 1.6], [0, 1.6], color=GREY, lw=0.5)
        ax.scatter(d[:, 0], d[:, 1], s=4, color=TEAL if dim == 0 else ORANGE, marker="o" if dim == 0 else "^", lw=0, zorder=3)
        ax.set_xlim(-0.03, 1.55); ax.set_ylim(-0.03, 1.55)
        ax.set_aspect("equal")
        panel_label(ax, tag)
        ax.set_xlabel("birth")
    axes[0].set_ylabel("death")
    fig.tight_layout(w_pad=0.4)
    save(fig, "fig_persistence.pdf")


def random_groups_figure():
    sh = pd.read_csv(RES / "s19_grouping_checks/shuffles.csv")
    ref = pd.read_csv(RES / "s19_grouping_checks/reference_books.csv").set_index("book")["all"]
    within = sh[sh.shuffle == "within sector"]["all"].to_numpy()
    fig, ax = plt.subplots(figsize=(3.6, 1.9))
    ax.hist(within, bins=np.arange(1.2, 2.45, 0.05), color=LIGHT, lw=0)
    for v, c, lab in ((ref["Sectors"], ORANGE, "sectors"), (ref["TDA peer groups (current)"], TEAL, "TDA groups")):
        ax.axvline(v, color=c, lw=1.1)
        left = lab == "TDA groups"
        ax.text(v, ax.get_ylim()[1] * 0.98, f" {lab} {v:.2f}" if left else f"{lab} {v:.2f} ", color=c, fontsize=7, va="top", ha="left" if left else "right")
    ax.set_xlabel("Sharpe ratio of the hedged book")
    ax.set_ylabel("random groupings")
    save(fig, "fig_random_groups.pdf")


def share_figure():
    r = json.loads((RES / "s31_best_book/report.json").read_text())
    fig, ax = plt.subplots(figsize=(3.6, 1.9))
    for key, color, lab in (("fast", TEAL, "filled at 3:50"), ("ten minutes", BLUE, "filled 3:40-3:50")):
        sw = r[key]["sweep"]
        xs = sorted(int(k.split()[-1].rstrip("%")) for k in sw)
        ax.plot(xs, [sw[f"TDA share {x}%"]["sharpe"] for x in xs], color=color, lw=1.0, marker="o", ms=2.5, label=lab)
    ax.axvline(50, color=GREY, lw=0.6, ls="--")
    ax.text(51, ax.get_ylim()[0] + 0.05, "the book: 50/50", fontsize=7, color=MUTED, va="bottom")
    ax.set_xlabel("TDA share of the blend (%)")
    ax.set_ylabel("Sharpe ratio")
    ax.legend(frameon=False, loc="lower left", fontsize=7)
    save(fig, "fig_share.pdf")


# ---------------------------------------------------------------------------------------------- Sections 9-12
def night_figures():
    night = pd.read_csv(S61 / "daily_returns.csv", index_col=0, parse_dates=True).fillna(0)
    N = json.loads((S61 / "numbers_200.json").read_text())
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.3), gridspec_kw={"width_ratios": [1, 1.1]})
    ax = axes[0]
    for col, c, lab in (("3:50 signal / 3:50 fill", TEAL, "fast (3:50 price)"), ("3:50 signal / 3:50-4:00 average fill", BLUE, "worked (3:50 to 4:00)")):
        s = cum10(night[col])
        ax.plot(s.index, s.values, color=c, lw=0.9, label=lab)
    year_axis(ax, night.index)
    ax.set_ylabel(r"gain at 10$\times$ (%)")
    ax.legend(frameon=False, loc="lower right")
    panel_label(ax, "(a) The night book")
    ax = axes[1]
    hb = N["hedges"]["fast"]["books"]
    rows = [("market only", "market only, TDA's stocks", GREY), ("H0 tree, one cut", "H0 tree, one cut", GREY),
            ("sectors", "sectors, TDA's stocks", GREY), ("average linkage", "plain clustering, matched count", GREY),
            ("TDA groups", "TDA groups", TEAL), ("PCA, 15 factors", "PCA 15", BLUE), ("per-stock peers", "per-stock peers", GREY),
            ("average linkage + PCA", "plain matched + PCA", GREY), ("per-stock peers + PCA", "per-stock peers + PCA", GREY),
            ("TDA + PCA (the book)", "TDA + PCA (the book)", DARK)]
    vals = [hb[k]["sharpe"] for _, k, _ in rows]
    ax.barh(range(len(rows)), vals, color=[c for _, _, c in rows], height=0.65, lw=0)
    for i, v in enumerate(vals):
        ax.text(v + 0.05, i, f"{v:.2f}", va="center", fontsize=7)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 5.6)
    ax.set_xlabel("Sharpe ratio, filled at 3:50")
    panel_label(ax, "(b) Same signal, different hedges")
    fig.tight_layout(w_pad=1.0)
    save(fig, "fig_night.pdf")


def volume_figure():
    V = DECK["volume"]
    fig, ax = plt.subplots(figsize=(3.4, 1.9))
    x = np.arange(2)
    ax.bar(x - 0.18, [V["200"]["bottom"], V["303"]["bottom"]], 0.34, color=GREY, lw=0, label="quiet last hour (bottom tercile)")
    ax.bar(x + 0.18, [V["200"]["top"], V["303"]["top"]], 0.34, color=TEAL, lw=0, label="concentrated last hour (top tercile)")
    for i, k in enumerate(("200", "303")):
        for dx, v in ((-0.18, V[k]["bottom"]), (0.18, V[k]["top"])):
            ax.text(i + dx, v + 0.05, f"{v:.2f}", ha="center", fontsize=7)
    ax.set_xticks(x, ["the 200 (the book)", "303 other S&P 500 stocks"])
    ax.set_ylabel("reversal by the next open\n(bps per \\$1 held)")
    ax.set_ylim(0, 3.9)
    ax.legend(frameon=False, loc="upper left", fontsize=7)
    save(fig, "fig_volume.pdf")


def night_day_figure():
    night = pd.read_csv(S61 / "daily_returns.csv", index_col=0, parse_dates=True).fillna(0)
    more = pd.read_csv(S61 / "daily_returns_more.csv", index_col=0, parse_dates=True)
    N = json.loads((S61 / "numbers_200.json").read_text())
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.3), gridspec_kw={"width_ratios": [1, 1.25]})
    ax = axes[0]
    for s, c, lab in ((more["night fast + day | TDA + PCA"], DARK, "night + day"), (night["3:50 signal / 3:50 fill"], TEAL, "night"),
                      (more["day arm | TDA + PCA"], ORANGE, "day")):
        v = cum10(s)
        ax.plot(v.index, v.values, color=c, lw=0.9, label=lab)
    year_axis(ax, night.index)
    ax.set_ylabel(r"gain at 10$\times$ (%)")
    ax.legend(frameon=False, loc="upper left")
    panel_label(ax, "(a) Two nearly uncorrelated arms")
    ax = axes[1]
    yn, ynd = N["night"]["fast"]["yearly_pct_10x"], N["night + day"]["fast"]["yearly_pct_10x"]
    yrs = sorted(yn, key=int)
    x = np.arange(len(yrs))
    ax.bar(x - 0.2, [yn[y] for y in yrs], 0.38, color=TEAL, lw=0, label="night")
    ax.bar(x + 0.2, [ynd[y] for y in yrs], 0.38, color=DARK, lw=0, label="night + day")
    ax.set_xticks(x, [y[2:] if y != "2026" else "26*" for y in yrs])
    ax.set_xlabel("year (2017 from Feb. 2; *2026 to Dec. 3)")
    ax.set_ylabel(r"gain in the year at 10$\times$ (%)")
    ax.legend(frameon=False, loc="upper right")
    panel_label(ax, "(b) Every year positive")
    fig.tight_layout(w_pad=1.0)
    save(fig, "fig_nightday.pdf")


def costs_figure():
    rep = json.loads((S62 / "report.json").read_text())["books"]
    cats = ["before costs", "fee only\n(midpoint)", "effective\nspread", "quoted\nspread"]
    val = lambda b: [b["gross_sharpe"], b["midpoint"]["net_sharpe"], b["effective spread"]["net_sharpe"], b["cross the spread"]["net_sharpe"]]
    a, b = val(rep["night fast + day | TDA + PCA"]), val(rep["night fast | TDA + PCA"])
    fig, ax = plt.subplots(figsize=(3.9, 2.1))
    x = np.arange(4)
    ax.bar(x - 0.19, a, 0.36, color=DARK, lw=0, label="night + day")
    ax.bar(x + 0.19, b, 0.36, color=TEAL, lw=0, label="night alone")
    for i in range(4):
        for dx, v in ((-0.19, a[i]), (0.19, b[i])):
            ax.text(i + dx, v + (0.12 if v >= 0 else -0.12), num(v), ha="center", va="bottom" if v >= 0 else "top", fontsize=6.5)
    ax.axhline(0, color=MUTED, lw=0.5)
    ax.set_xticks(x, cats, fontsize=7.5)
    ax.set_ylabel("Sharpe ratio, filled at 3:50")
    ax.set_ylim(-3.2, 6.2)
    ax.legend(frameon=False, loc="upper right", fontsize=7)
    save(fig, "fig_costs.pdf")


# ---------------------------------------------------------------------------------------------- Section 13
def ring_figure():
    RG = DECK["ring"]
    C = np.array(RG["corr"])
    sec_color = {"Health Care": TEAL, "Information Technology": BLUE, "Industrials": PURPLE}
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.5), gridspec_kw={"width_ratios": [1, 1.2]})
    ax = axes[0]
    ang = np.deg2rad(90 - 60 * np.arange(6))
    pos = np.c_[np.cos(ang), np.sin(ang)]
    for k in range(6):
        j = (k + 1) % 6
        birth = k == 5
        ax.plot(*pos[[k, j]].T, color=ORANGE if birth else "#9a9a9a", lw=2.2 if birth else 1.0, zorder=1)
        mid = (pos[k] + pos[j]) / 2 * 1.22
        ax.text(*mid, f"{C[k, j]:.2f}", ha="center", va="center", fontsize=7, color=ORANGE if birth else MUTED)
    a, b = RG["names"].index(RG["closing"][0]), RG["names"].index(RG["closing"][1])
    ax.plot(*pos[[a, b]].T, color=DARK, lw=1.0, ls="--", zorder=1)
    ax.text(0, (pos[a, 1] + pos[b, 1]) / 2 + 0.08, f"{C[a, b]:.2f}", ha="center", fontsize=7, color=DARK)
    for k, nm in enumerate(RG["names"]):
        ax.scatter(*pos[k], s=360, color=sec_color.get(RG["sectors"][nm], GREY), zorder=3, lw=0)
        ax.text(*pos[k], nm, ha="center", va="center", fontsize=5.5, color="white", zorder=4)
    ax.set_xlim(-1.45, 1.45); ax.set_ylim(-1.35, 1.35)
    ax.set_aspect("equal"); ax.axis("off")
    panel_label(ax, f"(a) A ring, {RG['date']}")
    ax = axes[1]
    x = np.arange(2)
    v200, v303 = [3.92, 2.95], [-3.24, 1.12]                     # NUMBERS.md section 10 (studies 53-56)
    ax.bar(x - 0.18, v200, 0.34, color=TEAL, lw=0, label="the 200 (where found)")
    ax.bar(x + 0.18, v303, 0.34, color=GREY, lw=0, label="303 new stocks (the check)")
    for i in range(2):
        for dx, v in ((-0.18, v200[i]), (0.18, v303[i])):
            ax.text(i + dx, v + (0.15 if v >= 0 else -0.15), num(v, True), ha="center", va="bottom" if v >= 0 else "top", fontsize=7)
    ax.axhline(0, color=MUTED, lw=0.5)
    ax.set_xticks(x, ["extra volume effect\non ring stocks", "closing-link stocks\nreverse more"], fontsize=7.5)
    ax.set_ylabel("extra reversal (bps per \\$1)")
    ax.set_ylim(-4.6, 5.2)
    ax.legend(frameon=False, loc="lower right", fontsize=7)
    panel_label(ax, "(b) Ring return effects, found and checked")
    fig.tight_layout(w_pad=1.0)
    save(fig, "fig_ring.pdf")


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    t = int(np.flatnonzero(ctx.panel.dates == LAST)[0])
    groups_figure(ctx, t)
    inference_figure()
    late_figure()
    topology_figures(ctx, t)
    random_groups_figure()
    share_figure()
    night_figures()
    volume_figure()
    night_day_figure()
    costs_figure()
    ring_figure()


if __name__ == "__main__":
    main()
