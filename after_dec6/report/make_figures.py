"""Figures for the after-December-6 note, from ../results/after_dec6 (written by ../study.py). Paper style, as the
main report's figures. Run: /Users/derickshi/anaconda3/envs/tda/bin/python after_dec6/report/make_figures.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results/after_dec6"
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)
R = json.loads((RES / "report.json").read_text())

INK, MUTED, GRID = "#222222", "#6b6b6b", "#e6e6e6"
BLUE, ORANGE, GREY, LIGHT = "#257de0", "#f47230", "#a8a8a8", "#e3e3e3"
W = 6.5
plt.rcParams.update({"font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm", "axes.unicode_minus": False,
                     "axes.formatter.use_mathtext": True, "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
                     "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
                     "axes.spines.right": False, "pdf.fonttype": 42, "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white", "axes.titlelocation": "left"})


def tx(text):
    """cmr10 has no arrow, en dash or minus glyph: use math-mode ones."""
    return text.replace("→", r"$\rightarrow$").replace("–", "-").replace("−", r"$-$")


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("wrote", name)


def cumulative():
    """(a) the night book, (b) night + day: running total over the seven new nights against the baseline's range."""
    daily = pd.read_csv(RES / "daily_part1.csv", index_col=0, parse_dates=True)
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.3), sharey=True)
    for ax, key, title in zip(axes, ["night fast (the book)", "night fast + day"], ["(a) Night book, fast fill", "(b) Night book + day arm"]):
        info = R["part 1"][key]
        new = daily[key].loc[R["new_nights"][0]:R["new_nights"][-1]].dropna() * 1e4
        h = np.arange(0, len(new) + 1)
        band = info["cumulative band"]
        lo = [0] + [band[str(k)][0] for k in h[1:]]
        hi = [0] + [band[str(k)][1] for k in h[1:]]
        ax.fill_between(h, lo, hi, color=LIGHT, lw=0, label=tx("baseline: 5th–95th percentile"))
        ax.plot(h, info["base_mean_bps"] * h, color=GREY, lw=1.2, ls="--", label="baseline average")
        ax.plot(h, np.r_[0, new.cumsum()], color=ORANGE, lw=2, marker="o", ms=3.5, label=tx("Dec 4 – 14 entries"))
        ax.axhline(0, color=MUTED, lw=0.6)
        ax.set_xticks(h[1:])
        ax.set_xticklabels([d.strftime("%b %-d") for d in new.index], rotation=0, fontsize=7)
        ax.set_title(title)
        ax.set_xlim(0, len(new) + 0.2)
    axes[0].set_ylabel("running total, bps")
    axes[0].legend(loc="upper left", frameon=False)
    fig.tight_layout()
    save(fig, "cumulative.pdf")


def strip(ax, rows, unit):
    """Range strips: grey bar = baseline's 5th–95th percentile of 7-day averages, tick = baseline average, dot = new."""
    y = np.arange(len(rows))[::-1]
    for yi, (label, v) in zip(y, rows):
        if "new_mean_bps" not in v:
            continue
        ax.plot([v["range_5_bps"], v["range_95_bps"]], [yi, yi], color=LIGHT, lw=7, solid_capstyle="butt", zorder=1)
        ax.plot([v["base_mean_bps"]] * 2, [yi - 0.28, yi + 0.28], color=INK, lw=1.2, zorder=2)
        ax.plot(v["new_mean_bps"], yi, "o", color=ORANGE, ms=5.5, mec="white", mew=1, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels([tx(r[0]) for r in rows])
    ax.axvline(0, color=MUTED, lw=0.6, zorder=0)
    ax.set_xlabel(unit)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)


def pieces():
    P = R["part 2"]["pieces, midpoints (bps a night)"]
    T = R["part 2"]["pieces, last trades (bps a night)"]
    rows = [("3:50 → closing auction*", T["a. 3:50 -> close"]), ("close → 4:30 pm", P["b. close -> 4:30 pm"]),
            ("4:30 → 8 pm", P["c. 4:30 -> 8 pm"]), ("8 pm → 4 am (night session)", P["d. 8 pm -> 4 am (night session)"]),
            ("4 am → 8 am", P["e. 4 am -> 8 am"]), ("8 am → pre-open", P["f. 8 am -> pre-open"]),
            ("opening auction", P["g. opening auction"]), ("whole trade*", R["part 1"]["night fast (the book)"])]
    fig, ax = plt.subplots(figsize=(W, 2.6))
    strip(ax, rows, "bps a night (quote midpoints at night)")
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], color=LIGHT, lw=7, label=tx("baseline: 5th–95th percentile of 7-night averages")),
                       Line2D([], [], color=INK, lw=1.2, label="baseline average"),
                       Line2D([], [], color=ORANGE, marker="o", lw=0, ms=5.5, label="the 7 new nights")],
              loc="upper center", ncol=3, frameon=False, fontsize=7, bbox_to_anchor=(0.6, 1.08))
    fig.tight_layout()
    save(fig, "pieces.pdf")


def path():
    Pm = R["part 3"]["cumulative from the 3:50 entry (bps)"]
    names = list(Pm)
    x = np.arange(len(names))
    new = [Pm[n]["new_mean_bps"] for n in names]
    base = [np.nan if n == "midnight" else Pm[n]["base_mean_bps"] for n in names]
    lo = [np.nan if n == "midnight" else Pm[n]["range_5_bps"] for n in names]
    hi = [np.nan if n == "midnight" else Pm[n]["range_95_bps"] for n in names]
    keep = ~np.isnan(base)
    fig, ax = plt.subplots(figsize=(W, 2.5))
    ax.fill_between(x[keep], np.array(lo)[keep], np.array(hi)[keep], color=LIGHT, lw=0, label=tx("baseline: 5th–95th percentile of 7-night averages"))
    ax.plot(x[keep], np.array(base)[keep], color=GREY, lw=1.4, marker="o", ms=2.5, label=tx("baseline average (every 5th night, 2024 – Dec 3)"))
    ax.plot(x, new, color=ORANGE, lw=2, marker="o", ms=3.5, label="the 7 new nights")
    ax.axhline(0, color=MUTED, lw=0.6)
    k = names.index("official open")
    ax.axvline(k, color=MUTED, lw=0.6, ls=":")
    ax.text(k + 0.15, ax.get_ylim()[1] * 0.97, "the book's exit", fontsize=7, color=MUTED, va="top")
    ax.axvspan(names.index("8 pm") + 0.5, names.index("4 am") + 0.1, color=BLUE, alpha=0.06, lw=0)
    ax.text(names.index("midnight"), ax.get_ylim()[1] * 0.97, "night\nsession", fontsize=7, color=BLUE, ha="center", va="top")
    labels = [n if i % 2 == 0 or i <= k else "" for i, n in enumerate(names)]
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=7)
    ax.set_ylabel("bps since the 3:50 entry")
    fig.legend(*ax.get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, fontsize=7, bbox_to_anchor=(0.55, 1.07))
    fig.tight_layout()
    save(fig, "path.pdf")


def summary():
    """Every measure: where the new 7-day average falls among the baseline's 7-day averages."""
    p1, p2, p4, p5 = R["part 1"], R["part 2"]["pieces, midpoints (bps a night)"], R["part 4"], R["part 5"]
    C = R["part 6 (added after the first run)"]
    c3 = C["C3. night windows, move at last trades, bet from the midpoint (bps per $)"]
    groups = [
        ("The book", [("night book, fast", p1["night fast (the book)"]), ("night book, worked", p1["night worked"]),
                      ("TDA half alone", p1["night fast, TDA half alone"]), ("PCA half alone", p1["night fast, PCA half alone"]),
                      ("day arm", p1["day arm"]), ("night + day", p1["night fast + day"])]),
        ("Pieces of the night", [("3:50 → closing auction", R["part 2"]["pieces, last trades (bps a night)"]["a. 3:50 -> close"]), ("close → 4:30 pm", p2["b. close -> 4:30 pm"]),
                                 ("4:30 → 8 pm", p2["c. 4:30 -> 8 pm"]), ("8 pm → 4 am", p2["d. 8 pm -> 4 am (night session)"]),
                                 ("4 am → 8 am", p2["e. 4 am -> 8 am"]), ("8 am → pre-open", p2["f. 8 am -> pre-open"]),
                                 ("opening auction", p2["g. opening auction"])]),
        ("Other windows", [("1. late day → open", p4["1. open-to-3:50 move -> 3:50 to official open"]),
                           ("2. late day → close", p4["2. open-to-3:50 move -> 3:50 to official close"]),
                           ("3. after hours → night", c3["3. after hours -> 8 pm to 4 am"]),
                           ("4. after hours → open", c3["4. after hours -> 8 pm to official open"]),
                           ("5. night → open", c3["5. night session -> 4 am to official open"]),
                           ("6. night → first half hour", p4["6. night session (8 pm -> 4 am) -> open to 10:00"]),
                           ("7. pre-market → first half hour", p4["7. pre-market (4 am -> pre-open) -> open to 10:00"]),
                           ("8. whole night → first half hour", p4["8. whole night (close -> official open) -> open to 10:00"]),
                           ("9. whole night → rest of day", p4["9. whole night (close -> official open) -> 10:00 to 3:50"]),
                           ("10. first half hour → rest of day", p4["10. first half hour (open -> 10:00) -> 10:00 to 3:50"]),
                           ("11. half hour → next half hour", p4["11. one half hour -> the next half hour (average of 11)"])]),
        ("Conditioning variables", [("late-volume effect", p5["late-volume effect (bps per $, heavy minus light third of late concentration)"]),
                        ("heavy − light night trading", C["C5. heavy minus light night trading, split on the previous 5 nights (bps per $)"])])]
    rows = [(g, label, v) for g, items in groups for label, v in items]
    fig, ax = plt.subplots(figsize=(W, 4.9))
    y = np.arange(len(rows))[::-1].astype(float)
    gap = 0
    ys, last = [], None
    for (g, _, _), yi in zip(rows, y):
        if last is not None and g != last:
            gap += 1.3
        ys.append(yi - gap)
        last = g
    ys = np.array(ys) + gap
    ax.axvspan(5, 95, color=LIGHT, lw=0)
    for yi, (g, label, v) in zip(ys, rows):
        pc = v["percentile"]
        out = pc < 5 or pc > 95
        ax.plot(pc, yi, "o", color=ORANGE if out else INK, ms=5, mec="white", mew=0.8)
        ax.text(101.5, yi, tx(f"{v['new_mean_bps']:+.2f} vs {v['base_mean_bps']:+.2f}".replace("-", "−")), va="center", fontsize=6.5, color=MUTED)
    ax.set_yticks(ys)
    ax.set_yticklabels([tx(r[1]) for r in rows], fontsize=7.5)
    starts = {}
    for yi, (g, _, _) in zip(ys, rows):
        starts.setdefault(g, yi)
    for g, yi in starts.items():
        ax.text(-2, yi + 0.75, g, fontsize=8, fontweight="bold", color=INK, ha="right", va="bottom", transform=ax.get_yaxis_transform() if False else ax.transData)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 5, 25, 50, 75, 95, 100])
    ax.set_xlabel("percentile of the new 7-day average among the baseline's 7-day averages")
    ax.set_ylim(min(ys) - 0.8, max(ys) + 1.6)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.text(101.5, max(ys) + 1.0, "new vs baseline", fontsize=6.5, color=MUTED, va="center")
    fig.tight_layout()
    save(fig, "summary.pdf")


if __name__ == "__main__":
    cumulative()
    pieces()
    path()
    summary()
