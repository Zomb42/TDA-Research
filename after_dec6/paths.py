"""Point the project's equity code (equity/tdaeq and the study helpers) at the data in after_dec6/data, and keep
every cache and output inside after_dec6/results. Import this module before anything from tdaeq.

Nothing under equity/ or market_data/ is changed: the redirection is done in memory, by replacing a few module
settings (data.LATEST and friends, data.dataset_folder, plots.RESULTS) when this file is imported.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA = HERE / "data"
RESULTS = HERE / "results"

if os.environ.get("TDAEQ_UNIVERSE"):
    raise SystemExit("after_dec6 uses the 200-stock book only: unset TDAEQ_UNIVERSE")
sys.path.insert(0, str(REPO / "equity"))
sys.path.insert(0, str(REPO / "equity" / "studies"))

from tdaeq import data, plots     # noqa: E402

data.LATEST = "equity_daily_expanded_2016_2026-12-15"
data.LATEST_INTRADAY = "equity_intraday_2017_2026-12-15"
data.EARNINGS = DATA / "equity_earnings_sec_2026-12-16" / "earnings_8k.csv"
data.EXTENDED = DATA / "equity_extended_hours_2017_2026-12-15"
NIGHT_QUOTES = DATA / "night_quotes_2017_2026-12-15"

_project_folder = data.dataset_folder


def dataset_folder(vintage):
    """This folder's datasets first, then the project's (read only)."""
    return DATA / vintage if (DATA / vintage).exists() else _project_folder(vintage)


data.dataset_folder = dataset_folder
plots.RESULTS = RESULTS

from tdaeq import volume          # noqa: E402  (its defaults were bound when it was imported)

volume.load.__defaults__ = (data.LATEST_INTRADAY,)
volume.opening.__defaults__ = (data.LATEST_INTRADAY,)
