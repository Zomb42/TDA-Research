# Financial TDA research

Three studies of topological data analysis (TDA) on financial data, each built on a different kind of object. They were presented together on December 4, 2026.

**Status, December 16, 2026: paused for winter break.** The finished pieces:

- **Paper:** [report/report.pdf](report/report.pdf), built from `report/report.md` ([report/README.md](report/README.md)).
- **Talk:** `presentation/TDA_master.pptx`, built by `presentation/build_master.js` ([presentation/README.md](presentation/README.md)). The user also edits it in PowerPoint, so read that README before any rebuild.
- **Numbers:** [equity/results/s61_final_numbers/NUMBERS.md](equity/results/s61_final_numbers/NUMBERS.md) (entries to December 3, 2026).
- **After December 6:** [after_dec6/](after_dec6/README.md), a first look at seven nights of overnight exchange trading, kept separate from the main results.

To resume in January: keep the rules fixed, download data after December 15 (steps in [after_dec6/README.md](after_dec6/README.md)), rerun `after_dec6/study.py`, and set up the forward test listed in the paper's conclusion.

| Study | Object | Start here |
|---|---|---|
| **Equity** | 200 stocks as points, linked by correlation | [equity/README.md](equity/README.md), then [RESULTS.md](equity/RESULTS.md) |
| **BTC price path** | The shape traced by BTC's recent returns | [btc/README.md](btc/README.md), then [RESULTS.md](btc/RESULTS.md) |
| **Liquidity** | The Kalshi BTC perp order book: depth over price and time, bands, point clouds | [liquidity/README.md](liquidity/README.md) |

**December 14: wrap-up.** Final equity numbers through December 3, 2026 (the last night before overnight trading began): [equity/results/s61_final_numbers/NUMBERS.md](equity/results/s61_final_numbers/NUMBERS.md). The deck brief is [presentation/README.md](presentation/README.md).

**December 13 equity audit.** Astra's studies [58](equity/results/s58_astra_audit/README.md) and [59](equity/results/s59_slide_check/README.md) reproduce the headline and correct two ring statements; study 60 closes the leads (per-stock peers are as good a hedge as TDA groups on the 200 and better on other stocks; a no-trade interval stays a forward-test candidate). The recommended book is unchanged; see [equity/RESULTS.md](equity/RESULTS.md).

## Main results (as of December 11, 2026)

| Study | What TDA found | Plain competitor | Trading result (before costs unless stated) |
|---|---|---|---|
| Equity | Persistence (H0) finds about 45 tight peer groups; peers track a stock at 0.62, against 0.41 for sector peers | A plain clustering ties it; a principal-component hedge ties or beats it | The late-day move reverses, mostly by 4:30 pm. Recommended book (half TDA hedge weighted by H0 merge height, half principal-component hedge, earnings nights left out, more weight on stocks whose last hour of trading was unusually crowded): Sharpe 4.9 before costs, 63% a year at 10x; with orders worked from 3:50 to 4:00, 4.7 and 56% before costs and 2.2 after the measured effective spread; break-even 0.81¢ a share at midpoint fills (equity studies 41 and 52) |
| BTC price path | Shape of the last day's returns improves a volatility forecast by 1% | Plain fat-tail measures improve it by 2% and make shape redundant | Return direction not forecastable |
| Liquidity | Depth sits in ridges that move with the price. The band graph (time-Reeb graph) and point clouds of book states show real structure | Plain bin counts explain 72–97% of the topological features, which add nothing to forecasts | Kalshi copies Binance about 100–200 ms late. Resting orders lose; no strategy slower than about 100 ms found an edge |

**The pattern across all three:** TDA points at something real, and a plain measure of the same thing ties or beats it. The equity peer groups are where TDA earns its place, as the hedge behind the late-day strategy. But a standard principal-component hedge does as well or better (equity study 22), so TDA's groups are a useful complement to it, not a replacement.

## Conventions

- Performance is reported **before costs** and says so. Measured costs are shown separately where they were measured.
- Anything used to decide at time t must be known before t: receipt times for the order book, signals known before the trade for equities.
- Every TDA result is shown next to a plain method that uses the same inputs.

## Setup and layout

Use the `tda` Conda environment: `conda activate tda`, or `/Users/derickshi/anaconda3/envs/tda/bin/python` on this Mac.

```
equity/        shared library (tdaeq/), studies s00–s61, results
btc/           price-path study b01, BTC data notes (DATA.md)
liquidity/     order-book studies l01-l17, results
market_data/   download/recording scripts and datasets (bulk data local only; see its README)
presentation/  the master talk: make_master_figures.py (figures + numbers) and build_master.js (node) -> TDA_master.pptx
report/        the paper: report.md -> report.pdf (pandoc + Tectonic, build.sh)
after_dec6/    the first week after overnight exchange trading began (separate; its data stay local)
literature/    reviews used by more than one study
jobs/, tests/  the CRC recording job and its tests
_archive/      superseded experiments and notes (local only, not in git)
```

Tutorial notebooks, [TUTORIAL_GUIDE.md](TUTORIAL_GUIDE.md) and the ParaView/TTK launchers stay at the top level; the Reeb-graph code uses that TTK install. [AGENTS.md](AGENTS.md) holds the standing rules for AI assistants working here.

## History and archive

- **November 16:** the equity folder was rebuilt around one shared library. The 23 earlier experiments are summarized in [equity/FINDINGS_V1.md](equity/FINDINGS_V1.md). Their files are in `_archive/equity_v1/`, and the tracked ones are in git under the tag `pre-cleanup-2026-11-16`.
- **November 18:** the liquidity and BTC notes were rewritten. Superseded plans, logs, design notes and October pilots are in `_archive/liquidity_2026-11-18/`, `_archive/btc_2026-11-18/` and `_archive/root_docs/`. Files that were tracked can be restored from git commit `5f0579f` (`git checkout 5f0579f -- <path>`).
