# Equity TDA research — independent review

December 8, 2026. The strongest finding is about **which stocks hedge one another**. Persistence-selected peer groups predict future co-movement better than sectors, finer industry codes, and the study’s main plain-clustering benchmark on a common set of stocks. The late-day reversal also survives moving the entry past the signal. Whether the extra hedge earns more dollars after execution costs is a much closer question.

## The comparison that changes the TDA result

Study 2 starts with the stocks to which TDA assigns a peer. It scores TDA on all of them. When average linkage leaves one of those stocks alone, its score is missing and drops out of the plain-method average. The two averages can therefore describe different stocks. I repeated the original experiment with the same 252-day estimation windows, settings, original data vintage and next-20-day outcomes. Each method now gets scored on every stock in the intersection. The stock itself is left out of its peer return. [Study 2 scoring](../../studies/s02_peer_groups.py) · [Original comparisons](../s02_peer_groups/paired_vs_rivals.csv)

| Future correlation on identical stocks | Before 2024 | 2024 through Nov 9, 2026 |
|---|---:|---:|
| Persistence-selected peers (TDA) | 0.629 | 0.650 |
| Average linkage, 100 groups | 0.624 | 0.635 |
| Three nearest stocks by past correlation | 0.610 | 0.632 |
| Sector peers | 0.444 | 0.437 |
| Share of eligible stocks scored | 60% | 63% |
| TDA minus average linkage, paired 95% interval | +0.006 [+0.002, +0.009] | +0.016 [+0.013, +0.018] |

![Paired differences in future peer correlation. Correcting the stock set reverses the ordering in both periods. Bars show pointwise 95% block-bootstrap intervals.](matched_peers.png)

**Coverage matters.** Give both methods the same three-nearest-stock fallback whenever they leave a stock alone, and score *every* eligible stock. TDA leads 0.523 to 0.519 before 2024 and 0.551 to 0.542 afterward. Tightening average linkage to 120 groups narrows the comparison on common names to −0.001 and +0.008, with only 52% and 56% of eligible stocks in common. At 80 groups the gaps are +0.017 and +0.028. The contribution is small, measurable, and tied to how many stocks receive peers. [All settings and intervals](diagnostics.json)

I also used the four-digit Standard Industrial Classification codes in the local SEC issuer records. These give a tougher business benchmark than eleven sectors. Where both methods supply a peer, TDA scores 0.611 against industry peers’ 0.573 before 2024, and 0.642 against 0.547 afterward. The three-digit comparison also favors TDA. The classifications are a 2026 snapshot. Each industry comparison has its own common stock set. [Industry comparisons and coverage](diagnostics.json)

## What the trading results establish

I reconstructed the 3:50 holdings and matched the saved TDA blend, plain blend and PCA daily returns to within 0.000000000001 per dollar. For the timing check I froze those holdings at 3:50 and used the volume-weighted average price (VWAP) of the following ten minutes, ending immediately before the closing auction. This preserves the final ten minutes of signal information that the older 3:40 experiment gives up. Four missing stock-bars were treated as unfilled cash. The exit and corporate-action conventions are study 41’s. [Replication and checks](../../studies/s42_independent_review.py)

| Annualized Sharpe, 2,456 historical sessions | TDA + PCA | Plain groups + PCA | PCA alone |
|---|---:|---:|---:|
| 3:50 signal and same-print entry, before costs | 4.77 | 4.51 | 4.38 |
| Same signal, following ten-minute VWAP, before costs | 4.57 | 4.38 | 4.34 |
| Following VWAP, effective-spread estimate and SEC fee | 1.95 | 1.82 | 1.89 |
| Following VWAP, quoted half-spread and SEC fee | −0.23 | −0.28 | −0.18 |

**The blend mainly buys a steadier return.** At the original entry, TDA + PCA and PCA earn 1.824 and 1.832 basis points per day per dollar of gross exposure. Their daily standard deviations are 6.07 and 6.64 basis points. At the following VWAP and effective-spread estimate the blend adds 0.06 Sharpe over PCA, with a paired interval of −0.24 to +0.37. Its estimated mean advantage is −0.034 basis points per day [−0.135, +0.080]. The two strategies offer essentially the same historical dollars at that cost assumption. The original +0.39 gross Sharpe has a pointwise interval above zero, but study 36’s interval adjusted for its three timings is −0.04 to +0.79. Study 37 repeats the fast comparison on the same history. [Paired comparisons](paired.csv) · [Study 36 tests](../s36_day_night_pieces/report.json)

**Signal timing and fill timing have different effects.** Giving the *same* signal ten minutes to execute costs 0.157 basis points per day [0.070, 0.255]. The published slower book also reads an older signal. The short portion from the following VWAP to that day’s close alone has a striking gross Sharpe of 8.09, but earns only 0.927 basis points per day. The effective-spread estimate and fee take that to −0.032 basis points. These are execution benchmarks. VWAP is the average price of other traders’ volume, and the spread estimates use study 35’s quarter-by-stock 3:50 measurements. Financing, borrow, commissions, market impact and auction access would also affect realized returns. [All returns and cost cases](performance.csv)

## Two assumptions that matter to an actual book

**Earnings information.** The original filter uses the acceptance time of an 8-K that arrives after the trade. A company can announce its schedule in advance, but the saved filing records do not establish what schedule was available at 3:50. SEC rules generally allow filing within four business days of the event. I reran the blend both with all earnings nights included and with a calendar a researcher could have constructed at the time. The proxy excludes seven calendar days on either side of the night 52 weeks after the prior year’s filing. It captures 92% of labeled earnings stock-nights but excludes 17% of eligible stock-nights, versus 1.6% for the retrospective filter. [SEC Form 8-K, General Instruction B.1](https://www.sec.gov/files/form8-k.pdf) · [Filter construction](../../tdaeq/late_day.py)

| Following ten-minute VWAP | Retrospective filing nights | Prior-year window | All reporters included |
|---|---:|---:|---:|
| Gross Sharpe | 4.57 | 3.99 | 3.63 |
| Effective-spread estimate and SEC fee | 1.95 | 1.70 | 1.49 |

The local downloader also deduplicates by filing accession across tickers. Alphabet’s filings reached GOOG and missed GOOGL. Propagating filings by issuer adds 40 eligible stock-nights and moves the original gross Sharpe from 4.768 to 4.766. The larger issue is when the earnings information was available. The corporate-action exclusion similarly uses a next-day adjustment-factor change as a proxy for an advance notice. I retained that assumption in all trading comparisons. [Downloader](../../../market_data/download_equity_earnings.py) · [Filter sensitivities](performance.csv)

**Opening-auction capacity.** The old capacity estimate compares positions with ten minutes of *entry* volume. I compared the shares actually required to unwind the original book with the size of the next day’s largest trade carrying the opening-print condition O, the same print given priority in study 36. Price-only fallbacks are excluded. At $100 million gross, 462,547 matched hypothetical exits cover 99.9% of gross exposure. The median order is **6.9%** of its opening print and the 95th percentile is **66.0%**. Orders exceeding 10% of the print carry **65.0% of measured dollars**. Orders larger than the entire print carry **5.9%**. Restricting to prints on the recorded listing venue gives nearly identical full-period figures. Since 2024 the primary-venue 95th percentile is still 41%. Historical matched volume measures the scale of the assumption. It cannot determine the price at which an additional order would clear. [Auction diagnostics](diagnostics.json)

NYSE’s ordinary market-on-close cutoff is 3:50 p.m., the instant at which the fast signal becomes available. The 3:40 signal leaves time for ordinary order entry. That closing-to-opening-auction version scores 0.79 after the modeled fee over the full history and 0.01 from 2024 onward. Venue, order type and historical cutoff matter to any execution claim. [NYSE auction timetable](https://www.nyse.com/trade/auctions) · [Study 41 cost cases](../s41_headline/report.json)

## What to carry forward

- **Make peer quality the primary research outcome.** Freeze the common-stock and all-stock fallback comparisons. Report coverage beside correlation. Validate on securities selected using the information available at each historical date and on an untouched period. The present 200 stocks are drawn from October 2026 IVV holdings. Study 9’s sensitivity within that universe cannot recover companies that disappeared.
- **Use the reversal as a test of the hedge.** Opus’s same-tree comparison isolates an interpretable contribution. Selecting persistent branches gains 1.95 Sharpe over one cut of the single-linkage tree in study 37. Using average linkage with the same branch selection gives a difference of just 0.04 [−0.45, +0.51]. Nearest-peer weighting also has a simple expression as the maximum pairwise correlation. The useful design decision is how to select local peers and handle companies with weak peers. [Study 37](../s37_claims_official_open/report.json)
- **Treat quarterly closing pressure as a mechanism to investigate.** Against ordinary days, Opus finds an extra 3.36 basis points on 39 quarterly dates. Matching each event to the nearest ordinary session of the same weekday on either side gives +3.93 [−0.35, +8.64], using four-event blocks. The direction persists and the uncertainty widens. A discriminating follow-up would compare stocks affected by a documented index weight change with unaffected stocks on the same date, and split the move at the auction. The published end-of-day reversal paper studies the move *into* the last half hour and offers retail purchases and short-seller behavior as alternative mechanisms. [Matched event results](diagnostics.json) · [Baltussen, Da and Soebhag](https://academicweb.nd.edu/~zda/EOD.pdf)
- **Keep the earlier negative findings.** The archived whole-day reversal was weak. Shrinkage beat tree-based covariance estimates, H1 ring exclusions failed to improve the book, and the day arm lost money at measured spreads. These results explain why the peer comparison deserves attention. The November 10–December 3 extension contains 17 days and was inspected in installments during development. One day, November 20, contributed 17.20 of its 17.90 cumulative gross basis points in the original fast book. A fresh evaluation of a dated specification would carry more weight. [Archived findings](../../FINDINGS_V1.md) · [Study chronology](../../RESULTS.md) · [Daily returns](../s41_headline/daily_returns.csv)

The December 4 talk and top-level README are historical snapshots. Study 41 supplies the corrected official-open headline. Its spread table annualizes the arithmetic mean, while its 10× before-cost table compounds daily returns. Label those conventions when comparing percentages. [Study 41 implementation](../../studies/s41_headline.py)

## Reproduction

Run `python equity/studies/s42_independent_review.py` from the project root in the existing `tda` environment with the saved research datasets present. This review used the local data through December 4, 2026. The eight library checks and six archived baseline checks passed. The new script checks each daily portfolio for cash neutrality and unit gross, verifies observed outcomes for eligible names, and compares rebuilt daily returns against studies 37 and 41. Daily-return intervals use 60-session circular blocks. Peer-score intervals use six consecutive 20-session evaluation windows. All new intervals are pointwise and exploratory. [Study code](../../studies/s42_independent_review.py) · [Performance by period](performance.csv) · [Paired intervals](paired.csv) · [Coverage and capacity](diagnostics.json)
