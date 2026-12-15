# Study 57: research with more stocks (design)

Fixed on December 12, 2026, before any of the numbers below was computed on the new stocks or on the whole S&P 500.
Any later change is listed at the end under "Changes", with its date and reason.

**What this is.** Research on more stocks, not a trading book: the trading book stays the 200. Three parts, asked
by the user after study 56.

- **Part A** tests TDA's clearest research claim on the other 303 S&P 500 stocks (`TDAEQ_UNIVERSE=rest`).
- **Part B** checks whether study 54's description of how rings are born and close also holds on those 303.
- **Part C** describes the whole S&P 500 as one set: the 200 and the 303 side by side, 503 stocks
  (`TDAEQ_UNIVERSE=all`). It contains the 200, so it can describe but cannot confirm anything found on the 200.

Dates: 2017 – November 9, 2026, as in studies 55–56. Every piece is rebuilt on each set with the settings of the 200.

## Part A: peer quality on the 303 (a test)

**Measure, as study 42.** Every 20 traded days, groups are built from the past 252 days of SPY-removed returns. Each
stock is scored by the correlation of its move over the next 20 days with its group's average, itself left out. Two
methods are compared on the stocks both of them group. Each 20-day window gives one paired difference, and the 95%
interval comes from blocks of 6 windows.

**Primary test (two, Bonferroni 2).** TDA (HDBSCAN on the H0 tree, smallest group 2) minus average linkage cut at the
group count that groups as many stocks as TDA in that window. This is done separately before 2024 and from 2024. The
claim replicates in a period if its interval corrected for two tests lies above zero.

- On the 200, study 42 cut average linkage at 100 groups, which groups about as many stocks as TDA there. It found
  +0.0056 (0.0024 to 0.0086) before 2024 and +0.0155 (0.0126 to 0.0182) from 2024.
- On 303 stocks a cut at 100 groups 237 stocks (study 56), so the matched cut is the like-for-like rival.
- If the 200's sizes were true, this test would pass about 91% of the time before 2024 and almost always from 2024
  (a rough normal approximation from the 200's interval widths).

**Secondary (reported, not tests).** Average linkage at 80, 100 and 120 groups; sectors; SEC industry codes at 3 and 4
digits; the nearest 3 stocks; and every stock scored, falling back to its nearest 3 stocks when ungrouped.

**Code check.** Run on the 200 with study 42's data, it must reproduce +0.0056 and +0.0155 (100 groups).

## Part B: how rings are born and close, on the 303 (description, with pass marks set now)

Study 54's Parts A and B are rerun unchanged on the 303. Each statement holds if its pass mark is met.

| | Study 54's statement (the 200) | Holds on the 303 if |
|---|---|---|
| B1 | Birth links always bridge two TDA groups (0% inside one group) | at most 1% of birth links lie inside one TDA group |
| B2 | Closing links join different sectors more often than birth links (22% within one sector against 42%) | the closing links' within-sector share is below the birth links' |
| B3 | The closing link is the least stable description (found again the next day: 66%, against 78% birth link and 81% loop; 21 days later 11% against 25% and 30%) | at both lags it is found again less often than both the birth link and the drawn loop |
| B4 | The birth link is about as stable as the drawn loop | its next-day rate is within 10 percentage points of the loop's |
| B5 | A hole lasts far longer than it is significant (a median of 363 days in the diagram, 18 significant) | the median days in the diagram are at least 5 times the median significant days |
| B6 | Rings fade by both routes (43% converge, 57% break) | each route accounts for at least 25% of faded holes |

The rest is reported without a pass mark: how fading relates to the market's correlation, quarter by quarter;
link correlations; and sector pairs.

**Code check.** Run on the 200, it must reproduce study 54's numbers (for example 77.9 / 66.2 / 80.7% found again the
next day; 142 holes, 42.7% converged).

## Part C: the whole S&P 500 as one set (description only)

The two daily datasets side by side (503 stocks), on the trading days common to both sets' ring files.

- **C1. Group shape:** as study 56's `group_shapes`, against each set alone.
- **C2. Mixing:**
  - the share of TDA groups that hold stocks from both sets;
  - for the 200's grouped stocks, the share of their group-mates that come from the 303;
  - how much the 200's own grouping changes when the 303 are added: the share of the 200's same-group pairs (in
    the 200-only build) still in one group, and the adjusted Rand index on the 200's stocks grouped in both builds.
- **C3. Peer quality,** as Part A:
  - TDA minus matched average linkage on the 503;
  - for the 200's stocks only, the score with peers chosen among the 503 against peers chosen among the 200.
- **C4. Rings:**
  - Part B's numbers on the 503;
  - significant rings per day and loop size;
  - the share of ring stocks from each set, and the share of rings that hold stocks from both sets.

## Changes

- December 12, before the run on the 303, no change to the rules: the code check on the 200 (`report_200.json`)
  reproduces study 42 exactly (100 groups: +0.0056, 0.0024 to 0.0086, before 2024; +0.0155, 0.0126 to 0.0182, from
  2024) and study 54's Parts A and B exactly (found again the next day 77.9 / 66.2 / 80.7%; 142 holes; 42.7%
  converged). On the 200 the matched cut averages about 95 groups, close to study 42's 100. Part C was started at
  the same time on the 503; it has no code check, being description only.
- December 12, after all runs, nothing re-run. (i) The secondary "all stocks: TDA then nearest 3 minus matched then
  nearest 3" is missing (NaN) before 2024 on the 303 and the 503. Cause: two of the 303 have long trading gaps stored
  as a flat price (zero returns) rather than as missing: SMCI from August 2018 to January 2020 (delisted from Nasdaq)
  and EXE from June 2020 to February 2021 (the old Chesapeake, in bankruptcy). A 20-day future that is entirely flat
  has no correlation, and that line takes a plain mean. During those stretches neither stock is ever in a TDA group or
  on a significant ring, on the 303 or the 503, so the primary test and Part B do not use them. The 200 have no run
  of 10 or more zero-return days. (ii) In study 54's vineyard, a bar whose link was tied or missing (-1) was printed
  with the panel's last stock (one "ZTS-ZTS" example in `report_all.json`) and counted in the sector-pair list of
  converged closings. Pass marks B1–B6 do not use those fields, and the 200's published examples have no such bar.
  The code now labels such links "tied or missing" and leaves them out of the sector counts.
- December 13 (study 58, Astra): the missing "all stocks" secondary, recomputed with the four undefined
  stock-window pairs left out, is +0.0123 on the 303 and +0.0062 on all 503 before 2024. Astra also found that
  pass mark B1 ("at most 1% of birth links inside one TDA group") holds, but the wider wording used in study 54 does
  not: only 48.7% (200), 42.5% (303) and 45.2% (503) of selected birth links join two assigned groups; the rest
  touch a stock with no group. And B5's long tracks depend on matching diagram points by position alone.
