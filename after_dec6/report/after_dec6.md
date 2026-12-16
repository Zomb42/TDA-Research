---
title: "After December 6: The Late-day Reversal under Overnight Exchange Trading"
subtitle: "A first look at seven nights and days (December 4 – 15, 2026)"
author: '`Derick Shi\\[2pt] \normalsize University of Notre Dame\\[2pt] \normalsize TDA self-study research project under Professor Erin Chambers, Fall 2026`{=latex}'
date: "December 16, 2026"
abstract: |
  On December 6, 2026, four US exchanges opened a night session from 9 pm to 4 am, while the opening and closing auctions remained unchanged. We apply the late-day reversal strategy of the main report, without modification, to the first seven nights (entries December 4 – 14) and seven trading days (December 7 – 15) under the new regime. We also examine where during the night the strategy now earns its return, what alternative exit times would have yielded, and whether moves in other windows, overnight or intraday, also reverse. Because seven days are far too few to estimate an edge, each result is compared with the distribution of seven-day averages from January 2024 to December 3, 2026. None of the 27 summary measures falls outside the 5th–95th percentile range of that distribution. The night strategy earned 0.99 bps a night with the fast fill and 1.79 with the realistic fill, the day strategy 1.38, and the combination 2.49, all near the middle of their ranges. The strategy continues to earn its return in the last minutes before the close and the first half hour after it, not in the new session. After-hours moves continued to reverse during the night session, somewhat more than usual, but night quotes are far too wide for this to be traded. Distinguishing a halving of the edge from no change will require about a year of data. All figures are before costs.
fontsize: 11pt
papersize: letter
geometry: margin=1in
numbersections: true
colorlinks: true
linkcolor: linkblue
urlcolor: linkblue
---

# Market-structure change and research questions {#sec:question}

On Sunday, December 6, 2026, Nasdaq, NYSE Arca, Cboe EDGX and MEMX began a night session from 9 pm to 4 am Eastern time, held Sunday through Thursday nights. Together with pre-market trading from 4 am and after-hours trading until 8 pm, US stocks now trade 23 hours a day, five days a week. The listing exchanges' opening auction at 9:30 and closing auction at 4:00 are unchanged. Before December 6, the only venue open at night in our data was Blue Ocean, an alternative trading system (a privately operated trading venue), with prices available from September 2024.

**The strategy.** The strategy is that of the main report, without modification. At 3:50 pm the 200 stocks are ranked by their late move, the log of the price over the volume-weighted average price since the open. The strategy takes positions against the ranks, hedged half with TDA peer groups and half with 15 principal components, applying the nearest-peer and late-volume weights and excluding stocks that report earnings that night. All positions are closed at the next opening auction. The *fast* version fills at the 3:50 price and the *worked* version at the 3:50 – 4:00 average price. The day arm takes positions against the move from the previous close to 10:00, enters over 10:00 – 10:30 and exits at 3:50. Returns are expressed in basis points (bps; 1 bp = 0.01%) of gross positions, long plus short, before leverage and before costs.

**Research questions.**

1. Over the first seven nights and days, does the strategy behave as it did before?
2. At what point during the night does it now earn its return, and would a different exit time have performed better?
3. Do moves in other windows, overnight or intraday, also reverse?
4. Does the strategy behave differently conditional on concentrated late-day volume or heavy night trading?

**Sample.** The new nights are the seven entries from Friday, December 4 to Monday, December 14; the December 4 night spans the weekend and the first night session. The new days are the seven sessions from December 7 to 15. The December 15 night ended at the open on December 16 and is excluded, because data for that day were not yet final.

**Design.** The tests were specified in `after_dec6/DESIGN.md` before any result after December 4 was examined. Checks added after the first run are identified in Section \ref{sec:summary}. This analysis is kept separate from the main project and does not change any of the main report's results, which end on December 3.

# Evaluating seven days {#sec:yardstick}

Seven days are too few to estimate an edge. The night strategy's daily return has a standard deviation of 6.3 bps over 2024 – December 3, against an average of 1.55 bps, so the average of seven nights has a standard error of $6.3/\sqrt{7} \approx 2.4$ bps, larger than the edge itself. Even an edge that had disappeared could therefore look normal over a week. The analysis cannot estimate the new edge; it can only assess whether the week appears unusual.

**Benchmark.** For each measure, the baseline consists of every trading day from January 2, 2024 to December 3, 2026 (734 days). This is the most recent regime; the project's settings were chosen on data before 2024. We compute the averages of all runs of 7 consecutive baseline days and report the percentile of the new 7-day average within that distribution, together with its 5th to 95th percentile range (the "typical range"). Measures that require night quotes are available only on every 5th night, the dates of the project's spread sample; for these, the 7-day averages are formed from 7 nights drawn at random (10,000 draws).

**Interpretation.** This note reports about 30 such measures, so by chance alone about 10% of them, roughly three, would be expected to fall outside the 5–95 range. A single measure outside its range is therefore not evidence of a change, only an indication of something to monitor.

**Data checks.** The daily bars still describe the regular session: on the new days, the daily close equals the official closing-auction price on 100% of stock-days (99.98% before), and the daily open matches the opening auction about as often as before (58% against 64%), rather than reflecting the first trade of a 23-hour day. Recomputed on the new data vintage, the night strategy through December 3 has a Sharpe ratio of 4.92, against 4.92 in the main report, with a daily correlation of 0.9999.

The night session is active but thin. On a typical new night, 67% of the 200 stocks trade at least once between 8 pm and 4 am, against 62% on Blue Ocean alone before (and 47% on Blue Ocean now). Night volume amounts to 0.96% of regular-session volume, pooled over stocks, about four times Blue Ocean's 0.25% before, and it is concentrated in a few names: for the median stock it is 0.02%.

Night quotes are wide. The half-spread, half the difference between the best bid and the best offer, is the cost of trading immediately. At 4 am, weighted by the strategy's positions, the median half-spread is now 100 bps, against 242 bps on Blue Ocean before; Blue Ocean's own quotes have widened to 885 bps. Some quotes were also wider than usual: just before the open the median half-spread was 73 bps (40 before), and at 8 pm 52 bps (19 before). Seven nights in December are too few to establish whether this will persist.

# The strategy over the new period {#sec:book}

Table 1 and Figure \ref{fig:cumulative} address the first question. Every version of the strategy lies near the middle of its typical range.

| Book | New (up days) | Baseline | Typical range | Percentile |
|:------------------------------|---------------:|---------:|------------------:|----------:|
| Night book, fast fill | $+0.99$ (4 of 7) | $+1.55$ | $-2.53$ to $+5.32$ | 40 |
| Night book, worked fill | $+1.79$ (5) | $+1.37$ | $-2.24$ to $+5.12$ | 56 |
| TDA half alone, fast | $-0.71$ (2) | $+1.45$ | $-2.81$ to $+5.35$ | 21 |
| PCA half alone, fast | $+2.55$ (6) | $+1.45$ | $-2.74$ to $+5.47$ | 69 |
| Day arm (December 7 – 15) | $+1.38$ (4) | $+1.45$ | $-4.05$ to $+8.16$ | 52 |
| Night book (fast) + day arm | $+2.49$ (5) | $+2.57$ | $-2.53$ to $+7.39$ | 49 |

: The strategy, unchanged, over the new nights and days: the average of the 7 new nights or days (with the number of profitable ones), the baseline average, and the percentile of the new average. bps a night or day, before costs. Typical range: 5th to 95th percentile of 7-day averages over January 2024 – December 3, 2026. For reference, the Sharpe ratios over 2017 – December 3 recomputed here are 4.92 (fast), 4.72 (worked), 3.05 (day arm) and 5.28 (night + day).

Night by night, the fast-fill strategy returned $+4.57$, $-4.26$, $+1.34$, $+0.35$, $-0.36$, $-5.27$ and $+10.54$ bps, 6.9 bps in total. The weakest night is attributable to a single stock. Bristol-Myers (BMY) fell 8% between Friday's 3:50 pm and Monday's open (the December 11 entry), without an earnings release in our calendar. The TDA half held it as a 2.1% long position within its pharmaceutical group and lost 13.9 bps that night, 17.1 of them on BMY, while the PCA half held 0.6% and gained 4.0 bps. This night accounts for most of the difference between the two halves in Table 1. It reflects the single-stock risk that a tight peer group concentrates, rather than a failure of the hedge.

![Running total over the seven new entries (orange) against the baseline's typical range of running totals after 1 to 7 consecutive days (grey band, 5th–95th percentile) and its average (dashed). (a) The night book at the 3:50 price. (b) The night book combined with the day arm, as in the main report.](figures/cumulative.pdf){#fig:cumulative}

# Where the overnight return is earned {#sec:pieces}

This section examines whether the new session has shifted the reversal into the night.

**Method.** As in study 36 of the project, each stock's trade from the 3:50 entry to the opening auction is divided at the closing auction, 4:30 pm, 8 pm, 4 am (the end of the night session; the new nights are also divided at midnight), 8 am and just before the open. The pieces sum exactly to the trade.

**Prices.** Night prices are quote midpoints, the average of the best bid and offer, used where the quoted spread is at most 200 bps; otherwise the previous checkpoint's price is retained. Night trades execute against one side of a wide spread and therefore reflect which side traded more than the value of the stock. At last-trade prices, the strategy appears to lose 3.2 bps by 4 am on the new nights, whereas at midpoints it is 2.2 bps ahead.

**Baseline sample.** Night quotes are available on every 5th night only. From 2024 this sample happens to be weighted towards Thursdays and Fridays and earned more than the average night (2.88 bps against 1.55), so the baselines for the night pieces are about 1.3 bps a night too high in total, mostly between 4:30 and 8 pm. The closing-auction piece and the whole trade require no quotes and are therefore compared with every baseline night.

![Where the night book earned its return on the seven new nights (orange), against the baseline (black tick: average; grey bar: typical range of 7-night averages). Pieces marked * use every baseline night; the others use every 5th night (from September 2024 for the two pieces that require a 4 am quote).](figures/pieces.pdf){#fig:pieces}

Figure \ref{fig:pieces} shows four results. First, the closing auction moved against the strategy on 6 of 7 nights: $-0.69$ bps, against $+1.09$ on an average night (8th percentile). Second, this was recovered immediately after the close, with $+3.00$ bps from the close to 4:30 pm (87th percentile). Third, the new night session contributed $+0.60$ bps, the same as the average Blue Ocean night before ($+0.57$, 51st percentile), split between $+0.12$ before midnight and $+0.48$ after. Fourth, the opening auction gave back $-1.56$ bps, as before ($-1.31$).

The night session has so far not changed where the strategy earns its return. As before December 6, the reversal is concentrated around the close, in the last ten minutes of trading and the first half hour after it, and the night itself contributes little.

# Alternative exit times {#sec:exits}

Figure \ref{fig:path} follows the same positions from the 3:50 entry to the following day's 3:50, as if the book were closed at each checkpoint, using quote midpoints at night and the last trades of half-hour bars during the day.

Closing the positions at 4:30 pm would have retained $+2.31$ bps on the new nights, against $+0.99$ at the opening auction. On these positions, however, the 4:30 pm half-spread is 30 bps (21 before), more than ten times the gain, and at 4 am it is 100 bps. Study 36 of the main project reached the same conclusion before December 6: exiting early is not profitable.

Holding the positions into the next day added $+2.4$ bps by the following 3:50 on the new nights, for $+3.36$ in total. An average baseline night ends at $+2.09$ (61st percentile, every night at trade prices), so the additional day contributes only about $+0.5$ in the baseline, while the daily standard deviation roughly doubles to about 12 bps. An extra day of holding adds risk faster than return.

The new path lies below the baseline path at every checkpoint, for two reasons: the closing auction moved against the strategy, and the sampled baseline is high, by about 1 bp already at 8 pm. Against this sample, the path falls just below its range at the close and at 8 pm (3rd and 4th percentile). Against every baseline night, which requires no quotes, the close is at the 8th percentile, and from the opening auction onward the path lies near the middle of its range.

![Average cumulative return of the same positions from the 3:50 entry to the following day's 3:50, on the seven new nights (orange) and on the every-5th-night baseline (grey, with the typical range of 7-night averages). The baseline has no midnight quotes, and its sample is about 1 bp high by 8 pm. Night checkpoints use quote midpoints, day checkpoints trades.](figures/path.pdf){#fig:path}

# Reversal in other windows {#sec:windows}

This section retains the strategy's construction and changes only the timing. For each pair of windows, stocks are ranked by their move over the first window, the same blend of TDA and PCA books is formed (without the late-volume weight, which is specific to the 3:50 signal), and positions are taken against the ranks over the second window. Stocks with an earnings release or corporate action inside either window are excluded. Night windows use quote midpoints and day windows trades. Table 2 reports the result per dollar held.

\needspace{0.42\textheight}

| # | Move over | Position held over | Baseline | New | Typical range | Pct. |
|--:|:-----------------------|:-----------------------|-------:|-------:|----------------:|----:|
| 1 | open to 3:50 (the signal) | 3:50 to opening auction | $+1.44$ | $+0.31$ | $-2.38$ to $+4.90$ | 30 |
| 2 | open to 3:50 | 3:50 to closing auction | $+1.02$ | $-0.41$ | $-0.83$ to $+3.12$ | 11 |
| 3 | after hours (close to 8 pm) | 8 pm to 4 am (night session) | $+2.44$ | $+4.11$ | $-1.01$ to $+5.43$ | 82 |
| 4 | after hours | 8 pm to opening auction | $+5.74$ | $+9.50$ | $-0.37$ to $+11.30$ | 86 |
| 5 | night session (8 pm–4 am) | 4 am to opening auction | $+5.11$ | $+5.27$ | $-2.39$ to $+11.93$ | 50 |
| 6 | night session | open to 10:00 | $+0.19$ | $-0.59$ | $-8.09$ to $+9.63$ | 46 |
| 7 | pre-market (4 am–pre-open) | open to 10:00 | $+1.97$ | $-4.22$ | $-5.39$ to $+9.12$ | 8 |
| 8 | whole night (close–open) | open to 10:00 | $+8.18$ | $+4.16$ | $+2.93$ to $+15.24$ | 13 |
| 9 | whole night | 10:00 to 3:50 | $+0.59$ | $+4.54$ | $-4.44$ to $+5.23$ | 92 |
| 10 | first half hour | 10:00 to 3:50 | $+1.31$ | $+1.13$ | $-5.32$ to $+7.66$ | 46 |
| 11 | each half hour to 3:00 | the next half hour | $+0.50$ | $+1.14$ | $-0.31$ to $+1.59$ | 87 |

: Reversal in other windows: bps per dollar held, per window, before costs. Rows 3, 5, 6 and 7 require a 4 am price, so their baseline is every 5th night from September 2024 (103 nights); row 4 uses every 5th night from 2024 (146); the remaining rows use every day (734). In rows 3 – 5 the move is measured at last trades and the position from the quote midpoint (see the text). Row 11 averages the 11 pairs of consecutive half hours from 9:30 – 10:00 / 10:00 – 10:30 to 2:30 – 3:00 / 3:00 – 3:30.

**Measurement.** When the move and the subsequent position are both measured from the same noisy night quote, the noise alone produces an apparent reversal: an 8 pm quote that is too high makes the after-hours move appear positive and the following move negative. Measured in that way, as originally designed, rows 3, 4 and 5 had baselines of 4.88, 18.21 and 17.82 bps, and row 3 was at the 99th percentile on the new nights, whose 8 pm quotes were wider than usual. Table 2 instead measures the move at last-trade prices, so that a single erroneous quote cannot enter both windows. The baselines fall by half or more, and row 3 falls to the 82nd percentile.

**Results.** In the baseline, the move in almost every window partly reverses in the next. The largest reversals are of the whole night's move during the first half hour of trading (row 8, +8.2 bps per dollar over 30 minutes, the effect the day arm exploits), and of after-hours and night-session moves by the opening auction (rows 4 and 5, about +5). On the new nights and days, no window's reversal disappeared or changed sign beyond its typical range. After-hours moves reversed during the night session on 6 of 7 nights (row 3), somewhat more than usual, which provides a first indication that the new session is where part of the after-hours overreaction now unwinds. The opening reversal was weaker (row 8, 13th percentile), while the whole night's move continued to reverse later in the day (row 9, 92nd percentile). None of these results lies outside its range.

The night windows cannot be traded profitably. Their returns of 2 – 10 bps per dollar compare with night half-spreads of 50 – 150 bps. The tradable reversals remain those the project already uses, the late-day move into the close and the move reversed in the first half hour after the open, both of which occur during liquid hours, within or adjacent to an auction.

# Conditioning variables {#sec:situations}

**Concentrated late-day volume.** The main report found that a stock reverses more when an unusually large share of its daily volume trades between 3:00 and 3:50. Measured as in the main report, as the difference between the most and least concentrated terciles at the same move size, the effect was $+1.92$ bps per dollar on the new nights, against $+1.24$ in the baseline (56th percentile). Over the full history the recomputed effect is $+1.30$, as in the main report.

**Heavy night trading.** Each night, the strategy's positions are divided at the median of night volume, expressed as a share of each stock's regular-session volume. When the division uses the same night's volume, stocks with heavy night trading earned $+13.1$ bps per dollar more than those with light night trading (98th percentile). This comparison relies on hindsight, since night trading is known only after entry, and most of the difference arose between 4 am and the open, where news-driven pre-market moves occur. When the division uses the previous five nights' share, which is known at 3:50, the difference is $+6.2$, against $+0.4$ in the baseline (82nd percentile), within the typical range. The night-session piece alone shows $+1.4$ against $+0.8$ (55th percentile). Night trading activity therefore does not yet provide a usable conditioning variable.

# Summary and items to monitor {#sec:summary}

Figure \ref{fig:summary} places 27 measures from this note on a common scale. All fall within the 5th–95th percentile range of ordinary seven-day periods, whereas about three would be expected to fall outside it by chance. The only readings outside a range were two checkpoints of the night path, measured against a baseline sample that is too high (Section \ref{sec:exits}). Over its first week, overnight exchange trading did not visibly change the late-day reversal: the strategy behaved normally at both fills, as did the day arm; it continues to earn its return around the close rather than during the night; and moves in nearly every window still partly reverse. These results do not show that the edge is intact either, since seven days cannot distinguish an unchanged edge from a halved one.

![Every measure in this note: the percentile of the seven new days' average among the baseline's 7-day averages (grey: 5th–95th percentile). Right: the new average against the baseline average, in the measure's own units. Pieces of the night use quote midpoints on every 5th baseline night, except the closing auction, which uses every night; rows 3 – 5 of the other windows are the versions of Table 2.](figures/summary.pdf){#fig:summary}

**Items to monitor,** in order of importance:

1. **The closing-auction piece,** which moved against the strategy on 6 of 7 nights (8th percentile). If closing auctions now clear closer to the 3:50 price, part of the fast fill's edge would shift elsewhere.
2. **The reversal of after-hours moves during the night session** (row 3), a possible new location for part of the reversal, although not a tradable one at current night spreads.
3. **The opening reversal** (row 8), which was weaker, relative to the rest-of-day reversal (row 9), which was stronger.
4. **Quotes at 8 pm and just before the open,** which were wider than usual.

**Statistical power.** With a daily standard deviation of 6.3 bps, distinguishing a halving of the night strategy's edge (from 1.55 to about 0.8 bps a night) from no change requires about $(2 \times 6.3 / 0.78)^2 \approx 260$ trading days, roughly one year. The main report's January forward test can track these measures, and `after_dec6/study.py` recomputes them on new data.

**Checks added after the first run.** The following checks were not part of the design and are reported because they affect the interpretation of its results: the tilt of the every-5th-night sample and the resulting comparison of the closing-auction piece with every night; half-spreads computed as position-weighted medians, since averages were dominated by stub quotes; rows 3 – 5 with the move measured at last-trade prices; and the night-trading division based on the previous five nights.

# Data and files {.unnumbered}

All data come from the project's existing free sources and were accessed read-only: Alpaca bars, auction prints and best bid and offer (including the consolidated feed's new 8 pm – 4 am bars and Blue Ocean's), and earnings filing times from the SEC's EDGAR database. The data run through December 15, 2026 and were downloaded on December 16; earlier files are hard links to the project's datasets, so nothing was copied or modified. The folder `after_dec6/` contains the design (`DESIGN.md`), the study (`study.py`, which recomputes every number), the night-data download script and this note; its `README.md` lists the files.
