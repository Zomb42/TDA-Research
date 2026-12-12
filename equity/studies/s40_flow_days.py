"""s40. Heavy-flow days: is the late-day reversal stronger when big closing orders are known to pile up?

The usual explanation of the late-day reversal is temporary pressure: large orders that must be done by the
close push prices, and the push fades overnight. On some days that pressure is known in advance to be heavy:

  month-end           last trading day of each month (fund rebalancing; MSCI reviews take effect on some)
  options expiry      third Friday of a month (the trading day before it if it is a holiday), quarter months
                      excluded
  quarterly           third Friday of March, June, September and December: index options and futures expire
                      and the S&P 500 and Nasdaq-100 quarterly changes take effect at that close
  Russell             the last Friday of June, the yearly Russell index reconstitution (reported only: 10 days)

All are known from the calendar alone, before the day. No new data.

Data to December 4, 2026; results on 2017 - November 9. Recommended book, fast timing (3:50), sold at the
official opening-auction price (study 36).

Design fixed before results:
  Tests, Bonferroni 3: mean book return (bps a day) on month-ends, options-expiry days and quarterly days, each
      minus the mean on ordinary days (days in none of the sets). Days of each set are far apart, so the interval
      comes from resampling days, 10,000 draws.
  Reported without tests: the book's risk on each kind of day; its return split into 3:50 -> close and
      close -> next official open; and one sizing rule fixed here: double size on month-ends and quarterly
      days, with its Sharpe difference against constant size (60-day blocks).

    conda run -n tda python equity/studies/s40_flow_days.py
"""
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, late_day, plots
from s33_day_night import diff_test

STUDY = "s40_flow_days"


def flow_days(dates):
    """Boolean Series per kind of day, indexed by `dates` (a trading calendar)."""
    d = pd.Series(dates, index=dates)
    month = d.dt.to_period("M")
    month_end = (month != month.shift(-1)) & month.shift(-1).notna()         # the calendar's last month may be partial
    third_friday = pd.Series(False, index=dates)
    russell = pd.Series(False, index=dates)
    for m in month.unique():
        first = m.to_timestamp()
        friday = first + pd.offsets.Week(weekday=4) * (1 if first.weekday() != 4 else 0)
        target = friday + pd.Timedelta(weeks=2)                         # the third Friday
        on_or_before = d[(d <= target) & (month == m)]
        if len(on_or_before) and target <= d.iloc[-1]:
            third_friday[on_or_before.index[-1]] = True
        if m.month == 6:
            last_friday = m.to_timestamp(how="end").normalize()
            last_friday -= pd.Timedelta(days=(last_friday.weekday() - 4) % 7)
            before = d[(d <= last_friday) & (month == m)]
            if len(before) and last_friday <= d.iloc[-1]:
                russell[before.index[-1]] = True
    quarterly = third_friday & d.dt.month.isin([3, 6, 9, 12])
    return {"month-end": month_end, "options expiry": third_friday & ~quarterly, "quarterly": quarterly, "Russell": russell}


def main():
    np.seterr(invalid="ignore", divide="ignore")
    ctx = late_day.load()
    fast, nxt = late_day.official_outcomes(ctx)
    ctx = dataclasses.replace(ctx, outcome=fast)
    p, dates, days = ctx.panel, ctx.dates, ctx.days
    seen = np.asarray(dates < data.FIRST_UNSEEN)
    out = plots.folder(STUDY)
    H = late_day.recommended(ctx, late_volume=False)
    total = pd.Series(np.nansum(H[days] * fast[days], axis=1), index=dates)
    late = pd.Series(np.nansum(H[days] * (p.close_raw / ctx.intraday["price_10"] - 1)[days], axis=1), index=dates)
    night = total - late
    kinds = {k: v.reindex(dates).fillna(False).to_numpy() for k, v in flow_days(p.dates).items()}
    ordinary = ~(kinds["month-end"] | kinds["options expiry"] | kinds["quarterly"] | kinds["Russell"])
    report = {"days": {}, "tests": {}, "sizing": {}}

    rng = np.random.default_rng(0)
    for k, mask in {**kinds, "ordinary": ordinary}.items():
        m = mask & seen
        report["days"][k] = {"days": int(m.sum()), "bps_per_day": float(total[m].mean() * 1e4),
                             "sd_bps": float(total[m].std() * 1e4), "days_up_pct": float(100 * (total[m] > 0).mean()),
                             "3:50 -> close bps": float(late[m].mean() * 1e4), "close -> open bps": float(night[m].mean() * 1e4)}
    o = (ordinary & seen)
    for k in ("month-end", "options expiry", "quarterly"):
        a, b = total[kinds[k] & seen].to_numpy(), total[o].to_numpy()
        draws = np.array([rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(10_000)]) * 1e4
        alpha = 0.05 / 3
        report["tests"][f"{k} minus ordinary days, bps"] = {
            "diff": float((a.mean() - b.mean()) * 1e4), "low": float(np.quantile(draws, 0.025)), "high": float(np.quantile(draws, 0.975)),
            "bonf_low": float(np.quantile(draws, alpha / 2)), "bonf_high": float(np.quantile(draws, 1 - alpha / 2))}
    size = np.where(kinds["month-end"] | kinds["quarterly"], 2.0, 1.0)
    sized = total * size
    report["sizing"] = {"constant": evaluate.sharpe(total[seen]), "double on month-ends and quarterly days": evaluate.sharpe(sized[seen]),
                        "difference": diff_test(sized[seen].to_numpy(), total[seen].to_numpy(), 1)}

    print(pd.DataFrame(report["days"]).T.round(2).to_string())
    print(pd.DataFrame(report["tests"]).T.round(2).to_string())
    print(json.dumps(report["sizing"], indent=1, default=float))
    pd.DataFrame({"total": total, "3:50 -> close": late, "close -> open": night,
                  **{k: v for k, v in kinds.items()}}).to_csv(out / "daily_returns.csv")
    (out / "report.json").write_text(json.dumps(report, indent=2, default=float))


if __name__ == "__main__":
    main()
