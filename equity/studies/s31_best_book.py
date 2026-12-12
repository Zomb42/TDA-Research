"""s31. Which TDA share is best, how sure are we, and how does the best book compare with everything else?

Study 26 tried TDA shares 20/30/50/70% at the fast timing only (5.13 / 5.19 / 5.13 / 4.84). Here:

  shares     0% (PCA alone) to 100% (TDA half alone) in steps of 10%, both timings
  honesty    the share is also picked on dates before 2024 only and scored on 2024 on
  compare    the leading share against 50/50, PCA alone, TDA alone, plain groups at the same share,
             the one-regression book (study 29) and the original book (study 11)
  per day    average, median, % of days up, worst day, at 1x gross and at 10x
  figures    Sharpe by share; cumulative return of the main books

    conda run -n tda python equity/studies/s31_best_book.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots
from s26_recommended import bar_prices
from s28_plain_blend import nearest_weight, plain_groups
from s29_joint_regression import joint

STUDY = "s31_best_book"
SHARES = np.round(np.arange(0, 1.01, 0.1), 1)
LEVERAGE = 10
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
COLORS = {"blend": "#257de0", "PCA": "#f47230", "TDA": "#00b894", "original": "#9c9c9c"}


def per_day(x):
    """Daily statistics of a 1x-gross return series (fractions)."""
    return {"mean_bps": x.mean() * 1e4, "median_bps": float(np.median(x)) * 1e4, "std_bps": x.std(ddof=1) * 1e4,
            "days_up_pct": float((x > 0).mean() * 100), "worst_day_bps": x.min() * 1e4, "best_day_bps": x.max() * 1e4,
            "mean_pct_of_capital_at_10x": x.mean() * LEVERAGE * 100,
            "year_pct_at_10x_simple": x.mean() * LEVERAGE * 252 * 100}


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    dates, days = ctx.dates, ctx.days
    seen, unseen = dates < data.FIRST_UNSEEN, dates >= data.FIRST_UNSEEN
    early = dates[seen] < data.SPLIT
    out = plots.folder(STUDY)
    tonight, _, _ = late_day.earnings_nights(ctx)
    near = late_day.nearest_peer_weight(ctx)
    fixed, _ = plain_groups(ctx)
    plain_ctx = dataclasses.replace(ctx, group=fixed)

    p = ctx.panel
    n = p.returns.shape[1]
    nxt = np.vstack([p.open_adj[1:] / p.close_adj[:-1] - 1, np.full((1, n), np.nan)])
    avg_340, _ = bar_prices(ctx)
    signal_340 = np.where(np.isfinite(avg_340), np.log(ctx.intraday["price_20"] / ctx.intraday["vwap_20"]), np.nan)
    timings = {"fast": (None, ctx.outcome), "ten minutes": (signal_340, (p.close_raw / avg_340) * (1 + nxt) - 1)}
    original = pd.read_csv(plots.RESULTS / "s11_late_day_characterize" / "daily_returns.csv", index_col=0,
                           parse_dates=True)["TDA peer groups | 20 min | 3:50 pm to next open"]

    report, series = {}, {}
    for timing, (signal, outcome) in timings.items():
        ret = lambda h: pd.Series(np.nansum(h[days] * outcome[days], axis=1), index=dates)
        tda = late_day.holdings(ctx, "TDA", exclude=tonight, signal=signal, weight=near)
        pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight, signal=signal)
        plain = late_day.holdings(plain_ctx, "TDA", exclude=tonight, signal=signal, weight=nearest_weight(ctx, fixed))
        r = {f"TDA share {w:.0%}": ret(late_day.blend(tda, pca, w)) for w in SHARES}
        for w in (0.3, 0.5):
            r[f"plain share {w:.0%}"] = ret(late_day.blend(plain, pca, w))
        r["one regression (s29)"] = ret(joint(ctx, 15, tonight, signal, near))

        sweep = {}
        for k in [f"TDA share {w:.0%}" for w in SHARES]:
            x = r[k][seen].to_numpy()
            sh, lo, hi = evaluate.sharpe_ci(x)
            sweep[k] = {"sharpe": sh, "low": lo, "high": hi, "before_2024": evaluate.sharpe(x[early]),
                        "from_2024": evaluate.sharpe(x[~early]), "mean_bps": x.mean() * 1e4,
                        "unseen_mean_bps": r[k][unseen].mean() * 1e4}
        sweep = pd.DataFrame(sweep).T
        picked = sweep["before_2024"].idxmax()            # chosen without looking at 2024 on
        best = sweep["sharpe"].idxmax()                   # chosen on everything (in-sample)

        lead = "TDA share 30%"
        rivals = {"TDA share 50% (current)": r["TDA share 50%"], "TDA share 20%": r["TDA share 20%"],
                  "PCA alone": r["TDA share 0%"], "TDA half alone": r["TDA share 100%"],
                  "plain groups, 30% share": r["plain share 30%"], "plain groups, 50% share": r["plain share 50%"],
                  "one regression (s29)": r["one regression (s29)"]}
        comps = {}
        for name, b in rivals.items():
            d, lo, hi = evaluate.sharpe_difference_ci(r[lead][seen].to_numpy(), b[seen].to_numpy())
            comps[f"{lead} minus {name}"] = {"diff": d, "low": lo, "high": hi,
                                             "before_2024": evaluate.sharpe(r[lead][seen][early].to_numpy()) - evaluate.sharpe(b[seen][early].to_numpy()),
                                             "from_2024": evaluate.sharpe(r[lead][seen][~early].to_numpy()) - evaluate.sharpe(b[seen][~early].to_numpy())}
        both = r[lead][seen].index.intersection(original.dropna().index)
        d, lo, hi = evaluate.sharpe_difference_ci(r[lead][both].to_numpy(), original[both].to_numpy())
        comps[f"{lead} minus original (s11)"] = {"diff": d, "low": lo, "high": hi}

        daily = {k: per_day(r[k][seen].to_numpy()) for k in (lead, "TDA share 50%", "TDA share 0%", "TDA share 100%")}
        daily["original (s11)"] = per_day(original[both].to_numpy())
        report[timing] = {"sweep": sweep.to_dict(orient="index"), "share_picked_on_before_2024": picked,
                          "picked_share_from_2024": sweep.loc[picked, "from_2024"],
                          "share_best_overall_in_sample": best, "comparisons": comps, "per_day": daily}
        series.update({f"{timing} | {k}": v for k, v in r.items()})
        if timing == "fast":
            series["original (s11)"] = original
        print(timing, "| picked on before-2024:", picked, "| best overall:", best)
        print(sweep.round(2).to_string())
        print(pd.DataFrame(comps).T.round(2).to_string())
        print(pd.DataFrame(daily).T.round(2).to_string(), flush=True)

    pd.DataFrame(series).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))
    figures(report, pd.DataFrame(series), seen, out)


def style(ax):
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)


def figures(report, s, seen, out):
    # 1. Sharpe by TDA share, both timings, with 95% intervals
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, timing in zip(axes, ("fast", "ten minutes")):
        sw = pd.DataFrame(report[timing]["sweep"]).T
        x = SHARES * 100
        ax.fill_between(x, sw["low"], sw["high"], color=COLORS["blend"], alpha=0.12, lw=0)
        ax.plot(x, sw["sharpe"], color=COLORS["blend"], lw=2, marker="o", ms=5)
        for w in (0, 30, 50, 100):
            i = int(w / 10)
            ax.annotate(f"{sw['sharpe'].iloc[i]:.2f}", (x[i], sw["sharpe"].iloc[i]), textcoords="offset points",
                        xytext=(0, 8), ha="center", fontsize=9, color=INK)
        ax.set_title(f"{'Fast: signal and fill at 3:50' if timing == 'fast' else 'Ten minutes: signal 3:40, filled 3:40-3:50'}",
                     fontsize=10, color=INK, loc="left")
        ax.set_xlabel("TDA share of the book (%)   0 = PCA alone, 100 = TDA half alone", fontsize=9, color=MUTED)
        ax.set_xticks(x)
        style(ax)
    axes[0].set_ylabel("Sharpe before costs, 2017 - Nov 9, 2026", fontsize=9, color=MUTED)
    fig.suptitle("Sharpe is flat from 20% to 50% TDA; shaded = 95% interval", fontsize=11, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out / "1_sharpe_by_share.png", dpi=150)
    plt.close(fig)

    # 2. Cumulative return, every book scaled to 10% volatility a year (so the gaps show the Sharpe gaps)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    lines = [("TDA share 30%", "30% TDA + 70% PCA", COLORS["blend"], "-"), ("TDA share 0%", "PCA alone", COLORS["PCA"], "-"),
             ("TDA share 100%", "TDA half alone", COLORS["TDA"], "-"), ("original (s11)", "original (3:40, TDA only)", COLORS["original"], "--")]
    for ax, timing in zip(axes, ("fast", "ten minutes")):
        for key, label, c, ls in lines:
            x = s[key if key.startswith("original") else f"{timing} | {key}"].dropna()
            x = x[x.index < data.FIRST_UNSEEN]
            x = x * 0.10 / (x.std(ddof=1) * np.sqrt(252))
            ax.plot(x.index, x.cumsum() * 100, color=c, lw=1.6, ls=ls, label=f"{label}  (Sharpe {evaluate.sharpe(x.to_numpy()):.2f})")
        ax.set_title("Fast (3:50)" if timing == "fast" else "Ten minutes to trade (3:40, worked to 3:50)",
                     fontsize=10, color=INK, loc="left")
        ax.legend(frameon=False, fontsize=8.5, loc="upper left")
        style(ax)
    axes[0].set_ylabel("Cumulative return, % (not compounded)", fontsize=9, color=MUTED)
    fig.suptitle("Before costs, each book levered to 10% volatility a year (about 10x for the blend)",
                 fontsize=10, color=MUTED, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out / "2_cumulative.png", dpi=150)
    plt.close(fig)

if __name__ == "__main__":
    main()
