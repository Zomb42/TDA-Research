"""s57. Research with more stocks: peer quality and ring formation on the other 303 S&P 500 stocks, and the whole
S&P 500 as one set. Research only: the trading book stays the 200.

The design was fixed on December 12, 2026, before any of these numbers was computed on the new stocks or on the 503:
results/s57_more_stocks_research/DESIGN.md (hash and time in DESIGN.sha256; later changes listed in it).

  Part A (a test, Bonferroni 2): study 42's peer-quality score on the 303. TDA minus average linkage cut to group as
    many stocks as TDA, before 2024 and from 2024.
  Part B (description with pass marks set in advance): study 54's Parts A and B (birth and closing links, the vineyard)
    on the 303.
  Part C (description only, contains the 200): the 503 side by side. Group shape, how the two sets mix, peer quality,
    rings.

    python equity/studies/s57_more_stocks_research.py                        # code check on the 200 (Parts A, B)
    TDAEQ_UNIVERSE=rest python equity/studies/s57_more_stocks_research.py    # Parts A and B on the 303
    TDAEQ_UNIVERSE=all python equity/studies/s57_more_stocks_research.py     # Part C on the 503

Writes report_200.json, report_rest.json or report_all.json.
"""
import gzip
import json
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cut_tree
from sklearn.metrics import adjusted_rand_score

from tdaeq import clusters, data, evaluate, factors, late_day, plots, signals
from s02_peer_groups import HORIZON, WINDOW, nearest_peer_correlation, peer_correlation
from s54_ring_birth_and_closing import links_description, setup, vineyard
from s56_new_stocks_book_claims import shape_of_groups

STUDY = "s57_more_stocks_research"
TESTS, BLOCK, REPS = 2, 6, 1000
EARNINGS_FOLDERS = (data.REPO / "market_data/datasets/equity_earnings_sec_2026-12-07",
                    data.REPO / "market_data/datasets/equity_earnings_sec_rest_2026-12-11")


# ---------------------------------------------------------------- Part A: peer quality

def industry_codes(symbols):
    """Each stock's 4-digit SEC industry (SIC) code from the earnings downloads' company files; None where SEC has none."""
    tickers = {}
    for folder in EARNINGS_FOLDERS:
        with gzip.open(folder / "raw/company_tickers.json.gz") as stream:
            for r in json.load(stream).values():
                tickers.setdefault(r["ticker"], r["cik_str"])
    codes = []
    for s in symbols:
        cik, code = tickers.get(s.replace(".", "-")), None
        for folder in EARNINGS_FOLDERS if cik is not None else ():
            path = folder / "raw/submissions" / f"CIK{cik:010d}.json.gz"
            if path.exists():
                with gzip.open(path) as stream:
                    code = json.load(stream).get("sic")
                break
        codes.append(code if code and len(code) == 4 and code.isdigit() else None)
    return codes


def code_labels(codes, digits):
    keys = {}
    return np.array([keys.setdefault(c[:digits], len(keys)) if c else -1 for c in codes])


def matched_cut(distance, target):
    """Average linkage cut at the group count whose grouped stocks (groups of 2 or more) are closest to `target`."""
    ks = list(range(20, len(distance)))
    cuts = cut_tree(clusters.tree(distance, "average"), n_clusters=ks)
    best = None
    for i, k in enumerate(ks):
        lab = signals.drop_singletons(cuts[:, i])
        gap = abs(int((lab >= 0).sum()) - target)
        if best is None or gap < best[0]:
            best = (gap, lab, k)
    return best[1], best[2]


def peer_windows(panel, codes, n200=None):
    """Study 42's windows (every 20 traded days, future window ending before November 10) with the matched rival added.
    n200: on the 503, also score the 200's stocks with TDA peers chosen among the 200 alone."""
    first_unseen = int(np.searchsorted(panel.dates, data.FIRST_UNSEEN))
    codes = np.array(codes, dtype=object)
    rows = []
    for t in range(data.MIN_HISTORY, len(panel.dates) - HORIZON, HORIZON):
        if t + HORIZON >= first_unseen:
            continue
        later = panel.is_later(t + 1)
        if later != panel.is_later(t + HORIZON):
            continue
        cols = panel.eligible(t)
        geo = factors.geometry(panel.returns[t - WINDOW:t, cols], panel.market[t - WINDOW:t])
        fs = slice(t + 1, t + HORIZON + 1)
        future = panel.returns[fs, cols] - geo.alpha - np.outer(panel.market[fs], geo.beta)
        tda_lab = clusters.hdbscan_labels(geo.distance, 2, 1)
        top = peer_correlation(tda_lab, future)
        avg = peer_correlation(clusters.tree_labels(geo.distance, "average", 100), future)
        sec = peer_correlation(clusters.factorize(panel.sectors[cols]), future)
        nearest = nearest_peer_correlation(geo.distance, future)
        mlab, mk = matched_cut(geo.distance, int((tda_lab >= 0).sum()))
        matched = peer_correlation(mlab, future)
        both = np.isfinite(top) & np.isfinite(avg) & np.isfinite(sec)
        diff = lambda other: float(np.mean((top - other)[np.isfinite(top) & np.isfinite(other)]))
        row = {"period": "from 2024" if later else "before 2024", "stocks": len(cols),
               "tda_grouped": int((tda_lab >= 0).sum()), "matched_grouped": int((mlab >= 0).sum()), "matched_groups": mk,
               "tda_coverage": float(np.isfinite(top).mean()), "matched_coverage": float(np.isfinite(matched).mean()),
               "common_with_matched_coverage": float((np.isfinite(top) & np.isfinite(matched)).mean()),
               "TDA": float(np.mean(top[np.isfinite(top) & np.isfinite(matched)])),
               "matched": float(np.mean(matched[np.isfinite(top) & np.isfinite(matched)])),
               "TDA minus average linkage, matched cut": diff(matched),
               "TDA minus average linkage, 100 groups (study 42)": float(np.mean(top[both] - avg[both])),
               "TDA minus sectors": diff(sec), "TDA minus nearest 3 stocks": diff(nearest),
               "all stocks: TDA then nearest 3 minus matched then nearest 3": float(np.mean(
                   np.where(np.isfinite(top), top, nearest) - np.where(np.isfinite(matched), matched, nearest)))}
        for k in (80, 120):
            row[f"TDA minus average linkage, {k} groups"] = diff(peer_correlation(clusters.tree_labels(geo.distance, "average", k), future))
        for digits in (3, 4):
            row[f"TDA minus industry codes, {digits} digits"] = diff(peer_correlation(code_labels(codes[cols], digits), future))
            row[f"industry codes {digits} digits coverage"] = float(np.isfinite(peer_correlation(code_labels(codes[cols], digits), future)).mean())
        if n200 is not None:
            i2 = np.flatnonzero(cols < n200)
            alone = peer_correlation(clusters.hdbscan_labels(geo.distance[np.ix_(i2, i2)], 2, 1), future[:, i2])
            ok = np.isfinite(alone) & np.isfinite(top[i2])
            row["200's stocks: peers among the 503 minus peers among the 200"] = float(np.mean(top[i2][ok] - alone[ok]))
            row["200's stocks: share grouped in both builds"] = float(ok.mean())
            mixed = [((cols[tda_lab == l] < n200).any() and (cols[tda_lab == l] >= n200).any()) for l in np.unique(tda_lab[tda_lab >= 0])]
            row["TDA groups holding stocks from both sets"] = float(np.mean(mixed))
        rows.append(row)
    return pd.DataFrame(rows)


def summarize_windows(df, primary="TDA minus average linkage, matched cut"):
    out = {}
    for period, g in df.groupby("period"):
        d = {"windows": int(len(g))}
        for col in g.columns:
            if col == "period":
                continue
            x = g[col].to_numpy(float)
            if "minus" in col:
                m, lo, hi = evaluate.mean_ci(x, block=BLOCK)
                d[col] = {"value": m, "low": lo, "high": hi}
                if col == primary:
                    boot = x[evaluate.block_resamples(len(x), BLOCK, REPS, 0)].mean(axis=1)
                    a = 0.05 / TESTS
                    d[col].update(bonf_low=float(np.quantile(boot, a / 2)), bonf_high=float(np.quantile(boot, 1 - a / 2)))
                    d[col]["replicates"] = bool(d[col]["bonf_low"] > 0)
            else:
                d[col] = float(np.mean(x))
        out[period] = d
    return out


# ---------------------------------------------------------------- Part B: how rings are born and close

def ring_formation(ctx, su):
    A = links_description(ctx, su)
    B, vines, qt = vineyard(ctx, su)
    f1, f21 = A["found_again_pct"]["1 traded day(s) later"], A["found_again_pct"]["21 traded day(s) later"]
    conv = B["closed"]["converged_pct"]
    marks = {
        "B1 birth links bridge two TDA groups (at most 1% inside one)": A["birth_link_within_one_tda_group_pct"] <= 1,
        "B2 closing links within one sector less often than birth links": A["closing_link_within_one_sector_pct"] < A["birth_link_within_one_sector_pct"],
        "B3 closing link the least stable at 1 and 21 days": all(f["closing link"] < min(f["birth link"], f["drawn loop"]) for f in (f1, f21)),
        "B4 birth link within 10 points of the drawn loop the next day": abs(f1["birth link"] - f1["drawn loop"]) <= 10,
        "B5 days in the diagram at least 5 times the days significant": B["days_in_full_diagram_median"] >= 5 * B["days_significant_median"],
        "B6 each fading route at least 25%": 25 <= conv <= 75}
    return {"match_with_study_38": su.match, "A_links": A, "B_process": B, "pass_marks": marks}


# ---------------------------------------------------------------- Part C: the 503 side by side

def whole_market():
    p = data.load_panel(data.ALL, fix_corporate_actions=True)
    cache = plots.RESULTS / "_cache"
    G200 = np.load(cache / f"late_day_{data.ALL_PARTS[0]}.npz")["group"]
    Grest = np.load(cache / f"late_day_{data.ALL_PARTS[1]}.npz")["group"]
    n200 = G200.shape[1]
    assert n200 + Grest.shape[1] == p.returns.shape[1]
    keys = [set(json.loads(str(np.load(cache / f"rings_{v}.npz")["rings"])).keys()) for v in data.ALL_PARTS]
    row = {str(d.date()): t for t, d in enumerate(p.dates)}
    days = np.array(sorted(row[k] for k in keys[0] & keys[1]))
    gcache = cache / f"groups_{data.LATEST}.npz"
    if gcache.exists():
        group = np.load(gcache)["group"]
    else:                                                      # as late_day.load
        base = signals.build_state(p, plain_groups=None)
        daily = signals.build_state(p, refit=1, plain_groups=None)
        group = np.where(base.group == signals.NOT_USED, signals.NOT_USED, daily.group)
        np.savez(gcache, group=group)
    ctx = SimpleNamespace(panel=p, days=days, group=group)
    first_unseen = int(np.searchsorted(p.dates, data.FIRST_UNSEEN))
    seen = [t for t in days if t < first_unseen]
    sample = seen[::42]
    report = {"universe": "all", "stocks": int(p.returns.shape[1]), "stocks_from_the_200": int(n200), "days": int(len(days))}

    # C1 group shape
    geos = {t: factors.geometry(p.returns[t - WINDOW:t, p.eligible(t)], p.market[t - WINDOW:t]) for t in sample}
    plain = np.full(group.shape, signals.NOT_USED)
    for t in sample:
        cols = p.eligible(t)
        plain[t, cols] = matched_cut(geos[t].distance, int((group[t, cols] >= 0).sum()))[0]
    report["C1_group_shape"] = {"TDA, every traded day": shape_of_groups(p, group, seen, sample, geos),
                                "plain, as many stocks grouped as TDA (every 42nd day)": shape_of_groups(p, plain, sample, sample, geos)}

    # C2 mixing
    rows = []
    for t in seen:
        g = group[t]
        labs = np.unique(g[g >= 0])
        mixed = np.mean([(np.flatnonzero(g == l) < n200).any() and (np.flatnonzero(g == l) >= n200).any() for l in labs])
        mates = {"200": [], "rest": []}
        for l in labs:
            m = np.flatnonzero(g == l)
            k200 = (m < n200).sum()
            for i in m:
                if i < n200:
                    mates["200"].append((len(m) - k200) / (len(m) - 1))
                else:
                    mates["rest"].append(k200 / (len(m) - 1))
        r = {"mixed_groups": mixed, "mates_200_from_rest": np.mean(mates["200"]), "mates_rest_from_200": np.mean(mates["rest"])}
        for name, Gs, sl in (("200", G200, slice(0, n200)), ("rest", Grest, slice(n200, None))):
            a, b = Gs[t], g[sl]
            ok = (a >= 0) & (b >= 0)
            same_a = (a[:, None] == a[None, :]) & (a[:, None] >= 0)
            np.fill_diagonal(same_a, False)
            same_b = (b[:, None] == b[None, :]) & (b[:, None] >= 0)
            r[f"{name}_pairs_still_together"] = same_b[same_a].mean() if same_a.any() else np.nan
            r[f"{name}_adjusted_rand"] = adjusted_rand_score(a[ok], b[ok]) if ok.sum() > 2 else np.nan
            r[f"{name}_grouped_alone"] = (a >= 0)[a != signals.NOT_USED].mean()
            r[f"{name}_grouped_in_503"] = (b >= 0)[a != signals.NOT_USED].mean()
        rows.append(r)
    report["C2_mixing"] = {k: float(v) for k, v in pd.DataFrame(rows).mean().items()}

    # C4 rings (before C3, which reloads the panel)
    su = setup(ctx)
    form = ring_formation(ctx, su)
    per_day = su.sig[su.sig.seen].groupby("t").size().reindex(seen, fill_value=0)
    on_ring, rings = np.load(cache / f"rings_{data.LATEST}.npz")["on_ring"], su.rings     # written by setup()
    sym = {s: i for i, s in enumerate(p.symbols)}
    flat = [m for day, rs in rings.items() if row[day] < first_unseen for _, _, _, m in rs]
    elig = np.zeros(p.returns.shape, bool)
    for t in seen:
        elig[t, p.eligible(t)] = True
    ring_cells = on_ring[seen]
    form["C4_extra"] = {
        "significant_rings_per_day_median": float(per_day.median()), "days_with_a_ring_pct": 100 * float((per_day > 0).mean()),
        "loop_size_median": float(np.median([len(m) for m in flat])),
        "ring_stock_days_from_the_200_pct": 100 * float(ring_cells[:, :n200].sum() / ring_cells.sum()),
        "eligible_stock_days_from_the_200_pct": 100 * float(elig[seen][:, :n200].sum() / elig[seen].sum()),
        "rings_holding_stocks_from_both_sets_pct": 100 * float(np.mean([any(sym[s] < n200 for s in m) and any(sym[s] >= n200 for s in m) for m in flat]))}
    report["C4_rings"] = form

    # C3 peer quality, as Part A (study 42 used the panel without the corporate-action fix)
    p0 = data.load_panel(data.ALL)
    report["C3_peer_quality"] = summarize_windows(peer_windows(p0, industry_codes(p0.symbols), n200=n200))
    return report


def main():
    np.seterr(invalid="ignore", divide="ignore")
    warnings.filterwarnings("ignore")
    universe = data.UNIVERSE or "200"
    out = plots.folder(STUDY)
    if universe == "all":
        report = whole_market()
    else:
        panel = data.load_panel() if universe == "200" else data.load_panel(data.LATEST)   # study 42 used CURRENT
        report = {"universe": universe, "A_peer_quality": summarize_windows(peer_windows(panel, industry_codes(panel.symbols)))}
        print(json.dumps({k: v.get("TDA minus average linkage, matched cut") for k, v in report["A_peer_quality"].items()}, indent=1, default=float))
        ctx = late_day.load()
        report["B_ring_formation"] = ring_formation(ctx, setup(ctx))
        print(json.dumps(report["B_ring_formation"]["pass_marks"], indent=1))
    (out / f"report_{universe}.json").write_text(json.dumps(report, indent=2, default=lambda v: float(v) if np.isscalar(v) else str(v)))


if __name__ == "__main__":
    main()
