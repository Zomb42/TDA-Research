"""GET-only daily bars for the rest of the S&P 500: the stocks ranked after the 200-stock panel (study 55).

Same frozen iShares IVV holdings snapshot (October 27, 2026) and the same saved Alpaca asset list as the 200-stock
panel, copied byte for byte from it; eligible ranks 201 to the end (304 stocks; IP excluded for a vendor error, so 303), plus SPY. Reuses the original
downloader and its data checks (download_equity_expanded.py with RANKS set). Checks that no stock is in the 200.

    python market_data/download_equity_rest.py --out market_data/datasets/equity_daily_rest_2016_2026-12-04

The intraday bars, auction prints and earnings dates then use the existing scripts with --daily <this folder>.
"""
import argparse
import csv
import json
import shutil
import sys
from pathlib import Path

import download_equity_expanded as download

SOURCE = download.HERE / "datasets/equity_daily_expanded_2016_2026-12-04"
FIRST_RANK, LAST_RANK, END = 201, 10_000, "2026-12-04"
# Found by the first run on December 11, before any analysis: the vendor's adjusted bars for IP are negative on
# every day (2,747 bars; raw bars are fine), which fails the positive-price check.
EXCLUDE = {"IP": "vendor adjusted prices negative on every day (2,747 bars); raw bars fine"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    if out == SOURCE.resolve():
        parser.error("Output must be separate from the 200-stock panel")
    out.mkdir(parents=True, exist_ok=True)
    for name in ["ivv_holdings_source.csv", "holdings_retrieval.json", "alpaca_active_assets.json.gz"]:
        target = out / name
        if target.exists():
            if download.sha(target) != download.sha(SOURCE / name):
                raise ValueError(f"Frozen snapshot mismatch: {name}")
        else:
            shutil.copyfile(SOURCE / name, target)
    old = json.loads((SOURCE / "manifest.json").read_text())
    download.RANKS = (FIRST_RANK, LAST_RANK)
    download.EXCLUDE = EXCLUDE
    download.PLAN = dict(old["plan"], requested_end=END,
        purpose="study 55: replicate study 54 on stocks not used to find it; no reselection or retuning",
        universe_rule=f"IVV equity holdings ranked {FIRST_RANK} and below by published USD market value (ticker ascending "
                      "ties) that are active tradable Alpaca us_equity in the saved asset list; no legacy names; SPY benchmark",
        source_dataset=SOURCE.name, source_manifest_sha256=download.sha(SOURCE / "manifest.json"))
    saved_argv = sys.argv
    try:
        sys.argv = [str(Path(download.__file__)), "--out", str(out)]
        download.main()
    finally:
        sys.argv = saved_argv
    read = lambda folder: {r["symbol"] for r in csv.DictReader((folder / "universe.csv").open()) if r["role"] == "equity"}
    shared = read(out) & read(SOURCE)
    if shared:
        raise ValueError(f"Stocks also in the 200-stock panel: {sorted(shared)}")
    print(f"{len(read(out))} stocks, none in the 200-stock panel", flush=True)


if __name__ == "__main__":
    main()
