# Study 55 design: does the closing-link effect hold on new stocks?

Fixed on December 11, 2026, before any data on these stocks was downloaded. Any later change is listed at the end
under "Changes", with its date and reason.

**Claim being tested (study 54).** A stock at either end of a significant H1 ring's closing link earns more per
dollar in the reversal book than other held stocks: +2.95 bps per dollar at night and +6.82 over one day on the 200
stocks. Found with a pre-set test whose direction was mispredicted, so it needs new data.

**New stocks.** The rest of the S&P 500 in the same frozen iShares IVV snapshot (October 27, 2026) used to choose the
200: equity holdings ranked 201 and below by market value that are active, tradable US equities in the same saved
Alpaca asset list (304 stocks), plus SPY as the market. None of them is among the 200. The same hindsight caveat
applies: these are today's index members.

**Data, same sources and rules as the 200.** Alpaca daily bars (raw and adjusted, 2016 – December 4, 2026),
30-minute and 10-minute intraday bars, official opening and closing auction prints, and SEC 8-K item 2.02 earnings
times. The spin-off fix, the earnings exclusion and the data-completeness rules are unchanged.

**Everything rebuilt on the 304 alone, with no setting changed.**
- TDA groups, PCA-15, nearest-peer weights, the late-volume weight and the recommended night book
  (`late_day.recommended`); study 54's 1-day book (`horizon_books`).
- Study 38's significant rings: 252-day SPY-removed correlation distance, H1 Rips, lifetime above the
  market-plus-sectors ceiling refreshed every 21 traded days. Study 54's birth and closing links (`bars_with_links`).
- Period: 2017 – November 9, 2026, as in study 54 (the later days are reported apart).

**Primary tests (two, Bonferroni 2).** Study 54's Part D regression, unchanged: per held stock-day, the position's
sign times its outcome with the market taken out, in bps, weighted by the position's size, demeaned within the day;
regressors closing-link stock, birth-link stock, loop-only stock, move size, dollar volume, Amihud price impact, the
highest correlation outside the stock's own group and its 21-day change; 60-day block bootstrap.
- P1: the closing-link coefficient in the night book.
- P2: the same in the 1-day book.
- Predicted sign: positive. A horizon replicates if its Bonferroni-2 interval lies above zero. If neither does, the
  claim is not confirmed; both point estimates and intervals are reported either way.

**Secondary (reported, not tests of the claim).**
- Closing-link ends minus look-alike-pair ends (study 54 F7), night and 1 day.
- Stronger rings against weaker (median split of lifetime ÷ ceiling).
- The book of closing-link stocks only, against the same number of random held stocks (study 54 F10).
- Study 54's extra controls (volatility, correlation with the nearest stock, no TDA group, average correlation).
- Part C on the new stocks: does a closing link come together over 63 days more than its look-alikes?
- The 200 and the 304 side by side; no pooled number is the headline.

**Changes**

- December 11, during the daily download, before any analysis: International Paper (IP) is left out. The vendor's
  adjusted prices for it are negative on every day (2,747 bars; the raw prices are fine), which fails the
  downloader's positive-price check. 303 stocks remain.
- December 11, while writing the code, before any analysis of the new stocks: the report also gives the night and
  1-day books' Sharpe ratios on the new stocks, and the number of rings a day, as description (not tests of the claim).
- December 11, data coverage, no change to the rules: SEC has no company number for Kenvue (KVUE), so its earnings
  nights are not left out, as for ExxonMobil and BlackRock in the 200. Alpaca returns no bars at all for Dow Inc
  (DOW), and SKYD.WS (a warrant in the snapshot) began trading in October 2026. Neither is ever used; like other recent
  listings, a stock enters only once it has the year of history the rules require, as in the 200.
- December 12, downloads finished, before the single run on the new stocks: the 30-minute bars and the official
  open/close prints were fetched for all 304 symbols on every one of the 2,495 trading days from 2017 (no retries or
  errors; a stock has no bars before it listed).
  AES and Bio-Techne (TECH) have no daily bars for their last 2–3 sessions; they simply drop out on those days. No
  rule changed.
