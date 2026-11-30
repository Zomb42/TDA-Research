# Equity results, November 29, 2026

Twenty-seven studies on 200 large US stocks, January 2016 – November 9, 2026. Studies 23–26 use data extended to November 27; the 12 trading days after November 9 were seen by no earlier study. Settings were chosen on dates before 2024; "2024 on" is the check period. Returns are before trading costs except in study 12, which charges measured costs. Read the [caveats](#caveats-that-apply-to-everything) before quoting any number.

Words used below:

- **H0 / groups**: raise a distance threshold from zero and link any two stocks closer than it. H0 tracks the separate groups and the distance at which each one merges into another.
- **H1 / rings**: a ring is a chain of stocks, each linked to the next, with no links across the middle. Its lifetime is how long it lasts as the threshold rises.
- **Peer correlation**: correlation between a stock's move and the average move of its peers over the next 20 days, with SPY's move removed. Higher means better peers.
- **Sharpe**: yearly return divided by yearly volatility.
- **Basis point (bp)**: 0.01%.
- **Cash neutral**: dollars held long equal dollars held short, so the book needs no net investment.
- **Gross**: dollars long plus dollars short. Every book here is scaled to a gross of 1.

## Main finding: the late-day reversal, hedged against peers

**The effect.** Late in the day, compare each stock's price with its average traded price since the open. A stock that has run up late, relative to the stocks it moves with, tends to give some of it back by the next morning, and one that has fallen late tends to recover. The book bets against that move and sells everything in the next opening auction.

**The recommended book** (studies 21–27; code: `tdaeq.late_day.recommended`). Every trading day:

1. **Signal.** For each stock, log(last trade ÷ average traded price since the open). Then **rank** it among the day's stocks, scaled from −0.5 to +0.5, so the book bets on the order of the moves and not their size (study 21).
2. **Leave out tonight's earnings reporters:** stocks whose earnings come out after the signal or before the next open, from SEC filing times (study 23).
3. **TDA half.** Bet against the signal, with equal dollars long and short inside every TDA peer group (H0 single linkage, groups rebuilt daily from 252 days of SPY-removed returns) and no SPY exposure. Weights are 1/variance, multiplied by 0.5–1.5 by how close each stock's nearest peer is, i.e. its H0 merge height (study 27). Only stocks with a peer are traded.
4. **PCA half.** The same bet, neutral to SPY and to the top 15 principal components of the same returns, with 1/variance weights. Every eligible stock is traded.
5. **Combine.** Add the two halves 50/50 and rescale to $1 gross. The halves' daily returns correlate 0.54.
6. **Trade.** Enter late in the day (two timings below) and exit in the next opening auction. Constant size.

| Before costs, 2017 – November 9, 2026 | Sharpe (95% interval) | Before 2024 / 2024 on | Return a year at 10x | Break-even fee |
|---|---:|---:|---:|---:|
| Original: signal 3:40, TDA groups only, rebuilt every 5 days (studies 10–11) | 2.21 (1.55 to 3.00) | 2.21 / 2.20 | 40% | |
| **Recommended, fast:** signal 3:50, filled at once at the 3:50 price | **5.13 (4.32 to 6.17)** | **5.23 / 4.87** | **65%** | **0.84¢** |
| **Recommended, ten minutes to trade:** signal 3:40, orders worked from 3:40 to 3:50 (filled at that window's average traded price) | **3.85 (3.07 to 5.07)** | **3.59 / 4.65** | **48%** | **0.65¢** |
| Signal 3:40, filled at the 3:50 price | 3.65 (2.89 to 4.72) | 3.59 / 3.85 | 44% | 0.59¢ |

Ten minutes of preparation costs 1.28 Sharpe (0.73 to 1.62): much of the information in the last ten minutes before 3:50 is lost. Even so, the slower version is far above the original.

At 10x, the fast version has 10% volatility a year and a worst day of −7.2% (April 2, 2020); the ten-minute version 10% and −10.3%. Both are positive in every year: from +20% (2023) to +172% (2020) for the fast version, and from +17% to +100% for the ten-minute one. 2020 gives about a fifth of the profit.

On the **12 trading days after November 9**, which no study saw, the fast version made 2.1 bps a day against 2.0 expected (7 of 12 days positive). The ten-minute version made 2.1 against 1.6 (6 of 12). Twelve days can only show that nothing has broken.

**How the gains add up** (fast timing):

| Step | Sharpe |
|---|---:|
| Tuned TDA book (3:50, daily rebuild, ranked) | 3.24 |
| Earnings reporters left out | 3.87 |
| Blended 50/50 with the PCA book | 4.96 |
| Nearest-peer weighting in the TDA half | 5.13 |

**What TDA contributes.**

- **Against sectors, a lot.** TDA groups beat sector hedges by +0.87 Sharpe and the market by +1.63 (study 22). It is the choice of members that matters: random groups of the same shape never match it (study 19).
- **Against the standard factor hedge, a tie.** Principal components do as well or better (study 22).
- **In the blend, a real but modest gain.** Half TDA beats the PCA book alone (4.90). Weighting by each stock's H0 merge height is the one revisited topological idea that passes a multiple-test check (study 27).
- **The share matters little.** TDA shares of 20%, 30%, 50% and 70% give 5.13, 5.19, 5.13 and 4.84.

**Costs decide whether it pays.** At $100M gross the book trades about 2.1 million shares a day, at a typical price of $94. Return a year at 10x after a per-share fee and the SEC fee:

| Fee per share | None | 0.1¢ | 0.2¢ | 0.3¢ | 0.5¢ | 1¢ |
|---|---:|---:|---:|---:|---:|---:|
| Fast (3:50) | 65% | 48% | 40% | 33% | 20% | −9% |
| Ten minutes to trade (3:40, worked to 3:50) | 48% | 34% | 27% | 20% | 8% | −18% |

These assume fills at the midpoint (fast) or at the window's average price (ten minutes). Paying the spread (3.2 bps on average, study 12) or price impact would remove much of the edge. Overnight financing is not charged (my estimate: 3–5% of capital a year).

**Capacity.** At $100M gross the book holds about 190 stocks. The median position is $0.37M, about 0.8% of that stock's trading from 3:50 to 4:00 (95th percentile 5.6%).

**What did not help:**

- betting with the late move for reporters, and trading peers on a reporter's opening jump (study 23);
- sizing up on "good" days (study 25);
- market-shape measures, coarser groups, and the group-wide late move (study 27);
- holding past the open (study 17).

Weekends give back somewhat more of the late move than weeknights, but not reliably (study 24).

**Still not tested:** real fills (a forward test with paper orders), and a stock list chosen without hindsight.

## Findings

1. **Groups are real; ring totals are mostly noise.** With a 252-day window, 94% of the links between groups are closer than 99% of the links in scrambled data. Total ring lifetime is the opposite: real data has *less* of it than noise (4.2 versus 16.9), and it mostly just mirrors the average correlation between stocks (correlation −0.79). This is why the old ring-based features added nothing.
2. **Reading the H0 tree by its long-lived branches fixes the "one giant group" problem.** It gives about 45 tight groups (MA/V, the refiners, the defence contractors, the insurance brokers) and leaves about 30% of stocks ungrouped. These peers track a stock at 0.62, against 0.41 for its sector peers. A plain method cut equally finely does just as well.
3. **A reversal bet against tight peers has half the risk for the same return.** Gross Sharpe 0.81 over 2017–2026 against 0.30 for the market-neutral version, and it made money in 9 of 10 years. But the edge is about 1 bp a day, which is too small to survive trading costs, and finding 7 shows where most of it comes from.
4. **Nothing we tested makes the bounce bigger.** Not peer tightness, not VIX, not the size of the move.
5. **Shape does not improve risk estimates.** Tree-based covariance estimates lose to standard shrinkage, and shape measures make a dispersion forecast slightly worse.
6. **The barcode of a stock's own price path adds nothing to a forecast.** Its main summary is exactly a plain quantity (distance travelled minus range), and learners score the same with or without it.
7. **Machine learning doubled the gross Sharpe of the peer-hedged book, and all of the gain is one effect: the late part of the day's move reverses overnight.** A one-line rule on that effect matches the learners (Sharpe 2.0 before costs, 2019 onward, breaking even at 1.7 bps). It uses the closing price as both the signal and the trade price, so study 10 tests it with intraday data.
8. **The late-day reversal is real and visible before the close.** A signal known 20 minutes before the close, traded 10 minutes before it and sold at the next open, has a Sharpe of 2.2 before costs (95% interval 1.6 to 3.0), 2.2 in both periods, and is positive in all 10 years. It earns 1.4 bps a day and trades twice its size daily, so it breaks even at 0.70 bps per dollar traded.
9. **The TDA peer hedge is worth about 0.8 Sharpe over sectors and 1.3 over the market** for this signal, and tuning the settings on early years picks a worse version than the default.
10. **After measured costs, only auction-to-auction trading survives.** Measured spreads at 3:50 pm average 3.2 bps, so an ordinary order loses money. Entering in the closing auction and leaving in the opening auction pays fees only: net Sharpe 0.97 (0.30 to 1.63).
11. **The paper's 1D-sweep barcode does not help, even inside the day where the effect lives,** and neither does learning the curve it is taken of (Remark 3.2 of the paper). Total bar length is exactly distance travelled minus range, the other summaries are 72–74% explained by plain path measures, and no learner, with or without the barcode, beats the one-line rule.
12. **The strategy's settings cannot be usefully tuned.** Of 576 versions over 2017–2026, the current settings rank 18th (Sharpe 2.20; middle version 1.41). The versions that beat it by about 0.1 do so in only 5 of 10 years, and tuning that never sees the years it is scored on does not beat the current settings. *Superseded by finding 15: changed one at a time the gains are small, but stacked they add +1.0.*
13. **It is the choice of members that matters, not just small groups.** With the same stocks and group sizes but members shuffled within sectors, 300 random versions reach a median Sharpe of 1.63 and never 2.21. Rebuilding the groups more often helps a little, with most of the gain reached by every 5 days; a shorter window does not help (study 19).
14. **HDBSCAN's density step hurts; plain H0 single linkage is the right reading.** With the smallest group kept at 2, raising `min_samples` merges tight groups into looser ones: Sharpe 2.21 at k = 1 (k = 2 is mathematically identical), 2.06 at k = 3 and 1.59 at k = 5 (−0.62, interval excludes zero). Rebuilding daily rather than every 5 days is +0.07 overall but not better from 2024 on (study 20).
15. **The small gains add up.** Reading the signal at 3:50 and trading at once, rebuilding the groups daily, and ranking the signal: Sharpe 3.24 against 2.20 (+1.04, 0.58 to 1.44), with the same edge at the quote midpoint (study 21).
16. **The standard factor hedge ties TDA, and the two combine.** Neutral to the top 10–25 principal components: as good as or better than the TDA groups (study 22). With earnings reporters left out, the factor book alone has 4.90 and a 20% TDA share adds +0.17 (0.02 to 0.34), more from 2024 on (study 26).
17. **Earnings nights are the main risk, and leaving them out is the largest single gain.** Stocks reporting that night are 1.6% of the book's dollars but 31% of its daily variance and 48% of the loss on its 10 worst days. Leaving them out: +0.59 for the TDA book, +1.02 for the PCA book. Their late moves do not reliably reverse, and a reporter's opening jump says nothing about its peers' moves later that day (study 23).
18. **Neither timing nor sizing adds anything reliable.** Weekends give back a little more of the late move than weeknights (10% against 6%, difference not certain) (study 24). Days with high VIX or widely spread late moves earn more, but they carry proportionally more risk, so sizing by them does not raise the Sharpe (study 25).
19. **One revisited topological idea passes a strict test.** Weighting stocks by their nearest-peer correlation (their H0 merge height) adds +0.25 to the TDA book, with a multiple-test interval from 0.04 to 0.47, and is positive in all 10 years. It lifts the recommended book from 4.96 to 5.13 and is now part of it. Twelve other revisited ideas fail: coarser groups for no-peer stocks, other weightings, sizing by H0 or H1 market shape, and the group-wide late move (study 27).

Short version: TDA pointed at the right structure (small tight groups, and stocks with no peers), and that structure is useful. In every head-to-head test a plain method that uses the same idea matched it, including the standard factor hedge (study 22). The largest effect found is not a shape: it is what happens to a stock in the last part of the trading day. TDA's contribution to it is the peer groups the bet is hedged against.

---

## 1. Noise floor (`s01_noise_floor`)

**Question.** How much of the shape is real? Each window was compared with scrambled copies: one where every stock keeps only its link to SPY (noise), and one where it also keeps its link to its sector.

| Window | H0 links beating noise | Ring lifetime: real / noise / market + sectors | Real rings above noise ceiling, per date | …above market + sectors ceiling |
|---|---:|---:|---:|---:|
| 120 days | 80% | 6.5 / 21.7 / 10.5 | 6.8 | 2.0 |
| 252 days | 94% | 4.2 / 16.9 / 6.4 | 4.3 | 2.7 |
| 504 days | 98% | 2.9 / 12.8 / 3.8 | 12.5 | 4.6 |

![Real versus scrambled over time](results/s01_noise_floor/2_over_time.png)

**What it means.** Use 252 days or more; at 120 days a fifth of the H0 links cannot be told from noise. Structure makes rings disappear, so a total over all rings measures how *unstructured* the market is. A few individual rings (2 to 5 per date) do beat a market-plus-sectors world, and those are the only ring features worth a further look.

**Could the test have missed a real ring?** A planted ring of 30 stocks explaining 30% of their non-market variance is found in 100% of trials at 252 days, and 52% of the time at 20%. The longest real ring is about the size a 30% planted ring produces.

## 2. Peer groups (`s02_peer_groups`)

**Question.** The old approach cut the H0 tree at one height and got one giant group. Does keeping the long-lived branches instead (HDBSCAN) give good peers?

| Peers, scored on the same stocks | Before 2024 | 2024 on |
|---|---:|---:|
| H0 tree cut into 11 groups (old approach, all stocks) | 0.11 | 0.20 |
| Sectors | 0.42 | 0.41 |
| Average linkage, 11 groups | 0.43 | 0.45 |
| Nearest 3 stocks | 0.58 | 0.60 |
| Average linkage, 80 groups | 0.59 | 0.60 |
| **Long-lived H0 branches (HDBSCAN)** | **0.60** | **0.62** |
| Average linkage, 100 groups | 0.62 | 0.64 |

![Peer quality against coverage](results/s02_peer_groups/1_peer_quality.png)

**What it means.** The gain over sectors is large and certain (+0.17 before 2024, +0.21 after; both intervals far from zero). The gain comes from using small tight groups and refusing to group stocks that have no close peer. Average linkage cut into 80–100 groups lands on the same line. What HDBSCAN adds is that it picks the number of groups itself and names the stocks with no peer. Sector peers explain those stocks poorly (0.28, against 0.41 for grouped stocks), so the "no peer" flag is meaningful. The latest groups are in [latest_groups.txt](results/s02_peer_groups/latest_groups.txt); the no-peer list includes AAPL, MSFT, NVDA, TSLA and META.

## 3. Is there a bounce? (`s03_signal_search`)

**Question.** Ten forms of the reversal signal, three ways of measuring what comes next.

![Bounce scores](results/s03_signal_search/1_bounce_scores.png)

**What it means.** Every bounce is small: no rank correlation is above 0.02. Followed to the next close, two forms are positive in all 10 years:

- the 1-day move **relative to TDA peers** (0.0085 before 2024, 0.0099 after, both intervals above zero);
- the **daytime part** of today's move, open to close (0.0150 and 0.0109).

The raw 1-day surprise scores higher than the peer version (0.0145 and 0.0125) but with an interval twice as wide: comparing with peers removes noise, it does not add edge. The overnight part of today's move does not reverse (0.0012 and 0.0053, both intervals include zero), and moves over 20 days do not reverse. That the daytime part carries the bounce is the first sign of what study 9 finds.

## 4. The reversal book (`s04_peer_reversal_book`)

**Question.** Does that turn into a strategy? Each book bets against today's move and differs only in what it is hedged against. Total long plus short is 1.

| Book, traded close to close, 2017–2026 | Return per year | Volatility | Sharpe (95% interval) | Worst drawdown |
|---|---:|---:|---:|---:|
| Market only | 1.7% | 6.2% | 0.30 (−0.32 to 1.06) | −17.7% |
| Sectors | 1.6% | 5.0% | 0.34 (−0.33 to 1.05) | −13.9% |
| Plain fine groups | 2.4% | 3.4% | 0.70 (0.01 to 1.45) | −7.6% |
| **TDA peer groups** | **2.8%** | **3.5%** | **0.81 (0.25 to 1.35)** | **−5.3%** |

![Cumulative returns](results/s04_peer_reversal_book/1_cumulative_returns.png)

**What it means.**

- Hedging each stock against its tight peers halves the volatility and keeps the return. The TDA book was positive in 9 of 10 years, and its Sharpe is 0.89 without 2020, so it does not depend on the 2020 spike. By period: 0.77 before 2024, 0.91 after.
- TDA groups and plain fine groups are not distinguishable (Sharpe difference +0.16 before 2024, −0.02 after, both intervals wide).
- **It is not profitable after costs.** The book earns 1.1 bps a day and trades 1.45 times its size daily, so it breaks even at 0.8 bps of cost per dollar traded. Real costs for these stocks are around 1 bp or more.
- It needs a trade at the same close the signal is measured on. Waiting for the next open cuts the Sharpe to 0.36.
- Study 9 splits today's move into the part up to the day's average traded price and the part from there to the close. Over 2019–2026 this book earns Sharpe 0.91; betting against the early part alone earns 0.45, and against the late part alone 2.00. Most of this book's edge is the late part.
- The 5-day version trades a fifth as much and breaks even at 1.7 bps (Sharpe 0.66; 0.49 before 2024, 1.14 after). That is the closest thing here to a tradable strategy, and it is still marginal.

## 5. When is the bounce stronger? (`s05_when_is_the_bounce`)

No split gives the same answer in both periods: not tightness (measured by H0 join distance or by plain correlation), not yesterday's VIX, not the size of today's move. For example the high-VIX third earns 2.7 bps a day before 2024 and 12.2 after, but the later figure rests on 121 days. Nothing here is usable as a filter.

## 6. Risk estimates (`s06_risk_estimates`)

**Question.** Build the lowest-risk portfolio from each covariance estimate (252-day window) and measure its real volatility over the next 20 days.

| Estimate | Before 2024 | 2024 on |
|---|---:|---:|
| Raw | 24.0% | 20.3% |
| H0 tree | 18.8% | 19.5% |
| Market + sectors | 16.2% | 13.0% |
| Average-linkage tree | 15.7% | 12.6% |
| Market + TDA peer groups | 15.6% | 12.7% |
| Shrunk (Ledoit-Wolf) | 15.2% | 10.9% |
| 10 PCA factors | 14.6% | 11.0% |

![Realized volatility by risk estimate](results/s06_risk_estimates/1_min_variance.png)

**What it means.** Every structured estimate beats the raw one. None beats ordinary shrinkage or a PCA factor model, and the H0 tree estimate is clearly the worst of them (24% to 79% more volatility than shrinkage). TDA peer groups are slightly better than sectors.

For a long-only portfolio, hierarchical risk parity cuts volatility by 9–11% against inverse-volatility weights. Running the same method with stocks in **random** order still gives 6–9%, so the tree contributes only the last 2–3 points, and the H0 tree and average-linkage tree give identical results.

## 7. Market shape through time (`s07_market_shape`)

![Timeline](results/s07_market_shape/1_timeline.png)

| Shape measure | Share already explained by plain measures |
|---|---:|
| Typical distance to nearest group (H0) | 85% |
| Total ring lifetime (H1) | 80% |
| Change in ring diagram over 5 days | 26% |
| Share of stocks with no close peer | 25% |
| Number of TDA peer groups | 15% |

**What it means.** The two classic summaries carry little that average correlation does not. The group counts are new information, but adding all five shape measures to a forecast of next week's dispersion (built on recent dispersion and VIX) raises the error: +13% before 2024, +3% after, with both intervals including zero.

One thing worth watching: on November 9, 2026 the average correlation between stocks after removing SPY is 0.20, higher than on 96% of days since 2017 and the highest since May 2021. Stocks are moving together in ways the market index does not explain.

## 8. The shape of one stock's own path (`s08_path_shape`)

**Question.** "Topological Attention for Time Series Forecasting" (Zeng et al., 2021) uses a different kind of TDA: the barcode of a single series. It lists every dip that was later recovered and every bump that was later given back. Does that help forecast a stock's next move? This tests the feature without the paper's neural network.

![The barcode of one path](results/s08_path_shape/1_what_the_barcode_is.png)

| Barcode summary, 60-day path | Share already explained by range, net move, distance travelled and position in range |
|---|---:|
| Total swing length | 100% |
| Longest recovered swing | 67% |
| Number of swings of 1+ daily moves | 52% |

The first row is an exact identity, checked in the library tests: **total swing length = distance travelled − range**.

A learner was trained on all earlier years and scored on the next (2019 onward, 459,275 stock-days), with 15 plain features and then with 42 barcode features added.

| Rank correlation of forecast with next day's move | 2019–2023 | 2024 on |
|---|---:|---:|
| Bet against move versus peers, nothing fitted (stocks with peers only) | 0.0083 | 0.0099 |
| Ridge, plain features | 0.0088 | 0.0088 |
| Ridge, plain + barcode | 0.0100 | 0.0103 |
| **Gain from the barcode, ridge** | **+0.0011 (−0.0035 to 0.0058)** | **+0.0015 (−0.0036 to 0.0063)** |
| Gain from the barcode, boosted trees | −0.0017 (−0.0068 to 0.0035) | −0.0006 (−0.0086 to 0.0074) |

![Learners](results/s08_path_shape/2_learners.png)

**What it means.** The barcode adds nothing we can measure, with a straight-line learner or a non-linear one. Fitted learners also do not beat the one-line reversal rule. Splitting stocks by how choppy their path has been gives no stable pattern in the bounce either. The paper's neural network was not run (PyTorch is not installed); these results say its input carries no detectable extra information here, so a larger model has nothing more to find.

## 9. Machine learning without topology (`s09_ml_forecast`)

**Question.** Can a learner combine plain signals into a better forecast than a one-line rule? Each stock gets 39 features a day (recent moves, trend, risk, volume, what its peers did, where it sits in its recent range). Three learners with settings fixed in advance: ridge (a straight-line fit), boosted trees, and a small neural network. Each is trained on all earlier years and scored on the next, 2019 onward, and its forecast is placed in the same peer-hedged book as study 4.

Today's move is also split in two: the **early part** runs from yesterday's close to today's average traded price, the **late part** from that average price to the close.

| What decides the trades (peer-hedged book, 2019–2026, before costs) | Traded at the close, held 1 day: Sharpe (95% interval) | Break-even cost | In at the next open, out at the close: Sharpe |
|---|---:|---:|---:|
| Rule: bet against the whole move (study 4) | 0.91 (0.41 to 1.56) | 0.9 bps | 0.39 |
| Rule: bet against the early part | 0.45 (−0.14 to 1.19) | 0.5 bps | 0.32 |
| **Rule: bet against the late part** | **2.00 (1.20 to 2.77)** | **1.7 bps** | 0.52 |
| Ridge, all 39 features | 1.91 (1.16 to 2.67) | 1.8 bps | 0.61 |
| Boosted trees, all 39 features | 2.08 (1.20 to 2.84) | 1.7 bps | 0.58 |
| Neural network, all 39 features | 1.06 (0.31 to 1.74) | 0.8 bps | 0.46 |
| Ridge, today's close not used (27 features) | 0.80 (0.12 to 1.65) | 0.7 bps | 0.05 |
| Boosted trees, today's close not used | 0.48 (−0.21 to 1.32) | 0.4 bps | −0.14 |
| Neural network, today's close not used | 0.26 (−0.29 to 0.84) | 0.2 bps | 0.22 |

![Sharpe of each book](results/s09_ml_forecast/1_book_sharpe.png)

**What it means.**

- **ML helped on paper.** Ridge and boosted trees double the gross Sharpe of the peer-hedged book (difference from the rule +1.00, interval 0.12 to 1.73, and +1.17, interval 0.14 to 2.01).
- **A one-line rule does the same.** Betting against the late part of today's move reaches 2.00 with nothing fitted. When every feature is rebuilt so that today's move ends at the day's average price instead of the close, the learners fall to the simple rule's level or below. The learners found one effect, and it is this one.
- **The gain sits entirely between the close and the next open.** Entered at the next open, every book is back at 0.6 or below.
- **It may not be tradable.** The closing price is both the signal and the trade price. Either prices are pushed late in the day and drift back overnight, or the closing print itself is noisy; daily data cannot tell these apart. In both cases you cannot see the close and then trade at it. A tradable version has to take the signal a few minutes before the close, which needs minute bars.
- **Size.** The late-part rule earns 2.4 bps a day, trades 1.44 times its size daily, and has a Sharpe of 0.82 after a cost of 1 bp per dollar traded. By period: 1.84 for 2019–2023, 2.35 for 2024 on.
- **The neural network is the worst learner in every setting**, which is what to expect when the signal is this small.

**A trap this study exposed.** The 200 stocks are the largest as of 2026, so a stock that was small in 2018 is on the list only because it grew. Used alone, dollar volume has a rank correlation of −0.016 (−0.028 to −0.005) with the next 5 days' move: smaller stocks did better, by construction. Removing the 8 features that say what kind of stock it is (size, beta, volatility, peer tightness, long-run trend) leaves the 1-day book unchanged (1.92 and 2.01), so the result above does not come from this. It does cut the 5-day books (boosted trees 1.03 to 0.53, neural network 1.20 to 0.08, against 0.73 for the rule), so the 5-day gains with all features should not be trusted.

## 10. Is the late-day reversal tradable? (`s10_late_day_tradable`)

**Data.** Intraday bars for all 2,477 trading days, January 2017 – November 9, 2026; 2,455 of them have a full year of history and are traded.

**Data checks.** Every file was compared with the daily bars:

- No duplicate or out-of-order bars, and every bar falls inside its window. Half days (20) are handled.
- 99.8% of stock-days have every bar. The rest are missing, mostly on six days when the provider's feed has holes in the last half hour (for example April 19, 2021: 30% of stocks complete). The first version of the loader filled those from the 3:30 pm price, which made a stale price look like a late move. It now leaves them missing; this moved the bold row from 2.28 to 2.21.
- Opening prices match the daily file (median gap 0), and the last regular trade sits a median 1.4 bps from the official close.
- The largest gaps between the last trade and the official close are in March 2020 (for example Hilton on March 18: last trade 57.01, official close 48.22, next open 55.00). These are either real auction dislocations from that week or bad closing prints; the check without the crash is below.
- The daily file's bar for January 24, 2022 has the right open and close but a wrong high, low and volume (far too narrow for that day). Studies 1–8 use only opens and closes. Study 9 uses that day's high, low, volume and average price for one day out of about 2,450.

**Question.** Study 9's rule used the closing price as both signal and trade price. With intraday bars the late move can be cut into three pieces, by when each is visible:

| Piece of the late move | Typical size |
|---|---:|
| Day's average price so far, up to 10 minutes before the close | 34 bps |
| The last 10 minutes of trading | 14 bps |
| The closing auction (last regular trade to official close) | 1.4 bps |

| Signal (peer-hedged book, before costs) | Traded | Sharpe, 2017–2026 (95% interval) | Before 2024 | 2024 on | Return per day | Break-even cost |
|---|---|---:|---:|---:|---:|---:|
| As in study 9 (not tradable) | at the close, to the next open | 2.34 (1.72 to 3.12) | 2.54 | 1.79 | 1.8 bps | 0.91 bps |
| Known 10 minutes before the close | at the close, to the next open | 1.44 (0.78 to 2.12) | 1.57 | 1.17 | 0.8 bps | 0.42 bps |
| Known 10 minutes before the close | 10 minutes before the close, to the next open | 3.09 (2.41 to 3.81) | 3.33 | 2.59 | 1.9 bps | 0.95 bps |
| **Known 20 minutes before the close** | **10 minutes before the close, to the next open** | **2.21 (1.55 to 3.00)** | **2.21** | **2.20** | **1.4 bps** | **0.70 bps** |
| Known 30 minutes before the close | 10 minutes before the close, to the next open | 1.97 (1.26 to 2.84) | 1.89 | 2.18 | 1.2 bps | 0.62 bps |
| Last 10 minutes of trading only | at the close, to the next open | 2.57 (1.63 to 3.78) | 2.63 | 2.41 | 1.8 bps | 0.91 bps |
| Closing auction only | at the close, to the next open | 1.53 (0.98 to 2.12) | 1.93 | 0.50 | 1.6 bps | 0.80 bps |

![Which piece reverses](results/s10_late_day_tradable/1_which_piece.png)

**What it means.**

- **It is not an artifact of the closing price.** The auction moves the price 1.4 bps against a 34 bps signal. The bold row shares no price between signal and trade, holds in both periods (2.21 and 2.20), and is positive in all 10 years.
- **The reversal starts before the close.** For the same signal, trading 10 minutes before the close earns about twice what waiting for the auction earns. (The 3.09 row uses one price as both signal and entry, so it is slightly flattered; the 20-minute row is the clean one.)
- **Every piece reverses**, including the last 10 minutes and the auction itself.
- **It does not depend on the 2020 crash.** Without February 24 – April 30, 2020 the bold row's Sharpe is 2.42 (1.71 to 3.04), and the crash supplies 5% of its profit. The closing-auction-only row depends on it most (28% of its profit) and still has 1.48 without it.
- **Costs decide it.** These books go in and out once a day, so they trade twice their size daily. The bold row breaks even at 0.70 bps per dollar traded and has a Sharpe of −0.93 after a 1 bp cost. I have no bid-ask data for these stocks here; my estimate is that paying the spread on large US stocks costs about that much. The edge is therefore about the size of the cost of trading with ordinary market orders. It would be profitable only with cheaper execution, for example passive limit orders.

## 11. Characterizing the late-day reversal (`s11_late_day_characterize`)

**Question.** For study 10's main version (signal at 3:40, entered at 3:50, sold at the next open): does the TDA hedge matter, can it be tuned honestly, where does the money come from, and how big could it be?

**The hedge.** Same signal, same trades, only the groups the book is neutral inside change.

| Hedge | Sharpe, 2017–2026 (95% interval) | Before 2024 | 2024 on | Worst drawdown |
|---|---:|---:|---:|---:|
| **TDA peer groups** | **2.21 (1.55 to 3.00)** | **2.21** | **2.20** | **−2.0%** |
| Plain fine groups (average linkage, 100 groups) | 2.14 (1.49 to 2.85) | 2.54 | 1.18 | −1.8% |
| Sectors | 1.43 (0.88 to 2.03) | 1.39 | 1.54 | −2.9% |
| Market only | 0.88 (0.38 to 1.45) | 0.86 | 0.93 | −3.7% |
| Market only, same stocks as TDA | 0.79 (0.33 to 1.32) | 0.92 | 0.47 | −5.5% |

TDA minus sectors: +0.77 (0.21 to 1.46). TDA minus market: +1.33 (0.73 to 2.02). TDA minus plain fine groups: +0.07 (−0.59 to 0.70).

![Hedges](results/s11_late_day_characterize/1_hedges.png)

**Tuning.** I tried 25 versions (3 signal times × 5 hedges × 2 ways of trading, leaving out the one that uses a single price for signal and trade), chose the best on dates before 2024, and scored it once on 2024 on. The best early choice was plain fine groups (2.54 before 2024), which fell to 1.18 after. The default TDA version held at 2.21 and 2.20. Across all 25, early and late Sharpes have a rank correlation of 0.68: which hedge is better persists, but the single top pick does not. So the settings stay as they were, without further tuning.

**Where the money comes from** (profit per dollar held per day, before costs):

| Split | Result |
|---|---|
| Sector | Positive in all 11; strongest in Communication (3.8 bps), weakest in Materials (0.5 bps) |
| Stock size | Smaller third 1.7 bps, larger thirds 1.3 bps |
| Yesterday's VIX | High third 2.4 bps, low and middle 1.0 bps; high-VIX days give 47% of the profit |
| Signal size | Small signals 2.1, middle 1.0, large 1.2 bps per dollar held: no clean pattern |
| Year | Positive in all 10, from 0.6 bps (2017) to 2.2 bps (2022) |
| Weekday | Positive every weekday; Tuesday highest (2.5 bps); probably noise with 5 buckets |

![Where the money comes from](results/s11_late_day_characterize/2_where_the_money_comes_from.png)

**Profit over the years, and the November 2026 sell-off.** Every year is profitable before costs, from +1.4% (2017) to +5.5% (2022), at a gross of 1. The data covers the sell-off from October 6 to November 5, 2026 (SPY −5.9%, including −4.4% on November 5). The trade placed on November 5 made +22 bps.

![Profit over time](results/s11_late_day_characterize/3_profit_over_time.png)

**The main risk is earnings.** The book holds positions from 3:50 pm to the next open, which is exactly when companies report earnings. The trade placed on October 28, 2026 lost 71 bps, the second-worst day in 10 years (the worst is April 2, 2020, −171 bps). Almost all of it came from three stocks the book was long: FTNT fell 27% overnight, NOW 19% and GOOGL 12%. Of the eight worst days, two fall in the middle of earnings season (October 28, 2026 and August 6, 2025); three are in March–June 2020. Skipping stocks that report that evening would probably remove most of these losses, but it needs an earnings calendar, which this project does not have.

**Capacity.** Each position as a share of the stock's dollars traded in the last 10 minutes:

| Gross book size | Median position | 95th percentile |
|---|---:|---:|
| $10 million | 0.12% | 0.75% |
| $100 million | 1.2% | 7.5% |
| $1 billion | 12% | 75% |

Up to a few tens of millions the book is small next to the closing trade. At $1 billion it would move the prices it trades at.

## 12. After measured trading costs (`s12_late_day_costs`)

**Data.** Real bid and ask quotes in the 5 seconds before 3:50 pm, on every 5th trading day (496 days), for all 200 stocks (`market_data/download_equity_quotes.py`). Each stock's median spread in each calendar quarter is applied to every day of that quarter.

| Median full bid-ask spread at 3:50 pm | 2017 | 2019 | 2021 | 2023 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|
| bps of the price | 1.6 | 1.8 | 2.5 | 2.4 | 3.3 | 3.7 |

Weighted by the book's positions, the spread averages 3.2 bps, wider than the 1–2 bps I had guessed.

**Costs charged.** Half the spread when trading against the market (an auction order pays none, since everyone gets one price); a regulatory fee of 0.278 bps on every dollar sold (the 2025 rate, assumed for every year); no commission; short borrowing ignored (under 0.01 bps a day for these stocks).

| Way of trading | Before costs (bps a day) | Costs | After costs | Net Sharpe (95% interval) | Before 2024 / 2024 on |
|---|---:|---:|---:|---:|---:|
| A: signal at 3:40, ordinary order at 3:50, exit in the opening auction | 1.41 | 1.86 | −0.45 | −0.71 (−1.31 to −0.16) | −0.42 / −1.38 |
| **B: signal at 3:50, closing auction in, opening auction out** | **0.84** | **0.28** | **+0.57** | **0.97 (0.30 to 1.63)** | **1.08 / 0.73** |
| B40: as B, signal at 3:40 | 0.62 | 0.28 | +0.34 | 0.56 (−0.09 to 1.26) | 0.53 / 0.63 |
| C: as A, also half the spread at the open (assumed twice the 3:50 spread) | 1.41 | 5.02 | −3.61 | −5.62 | — |

![After costs](results/s12_late_day_costs/1_after_costs.png)

**What it means.**

- **An ordinary order loses money.** Half the spread (1.6 bps) is more than the 1.4 bps the trade earns, and spreads have widened over the decade.
- **Auction orders make it profitable but small.** On NYSE the deadline for a closing-auction order is 3:50 pm, so version B needs the signal computed and the orders sent at 3:50 exactly. B40 leaves ten minutes and keeps a little over half the net edge.
- **Size.** Version B earns 1.4% a year with 1.5% volatility per dollar of gross. Scaled to 10% volatility (6.8 times gross) that is about 10% a year before financing; at the 2 times overnight leverage I understand ordinary margin accounts allow, about 3%.
- **Not included:** the cost of borrowing to lever, price impact (see capacity), and whether my "next open" price is exactly the opening auction price.

## 13. The 1D-sweep barcode inside the day (`s13_intraday_barcode`)

**Data.** 5-minute bars on every 5th trading day, 487 days (63,176 stock-days with a peer group).

**Question.** Study 8 tested the barcode of each stock's path over 20–60 days. The late-day effect lives inside one day, so this applies the same 1D sweep to each stock's 5-minute path from the open to 3:40 pm: valley bars sweeping up, peak bars sweeping down. Target: the move from 3:50 pm to the next open, against peers.

**Is it new information?** Mostly not. Total valley length plus total peak length equals distance travelled minus range exactly (largest difference 7 × 10⁻¹⁵; the library tests also check it on random paths). The longest bars and the bar counts are 72–74% explained by plain path measures (range, distance travelled, position in the range, straightness).

**Does it say which late moves reverse?** Reversal (lowest fifth minus highest fifth of the signal, against peers) in each third of each measure, within the day, 486 days:

| Split by | Lowest third | Middle | Highest third |
|---|---:|---:|---:|
| Barcode: longest recovered swing | 7.1 bps | 5.4 | 5.7 |
| Barcode: number of swings | 7.1 | 5.5 | 2.9 |
| Plain: choppiness (1 − net move ÷ distance travelled) | 9.9 (4.9 to 15.0) | 5.5 | 4.5 (0.0 to 9.4) |

No split separates stocks that reverse from stocks that don't. The plain one looked strong when this study first ran on 98 days (straightest minus choppiest third: 16.1 bps, 3.3 to 27.3). On the 388 days that were not part of that first run it is 2.7 bps (−3.9 to 9.5), and study 15 finds the same on 1,961 other days. It was chance.

**Does a learner do better with it?** Each learner was trained on earlier years and scored on the next, 2019 onward (392 days):

| Forecast | Rank correlation (95% interval) |
|---|---:|
| Rule: bet against the signal versus peers | 0.041 (0.027 to 0.054) |
| Ridge, plain path measures | 0.037 (0.025 to 0.049) |
| Ridge, plain + barcode | 0.034 (0.023 to 0.045) |
| Ridge, barcode only | 0.020 (0.012 to 0.028) |
| Boosted trees, plain + barcode | 0.022 (0.011 to 0.033) |
| Gain from adding the barcode: ridge | −0.003 (−0.009 to 0.002) |
| Gain from adding the barcode: boosted trees | −0.001 (−0.009 to 0.008) |

![Intraday barcode](results/s13_intraday_barcode/1_intraday_barcode.png)

Put into the peer-hedged book, no forecast beats the rule; the closest, ridge on plain + barcode, differs by +0.17 Sharpe (−0.71 to 1.11). The barcode on its own carries a little signal (0.020), but only the part it shares with plain path measures.

## 14. Learning the curve the barcode is taken of (`s14_learned_filter`)

**Question.** Remark 3.2 of Zeng et al. (2021) suggests learning the function that is swept, instead of sweeping the raw series. A small network reads each stock's day (5-minute price path and volume, open to 3:40 pm) and outputs one curve, starting as the price path itself. The barcode of that curve feeds the forecast. Each bar's length is a difference of two points on the curve, so the network can be trained through it (`topology.path_pairs`; checked to start exactly equal to the plain barcode). Two controls get the same inputs and training: the same learned curve summarized by plain numbers, and plain features only. Trained on earlier years, scored on 2021–2026 (291 days), two random starts averaged.

| Model | Rank correlation (95% interval) | Book Sharpe before costs |
|---|---:|---:|
| Learned curve + barcode | 0.028 (0.015 to 0.041) | 3.58 |
| Learned curve, no barcode | 0.030 (0.018 to 0.043) | 3.57 |
| Plain features only | 0.027 (0.014 to 0.040) | 3.76 |
| Rule: bet against the signal versus peers | 0.045 (0.031 to 0.059) | 4.17 |

Learned barcode minus the same curve without it: Sharpe 0.00 (−1.44 to 1.57). Minus plain features: −0.18 (−1.73 to 1.60). Minus the rule: −0.59 (−1.97 to 0.75).

**What it means.** The learned barcode is no better than its controls, and all three fitted models score below the one-line rule. (These Sharpes come from every 5th day, 2021–2026 only, which is why they are higher than elsewhere; compare them with each other, not with other sections.) With this data the barcode, learned or not, carries nothing a plain summary of the same path does not.

## 15. Checking a pattern found by accident (`s15_straight_runs`)

**Question.** Study 13 noticed, when it first ran on about 100 days, that straight runs into 3:40 pm reverse much more than choppy ones (17 against 1 bps). It was not planned. Here straightness (move since the open ÷ distance travelled) is measured from the 30-minute path, which exists for every day, and the test uses only the 1,961 days outside the 5-minute sample, none of which study 13 saw.

| Reversal by the next open (against peers) | Choppiest third | Middle | Straightest third |
|---|---:|---:|---:|
| Held-out days (1,961) | 4.4 bps (2.3 to 6.6) | 2.8 | 6.0 (3.7 to 8.3) |
| 5-minute sample days, same 30-minute measure (490) | 5.4 | 4.1 | 9.1 |

Straightest minus choppiest on held-out days: +1.5 bps (−1.5 to 4.5).

![Straight runs](results/s15_straight_runs/1_straight_runs.png)

**What it means.** Not confirmed. Every third reverses, and the gap is within noise. Trading only the straighter half of the stocks lowers the Sharpe (before costs 1.39 against 2.14 for all stocks on the same days), because half the stocks gives less diversification. The pattern in study 13 was most likely chance.

Two side results on the held-out days: the main book before costs has a Sharpe of 2.14 (1.52 to 2.94), and the auction-to-auction version after costs 0.92 (0.20 to 1.60). Both match studies 11 and 12, on days those studies' design never depended on.

## 16. Tuning the settings (`s16_tuning`)

**Question.** The strategy's settings were chosen once, without tuning. Would small changes make it better? Tested on version A (signal at 3:40, bought or sold at 3:50, sold at the next open, before costs), and repeated on the auction version after fees.

**The grid**, fixed before looking at results: the average price the signal compares against (since the open / last 4 hours / 2 hours / 1 hour); the signal's form (raw move / divided by the stock's volatility / rank within the day / extremes clipped at 3 standard deviations); position weights (1 ÷ variance / 1 ÷ volatility / equal); peer groups (252 or 126 days of history; smallest group 2, 3 or 5 stocks); and stocks with no peer (left out / traded, hedged within their sector). That makes 576 versions, each run over all of 2017–2026.

**Why not just take the best one?** With 576 tries some win by luck, so the best 10-year Sharpe overstates what that version would earn in future. The 10 years were therefore used three ways:

1. **Sensitivity.** All 576 versions over the full 10 years. Is the current setting on a broad plateau, or is it in a dip that a nearby setting clearly fixes?
2. **Walk-forward.** For each year from 2019, pick the version that was best on all earlier years and trade it that year. The joined record is what tuning would really have earned.
3. **Interleaved years.** Pick on odd years and score on even years, then the reverse, so all 10 years are scored by a choice that never saw them.

**Sensitivity (version A, before costs).**

| | Sharpe, 2017–2026 |
|---|---:|
| Current setting | 2.20 (rank 18 of 576) |
| Middle of the 576 versions | 1.41 |
| 90th percentile | 1.81 |
| Best in hindsight (optimistic) | 2.45 |

| Change one setting from the current one | Sharpe | Change (95% interval) |
|---|---:|---:|
| Average over the last 4 hours instead of since the open | 1.47 | −0.73 (−1.14 to −0.32) |
| Average over the last hour | 1.11 | −1.09 (−1.97 to −0.19) |
| Signal clipped at 3 standard deviations | 2.30 | +0.11 (0.00 to 0.25) |
| Signal as a rank within the day | 2.30 | +0.11 (−0.20 to 0.46) |
| Weights 1 ÷ volatility | 2.23 | +0.03 (−0.18 to 0.21) |
| Smallest peer group 5 stocks | 1.71 | −0.48 (−1.14 to 0.04) |
| 126 days of peer history | 2.14 | −0.06 (−0.65 to 0.42) |
| Stocks with no peer traded, hedged in their sector | 1.59 | −0.61 (−1.29 to −0.02) |

![Tuning](results/s16_tuning/A_before_costs/1_tuning.png)

**Honest tuning.**

| | Sharpe | Against the current setting (95% interval) |
|---|---:|---:|
| Current setting, 2019–2026 | 2.26 | |
| Walk-forward tuned, 2019–2026 | 2.32 | +0.06 (−0.85 to 0.78) |
| Current setting, 2017–2026 | 2.20 | |
| Interleaved-years tuned, 2017–2026 | 1.79 | −0.41 (−1.07 to 0.16) |

**What it means.**

- **Three current choices are clearly right.** These are comparing against the average since the open, keeping groups as small as 2 stocks, and leaving out stocks with no close peer. The last two are the TDA choices from study 2.
- **The only changes that look better are tiny and inconsistent.** Clipping or ranking the signal adds about 0.1 Sharpe over 10 years but is better in only 5 of 10 years each.
- **Differences between versions are partly real but mostly luck.** A version's Sharpe on odd years and on even years have a rank correlation of only 0.36. The version walk-forward kept choosing (ranked signal, 126-day peer history) won every year from 2017 to 2021 and then lost badly from 2022 to 2024.
- **Tuning would not have helped.** Walk-forward ties the current setting and interleaved years loses to it.
- **The current settings stay as they are.**

**The best version in hindsight** (for curiosity, not to trade): average since the open, the signal as a rank within the day, weights 1 ÷ variance, peer groups from 126 days of history with a smallest group of 2, stocks with no peer left out. Over 2017–2026 it has a Sharpe of 2.45 (1.73 to 3.12), 3.4% a year with 1.4% volatility, and a worst drawdown of −1.25%. But its daily returns correlate only 0.57 with the current version, its edge over it is +0.25 (−0.52 to 0.88), and it fell from 2.78 before 2024 to 1.66 after (it made only +0.3% and +0.6% in 2023 and 2024). The current version is 2.19 and 2.20 in the two periods.

**The auction version after fees** (study 12's version B) gives the same answer:

- the current setting ranks 74th of 576 (net Sharpe 0.95; middle version 0.73);
- odd and even years barely agree (rank correlation 0.18);
- walk-forward tuning earns 0.43 against 0.98 for the current setting, and interleaved years 0.78 against 0.95.

Its results are in `results/s16_tuning/B_auction_after_fees/`.

## 17. When to sell the next morning (`s17_exit_timing`)

**Question.** The book sells at the next official open (9:30 am). The first minutes of trading are the noisiest of the day. Would selling a little later, or holding longer, do better? Same positions in every row, only the exit time changes; before costs.

| Sell at | Profit per day | Daily volatility | Sharpe (95% interval) |
|---|---:|---:|---:|
| **9:30, the official open (current)** | **1.41 bps** | **10.1 bps** | **2.21 (1.55 to 3.00)** |
| 10:00 | 1.03 | 13.6 | 1.20 (0.48 to 1.94) |
| 10:30 | 1.15 | 14.8 | 1.23 |
| 11:00 | 1.32 | 15.1 | 1.38 |
| 12:00 | 1.46 | 15.9 | 1.47 |
| The next close, 4:00 pm | 1.77 | 17.1 | 1.64 (0.96 to 2.31) |

On the 491 days with 5-minute bars, every exit from 9:35 to 10:00 is worse than the open. The book gives back about 0.8 bps in the first 5 minutes, and selling at 9:35 instead of 9:30 costs 1.18 Sharpe (0.37 to 1.94).

![Exit times](results/s17_exit_timing/1_exit_times.png)

**What it means.**

- **Selling at the open is clearly best.** The official opening price carries part of the reversal that the first minutes of trading then undo, so it has to be an opening-auction order: an ordinary order a few minutes later loses that part.
- **Holding to the next close earns more in total** (1.77 against 1.41 bps), because the drift continues during the day. But it adds much more risk than return.

## 18. Two kinds of improvement: combining versions, and trading faster (`s18_combining_and_speed`)

**Combining versions.** Versions of the same strategy are not the same book: across the 576 versions of study 16, daily returns have a median pairwise correlation of only 0.44. Holding several at once lets their construction noise partly cancel. Choosing which ones to hold, though, has the same luck problem as choosing one.

| Before costs | Sharpe (95% interval) | Before 2024 / 2024 on |
|---|---:|---:|
| Current version | 2.20 (1.55 to 2.99) | 2.19 / 2.20 |
| Best of 576 in hindsight | 2.45 (1.73 to 3.12) | 2.78 / 1.66 |
| Current + best, half each (best chosen with hindsight: optimistic) | 2.61 (1.96 to 3.30) | 2.78 / 2.21 |
| Average of all 576 (nothing chosen, includes clearly bad versions) | 2.02 (1.39 to 2.63) | 2.19 / 1.61 |
| Each year, average of the 10 versions best on earlier years (2019 on) | 2.29 (1.64 to 3.02); current 2.26 on the same days | |
| Each year, average of the 50 best on earlier years (2019 on) | 2.34 (1.74 to 3.12); current 2.26 on the same days | |

Blending chosen fairly (the last two rows) does slightly better than both the current version and the single walk-forward pick of study 16 (2.32). The gain is small, but blending is the safer way to use the grid.

**A different strategy.** Study 4's books against TDA peers, combined with the late-day book (best fixed mix of the two, weights chosen with hindsight):

| Other strategy | Its Sharpe | Correlation with the late-day book | Best mix |
|---|---:|---:|---:|
| 1-day reversal, close to close | 0.81 | 0.31 | 2.19 (late-day alone 2.18) |
| 5-day reversal | 0.66 | 0.01 | 2.27 |

The 1-day reversal adds nothing: its profit is mostly the same late-day effect (study 10). The 5-day reversal is genuinely uncorrelated but weak, so it adds about 0.1.

**Trading faster.** Study 10's best-looking row reads the signal at 3:50 from the last trade and trades at that same price (Sharpe 3.09). I suspected this was flattered by bid-ask bounce: a trade prints at either the bid or the ask, so a stock whose last print was at the bid looks like it fell, and the backtest buys at that low price. The quotes at 3:50 (study 12, every 5th day) test it, using the midpoint instead:

| On the 496 days with quotes, before costs | Profit per day | Sharpe | Against the current version |
|---|---:|---:|---:|
| Current: signal at 3:40, trade at the 3:50 last trade | 1.49 bps | 2.42 | |
| Current signal, trade at the 3:50 midpoint | 1.44 | 2.34 | −0.05 bps |
| Signal at 3:50 from the last trade, trade at that price | 1.99 | 3.17 | +0.49 (0.26 to 0.73) |
| **Signal at 3:50 from the midpoint, trade at the midpoint** | **1.95** | **3.12** | **+0.46 (0.23 to 0.70)** |

The midpoint version keeps almost all of the gain, and the last trade sits a median 0.6 bps from the midpoint. So the gain is not bounce: it is real information in the last 10 minutes before 3:50, which a system that reads and trades within moments could capture. That still means trading in the open market at 3:50 rather than in the closing auction, so in practice it pays the spread that this before-costs comparison ignores.

## 19. Random groups, and the two grouping settings never varied (`s19_grouping_checks`)

**Question.** Does it matter *which* stocks TDA puts together, or would any small groups do? And do the correlation window (252 days) and how often the groups are rebuilt (every 5 days) matter? Same strategy as study 11 (signal 3:40, trade 3:50, sell at the next open, before costs); only the groups change. SPY beta, weights and signal are the current version's.

**Random groups.** On every rebuild date, keep TDA's grouped stocks and its group sizes and shuffle the members, 300 times each:

| Hedge, 2017–2026 | Sharpe |
|---|---:|
| Market only, same stocks | 0.79 |
| Random groups, shuffled anywhere: median (5th to 95th percentile) | 0.74 (0.58 to 0.92) |
| Sectors | 1.43 |
| Random groups, shuffled only within sector: median (5th to 95th percentile) | 1.63 (1.44 to 1.86); best of 300: 1.96 |
| **TDA peer groups** | **2.21** |

No shuffle of either kind reached 2.21. Before 2024 and from 2024 on the picture is the same (within-sector shuffles 1.78 and 1.33 at the median; TDA 2.21 and 2.20).

**What it means.** The +0.78 that TDA groups add over sectors splits in two. About +0.2 comes from cutting sectors into small groups at all (sectors 1.43 → random small groups within sector 1.63). About +0.6 comes from choosing the right members: the specific stocks that actually move together. Groups that ignore sector are no hedge at all (0.74, the same as market only). This is a property of correlation-based grouping, not of TDA specifically: the plain fine clustering of study 11 ties it.

**Settings.** Sharpe before costs, 2017–2026:

| Correlation window | Rebuilt every day | every 5 (current) | every 21 | every 63 |
|---|---:|---:|---:|---:|
| 252 days (current) | 2.27 | **2.21** | 2.18 | 1.93 |
| 189 days | 1.93 | 2.01 | 1.76 | 1.87 |
| 126 days | 2.32 | 2.11 | 1.84 | 1.42 |
| 63 days | 1.93 | 2.00 | 1.65 | 1.29 |

![Grouping checks](results/s19_grouping_checks/1_grouping_checks.png)

- **Rebuilding more often helps, with shrinking gains.** Averaged over the four windows, the Sharpe is 1.63 rebuilt every 63 days, 1.86 every 21, 2.08 every 5 and 2.12 every day, in the same order before and after 2024. Stale groups hedge worse. From every 5 days to every day the gain is small: +0.04 on average, +0.07 (−0.14 to 0.24) at 252 days, and daily wins in only 4 of the 8 window-and-period cells. Only 7% of grouped pairs split between consecutive 5-day rebuilds, so the groups barely change in a week.
- **Rebuilding rarely hurts most with short windows:** every 63 days costs −0.28 (−0.65 to 0.14) at 252 days and −0.92 (−1.47 to −0.26) at 63 days, where 56% of pairs have split by the next rebuild.
- **Shorter windows give noisier groups.** Their books correlate only 0.56–0.66 with the current one, so they are partly different bets, and none beats it with an interval that excludes zero.
- **Slightly better settings exist, but the current one is where to leave it.** Several versions beat it on paper: here 252 days rebuilt daily (2.27) and 126 days rebuilt daily (2.32); in study 16, clipping or ranking the signal (+0.11 each) and the hindsight best of 576 (2.45). Each gain is small, its interval includes zero, and which setting wins does not carry over between periods: across these 16 settings the before-2024 and 2024-on Sharpes have a rank correlation of −0.13, and the best before 2024 (126 days, rebuilt daily: 2.57) fell to 1.77 after. The current setting is 2.21 and 2.20 in the two periods. Daily rebuilding is the one change with a reason besides its score (it uses the newest data and does not add trading, since the book goes fully in and out every day), so it is a reasonable choice for a live version. It was not switched here because every earlier study uses every 5 days.
- A window longer than 252 days was not possible without changing the rule that a stock needs 272 days of history to be traded.

## 20. HDBSCAN's density step, with the smallest group kept at 2 (`s20_density_k`)

**Question.** The groups use `min_samples` (k) = 1. In scikit-learn k counts the stock itself, so the density step is switched off and the groups are plain single linkage (the H0 tree) with HDBSCAN's stability selection. From k = 3, each distance is first raised to at least both stocks' distance to their (k−1)-th nearest other stock. That stops stocks in sparse areas from chaining groups together. Study 16 only changed k together with the smallest group size, so the two effects were mixed. Here the smallest group stays at 2 and only k changes, with groups rebuilt every 5 days and every day. The strategy is study 19's (signal 3:40, trade 3:50, sell at the next open, before costs). The design was fixed before results were seen.

| k | Rebuilt every | Sharpe 2017–2026 | Before 2024 | 2024 on | Median groups | Stocks grouped | Against k = 1, same rebuild |
|---|---|---:|---:|---:|---:|---:|---:|
| **1 (current)** | 5 days | **2.21** | 2.21 | 2.20 | 43 | 70% | |
| 2 | 5 days | 2.21 | 2.21 | 2.20 | 43 | 70% | identical |
| 3 | 5 days | 2.06 | 2.21 | 1.72 | 19 | 55% | −0.14 (−0.73 to 0.37) |
| 5 | 5 days | 1.59 | 1.63 | 1.49 | 8 | 47% | **−0.62 (−1.29 to −0.03)** |
| 1 | 1 day | 2.27 | 2.33 | 2.14 | 43 | 70% | +0.07 against current (−0.14 to 0.24) |
| 3 | 1 day | 1.98 | 2.13 | 1.59 | 19 | 55% | −0.30 (−0.87 to 0.18) |
| 5 | 1 day | 1.56 | 1.70 | 1.18 | 8 | 47% | **−0.72 (−1.31 to −0.08)** |

**What it means.**

- **k = 2 is the same as k = 1, by mathematics, not by chance.** With k = 2 a stock's core distance is its distance to its nearest other stock, which can never exceed its distance to any particular stock, so the raised distance is always the original one. The density step only acts from k = 3.
- **The density step makes the book worse, and more so as k grows.** It merges small tight groups into fewer, looser ones (43 → 19 → 8 groups) and leaves more stocks without a peer (70% → 55% → 47% grouped). At k = 5 the loss is clear at both rebuild speeds. At k = 3 it is smaller, comes from 2024 on, and its interval includes zero. This explains study 16's drop for "smallest group 5" (1.71): most of it is k, since k = 5 alone gives 1.59 here.
- **The current choice, k = 1 (plain H0 single linkage), is right.** It is also the most purely topological reading of the tree.
- **Daily against 5-day rebuilds:** daily is ahead over 2017–2026 (+0.07) and before 2024 (2.33 against 2.21), but behind from 2024 on (2.14 against 2.20), and the interval includes zero. Either is fine. Daily uses the newest data and adds no trading, so it is the natural choice for a forward test. Every earlier study uses 5 days, so 5 days stays the reference here.

Results: [density_k.csv](results/s20_density_k/density_k.csv).

## 21. Stacking the small improvements, and an institutional fee model (`s21_combined_tuning`)

**Question.** Studies 16, 18, 19 and 20 each found small gains one at a time and kept the default. Do they add up when combined? The fixed settings are those shown clearly right before (average since the open, k = 1, smallest group 2, stocks with no peer left out). The grid has 48 versions: signal at 3:40 or 3:50 (trade at 3:50 either way) × groups rebuilt every 1 or 5 days × 252- or 126-day window × raw, clipped or ranked signal × 1/variance or 1/volatility weights. Sell at the next open. Before costs.

**Ranked signal.** Each day, sort the stocks by the signal and replace each value with its place in the order, scaled from −0.5 to +0.5. The order is kept, but how far apart the values are is discarded, so one stock with an extreme move cannot dominate the book.

| Before costs, 2017–2026 | Sharpe (95% interval) | Before 2024 / 2024 on | Return a year at 10x |
|---|---:|---:|---:|
| Current (3:40 signal, rebuilt every 5 days, 252 days, raw) | 2.20 (1.55 to 2.99) | 2.19 / 2.20 | 40% |
| Signal read and traded at 3:50, current settings | 3.09 | 3.32 / 2.59 | 59% |
| **Main: 3:50, rebuilt daily, 252 days, ranked, 1/variance** | **3.24 (2.58 to 3.95)** | **3.24 / 3.23** | **53%** |
| Best of 48: the same with a 126-day window | 3.38 (2.60 to 4.13) | 3.76 / 2.49 | 56% |
| Equal blend of all 24 versions that use 3:50 (nothing chosen) | 3.48 | | 60% |

- **The gains add up.** Main minus current is +1.04 Sharpe (0.58 to 1.44). Reading the signal at 3:50 contributes most of it. Every one of the 48 versions makes money in all 10 years.
- **The choice holds up when made fairly.** Choosing each year from 2019 on using only earlier years picks the 126-day version every time and scores 3.35, against 2.26 for the current version on the same days. The main version uses 252 days because it is the same in both periods.
- **It is not bid-ask bounce.** On the 491 days with 3:50 quotes, the main version earns 1.96 bps a day at the last trade and 1.93 at the midpoint (Sharpe 3.63 and 3.57).
- At 10x, the main version has 13% volatility a year and a worst drawdown of −12%. 2020 supplies 18% of its profit; its worst year is 2023 (+20%).

**Fees.** These assume $10M of capital at 10x ($100M gross), fills at the midpoint, a fee per share, and the SEC fee ($20.60 per million dollars sold, 2026 rate). The book favours low-volatility stocks, so the typical share it trades costs about $94, and 1 cent a share is about 1.07 bps per dollar traded. It trades $200M a day (about 2.1 million shares).

| Main version, return a year on capital | No fee | 0.1¢ | 0.2¢ | 0.3¢ | 0.5¢ | 1¢ |
|---|---:|---:|---:|---:|---:|---:|
| | 53% | 38% | 31% | 24% | 12% | −14% |

Break-even is 0.56¢ a share for the current version and 0.73–0.79¢ for the 3:50 versions. At 1¢ the fees ($5.8M a year) exceed the gross profit ($4.4M). At 10x, every 0.1 bp of cost per dollar traded costs about 5% of capital a year. Not charged here: financing the long and short sides overnight (my estimate is 3–5% of capital a year) and price impact (not measurable with this data; a typical position is about $0.75M, about 1.2% of the stock's trading in the last 10 minutes).

Results: [all_versions.csv](results/s21_combined_tuning/all_versions.csv), [midpoint_check.csv](results/s21_combined_tuning/midpoint_check.csv), [yearly_pct_10x_before_fees.csv](results/s21_combined_tuning/yearly_pct_10x_before_fees.csv).

## 22. Against the standard quant hedge: principal components (`s22_pca_hedge`)

**Question.** Studies 11 and 19 compared the TDA groups with sectors and the market. The hedge a quant firm would actually use is a factor model: neutral to SPY and to the top K principal components of past returns (the main common patterns of movement, as in Avellaneda and Lee, 2010). The early experiments used 3 components, but on a strategy with no edge (whole-day move, open to close), so this is the first fair test. The components come from the same input as the TDA distances: 252 days of SPY-removed, standardised returns, rebuilt on the strategy's schedule. Design fixed before results; K = 3, 5, 10, 15, 25, 40 (TDA uses about 43 groups). Before costs.

| Hedge (main version from study 21) | Sharpe (95% interval) | Before 2024 / 2024 on | Minus TDA (95% interval) |
|---|---:|---:|---:|
| Market only | 1.61 | 1.69 / 1.40 | −1.63 (−2.40 to −0.92) |
| Sectors | 2.37 | 2.46 / 2.16 | −0.87 (−1.54 to −0.26) |
| **TDA peer groups** | **3.24 (2.58 to 3.95)** | **3.24 / 3.23** | |
| PCA 15, TDA's stocks only | 3.57 | 4.09 / 2.51 | +0.34 (−0.30 to 0.94) |
| PCA 10, all stocks | 3.77 | 4.07 / 3.07 | +0.53 (−0.17 to 1.23) |
| PCA 25, all stocks | 3.94 (3.21 to 4.69) | 4.25 / 3.22 | +0.70 (0.07 to 1.34) |
| Sectors + PCA 10 | 3.92 | 4.23 / 3.22 | +0.68 (0.04 to 1.31) |
| TDA groups + PCA 5 | 3.56 | 3.55 / 3.59 | +0.32 (0.12 to 0.54) |
| Half the TDA book + half the PCA 25 book | 4.06 | 4.20 / 3.72 | |

The current version (3:40 signal, study 11) gives the same picture: TDA 2.20, PCA 15 on TDA's stocks 2.72, PCA 25 on all stocks 2.63, TDA + PCA 5 2.46 (+0.27, 0.10 to 0.45). Every PCA hedge with 10 or more components beats the TDA groups over 2017–2026 in both strategies. Full table: [hedges.csv](results/s22_pca_hedge/hedges.csv).

**What it means.**

- **A principal-component hedge with 10 or more components does at least as well as the TDA groups, and over the full period better** (+0.5 to +0.7 Sharpe trading all stocks). The 0.8 that TDA adds over sectors is real, but the standard factor hedge reaches the same level or higher.
- **The advantage is all before 2024.** From 2024 on the best PCA hedges tie TDA (PCA 25: −0.01, −0.97 to 0.93), and on TDA's own stocks PCA is behind (−0.72, −1.64 to 0.14). With one period for and one tied, a fair summary is "as good or better", not "clearly better".
- **The two hedges are partly different bets.** Their books correlate only about 0.55, which is why holding half of each reaches 4.06. Adding 5 components to the TDA groups is the steadiest gain: +0.32 with an interval that excludes zero, and 3.55 / 3.59 in the two periods.
- **For the TDA story:** the TDA groups are a good hedge and a useful complement to a factor model. They are not better than the factor model a firm would already have. This is the same pattern as everywhere else in the project: TDA finds real structure, and a standard method of the same kind matches it.
- Not checked: per-share fees for the PCA books (they trade more stocks, including those with no peer), and the choice of K, which was picked from six values.

## 23. Earnings announcements (`s23_earnings`)

**Data.** Data runs to November 27, 2026. It includes the SEC time stamp of every original 8-K filing with item 2.02 (the earnings press release) for the 200 stocks: 8,794 filings, a median of 4 a stock a year (`market_data/download_equity_earnings.py`). A stock "reports tonight" if its filing lands after 3:50 pm or before the next open. These dates are announced weeks ahead, so they are known at 3:50. ExxonMobil and BlackRock do not file this way and count as unknown. **Check:** on report nights the median SPY-removed overnight move is 2.2%, against 0.3% on other nights; 38% of report nights move more than 3%, against 1% of other nights.

**What reporters do to the book.**

- They are 1.6% of its dollars but 31% of its daily variance, and 48% of the loss on its 10 worst days.
- On average they still earn money, 4.3 bps per dollar against 1.7 for other stocks.
- Relative to their peers, their late move does not reliably reverse. The rank correlation of signal with the next move is +0.008 before 2024 and −0.025 from 2024 on. For other stocks it is −0.014 and −0.038.

| Book (before costs, to November 27) | Sharpe | Before 2024 / 2024 on | Change (95% interval) |
|---|---:|---:|---:|
| TDA book (study 21's main version) | 3.27 | 3.26 / 3.30 | |
| Leave out tonight's reporters | 3.87 | 3.77 / 4.11 | +0.59 (0.19 to 1.07) |
| Leave out reporters' whole peer group | 3.87 | 3.65 / 4.46 | +0.60 (0.19 to 1.09) |
| Bet with the late move for reporters | 2.62 | 2.50 / 2.88 | −0.65 (−1.32 to −0.10) |
| PCA-15 book | 3.86 | 4.24 / 3.02 | |
| PCA-15 book, reporters left out | 4.88 | 5.19 / 4.16 | +1.02 (0.58 to 1.55) |

The PCA book gains more because reporters are 34% of its daily variance. Half of that comes from reporters with no TDA peer, which only the PCA book trades (0.5% of its dollars, 17% of its variance).

**Can a report project onto its peers?** When a stock reports overnight, its SPY-removed opening jump is known at 9:30. A book that buys at 10:00 the peers of good-news reporters, and sells the peers of bad-news ones, holding until 3:50, earns nothing:

| Peers defined by | Sharpe on days traded |
|---|---:|
| TDA groups | −0.06 |
| Sectors | 0.15 |
| 5 most correlated stocks | 0.02 |

The peers have already moved overnight. The reporter's jump correlates 0.39 with the TDA peers' own opening jumps, more than with sector peers (0.14). So TDA groups capture who shares the news, but the market prices that in before 10:00.

**Days after a report.** Profit per dollar in stocks that reported 0, 1–5, 6–20 or more than 20 days earlier shows no pattern that holds in both periods.

## 24. Weekends and holidays (`s24_weekends`)

**Question.** A Friday hold lasts 66 hours instead of 18. Does the late move give back more over a weekend? The books are those of study 23, with reporters left out; before costs.

| TDA book | Nights | bps a day (95% interval) | Profit per unit of risk |
|---|---:|---:|---:|
| Weeknights | 1,929 | 1.59 (1.26 to 1.95) | 0.23 |
| Weekends | 446 | 2.22 (1.58 to 2.80) | 0.31 |
| Holiday gaps | 93 | 1.51 (−0.36 to 3.13) | 0.25 |

The PCA book shows no weekend difference: 2.07 bps a day on both.

**Share of the late move given back by the next open.** This is the slope of each stock's peer-relative move on its peer-relative signal:

- 6.2% on weeknights and 10.5% over weekends. The difference, +4.4 points, has a 95% interval of −5.3 to +14.7.
- The largest fifth of moves gives back the same share (5.8% and 10.6%). Big Friday moves bounce back in proportion to their size, not more than proportionally.
- The whole Friday move, from Thursday's close to 3:50, does not reverse over the weekend either (0.6%). As on weeknights, only the late part reverses.

So: possibly a little stronger over weekends, not reliably, and not worth a separate rule.

## 25. Sizing (`s25_sizing`)

**Question.** Can the book be larger on days that should pay more? Each day's size was multiplied by a factor known at 3:50, averaging 1 and capped at 2.5. The rules:

- **Volatility target:** smaller when the book's recent swings are large.
- **One input at a time:** size in proportion to mean ÷ variance, measured before 2024 in thirds of each input. The inputs are yesterday's VIX, how spread out the late moves are, weekend, number of reporters, the book's last 20 days, and SPY's own late move. Each rule is scored on 2024 on.
- **All inputs:** a forecast refit every January.

**Result.** No rule raises the Sharpe reliably.

| Blend, half TDA + half PCA (before study 27's weighting) | Sharpe | 2024 on (not fitted) | Worst day at 10x |
|---|---:|---:|---:|
| Constant size | 4.96 | 4.78 | −7.5% |
| Volatility target | 5.00 | 4.67 | −3.7% |
| Thirds of late-move spread | 5.12 | 4.77 | −4.4% |
| Best of the other single inputs | 4.95–5.00 | 4.60–4.80 | |
| All inputs, refit each year (2019 on) | 4.38 against 4.83 | | |

The inputs do predict profit: VIX correlates 0.23 with the next day's return and the spread of late moves 0.26. But they predict risk in the same proportion, so profit per unit of risk is flat. A volatility target halves the worst day at the same Sharpe, but earns less at the same average leverage (57% against 64% a year at 10x). It is a risk choice, not a gain.

## 26. The recommended book (`s26_recommended`)

The book and its headline numbers are at the top of this file. Its definition was updated after study 27 to include the nearest-peer weighting; the version without it scores 4.96. Before costs, to November 9.

| Return at 10x | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (to Nov 9) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fast (3:50) | 40% | 61% | 63% | 172% | 66% | 78% | 20% | 35% | 87% | 44% |
| Ten minutes to trade | 31% | 50% | 34% | 100% | 38% | 64% | 17% | 41% | 68% | 42% |

**Checks** (fast timing):

| Version | Sharpe |
|---|---:|
| TDA half alone | 4.10 |
| PCA half alone | 4.90 |
| Reporters kept | 4.17 |
| Volatility-targeted sizing | 5.17, worst day −3.9% instead of −7.2% |

**Why the ten-minute fill is the realistic one.** The average traded price from 3:40 to 3:50 is roughly what an order spread evenly over those ten minutes would get. The fill is a little better than waiting for the 3:50 price (3.85 against 3.65), because part of the reversal begins before 3:50.

Results: [report.json](results/s26_recommended/report.json), [daily_returns.csv](results/s26_recommended/daily_returns.csv).

## 27. Topological ideas revisited on the late-day book (`s27_tda_revisited`)

**Why.** Several topological ideas were only ever tested on the early strategy, which had no edge: the whole day's move, open to close. Others were never tested. The 13 tests below are run on the late-day books, with reporters left out; data to November 9; before costs.

**Pass rule, fixed before results.** With 13 tests, a 95% interval would let about one through by luck. So a gain counts only if:

1. its interval, widened for the number of tests (Bonferroni, 99.6%), is above zero; and
2. it is positive both before 2024 and from 2024 on.

Intervals use 60-day block bootstraps with 4,000 resamples. The sizing tests (T3) are judged on 2024 on, where they were not fitted.

| Test | Sharpe (reference) | Gain (95% interval) | Strict interval | Before 2024 / 2024 on | Passes |
|---|---:|---:|---:|---:|:---:|
| T1a Trade no-peer stocks, hedged in coarser TDA groups (smallest 5) | 3.44 (3.85) | −0.41 (−1.14 to 0.25) | −1.51 to 0.52 | −0.65 / +0.27 | no |
| T1b The same, smallest group 10 | 3.74 (3.85) | −0.11 (−0.60 to 0.31) | −0.83 to 0.51 | −0.25 / +0.22 | no |
| **T2a Weight by correlation with the nearest peer (the H0 merge height)** | **4.10 (3.85)** | **+0.25 (0.10 to 0.40)** | **0.04 to 0.47** | **+0.30 / +0.12** | **yes** |
| T2b Weight by average correlation inside the group | 3.98 (3.85) | +0.13 (−0.02 to 0.33) | −0.09 to 0.42 | +0.16 / +0.05 | no |
| T2c Weight by group stability over 21 days | 3.93 (3.85) | +0.07 (−0.28 to 0.42) | −0.37 to 0.55 | +0.14 / −0.10 | no |
| T2d Drop the loosest third by nearest-peer correlation | 3.23 (3.85) | −0.62 (−1.06 to 0.02) | −1.23 to 0.29 | −0.65 / −0.44 | no |
| T3a Size the Blend by H0 mean merge height | 4.72 (4.77) | −0.05 (−0.15 to 0.04) | −0.22 to 0.06 | +0.02 / −0.05 | no |
| T3b … by total H1 ring lifetime | 4.04 (4.77) | −0.73 (−1.19 to −0.20) | −1.42 to 0.00 | +0.15 / −0.73 | no |
| T3c … by number of TDA groups | 4.95 (4.77) | +0.18 (−0.01 to 0.45) | −0.07 to 0.59 | +0.12 / +0.18 | no |
| T3d … by share of stocks with no peer | 4.67 (4.77) | −0.10 (−0.45 to 0.23) | −0.61 to 0.35 | +0.28 / −0.10 | no |
| T3e … by 5-day change of the H1 diagram | 4.22 (4.77) | −0.55 (−1.14 to 0.06) | −1.37 to 0.32 | +0.27 / −0.55 | no |
| (plain reference) … by average correlation | 4.62 (4.77) | −0.15 (−0.42 to 0.15) | | +0.09 / −0.15 | |
| T4a Add a book against each TDA group's average late move | 2.67 (3.85) | −1.18 (−1.72 to −0.72) | −1.97 to −0.52 | −1.07 / −1.46 | no |
| T4b The same with sectors | 2.37 (3.85) | −1.48 (−2.12 to −0.95) | −2.38 to −0.71 | −1.32 / −1.89 | no |

T1's sector reference (no-peer stocks hedged in their sector) gives 3.49. T4's group-wide books earn 0.34 (TDA) and −0.25 (sectors) on their own: the part of the late move shared by a whole group does not reverse. T3's before-2024 gains are in-sample.

**What it means.**

- **One idea passes, and it is topological.** Give more weight to stocks whose nearest peer is closer, i.e. stocks that merge early in the H0 filtration. Positions run from 0.5 to 1.5 times the usual weight by that day's rank.
  - The gain is positive in all 10 years (+0.11 to +0.48).
  - It is not a volatility tilt: across stocks, nearest-peer correlation correlates −0.12 with volatility.
  - In the recommended blend it lifts the Sharpe from 4.96 to 5.13: +0.17, 95% interval 0.07 to 0.27, strict interval 0.03 to 0.32; +0.19 before 2024 and +0.10 from 2024 on.
  - On the 12 unseen days it earned slightly less (2.09 against 2.21 bps a day), well within one day's normal swing.
- **The reason is intuitive.** A stock with a very close peer is hedged almost perfectly, so the same bet carries less leftover risk.
- **Weighting works, cutting does not.** Dropping the loosest third loses diversification (T2d), the same lesson as study 15.
- **Market-shape measures still do not help sizing.** The ring measures (T3b, T3e) hurt from 2024 on.
- **The tree's coarser levels do not rescue the stocks with no peer** (T1). Skipping them stays right.

Results: [tests.csv](results/s27_tda_revisited/tests.csv).

## How this relates to published work

- **The effect is known.** Baltussen, Da and Soebhag, ["End-of-Day Reversal"](https://www3.nd.edu/~zda/EOD.pdf) (working paper, 2024–25), find that stocks' moves in the last 30 minutes reverse the next day across US stocks, which they attribute to price pressure at the close. Bogousslavsky and Muravyev, "Who trades at the close? Implications for price discovery and liquidity" (Journal of Financial Markets, vol. 66, 2023), find closing-auction price deviations reverse fully overnight. Study 10's finding that every piece of the late move reverses, auction included, agrees with both.
- **Reversal against peers is known.** Da, Liu and Schaumburg, ["A Closer Look at the Short-Term Return Reversal"](https://www.newyorkfed.org/research/staff_reports/sr513.html) (Management Science, 2014), show that reversal is stronger within industries, once industry moves are removed. Avellaneda and Lee, ["Statistical arbitrage in the US equities market"](https://www.math.nyu.edu/faculty/avellane/AvellanedaLeeStatArb20090616.pdf) (Quantitative Finance, 2010), trade residuals against sector funds or principal components.
- **Return-based peers beating industry codes is known.** Several recent papers find peer groups built from return correlations co-move more than standard industry codes (examples in this [2025 comparison](https://arxiv.org/html/2509.01590v1)), and an Oxford thesis trades mean reversion inside correlation clusters ([link](https://ora.ox.ac.uk/objects/uuid:173a88b2-f00c-4346-8868-aabbd97ec8d7/files/dt722h970m)).
- **What I did not find:** a published test that uses TDA (persistent-homology or HDBSCAN) peer groups as the hedge for an end-of-day or overnight reversal. The nearest are TDA pairs trading on Indian high-frequency data ([2023](https://ideas.repec.org/a/wsi/ijtafx/v26y2023i08ns021902492450002x.html)) and practitioner write-ups of clustering for pairs trading. So the combination here seems new, but the pieces are not, and study 11 shows a plain correlation clustering does as well.

---

## Caveats that apply to everything

- **The stock list was chosen with hindsight.** It is the 200 largest US stocks as of 2026, and sector labels are a 2026 snapshot. Anything that holds one kind of stock for a long time is flattered by this (measured in study 9). Short-term reversal signals are much less affected.
- **Returns are before costs except in study 12**, with trades assumed to fill at the official open or close (or, from study 10 on, at the last trade price 10 minutes before the close). The "next open" is the daily open in the data; I have not confirmed it is always the opening auction price.
- **Close-to-close results use the close as both signal and trade price.** That includes the headline numbers of studies 3, 4 and 9.
- **No date before November 10, 2026 is unseen.** The old experiments looked at 2024 onward, and studies 8 and 9 scored several learners on 2019 onward. Only new data is a clean test.

## Errors found and fixed in this pass

- Study 8: the 5-day move feature was blank because of how missing early data was handled. Fixed and re-run; the gain from the barcode moved from +0.0005 / +0.0012 to +0.0011 / +0.0015, and the conclusion is unchanged. The library function now refuses tables with missing values so this cannot recur silently.
- Finding 1 said real links are closer than scrambled data "ever" produces. The test compares against the closest 1% of scrambled links, and the wording now says so.
- Section 3 said only one signal was positive in all 10 years. The daytime part of the move is too; it is now listed.
- Intraday loader (study 10): the first version filled missing late-day bars with the 3:30 pm price, which made a stale price look like a late move; such stock-days are now missing (0.2%). The second version decided which stocks to trade using whether they traded after 3:50 pm, which is not known at 3:50; it now checks only data up to 3:50. Together these moved study 10's main Sharpe from 2.28 to 2.21.
- Intraday downloader: one dropped connection stopped the download, and a stale manifest from a test run made the folder look complete. Both fixed; the download is complete and checked.
- Studies 1–7 were re-read line by line for use of future data and for arithmetic errors; none was found. Every number in sections 1–7 was re-checked against the saved tables, and studies 3 and 4 were re-run and reproduce their saved output exactly.

## Where this leaves the strategy goal

| | Before costs | After costs | Status |
|---|---:|---:|---|
| Bet against the whole day's move, TDA peers (study 4) | Sharpe 0.8 | Negative | Not profitable |
| Late move, closing auction in and opening auction out (study 12, version B) | 1.4 | 1.0 after measured fees | Small |
| **Recommended book: late move at 3:50, half TDA + half PCA hedge, reporters out (study 26)** | **5.0, 64% a year at 10x** | **40% a year at 0.2¢ a share and midpoint fills; break-even 0.84¢** | **Profitable only with very cheap execution** |

Next steps:

1. **Forward test with paper orders** at 3:50 and in the opening auction, to measure real fill prices against the midpoint. This is the deciding test.
2. **A stock list without hindsight,** widened to mid-size stocks.
3. **Financing and price impact** at $100M gross. Neither can be measured with this data.

On the TDA side, the peer groups are worth keeping as one of two hedges. Still open: the few rings that beat the market-plus-sectors noise level, and a Mapper picture of the universe.
