# Market data

Download, recording and audit scripts, plus the datasets they produce. Bulk files are on this machine only, not in git; each dataset folder keeps a README, a manifest and its checks. Only free, public or already-entitled data is used, with read-only access and no orders. Rules: [AGENTS.md](../AGENTS.md).

## Datasets in use

| Folder | What it holds | Used by |
|---|---|---|
| `datasets/equity_daily_expanded_2016_2026-11-09/` | Daily bars for 200 large US stocks plus SPY, 2016 to November 9, 2026 (Alpaca, raw and adjusted) | equity, all studies |
| `datasets/equity_intraday_2017_2026-11-09/` | Intraday bars for the same stocks, 2017–2026 (`download_equity_intraday.py`) | equity s10 onward |
| `datasets/equity_quotes_1550_2017_2026-11-09/` | Bid-ask spread just before 3:50 pm, every 5th day (`download_equity_quotes.py`) | equity s12 (costs) |
| `datasets/equity_daily_expanded_2016_2026-11-27/` | The same panel extended to November 27, 2026 (`refresh_equity_daily.py`; full repull, frozen universe). Old raw bars agree except vendor corrections on a few bad-feed days (April 19, 2021; January 2022); adjusted prices shift slightly for dividends paid since November 9 | equity s23 onward |
| `datasets/equity_intraday_2017_2026-11-27/` | Intraday bars to November 27: the November 9 files hard-linked, plus November 10–27 (`download_equity_intraday.py --daily ... --out ...`) | equity s23 onward |
| `datasets/equity_earnings_sec_2026-11-29/` | SEC EDGAR acceptance time of every 8-K with item 2.02 (earnings release), 2016–2026, all 200 stocks; median 4 a stock a year; ExxonMobil and BlackRock do not file this way (`download_equity_earnings.py`; free, no key) | equity s23 onward |
| `datasets/equity_daily_expanded_2016_2026-12-02/`, `datasets/equity_intraday_2017_2026-12-02/`, `datasets/equity_earnings_sec_2026-12-03/` | The same three extended to December 2 (daily: full repull, all checks pass, 5 raw bars corrected by the vendor; intraday: November 27 files hard-linked plus 3 days; earnings: `--out`) | equity s34 onward |
| `datasets/equity_spreads_2017_2026-12-02/` | National best bid/offer and trades in the seconds before 10:00, 10:15, 10:30, 3:45 and 3:50, every 5th day 2017 – November 30, 2026 (499 days): quoted spread, effective half-spread of round-lot trades, share printed inside the quote (`download_equity_spreads.py`) | equity s35 (costs) |
| `datasets/equity_daily_expanded_2016_2026-12-04/`, `datasets/equity_intraday_2017_2026-12-04/`, `datasets/equity_earnings_sec_2026-12-07/` | The same three extended to December 4, 2026, the last regular session before overnight exchange trading began on December 6 (intraday: December 2 files hard-linked plus 2 days) | equity s36 onward |
| `datasets/equity_extended_hours_2017_2026-12-04/` | Every trading day 2017 – December 4, 2026: 30-minute bars after the close and before the open; Blue Ocean overnight bars (from September 2024); the official opening and closing auction prints (`download_equity_extended_hours.py`). The daily bars' "open" is often a small early trade, not the auction: they match on only 54–72% of stock-days | equity s36 onward |
| `datasets/equity_night_quotes_2017_2026-12-04/` | National best bid/offer 30 minutes and 4 hours after the close, at 4 am (Blue Ocean), 8 am and just before the next open, on the spreads dataset's 499 days (`download_equity_night_quotes.py`). Spreads are wide at night (median 36–170 bps), so night prices are measured at the quote midpoint | equity s36 |
| `datasets/equity_daily_rest_2016_2026-12-04/`, `datasets/equity_intraday_rest_2017_2026-12-04/`, `datasets/equity_extended_hours_rest_2017_2026-12-04/` (auction prints only), `datasets/equity_earnings_sec_rest_2026-12-11/` | The rest of the S&P 500: the stocks ranked after the 200 in the same frozen October 27, 2026 IVV snapshot, none in the 200 (303 stocks: IP left out because the vendor's adjusted prices are negative on every day; 273 cover every session; 27 began trading later, spread over 2016–2026; DOW returns no bars; AES and TECH stop 2–3 sessions early; SMCI from August 2018 to January 2020 and EXE from June 2020 to February 2021 were not trading, and those gaps are stored as a flat price, so zero returns, not as missing). Same sources and checks as the 200 (`download_equity_rest.py`, then the intraday, extended-hours and earnings scripts with `--daily`); about 615 MB in all. Downloaded December 11–12, 2026; read with `TDAEQ_UNIVERSE=rest`, or together with the 200 as `TDAEQ_UNIVERSE=all` (daily data only) | equity s55–57 |
| `datasets/vix_cboe_2026-11-29/` | Cboe VIX history to November 27, 2026; identical to the November 4 copy where they overlap | equity s23 onward |
| `datasets/mean_reversion_context_2026-11-04/` | QQQ daily and Cboe VIX history | equity |
| `datasets/btc_binance_2024_2026-10-27/` | Binance BTCUSDT 5-minute bars 2024–2026, coarse depth bands January 2025 | btc b01 |
| `datasets/btc_binance_aggtrades_2026-11-11_17/` | Binance futures and spot trades, November 11–17, 2026 | liquidity l12 onward |
| `recordings/crc/2026-11-10T23-50-19Z-job-1724180/` | Kalshi BTC perp order book and trades, one week (recorded on Notre Dame CRC) | liquidity, all studies |
| `recordings/2026-11-05T03-36-49Z/` | 25-hour Kalshi perp + Coinbase pilot recording | liquidity November 5 Reeb pilot |

BTC data details and validation: [btc/DATA.md](../btc/DATA.md).

**Known vendor error in the adjusted daily bars:** some spin-offs are adjusted wrongly, which creates fake overnight moves. Examples: RTX on April 3, 2020 shows −71% (Carrier and Otis), TT −12% (March 2020), MMM +7% (Solventum, 2024), WDC +12% (Sandisk, 2025) and TDG +6% (2025). Splits are adjusted correctly. From study 37 on, the equity code never holds a stock through a night where the adjustment factor changes by more than 3%, and it replaces that day's return with SPY's (`tdaeq.data.corporate_actions`).

## Older datasets and samples (kept, not used by current studies)

- `datasets/equity_daily_30_2016_2026-10-27/` and `datasets/equity_daily_expanded_2016_2026-10-27/` are earlier equity panels behind the archived v1 experiments.
- `datasets/btc_deribit_2025-01-01/` is one free historical Deribit full-book day. `datasets/btc_kalshi_2026-06_2026-10-27/` holds Kalshi perp minute candles.
- `datasets/hft_kalshi_archive_inventory/` inventories the user's older Kalshi binary-contract recordings, which are out of scope.
- `samples/` holds October access probes: Alpaca stocks, options and crypto; Coinbase depth; short Kalshi streams. The October 12 Alpaca findings are written up in `_archive/root_docs/market_data_README_alpaca_and_history_2026-11-17.md`. In brief: Alpaca gives stock trades and best quotes, plus live crypto order books, but no historical depth.

## Credentials

- **Alpaca:** the paper-account keys live in `.alpaca-paper.local.json` (owner-only, git-ignored), or in the `APCA_API_KEY_ID` / `APCA_API_SECRET_KEY` environment variables. Download scripts read them in place, and the scripts only read data.
- **Kalshi:** recording keys are read in place by `record_btc_archive.py` and are never copied or printed.

## Scripts

- **Downloads:** `download_equity_*.py` (including `download_equity_rest.py` for the rest of the S&P 500, `download_equity_earnings.py`, SEC EDGAR), `refresh_equity_daily.py`, `download_mean_reversion_context.py`, `collect_btc_history.py`, `collect_deribit_historical_day.py`.
- **Recording:** `record_btc_archive.py` (the recorder used for both Kalshi captures), `btc_archive_control.py`, plus the older `record_kalshi_btc_*.py`. No recording is running or planned.
- **Audits:** `audit_*.py` check each dataset against its manifest.
- **Probes and assessments:** `alpaca_probe.py`, `probe_*.py`, `analyze_coinbase_depth.py`, `assess_perp_capture.py`. These are October access tests.
