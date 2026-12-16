"""The late-day reversal book, and reversals in other windows, on the first seven nights and days of overnight
exchange trading (December 4 - 15, 2026), against the 2024 - December 3 baseline.

Design: DESIGN.md, fixed before any result after December 4 was seen; its SHA-256 is saved with the results.
Uses the project's own code (equity/tdaeq and study helpers) through paths.py, which points it at the data in
after_dec6/data and keeps every cache and output in after_dec6/results. Before costs.

    /Users/derickshi/anaconda3/envs/tda/bin/python after_dec6/study.py
"""
import paths  # noqa: F401  (first: redirects tdaeq to this folder's data and results)

import dataclasses
import gzip
import hashlib
import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, extended, late_day, signals, volume
from s36_day_night_pieces import half_hour_closes
from s41_headline import vwap_350_400
from s48_volume_and_reversal import matched_gap, per_dollar
from s61_final_numbers import combine, day_arm

OUT = paths.RESULTS / "after_dec6"
NY = ZoneInfo("America/New_York")
NEW_NIGHTS = (pd.Timestamp("2026-12-04"), pd.Timestamp("2026-12-14"))   # entry dates of the new nights
NEW_DAYS = (pd.Timestamp("2026-12-07"), pd.Timestamp("2026-12-15"))     # the new day sessions
BASE = (pd.Timestamp("2024-01-01"), pd.Timestamp("2026-12-03"))
FULL_FROM = pd.Timestamp("2017-02-02")
BOATS_FROM = pd.Timestamp("2024-09-01")
MAX_SPREAD_BPS = 200
MOMENTS = ["close+30", "close+240", "00:00", "04:00", "04:00_boats", "08:00", "open"]


# ------------------------------------------------------------------ yardstick
def typical(base, new, consecutive):
    """Where the new days' average falls among 7-day averages of the baseline (bps).
    consecutive=True: every run of len(new) consecutive baseline days; False: len(new) days drawn at random."""
    b = np.asarray(base, float)
    b = b[np.isfinite(b)]
    x = np.asarray(new, float)
    x = x[np.isfinite(x)]
    k = len(x)
    if k == 0 or len(b) < 20:
        return {"new_days": k}
    if consecutive:
        means = pd.Series(b).rolling(k).mean().dropna().to_numpy()
    else:
        means = np.random.default_rng(0).choice(b, size=(10000, k)).mean(axis=1)
    sd = b.std(ddof=1)
    return {"new_mean_bps": 1e4 * x.mean(), "new_days": k, "new_up_days": int((x > 0).sum()), "new_total_bps": 1e4 * x.sum(),
            "new_by_day_bps": [round(1e4 * v, 3) for v in x],
            "base_mean_bps": 1e4 * b.mean(), "base_sd_bps": 1e4 * sd, "base_days": int(len(b)),
            "base_sharpe": float(b.mean() / sd * np.sqrt(252)) if sd > 0 else np.nan,
            "range_5_bps": 1e4 * float(np.quantile(means, 0.05)), "range_95_bps": 1e4 * float(np.quantile(means, 0.95)),
            "percentile": 100 * float((means <= x.mean()).mean()), "range_from": "consecutive runs" if consecutive else "random draws"}


def compare(series, new_window, consecutive=True, base_from=BASE[0]):
    s = series.dropna()
    base = s[(s.index >= base_from) & (s.index <= BASE[1])]
    new = s[(s.index >= new_window[0]) & (s.index <= new_window[1])]
    return typical(base, new, consecutive)


def cumulative_band(series, k=7):
    """5th and 95th percentile of the running total after 1..k consecutive baseline days (bps)."""
    s = series[(series.index >= BASE[0]) & (series.index <= BASE[1])].dropna()
    return {h: [1e4 * float(np.quantile(s.rolling(h).sum().dropna(), q)) for q in (0.05, 0.95)] for h in range(1, k + 1)}


# ------------------------------------------------------------------ loaders
def load_quotes(panel):
    """Best bid / offer midpoints at the night's moments, row t = the night that starts on day t (every 5th night
    before December 4, every night from December 4). Midpoint NaN where the quoted spread is over 200 bps.
    Before December 4 the 4 am quote is Blue Ocean's (the only night venue), so it fills both 04:00 columns."""
    files = sorted((paths.NIGHT_QUOTES / "raw").glob("*.json.gz"))
    col = {s: i for i, s in enumerate(panel.symbols)}
    row = {str(d.date()): t for t, d in enumerate(panel.dates)}
    shape = panel.close_raw.shape
    q = {f"{k}_{m}": np.full(shape, np.nan) for m in MOMENTS for k in ("mid", "spread")}
    q |= {f"spy_mid_{m}": np.full(len(panel.dates), np.nan) for m in MOMENTS}
    q["sampled"] = np.zeros(len(panel.dates), bool)
    for path in files:
        d = json.load(gzip.open(path))
        t = row.get(d["date"])
        if t is None:
            continue
        q["sampled"][t] = True
        moments = dict(d["moments"])
        if "04:00_boats" not in moments and "04:00" in moments:
            moments["04:00_boats"] = moments["04:00"]
        for m, v in moments.items():
            for symbol, x in v["symbols"].items():
                mid = (x["bp"] + x["ap"]) / 2
                spread = (x["ap"] - x["bp"]) / mid * 1e4
                if symbol == "SPY":
                    if spread <= MAX_SPREAD_BPS:
                        q[f"spy_mid_{m}"][t] = mid
                elif symbol in col:
                    i = col[symbol]
                    q[f"spread_{m}"][t, i] = spread
                    if spread <= MAX_SPREAD_BPS:
                        q[f"mid_{m}"][t, i] = mid
    return q


def night_bars(panel, kind):
    """Trades from 20:00 the evening before day t to 04:00 on day t (row t): shares, and the last trade by 00:00 and
    by 04:00. kind "overnight" = Blue Ocean (from September 2024), "night_sip" = consolidated feed (from Dec 6, 2026).
    Rows with a file get 0 shares for symbols with no bar."""
    col = {s: i for i, s in enumerate(panel.symbols)}
    row = {str(d.date()): t for t, d in enumerate(panel.dates)}
    shape = panel.close_raw.shape
    out = {k: np.full(shape, np.nan) for k in ("shares", "last_0000", "last_0400")}
    out["has_file"] = np.zeros(len(panel.dates), bool)
    for path in sorted((data.EXTENDED / "raw" / kind).glob("*.json.gz")):
        d = json.load(gzip.open(path))
        t = row.get(d["date"])
        if t is None:
            continue
        out["has_file"][t] = True
        out["shares"][t] = 0.0
        start = datetime.fromisoformat(f"{d['date']}T20:00:00").replace(tzinfo=NY) - timedelta(days=1)
        for symbol, bars in d["bars"].items():
            i = col.get(symbol)
            if i is None or not bars:
                continue
            out["shares"][t, i] = sum(b["v"] for b in bars)
            out["last_0000"][t, i], out["last_0400"][t, i] = extended._last_before(bars, start, [240, 480])
    return out


def carry(prices):
    out = [prices[0]]
    for x in prices[1:]:
        out.append(np.where(np.isfinite(x), x, out[-1]))
    return out


def shift_up(x):
    """Row t gets row t + 1 (the next trading day's value); the last row is NaN."""
    return np.concatenate([x[1:], np.full((1,) + x.shape[1:], np.nan)])


def book_sum(h, x, rows, dates):
    return pd.Series(np.nansum(h[rows] * x[rows], axis=1), index=dates[rows])


def main():
    np.seterr(invalid="ignore", divide="ignore")
    OUT.mkdir(parents=True, exist_ok=True)
    R = {"design_sha256": hashlib.sha256((paths.HERE / "DESIGN.md").read_bytes()).hexdigest(),
         "data": {"daily": data.LATEST, "intraday": data.LATEST_INTRADAY, "earnings": str(data.EARNINGS.relative_to(paths.HERE)),
                  "extended": data.EXTENDED.name, "night_quotes": paths.NIGHT_QUOTES.name}}

    ctx0 = late_day.load()
    p = ctx0.panel
    dates = p.dates
    n_days = len(dates)
    fast, nxt = late_day.official_outcomes(ctx0)
    ctx = dataclasses.replace(ctx0, outcome=fast)
    ext = extended.load(p)
    tonight, during, _ = late_day.earnings_nights(ctx)
    corp = data.corporate_actions(p)
    in_new_nights = (dates >= NEW_NIGHTS[0]) & (dates <= NEW_NIGHTS[1])
    R["new_nights"] = [str(d.date()) for d in dates[in_new_nights]]
    R["new_days"] = [str(d.date()) for d in dates[(dates >= NEW_DAYS[0]) & (dates <= NEW_DAYS[1])]]
    R["earnings_skipped_on_new_nights"] = {str(dates[t].date()): [p.symbols[i] for i in np.flatnonzero(tonight[t])]
                                           for t in np.flatnonzero(in_new_nights) if tonight[t].any()}

    # ------------------------------------------------------------ part 0: data checks
    oo = np.where(np.isfinite(ext["official_open"]), ext["official_open"], p.open_raw)
    oc = np.where(np.isfinite(ext["official_close"]), ext["official_close"], p.close_raw)
    checks = {}
    for label, (lo, hi) in {"baseline 2024 - Dec 4": (BASE[0], pd.Timestamp("2026-12-04")), "Dec 7 - 15": NEW_DAYS}.items():
        rows = (dates >= lo) & (dates <= hi)
        o_ok = np.isfinite(ext["official_open"][rows]) & np.isfinite(p.open_raw[rows])
        c_ok = np.isfinite(ext["official_close"][rows]) & np.isfinite(p.close_raw[rows])
        og = np.abs(p.open_raw[rows] / ext["official_open"][rows] - 1)[o_ok] * 1e4
        cg = np.abs(p.close_raw[rows] / ext["official_close"][rows] - 1)[c_ok] * 1e4
        ft = np.isclose(p.open_raw[rows], ext["first_trade"][rows], atol=0.005)[np.isfinite(ext["first_trade"][rows])]
        checks[label] = {"official open found %": 100 * float(o_ok.mean()), "daily open = official open %": 100 * float((og < 0.5).mean()),
                         "daily open = first trade after 9:30 %": 100 * float(ft.mean()),
                         "mean |daily open - official open| bps": float(og.mean()),
                         "daily close = official close %": 100 * float((cg < 0.5).mean()), "mean |daily close - official close| bps": float(cg.mean())}
    R["data checks"] = checks

    vol = volume.load(p)
    boats, sip = night_bars(p, "overnight"), night_bars(p, "night_sip")
    act = {}
    for label, bars, lo, hi in (("Blue Ocean, Sep 2024 - Dec 4", boats, BOATS_FROM, pd.Timestamp("2026-12-04")),
                                ("Blue Ocean, nights to Dec 7 - 15", boats, *NEW_DAYS),
                                ("all venues (consolidated feed), nights to Dec 7 - 15", sip, *NEW_DAYS)):
        rows = np.flatnonzero((dates >= lo) & (dates <= hi) & bars["has_file"])
        sh = bars["shares"][rows]
        regular = vol["shares"][rows - 1]                     # the session before the night
        ratio = sh / regular
        act[label] = {"nights": int(len(rows)), "stocks with a trade, % (average night)": 100 * float((sh > 0).mean()),
                      "night shares / regular session to 3:50, median stock-night %": 100 * float(np.nanmedian(ratio)),
                      "night shares / regular session, all stocks pooled %": 100 * float(np.nansum(sh) / np.nansum(regular[np.isfinite(sh)]))}
    R["night activity"] = act

    # ------------------------------------------------------------ part 1: the book as it is
    m = late_day.late_volume_weight(ctx)
    near = late_day.nearest_peer_weight(ctx)
    tda = late_day.holdings(ctx, "TDA", exclude=tonight, weight=near * m)
    pca = late_day.holdings(ctx, "PCA", 15, exclude=tonight, weight=m)
    book = late_day.blend(tda, pca)
    assert np.allclose(book, late_day.recommended(ctx))
    worked = (p.close_raw / vwap_350_400(ctx)) * (1 + nxt) - 1
    days, cd = ctx.days, ctx.dates
    S = {"night fast (the book)": book_sum(book, fast, days, dates), "night worked": book_sum(book, worked, days, dates),
         "night fast, TDA half alone": book_sum(tda, fast, days, dates), "night fast, PCA half alone": book_sum(pca, fast, days, dates)}
    last = n_days - 1                                           # December 15: a day session with no next open in the data
    ready = np.isfinite(ctx0.intraday["price_10"][last]).sum() >= 50
    ctx_d = dataclasses.replace(ctx0, days=np.r_[ctx0.days, last] if ready else ctx0.days)
    ctx_d = dataclasses.replace(ctx_d, dates=dates[ctx_d.days])
    d = day_arm(ctx_d)
    S["day arm"] = d["TDA + PCA"]
    S["day arm, PCA only"] = d["PCA only"]
    S["night fast + day"] = combine(S["night fast (the book)"], d["TDA + PCA"]).dropna()
    part1 = {}
    for k, s in S.items():
        window = NEW_DAYS if k.startswith("day arm") else NEW_NIGHTS
        full = s[(s.index >= FULL_FROM) & (s.index <= BASE[1])]
        sh, lo, hi = evaluate.sharpe_ci(full.to_numpy())
        part1[k] = {"full history 2017 - Dec 3": {"sharpe": sh, "low": lo, "high": hi, "bps_per_day": 1e4 * float(full.mean())},
                    **compare(s, window), "cumulative band": cumulative_band(s)}
    R["part 1"] = part1
    s61 = pd.read_csv(paths.REPO / "equity/results/s61_final_numbers/daily_returns.csv", index_col=0, parse_dates=True)
    mine = S["night fast (the book)"].reindex(s61.index)
    R["check: recomputed on the new data vintage vs study 61"] = {
        "night fast Sharpe, study 61 / here": [evaluate.sharpe(s61["3:50 signal / 3:50 fill"].fillna(0)), evaluate.sharpe(mine.fillna(0))],
        "daily correlation": float(mine.corr(s61["3:50 signal / 3:50 fill"])),
        "largest daily difference, bps": 1e4 * float((mine - s61["3:50 signal / 3:50 fill"]).abs().max())}
    pd.DataFrame(S).to_csv(OUT / "daily_part1.csv", float_format="%.8g")

    # ------------------------------------------------------------ part 2: where the night earns (fast book)
    q = load_quotes(p)
    entry = ctx.intraday["price_10"]
    rows_all = days[days < last]
    mid = lambda name: q[f"mid_{name}"]
    chain = carry([entry, oc, mid("close+30"), mid("close+240"), mid("00:00"), mid("04:00"), mid("08:00"), mid("open")])
    names = ["a. 3:50 -> close", "b. close -> 4:30 pm", "c. 4:30 -> 8 pm", "d1. 8 pm -> midnight", "d2. midnight -> 4 am",
             "e. 4 am -> 8 am", "f. 8 am -> pre-open", "g. opening auction"]
    piece = [(chain[k] - chain[k - 1]) / entry for k in range(1, len(chain))]
    piece.append(fast - (chain[-1] - entry) / entry)
    P = {nm: book_sum(book, x, rows_all, dates) for nm, x in zip(names, piece)}
    P["d. 8 pm -> 4 am (night session)"] = P["d1. 8 pm -> midnight"] + P["d2. midnight -> 4 am"]
    P["d+e. 8 pm -> 8 am"] = P["d. 8 pm -> 4 am (night session)"] + P["e. 4 am -> 8 am"]
    P["total (= the trade)"] = sum(P[nm] for nm in names)
    sampled = pd.Series(q["sampled"], index=dates)
    has4 = pd.Series(np.isfinite(q["mid_04:00"]).sum(axis=1) > 50, index=dates)
    part2 = {}
    for nm, s in P.items():
        s = s[sampled.reindex(s.index)]
        if nm in ("d1. 8 pm -> midnight", "d2. midnight -> 4 am", "d. 8 pm -> 4 am (night session)", "e. 4 am -> 8 am"):
            s = s[has4.reindex(s.index)]
            base_from = BOATS_FROM
        else:
            base_from = BASE[0]
        part2[nm] = compare(s, NEW_NIGHTS, consecutive=False, base_from=base_from)
    check_sum = (P["total (= the trade)"] - S["night fast (the book)"].reindex(P["total (= the trade)"].index)).abs().max()
    R["part 2"] = {"pieces, midpoints (bps a night)": part2, "check: pieces add up to the trade (max abs, bps)": 1e4 * float(check_sum)}

    # like for like at 4 am: Blue Ocean quotes on the new nights too
    chain_b = carry([entry, oc, mid("close+30"), mid("close+240"), mid("04:00_boats"), mid("08:00"), mid("open")])
    nb = book_sum(book, (chain_b[4] - chain_b[3]) / entry, rows_all, dates)
    R["part 2"]["night session at Blue Ocean's 4 am quote, new nights (bps a night)"] = compare(
        nb[sampled.reindex(nb.index) & has4.reindex(nb.index)], NEW_NIGHTS, consecutive=False, base_from=BOATS_FROM)

    # the same pieces at last-trade prices (every night; night trades: Blue Ocean before Dec 6, all venues after)
    night_last = {k: np.where(np.isfinite(shift_up(sip[k])), shift_up(sip[k]), shift_up(boats[k])) for k in ("last_0000", "last_0400")}
    chain_t = carry([entry, oc, ext["ah_30"], ext["ah_240"], night_last["last_0000"], night_last["last_0400"],
                     shift_up(ext["pm_240"]), shift_up(ext["pm_330"])])
    piece_t = [(chain_t[k] - chain_t[k - 1]) / entry for k in range(1, len(chain_t))] + [fast - (chain_t[-1] - entry) / entry]
    PT = {nm: book_sum(book, x, rows_all, dates) for nm, x in zip(names, piece_t)}
    PT["d. 8 pm -> 4 am (night session)"] = PT["d1. 8 pm -> midnight"] + PT["d2. midnight -> 4 am"]
    R["part 2"]["pieces, last trades (bps a night)"] = {
        nm: compare(s, NEW_NIGHTS, base_from=BOATS_FROM if nm.startswith(("d", "e")) else BASE[0]) for nm, s in PT.items()}

    # position-weighted half-spread at each checkpoint
    spreads = {}
    for mo in MOMENTS:
        sp = q[f"spread_{mo}"]
        w = np.abs(book) * np.isfinite(sp)
        per_night = pd.Series(np.nansum(w * sp / 2, axis=1) / w.sum(axis=1), index=dates)
        got = per_night[sampled & (w.sum(axis=1) > 0)]
        base = got[(got.index >= (BOATS_FROM if mo.startswith("04") else BASE[0])) & (got.index <= BASE[1])]
        new = got[(got.index >= NEW_NIGHTS[0]) & (got.index <= NEW_NIGHTS[1])]
        spreads[mo] = {"baseline bps": float(base.median()) if len(base) else None, "new nights bps": float(new.median()) if len(new) else None}
    R["part 2"]["position-weighted half-spread (median night)"] = spreads

    # ------------------------------------------------------------ part 3: other exits (the path to the next 3:50)
    hh = half_hour_closes(p)                                  # days x stocks x 12: 10:00, 10:30, ..., 3:30
    open_next = shift_up(oo)
    day_pts = [shift_up(hh[:, :, k]) for k in range(12)] + [shift_up(entry)]
    day_chain = carry([open_next] + day_pts)[1:]
    path_names = ["close", "4:30 pm", "8 pm", "midnight", "4 am", "8 am", "pre-open", "official open"] + \
                 ["10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "1:00", "1:30", "2:00", "2:30", "3:00", "3:30", "3:50"]
    cum = [(chain[k] - entry) / entry for k in range(1, len(chain))] + [fast]
    cum += [(1 + fast) * x / open_next - 1 for x in day_chain]
    path = {}
    for nm, x in zip(path_names, cum):
        s = book_sum(book, x, rows_all, dates)
        keep = sampled.reindex(s.index)
        if nm in ("midnight", "4 am"):
            keep &= has4.reindex(s.index)
        path[nm] = compare(s[keep], NEW_NIGHTS, consecutive=False, base_from=BOATS_FROM if nm in ("midnight", "4 am") else BASE[0])
    R["part 3"] = {"cumulative from the 3:50 entry (bps)": path}

    # ------------------------------------------------------------ part 4: do other windows reverse?
    q800, q400, qopen = mid("close+240"), mid("04:00"), mid("open")
    p350 = entry
    shifted = lambda x: np.vstack([np.full((1,) + x.shape[1:], np.nan), x[:-1]])     # row r gets row r - 1
    shifted_mask = lambda x: np.vstack([np.zeros((1,) + x.shape[1:], bool), x[:-1]])
    night_out = tonight | corp
    windows = {}

    def run(name, sig, out, excl, rows, form="rank_ties", consecutive=True, window=NEW_NIGHTS, base_from=BASE[0], book_rows=None):
        ok = np.isfinite(sig) & np.isfinite(out)
        sig = np.where(ok, sig, np.nan)
        out = np.where(ok, out, np.nan)
        rows = np.array([t for t in rows if ok[t].sum() >= 30 and (ctx.group[t] != signals.NOT_USED).any()], int)
        c = dataclasses.replace(ctx, outcome=out, days=rows, dates=dates[rows])
        nw = late_day.nearest_peer_weight(c)
        h = late_day.blend(late_day.holdings(c, "TDA", exclude=excl, signal=sig, form=form, weight=nw),
                           late_day.holdings(c, "PCA", 15, exclude=excl, signal=sig, form=form))
        s = book_sum(h, out, rows, dates)
        windows[name] = s
        return s

    nights_ok = np.flatnonzero(np.isin(np.arange(n_days), rows_all))
    samp = np.flatnonzero(q["sampled"])
    samp = samp[samp < last]
    samp4 = np.array([t for t in samp if has4.iloc[t]], int)
    table = {}
    # 1-2: the book without the late-volume weight (its own ranks), to the open and to the close
    h0 = late_day.recommended(ctx, late_volume=False)
    windows["1. open-to-3:50 move -> 3:50 to official open"] = book_sum(h0, fast, days, dates)
    windows["2. open-to-3:50 move -> 3:50 to official close"] = book_sum(h0, oc / p350 - 1, days, dates)
    for k in ("1. open-to-3:50 move -> 3:50 to official open", "2. open-to-3:50 move -> 3:50 to official close"):
        table[k] = compare(windows[k], NEW_NIGHTS)
    # 3-5: night windows (row t = the night that starts on day t)
    sig_ah = np.log(q800 / oc)
    out = run("3. after hours (close -> 8 pm) -> 8 pm to 4 am", sig_ah, np.where(np.isfinite(q400), q400, q800) / q800 - 1, night_out, samp4)
    table["3. after hours (close -> 8 pm) -> 8 pm to 4 am"] = compare(out, NEW_NIGHTS, False, BOATS_FROM)
    to_open = lambda start: (1 + nxt) * p.close_raw / start - 1
    out = run("4. after hours (close -> 8 pm) -> 8 pm to official open", sig_ah, to_open(q800), night_out, samp)
    table["4. after hours (close -> 8 pm) -> 8 pm to official open"] = compare(out, NEW_NIGHTS, False)
    sig_night = np.log(q400 / q800)
    out = run("5. night session (8 pm -> 4 am) -> 4 am to official open", sig_night, to_open(q400), night_out, samp4)
    table["5. night session (8 pm -> 4 am) -> 4 am to official open"] = compare(out, NEW_NIGHTS, False, BOATS_FROM)
    # 6-11: windows that end in the next day's session (row r = that day; its night started on day r - 1)
    first_half = hh[:, :, 0] / oo - 1
    day_out = shifted_mask(night_out) | during
    out = run("6. night session (8 pm -> 4 am) -> open to 10:00", shifted(sig_night), first_half, day_out, samp4 + 1, window=NEW_DAYS)
    table["6. night session (8 pm -> 4 am) -> open to 10:00"] = compare(out, NEW_DAYS, False, BOATS_FROM)
    out = run("7. pre-market (4 am -> pre-open) -> open to 10:00", shifted(np.log(qopen / q400)), first_half, day_out, samp4 + 1, window=NEW_DAYS)
    table["7. pre-market (4 am -> pre-open) -> open to 10:00"] = compare(out, NEW_DAYS, False, BOATS_FROM)
    every_day = np.arange(1, n_days)
    sig_gap = shifted(np.log(1 + nxt))
    out = run("8. whole night (close -> official open) -> open to 10:00", sig_gap, first_half, day_out, every_day, window=NEW_DAYS)
    table["8. whole night (close -> official open) -> open to 10:00"] = compare(out, NEW_DAYS)
    rest_of_day = p350 / hh[:, :, 0] - 1
    out = run("9. whole night (close -> official open) -> 10:00 to 3:50", sig_gap, rest_of_day, day_out, every_day, window=NEW_DAYS)
    table["9. whole night (close -> official open) -> 10:00 to 3:50"] = compare(out, NEW_DAYS)
    day_only = shifted_mask(tonight) | during
    out = run("10. first half hour (open -> 10:00) -> 10:00 to 3:50", np.log(hh[:, :, 0] / oo), rest_of_day, day_only, every_day, window=NEW_DAYS)
    table["10. first half hour (open -> 10:00) -> 10:00 to 3:50"] = compare(out, NEW_DAYS)
    hh_c = np.stack(carry([hh[:, :, k] for k in range(12)]), axis=2)
    half = []
    for k in range(11):
        before = oo if k == 0 else hh_c[:, :, k - 1]
        half.append(run(f"11.{k}", np.log(hh_c[:, :, k] / before), hh_c[:, :, k + 1] / hh_c[:, :, k] - 1, day_only, every_day, window=NEW_DAYS))
    windows["11. one half hour -> the next half hour (average of 11)"] = pd.concat(half, axis=1).mean(axis=1)
    table["11. one half hour -> the next half hour (average of 11)"] = compare(windows["11. one half hour -> the next half hour (average of 11)"], NEW_DAYS)
    table["11. by pair (baseline bps)"] = {f"{k}": 1e4 * float(s[(s.index >= BASE[0]) & (s.index <= BASE[1])].mean()) for k, s in enumerate(half)}
    R["part 4"] = table
    pd.DataFrame({k: v for k, v in windows.items() if not k.startswith("11.") or k.startswith("11. ")}).to_csv(OUT / "daily_part4.csv", float_format="%.8g")

    # ------------------------------------------------------------ part 5: situations
    # (a) late-volume effect, study 48 / 56's measure (book without the weight, market removed, matched on move size)
    L = volume.abnormal(vol["late"] / vol["shares"])
    spy_night = np.r_[p.market_open[1:] / p.market_close[:-1], np.nan] * (ctx.intraday["spy_last_trade"] / ctx.intraday["spy_price_10"]) - 1
    m_all = fast - ctx.beta * spy_night[:, None]
    spy_signal = np.log(ctx.intraday["spy_price_10"] / ctx.intraday["spy_vwap_10"])
    size = np.abs((ctx.signal - ctx.beta * spy_signal[:, None]) / ctx.sigma)
    gap = {}
    for t in days:
        live = (h0[t] != 0) & np.isfinite(m_all[t]) & np.isfinite(size[t])
        if live.sum() >= 30:
            gap[dates[t]] = matched_gap(h0[t], m_all[t], L[t], size[t], live)[0]
    gap = pd.Series(gap)
    R["part 5"] = {"late-volume effect (bps per $, heavy minus light third of late concentration)": compare(gap, NEW_NIGHTS),
                   "late-volume effect, full history to Dec 3 (study 61: +1.30)": 1e4 * float(gap[gap.index <= BASE[1]].mean())}
    # (b) heavy against light night trading
    night_sh = np.where(shift_up(sip["has_file"].astype(float))[:, None] > 0, shift_up(sip["shares"]), shift_up(boats["shares"]))
    ratio = night_sh / vol["shares"]
    spy_piece = (q["spy_mid_04:00"] - q["spy_mid_close+240"]) / ctx.intraday["spy_price_10"]
    night_piece = (np.where(np.isfinite(q400), q400, q800) - q800) / entry - ctx.beta * spy_piece[:, None]
    heavy_light = {"full trade": {}, "night session piece": {}}
    for t in rows_all:
        live = (book[t] != 0) & np.isfinite(ratio[t]) & np.isfinite(m_all[t])
        if live.sum() < 30:
            continue
        cut = np.median(ratio[t, live])
        hv, lt = live & (ratio[t] > cut), live & (ratio[t] <= cut)
        heavy_light["full trade"][dates[t]] = per_dollar(book[t], m_all[t], hv) - per_dollar(book[t], m_all[t], lt)
        ok = np.isfinite(night_piece[t]) & np.isfinite(q800[t])
        if q["sampled"][t] and has4.iloc[t] and np.isfinite(spy_piece[t]):
            heavy_light["night session piece"][dates[t]] = per_dollar(book[t], night_piece[t], hv & ok) - per_dollar(book[t], night_piece[t], lt & ok)
    R["part 5"]["heavy minus light night trading, full trade (bps per $)"] = compare(pd.Series(heavy_light["full trade"]), NEW_NIGHTS, base_from=BOATS_FROM)
    R["part 5"]["heavy minus light night trading, night-session piece (bps per $)"] = compare(
        pd.Series(heavy_light["night session piece"]), NEW_NIGHTS, False, BOATS_FROM)

    # ------------------------------------------------------------ part 6: checks added after the first run
    C = {}
    # C1. the every-5th-night sample against all nights (the sample tilts to Thursdays and Fridays from 2024)
    night = S["night fast (the book)"]
    in_base = (night.index >= BASE[0]) & (night.index <= BASE[1])
    is_samp = sampled.reindex(night.index).to_numpy()
    C["C1. book on sampled vs all baseline nights (bps)"] = {
        "sampled": 1e4 * float(night[in_base & is_samp].mean()), "other": 1e4 * float(night[in_base & ~is_samp].mean()),
        "all": 1e4 * float(night[in_base].mean()), "sampled nights by weekday (Mon=0)": night[in_base & is_samp].index.dayofweek.value_counts().sort_index().to_dict()}
    # C2. half-spreads without stub quotes dominating: position-weighted median, and the share of positions quoted <= 200 bps
    spreads2 = {}
    for mo in MOMENTS:
        sp = q[f"spread_{mo}"]
        med, usable = {}, {}
        for t in rows_all:
            if not q["sampled"][t] or not (book[t] != 0).any():
                continue
            w = np.abs(book[t])
            ok = np.isfinite(sp[t]) & (w > 0)
            if ok.sum() < 30:
                continue
            o = np.argsort(sp[t, ok])
            cw = np.cumsum(w[ok][o]) / w[ok].sum()
            med[dates[t]] = sp[t, ok][o][np.searchsorted(cw, 0.5)] / 2
            usable[dates[t]] = float((w * (sp[t] <= MAX_SPREAD_BPS)).sum() / w.sum())
        med, usable = pd.Series(med, dtype=float), pd.Series(usable, dtype=float)
        lo = BOATS_FROM if mo.startswith("04") else BASE[0]
        pick = lambda s, a, b: s[(s.index >= a) & (s.index <= b)]
        spreads2[mo] = {"baseline: weighted-median half-spread bps": float(pick(med, lo, BASE[1]).median()) if len(pick(med, lo, BASE[1])) else None,
                        "new: weighted-median half-spread bps": float(pick(med, *NEW_NIGHTS).median()) if len(pick(med, *NEW_NIGHTS)) else None,
                        "baseline: % of positions with a usable quote": 100 * float(pick(usable, lo, BASE[1]).mean()) if len(pick(usable, lo, BASE[1])) else None,
                        "new: % of positions with a usable quote": 100 * float(pick(usable, *NEW_NIGHTS).mean()) if len(pick(usable, *NEW_NIGHTS)) else None}
    C["C2. half-spreads, robust"] = spreads2
    # C3. night windows 3-5 with the move measured at last trades, so the midpoint that starts the bet is not in the signal
    ah240 = ext["ah_240"]
    trade_400 = carry([ah240, night_last["last_0400"]])[1]
    sig_ah_t = np.log(np.where(np.isfinite(ah240), ah240, oc) / oc)
    s3 = run("3t", sig_ah_t, np.where(np.isfinite(q400), q400, q800) / q800 - 1, night_out, samp4)
    s4 = run("4t", sig_ah_t, to_open(q800), night_out, samp)
    s5 = run("5t", np.log(trade_400 / np.where(np.isfinite(ah240), ah240, oc)), to_open(q400), night_out, samp4)
    C["C3. night windows, move at last trades, bet from the midpoint (bps per $)"] = {
        "3. after hours -> 8 pm to 4 am": compare(s3, NEW_NIGHTS, False, BOATS_FROM),
        "4. after hours -> 8 pm to official open": compare(s4, NEW_NIGHTS, False),
        "5. night session -> 4 am to official open": compare(s5, NEW_NIGHTS, False, BOATS_FROM)}
    # C4. the path at last-trade prices on every baseline night (no sample)
    cum_t = [(chain_t[k] - entry) / entry for k in range(1, len(chain_t))] + [fast]
    cum_t += [(1 + fast) * x / open_next - 1 for x in day_chain]
    path_t = {}
    for nm, x in zip(path_names, cum_t):
        s = book_sum(book, x, rows_all, dates)
        path_t[nm] = compare(s, NEW_NIGHTS, base_from=BOATS_FROM if nm in ("midnight", "4 am") else BASE[0])
    C["C4. path from the 3:50 entry at last trades, every night (bps)"] = path_t
    # C5. heavy against light night trading, split on the previous 5 nights' night share (known at 3:50)
    prev_ratio = pd.DataFrame(ratio).shift(1).rolling(5, min_periods=3).mean().to_numpy()
    by_prev, where = {}, {}
    names_mid = {"3:50 -> close": piece[0], "close -> 8 pm": piece[1] + piece[2], "8 pm -> 4 am": piece[3] + piece[4],
                 "4 am -> official open": piece[5] + piece[6] + piece[7]}
    for t in rows_all:
        live = (book[t] != 0) & np.isfinite(prev_ratio[t]) & np.isfinite(m_all[t])
        if live.sum() >= 30:
            cut = np.median(prev_ratio[t, live])
            hv, lt = live & (prev_ratio[t] > cut), live & (prev_ratio[t] <= cut)
            by_prev[dates[t]] = per_dollar(book[t], m_all[t], hv) - per_dollar(book[t], m_all[t], lt)
        if in_new_nights[t]:
            live = (book[t] != 0) & np.isfinite(ratio[t])
            cut = np.median(ratio[t, live])
            hv, lt = live & (ratio[t] > cut), live & (ratio[t] <= cut)
            where[str(dates[t].date())] = {k: 1e4 * (per_dollar(book[t], x[t], hv) - per_dollar(book[t], x[t], lt)) for k, x in names_mid.items()}
    C["C5. heavy minus light night trading, split on the previous 5 nights (bps per $)"] = compare(pd.Series(by_prev), NEW_NIGHTS, base_from=BOATS_FROM)
    C["C5. where the same-night split's gap came from, new nights (bps per $, raw prices, market not removed)"] = {
        "average": {k: float(np.mean([v[k] for v in where.values()])) for k in names_mid}, "by night": where}
    R["part 6 (added after the first run)"] = C
    pd.DataFrame({k: v for k, v in P.items()}).to_csv(OUT / "daily_part2_midpoint_pieces.csv", float_format="%.8g")
    pd.DataFrame({k: v for k, v in PT.items()}).to_csv(OUT / "daily_part2_trade_pieces.csv", float_format="%.8g")

    (OUT / "report.json").write_text(json.dumps(R, indent=2, default=float))
    print(json.dumps({"checks": R["check: recomputed on the new data vintage vs study 61"], "pieces add up": R["part 2"]["check: pieces add up to the trade (max abs, bps)"],
                      "data checks": R["data checks"]}, indent=1, default=float))


if __name__ == "__main__":
    main()
