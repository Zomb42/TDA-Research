"""Extra figures for the Dec 4 talk: persistence diagram and the early close-to-close story slides.

Writes figures/persistence.png and figures/data_story.json. Kept apart from make_figures.py so the
numbers already on the slides (built before the data moved to the Dec 2 vintage) do not change.

    /Users/derickshi/anaconda3/envs/tda/bin/python presentation/make_story_figures.py
"""
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from make_figures import ROOT, OUT, INK, MUTED, GREY, TEAL, ORANGE, data, evaluate, factors, late_day


def persistence_figure(ctx, t):
    """H0 and H1 persistence diagram of all stocks on day t; right panel: each stock's past year shuffled in time on its own."""
    from ripser import ripser
    p = ctx.panel
    hist, mkt = p.returns[t - late_day.WINDOW:t], p.market[t - late_day.WINDOW:t]
    ok = np.isfinite(hist).all(axis=0)
    hist = hist[:, ok]
    rng = np.random.default_rng(0)
    geo = factors.geometry(hist, mkt)
    shuffled = geo.residual.copy()
    for j in range(shuffled.shape[1]):
        shuffled[:, j] = rng.permutation(shuffled[:, j])
    noise = factors.geometry(shuffled + geo.beta[None, :] * mkt[:, None], mkt)
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.9), sharex=True, sharey=True)
    stats = {"stocks": int(ok.sum())}
    for ax, (name, g) in zip(axes, [("Real stocks", geo), ("Same stocks, links scrambled", noise)]):
        dg = ripser(g.distance, distance_matrix=True, maxdim=1)["dgms"]
        h0 = dg[0][np.isfinite(dg[0][:, 1])]
        h1 = dg[1]
        ax.plot([0, 1.6], [0, 1.6], color=GREY, lw=1)
        ax.scatter(h0[:, 0], h0[:, 1], s=26, color=TEAL, label="H0: two clumps merge", zorder=3)
        ax.scatter(h1[:, 0], h1[:, 1], s=26, color=ORANGE, marker="^", label="H1: a ring forms and fills in", zorder=3)
        ax.set_title(name, loc="left", fontsize=18, color=INK, pad=10)
        ax.set_xlabel("birth distance", fontsize=13, color=MUTED)
        ax.set_xlim(-0.03, 1.55)
        ax.set_ylim(-0.03, 1.55)
        key = "real" if name.startswith("Real") else "scrambled"
        if key == "real":
            d = g.distance.copy()
            np.fill_diagonal(d, np.inf)
            sy = np.array(p.symbols)[ok]
            for k in range(2):
                i, j = np.unravel_index(np.argmin(d), d.shape)
                ax.annotate(f"{sy[i]} + {sy[j]}", (0, d[i, j]), xytext=(14, -4), textcoords="offset points", fontsize=12, color=INK)
                stats[f"closest_{k + 1}"] = [str(sy[i]), str(sy[j]), float(d[i, j])]
                d[i, j] = d[j, i] = np.inf
        stats[key] = {"h0_median_death": float(np.median(h0[:, 1])), "h0_min_death": float(h0[:, 1].min()),
                      "h0_below_1": int((h0[:, 1] < 1.0).sum()), "h1_count": int(len(h1)),
                      "h1_max_life": float((h1[:, 1] - h1[:, 0]).max()) if len(h1) else 0.0}
    axes[0].set_ylabel("death distance", fontsize=13, color=MUTED)
    axes[0].legend(loc="lower right", fontsize=12, frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "persistence.png", dpi=200, transparent=True)
    plt.close(fig)
    return stats



def factor_figures(ctx, t):
    """Variance split (market / 15 hidden factors / own) and a residual-correlation heatmap ordered by TDA group."""
    from make_figures import BLUE, signals
    p = ctx.panel
    hist, mkt = p.returns[t - late_day.WINDOW:t], p.market[t - late_day.WINDOW:t]
    ok = np.isfinite(hist).all(axis=0)
    geo = factors.geometry(hist[:, ok], mkt)
    raw_var = np.nanvar(hist[:, ok], axis=0, ddof=1)
    res_var = geo.residual.var(axis=0, ddof=1)
    mkt_share = 1 - res_var / raw_var
    u, sv, vt = np.linalg.svd(geo.z, full_matrices=False)
    shares = {}
    for k in (1, 5, 15):
        fit = u[:, :k] @ np.diag(sv[:k]) @ vt[:k]
        r2 = 1 - ((geo.z - fit) ** 2).sum(axis=0) / (geo.z ** 2).sum(axis=0)
        shares[k] = (1 - mkt_share) * r2
    out = {"years": [], "market": [], "factors15": [], "own": []}
    for tt in range(t, 300, -252):      # one 252-day window per year, each ending in early November
        h, m = p.returns[tt - late_day.WINDOW:tt], p.market[tt - late_day.WINDOW:tt]
        okk = np.isfinite(h).all(axis=0)
        gw = factors.geometry(h[:, okk], m)
        ms = 1 - gw.residual.var(axis=0, ddof=1) / h[:, okk].var(axis=0, ddof=1)
        uu, ss, vv = np.linalg.svd(gw.z, full_matrices=False)
        fit = uu[:, :15] @ np.diag(ss[:15]) @ vv[:15]
        r2 = 1 - ((gw.z - fit) ** 2).sum(axis=0) / (gw.z ** 2).sum(axis=0)
        out["years"].insert(0, f"{p.dates[tt - late_day.WINDOW].year}–{str(p.dates[tt].year)[2:]}")
        out["market"].insert(0, float(ms.mean() * 100))
        out["factors15"].insert(0, float(((1 - ms) * r2).mean() * 100))
        out["own"].insert(0, float(((1 - ms) * (1 - r2)).mean() * 100))
    out["avg"] = {k: float(np.mean(out[k])) for k in ("market", "factors15", "own")}
    # heatmap on the tree's readable subset, ordered by group
    sym = np.array(p.symbols)
    pick = ["MA", "V", "MPC", "PSX", "VLO", "COP", "EOG", "XOM", "CVX", "JPM", "BAC", "C", "WFC", "GS", "MS",
            "AMAT", "KLAC", "LRCX", "HD", "LOW", "AEP", "DUK", "SO", "KO", "PG", "CL", "AAPL", "MSFT", "TSLA", "LLY", "NFLX"]
    idx = np.array([list(sym).index(x) for x in pick if x in sym])
    g = ctx.group[t, idx]
    order = np.lexsort((np.arange(len(idx)), np.where(g >= 0, g, 10**6)))
    # keep pick order within groups but put grouped stocks first, ungrouped last
    first_pos = {}
    for i, gg in enumerate(g):
        first_pos.setdefault(gg, i)
    order = sorted(range(len(idx)), key=lambda i: (g[i] < 0, first_pos[g[i]] if g[i] >= 0 else i, i))
    idx, g = idx[order], g[order]
    sub = factors.geometry(p.returns[t - late_day.WINDOW:t, idx], mkt)
    c = sub.corr.copy()
    np.fill_diagonal(c, np.nan)
    fig, ax = plt.subplots(figsize=(7.6, 6.6))
    im = ax.imshow(c, cmap="RdBu_r", vmin=-0.8, vmax=0.8)
    ax.set_xticks(range(len(idx)), sym[idx], rotation=90, fontsize=9)
    ax.set_yticks(range(len(idx)), sym[idx], fontsize=9)
    for lab_list in (ax.get_xticklabels(), ax.get_yticklabels()):
        for lab, gg in zip(lab_list, g):
            lab.set_color(INK if gg >= 0 else "#9a9a9a")
    start = 0
    for i in range(1, len(idx) + 1):
        if i == len(idx) or g[i] != g[start]:
            if g[start] >= 0 and i - start >= 2:
                ax.add_patch(plt.Rectangle((start - 0.5, start - 0.5), i - start, i - start, fill=False, ec=INK, lw=1.6, clip_on=False))
            start = i
    for sp in ax.spines.values():
        sp.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("correlation of daily moves, market removed", fontsize=10, color=MUTED)
    cb.outline.set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "heatmap.png", dpi=200, transparent=True)
    plt.close(fig)
    out["heatmap_within_mean"] = float(np.nanmean([c[i, j] for i in range(len(idx)) for j in range(len(idx)) if i != j and g[i] == g[j] and g[i] >= 0]))
    out["heatmap_across_mean"] = float(np.nanmean([c[i, j] for i in range(len(idx)) for j in range(len(idx)) if i != j and (g[i] != g[j] or g[i] < 0)]))
    return out


def intuition_figures(ctx, t):
    """Apple vs SPY regression scatter, one-day decomposition, residual lines by group, Sharpe illustration, yearly results."""
    from make_figures import BLUE
    p = ctx.panel
    sym = list(p.symbols)
    a = sym.index("AAPL")
    out = {}
    # 1. regression of Apple on SPY over the past year
    h, m = p.returns[t - 252:t], p.market[t - 252:t]
    d0 = int(np.flatnonzero(p.dates == np.datetime64("2026-07-15"))[0])
    m0, ra = p.market[d0 - 252:d0], p.returns[d0 - 252:d0, a]
    beta, alpha = np.polyfit(m0, ra, 1)
    r2 = np.corrcoef(m0, ra)[0, 1] ** 2
    fig, ax = plt.subplots(figsize=(5.6, 4.8))
    ax.scatter(m0 * 100, ra * 100, s=14, color=BLUE, alpha=0.55, lw=0)
    xs = np.array([m0.min(), m0.max()]) * 100
    ax.plot(xs, alpha * 100 + beta * xs, color=ORANGE, lw=2.5)
    ax.axhline(0, color=GREY, lw=0.8); ax.axvline(0, color=GREY, lw=0.8)
    ax.set_xlabel("SPY daily return (%)", fontsize=13, color=MUTED)
    ax.set_ylabel("Apple daily return (%)", fontsize=13, color=MUTED)
    ax.text(0.03, 0.95, f"slope β = {beta:.2f}", transform=ax.transAxes, fontsize=15, color=ORANGE, weight="bold", va="top")
    fig.tight_layout(); fig.savefig(OUT / "aapl_regression.png", dpi=200, transparent=True); plt.close(fig)
    out["aapl_reg"] = {"beta": float(beta), "r2": float(r2), "days": 252}
    # 2. one day's decomposition (July 15, 2026), model fitted on the 252 days before it
    d = int(np.flatnonzero(p.dates == np.datetime64("2026-07-15"))[0])
    hh, mm = p.returns[d - 252:d], p.market[d - 252:d]
    ok = np.isfinite(hh).all(0) & np.isfinite(p.returns[d])
    geo = factors.geometry(hh[:, ok], mm)
    ia = list(np.flatnonzero(ok)).index(a)
    L = factors.principal_directions(geo, 15)
    e = p.returns[d, ok] - geo.alpha - geo.beta * p.market[d]
    fct = np.linalg.lstsq(L, e, rcond=None)[0]
    r = float(p.returns[d, a]); mk = float(geo.beta[ia] * p.market[d]); fp = float(L[ia] @ fct)
    out["aapl_day"] = {"date": "July 15, 2026", "ret": r * 100, "spy": float(p.market[d]) * 100, "beta": float(geo.beta[ia]),
                       "market": mk * 100, "factors": fp * 100, "own": (r - mk - fp) * 100}
    # 3. residual (SPY removed) cumulative returns, three groups
    groups = [("Oil refiners", ["MPC", "PSX", "VLO"]), ("Big banks", ["JPM", "BAC", "WFC"]), ("Chip equipment", ["AMAT", "KLAC", "LRCX"]), ("One from each group", ["MPC", "JPM", "AMAT"])]
    colors = [BLUE, ORANGE, TEAL]
    fig, axes = plt.subplots(1, 4, figsize=(15, 4.2), sharey=True)
    for ax, (name, names) in zip(axes, groups):
        idx = [sym.index(x) for x in names]
        g = factors.geometry(h[:, idx], m)
        res = g.residual
        for k, x in enumerate(names):
            ax.plot(np.cumsum(res[:, k]) * 100, color=colors[k], lw=2, label=x)
        ax.axhline(0, color=GREY, lw=0.8)
        ax.set_title(name, loc="left", fontsize=17, color=INK if name.startswith("One") is False else MUTED)
        ax.legend(frameon=False, fontsize=12, loc="upper left")
        ax.set_xticks([0, 251], [str(p.dates[t - 252].strftime("%b %Y")), str(p.dates[t - 1].strftime("%b %Y"))])
        out.setdefault("group_corr", {})[name] = float(np.mean([g.corr[i, j] for i in range(3) for j in range(3) if i < j]))
    axes[0].set_ylabel("cumulative return with SPY's part removed (%)", fontsize=11, color=MUTED)
    fig.tight_layout(); fig.savefig(OUT / "group_lines.png", dpi=200, transparent=True); plt.close(fig)
    # 4. Sharpe illustration: same average return, different bumpiness (simulated)
    rng = np.random.default_rng(3)
    n = 252 * 5
    mu = 0.10 / 252
    smooth = mu + rng.standard_normal(n) * 0.05 / np.sqrt(252)
    bumpy = mu + rng.standard_normal(n) * 0.20 / np.sqrt(252)
    smooth += mu - smooth.mean(); bumpy += mu - bumpy.mean()
    sh = lambda x: x.mean() / x.std() * np.sqrt(252)
    out["sharpe_demo"] = {"labels": [f"Year {1 + i // 252}" for i in range(0, n, 5)],
                          "smooth": (np.cumsum(smooth) * 100)[::5].round(2).tolist(), "bumpy": (np.cumsum(bumpy) * 100)[::5].round(2).tolist(),
                          "sharpe_smooth": float(sh(smooth)), "sharpe_bumpy": float(sh(bumpy))}
    # 5. year by year, final strategy at 10x on $10M, before fees (study 26 daily returns, to Nov 9, 2026)
    r26 = pd.read_csv(ROOT / "equity/results/s26_recommended/daily_returns.csv", index_col=0, parse_dates=True)
    r26 = r26[r26.index < data.FIRST_UNSEEN]
    fast, ten = r26["3:50 signal / 3:50 fill"].dropna(), r26["3:40 signal / 3:40-3:50 average fill"].dropna()
    yf, yt = (fast * 10).groupby(fast.index.year).sum() * 100, (ten * 10).groupby(ten.index.year).sum() * 100
    cf, ct = (fast * 10 * 10).cumsum(), (ten * 10 * 10).cumsum()     # $M profit on $10M capital at 10x
    wk = slice(None, None, 5)
    out["yearly"] = {"years": [str(y) if y < 2026 else "2026*" for y in yf.index], "fast": yf.round(1).tolist(), "ten": yt.reindex(yf.index).round(1).tolist(),
                     "profit_dates": [x.strftime("%Y") for x in cf.index[wk]], "profit_fast": cf.iloc[wk].round(2).tolist(),
                     "profit_ten": ct.reindex(cf.index).ffill().iloc[wk].round(2).tolist(),
                     "total_fast_musd": float(cf.iloc[-1]), "total_ten_musd": float(ct.iloc[-1]),
                     "avg_fast": float(yf[yf.index < 2026].mean()), "avg_ten": float(yt[yt.index < 2026].mean())}
    return out


def main():
    ctx = late_day.load()
    p = ctx.panel
    t = int(np.flatnonzero(p.dates < data.FIRST_UNSEEN)[-1])
    r11 = pd.read_csv(ROOT / "equity/results/s11_late_day_characterize/daily_returns.csv", index_col=0, parse_dates=True)
    out = {"persistence_date": str(p.dates[t].date())}
    out["factors"] = factor_figures(ctx, t)
    out["intuition"] = intuition_figures(ctx, t)
    # 8. Persistence diagram of all stocks on that day, next to the same stocks with their links scrambled
    out["persistence"] = persistence_figure(ctx, t)

    # 9. The story: where we started (bet against the whole day's move, close to close, study 4)
    #    and the first late-day version (study 11), at a gross of 1, before fees
    r04 = pd.read_csv(ROOT / "equity/results/s04_peer_reversal_book/daily_returns.csv", index_col=0, parse_dates=True)
    r04 = r04[r04.index < data.FIRST_UNSEEN]
    daily_books = {"Market only": "Market only | close to close", "Sectors": "Sectors | close to close",
                   "Plain fine groups": "Plain fine groups | close to close", "TDA peer groups": "TDA peer groups | close to close"}
    cc = pd.DataFrame({k: r04[v] for k, v in daily_books.items()}).dropna()
    cum_cc = cc.cumsum() * 100
    wk = cum_cc.iloc[::5]
    out["daily_start"] = {"dates": [d.strftime("%Y") for d in wk.index], **{k: wk[k].round(2).tolist() for k in cc},
                          "sharpe": {k: evaluate.sharpe(cc[k].to_numpy()) for k in cc},
                          "pct_yr_10x": {k: float(cc[k].mean() * 252 * 10 * 100) for k in cc},
                          "max_dd_pct": {k: float((cum_cc[k] - cum_cc[k].cummax()).min()) for k in cc}}
    # same hedge (TDA groups), whole-day signal vs late-day signal, each scaled to 10% yearly volatility
    both = pd.DataFrame({"daily": r04["TDA peer groups | close to close"],
                         "late": r11["TDA peer groups | 20 min | 3:50 pm to next open"]}).dropna()
    scaled = both / (both.std() * np.sqrt(252)) * 0.10
    cs = scaled.cumsum() * 100
    wk = cs.iloc[::5]
    out["daily_vs_late"] = {"dates": [d.strftime("%Y") for d in wk.index], "daily": wk["daily"].round(2).tolist(),
                            "late": wk["late"].round(2).tolist(), "sharpe": {k: evaluate.sharpe(both[k].to_numpy()) for k in both},
                            "pct_yr_10x": {k: float(both[k].mean() * 252 * 10 * 100) for k in both},
                            "daily_10x": (both["daily"].cumsum() * 1000).iloc[::5].round(1).tolist(),
                            "late_10x": (both["late"].cumsum() * 1000).iloc[::5].round(1).tolist(),
                            "max_dd_pct": {k: float((cs[k] - cs[k].cummax()).min()) for k in cs}}

    (OUT / "data_story.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: v for k, v in out.items() if k not in ("daily_start", "daily_vs_late")} | 
                     {"daily_start": {k: out["daily_start"][k] for k in ("sharpe", "max_dd_pct")},
                      "daily_vs_late": {k: out["daily_vs_late"][k] for k in ("sharpe", "max_dd_pct")}}, indent=1, default=float))


if __name__ == "__main__":
    main()
