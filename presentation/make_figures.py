"""Figures and numbers for the December 4 talk (TDA_equity_talk.pptx).

Writes figures/*.png (pictures) and figures/data.json (series for the native charts and every number
quoted on the slides that is not already in equity/RESULTS.md).

    /Users/derickshi/anaconda3/envs/tda/bin/python presentation/make_figures.py
"""
import dataclasses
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
from scipy.spatial.distance import squareform

from tdaeq import data, evaluate, factors, late_day, plots, signals
from s28_plain_blend import nearest_weight

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)
INK, MUTED, GRID = "#222222", "#6b6b6b", "#e6e6e6"
BLUE, ORANGE, TEAL, GREY = "#257de0", "#f47230", "#0f766e", "#b5b5b5"
GROUP_COLORS = ["#257de0", "#f47230", "#00a884", "#d28e05", "#6a4ce2", "#e24d8b", "#0aac23", "#ec4647"]
plt.rcParams.update({"font.family": "Arial", "font.size": 13, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False})


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    p, dates, days = ctx.panel, ctx.dates, ctx.days
    seen = dates < data.FIRST_UNSEEN
    sym = np.array(p.symbols)
    col = {s: i for i, s in enumerate(sym)}
    out = {}

    # 1. Stocks move together: MA, V, SPY over the last year to Nov 9, 2026
    end = int(np.flatnonzero(p.dates < data.FIRST_UNSEEN)[-1])
    start = end - 251
    norm = lambda x: (x[start:end + 1] / x[start] * 100).round(2).tolist()
    weekly = slice(None, None, 5)
    out["together"] = {"dates": [d.strftime("%b %Y") for d in p.dates[start:end + 1]][weekly],
                       "MA": norm(p.close_adj[:, col["MA"]])[weekly], "V": norm(p.close_adj[:, col["V"]])[weekly],
                       "SPY": norm(p.market_close)[weekly],
                       "corr_MA_V": float(np.corrcoef(p.returns[start:end + 1, col["MA"]], p.returns[start:end + 1, col["V"]])[0, 1])}
    spy = pd.Series(np.exp(p.market) - 1, index=p.dates)
    spy = spy[(spy.index >= dates[0]) & (spy.index < data.FIRST_UNSEEN)]
    out["spy_sharpe"] = evaluate.sharpe(spy.to_numpy())

    # 2. The pattern: late-move decile vs move by the next open, relative to the average stock that night
    tonight, _, _ = late_day.earnings_nights(ctx)
    late, nxt = [[] for _ in range(10)], [[] for _ in range(10)]
    for i in np.flatnonzero(seen):
        t_ = days[i]
        g = ctx.group[t_]
        ok = np.isfinite(ctx.signal[t_]) & np.isfinite(ctx.outcome[t_]) & ~tonight[t_] & (g >= 0)
        labs, cnt = np.unique(g[ok], return_counts=True)
        ok &= np.isin(g, labs[cnt >= 2])
        s = np.flatnonzero(ok)
        if len(s) < 30:
            continue
        mean = lambda v: pd.Series(v[s]).groupby(g[s]).transform("mean").to_numpy()
        rs, ro = ctx.signal[t_, s] - mean(ctx.signal[t_]), ctx.outcome[t_, s] - mean(ctx.outcome[t_])
        bins = np.argsort(np.argsort(rs)) * 10 // len(s)
        for b in range(10):
            late[b].extend(rs[bins == b])
            nxt[b].extend(ro[bins == b])
    out["pattern"] = {"late_bps": [float(np.mean(x) * 1e4) for x in late], "next_open_bps": [float(np.mean(x) * 1e4) for x in nxt]}

    # 3. Same bet, five hedges (fast timing, reporters out, ranked; data to Nov 9)
    near = late_day.nearest_peer_weight(ctx)
    ret = lambda h: evaluate.sharpe(np.nansum(h[days] * ctx.outcome[days], axis=1)[seen])
    codes = pd.factorize(p.sectors)[0]
    sector = np.where(ctx.group == signals.NOT_USED, signals.NOT_USED, codes[None, :])
    sec_ctx = dataclasses.replace(ctx, group=sector)
    tda = late_day.holdings(ctx, "TDA", exclude=tonight, weight=near)
    pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight)
    out["hedges"] = {"Market only": ret(late_day.holdings(ctx, "PCA", 0, exclude=tonight)),
                     "Sectors": ret(late_day.holdings(sec_ctx, "TDA", exclude=tonight, weight=nearest_weight(ctx, sector))),
                     "TDA peer groups": ret(tda), "PCA, 15 factors": ret(pca), "Half TDA + half PCA": ret(late_day.blend(tda, pca))}

    # 4. Ranking: how much of the book the single largest position takes, raw signal vs ranked (PCA half)
    raw = late_day.holdings(ctx, "PCA", 15, exclude=tonight, form="raw")
    top = lambda h: np.abs(h[days][seen]).max(axis=1)[np.abs(h[days][seen]).sum(axis=1) > 0]
    out["ranking"] = {"largest_position_raw_median": float(np.median(top(raw))), "largest_position_raw_p95": float(np.quantile(top(raw), 0.95)),
                      "largest_position_rank_median": float(np.median(top(pca))), "largest_position_rank_p95": float(np.quantile(top(pca), 0.95)),
                      "sharpe_raw": ret(raw), "sharpe_rank": ret(pca)}
    ranking_figure()

    # 5. Cumulative return at 10x (simple, before fees): final fast, final ten-minute, original
    r26 = pd.read_csv(ROOT / "equity/results/s26_recommended/daily_returns.csv", index_col=0, parse_dates=True)
    r11 = pd.read_csv(ROOT / "equity/results/s11_late_day_characterize/daily_returns.csv", index_col=0, parse_dates=True)
    cum = pd.DataFrame({"fast": r26["3:50 signal / 3:50 fill"], "ten": r26["3:40 signal / 3:40-3:50 average fill"],
                        "original": r11["TDA peer groups | 20 min | 3:50 pm to next open"]}).dropna()
    cum = cum[cum.index < data.FIRST_UNSEEN]
    c = (cum * 10).cumsum() * 100
    wk = c.iloc[::5]
    out["cumulative"] = {"dates": [d.strftime("%Y") for d in wk.index], **{k: wk[k].round(1).tolist() for k in c},
                         "final_pct": {k: float(c[k].iloc[-1]) for k in c}}
    yearly = (cum["fast"] * 10).groupby(cum.index.year).sum() * 100
    out["fast_yearly_pct_10x_simple"] = yearly.round(0).to_dict()

    # 6. Persistence vs one cut: group sizes on one day (study 30's cached groups)
    mc = np.load(ROOT / f"equity/results/_cache/merge_and_cut_{data.LATEST}.npz")
    t = end
    sizes = lambda g: sorted(np.unique(g[g >= 0], return_counts=True)[1].tolist(), reverse=True)
    out["group_sizes"] = {"date": str(p.dates[t].date()), "persistence": sizes(ctx.group[t]), "one_cut": sizes(mc["single_fixed"][t])}

    # 7. The H0 tree for a readable subset of stocks, coloured by the persistence groups of the full universe
    tree_figure(ctx, t)

    (OUT / "data.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: v for k, v in out.items() if k not in ("together", "cumulative")}, indent=1, default=float))


def ranking_figure():
    """Illustration: 8 stocks' late moves, one of them news-driven; bet sizes from raw moves vs from ranks."""
    names = ["A", "B", "C", "D", "E", "F", "G", "News"]
    move = np.array([-0.9, -0.5, -0.3, 0.0, 0.2, 0.4, 0.7, 6.0])            # % late moves (illustration)
    def bets(x):
        e = x - x.mean()
        return -e / np.abs(e).sum() * 100
    rank = (np.argsort(np.argsort(move)) + 0.5) / len(move) - 0.5
    panels = [("Late move today (%)", move, "%"), ("Bet from the raw move", bets(move), "% of book"),
              ("Bet from the rank", bets(rank), "% of book")]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    for ax, (title, y, unit) in zip(axes, panels):
        colors = [GREY if title.startswith("Late") else (BLUE if v > 0 else ORANGE) for v in y]
        colors[-1] = "#555555" if title.startswith("Late") else colors[-1]
        bars = ax.bar(names, y, color=colors, width=0.65)
        bars[-1].set_edgecolor(INK)
        bars[-1].set_linewidth(2)
        ax.axhline(0, color=MUTED, lw=1)
        ax.set_title(title, loc="left", fontsize=18, color=INK, pad=12)
        ax.set_ylabel(unit, fontsize=12, color=MUTED)
        ax.tick_params(axis="both", labelsize=14)
        lim = max(abs(y.min()), abs(y.max())) * 1.25
        ax.set_ylim(-lim, lim) if not title.startswith("Late") else ax.set_ylim(-1.5, 7)
        v = y[-1]
        ax.annotate(f"{v:+.0f}%" if unit != "%" else f"+{v:.0f}%", (7, v), textcoords="offset points",
                    xytext=(0, 6 if v > 0 else -16), ha="center", fontsize=12, color=INK, weight="bold")
    axes[1].text(0.02, 0.04, "blue = buy, orange = sell short", transform=axes[1].transAxes, fontsize=11, color=MUTED)
    fig.tight_layout()
    fig.savefig(OUT / "ranking.png", dpi=200, transparent=True)
    plt.close(fig)


def tree_figure(ctx, t):
    p = ctx.panel
    sym = np.array(p.symbols)
    pick = ["MA", "V", "MPC", "PSX", "VLO", "COP", "CVX", "XOM", "EOG", "JPM", "BAC", "C", "WFC", "GS", "MS",
            "AMAT", "KLAC", "LRCX", "HD", "LOW", "KO", "PG", "CL", "AEP", "DUK", "SO", "AAPL", "MSFT", "TSLA", "LLY", "NFLX"]
    idx = np.array([list(sym).index(s) for s in pick if s in sym and ctx.group[t, list(sym).index(s)] != signals.NOT_USED])
    g = ctx.group[t, idx]
    keep = (g < 0) | (pd.Series(g).map(pd.Series(g).value_counts()).to_numpy() >= 2)
    idx, g = idx[keep], g[keep]
    geo = factors.geometry(p.returns[t - late_day.WINDOW:t, idx], p.market[t - late_day.WINDOW:t])
    z = linkage(squareform(geo.distance, checks=False), "single")
    n = len(idx)
    leaves = {i: {i} for i in range(n)}
    for k, (a, b, _, _) in enumerate(z):
        leaves[n + k] = leaves[int(a)] | leaves[int(b)]
    def link_color(k):
        grp = {g[i] for i in leaves[k]}
        return TEAL if len(grp) == 1 and min(grp) >= 0 else "#a8a8a8"
    fig, ax = plt.subplots(figsize=(13, 4.6))
    dendrogram(z, labels=list(sym[idx]), ax=ax, link_color_func=link_color, leaf_font_size=12)
    for lab in ax.get_xticklabels():
        i = list(sym[idx]).index(lab.get_text())
        lab.set_color(INK if g[i] >= 0 else "#9a9a9a")
        lab.set_fontweight("bold" if g[i] >= 0 else "normal")
    for line in ax.collections:
        line.set_linewidth(2.2)
    ax.set_ylabel("distance  √(2(1 − correlation))", fontsize=12, color=MUTED)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", length=0)
    fig.tight_layout()
    fig.savefig(OUT / "h0_tree.png", dpi=200, transparent=True)
    plt.close(fig)


if __name__ == "__main__":
    main()
