# After December 6: a first look at overnight exchange trading

**What this is.** A quick look at the late-day reversal book over December 4 – 15, 2026, the first seven nights and days after US exchanges opened a night session (9 pm – 4 am, from December 6). The note is [report/after_dec6.pdf](report/after_dec6.pdf), built from `report/after_dec6.md`.

**Kept separate on purpose** (user, December 16). Nothing in `equity/`, `market_data/`, `report/` or `presentation/` was changed, and the main report's numbers still end on December 3. The project's code is used read-only through `paths.py`.

## Results in brief (before costs)

- **The book behaved normally.** Every number sat inside the range of ordinary 7-day stretches from 2024 – December 3:
  - night book, fast fill: 0.99 bps a night (40th percentile);
  - night book, worked fill: 1.79;
  - day arm: 1.38;
  - night + day: 2.49.
- **The new night session did not move where the book earns.** The book still earns around the close. The night adds about +0.6 bps, as Blue Ocean nights did before.
- **The closing auction went against the book on 6 of 7 nights.** Worth watching.
- **Moves in nearly every window, day or night, still partly reverse.** After-hours moves reversed in the night session a little more than usual. Night half-spreads of 50 – 150 bps make the night windows untradable.
- **Too early to tell.** Telling a halving of the edge from no change needs about a year of data.

## Files

| File | What it does |
|---|---|
| `DESIGN.md` | The tests, fixed before any result after December 4 was seen (its SHA-256 is in the results) |
| `paths.py` | Points `equity/tdaeq` at `data/` and keeps every cache in `results/` (in memory; no project file changes) |
| `study.py` | Every number: the book, the night's pieces, other exits, other windows, situations, and checks added after the first run → `results/after_dec6/report.json` and daily CSVs |
| `get_night_data.py` | Downloads 8 pm – 4 am consolidated-feed bars and best bid/offer at the night's checkpoints, for the new nights |
| `data/` | Datasets through December 15. Files before December 4 are hard links to `market_data/datasets` (no extra space); download logs |
| `report/` | `after_dec6.md`, `make_figures.py`, `build.sh`, a copy of the main report's `preamble.tex` |

## Rerun with more days

Everything is read-only and comes from free, already-used sources (Alpaca with the paper keys read in place, and SEC EDGAR).

1. **Daily bars:** `market_data/refresh_equity_daily.py --source <last daily> --end <last full day> --out after_dec6/data/equity_daily_expanded_2016_<date>`.
2. **Intraday and extended hours:** `download_equity_intraday.py` and `download_equity_extended_hours.py` with `--daily <new daily> --out <folder here> --start ... --end ...`. Hard-link older files first, as was done here.
3. **Night data and earnings:** `get_night_data.py` (move `FIRST`/`LAST`), and `download_equity_earnings.py --out`.
4. **Code settings:** point `paths.py` at the new folder names, and move `NEW_NIGHTS` and `NEW_DAYS` in `study.py`.
5. **Run:** `python after_dec6/study.py`, then `after_dec6/report/build.sh --figures`.
