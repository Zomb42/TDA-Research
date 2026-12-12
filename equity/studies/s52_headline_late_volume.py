"""s52. The headline numbers of RESULTS.md with the late-volume weight in the recommended book (studies 48-51).

Asked December 11: the user chose to add the weight to the recommendation. This repeats study 41 exactly, with
every book weighted the same way (tdaeq.late_day.recommended's default from study 51 on):
  - the 3:50 versions use late concentration up to 3:50 (share of open-3:50 volume traded 3:00-3:50);
  - the 3:40 versions use it up to 3:40 (share of open-3:40 volume traded 3:00-3:40), so nothing after the
    signal is used;
  - the PCA-only comparison and the earnings-calendar books carry the same weight, so the TDA comparison and the
    calendar table stay like for like;
  - the ladder gets a fifth step.
The weight was found after the fact (study 48), so these numbers are not a clean test; study 41 keeps the book
without it.

    conda run -n tda python equity/studies/s52_headline_late_volume.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import json

import numpy as np
import pandas as pd

from tdaeq import data, evaluate, plots
from s33_day_night import diff_test
from s41_headline import main

STUDY = "s52_headline_late_volume"


def day_and_night():
    """Study 45's day + night table with the weighted night books, and the unseen days in detail."""
    s52 = pd.read_csv(plots.RESULTS / STUDY / "daily_returns.csv", index_col=0, parse_dates=True)
    s41 = pd.read_csv(plots.RESULTS / "s41_headline/daily_returns.csv", index_col=0, parse_dates=True)
    s36 = pd.read_csv(plots.RESULTS / "s36_day_night_pieces/daily_returns.csv", index_col=0, parse_dates=True)
    day = s36["day signal whole move (study 35) | TDA + PCA"].reindex(s52.index).fillna(0)
    risk = lambda r: r.rolling(126, min_periods=60).std().shift(1)
    combine = lambda n, d: n + (risk(n) / risk(d)).fillna(1.0).clip(0.25, 4) * d
    seen, early = s52.index < data.FIRST_UNSEEN, s52.index < data.SPLIT
    out = {}
    for name, col in (("fast", "3:50 signal / 3:50 fill"), ("worked", "3:50 signal / 3:50-4:00 average fill")):
        new, old = combine(s52[col].fillna(0), day), combine(s41[col].reindex(s52.index).fillna(0), day)
        sh, lo, hi = evaluate.sharpe_ci(new[seen].to_numpy())
        out[f"night {name} + day"] = {"sharpe": sh, "low": lo, "high": hi, "before_2024": evaluate.sharpe(new[seen & early]),
                                      "from_2024": evaluate.sharpe(new[seen & ~early]), "bps_per_day": 1e4 * float(new[seen].mean()),
                                      "unseen_bps_per_day": 1e4 * float(new[~seen].mean()),
                                      "pct_per_year_10x": evaluate.performance(10 * new[seen].to_numpy())["cagr_pct"],
                                      "without_the_weight_study_45": evaluate.sharpe(old[seen].to_numpy()),
                                      "gain": diff_test(new[seen].to_numpy(), old[seen].to_numpy(), 1)}
        x = s52[col][~seen].dropna()
        out[f"unseen, {name}"] = {"days": int(len(x)), "bps_per_day": 1e4 * float(x.mean()), "positive_days": int((x > 0).sum()),
                                  "largest_day": str(x.idxmax().date()), "largest_day_bps": 1e4 * float(x.max()), "total_bps": 1e4 * float(x.sum()),
                                  "expected_bps_per_day": 1e4 * float(s52[col][seen].mean())}
    print(json.dumps(out, indent=1, default=lambda v: round(float(v), 3)))
    (plots.RESULTS / STUDY / "day_and_night.json").write_text(json.dumps(out, indent=2, default=float))


if __name__ == "__main__":
    main(STUDY, late_volume=True)
    day_and_night()
