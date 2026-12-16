# Equity results, December 14, 2026

**December 14: final numbers (study 61).** For the wrap-up report and slides, every trading number was recomputed on one window: entries from February 2017 to December 3, 2026, the last night before overnight exchange trading began on December 6. The window includes the late-volume weight and the day-arm fix. **Quote from [NUMBERS.md](results/s61_final_numbers/NUMBERS.md), not from the tables below**, which stop on November 9 (fast 4.94 → 4.92, worked 4.74 → 4.73, night + day 5.31 → 5.29). Nothing changes in kind.

**December 15: night + day after costs (study 62).** After the effective spread, night + day falls to 1.52, below the night alone (2.50 fast, 2.18 worked): the day arm does not cover its spreads.

**December 13: Astra's audit and the follow-up (studies 58–60).** The headline numbers below reproduce exactly (study 59). With last year's earnings dates instead of filing times, the worked book scores 4.15 instead of 4.74, but almost all of that gap comes from reports that moved a few days from last year's date, which an earnings calendar would show (study 60). Fitted per-stock peers track a stock better than TDA groups do (study 58). As the book's hedge they do no better and no worse on the 200, and better on the other 303 (study 60), so TDA groups are a good hedge, not the best one. A no-trade interval for weak signals is the one trading change left open; it stays a candidate for the forward test. The recommended book is unchanged.

Sixty-one studies on 200 large US stocks (studies 42, 58 and 59 are independent reviews by Astra; studies 55–57 check, on the other 303 S&P 500 stocks, whether effects found on the 200 are general, and study 57 also describes all 503 together; the trading book stays the 200), January 2016 – November 9, 2026. Studies 23–33 use data extended to November 27, studies 34–35 data to December 2, and studies 36–60 data to December 4, the last regular session before overnight exchange trading began on December 6. The 17 later sessions have been inspected repeatedly. Study 58 reports them separately. Settings were chosen on dates before 2024; "2024 on" is the check period. Returns are before trading costs except for modeled cost scenarios in studies 12, 35, 41, 42, 52 and 58. On December 11 the recommended book gained a late-volume weight (studies 48–52); the numbers below include it unless marked study 41. Read the [caveats](#caveats-that-apply-to-everything) before quoting any number.

Words used below:

- **H0 / groups**: raise a distance threshold from zero and link any two stocks closer than it. H0 tracks the separate groups and the distance at which each one merges into another.
- **H1 / rings**: a ring is a chain of stocks, each linked to the next, with no links across the middle. Its lifetime is how long it lasts as the threshold rises.
- **TDA groups**: the H0 tree (single linkage: two clusters are as close as their closest pair of stocks) with HDBSCAN's persistence selection, which keeps each branch at its own height (whichever lasts longest before merging) and leaves late joiners with no group. Settings: `min_cluster_size` 2, `min_samples` 1 (density step off). Cutting the same tree at one height instead chains most stocks into one giant group (study 2).
- **Plain clustering / plain groups**: average linkage (two clusters are as close as the average of all their pairs) cut once into 100 groups; groups of one become "no peer". It differs from TDA groups in both the merge rule and the cut rule.
- **Peer correlation**: correlation between a stock's move and the average move of its peers over the next 20 days, with SPY's move removed. Higher means better peers.
- **Official open**: the price of the listing exchange's opening auction, where the book sells. The daily bars' "open" is the first trade of the day, often a small trade on another exchange at a slightly different price (study 36).
- **Sharpe**: yearly return divided by yearly volatility.
- **Basis point (bp)**: 0.01%.
- **Cash neutral**: dollars held long equal dollars held short, so the book needs no net investment.
- **Gross**: dollars long plus dollars short. Every book here is scaled to a gross of 1.

## Main finding: the late-day reversal, hedged against peers

**The effect.** Late in the day, compare each stock's price with its average traded price since the open. A stock that has run up late, relative to the stocks it moves with, tends to give some of it back, and one that has fallen late tends to recover. The book bets against that move and sells everything in the next opening auction. Since 2023 almost all of the give-back happens between 3:50 and about 4:30 pm; the night adds little, and the book loses about 1 bp a day back between the evening and the opening auction (study 36). The give-back is about twice as large per dollar when an unusual share of the stock's day volume traded in the last hour (study 48).

**The recommended book** (studies 21–27 and 48–52; code: `tdaeq.late_day.recommended`; `recommended(ctx, late_volume=False)` gives the book before December 11). Every trading day:

1. **Signal.** For each stock, log(last trade ÷ average traded price since the open). Then **rank** it among the day's stocks, scaled from −0.5 to +0.5, so the book bets on the order of the moves and not their size (study 21).
2. **Leave out tonight's earnings reporters:** stocks whose earnings come out after the signal or before the next open, from SEC filing times (study 23). Also leave out stocks with a split or spin-off that night (study 37).
3. **TDA half.** Bet against the signal, with equal dollars long and short inside every TDA peer group (H0 single linkage, groups rebuilt daily from 252 days of SPY-removed returns) and no SPY exposure. Weights are 1/variance, multiplied by 0.5–1.5 by how close each stock's nearest peer is, i.e. its H0 merge height (study 27). Only stocks with a peer are traded.
4. **PCA half.** The same bet, neutral to SPY and to the top 15 principal components of the same returns, with 1/variance weights. Every eligible stock is traded.
5. **Late-volume weight** (studies 48–52). In both halves each stock's weight is also multiplied by 0.5–1.5 by the day's rank of its *late concentration*: the share of its open-to-3:50 volume traded from 3:00 to 3:50, compared with its own median share over the previous 20 days (as a log ratio: log of today's share minus log of the median). A stock whose trading was crowded into the last hour gets more of the bet. The price-move rank still decides long or short; this only decides how much. It uses traded volume only (the data has no order-book depth), and the 3:40 versions use volume up to 3:40.
6. **Combine.** Add the two halves 50/50 and rescale to $1 gross. The halves' daily returns correlate 0.56.
7. **Trade.** Enter late in the day (two timings below) and exit in the next opening auction. Constant size.

| Before costs, 2017 – November 9, 2026, sold at the official open (study 52) | Sharpe (95% interval) | Before 2024 / 2024 on | Return a year at 10x | Break-even fee | Without the late-volume weight (study 41) |
|---|---:|---:|---:|---:|---:|
| Original: signal 3:40, TDA groups only, rebuilt every 5 days (studies 10–11; daily open, before the data fixes) | 2.21 (1.55 to 3.00) | 2.21 / 2.20 | 40% | | |
| **Recommended, fast:** signal 3:50, filled at once at the 3:50 price | **4.94 (4.12 to 5.86)** | **5.38 / 3.90** | **63%** | **0.81¢** | 4.77, 58% |
| **Recommended, worked:** signal 3:50, orders worked from 3:50 to 4:00 (filled at that window's average traded price, before the closing auction) | **4.74 (3.89 to 5.64)** | **5.21 / 3.64** | **56%** | **0.74¢** | 4.57, 52% |
| Signal 3:40, orders worked from 3:40 to 3:50 (the earlier "ten minutes to trade" version) | 3.82 (3.11 to 4.66) | 3.91 / 3.61 | 47% | 0.62¢ | 3.64, 43% |
| Signal 3:40, filled at the 3:50 price | 3.56 (2.83 to 4.33) | 3.89 / 2.75 | 41% | 0.55¢ | 3.42, 38% |

**What changed on December 11: the late-volume weight, +0.17 fast and +0.18 worked.** Prompted by Liu and Stentoft (December 2026), who find that intraday profits come from absorbing order flow rather than from informed trading. At the same move size, the book earns 2.45 bps a night per dollar on stocks in the day's top third of late concentration against 1.11 in the bottom third (study 48, a test fixed in advance; whole-day volume, in contrast, makes no difference). Weighting the book by it was tried after seeing that result, so its gain on the 200 is not a clean test, and the 17 unseen days are too few to confirm it. A separate research check on the other 303 S&P 500 stocks found the same effect ([below](#the-other-303-stocks-a-research-check-not-the-trading-book)). What it does (studies 49–51):

- **Same capital and common hedges.** The blend is $1 gross, cash and SPY neutral. The TDA half balances each group and the PCA half cancels the 15 components. The blend retains exposure to both sets of risks. [Study 58 exposure checks](results/s58_astra_audit/exposures.csv)
- **It moves about 11% of the dollars each day** toward stocks whose last hour was crowded. Those positions earn more; returns rise 0.125 bps a day (0.075 to 0.174) and day-to-day risk 3%.
- **Half the gain, the steadiest half, arrives before the 4:00 close,** where closing flow is absorbed.
- **It is close to a separate source of return.** It is unrelated to the price-move rank (rank correlation −0.01) and to the nearest-peer weight (0.00). The change it makes, taken alone, has a Sharpe of 1.5 and correlates 0.04 with the book.
- **It is higher in all 10 years** at both timings, before and from 2024.
- **It does not change what TDA adds** (see below).

**Study 41's numbers were lower than the figures quoted until December 8** (5.13 fast, 3.85 ten-minute). Two corrections to the data, each found by checking the data rather than by looking for a better result:

- **Selling at the official open instead of the daily bar's open: −0.62 (−0.83 to −0.43).** The daily open matched the auction price on only 54–73% of stock-days, and it was better for the book: by 0.1–0.2 bps a day through 2023, and by 0.35–0.4 bps a day from 2024 (studies 36–37).
- **Never holding through a split or spin-off night: +0.30.** The vendor adjusts some spin-offs wrongly. One fake −71% night (RTX, April 2, 2020) had cost the book 72 bps (study 37).

**The worked version is the realistic one** (suggested by Astra's review, study 42). Filling the 3:50 signal over the following ten minutes costs only 0.2 Sharpe (4.94 → 4.74). Reading the signal ten minutes earlier, at 3:40, costs 1.11 (0.73 to 1.45), because much of the information arrives between 3:40 and 3:50.

**Adding the day arm** (studies 32–35, brought up to date in study 45; before costs). The day arm bets against each stock's move from yesterday's close to 10:00, relative to its peers. It enters over 10:00–10:30 and exits at 3:50, before the night book enters. It does not use the open price, so the data fixes do not change it. Its daily returns correlate only 0.10 with the night book's.

| Before costs, 2017 – November 9, 2026 (study 45; night books with the late-volume weight, study 52) | Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | Unseen 17 days, bps a day | Without the weight (study 45) |
|---|---:|---:|---:|---:|---:|
| Day arm, TDA + PCA | 3.06 (2.38 to 3.79) | 3.25 / 2.55 | 1.78 | 3.58 | |
| Night fast + day arm (the day arm scaled to the night's risk) | **5.31 (4.58 to 6.30)** | 5.64 / 4.48 | 3.20 | 3.70 | 5.14 |
| Night worked + day arm | 5.19 (4.42 to 6.18) | 5.57 / 4.24 | 2.97 | 3.61 | 5.01 |

At 10x the fast night + day book makes 121% a year before costs, and the worked one 109%. The day arm cannot use the late-volume weight: it decides at 10:00, before any late volume exists, and a morning version (unusual 9:30–10:00 volume) makes it worse, 3.06 → 2.88 (study 49).

The day arm is where TDA helps most: in the combined book, TDA + PCA beats PCA alone by **+0.62 (0.31 to 0.96)**, and by +0.61 (0.31 to 0.96) with the weighted night book (study 49). Before costs the combined book beats the night book alone by +0.37 (−0.20 to 1.17), which is not certain (study 45). It also trades about 1.4 times as much, and its morning entry meets wider spreads. Study 35 estimated that after the effective spread the day arm loses money (−1.3), while at the midpoint it keeps most of its edge (2.7). Those cost figures are estimates from sampled quotes, not from real fills.

At 10x, the fast version has 10% volatility a year, a worst day of −4.0% (March 11, 2020) and a largest fall from a peak of −8.6%. The worked version's worst day is −4.3% (March 11, 2020) and its largest fall −8.8%. All versions are positive in every year: from +22% (2023) to +184% (2020) for the fast version, and from +10% (2023) to +165% for the worked one. 2020 gives about a fifth of the profit (22%).

On the **17 trading days from November 10 to December 3**, which chose nothing, the fast version made 1.22 bps a day against its 2017 – November 9 average of 1.95 (9 of 17 days positive), and the worked version 1.26 against 1.78 (10 of 17). One day, November 20, gave 18.9 of the fast version's 20.8 bps over the 17 days. Without the weight the same days gave 1.05 and 0.93 bps a day, with the same dependence on November 20 (study 42). A 17-day average is uncertain by about 1.5 bps, so this shows only that nothing has clearly broken.

**Knowing earnings dates in advance.** Leaving out tonight's reporters is the largest single gain (+0.64 in the ladder below). It uses SEC filing times, which exist only after the event. Large companies announce their dates weeks ahead, so a desk with an earnings calendar would know almost all of them, but this data cannot show what was known at the time. With calendars a researcher could have built from last year's dates (study 52; study 41 shows the same pattern without the weight):

| Earnings calendar | Reporters caught | Stock-nights left out | Fast | Worked | Worked, after the effective spread |
|---|---:|---:|---:|---:|---:|
| SEC filing times (known only afterwards; the headline) | 100% | 1.6% | 4.94 | 4.74 | 2.20 |
| Last year's night ±1 trading day | 63% | 4.8% | 4.42 | 4.15 | 1.93 |
| Last year's night ±5 trading days | 92% | 17% | 4.40 | 4.11 | 1.90 |
| None: reporters kept | 0% | 0% | 3.76 | 3.54 | 1.58 |

So about half of the earnings gain needs nothing but last year's dates; the other half needs a real calendar. Study 60 shows what that half is: 89% of the reports last year's dates miss came within 14 days of last year's date (a median of 6 days off), and skipping just those brings the worked night from 4.15 back to 4.62. Large companies announce their dates weeks ahead, so the realistic figure is near 4.6–4.7.

**How the gains add up** (fast timing, study 52):

| Step | Sharpe |
|---|---:|
| Tuned TDA book (3:50, daily rebuild, ranked) | 3.18 |
| Earnings reporters left out | 3.82 |
| Blended 50/50 with the PCA book | 4.64 |
| Nearest-peer weighting in the TDA half | 4.77 |
| Late-volume weight in both halves (study 48) | 4.94 |

**What TDA contributes** (official open, study 37 unless stated).

- **Against sectors and the market, a lot.** On the same stocks, TDA groups beat sector groups by +1.66 Sharpe and the market alone by +2.86. It is the choice of members that matters: random groups of the same shape never match it (study 19).
- **Against the standard factor hedge alone, a tie.** The PCA half alone scores 4.38 and the TDA half alone 4.03 (−0.35, −1.05 to 0.31). Before the data fixes PCA was certainly better (−0.81).
- **In the blend, a gain before costs, but a borderline one.** Half TDA + half PCA beats PCA alone by +0.39 (0.05 to 0.72) at the fast timing, and by +0.28 (−0.04 to 0.63) at the ten-minute timing (study 36). The fast result is certain on its own, but study 36 tested three timings at once, and after correcting for that its interval is −0.04 to 0.79. Weighting by each stock's H0 merge height adds +0.13 (0.05 to 0.23); it is the one revisited topological idea that passed study 27's multiple-test check.
- **Better than plain clustering, but not certainly:** +0.26 (−0.04 to 0.53) in the blend, +0.38 (−0.12 to 0.89) alone. Plain groups at a 20% share also add to PCA (+0.17, 0.05 to 0.30), so part of the blend gain comes from return-based peer groups in general (studies 28, 37).
- **Persistence selection is what makes the H0 tree work:** +1.95 (1.16 to 2.76) over one cut of the same tree, while single and average linkage tie (studies 30, 37).
- **The share matters little.** From 20% to 50% TDA the Sharpe is flat at both timings (study 31, before the data fixes).
- **In the day + night book, TDA's gain is the largest and most certain in the trading work:** TDA + PCA beats PCA alone by +0.62 (0.31 to 0.96) before costs. In the day arm alone it is +0.46 (0.16 to 0.79), and TDA groups alone beat PCA alone there (studies 33–34, 45).
- **After costs, the blend's gain is small and uncertain.** At the worked timing, TDA + PCA beats PCA alone by +0.22 before costs (−0.12 to 0.55) and +0.06 after the effective spread (−0.26 to 0.35) (study 41). The two earn about the same per day (1.82 against 1.83 bps at the fast timing); the blend's advantage is lower day-to-day risk (6.1 against 6.6 bps). Once costs take most of the mean, that advantage is worth less Sharpe (study 42).
- **Peer quality, scored on the same stocks, slightly favours TDA.** Study 2 compared TDA with plain clustering on different stock sets, an error found by Astra (study 42). On identical stocks, TDA peers track a stock's next 20 days slightly better than average linkage cut into 100 groups: +0.006 before 2024 and +0.016 from 2024, both certain. They also beat 4-digit industry codes by far (0.64 against 0.55 from 2024). Against average linkage cut into 120 groups the gap is about zero before 2024 (−0.001) and +0.008 from 2024, but then only about half of the stocks are grouped by both methods. Against average linkage cut each day to group as many stocks as TDA, the gap is +0.008 before 2024 and +0.019 from 2024 (study 57), and the same test holds on the other 303 S&P 500 stocks ([a research check](#the-other-303-stocks-a-research-check-not-the-trading-book)). But a plain per-stock method tracks better than any grouping: a fitted mix of each stock's 10 nearest stocks cuts squared tracking error by about 20% against TDA peers (studies 58–59). TDA's peer advantage is over other ways of dividing stocks into groups, not over peers chosen stock by stock.
- **As the hedge in the book, TDA groups and fitted per-stock peers are interchangeable** (study 60, a test fixed in advance). Replacing the TDA half with a half hedged against each stock's fitted peers changes the blend by −0.06 (−0.37 to 0.25, two-test interval), or +0.02 on exactly the TDA half's stocks. Alone, the per-stock half is better (+0.54, 0.05 to 1.08), mostly because it can trade every stock. On the other 303 the per-stock half is better, certainly so on the same stocks (+0.38, 0.11 to 0.72; a research check). Given the same stocks, average linkage is close to TDA too (+0.13, −0.06 to 0.28; study 59). What the book needs is a peer-neutral first half next to PCA; TDA provides a good one, not the only one or the best.
- **The late-volume weight changes none of this.** With it, TDA + PCA beats PCA alone by +0.35 (0.02 to 0.67) at the fast timing (study 49), +0.19 (−0.14 to 0.52) at the worked timing before costs and +0.02 after the effective spread (study 52). The weight does not work through the groups: what matters is a stock's own crowded last hour against its peers, and that is the same whether the peers are TDA groups, sectors or the 5 closest stocks (study 50). Of the topological pieces only yearly H1 ring stocks hint at an interaction: the volume effect is about 3.5 times as large on them, but this is not certain after correcting for 6 tests, and a stronger weight on ring stocks adds nothing to the book (study 51). Checked further in study 53: plain measures of sitting between groups do not explain it, and it grows with the ring's persistence (strong rings +7.4, weak +0.5; strong minus weak +6.9, 0.7 to 13.1). That makes it the first H1 result here that a plain measure does not reproduce. A fair shuffle test gives p = 0.014 (not certain after the 6-test correction). It acts overnight and sits on 5.5% of the dollars, so it adds at most +0.02 to any book. It did not hold on the other 303 S&P 500 stocks: there it reverses ([research check](#the-other-303-stocks-a-research-check-not-the-trading-book)).
- **How rings are born and close (study 54).** Each ring is born when one pair of stocks closes a loop (its birth link) and filled in when one pair across the loop arrives (its closing link). On the 200, 48.7% of selected birth links join two assigned TDA groups. The rest have at least one ungrouped endpoint. Closing links cross sectors more often than birth links. Rings fade about as often because the pair across comes together (43%) as because a link of the loop weakens (57%), with no tie to the market's correlation. The pair across does not come together faster than ordinary pairs with the same plain statistics (−0.007, −0.023 to 0.012). Unexpectedly, stocks at the ends of a closing link reverse more: +2.95 bps per dollar at night and +6.82 over one day (both certain after a 4-test correction, against a prediction of less), and the most similar ordinary pairs show nothing. They hold 2.7% of the dollars, so weighting them up adds about +0.03. It did not hold on the other 303 S&P 500 stocks ([research check](#the-other-303-stocks-a-research-check-not-the-trading-book)).
- **On other stocks.** A separate research check on the other 303 S&P 500 stocks is [below](#the-other-303-stocks-a-research-check-not-the-trading-book). The numbers in this list are the 200's.

**How certain is TDA's contribution?** Fast timing, 2017 – November 9, official open, with the spin-off fix (study 37). 95% intervals from 60-day block bootstraps (20- and 120-day blocks gave the same answers in study 33). Every row moved by at most 0.21 between the daily and the official open: the exit price lowers all books alike.

| Question | Gain (95% interval) | Certain? |
|---|---:|:---:|
| Peer groups vs. the market alone, same stocks | +2.86 (2.13 to 3.62) | yes |
| TDA groups vs. sectors, same stocks | +1.66 (1.04 to 2.23) | yes |
| TDA groups vs. plain clustering, alone / in the 50/50 blend | +0.38 (−0.12 to 0.89) / +0.26 (−0.04 to 0.53) | no |
| Persistence selection vs. one cut, both on the H0 tree | +1.95 (1.16 to 2.76) | yes |
| Single vs. average linkage, both with persistence selection | +0.04 (−0.45 to 0.51) | no |
| TDA groups vs. PCA 15, alone | −0.35 (−1.05 to 0.31) | no: a tie |
| Adding a 20% TDA share to PCA / 50% share | +0.26 (0.14 to 0.39) / +0.39 (0.05 to 0.72) | yes / on its own only (−0.04 to 0.79 after study 36's 3-timing correction) |
| …the same with plain groups, 20% share | +0.17 (0.05 to 0.30) | yes |
| Nearest-peer (H0 merge height) weighting, in the blend | +0.13 (0.05 to 0.23) | yes |
| Day + night book (ten-minute), TDA + PCA vs. PCA only | +0.49 (0.21 to 0.91) | yes |
| Day arm alone, TDA + PCA vs. PCA only | +0.46 (0.16 to 0.79) | yes |
| Stocks on H1 rings left to the PCA half (study 38) | −0.09 (−0.24 to 0.06) | no |
| TDA groups from overnight moves / late moves / returns after 15 components, instead of daily returns (study 39) | −0.66 / −0.42 / −1.03 | all worse, certain after a 3-test correction |
| After the effective spread, worked timing: TDA + PCA vs. PCA only (study 41) | +0.06 (−0.26 to 0.35) | no |
| Peer quality on identical stocks: TDA vs. average linkage, 100 groups (future peer correlation; study 42) | +0.006 / +0.016 (before 2024 / 2024 on) | yes, but small |
| The H1 ring flag in a forecast of hedge error, beyond plain measures (study 43) | 0.02% less error (−0.03% to 0.08%) | no |
| A group's H0 bar in a forecast of next-month peer correlation, beyond tightness and size (study 44) | 0.05% less error (−0.13% to 0.23%) | no |
| Day + night book (fast night, final data), TDA + PCA vs. PCA only (study 45) | +0.62 (0.31 to 0.96) | yes |
| Do more rings mean weaker nights? Rank correlation of the day's ring count with the night's return (study 45) | +0.06 (0.01 to 0.11) | no: the opposite sign, and flat from 2024 |
| Rings from the last 10 days of intraday returns: night return per dollar, ring stocks minus others (study 46) | +0.34 bps (−1.75 to 2.34) | no |
| Late moves weighted by how far they stand out among their 5 closest peers (0-dimensional persistence), minus the book (study 47) | −0.10 (−0.23 to 0.02) | no |
| Night return per dollar, "peaks" (late move bigger than all 5 closest peers') minus other stocks with a move of the same size (study 47) | +1.40 bps (0.29 to 2.67) | yes, but checked after the fact, and a plain neighbour test finds the same stocks |
| With the late-volume weight: TDA + PCA vs. PCA only, fast / worked / worked after the effective spread (studies 49, 52) | +0.35 (0.02 to 0.67) / +0.19 (−0.14 to 0.52) / +0.02 (−0.29 to 0.32) | fast only |
| The volume effect (top minus bottom of late concentration, bps per dollar) on yearly H1 ring stocks minus other stocks (study 51) | +3.92 (0.78 to 7.21); 6-test interval −0.01 to 8.74 | no, just; positive in 8 of 10 years; a shuffle test keeping ring persistence gives p = 0.014 (study 53) |
| …the same on the more persistent half of rings minus the less persistent half (H1 lifetime ÷ significance ceiling; study 53) | +6.92 (0.68 to 13.13) | yes, predicted before running, but within an after-the-fact study |
| …the ring interaction with plain between-groups measures in the model (study 53) | +4.26 (0.67 to 7.98) | yes: the plain measures do not explain it |
| …the same for intraday H1 rings / H0 nearest-peer closeness / having a TDA group / late-move peaks (study 51) | −2.40 / −1.15 / +0.59 / +0.78 | no |
| 0-dimensional persistence of late concentration on the peer map as the weight, minus the plain weight (study 51) | −0.15 (−0.29 to −0.01) | no after a 6-test correction; if anything worse |
| Does the pair across a ring (its closing link) come together over the next 63 days more than its 20 closest look-alike pairs? (study 54, primary) | −0.007 (−0.023 to 0.012) in correlation | no |
| Night / 1-day return per dollar, stocks at the ends of a closing link minus other held stocks (study 54) | +2.95 bps (1.01 to 5.04) / +6.82 (2.91 to 11.32); 4-test intervals 0.49 to 5.80 / 1.75 to 12.66 | yes, but the opposite sign to the prediction; 5 and 21 days too wide to tell |
| …minus the ends of the most similar ordinary pair, night / 1 day (study 54, after the fact) | +4.26 (1.54 to 6.96) / +8.98 (2.82 to 16.03) | yes: the plain pair competitor does not reproduce it |
| Closing-link stocks weighted 1.5 times in the book (study 54, in sample) | +0.03 (0.004 to 0.06) | barely, and worth little |
| Ring "closing pressure" as a forecast of next month's average correlation (study 54) | +0.04 sd (−0.07 to 0.15) | no |

**Costs decide whether it pays.** At $100M gross the book trades about 2.1 million shares a day, at a typical price of $94. Return a year at 10x after a per-share fee and the SEC fee (study 52):

| Fee per share | None | 0.1¢ | 0.2¢ | 0.3¢ | 0.5¢ | 1¢ |
|---|---:|---:|---:|---:|---:|---:|
| Fast (3:50) | 63% | 46% | 39% | 31% | 18% | −10% |
| Worked (3:50 signal, 3:50 to 4:00) | 56% | 40% | 33% | 26% | 13% | −14% |
| 3:40 signal, worked to 3:50 | 47% | 32% | 25% | 18% | 6% | −19% |

These assume fills at the midpoint (fast) or at the window's average price (ten minutes). Overnight financing is not charged (my estimate: 3–5% of capital a year).

**With measured spreads** (study 35's method on the final data, study 52; study 41 without the weight in brackets). In this table "% a year at 10x" is simple, 252 times the mean daily return; the timing and fee tables above compound daily returns, which gives larger numbers at high returns (the fast book before any fee: 49% simple against 63% compounded). Net Sharpe after the spread and the SEC fee, 2017 – November 9; price impact and financing not charged:

| Way of trading | Fast (3:50) | Worked (3:50–4:00) | 3:40 signal (3:40–3:50) |
|---|---:|---:|---:|
| At the midpoint (SEC fee only) | 4.42 [4.23] | 4.20 [4.00] | 3.31 [3.11] |
| Paying what typical trades paid (effective spread) | 2.52 (1.64 to 3.38), 25% a year at 10x [2.27] | **2.20 (1.32 to 3.02), 21% a year at 10x** [1.95] | 1.51 (0.73 to 2.22) [1.27] |
| Crossing the full quoted spread | 0.51 (−0.52 to 1.43) [0.19] | 0.08 [−0.23] | −0.52 [−0.82] |
| Closing auction in, opening auction out (no spread; signal at 3:50 / 3:40) | 1.63 (0.71 to 2.53), 15% a year at 10x [1.51] | | 0.89 (0.08 to 1.70) [0.79] |

**The auction version has faded:** net 2.05 before 2024 but 0.64 from 2024 on. Before costs, its close-to-open gain is close to zero from 2023 (0.09 bps a day, study 36). The fast and ten-minute books still earn from 2024 on, because most of their gain now comes between 3:50 and the close.

**Capacity.** At $100M gross the book holds about 190 stocks. The median position is $0.37M, about 0.8% of that stock's trading from 3:50 to 4:00 (95th percentile 5.6%; study 26). The exit is the tighter limit. The median exit order is 6.9% of that stock's opening auction and the 95th percentile 66%, and orders above 10% of their auction carry 65% of the dollars (study 42). Both scale in proportion to size: at $10M gross the median is 0.7% and the 95th percentile 6.6%. These were measured without the late-volume weight; with it the book's share of its stocks' 3:00–3:50 dollar volume is the same, 2.5% at $100M (study 49).

**What did not help:**

- betting with the late move for reporters, and trading peers on a reporter's opening jump (study 23);
- sizing up on "good" days (study 25);
- market-shape measures, coarser groups, and the group-wide late move (study 27);
- holding past the open (study 17);
- leaving the book before the opening auction: at night, half the quoted spread is 20–45 bps (study 36);
- leaving stocks on H1 rings to the PCA half (study 38);
- TDA groups built from overnight moves, late moves, or returns with 15 components removed (study 39);
- H1 ring membership as a forecast of which stocks' peers will hedge badly (study 43);
- whole-day volume as a weight, a morning-volume weight for the day arm, a persistence version of the late-volume weight, and a stronger late-volume weight on H1 ring stocks (studies 48, 49, 51).

Weekends give back somewhat more of the late move than weeknights, but not reliably (study 24). On the 39 quarterly index-expiry days the book earns three times as much (+3.4 bps a day, certain), but doubling its size on those days and on month-ends adds only +0.11 Sharpe, not certain (study 40).

**Still not tested:** real fills (a forward test with paper orders), price impact, and a stock list chosen without hindsight.

## The other 303 stocks: a research check, not the trading book

**What this is, and what it is not.** The trading book is the 200 stocks. Every Sharpe ratio, cost and capacity figure in the main finding above is the 200's. Studies 55–57 and 60 ran the same rules separately on the other 303 stocks of the S&P 500 (ranked 201–503 in the same fund holdings). The two sets were never combined into one larger book. Study 57 also grouped all 503 together, but only to describe them; no book was built on that. These stocks are smaller, cost more to trade, and nothing about trading them was measured, so they are not a candidate book. They are a research sample: a second, independent set of stocks on which to ask whether an effect found on the 200 is general. That matters most for the H1 ring results, which rested on few events.

**Were the methods applied the same way?** Yes. The same code and settings were used, with every piece rebuilt on the 303 alone: TDA groups (HDBSCAN on the H0 single-linkage tree, smallest group 2, rebuilt daily from 252 days of SPY-removed returns), the top 15 principal components, plain average-linkage groups, rings and weights. The groups come out with the same shape (study 56, `group_shapes`):

| Median over traded days | The 200 | The 303 |
|---|---:|---:|
| Stocks eligible / in a TDA group | 193 / 133 (69%) | 289 / 181 (63%) |
| TDA groups; median size; largest | 43; 2; 13 (9% of grouped stocks) | 55; 2; 21 (11%) |
| TDA groups inside one sector | 90% | 84% |
| Average correlation inside a group: TDA / plain clustering grouping as many stocks | 0.57 / 0.55 | 0.56 / 0.54 |
| Share of variance in the top 15 components | 49% | 46% |

Grouped together as one set of 503, the stocks keep this shape (study 57: 95 groups, largest 24, 89% inside one sector). One data note: two of the 303 were not trading for a stretch, SMCI from August 2018 to January 2020 and EXE from June 2020 to February 2021, and those gaps are stored as a flat price. Neither is in a TDA group or on a significant ring during them, so the results above do not use them; the 200 have no such gap. The plain competitor is cut to group as many stocks as TDA each day. The 200's fixed cut of 100 groups would group 237 of the 303, with a largest group of 46, so it is not a like-for-like comparison there.

**Results** (before costs, 2017 – November 9, 2026; tests fixed before the data was downloaded or before the run):

| Question | The 200 | The 303 | Holds on the 303? |
|---|---:|---:|---|
| The reversal: night book return per day | 1.95 bps (Sharpe 4.94) | 2.01 bps (Sharpe 5.78) | yes; the Sharpe is higher only because there are more stocks |
| Late moves on a crowded last hour reverse more, bps per dollar (study 48) | +1.34 | +1.83 (1.23 to 2.43) | yes |
| …the late-volume weight in the book, fast / worked | +0.17 / +0.18 | +0.24 / +0.27 | yes |
| TDA peers minus plain clustering's: correlation with the stock's next 20 days, before / from 2024 (study 57) | +0.008 / +0.019 | +0.022 (0.016 to 0.029) / +0.019 (0.015 to 0.023) | yes |
| TDA groups minus plain clustering, each blended with PCA: night / night + day arm | +0.21 / +0.43 | +0.32 (0.07 to 0.61) / +0.43 (0.13 to 0.80) | yes (a secondary result) |
| The nearest-peer (H0 merge height) weight | +0.14 | +0.13 (0.04 to 0.24) | yes |
| Per-stock fitted peers minus TDA groups as the book's first half, same stocks (study 60) | +0.02 (−0.23 to 0.27) | +0.38 (0.11 to 0.72) | TDA groups are not the better hedge on either set |
| No-trade interval: break-even cost, bps per gross dollar a day (study 60) | 0.61 (0.26 to 0.95) | 0.55 (0.18 to 0.92) | yes: about the same, below the 200's measured 0.96 |
| TDA + PCA minus PCA only: night / night + day arm | +0.35 / +0.61 | +0.12 (−0.35 to 0.62) / +0.34 (−0.12 to 0.84) | no: smaller, and not certain |
| H1: the volume effect on yearly-ring stocks (study 53) | +3.92 | −3.24 (−5.98 to −0.49) | no: the opposite sign |
| H1: closing-link stocks reverse more, night / 1 day (study 54) | +2.95 / +6.82 | +1.12 / +1.69, neither certain | no |
| H1: a closing link does not come together faster than look-alike pairs (study 54) | −0.007 | +0.008 | yes (still no) |
| H1: study 54's six pass marks on how rings are born and close (study 57) | all hold | all hold, and on all 503 | yes, as worded (two are weaker than first stated; study 58) |

**How to read it.**

- **For the trading book, nothing changes.** The 200's numbers are the book's numbers. The check says that the reversal and the late-volume effect are not peculiar to the 200. It also says TDA's gain on top of PCA can be smaller on other stocks, so the 200's +0.35 should be quoted as a result on the 200, not as a general size.
- **For H1 rings, the extra data was what they needed, and it did not support the return effects.** Both ring results that no plain measure reproduced failed here, and one reversed sign. The description of how rings are born and close (study 54) repeats on the 303 and on all 503 (study 57), though two parts are weaker than first worded: only about half of birth links join two different groups, and how long a ring keeps its stocks depends on how days are matched (study 58). Using rings to forecast returns is not supported.
- **For TDA as a way to find peers,** the groups have the same shape on both sets and are slightly tighter than plain clustering. On the 303, in a test fixed in advance, TDA peers forecast a stock's next 20 days better than plain clustering's, by about 0.02 in correlation (study 57). In the book they beat plain clustering on both sets. But that is an advantage over other groupings: a fitted mix of each stock's nearest stocks tracks better than any grouping on both sets (study 58), and as the book's hedge it matches TDA on the 200 and beats it on the 303 (study 60).
- **A larger pool gives the 200's stocks better peers.** Peers chosen among all 503 track the 200's stocks better than peers chosen among the 200 alone (+0.02 to +0.03 in correlation, study 57). Using them would mean hedging with the 303, whose trading costs were not measured, so this is a question for later, not a change to the book.

Details: sections [55](#55-does-study-54s-closing-link-result-hold-on-303-other-stocks-s55_replication_new_stocks), [56](#56-the-books-other-claims-on-the-303-new-stocks-s56_new_stocks_book_claims), [57](#57-research-with-more-stocks-peer-quality-and-ring-formation-on-the-303-and-the-whole-sp-500-s57_more_stocks_research) and [60](#60-closing-the-leads-from-astras-audit-s60_astra_leads).

## Findings

1. **Groups are real; ring totals are mostly noise.** With a 252-day window, 94% of the links between groups are closer than 99% of the links in scrambled data. Total ring lifetime is the opposite: real data has *less* of it than noise (4.2 versus 16.9), and it mostly just mirrors the average correlation between stocks (correlation −0.79). This is why the old ring-based features added nothing.
2. **Reading the H0 tree by its long-lived branches fixes the "one giant group" problem.** It gives about 45 tight groups (MA/V, the refiners, the defence contractors, the insurance brokers) and leaves about 30% of stocks ungrouped. These peers track a stock at 0.62, against 0.41 for its sector peers. On identical stocks they are slightly better than plain average linkage cut into 100 groups (+0.006 before 2024, +0.016 from 2024), a gap that mostly closes against 120 groups. Study 42 corrected study 2's scoring, which had compared the two on different stocks.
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
20. **In the blend, TDA groups do a little better than plain groups, but not certainly.** Swapping the TDA half for plain average-linkage groups lowers the recommended book from 5.13 to 4.96 (TDA +0.17, −0.09 to 0.43). At a 20% share both kinds of groups add a certain gain to PCA (TDA +0.23, 0.08 to 0.40; plain +0.16, 0.02 to 0.34), and TDA over plain is +0.07 (−0.03 to 0.17). At the ten-minute timing the 50/50 blend does not beat PCA alone (study 28).
21. **Two regressions blended beat one regression with everything in it.** A single book neutral to TDA groups and 15 components at once scores 4.81 against the blend's 5.13 (−0.32, −0.73 to 0.06). Too many constraints in one equation remove signal along with risk (study 29).
22. **Persistence selection is what makes the H0 tree work; the merge rule does not matter once it is used.** Cut at one height, the H0 tree chains a third of the grouped stocks into one group and the hedge loses 1.71 Sharpe (0.99 to 2.61). With persistence selection, single and average linkage tie. On average linkage, persistence selection is about as good as a well-chosen single cut, without needing the number of groups (study 30).

23. **The TDA share can be anywhere from 20% to 50%.** A 30% share tops the curve at both timings (5.19 fast, 3.97 ten-minute) with a smaller worst day than 50/50, but the gain over 50/50 is not certain and reverses from 2024 on. 30% TDA beats PCA alone at the fast timing (+0.29, 0.06 to 0.54), plain groups at the same share by +0.11 (not certain), and the original book by +2.99 (study 31).

24. **Two more reversal legs from published papers add to the night book; the pre-earnings idea does not.** Betting against the overnight move during the next day works, but two-thirds of its edge is in the first five minutes after the open. A clean version (signal at 10:00, entry 10:00–10:30) scores 3.05. Betting against the move to 3:30 until the close scores 5.63 and is positive every year. Night (ten-minute) + both legs: 5.50 against 3.85 (+1.64, 1.07 to 2.38), before costs and with three times the trading (study 32).

25. **TDA is significant in a day + night book (not a fully blind test: study 32 hinted at it).** The day arm (study 32's clean version, against the move from yesterday's close to 10:00) is hedged better by TDA groups than by PCA alone (2.85 vs 2.58), unlike the night book. Day + night (ten-minute night, equal risk): Sharpe 4.46 against 3.85 for the night alone (+0.61, 0.11 to 1.27). Hedged with TDA + PCA rather than PCA only: +0.38 (0.06 to 0.88), p = 0.008, the same with 20-, 60- and 120-day blocks, ahead in 8 of 10 years (study 33).

26. **The day arm does not depend on its exact times, and TDA's edge in it is the most robust TDA trading result.** Moving the signal to 10:30 or the exit to 3:30 keeps every version profitable before costs (Sharpe 2.26–3.06). TDA + PCA beats PCA only in all four, each with a Bonferroni interval above zero. The edge sits early: reading the signal at 10:30 instead of 10:00 costs 0.47 (study 34).

27. **After the spread, the day arm loses money, and the night book is best traded in the auctions or with careful execution.** In what trades actually paid, the day arm's entry at 10:00–10:30 costs 1.6 bps, and with the 3:50 exit and the fee 2.5 bps, against an edge of 1.8 bps a day: net Sharpe −1.27 (−2.30 to −0.36). Adding it lowers the night book's net Sharpe. The night book entered in the closing auction and exited in the opening auction pays no spread: net 1.97 (1.05 to 2.88), twice the original book's 0.97. Trading at 3:50 instead beats that at the effective spread (2.68) but not when crossing the quoted spread (0.64) (study 35).

28. **The daily bars' "open" is not the auction the book sells in, and it flattered the book.** It matched the official opening-auction price on only 54–73% of stock-days (mean gap 5–11 bps, widest in 2025–26). Scored at the official open, every night book loses about 0.6 Sharpe (fast: 5.39 → 4.77), mostly from 2024 on. Every claim about TDA is unchanged (studies 36–37).

29. **A data-vendor error is fixed.** Some spin-offs are adjusted wrongly, which creates fake overnight moves. RTX's fake −71% night on April 2, 2020 had cost the book 72 bps and was its "worst day". No stock is now held through a split or spin-off night: +0.30 Sharpe, and any cutoff from 2% to 10% gives the same result (study 37).

30. **Since 2023 the late move reverses before the evening, not overnight.** Measured at quote midpoints, the book gains about 2 bps between the close and 8 pm, adds little until the pre-open, and then the opening auction gives back about 1 bp (in every period). From 2023 the close-to-open gain over all nights is close to zero (0.09 bps a day), so the fast book's profit now comes from 3:50 to the close and the first half hour after it. Leaving the book early is not an option: at night, half the quoted spread is 20–45 bps (study 36).

31. **The day arm bets mostly against the first half hour of trading.** Its signal (yesterday's close → 10:00) split into pieces: the move from the open to 10:00 alone gives Sharpe 2.99, against 3.06 for the whole move. The overnight and pre-market part adds a little (0.81), and the after-hours part nothing. About 40% of its gain comes in the first half hour after entry (study 36).

32. **H1 rings are real but do not improve the hedge.** About 3 rings a day beat a market-plus-sectors world, with about 20 stocks (10%) on them. They close at correlations around 0.32 and pass through 5 groups and 3 sectors. Ring-like structure remains after removing 15 principal components, though not necessarily the same rings. Ring stocks are hedged slightly worse by their group than by components (+9%, just certain), but leaving them to the PCA half does not help: −0.09 (−0.24 to 0.06) (study 38).

33. **Daily returns give the right map of peers.** Groups built from overnight moves, from late-day moves, or from returns with 15 components removed all make the blend worse: −0.66, −0.42 and −1.03, each certain after a 3-test correction (study 39).

34. **The reversal is three times as strong on quarterly index-expiry days:** 5.1 bps a day against 1.7 on ordinary days (+3.4, 1.2 to 5.7 after a 3-test correction), almost all of it after the close. Month-ends (+0.8) and monthly options expiry (0) are not certain. Doubling size on month-ends and quarterly days adds +0.11 Sharpe, not certain (study 40). Against matched ordinary days (the nearest same weekday on either side) the quarterly gain is +3.9 (−0.4 to 8.6), not certain (study 42).

35. **An independent review (Astra, study 42) changed four things.**
    - Scored on the same stocks, TDA peers are slightly better than plain clustering, not tied (finding 2).
    - Filling the 3:50 signal over the next ten minutes keeps most of the edge: 4.57 before costs, 1.95 after the effective spread. That beats the 3:40 version.
    - The book's exits are large next to the opening auction at $100M gross.
    - The earnings filter assumes the calendar is known in advance. With last year's dates alone, the fast book scores 4.37 instead of 4.77 (study 41).

36. **H1 ring membership does not forecast hedge error beyond plain measures.** Ring stocks' 20-day hedge errors are about 14% higher. But the plain measures (past hedge error, correlation with its own group and with the nearest other group) already account for that: adding the ring flag reduces forecast error by 0.02% (−0.03% to 0.08%). The traced loops are valid: 99.9% go around their hole (the cocycle check). But which stocks they name depends on the loop chosen (74% overlap between two valid loops) and on the sample: a ring stock is flagged again in 45% of resampled windows, against 21% for any stock (study 43).

37. **A long bar in the persistence diagram means a group that lasts, not one that hedges better next month.** A group's bar runs from the distance at which all its members are linked to the distance at which it joins another group. Among groups equally tight, those with the longest bars are in one group again a year later (no shared data) far more often: 57% against 30% in the loosest third, 99% against 69% in the tightest. This holds in all 9 years. But the bar does not improve a forecast of how well members move together over the next 20 days: 0.05% less error (−0.13% to 0.23%). For that, tightness is enough. The 53 pairs that are peers on 80% or more of days are all textbook twins within one sector (MA/V, the refiners, the railroads, the big banks). H1 rings are fleeting: 30% are still there a month later, almost none after six months (study 44).

38. **H1 rings do not predict the nights when the reversal fails.** Ring counts are known before 3:50. Nights after days with more rings were, if anything, slightly better: rank correlation +0.06 (0.01 to 0.11), the opposite of the idea. That comes from before 2024; from 2024 it is flat. Changes in the ring count, and the day arm, show nothing. Ring stocks earn a little less per dollar than other stocks (1.6 against 1.9 bps), but the gap is not certain. Rings are built from a year of returns and change slowly, so they cannot see the news that makes a reversal fail (study 45).

39. **Rings built from intraday co-movement do not mark failed reversals either.** Each day at 3:50, rings were built from the last 10 days of 30-minute returns. They are a different, fast-changing structure: only 15% of their stocks are on a yearly ring, and the set changes most days (17% overlap from one day to the next). But ring stocks reverse as well as other stocks (+0.34 bps per dollar, −1.75 to 2.34). The day's ring count says nothing about the night or the next day arm. Leaving ring stocks out of the book loses 0.13 (not certain). A plain measure points the predicted way, but not certainly: stocks that have lately moved with stocks outside their own group earn less (−1.5 bps per dollar, −3.5 to 0.6) (study 46).

40. **Late moves that stand out among their closest peers reverse more, but persistence adds nothing and the book does not improve.** Each day at 3:50 the late moves were treated as heights on a map that links every stock to its 5 closest peers, and 0-dimensional persistence measured how far each move stands out above its neighbours (its prominence). Weighting the book by prominence: −0.10 (−0.23 to 0.02). Stocks whose late move is bigger than all 5 peers' ("peaks", 22% of stocks) earn 2.6 bps per dollar against 1.4 for the rest. The gap is not just move size: against stocks with a move of the same size it is +1.4 bps (0.3 to 2.7), a check made after seeing the first result. But the plain question "did any close peer move further?" picks exactly the same stocks, persistence's extra detail adds nothing (−0.01), and the extra return came with as much extra risk. Days whose moves stand alone are not better nights (rank correlation −0.04, −0.09 to 0.02) (study 47).

41. **Late moves reverse more when an unusual share of the day's trading came in the last hour, not when the stock is simply busy.** Prompted by Liu and Stentoft (December 2026), who find that intraday profits after the spread track the pay and risk of liquidity providers rather than informed trading. Compared at the same move size, abnormal volume for the day makes no difference (+0.12 bps per dollar, −0.51 to 0.88), and weighting by it lowers the Sharpe (−0.33, certain). But late concentration (the share traded 3:00–3:50 against the stock's last 20 days) separates the nights: 2.45 against 1.11 bps per dollar from the top to the bottom third (+1.34, 0.68 to 2.00, Bonferroni 2), the same in both periods, on ordinary days, without recent earnings reporters, and when matched on the actual 3:30–3:50 move; placebos are flat. Weighting the book by it, chosen after seeing that: +0.17 fast, +0.18 worked, +0.25 after the effective spread. It is the stock-level form of study 40's index-day result: the reversal is pay for absorbing closing flow. Inside the largest 200 stocks there is no liquidity gradient like the paper's, and late selling reverses about twice as much as late buying (study 48).

42. **The late-volume weight is now part of the recommended book (December 11, studies 49–52).** It keeps the book's capital, hedges and trading the same and moves about 11% of the dollars each day toward stocks whose last hour was crowded. Fast 4.77 → 4.94 (58% → 63% a year at 10x), worked 4.57 → 4.74 (52% → 56%), after the effective spread 1.95 → 2.20, night + day 5.14 → 5.31; higher in all 10 years. Half the gain arrives before the 4:00 close. It is unrelated to the price-move rank and works the same whichever peers the move is measured against, so TDA does not interact with it; only yearly H1 ring stocks hint at a stronger effect (not certain, and no use in the book). It was found after the fact, so new data is its real test.

43. **On stocks on long-lived H1 rings, the last hour's volume says whether a late move reverses overnight (study 53).** The volume effect is about 3.5 times as large on yearly-ring stocks, and it grows with the ring's persistence: +7.4 bps per dollar on the more persistent half, +0.5 on the rest (difference +6.9, 0.7 to 13.1). Plain measures of sitting between groups do not explain it, so it is the first H1 result here that a plain measure does not reproduce. It was found after looking, and a fair shuffle test gives p = 0.014, short of certain after correcting for 6 tries. It acts overnight on 5.5% of the dollars, so no book gains more than +0.02 from it: a research finding, not a trading one. On 303 other stocks it reversed (finding 46).

44. **Each H1 ring names two pairs, the one that closes the loop and the one that fills it, and the stocks at the ends of the filling pair reverse more (study 54).** Birth links rarely fall inside a group and are about as stable as the drawn loop. Closing links are the least stable description. Diagram points can be matched for many months even as their named stocks change (study 58). Rings fade by convergence (43%) about as often as by breaking (57%), and a closing link does not forecast that its two stocks will come together beyond what plain statistics predict, so the idea that rings closing mark industries starting to move together is not supported. A test fixed in advance found that stocks at the ends of a closing link reverse more at night (+2.95 bps per dollar) and over one day (+6.82), the opposite of the prediction. Volatility, liquidity, edge-of-structure measures and look-alike pairs do not explain it, and a fair shuffle gives p = 0.004 at night. The reason is a guess, and it is worth about +0.03 Sharpe: a research finding, not a trading one. On 303 other stocks it did not replicate (finding 45).

45. **A research check on the other 303 stocks of the S&P 500: study 54's closing-link result did not hold there (study 55).** With the design fixed before the data was downloaded and nothing changed, closing-link stocks earned +1.12 bps per dollar at night and +1.69 over one day, about 40% and 25% of study 54's sizes, and neither certain. The link to ring strength reversed. The reversal itself appears there too, at the same return per dollar as on the 200 (2.01 bps a day against 1.95). These stocks are a research sample, not a book to trade.

46. **On the same 303 stocks the late-volume effect held, the yearly-ring lead reversed, and TDA's gain over the factor hedge was smaller (study 56).** Tested once with nothing changed: late moves on a crowded last hour reverse more (+1.83 bps per dollar against +1.34 on the 200), and the weight adds +0.24 fast and +0.27 worked. The volume effect is smaller, not larger, on yearly-ring stocks (−3.24). TDA groups again beat plain clustering in the blend (+0.32 at night, +0.43 with the day arm), and the nearest-peer weight again adds +0.13. But TDA + PCA beats PCA alone by only +0.12 at night and +0.34 with the day arm, neither certain. The TDA groups have the same shape on both sets. The trading numbers stay the 200's.

47. **Research with more stocks: TDA's peers beat plain clustering on the 303 too, and the description of how rings form repeats there and on all 503 (study 57).** In a test fixed in advance, peers from TDA groups forecast a stock's next 20 days better than average linkage cut to group as many stocks: +0.022 before 2024 and +0.019 from 2024 in correlation (on the 200: +0.008 and +0.019). They also beat industry codes by 0.05–0.06 and sectors by 0.13. All six of study 54's pass marks on how rings are born and close hold on the 303 and on all 503 grouped together, though two are weaker than first worded (finding 48), while the ring return effects did not hold (findings 45–46). Grouped as one set, the 503 form groups of the same shape, and peers chosen among all 503 track the 200's stocks better than peers chosen among the 200 alone (+0.018 before 2024, +0.028 from 2024). Hedging with those peers would mean trading the 303, whose costs were not measured, so the book stays the 200.

48. **Astra's audit: the headline reproduces; peers fitted stock by stock track better than any grouping; two ring statements were too strong (studies 58–59).** The book's daily returns reproduce exactly, and the deck's charts match their sources. A fitted mix of each stock's 10 nearest stocks cuts squared tracking error over the next month by about 20% against TDA peers, on both sets. In the book, given the same stocks, average linkage comes within +0.13 of TDA (not certain); persistence selection, which decides which stocks get a group, is most of TDA's edge over plain clustering. Birth links almost never lie inside one group, but only about half join two groups; and rings keep their named stocks for about a month, not a year. The day arm's 10 a.m. holdings used a later fact (5.31 → 5.29 when fixed).

49. **The audit's leads, closed (study 60).** As the book's hedge, per-stock peers match TDA groups on the 200 (−0.06, −0.37 to 0.25; a test fixed in advance) and beat them on the other 303 (+0.38 on the same stocks, certain), so TDA groups are a good hedge, not the best one. The no-trade interval breaks even at about 0.6 bps per gross dollar on both sets, below the 200's measured 0.96, so its small gain (+0.1 bps a day) is not peculiar to the 200; it stays a forward-test candidate. Last year's earnings dates lower the worked Sharpe from 4.74 to 4.15 almost entirely through reports that moved a few days, which a calendar would show (4.62 when those are skipped). The recommended book is unchanged.

Short version: TDA pointed at the right structure (small tight groups, and stocks with no peers), and that structure is useful. In head-to-head tests a plain method that uses the same idea comes close: plain clustering and the standard factor hedge both tie TDA groups alone. Combined with the factor hedge, TDA groups add a gain before costs (+0.39, certain on its own but not after a 3-timing correction), and after realistic costs the gain is small and uncertain (+0.06 without the late-volume weight, study 41; +0.02 with it, study 52). In a separate research check on the other 303 S&P 500 stocks, the gain before costs is smaller and uncertain (+0.12), though TDA groups again beat plain clustering (+0.32; study 56). TDA's clearest contribution is the peers themselves: on identical stocks they track a stock's future moves slightly better than plain clustering and far better than sectors or industry codes (study 42), and a test fixed in advance found the same on the other 303 stocks (study 57). That advantage is over other groupings: a fitted mix of each stock's nearest stocks tracks better still (study 58), and as the book's hedge the two are interchangeable on the 200, while on the other 303 the per-stock hedge is better (study 60). The largest effect found is not a shape: it is what happens to a stock in the last part of the trading day. TDA's contribution to it is the peer groups the bet is hedged against.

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

| Peers, scored on the stocks TDA groups (rivals skip stocks they leave alone; see the correction below) | Before 2024 | 2024 on |
|---|---:|---:|
| H0 tree cut into 11 groups (old approach, all stocks) | 0.11 | 0.20 |
| Sectors | 0.42 | 0.41 |
| Average linkage, 11 groups | 0.43 | 0.45 |
| Nearest 3 stocks | 0.58 | 0.60 |
| Average linkage, 80 groups | 0.59 | 0.60 |
| **Long-lived H0 branches (HDBSCAN)** | **0.60** | **0.62** |
| Average linkage, 100 groups | 0.62 | 0.64 |

![Peer quality against coverage](results/s02_peer_groups/1_peer_quality.png)

**What it means.** The gain over sectors is large and certain (+0.17 before 2024, +0.21 after; both intervals far from zero). The gain comes from using small tight groups and refusing to group stocks that have no close peer. Average linkage cut into 80–100 groups lands on the same line (but see the correction below). What HDBSCAN adds is that it picks the number of groups itself and names the stocks with no peer. Sector peers explain those stocks poorly (0.28, against 0.41 for grouped stocks), so the "no peer" flag is meaningful. The latest groups are in [latest_groups.txt](results/s02_peer_groups/latest_groups.txt); the no-peer list includes AAPL, MSFT, NVDA, TSLA and META.

**Correction (Astra, study 42, December 8).** The table above is not on identical stocks. When a rival leaves one of TDA's grouped stocks alone, that stock drops out of the rival's average only. A stock left alone usually has no close peer, so the rival was scored on an easier set. Astra rescored every method on the stocks all of them group: 60% of eligible stocks before 2024 and 63% from 2024. The windows, settings and data are the same. Intervals resample six consecutive 20-day scoring windows at a time.

| Peers, identical stocks | Before 2024 | 2024 on |
|---|---:|---:|
| **Long-lived H0 branches (TDA)** | **0.629** | **0.650** |
| Average linkage, 100 groups | 0.624 | 0.635 |
| Nearest 3 stocks | 0.610 | 0.632 |
| Sectors | 0.444 | 0.437 |
| TDA minus average linkage, 100 groups | +0.006 (0.002 to 0.009) | +0.016 (0.013 to 0.018) |

So TDA peers are slightly, but certainly, better than average linkage at 100 groups. Against 80 groups the lead is larger (+0.017 / +0.028). Against 120 groups it is about zero before 2024 (−0.001) and +0.008 from 2024, but then only about half of the stocks are grouped by both. Giving every method the nearest-3 fallback for stocks it leaves alone and scoring every stock, TDA still leads: 0.523 against 0.519, and 0.551 against 0.542. The answer depends on how many stocks each method groups, so coverage belongs next to quality.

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

## 28. Is the blend gain TDA's, or would any peer groups give it? (`s28_plain_blend`)

**Question.** Study 11 found plain average-linkage groups tie the TDA groups as a hedge on their own. Does a plain half also do as well inside the recommended blend? The TDA half is swapped for a plain half; everything else is unchanged (nearest-peer weighting, reporters out, 50/50 with PCA-15). The plain groups use average linkage on the same distances, rebuilt daily. Main version: cut into 100 groups, as in study 11. Check version: cut each day so the number of stocks with a peer matches TDA's. Both versions trade about 133 stocks with a peer, against TDA's 133, in 38 groups against TDA's 43. Design fixed before results; data to November 9; before costs.

| Fast timing (3:50) | Sharpe (95% interval) | Before 2024 / 2024 on |
|---|---:|---:|
| PCA half alone | 4.90 (4.09 to 5.86) | 5.19 / 4.21 |
| **TDA + PCA (recommended)** | **5.13 (4.32 to 6.17)** | **5.23 / 4.87** |
| Plain 100 + PCA | 4.96 (4.10 to 5.98) | 5.16 / 4.47 |
| Plain matched + PCA | 4.88 (4.00 to 5.97) | 5.01 / 4.55 |

| Difference | Fast (3:50) | Ten minutes (3:40, worked to 3:50) |
|---|---:|---:|
| TDA + PCA minus plain 100 + PCA (main test) | +0.17 (−0.09 to 0.43); +0.07 / +0.41 | +0.10 (−0.14 to 0.39); −0.04 / +0.52 |
| TDA + PCA minus plain matched + PCA | +0.25 (−0.07 to 0.54) | +0.23 (−0.06 to 0.50) |
| TDA + PCA minus PCA alone | +0.23 (−0.17 to 0.67) | +0.01 (−0.46 to 0.58) |
| Plain 100 + PCA minus PCA alone | +0.06 (−0.29 to 0.49) | −0.09 (−0.48 to 0.43) |

The TDA half's daily returns correlate 0.54 with the PCA half's; the plain halves' correlate 0.58–0.59. The TDA and plain halves correlate 0.80 with each other.

**What it means.**

- **TDA groups are a slightly better partner for PCA than plain groups.** All four comparisons favour TDA (+0.10 to +0.25), but none has an interval that excludes zero. The edge comes from two sources: the TDA half scores a little higher on its own (4.10 against 3.93), and it is a little less like the PCA book (0.54 against 0.58). The gap is mostly from 2024 on.
- **At 50/50, plain groups add almost nothing to PCA** (+0.06 fast, −0.09 ten-minute). **At a 20% share they do:** +0.16 (0.02 to 0.34), against +0.23 (0.08 to 0.40) for TDA; TDA minus plain +0.07 (−0.03 to 0.17). So a small share of any return-based peer-group book helps the PCA book, and TDA's extra over plain groups is not certain at any share (checked December 3).
- **At the realistic ten-minute timing, the blend does not beat PCA alone** (3.85 against 3.84). The blend gain over PCA is a fast-timing result, and even there its 50/50 interval includes zero. Study 26's "20% TDA share +0.17 (0.02 to 0.34)" is the strongest form of the claim.

Results: [report.json](results/s28_plain_blend/report.json), [daily_returns.csv](results/s28_plain_blend/daily_returns.csv).

## 29. One regression instead of two halves (`s29_joint_regression`)

**Question.** The recommended book runs two regressions, one against TDA groups and one against principal components, and adds the two books 50/50. Is a single book neutral to both at once better? Columns: cash, SPY beta, top K components, and one column per TDA group. Every eligible stock is traded. Grouped stocks are dollar-neutral inside their group and neutral to the components; stocks with no peer are hedged by the components only. One ranking, 1/variance × nearest-peer weights, reporters out. Study 22's "TDA groups + PCA 5" was this idea on the old book. Design fixed before results; data to November 9; before costs.

| Fast timing (3:50) | Sharpe (95% interval) | Before 2024 / 2024 on | Minus the blend |
|---|---:|---:|---:|
| **Recommended blend** | **5.13 (4.32 to 6.17)** | **5.23 / 4.87** | |
| PCA 15 alone | 4.90 | 5.19 / 4.21 | −0.23 |
| Joint, K = 15 (main test) | 4.81 (3.96 to 5.82) | 4.69 / 5.09 | −0.32 (−0.73 to 0.06) |
| Joint, K = 10 | 4.82 | 4.71 / 5.12 | −0.31 (−0.71 to 0.07) |
| Joint, K = 5 | 4.44 | 4.33 / 4.74 | −0.69 (−1.08 to −0.26) |
| Joint, K = 15, no nearest-peer multiplier | 4.72 | 4.60 / 5.01 | −0.41 (−0.83 to −0.07) |
| Joint, K = 15, grouped stocks only | 4.29 | 4.26 / 4.37 | −0.85 (−1.38 to −0.44) |

Ten-minute timing: blend 3.85, joint K = 15 3.72 (−0.13, −0.69 to 0.26), joint K = 10 3.77. Joint K = 15 against PCA alone: −0.10 fast, −0.12 ten-minute.

**What it means.**

- **One regression is not better than two halves, and probably slightly worse** (−0.32, interval just includes zero). The joint book is ahead from 2024 on (+0.22) and behind before (−0.54), so the periods disagree.
- **Why two halves can beat one equation.** One equation makes each stock neutral to about 60 columns at once. Each column removes risk, but also part of the signal: the joint book earns 1.87 bps a day against the blend's 2.00, with no matching drop in risk. Averaging two books with different mistakes (daily return correlation 0.54) keeps more signal.
- **Stocks with no peer matter.** Restricting the joint book to grouped stocks costs 0.85; the stocks only PCA can hedge carry much of the edge.
- **The nearest-peer multiplier still helps** inside the joint book (+0.09), and 5 components are too few (−0.37 against 15).
- The recommended book stays as it is.

Results: [report.json](results/s29_joint_regression/report.json), [daily_returns.csv](results/s29_joint_regression/daily_returns.csv).

## 30. Which part of the TDA groups matters: the merge rule or the cut rule? (`s30_merge_and_cut`)

**Question.** TDA groups differ from plain groups in two choices: the merge rule (single linkage = the H0 tree, against average linkage) and the cut rule (persistence selection, against one cut for the whole tree). This study fills in the 2 × 2. The single-linkage fixed cut is matched each day to TDA's number of grouped stocks, its most favourable tuning. Persistence selection on the average-linkage tree uses HDBSCAN's rule, written out (`persistence_groups`). On the single-linkage tree it reproduces sklearn's HDBSCAN exactly on every day. Every grouping is used exactly like the TDA half. Design fixed before results; data to November 9; before costs.

**Group shapes** (median day):

| | Grouped stocks | Groups | Largest group | Within-group correlation |
|---|---:|---:|---:|---:|
| Single + persistence (TDA) | 133 | 43 | 13 | 0.53 |
| Single + one cut (matched) | 133 | 20 | **45** | **0.32** |
| Average + persistence | 178 | 59 | 10 | 0.48 |
| Average + one cut into 100 (plain) | 132 | 38 | 13 | 0.54 |

**Sharpe, fast timing** (ten-minute timing in brackets):

| | Half alone | Blend 50% | Blend 20% |
|---|---:|---:|---:|
| Single + persistence (TDA) | 4.10 (2.97) | 5.13 (3.85) | 5.13 (3.96) |
| Single + one cut (matched) | 2.38 (1.74) | 3.79 (2.85) | 4.65 (3.58) |
| Average + persistence | 4.20 (3.20) | 5.00 (3.85) | 5.03 (3.92) |
| Average + one cut into 100 | 3.93 (2.90) | 4.96 (3.75) | 5.06 (3.92) |
| PCA 15 alone | | 4.90 (3.84) | |

| Question (fast timing) | Half alone | Blend 50% | Blend 20% |
|---|---:|---:|---:|
| Q1 Persistence selection on the H0 tree, against one cut | **+1.71 (0.99 to 2.61)** | **+1.34 (0.82 to 1.98)** | **+0.48 (0.27 to 0.75)** |
| Q2 Merge rule, both with persistence selection (single minus average) | −0.10 (−0.55 to 0.36) | +0.14 (−0.11 to 0.39) | +0.10 (0.02 to 0.20) |
| Q3 Persistence selection on average linkage, against one cut into 100 | +0.27 (−0.18 to 0.75) | +0.03 (−0.26 to 0.29) | −0.04 (−0.15 to 0.06) |

Q1 is positive in both periods and at both timings. Q2 and Q3 switch sign between periods: single linkage is ahead before 2024, average linkage from 2024 on.

**What it means.**

- **On the H0 tree, persistence selection is essential.** Cut at one height, the tree chains a third of the grouped stocks into one group of about 45, and the hedge loses 1.7 Sharpe. This is the clearest result of any grouping test: the topological reading of the tree (keep each branch at the height where it persists) is what makes single linkage usable.
- **Once the selection is persistence-based, the merge rule does not matter** (−0.10 to +0.14, not certain, periods disagree).
- **On average linkage, persistence selection is about as good as a well-chosen single cut.** Average linkage chains little, so one cut works. Persistence's practical advantage there is that it needs no chosen number of groups. The two persistence-selected halves are the two best halves at both timings (4.20 and 4.10 fast), but not certainly.
- **Checks.** No stock that is tradable at 3:50 is missing its next-morning price (0 of 472,992 stock-days), so requiring that price looks ahead at nothing. The cached TDA groups equal a fresh HDBSCAN run on every day, except that on 32 days a newly eligible stock waits up to 4 days for the next 5-day eligibility update (the convention of every study).

Results: [report.json](results/s30_merge_and_cut/report.json), [daily_returns.csv](results/s30_merge_and_cut/daily_returns.csv).

## 31. Which TDA share, and the best book against every alternative (`s31_best_book`)

**Question.** Study 26 tried four TDA shares at the fast timing only. Here: shares 0% (PCA alone) to 100% (TDA book alone) in steps of 10% at both timings, the share also picked on dates before 2024 only, and the leading share (30%) compared with every other book. Data to November 9; before costs.

| TDA share | 0% | 10% | 20% | 30% | 40% | 50% | 60% | 70% | 100% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fast | 4.90 | 5.03 | 5.13 | **5.19** | 5.19 | 5.13 | 5.01 | 4.84 | 4.10 |
| Ten minutes | 3.84 | 3.92 | 3.96 | **3.97** | 3.93 | 3.85 | 3.73 | 3.58 | 2.97 |

![Sharpe by TDA share](results/s31_best_book/1_sharpe_by_share.png)

| 30% TDA minus… | Fast | Ten minutes |
|---|---:|---:|
| 50/50 | +0.06 (−0.13 to 0.25) | +0.11 (−0.12 to 0.31) |
| 20% | +0.06 (−0.03 to 0.15) | +0.01 (−0.09 to 0.13) |
| PCA alone | **+0.29 (0.06 to 0.54)** | +0.13 (−0.16 to 0.48) |
| TDA book alone | **+1.09 (0.51 to 1.67)** | **+1.00 (0.39 to 1.50)** |
| Plain groups, 30% / 50% share | +0.11 (−0.05 to 0.26) / +0.23 (−0.04 to 0.44) | +0.07 (−0.08 to 0.23) / +0.22 (−0.05 to 0.42) |
| One regression (study 29) | +0.38 (−0.01 to 0.79) | +0.25 (−0.10 to 0.69) |
| Original book (study 11) | **+2.99 (2.19 to 3.80)** | **+1.77 (1.06 to 2.61)** |

![Cumulative return at equal risk](results/s31_best_book/2_cumulative.png)

**What it means.**

- **The share curve is flat from 20% to 50%.** Picked on dates before 2024 only, the share is 30% (fast) or 10% (ten minutes); from 2024 on, 40–60% does best (50%: 4.87 against 4.73 for 30%, fast). TDA's relative value is higher in the later period.
- **Per day, the 30% book makes 2.05 bps per $1 gross (fast; 1.64 ten-minute), 0.21% (0.16%) of capital at 10x, up on 67% (64%) of days.** Its worst day is −56 bps against −72 for 50/50 (ten-minute −81 against −103).
- **Each share minus PCA alone** (the test of whether TDA adds anything): fast, certain at 10% (+0.13), 20% (+0.23) and 30% (+0.29); 40% and 50% have the same size of gain (+0.29, +0.23) but wider intervals, because a larger TDA share makes the book less like PCA (daily correlation 0.88 at 50% against 0.98 at 20%), so the comparison is noisier. At the ten-minute timing no share is certain (+0.07 to +0.13). The gain is mostly from 2024 on.
- The recommended book stays 50/50 (user's decision, December 3); 30% is within noise of it.

Results: [report.json](results/s31_best_book/report.json), [daily_returns.csv](results/s31_best_book/daily_returns.csv).

## How this relates to published work

- **The effect is known.** Baltussen, Da and Soebhag, ["End-of-Day Reversal"](https://www3.nd.edu/~zda/EOD.pdf) (working paper, 2024–25), find that stocks' moves in the last 30 minutes reverse the next day across US stocks, which they attribute to price pressure at the close. Bogousslavsky and Muravyev, "Who trades at the close? Implications for price discovery and liquidity" (Journal of Financial Markets, vol. 66, 2023), find closing-auction price deviations reverse fully overnight. Study 10's finding that every piece of the late move reverses, auction included, agrees with both.
- **Reversal against peers is known.** Da, Liu and Schaumburg, ["A Closer Look at the Short-Term Return Reversal"](https://www.newyorkfed.org/research/staff_reports/sr513.html) (Management Science, 2014), show that reversal is stronger within industries, once industry moves are removed. Avellaneda and Lee, ["Statistical arbitrage in the US equities market"](https://www.math.nyu.edu/faculty/avellane/AvellanedaLeeStatArb20090616.pdf) (Quantitative Finance, 2010), trade residuals against sector funds or principal components.
- **Return-based peers beating industry codes is known.** Several recent papers find peer groups built from return correlations co-move more than standard industry codes (examples in this [2025 comparison](https://arxiv.org/html/2509.01590v1)), and an Oxford thesis trades mean reversion inside correlation clusters ([link](https://ora.ox.ac.uk/objects/uuid:173a88b2-f00c-4346-8868-aabbd97ec8d7/files/dt722h970m)).
- **The mechanism has new support.** Liu and Stentoft, ["Intraday Characteristics and the Cross-Section of Intraday Stock Returns"](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7758639) (December 2026), use 187 signals and machine learning on 5-minute returns of about 2,100 stocks. Their after-cost profits rise with the pay and risk of liquidity providers, not with informed trading. Their strategy's Sharpe ratio is highest in the last half hour, which they tie to arbitrage capital pulling back before the close. The Baltussen et al. end-of-day reversal survives their cost adjustment. Two contrasts. Their 5-minute reversal is mostly bid-ask bounce (it collapses on midquotes), while this book's late-day reversal holds at the midpoint (studies 18, 21). And their forecasts are close to useless in their largest and most liquid thirds of stocks, where all 200 stocks here sit; that agrees with studies 9 and 14. Study 48 tests their main idea here.
- **What I did not find:** a published test that uses TDA (persistent-homology or HDBSCAN) peer groups as the hedge for an end-of-day or overnight reversal. The nearest are TDA pairs trading on Indian high-frequency data ([2023](https://ideas.repec.org/a/wsi/ijtafx/v26y2023i08ns021902492450002x.html)) and practitioner write-ups of clustering for pairs trading. So the combination here seems new, but the pieces are not, and study 11 shows a plain correlation clustering does as well.

---

## 32. Ideas from published papers (`s32_paper_ideas`)

**Question.** Three published results suggest changes to the book. Each new leg uses the recommended construction (50/50 TDA + PCA-15, ranked signal, 1/variance, nearest-peer weight). Design fixed before results; data to November 9; before costs.

- **T1, the overnight move reverses during the next day** (Della Corte, Kosowski and Wang: gross Sharpe 24 for US stocks 1993–2014). Signal: log(open ÷ yesterday's close). Entry: average price 9:30–10:00, because the open is only known after the auction. Exit: 3:50. Last night's reporters are left out.
- **T2, reversals are larger before earnings** (So and Wang, 2014). Stocks reporting on one of the next 1–5 nights get weight 2x, or are left out.
- **T3, the move up to 3:30 reverses before the close** (Baltussen, Da and Soebhag). Signal: log(3:30 price ÷ yesterday's close). Entry: average price 3:40–3:50. Exit: the official close. Today's reporters are left out.

| Leg | Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | Correlation with the night book |
|---|---:|---:|---:|---:|
| T1, entry 9:30–10:00 average | 6.20 (5.42 to 7.25) | 6.07 / 6.53 | 3.85 | 0.06 |
| T1, entry at the open (not tradable) | 10.99 | | 9.89 | |
| T1, entry at the 10:00 price | 1.02 (0.36 to 1.70) | | 0.53 | |
| **T1 clean: signal to 10:00, entry 10:00–10:30 average** | **3.05 (2.37 to 3.78)** | **3.24 / 2.56** | **1.78** | **0.10** |
| **T3, move to 3:30, 3:40–3:50 → close** | **5.63 (4.30 to 8.69)** | **4.80 / 8.28** | **1.15** | **0.33** |

**Where T1's edge sits** (the 491 days with 5-minute bars):

| Entry | 9:30–10:00 average | 9:35–10:00 average | 9:35 price | 9:40 price | 9:45 price |
|---|---:|---:|---:|---:|---:|
| Sharpe | 6.28 | 2.23 | 2.53 | 1.52 | 1.17 |

**Combined with the realistic night book** (ten-minute timing, 3.85), equal dollars in each leg:

| Book | Sharpe | Gain (95% interval) | Before 2024 / 2024 on |
|---|---:|---:|---:|
| Night + T1 clean | 4.51 | +0.65 (−0.09 to 1.29) | 4.48 / 4.62 |
| Night + T3 | 5.31 | +1.45 (0.99 to 2.38) | |
| **Night + T1 clean + T3** | **5.50** | **+1.64 (1.07 to 2.38)** | **5.25 / 6.29** |

**What it means.**

- **T1 is real but lives in the first minutes after the open.** Two-thirds of it is gone by 9:35, and almost all of it by 10:00. The paper's gross Sharpe of 24 used the open as the entry price; that price cannot be traded on, because the signal needs it. The open is also when spreads are widest, so T1 is the leg most exposed to costs.
- **Hedging matters for T1 as much as for the night book.** SPY only 2.38, PCA half 5.39, TDA half 5.63, blend 6.20.
- **T3 is positive in every year** (3.4 to 12.9). It holds for about 15 minutes and earns 1.15 bps a day, about 0.6 bps per dollar traded, which is less than half the average spread. It needs passive entry and a closing-auction exit to survive costs.
- **T2 does not transfer.** Pre-earnings stocks are 8% of the book's dollars and earn less per dollar (0.65 against 2.01 bps, not certain). Weighting them 2x costs 0.09. So and Wang's window is the earnings days themselves, which this book already leaves out.
- **Running all three as one book.** The legs mostly hold at different times: day 10:00–3:50, end of day 3:40–close, night 3:50–open. So the same capital serves all three. Gross peaks at 1.76 between 3:50 and 4:00, and overnight it is 1, as before. Netting the 3:40–3:50 swap (day leg out, night and end-of-day in) cuts trading from 6.0 to 4.7 times gross a day.
- At 10x, before costs:
  - Return: 114% a year (simple), against 40% for the night book alone. Every year is between 53% and 181%.
  - Volatility: 21% a year, against 10%. Worst day −8.3%.
- **Costs.** Every number here is before costs. Per dollar traded the combined book earns 0.97 bps, slightly more than the night book's 0.80, so it is not more fragile to fees per trade. But it trades 2.3 times as much, and the day leg trades in the morning, when spreads are widest.

Results: [report.json](results/s32_paper_ideas/report.json), [daily_returns.csv](results/s32_paper_ideas/daily_returns.csv).

## 33. A day arm plus the night book, and TDA's significance there (`s33_day_night`)

**Question.** Study 32 found a day arm nearly uncorrelated with the night book. Here only day + night are combined, because the close arm overlaps the night arm at 3:40–4:00. We then test whether TDA is statistically significant in the combination. Data to November 9; before costs.

**Design fixed before results.**

- **Night arm:** the recommended book.
- **Day arm:** study 32's clean version.
  - Signal: log(10:00 price ÷ yesterday's close).
  - Entry: average price 10:00–10:30. Exit: the 3:50 price.
  - Last night's reporters are left out.
  - The same 50/50 TDA + PCA construction as the night book.
- **Combination:** the day arm is scaled to the night arm's risk, using each arm's volatility over the previous 126 days. As a check, the two arms are also combined at equal dollars.
- **One primary test:** ten-minute night + day, hedged TDA + PCA, minus the same hedged with PCA only.
- **Eight secondary tests:** reported with Bonferroni-widened intervals (99.4%) and one-sided bootstrap p-values (2,000 resamples, 60-day blocks).

| Book | Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | Worst day | Unseen 12 days |
|---|---:|---:|---:|---:|---:|
| Night, ten-minute (recommended) | 3.85 (3.07 to 5.07) | 3.59 / 4.65 | 1.59 | −103 bps | 2.1 bps a day |
| Day arm | 3.05 (2.37 to 3.78) | 3.24 / 2.56 | 1.78 | −47 bps | 4.2 bps a day |
| **Night ten-minute + day, equal risk** | **4.46 (3.73 to 5.74)** | **4.33 / 4.93** | **2.81** | **−83 bps** | **4.7 bps a day** |
| Night ten-minute + day, equal dollars | 4.51 | 4.48 / 4.62 | 3.37 | −83 bps | |
| Night fast + day, equal risk | 5.42 | 5.53 / 5.13 | 3.19 | −57 bps | |

- **Gain over the night alone:**
  - ten-minute: +0.61 (0.11 to 1.27), p = 0.007;
  - fast: +0.28 (−0.25 to 0.99), not certain.
- **The arms barely move together:** daily correlation 0.10.
- **Trading:** the day arm's median weight is 0.65. After netting at 3:40–3:50 the book trades 2.85 times gross a day, against 2.0 for the night alone. It earns 0.98 bps per dollar traded, against 0.80. Peak gross is unchanged (1.0), because the arms do not hold at the same time.
- **Returns at 10× (simple, before fees):** from +28% (2023) to +129% (2020), all ten years positive.

**Is TDA significant?**

| Test | Gain (95% interval) | Bonferroni interval | One-sided p | Before 2024 / 2024 on |
|---|---:|---:|---:|---:|
| **Primary: night ten-minute + day, TDA + PCA minus PCA only** | **+0.38 (0.06 to 0.88)** | | **0.008** | |
| Night fast + day, the same | +0.58 (0.25 to 0.97) | 0.14 to 1.11 | <0.001 | +0.44 / +0.96 |
| Day arm alone, TDA + PCA minus PCA only | +0.47 (0.17 to 0.79) | 0.07 to 0.90 | 0.001 | +0.46 / +0.47 |
| Night ten-minute alone, the same | +0.01 (−0.46 to 0.59) | −0.65 to 0.76 | 0.42 | −0.25 / +0.80 |
| Night fast alone, the same | +0.23 (−0.18 to 0.66) | −0.34 to 0.85 | 0.12 | +0.05 / +0.66 |
| Night ten-minute + day, TDA + PCA minus plain groups + PCA | +0.39 (0.04 to 0.64) | −0.15 to 0.74 | 0.014 | +0.26 / +0.76 |
| Day arm, TDA + PCA minus plain groups + PCA | +0.35 (0.08 to 0.58) | −0.01 to 0.69 | 0.004 | +0.23 / +0.65 |
| Day arm, TDA groups only minus sectors only | +1.51 (0.98 to 2.14) | 0.77 to 2.35 | <0.001 | +1.47 / +1.59 |
| Night ten-minute + day, 30% TDA minus PCA only | +0.31 (0.12 to 0.63) | 0.05 to 0.74 | <0.001 | +0.19 / +0.66 |

**Day-arm hedges:**

| Hedge | Sharpe |
|---|---:|
| Market only | 1.17 |
| Sectors | 1.34 |
| PCA only | 2.58 |
| Plain groups + PCA | 2.70 |
| TDA groups only | 2.85 |
| TDA + PCA | 3.05 |

**Robustness of the primary test.**

- Block length: +0.38 with 20-, 60- and 120-day blocks; the lower ends are 0.03, 0.06 and 0.04.
- Equal-dollar combination: +0.47 (0.15 to 0.92).
- By year: TDA + PCA ahead in 8 of 10 years. The two years behind are 2020 (−0.09) and 2023 (−0.15).
- The day arm alone is also ahead in 8 of 10 years.

**What it means.**

- **In the day arm the TDA groups are a better hedge than PCA alone.** This is the first such case in the project. It is why TDA is significant in the combination, while it is not in the ten-minute night book alone.
- **A plausible reason, not tested here:**
  - The day arm bets against the overnight gap, and overnight news is often shared by a tight peer group.
  - Study 23 found a reporter's opening jump correlates 0.39 with its TDA peers' jumps, against 0.14 with sector peers.
  - Hedging against the tight group removes the shared news, which does not reverse; 15 broad factors remove less of it.
- **Against plain clustering, TDA leads but not by a strict margin.** +0.39 combined and +0.35 day arm; both 95% intervals exclude zero, but the Bonferroni intervals touch it.
- **Caveat on the primary test.** It was fixed in this study, but study 32 had already shown the day arm (open-price version) with a TDA half ahead of the PCA half (5.63 against 5.39). So this is not a fully blind test. The clean day arm itself was chosen in study 32 for tradability (no open price), not for its TDA result.
- **Combining.** Equal risk and equal dollars give the same Sharpe within noise (4.46 and 4.51). Neither was tuned further.
- **Costs.** The combined book earns slightly more per dollar traded than the night book alone. But the day arm's entry (10:00–10:30) comes before spreads have fully narrowed, and that was not measured.

Results: [report.json](results/s33_day_night/report.json), [daily_returns.csv](results/s33_day_night/daily_returns.csv).

## 34. Does the day arm depend on its exact times? (`s34_day_arm_checks`)

**Data.** From this study on, the data runs to December 2, 2026 (`equity_daily_expanded_2016_2026-12-02`, intraday bars to December 2, SEC earnings times retrieved December 3). The full daily history was re-pulled:

- every audit check passed;
- 5 earlier raw bars were corrected by the vendor;
- the study 26 and 33 numbers reproduce (night 3.86 / 5.13, day arm 3.06).

Unseen days are now November 10 – December 1 (15 trading days; December 2's night needs December 3's open).

**Design fixed before results.** Four versions of the day arm, all with the same construction:

| Version | Signal: move from yesterday's close to… | Entry (average price) | Exit |
|---|---|---|---|
| A, baseline (study 33) | 10:00 | 10:00–10:30 | 3:50 |
| B | 10:30 | 10:30–11:00 | 3:50 |
| C | 10:00 | 10:00–10:30 | 3:30 |
| D | 10:30 | 10:30–11:00 | 3:30 |

Before costs; scored 2017 – Nov 9.

| Version | Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | TDA + PCA minus PCA only (Bonferroni, 4 tests) | Night (ten-minute) + day | Unseen: bps a day (days up) |
|---|---:|---:|---:|---:|---:|---:|
| **A baseline** | **3.06 (2.38 to 3.79)** | 3.25 / 2.56 | 1.79 | **+0.48 (0.10 to 0.89)** | **4.47 (+0.61, 0.11 to 1.27)** | 3.6 (11 of 15) |
| B later signal | 2.59 (1.74 to 3.48) | 3.00 / 1.55 | 1.36 | +0.56 (0.10 to 0.96) | 4.12 (+0.26, −0.35 to 0.94) | 5.4 (13 of 15) |
| C earlier exit | 2.85 (2.16 to 3.61) | 2.74 / 3.17 | 1.63 | +0.47 (0.12 to 0.85) | 4.31 (+0.45, −0.06 to 1.05) | 3.2 (13 of 15) |
| D both | 2.26 (1.37 to 3.10) | 2.34 / 2.04 | 1.16 | +0.57 (0.13 to 0.95) | 3.90 (+0.04, −0.56 to 0.73) | 4.8 (12 of 15) |

In the combined book, TDA + PCA beats PCA only by +0.35 to +0.39 in every version (one-sided p 0.008 to 0.035).

**What it means.**

- **The day arm is not a knife-edge on its times.** Every version is clearly profitable before costs.
- **But its edge sits early in the morning.** Waiting 30 minutes to read the signal costs 0.47 (from 2024 on, 2.56 → 1.55). Exiting at 3:30 instead of 3:50 costs a little overall and helps from 2024 on.
- **TDA's advantage over PCA in the day arm holds in all four versions,** each with a Bonferroni interval above zero. This is the most robust TDA result in the trading work.
- **Only the baseline clearly improves the night book.** The later-signal versions correlate more with the night book (0.16–0.17 against 0.10).
- **The 15 unseen days are positive for every version,** and the night book made 1.7 bps a day (ten-minute) and 2.4 (fast), against 1.6 and 2.0 expected.

Results: [report.json](results/s34_day_arm_checks/report.json), [daily_returns.csv](results/s34_day_arm_checks/daily_returns.csv).

## 35. What the day and night arms pay to trade (`s35_day_night_costs`)

**Question.** Does the day arm survive the bid-ask spread, and what does the night book earn after it? Study 12 measured spreads only at 3:50, and only for the original book.

**Data.** `market_data/download_equity_spreads.py` pulled Alpaca's consolidated feed: all US exchanges, the national best bid and offer.

- **Sample:** every 5th trading day, January 3, 2017 – November 30, 2026 (499 days), for all 200 stocks and SPY.
- **Moments:** 10:00, 10:15, 10:30, 3:45 and 3:50.
- **Quoted spread:** from the quotes in the 6 seconds before each moment.
- **Effective half-spread:** what trades actually paid. Take the round-lot regular trades in the 5 seconds before each moment, and measure each one's distance from the midpoint standing when it printed, averaged by size.
- Each stock's median for each calendar quarter is applied to every day of that quarter, as in study 12.

| Median stock, bps | 10:00 | 10:15 | 10:30 | 3:45 | 3:50 |
|---|---:|---:|---:|---:|---:|
| Quoted half-spread | 3.2 | 2.6 | 2.4 | 1.2 | 1.2 |
| Effective half-spread | 1.2 | 0.9 | 0.8 | 0.5 | 0.6 |
| Share of volume printed strictly inside the quote | 60% | 60% | 61% | 50% | 50% |

Weighted by the books' positions (the stocks they actually hold):

| Position-weighted, bps | Quoted half-spread | Effective half-spread |
|---|---:|---:|
| Day arm's entry, 10:00–10:30 | 3.5 | 1.6 |
| Night book's entry, 3:40–3:50 | 1.5 | 0.7 |

**Quoted spreads widened; what trades paid did not.**

| Half-spread, median stock, bps | 2017 | 2020 | 2023 | 2026 |
|---|---:|---:|---:|---:|
| Quoted, 10:00 | 1.9 | 3.4 | 3.2 | 5.4 |
| Quoted, 3:50 | 0.8 | 1.6 | 1.2 | 1.8 |
| Effective, 10:00 | 1.0 | 1.4 | 1.1 | 1.2 |
| Effective, 3:50 | 0.6 | 0.9 | 0.5 | 0.5 |

- I checked the raw feed because this looked wrong. It is the national best bid and offer: one quote pairs the best bid on one exchange with the best ask on another.
- **JPM in the minute before 3:50:**
  - On June 3, 2019, the spread was 1 cent 81% of the time.
  - On November 30, 2026, it was 4–7 cents most of the time. Better offers flashed for a millisecond and were taken, and trades printed inside the quote.
- Share of stocks with a 1-cent spread at 3:50: 69% in 2017, 16% in 2026.
- I don't know why the quotes widened.

**Costs charged.**

| Trade | Dollars traded | Price paid |
|---|---|---|
| Day arm's entry, 10:00–10:30 | the day arm's holdings | morning half-spread (mean of 10:00, 10:15, 10:30) |
| Handover, 3:40–3:50 | night book minus day arm (netted) | late half-spread (mean of 3:45 and 3:50; the fast night book uses 3:50) |
| Night book's exit, next open | the night book's holdings | opening auction: no spread |

- The SEC fee is 0.206 bps of dollars sold (the 2026 rate).
- Three ways of filling:
  - half the quoted spread (crossing the market);
  - the effective half-spread;
  - the midpoint (fee only).
- Books are built as in studies 33–34.
- **Added after the first full run had been seen:**
  - the closing-auction version of the night book (study 12's version B on the current book), which pays only the fee;
  - four paired tests.

| Net Sharpe, 2017 – Nov 9 (95% interval) | Before costs | Crossing the quoted spread | Effective spread | Midpoint |
|---|---:|---:|---:|---:|
| **Night, fast (3:50)** | 5.13 | 0.64 (−0.32 to 1.49) | **2.68 (1.91 to 3.49)** | 4.61 |
| Night, ten minutes (3:40–3:50) | 3.86 | −0.39 (−1.29 to 0.34) | 1.60 (0.95 to 2.36) | 3.36 |
| Day arm | 3.06 | −5.88 | −1.27 (−2.30 to −0.36) | 2.70 |
| Night ten minutes + day | 4.47 | −2.68 | 0.97 (0.24 to 1.63) | 4.00 |
| Night fast + day | 5.42 | −2.17 | 1.66 (0.90 to 2.40) | 4.93 |

| Closing auction in, opening auction out (fee only) | Before costs | Net Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | Return a year at 10x | Break-even fee |
|---|---:|---:|---:|---:|---:|---:|
| **Signal at 3:50** | 2.54 | **1.97 (1.05 to 2.88)** | 2.10 / 1.63 | 0.71 | 18% | 0.33¢ |
| Signal at 3:40 | 1.71 | 1.17 (0.38 to 2.10) | 1.19 / 1.11 | 0.44 | 11% | 0.21¢ |

For comparison, night fast at the effective spread: 2.81 / 2.34, 1.04 bps a day, 26%, break-even 0.49¢.

| Paired test, 2017 – Nov 9 | Difference (95% interval) | Bonferroni, 4 tests |
|---|---:|---:|
| Adding the day arm, ten-minute night, effective spread | −0.63 (−1.36 to −0.10) | −1.53 to 0.07 |
| Adding the day arm, fast night, effective spread | −1.03 (−1.66 to −0.49) | −1.82 to −0.33 |
| Night fast at 3:50 (effective spread) minus closing auction | +0.72 (0.26 to 1.16) | 0.13 to 1.24 |
| Night fast at 3:50 (crossing the quoted spread) minus closing auction | −1.33 (−1.99 to −0.68) | −2.14 to −0.51 |

**What it means.**

- **The day arm does not survive the spread.**
  - Its entry comes at the most expensive time of day. Even at what typical trades paid, it costs 1.6 bps against an edge of 1.8 bps a day.
  - Adding it lowers the night book's net Sharpe at both timings. At the fast timing this is certain even after the Bonferroni correction.
  - It works only for a trader who fills at about the midpoint, such as a market maker already quoting these stocks.
  - A free exit would not save it. If its 3:50 exit were folded into a closing-auction order, the morning entry and the fee alone would still leave about 0 bps a day (arithmetic, not run as a book).
- **The night book survives, in two ways.**
  - **Auctions at both ends:** no spread at all. Net 1.97, twice the original book's 0.97 (study 12), and 18% a year at 10x before financing.
    - On NYSE, closing-auction orders are due by 3:50, so the 3:50 signal must be computed and sent at once.
    - A 3:40 signal leaves ten minutes and keeps 1.17.
  - **The open market at 3:50:** better than the auctions (+0.72, certain) if fills cost what typical trades paid. Worse (−1.33, certain) if every order crosses the full quoted spread.
  - Half of the volume at 3:50 prints inside the quote, so careful execution has room. Whether this book's orders would get those prices is what a forward test would show.
- **Spreads widened, but trading costs did not rise.** In recent years the quoted spread overstates what trading costs. That is why crossing it looks so bad from 2024 on (night fast 1.31 before 2024, −1.07 from 2024).
- **Not included:**
  - **Price impact.** At $100M gross, the median position is 0.8% of the stock's trading from 3:50 to 4:00 (study 26). The closing auction's depth was not measured.
  - **Financing.**
  - **Who trades inside the quote.** Some of those trades are retail orders filled inside the quote by wholesalers, which an institution cannot get. So the effective spread is a middle estimate, not a promise.

Results: [report.json](results/s35_day_night_costs/report.json), [daily_net_returns.csv](results/s35_day_night_costs/daily_net_returns.csv), [spreads_by_year.csv](results/s35_day_night_costs/spreads_by_year.csv).

## 36. The day and the night, piece by piece (`s36_day_night_pieces`)

**Question.** The book sells in the opening auction, but every result so far used the daily bar's "open". Is that the auction price? And when, between 3:50 pm and the next open, does the night book earn its money?

**Data** (`market_data/datasets/equity_extended_hours_2017_2026-12-04`, `equity_night_quotes_2017_2026-12-04`):

- **Official auction prints**, every trading day. The official open is the largest opening-auction print.
- **30-minute bars** after the close and before the open; Blue Ocean overnight bars (8 pm – 4 am, from late 2024).
- **Quote midpoints** at 4:30 pm, 8 pm, 4 am, 8 am and just before the open, on every 5th night. After-hours trades hit one side of a wide spread, so the last trade alone can mislead.

**The daily open is often not the auction.**

- **How often it matches:** the official open was found for 99.5–100% of stock-days, 97–100% of them on the listing exchange. It equals the daily open on only 54–73% of stock-days.
- **How far apart:** the mean gap is 5–11 bps, and the match is worst in 2026 (54%, 11 bps).
- **The close is fine:** the official close equals the daily close on 99.6% of stock-days.

**Night books, official minus daily open** (pre-set test A, Bonferroni 3):

| Timing | Daily open | Official open | Difference (95% interval) |
|---|---:|---:|---:|
| Fast (3:50) | 5.39 | 4.77 | −0.62 (−0.83 to −0.43) |
| Ten-minute | 4.19 | 3.64 | −0.55 (−0.80 to −0.36) |
| Closing auction | 2.72 | 2.10 | −0.62 (−0.83 to −0.43) |

The daily open was better for the book every year: by 0.1–0.2 bps a day through 2023, and by 0.35–0.4 from 2024.

**TDA + PCA against PCA only at the official open** (pre-set test B, Bonferroni 3):

- fast +0.39 (0.05 to 0.72), one-sided p = 0.014;
- ten-minute +0.28 (−0.04 to 0.63), p = 0.039;
- closing auction +0.12 (−0.21 to 0.43).

None clears the 3-test correction on its own. Study 37's table repeats the fast comparison as one of its rows.

**Where the night earns** (fast book; bps a day; trade prices; the pieces add up exactly to the trade):

| Piece | 2017–19 | 2020–22 | 2023 – Nov 9, 2026 |
|---|---:|---:|---:|
| 3:50 → close | 0.54 | 1.53 | 1.15 |
| close → 8 pm | 0.88 | 1.20 | 1.84 |
| 8 pm → 8 am | −0.28 | −0.24 | −0.83 |
| 8 am → last trade before 9:30 | 0.08 | 0.63 | −0.45 |
| opening auction | 0.39 | −0.36 | −0.47 |
| **Total** | **1.61** | **2.77** | **1.24** |

![Night path](results/s36_day_night_pieces/night_path.png)

**At quote midpoints** (every 5th night; 95% intervals):

- **After the close:** the gain from the close to 4:30 pm is real: +1.12 bps (0.84 to 1.42) over all seen nights, and +1.62 from 2023.
- **Overnight:** from 8 pm to the pre-open the midpoints move little.
- **The opening auction gives some back** in every period: −1.05 bps (−1.48 to −0.61) against the last pre-open midpoint. Pre-open quotes are wide (37 bps half-spread, weighted by position), so this measurement is rough. But it points the same way as the daily-open gap: just before the open, prices still show more of the reversal than the auction keeps.

**Leaving early does not pay.** Exiting the closing-auction book at 4:30 pm, 8 pm, 8 am or just before the open would gain 1–2 bps at the midpoint. Crossing night spreads of 20–45 bps (half-spread, weighted by position) would cost far more.

**From 2023 the close-to-open book earns almost nothing before costs:** 0.09 bps a day, Sharpe 0.27 (−1.15 to 1.48). The fast book still earns 1.24 bps a day, almost all of it from 3:50 to the close and just after.

**The day arm** (study 35's version; descriptive):

- **Its gain sits early:** 0.69 of its 1.75 bps a day comes in the first half hour after entry.
- **Its signal, split into pieces and each traded alone** (TDA + PCA):
  - first half hour (open → 10:00): 2.99;
  - overnight and pre-market: 0.81;
  - opening auction: 0.32;
  - after hours: −0.49;
  - the whole move: 3.06.
- **So it mostly bets against the first half hour of trading.**

Results: [report.json](results/s36_day_night_pieces/report.json), [daily_returns.csv](results/s36_day_night_pieces/daily_returns.csv), [night_path.png](results/s36_day_night_pieces/night_path.png), [day_path.png](results/s36_day_night_pieces/day_path.png).

## 37. Every TDA claim again, at the official open, and a data fix (`s37_claims_official_open`)

**Question.** Does selling at the official open change any claim about TDA? Each row of the "How certain is TDA's contribution?" table was computed twice, with identical holdings: once at the daily open and once at the official open.

**Data fix found on the way.** One row (TDA vs. plain clustering) had moved by 0.2 since November 27. The cause was RTX on April 2, 2020: the vendor's adjusted prices show the Carrier and Otis spin-off as a fake −71% night. The plain-groups book and the recommended book held different RTX positions that night.

- **Other fake moves:** a screen of all 82 stock-nights where the adjustment factor changes by more than 3% found more, e.g. TT −12%, MMM +7%, WDC +12%, TDG +6%. Splits are correct.
- **The rule** (`tdaeq.data.corporate_actions`): no stock is held through such a night (night book and day arm), and that day's return is replaced by SPY's in the history.
- **Effect on the recommended book at the daily open:** 5.09 → 5.39. Any cutoff from 2% to 10% gives the same 5.39, and the RTX night alone gives 5.37.

**Result.** Every row moved by at most 0.21 between the two opens. All books lose about the same amount, so every conclusion stands (the top table now uses the official column).

**Two rows changed with the data fix:**

- TDA vs. PCA alone went from "PCA better" (−0.81) to a tie (−0.35, −1.05 to 0.31).
- The 50% TDA share over PCA went from uncertain (+0.23) to certain (+0.39, 0.05 to 0.72).

Results: [report.json](results/s37_claims_official_open/report.json), [daily_returns.csv](results/s37_claims_official_open/daily_returns.csv).

## 38. H1 rings, stock by stock (`s38_rings`)

**Question.** Studies 7 and 27 used only market-wide ring totals, which mostly mirror the average correlation. Here every ring is traced to its stocks. A stock on a ring is pulled towards neighbours that are not linked to each other. One H0 group can hedge only one of those directions, while principal components can hedge both. So are ring stocks hedged worse by the TDA groups?

**Method.**

- **Which rings count:** every day, the H1 rings of the same 252-day SPY-removed correlation distances the groups use. A ring counts if it lasts longer than any ring in 20 scrambled copies that keep each stock's link to SPY and to its sector (study 1's market-plus-sectors ceiling, refreshed every 21 days).
- **Each ring's stocks:** one loop that forms it, traced through the links (`tdaeq.topology.rings`).

**What the rings are.**

- **How many:** 2.8 a day (none on 8% of days), with about 20 stocks on them (10% of tradable stocks). A loop has a median of 8 stocks.
- **How tight:** they close at a correlation of about 0.32 (10th–90th percentile 0.26–0.41) and last only 1.16 times the ceiling. They are loose loops through a median of 5 groups and 3 sectors, not tight clusters.
- **How stable:** day to day the set of ring stocks overlaps 75%; a month apart, 30%; a year apart (no shared data), 7% (Astra's check).
- **Not just the components:** against a pure-noise ceiling (each stock's history shuffled), there are 9.4 rings with SPY removed and 13.8 with 15 principal components also removed. These count rings in two different diagrams. So ring-like structure remains after the components, but this does not show that the same rings, or the same stocks, do (Astra's review).
- **Most often on a ring:** industrials and diversified names (ITW, TEL, WM, GD, PH, CAT), plus a utility (DUK) and chip makers (MPWR, ADI).

![Rings on December 3, 2026](results/s38_rings/rings_map.png)

**Mechanism.** Each stock's overnight move is compared with two hedges: its group's other members, and a fit on SPY beta and 15 components made without the stock itself. Both hedges weight stocks by 1/variance, and each stock's leftover error is then divided by its volatility. Over all grouped stocks, the group leaves 20% more unexplained variance than the components; for ring stocks it leaves 31% more. The difference is +0.11 (0.01 to 0.20): in the predicted direction, and just certain. The first version scaled the stock's move by its volatility but fitted the components on unscaled returns (found by Astra). It gave 12% and 20%, a difference of +0.08 (−0.00 to 0.16). Study 43 asks whether this gap is more than plain measures already explain. It is not.

**The book** (pre-set test). Ring stocks were left out of the TDA half; the PCA half still trades them.

| Ring stocks left out of the TDA half, minus the recommended book | Difference (95% interval) |
|---|---:|
| Fast (primary test) | −0.09 (−0.24 to 0.06) |
| Ten-minute | −0.16 (−0.37 to 0.07, Bonferroni) |
| Closing auction | −0.04 (−0.21 to 0.13, Bonferroni) |

**What it means.** The rings are a real shape in the correlations, and the stocks on them are a little harder for a group to hedge, but not enough to matter. Taking them out of the TDA half removes more signal than risk. They hold only 11% of the book's dollars.

Results: [report.json](results/s38_rings/report.json), [components_check.csv](results/s38_rings/components_check.csv), [rings_map.png](results/s38_rings/rings_map.png).

## 39. Groups from other pieces of the return (`s39_group_pieces`)

**Question.** The groups come from close-to-close returns. But the book holds overnight, it bets against the late move, and its PCA half already hedges 15 components. Would TDA groups built from one of those pieces be a better map?

**Method.** The same TDA groups, rebuilt daily from 252 days of one piece (SPY's matching piece removed):

- the overnight move;
- the late move (the signal itself);
- returns after removing 15 principal components.

Each variant replaces the daily groups in the blend, and is compared on the days every variant exists (from December 2017).

**Result** (fast timing; pre-set tests, Bonferroni 3):

| TDA groups built from | Half alone | Blend | Blend minus daily groups (Bonferroni interval) |
|---|---:|---:|---:|
| Daily returns (recommended) | 4.09 | 4.75 | |
| Overnight moves | 3.09 | 4.10 | −0.66 (−1.11 to −0.17) |
| Late moves | 3.40 | 4.34 | −0.42 (−0.72 to −0.06) |
| Returns after 15 components | 2.36 | 3.72 | −1.03 (−1.59 to −0.52) |

The same order holds at the ten-minute timing.

**Why the alternatives are worse:**

- **They don't keep the same pairs:** they keep only 35–65% of the daily groups' same-group pairs.
- **What's left after the components is mostly noise:** its groups are small (largest median 7) and keep only 35% of the pairs.
- **Probably also noise:** a single piece of the day is a weaker record of who moves with whom than the whole day's return, so a year of it identifies peers less well. This is a guess, not tested.

Results: [report.json](results/s39_group_pieces/report.json), [daily_returns.csv](results/s39_group_pieces/daily_returns.csv).

## 40. Heavy-flow days (`s40_flow_days`)

**Question.** The usual explanation of the late-day reversal is temporary pressure from large orders that must be done by the close. On some days that pressure is known in advance to be heavy: month-ends, monthly options expiry, quarterly index expiry and rebalancing, and the Russell reconstitution. Is the reversal stronger on those days? This needs only the calendar, no new data.

**Result** (recommended book, fast timing, official open):

| Kind of day | Days | bps a day | Minus ordinary days (Bonferroni interval) | 3:50 → close / close → open |
|---|---:|---:|---:|---:|
| Ordinary | 2,217 | 1.73 | | 1.07 / 0.66 |
| Month-end | 117 | 2.56 | +0.83 (−0.36 to 2.04) | 1.27 / 1.29 |
| Monthly options expiry | 78 | 1.69 | −0.04 (−1.75 to 1.54) | 1.05 / 0.64 |
| **Quarterly expiry / index changes** | **39** | **5.09** | **+3.36 (1.20 to 5.73)** | 1.74 / 3.35 |
| Russell reconstitution (reported only) | 10 | 2.63 | | 0.04 / 2.59 |

- **Quarterly days:** the extra gain comes almost all after the close, and the day's risk is the same as usual. This fits index-rebalancing orders pushing the closing auction price, and the push fading overnight. Astra's check (study 42) compared each quarterly day with the nearest ordinary day of the same weekday on either side, instead of with all ordinary days. That gives +3.9 (−0.4 to 8.6): the same direction, but the interval now includes zero.
- **Sizing on it barely helps:** the pre-set rule (double size on month-ends and quarterly days) gives 4.87 against 4.77, +0.11 (−0.02 to 0.21), not certain. Quarterly days are too rare to move a whole year.

Results: [report.json](results/s40_flow_days/report.json), [daily_returns.csv](results/s40_flow_days/daily_returns.csv).

## 41. The headline numbers on the final data (`s41_headline`)

Study 26's book and scoring, study 35's cost method and the gain ladder of studies 21–27, recomputed on data to December 4. The book is sold at the official open, and never held through split or spin-off nights. No new design. These are the numbers in the top block of this file.

Added after Astra's review (study 42):

- **The worked timing.** The 3:50 signal, filled at the average traded price from 3:50 to 4:00, which is the last ten minutes before the closing auction (cached from the 1-minute bars). It scores 4.57, against 4.77 when filled at the 3:50 price: 0.16 bps a day less. Reading the signal at 3:40 costs far more (−1.13). So the old "ten-minute" version lost its edge mainly by reading an older signal, not by filling more slowly.
- **TDA + PCA against PCA alone at that timing:** +0.22 before costs, +0.06 after the effective spread. Neither is certain.
- **Earnings calendars** that could have been built at the time: each stock's earnings night from last year, moved forward 364 days, plus or minus 0, 1, 2 or 5 trading days. The table is in the top block. With no window, only 49% of reporters are caught; ±1 day catches 63% and recovers about half the gain.

Results: [report.json](results/s41_headline/report.json), [daily_returns.csv](results/s41_headline/daily_returns.csv).

## 42. An independent review (`s42_independent_review`, by Astra)

**What it is.** Another agent (Astra) re-derived the main claims from the code and data, without changing the design. Its write-up is [README.md](results/s42_independent_review/README.md); the audit summary is [ASTRA_AUDIT.md](ASTRA_AUDIT.md). Every number below was checked against the saved files, and the trading numbers were reproduced independently by study 41.

**Confirmed.** Astra rebuilt the 3:50 holdings and matched studies 37 and 41's daily returns to within 10⁻¹² per dollar.

**Corrected.**

- **Study 2's peer comparison** scored the rivals on different stocks from TDA. On identical stocks TDA peers are slightly better than plain clustering (section 2, finding 2).
- **Study 27's text** said its sizing measures used 252 days; the code reads study 7's 120-day measures. The result (no help) stands, at 120 days.
- **Study 38's mechanism test** scaled each stock's return by its volatility but fitted the components on raw returns. It is re-run with both on the same scale (section 38).
- **Study 38's components check** counts rings in two different diagrams; the wording is corrected (section 38).

**New measurements.**

- **Worked fills** (study 41 repeats them): 4.57 before costs, 1.95 after the effective spread. Plain groups + PCA give 4.38 / 1.82, and PCA alone 4.34 / 1.89.
- **The blend mainly buys steadier returns.** TDA + PCA and PCA alone earn almost the same per day (1.82 and 1.83 bps). The blend's day-to-day swings are smaller (6.1 against 6.6 bps).
- **Earnings.** The filter uses SEC filing times known only after the event. Astra's calendar, last year's night ±7 calendar days, catches 92% of reporters but leaves out 17% of stock-nights. It scores 3.99 before costs and 1.70 after, against 4.57 / 1.95. Alphabet's filings reached GOOG but not GOOGL. Fixing that adds 40 stock-nights and changes the Sharpe by 0.002.
- **Opening-auction capacity.** At $100M gross, each exit order was compared with that stock's opening-auction print:
  - median 6.9% of the print; 95th percentile 66%;
  - orders above 10% of their print carry 65% of the dollars; orders above the whole print, 5.9%.
  - Counting only prints on the listing exchange from 2024 gives a 95th percentile of 41%.
  - These are the trades that actually happened, so they show the scale of the problem, not the price a larger order would get.
- **Quarterly days (study 40) against matched ordinary days** (the nearest same-weekday day on either side): +3.9 bps (−0.4 to 8.6). The direction holds, but the interval now includes zero.
- **The unseen 17 days.** November 20 gave 17.2 of the fast book's 17.9 bps.
- **Timing.** NYSE's usual cutoff for closing-auction orders is 3:50 pm, the moment the fast signal is ready. So "closing auction in, 3:50 signal" may not be possible on NYSE stocks; the 3:40 signal leaves time.

**Suggested next.** Make peer quality, reported with coverage, the main TDA result, and test it on a stock list chosen without hindsight. Test whether H1 rings forecast hedge error (study 43).

Results: [README.md](results/s42_independent_review/README.md), [diagnostics.json](results/s42_independent_review/diagnostics.json), [paired.csv](results/s42_independent_review/paired.csv), [performance.csv](results/s42_independent_review/performance.csv).

## 43. Do H1 rings forecast which stocks their peers will hedge badly? (`s43_ring_hedge_forecast`)

**Question.** Study 38 found that stocks on rings are hedged a little worse by their group (+9% against the components, just certain). A stock on a ring sits between groups, so there is a plain explanation: it may be about as close to a second group as to its own. Does the ring flag help forecast a stock's future hedge error once that plain explanation is in the model? Proposed by Astra.

**Why this is the right test for H1.** A small example (Astra's) shows what H1 can see that a correlation summary cannot. Take four stocks where four pairs have correlation 0.4 and two have 0. If the strong pairs form a square A–B–C–D–A, there is a hole, and H1 has a bar. If the same four strong pairs form a triangle B–C–D plus a link A–B, the triangle fills at once and there is no bar. The correlations, and so their average, are identical. H1 records which links fit together. Whether that helps a stock-level forecast is a question a plain model can lose to.

**Method** (design fixed before results; formation dates every 5th day, 2017 – November 9, 2026).

- **A. Are the traced loops really the rings?** Ripser gives, for each ring, a set of links (its cocycle). A loop goes around the ring's hole if it crosses that set an odd number of times. Two loops per ring are checked: study 38's (shortest by distance) and an alternative (shortest by number of links).
- **B. Are the flags stable?** On ten dates, the 252 days behind the date are resampled in 10-day blocks (all stocks together, 20 times) and the rings recomputed.
- **C. The forecast (one test).**
  - **Outcome:** the log of a stock's mean squared hedge error over the next 20 days, scaled by its past variance. The hedge is the average of its group's other members.
  - **Plain model (least squares):** past volatility, group size, past hedge error, correlation with its own group, and highest correlation with any other group.
  - **Ring model:** the same plus the ring flag.
  - **Scoring:** fitted on outcomes ending before 2024, scored from 2024 on (19,486 stock-dates). The interval resamples blocks of 12 formation dates.

| Result | Value |
|---|---:|
| Loops that go around their ring (study 38's / alternative) | 99.9% / 99.9% |
| Overlap between the two loops' stock lists | 74% (identical lists 32%) |
| Ring stocks flagged again in a resampled window | 45%, against 21% for any stock |
| Ring stocks' future hedge error, compared with other grouped stocks (no model) | 14% higher |
| Plain model, share of the outcome explained from 2024 | 43% |
| **Forecast error removed by adding the ring flag** | **0.02% (−0.03% to 0.08%)** |
| The same with the alternative loop / only checked loops | 0.02% / 0.02%, not certain |

**What it means.** The loops are correct pictures of the rings. Which stocks they name depends partly on the loop chosen and on the sample, though ring stocks come back about twice as often as chance. Ring stocks do hedge worse, by 14%. But the plain model already accounts for this. Inside it, the ring flag's own effect is +1.7% (−3.6% to +5.8%). Ring stocks are a little closer to another group (0.42 against 0.40) and a little less close to their own (0.61 against 0.62), and they hedged worse in the past too. H1 here finds a real shape, but the forecasting information is already in ordinary measures.

**Not tested: a whole-diagram version.** Astra also suggested comparing H1 diagrams five days apart (Wasserstein distance) as a market-wide forecast of worse hedging. Astra advised trying it only after this stock-level test, which failed. Studies 7 and 27 already found diagram-level measures no better than plain ones. It was therefore skipped.

Results: [report.json](results/s43_ring_hedge_forecast/report.json).

## 44. How often are stocks peers, how long do groups and rings last, and what does a long bar mean? (`s44_peer_lifetimes`)

**Question.** Make the TDA structure explainable. Which stocks are peers almost always, and which almost never? How long do the groups and the H1 rings last in calendar time? In the persistence diagram, a group or ring with a long bar is the "persistent" kind. Does a long bar also mean it lasts in time? Study 27 already tried trading on group stability and tightness (no gain), so this study has no trading test.

**Method** (design fixed before results; daily TDA groups and study 38's rings, 2017 – November 9, 2026).

- **How often two stocks are peers:** for every pair, the share of days they are in the same group.
- **A group's bar.** In the H0 tree, each TDA group is one branch. Its bar runs from the distance at which all its members are linked to the distance at which it joins another group. A long bar means the members are much closer to each other than to anyone else. In correlation terms, the median group is fully linked at 0.55 and joins another group at 0.44.
- **Lasting:** a group with mostly the same members (at least half its stocks in common) exists 1 to 252 traded days later. At 252 days the two correlation windows share no data.
- **The test:** does the bar improve a forecast of next-month peer correlation beyond the group's tightness (average correlation inside it) and size? It is fitted before 2024 and scored from 2024 on. GOOG/GOOGL, one company, is left out.

**How often stocks are peers.**

- Of 19,701 pairs, 1,960 (10%) are ever peers. Of those, 72% are peers on fewer than 10% of days. Only 54 pairs are peers on 80% or more of days.
- **The lasting pairs are textbook twins**, all within one sector ([figure](results/s44_peer_lifetimes/lasting_peer_families.png)):
  - groups: the big banks (BAC, C, JPM, WFC), oil producers (COP, CVX, EOG, XOM), utilities (AEP, DUK, SO), insurance brokers (AJG, AON, MRSH), chip equipment (AMAT, KLAC, LRCX), health insurers (CI, ELV, UNH), railroads (CSX, NSC, UNP), defence (GD, LMT, NOC), refiners (MPC, PSX, VLO) and regional banks (PNC, TFC, USB);
  - pairs: MA/V, HD/LOW, T/VZ, UPS/FDX, GS/MS, CDNS/SNPS, MCO/SPGI and others.
- **Industry codes:** three quarters of the lasting pairs share a 4-digit SEC industry code, against 1.5% of all pairs. Where they do not, the codes are the odd ones out: chip equipment, defence, CL/PG and UPS/FDX are each split across SEC codes, though plainly the same business.
- **Stocks that almost never have a peer:** MNST (3% of days), MRNA, INTC, MSI, CTAS (7–8%), TSLA (10%), AAPL (12%), GM (13%). Stocks that always have one include KLAC, PSX, CSX, SO, DUK, SNPS, ELV and EQIX. On a typical day a stock has a peer 69% of the time.

**How long the structure lasts** ([figure](results/s44_peer_lifetimes/how_long_it_lasts.png)). Share still there k traded days later:

| | 1 day | 1 week | 1 month | 1 quarter | 6 months | 1 year |
|---|---:|---:|---:|---:|---:|---:|
| Peer pairs (chance: 1.2%) | 97% | 93% | 85% | 73% | 62% | 49% |
| Groups, longest-bar third | 99.9% | 99% | 99% | 98% | 96% | 92% |
| Groups, shortest-bar third | 97% | 93% | 85% | 74% | 64% | 53% |
| H1 rings | 81% | 59% | 30% | 7% | 0.4% | 0.1% |

Followed day to day, the median ring lasts 2 days and only 5% last a month or more. The longest lasted 92 days (May–September 2025: GD, GE, HWM, ITW, TDG and PNC).

**Does a long bar mean a lasting group, beyond being tight?** Share of a group's pairs in one group again a year later:

| Groups, by tightness | Short bar | Middle | Long bar |
|---|---:|---:|---:|
| Loosest third | 30% | 38% | 57% |
| Middle third | 54% | 71% | 90% |
| Tightest third | 69% | 90% | 99% |

- **Yes, for lasting.** At every level of tightness, a longer bar means a group that lasts. After removing what tightness and size explain, the bar's rank correlation with lasting is positive in all 9 years (0.08 to 0.30). From 2024, adding the bar cuts the error of a forecast of lasting by 3.3%. The one-year outcomes overlap too much for a reliable interval.
- **Why it should:** a point far from the diagonal cannot be wiped out by a small change in the data (the stability theorem of persistent homology), and a new year of data is such a change. This is also why HDBSCAN, which chooses groups by their bars, beat cutting the tree at one height (study 30).
- **No, for next month's hedge.** The bar does not improve the forecast of how well members move together over the next 20 days: 0.05% less error (−0.13% to 0.23%; tightness and size alone explain 39%). In the loosest and tightest thirds, long-bar groups do score a little higher (0.46 against 0.41; 0.75 against 0.70), but not in the middle third, and out of sample the gain is not certain.
- **The same holds for rings.** A ring's bar predicts that it is still there a month later better than how tight its loop is (rank correlation 0.24 against 0.16). For groups the numbers are 0.23 against 0.15.

**Established against new peers.** Take pairs that are peers today, and split them by how often they were peers over the past year:

| Peers over the past year | Pairs | Correlation now | Next 20 days | In one group a year later |
|---|---:|---:|---:|---:|
| New (under 20% of days) | 16,596 | 0.39 | 0.37 | 21% |
| 20–50% | 16,454 | 0.46 | 0.43 | 28% |
| 50–80% | 15,866 | 0.50 | 0.48 | 41% |
| Established (over 80%) | 47,094 | 0.61 | 0.59 | 68% |

Much of this is current correlation. But among the most correlated third of pairs, established pairs are still more often together a year later (82% against 53%) and correlate a little more next month (0.70 against 0.61). Not tested.

**What the rings run through.** Industrials appear on rings 1.6 times as often as their share of stocks, utilities 1.4 times and tech 1.2 times. Energy (0.5) and communication (0.5) are rare. The commonest ring passes through industrials and tech (6% of rings). One guess, not tested: diversified industrials are moderately linked to many groups without belonging to one, which is what a ring needs. Energy stocks sit in tight groups.

**What it means.** The persistence diagram has a plain reading here. A long bar means a structure that lasts, and the long-lived peers are real business twins. A short bar, or a ring, is structure that comes and goes within weeks. For hedging next month, tightness matters and longevity adds nothing. That is consistent with study 27, where weighting by group stability did not help the book.

![The persistence diagram on December 3, 2026, named](results/s44_peer_lifetimes/persistence_diagram_named.png)

Results: [report.json](results/s44_peer_lifetimes/report.json), [groups.csv](results/s44_peer_lifetimes/groups.csv), [lasting_peer_families.png](results/s44_peer_lifetimes/lasting_peer_families.png), [how_long_it_lasts.png](results/s44_peer_lifetimes/how_long_it_lasts.png), [persistence_diagram_named.png](results/s44_peer_lifetimes/persistence_diagram_named.png).

## 45. The day arm on the final data, and do H1 rings predict when the reversal fails? (`s45_day_arm_and_rings`)

**Questions.** (1) Where does the day arm stand on the final data, before costs? (2) Do H1 rings mark the nights, or days, on which the late move does not reverse?

**Part A, the day arm** (before costs; study 36's daily returns; combined as in studies 33 and 37):

| 2017 – November 9, 2026 | Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | Unseen 17 days |
|---|---:|---:|---:|---:|
| Day arm, TDA + PCA | 3.06 (2.38 to 3.79) | 3.25 / 2.55 | 1.78 | 3.58 |
| Day arm, PCA only | 2.59 (1.92 to 3.36) | 2.80 / 2.10 | 1.65 | 4.26 |
| Night fast, TDA + PCA (study 41) | 4.77 (3.95 to 5.66) | 5.17 / 3.80 | 1.82 | 1.05 |
| **Night fast + day, TDA + PCA** | **5.14 (4.39 to 6.10)** | 5.45 / 4.35 | 3.03 | 3.32 |
| Night fast + day, PCA only | 4.52 (3.86 to 5.42) | 4.94 / 3.49 | 2.91 | 2.93 |
| Night worked + day, TDA + PCA | 5.01 (4.23 to 5.97) | 5.36 / 4.11 | 2.83 | 3.11 |

- **The test repeated from study 33:** in the combined book, TDA + PCA minus PCA only is **+0.62 (0.31 to 0.96)**, certain. In the day arm alone it is +0.46 (0.16 to 0.79).
- **Adding the day arm to the fast night book:** +0.37 (−0.20 to 1.17), not certain. The two correlate only 0.10, but the combination's risk-matching adds noise.

**Part B, rings** (design fixed before results; study 38's significant rings, known before 3:50):

| Test | Rank correlation (interval) | Reading |
|---|---:|---|
| **Primary:** the day's ring count vs. that night's return | +0.06 (0.01 to 0.11) | The opposite of the idea |
| Share of stocks on rings vs. the night's return (Bonferroni 4) | +0.07 (0.01 to 0.13) | The same |
| Change in ring count over 21 days vs. the night's return | +0.02 (−0.03 to 0.08) | Nothing |
| Ring count vs. the day arm's return | +0.05 (−0.02 to 0.11) | Nothing |
| Ring stocks minus other stocks, night return per dollar held | −0.40 bps (−1.86 to 1.26) | Not certain |

| Nights by the day's ring count | Rings | bps a night | Losing nights | Before 2024 / 2024 on, bps |
|---|---:|---:|---:|---:|
| Fewest third | 1.1 | 1.63 | 36% | 1.65 / 1.55 |
| Middle third | 2.7 | 1.56 | 36% | 1.69 / 1.28 |
| Most third | 4.6 | 2.28 | 36% | 2.74 / 1.54 |

- **No.** Nights after ring-heavy days were if anything better, and only before 2024. From 2024, with the most rings, losing nights are slightly more common (41% against 37%), but bps a night are flat. The worst 5% of nights had a few more rings (3.2 against 2.8), a small difference.
- **Why it could not work well:** the rings come from a year of returns and overlap 75% from one day to the next. They describe the long-run shape of the market, not the news of the day, and news is what makes a late move stick. Study 27 found the same for sizing by total ring lifetime (worse, −0.73).

Results: [report.json](results/s45_day_arm_and_rings/report.json), [daily_rings_and_returns.csv](results/s45_day_arm_and_rings/daily_rings_and_returns.csv).

## 46. Rings built from intraday co-movement (`s46_intraday_rings`)

**Question.** The yearly rings change too slowly to see the news of the day (study 45). Built from intraday data instead, do rings mark the stocks, or nights, where the late move does not reverse?

**Construction** (design fixed before results; only ring counts on six dates were looked at first).

- **Data:** 30-minute bars for the whole day and 10-minute bars for the last half hour. One day gives only 12 returns, far too few to correlate 200 stocks.
- **Window:** each day at 3:50, the last 10 trading days, with 12 returns each (10:00 → 10:30, …, 3:00 → 3:30, 3:30 → 3:50): 120 returns.
- **Rings:** SPY is removed, and the same correlation distance is used as everywhere else. A ring counts if it beats the longest ring in 20 copies that keep only each stock's link to SPY and to its sector (study 38's ceiling).
- **Plain measure of the same idea:** a stock's "cross-group pull", its highest intraday correlation with any stock outside its yearly TDA group.

**What the rings are.**

- **How many:** 1.4 a day (none on 28% of days), median 9 stocks, 6% of stocks.
- **A different structure from the yearly rings:** only 15% of their stocks are on a same-day yearly ring.
- **Fast-changing, as intended:** ring stocks overlap 17% from one day to the next, against 75% for yearly rings.
- **Sectors:** spread more evenly than the yearly rings. Real estate, staples, tech and industrials appear 1.1–1.2 times their share; energy and communication about 0.6.

**Tests** (recommended book, fast, official open).

| Test | Result (95% interval) | Reading |
|---|---:|---|
| **Primary:** night return per dollar, ring stocks minus other stocks | +0.34 bps (−1.75 to 2.34) | No difference (2.2 against 1.9 bps) |
| The day's ring count vs. the night's return (Bonferroni 3) | +0.01 (−0.04 to 0.06) | Nothing |
| Ring stocks left out of the book, minus the book (Bonferroni 3) | −0.13 (−0.42 to 0.12) | Does not help |
| The day's ring count vs. the next day arm's return (Bonferroni 3) | +0.01 (−0.05 to 0.06) | Nothing |
| *Plain:* the same number of top cross-group-pull stocks, minus the rest | −1.52 bps (−3.53 to 0.58) | The predicted direction, not certain |
| *Plain, day level:* average intraday correlation vs. the night's return | −0.01 (−0.06 to 0.04) | Nothing |

- **Inside the highest third of cross-group pull,** ring stocks earn −0.13 bps per dollar against 1.59 for the rest. The interval is wide (−5.2 to 1.7 for the gap). In the other two thirds there is no gap.
- **By period:** before 2024 ring stocks earn 1.96 against 2.10 bps per dollar; from 2024, 3.04 against 1.30. On the 17 unseen days they lost (−10.8 bps per dollar), but 17 days of a small subset say little.
- **Rings that overlap a yearly ring** occurred on only 33 days, too few to judge.

**What it means.** Built from intraday data, the rings are a genuinely new, fast-moving structure, and they still carry no information about whether the late move reverses. If anything points that way, it is the plain measure: a stock that has lately moved with stocks outside its own group earns less. That was not the pre-set test and is not certain.

Results: [report.json](results/s46_intraday_rings/report.json), [daily.csv](results/s46_intraday_rings/daily.csv).

## 47. The late move as a landscape on the peer map (`s47_late_move_prominence`)

**Question.** Studies 45–46 used the shape of correlations (rings) and found nothing about which late moves fail to reverse. Here the shape is of the day's late moves themselves. The idea: a late move that stands alone among a stock's closest peers is more likely one trader's order pressure, and should reverse. A move shared by a connected ridge of linked stocks is more likely news, and may not.

**Construction** (design fixed before results).

- **Map:** each day at 3:50, every stock is linked to its 5 closest stocks by the usual 252-day correlation distance with SPY removed (a link counts if either stock picks the other).
- **Height:** the stock's late move with the market's part taken out, in units of its daily volatility.
- **Prominence (0-dimensional persistence of the heights on the map):** lower a water level from the highest move down. A stock that comes up with no linked stock already above water starts a new hill: it is a "peak", none of its linked stocks moved further. When two hills join, the lower one ends, and its prominence is how far its top stands above the pass where it meets a higher hill. Down-moves are done the same way. Non-peaks get 0. This is the idea behind the ToMATo clustering method, used on late moves instead of a density.
- **Plain version of the same idea:** a stock's lead over its biggest-moving linked neighbour (0 if any neighbour moved further). It picks exactly the same peaks; only the size differs.
- **In the book:** every position's weight is multiplied by 0.5–1.5 according to the day's rank of its prominence, in both halves.
- **Day level:** "isolation" = total prominence ÷ total size of the moves. High means the moves stand alone; low means they come in ridges.

**What the landscape looks like.** On a typical day 22% of stocks are peaks, and they hold 34% of the book's dollars. On the median day the TDA groups explain 62% of the spread of the late moves among grouped stocks, so late moves are mostly shared within groups. Prominence and the plain lead rank the peaks similarly (rank correlation 0.77).

**Tests** (recommended book, fast, official open, 2017 – November 9).

| Test | Result (95% interval) | Reading |
|---|---:|---|
| **Primary:** prominence-weighted book minus the book | −0.10 (−0.23 to 0.02) | Does not help (4.67 against 4.77) |
| Plain-lead-weighted book minus the book (Bonferroni 3) | −0.09 (−0.25 to 0.04) | The same |
| Prominence-weighted minus plain-lead-weighted (Bonferroni 3) | −0.01 (−0.03 to 0.01) | Persistence adds nothing over the plain lead |
| The day's isolation vs. the night's return, rank correlation (Bonferroni 3) | −0.04 (−0.09 to 0.02) | Nothing; if anything the wrong sign |
| *Plain, day level:* share of the late moves' spread explained by the groups vs. the night's return | +0.02 (−0.03 to 0.06) | Nothing |

**Per dollar held** (recommended book; reported without a test). See the [figure](results/s47_late_move_prominence/per_dollar_by_prominence.png).

- **Peaks earn more:** 2.59 bps a night per dollar (1.67 to 3.79) against 1.42 (1.07 to 1.75) for other stocks; gap +1.17 (0.18 to 2.40).
- **Among peaks,** by thirds of prominence: 2.04, 2.54, 3.16. Highest minus lowest third +1.12 (−0.52 to 2.88), not certain.
- **Is "peak" just "big move"? (checked after seeing the above).** Peaks are mostly big moves: 54% of the stocks in the day's largest fifth of moves are peaks, against 6% in the smallest fifth. But per dollar, bigger moves do not earn more (2.35, 2.09, 1.59, 1.51, 1.70 bps from the smallest fifth to the largest). Against stocks with a move of the same size, peaks still earn +1.40 bps more (0.29 to 2.67).
- **Why the weighting still does not help:** it raised the return from 1.82 to 1.91 bps a day, but the day-to-day swings rose about 7%, more than the return. A likely reason, not checked, is that moving dollars toward a fifth of the stocks makes the book less spread out.
- **By period and unseen days:** −0.11 before 2024, −0.06 from 2024. On the 17 unseen days, 1.37 against 1.05 bps a day.
- **Ridge days against isolated days** (thirds of isolation): nights earn 2.0, 1.8 and 1.6 bps, with 34%, 37% and 37% losing nights. That is the opposite of the idea, and not certain.

**What it means.** For single stocks the idea holds: a late move that is the biggest among its closest peers reverses more per dollar, even against moves of the same size. But the persistence adds nothing to this. The plain question "did any of its 5 closest peers move further?" picks the same stocks and gives the same book. As a simple weight the effect does not improve the book, because the extra return came with as much extra risk. For whole days, the landscape does not mark the nights when the reversal fails.

Results: [report.json](results/s47_late_move_prominence/report.json), [daily.csv](results/s47_late_move_prominence/daily.csv).

## 48. Does trading volume say which late moves are pressure and which are news? (`s48_volume_and_reversal`)

**Question.** Liu and Stentoft, ["Intraday Characteristics and the Cross-Section of Intraday Stock Returns"](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7758639) (December 9, 2026), predict 5-minute returns of about 2,100 stocks. They find that profits after the spread rise far more with what liquidity providers are paid and the risk they carry than with measures of informed trading. Their reading: the tradeable part is temporary price pressure that liquidity providers absorb and are paid back for by a reversal. Older theory says the same about volume. Campbell, Grossman and Wang (1993) find that moves on high-volume days reverse more, for indexes and large stocks. Llorente, Michaely, Saar and Wang (2002) find that high-volume moves reverse when trading is for liquidity and continue when it is informed. Study 40 saw the day-level version: the reversal is three times as strong on quarterly index days. Here is the stock-level version: among today's held stocks, do late moves that came with unusual volume reverse more? The bars have volume but no buy/sell sign and no order book, so volume is the only flow measure available.

**Measures** (known at 3:50, from bars that end by 3:50; `tdaeq/volume.py`):

- **Abnormal volume (A):** log(shares traded from the open to 3:50) minus its median over the previous 20 days.
- **Late concentration (L):** log(share of that volume traded from 3:00 to 3:50) minus its median over the previous 20 days. High L means an unusual part of the stock's trading came in the last hour.

**Test** (design fixed before results). Recommended book, fast, official open, 2017 – November 9. Each night return has the market taken out (minus beta × SPY's 3:50-to-open return). Each day, held stocks are split into thirds of the measure and fifths of move size. Inside each size fifth, compare per-dollar night returns of the top third and the bottom third, then average over fifths. So heavy-volume and light-volume moves are compared at the same size.

| Test | Result (95% interval) | Reading |
|---|---:|---|
| **Primary:** abnormal volume, top minus bottom third, bps per dollar | +0.12 (−0.51 to 0.88) | Nothing. +0.36 before 2024, −0.46 from 2024 |
| …without stocks that reported earnings since yesterday's 3:50 | +0.11 (−0.61 to 0.90) | The same |
| Book weighted 0.5–1.5 by abnormal volume, minus the book (Bonferroni 2: interval widened for the 2 secondary tests) | −0.33 (−0.50 to −0.18) | Certainly worse: same return (1.83 against 1.82 bps a day), more risk |
| **Late concentration, top minus bottom third** (Bonferroni 2) | **+1.34 (0.68 to 2.00)** | **Certain; +1.33 before 2024, +1.37 from 2024** |

At the same move size, the book earns 1.11, 1.67 and 2.45 bps a night per dollar in the low, middle and high thirds of late concentration. Abnormal volume gives a flat 1.65, 1.71, 1.77. See the [figure](results/s48_volume_and_reversal/per_dollar_by_volume.png).

**Checks made after seeing the result above** (not counted as tests):

- **It is not a quirk of the signal.** Heavy late volume pulls the day's average price toward the late price, which shrinks the signal, so a high-L stock might simply have moved more than its signal says. Matched on the actual 3:30–3:50 move instead of the signal, the gap is +1.07 (0.48 to 1.66). L hardly relates to move size (rank correlation 0.06–0.07).
- **It is the shape of the day, not either part alone.** Abnormal late shares alone: +0.51 (−0.18 to 1.18). Abnormal shares before 3:00 alone: −0.21 (−0.79 to 0.47). Both point the expected way, but only their ratio is certain.
- **Earnings do not explain it.** Without stocks that reported since yesterday's 3:50: +1.50 (0.96 to 2.03).
- **Placebos are flat.** Yesterday's late concentration instead of today's: +0.29 (−0.36 to 0.96). Today's values shuffled across stocks: +0.28 (−0.36 to 0.92). An independent code review (a separate agent) found no use of data after 3:50, matched the volumes by hand on six stock-days, and reproduced the gap with its own code (+1.22).
- **It is not a few days.** On ordinary days only (no month-ends, options expiry or index days; study 40's calendar): +1.26 (0.61 to 1.86). On those flow days: 2.14. Positive in 9 of 10 years (2024: −0.39). Leaving out the best and worst 1% of days: 1.36. Median day: 1.28.
- **In the book.** Weighting positions 0.5–1.5 by the day's rank of L, in both halves:

| Timing | Book | Weighted by L | Gain (95% interval) |
|---|---:|---:|---:|
| Fast (3:50), before costs | 4.77 | 4.94 | +0.17 (0.02 to 0.32); +0.21 before 2024, +0.10 from 2024 |
| Worked (3:50–4:00), before costs | 4.57 | 4.74 | +0.18 (0.03 to 0.33) |
| Worked, after the effective spread (study 41's method) | 1.95 | 2.20 | +0.25 (0.11 to 0.40) |

  The gain is mostly in the PCA half (+0.21, 0.06 to 0.37); in the TDA half alone it is +0.12 (−0.03 to 0.27). On the 17 unseen days: 1.22 against 1.05 bps a day (too few days to say anything).

**Where in the 200 stocks the reversal lives** (the paper's sorts; per dollar held, market taken out; no tests):

| Thirds of… | Low | Middle | High | Reading |
|---|---:|---:|---:|---|
| Volatility (252-day): bps / Sharpe of that slice | 1.52 / 2.9 | 1.98 / 2.7 | 2.25 / 2.1 | More per dollar in volatile stocks, but the risk grows faster |
| Dollars traded (20-day average) | 1.68 / 2.6 | 1.98 / 2.9 | 1.66 / 2.1 | Flat: no liquidity gradient inside the largest 200 |
| Price at 3:50 | 1.74 / 2.1 | 1.49 / 2.0 | 2.20 / 3.1 | No sign that wide relative ticks help |
| Intraday volatility today | 1.84 / 3.4 | 1.71 / 2.5 | 1.94 / 1.9 | Flat per dollar, riskier when volatile |

Long positions (late losers) earn 2.46 bps per dollar, short positions (late winners) 1.19. Late selling reverses about twice as much as late buying. This matches Baltussen, Da and Soebhag's finding that the end-of-day reversal comes mostly from losers.

**What it means.**

- **Not how much a stock trades, but when.** A busy day does not mark pressure: busy days include news. An unusually back-loaded day does. The last hour is when closing-auction orders, index and fund rebalancing are worked, the trading Bogousslavsky and Muravyev (2023) tie to passive funds and find to reverse. So this is the stock-level form of study 40's index-day result. It fits the paper's reading: the reversal is pay for absorbing order flow, not a bet against informed traders.
- **For the book,** weighting by late concentration is the first non-topological weight in the project that adds more return than risk (+0.17 to +0.25 Sharpe at every timing; risk rises 3%, study 49). But it was tried after seeing the per-dollar result, so it is not a clean test. New data is the real check, and from December 6 overnight trading may change closing flows. It was added to the recommended book on December 11 (studies 51–52).
- **For TDA,** nothing direct: the gain sits more in the PCA half.
- **What does not transfer from the paper:** its machine-learning results come from small, illiquid stocks. In its own largest and most liquid thirds the forecasts are close to useless (R² 0.12% and −0.13%), and all 200 stocks here are in that group. That agrees with studies 9 and 14 (learners do not beat the one-line rule). Its cost-adjusted regressions matter for 5-minute moves the size of the spread. Here the night move is many times the spread, so the cut almost never binds.

Known small flaw: the market adjustment in the per-dollar comparisons uses SPY's last trade before the closing auction and its daily-bar open, not its auction prices. That adds noise, not direction, and the book comparisons above do not use it.

Results: [report.json](results/s48_volume_and_reversal/report.json), [daily.csv](results/s48_volume_and_reversal/daily.csv), [daily_returns.csv](results/s48_volume_and_reversal/daily_returns.csv).

## 49. What the late-volume weight does to the book (`s49_late_volume_weight`)

**Question.** Study 48's candidate weight was found after the fact. Before deciding on it: does it keep capital constant, how much does it change, where in the night does its gain arrive, and what does it do to the TDA half, the PCA half and the day + night book? Descriptive; one exploratory idea is labelled.

**What it does, step by step.** L is the stock's share of today's open-to-3:50 volume traded 3:00–3:50, against its median share over the previous 20 days. Each day the held stocks get a multiplier from 0.5 (lowest L) to 1.5 (highest), by rank. Inside `late_day.holdings` the usual 1/variance weights become multiplier/variance (times the nearest-peer weight in the TDA half, so 0.25–2.24 there). `portfolio.neutral_book` then uses those weights twice:

1. **To fit the hedge.** It works out the part of each stock's late move that its group (or the 15 components and SPY) explains, with a weighted fit. High-L stocks count more in the group average.
2. **To size the bet.** Each position is minus weight × the unexplained part. Then everything is rescaled so the absolute positions add to $1, and the two halves are blended 50/50 and rescaled to $1 again.

Example, June 12, 2025, one TDA group (positions as % of the TDA half):

| Stock | Late move vs. average price | Share of volume 3:00–3:50 | Multiplier | Position, book | Position, weighted |
|---|---:|---:|---:|---:|---:|
| BKNG | −27 bps | 6.8% (far below its norm) | 0.50 | −0.47% | −0.25% |
| HLT | −75 bps | 14.3% | 0.73 | +0.40% | +0.29% |
| MAR | −47 bps | 24.9% | 1.41 | −0.01% | −0.09% |
| RCL | −71 bps | 19.6% | 1.33 | +0.09% | +0.06% |

The group still nets to zero. BKNG, quiet in the last hour, carries half as much. MAR was almost exactly at the group average, so the reweighted average flips its small position.

**Capital and hedges are unchanged.** On every day both books are exactly $1 gross, zero net dollars and zero SPY beta. Within their respective halves, every TDA group nets to zero and every one of the 15 component exposures is zero. For the combined weighted portfolio the median largest net group position is 2.09% of gross (study 58). Dollars traded are the same: $1 in at 3:50 and out at the open. The book's share of the stocks' 3:00–3:50 dollar volume at $100M gross is the same (2.5%), and so is the effective spread it pays (0.75 bps a day).

**How much it changes.** About 11.5% of the dollar moves each day; the positions are 0.97 similar (cosine). 2.3% of positions change side, all of them tiny ones near their group's average. The book is slightly more concentrated: 90 effective positions instead of 95. It takes about 9¢ from the low-L third and gives it to the high-L third:

| Third of L | Dollars, book → weighted | Per dollar (bps a night) | Contribution, bps a day |
|---|---:|---:|---:|
| Low | 0.32 → 0.23 | 0.73 | 0.24 → 0.17 |
| Middle | 0.33 → 0.33 | 2.22 | 0.73 → 0.73 |
| High | 0.35 → 0.44 | 2.46 | 0.85 → 1.05 |

**Return and risk** (2017 – November 9): 1.82 → 1.95 bps a day (+0.125, 0.075 to 0.174), risk 6.07 → 6.27 bps a day (+3%), Sharpe 4.77 → 4.94. The daily returns correlate 0.98, and losing days fall from 36.1% to 34.6%. So the gain is more return, partly paid for by a little more risk.

**Where in the night the gain arrives** (bps a day; the pieces add up exactly):

| Piece | Book | Weighted | Change (95% interval) | Before 2024 / 2024 on |
|---|---:|---:|---:|---:|
| 3:50 → 4:00 close | 1.08 | 1.15 | +0.066 (0.048 to 0.085) | +0.064 / +0.071 |
| Close → 4:30 pm | 1.10 | 1.11 | +0.011 (−0.010 to 0.031) | +0.010 / +0.013 |
| 4:30 pm → official open | −0.36 | −0.31 | +0.048 (0.000 to 0.093) | +0.058 / +0.022 |

Half the gain, and the steadiest half, comes in the last ten minutes before and including the closing auction. That is where flow from the last hour would be absorbed.

**TDA and PCA halves.**

| | Without | With | Change (95% interval) |
|---|---:|---:|---:|
| TDA half | 4.03 | 4.15 | +0.12 (−0.03 to 0.27) |
| PCA half | 4.38 | 4.59 | +0.21 (0.06 to 0.37) |
| TDA + PCA minus PCA only | +0.39 (0.05 to 0.72) | +0.35 (0.02 to 0.67) | TDA's contribution unchanged |

The halves still correlate 0.56.

**Day and night.**

- **The day arm cannot use L.** It decides at 10:00, before any 3:00–3:50 volume exists, so in the day + night book only the night half changes. Day + night: 5.14 → 5.31 (+0.17, 0.07 to 0.26). TDA + PCA still beats PCA only there by +0.61 (0.31 to 0.96), as in study 45.
- **Exploratory: a morning version for the day arm.** At 10:00 there is only one bar, so the closest measure is abnormal 9:30–10:00 volume. Weighting the day arm by it: 3.06 → 2.88 (−0.18, −0.30 to −0.06). The return rises a little (1.78 → 1.84 bps) but the risk more (9.3 → 10.2). This is the same pattern as abnormal day volume for the night book in study 48: a busy stock is riskier, not more likely to reverse.

**It is not a hidden tilt toward a kind of stock.** L is unrelated to volatility (rank correlation 0.00), dollars traded (0.01), price (0.00), move size (0.06) and the direction of the move (−0.01). It barely carries over from one day to the next (0.05). Every stock is in the top third on 30–36% of days (5th to 95th percentile). So the weight picks out stock-days, not stocks.

**What it means.** The weight keeps the book's capital, hedges and trading the same and moves about a tenth of its dollars, each day, toward stocks whose trading was unusually crowded into the last hour. Those positions earn more, mostly by 4:00. The gain is real in both halves (certain only in PCA) and in the day + night book, and does not change what TDA adds. It was still found after the fact.

Results: [report.json](results/s49_late_volume_weight/report.json), [daily_returns.csv](results/s49_late_volume_weight/daily_returns.csv).

## 50. The late-volume weight: % a year, the price-move rank, and TDA (`s50_late_volume_and_tda`)

**Question.** Follow-up to studies 48–49. What does the weight add in % a year? How does it relate to the price-move rank that sets the positions? Is it an enhancement or a hedge? Does TDA interact with it? Descriptive, and all of it follows a weight found after the fact.

**% a year at 10x, before costs** (compounded, as in study 41; 2017 – November 9):

| | Book | Weighted |
|---|---:|---:|
| Fast: Sharpe / % a year | 4.77 / 57.6% | 4.94 / 62.5% |
| Fast: volatility / largest fall / worst day | 9.6% / −9.3% / −3.9% | 9.9% / −8.6% / −4.0% |
| Fast: break-even fee | 0.76¢ | 0.81¢ |
| Worked: Sharpe / % a year | 4.57 / 51.5% | 4.74 / 55.8% |
| Worked: largest fall / break-even fee | −10.6% / 0.68¢ | −8.8% / 0.74¢ |
| Worked, after the effective spread (simple % a year) | 1.95 / 17.9% | 2.20 / 20.7% |
| Day + night: Sharpe / % a year | 5.14 / 112% | 5.31 / 121% |

The weighted book is higher in every one of the 10 years at both timings (fast: from +1.3 points in 2026, a partial year, and +1.5 in 2024, to +9.8 in 2021).

**The price-move rank still sets every position.** Each position is minus weight × multiplier × (the ranked late move minus its hedge fit). The rank picks long or short; L only scales how much. L is unrelated to that rank: rank correlation −0.01 with the signed rank, 0.06 with its size, 0.06 with the move in volatilities, 0.00 with the nearest-peer weight. So it adds information the book did not have.

**Enhancement, not a hedge.** A hedge lowers risk; this raises it slightly (study 49). Seen as its own stream, the change (weighted book minus book) is a self-financing tilt of 23¢ gross. It earns 0.125 bps a day with 1.34 bps of risk, a Sharpe of 1.5 on its own, and correlates 0.04 with the book. That is why the book's risk rises only 3%: the tilt is close to an independent second source of return on the same capital. Its size (0.5–1.5) was fixed by analogy with study 27, not tuned.

**Does TDA interact with it?**

| Per-dollar gap, top minus bottom third, same move size (bps) | Gap (95% interval) |
|---|---:|
| Inside the TDA half's positions | +1.24 (0.59 to 1.90) |
| Inside the PCA half's positions | +1.43 (0.89 to 1.96) |
| Grouped stocks: L itself | +1.50 (0.86 to 2.16) |
| …its TDA group's average L / the stock's distance from it | +0.46 (−0.34 to 1.15) / +1.48 (0.71 to 2.20) |
| …its sector's average / distance from it (plain) | +0.10 (−0.71 to 0.90) / +1.67 (0.86 to 2.51) |
| …its 5 closest stocks' average / distance from it (plain) | +0.07 (−0.71 to 0.80) / +1.39 (0.66 to 2.09) |

| Share of the day's spread explained by the groups (above chance: members shuffled over the same group sizes) | TDA groups | Sectors |
|---|---:|---:|
| Late concentration L | 39.9% (chance 31.9%): +8.0 points | 11.3% (7.6%): +3.7 points |
| The late move itself, for reference | 61.3% (31.9%): +29.4 points | 26.3% (7.6%): +18.7 points |

Weighting the TDA half by the stock's distance from its group's L instead of L itself: 4.14 against 4.15 (−0.01).

**What it means.**

- **The effect belongs to the stock, not its group.** What predicts the reversal is a stock's own crowded last hour compared with its peers. Whether the whole group was crowded predicts nothing. That holds with TDA groups, sectors or the 5 closest stocks alike, so TDA does not sharpen it.
- **TDA peers do share some closing flow.** TDA groups explain more of the spread of L above chance than sectors do (8 against 4 points). The stocks TDA puts together also tend to have busy last hours on the same days, but far less than their prices move together, and that shared part does not predict anything.
- **Why the TDA half gains less** (+0.12 against +0.21, study 49), even though the per-dollar effect is about the same in both halves: likely mechanical, not checked. In a small TDA group, every extra dollar on a high-L stock must be offset inside the same few peers, which were not chosen for their L. In the PCA half the offset spreads across all stocks.
- **TDA and this effect are separate pieces that add.** The groups decide what each stock's move is measured against. The volume weight decides how much to trust that move. TDA's own contribution is unchanged (studies 49–50).

Results: [report.json](results/s50_late_volume_and_tda/report.json).

## 51. Does the volume effect interact with the topology? (`s51_volume_and_topology`)

**Question.** Study 50 found that the late-volume effect works the same whichever peers a move is measured against. Does it interact with other topological pieces: H1 rings, the H0 merge height, having a group at all, or study 47's peaks? And does a topological version of the volume measure do better?

**Data.** The volume is from trades only. The bars are Alpaca's SIP bars (every US exchange plus off-exchange prints) with prices, shares, trade counts and average prices. The data has no order-book depth; the only quotes are the best bid and offer, sampled at a few times on 499 days.

**Method** (design fixed before results). Unweighted book (study 41), fast, official open, 2017 – November 9. One row per held stock-night, with:

- **Outcome:** the night return in the bet's direction with the market taken out, weighted by dollars held.
- **Regressors:** the rank of late concentration L, a topological feature Z, and L × Z.
- **Controls:** move size and move size × Z. Each day's rows are compared only with each other (demeaned by day).

The coefficient on L × Z is how much the volume effect changes with Z: for a yes/no Z, the effect on Z stocks minus on the others. Intervals come from 60-day blocks. The "6-test interval" is the 95% interval widened for the 6 tests run here (Bonferroni: a 99.2% interval), so that the chance of any false alarm stays at 5%. In this form the volume effect alone is +1.99 bps per dollar from the bottom to the top of L (1.10 to 2.85).

| Z | Change in the volume effect, bps per dollar (95% interval) | 6-test interval | Volume effect where Z = 1 |
|---|---:|---:|---:|
| 1. On a yearly H1 ring (study 38) | **+3.92 (0.78 to 7.21)** | −0.01 to 8.74 | 5.47 (2.68 to 8.48), against 1.55 elsewhere |
| 2. On an intraday H1 ring (study 46) | −2.40 (−7.26 to 1.95) | −9.05 to 3.35 | −0.25 (−4.89 to 4.01) |
| 3. H0 nearest-peer closeness (rank) | −1.15 (−4.58 to 2.04) | −5.38 to 3.24 | |
| 4. Has a TDA group (against no-peer stocks) | +0.59 (−1.32 to 2.59) | −1.88 to 3.41 | 2.09 (1.04 to 3.10), against 1.49 for no-peer stocks |
| 5. The late move is a peak on the 5-closest map (study 47) | +0.78 (−1.77 to 3.28) | −2.70 to 3.90 | 2.45 (0.32 to 4.54) |

| Test 6, the book | Sharpe |
|---|---:|
| Weighted by L (the plain measure) | 4.94 |
| Weighted by the prominence of L on the 5-closest map (0-dimensional persistence: how far a stock's crowded last hour stands above its linked stocks') | 4.78 |
| Difference | −0.15 (−0.29 to −0.01); 6-test interval −0.35 to 0.04 |

**Checks made after seeing the results** (not tests).

- **The yearly-ring interaction is steady.** It is +4.8 before 2024 and +1.7 from 2024, and positive in 8 of 10 years.
- **What it looks like:** ring stocks with a quiet last hour lose money (−0.53 bps per dollar), while ring stocks with a crowded one earn 2.59. Ring stocks are 11% of the book's dollars.
- **The intraday rings are noise:** positive in 4 of 10 years, and the average comes from one year (2020, −23).
- **It does not help the book.** A stronger volume weight on yearly ring stocks (0–2 instead of 0.5–1.5) adds +0.004 (−0.05 to 0.06).

**What it means.**

- **No certain interaction.** The volume effect is about the same with or without close peers, with or without a group, and for peaks and non-peaks.
- **Peaks and volume add up.** A late move that is a peak earns +1.31 bps per dollar more on its own (0.52 to 2.13), on top of the volume effect. Peaks with a crowded last hour earn 3.16 bps per dollar against 1.09 for non-peaks with a quiet one. So the two are separate marks of one stock's own pressure.
- **One TDA lead: yearly H1 rings.**
  - Ring stocks sit between groups and are hedged worse by them (studies 38, 43).
  - On them, the volume effect is about 3.5 times as large. A ring stock's late move with a quiet last hour does not reverse at all, which fits the idea that such a move is news shared across the ring rather than pressure.
  - It falls just short of certain after correcting for 6 tests, and it does not improve the book, because ring stocks are a small share and the extra weight brings matching risk.
- **The topological version of the volume measure does worse than the measure itself.** Prominence keeps only the 13% of stocks whose last hour was busier than all their linked stocks' and throws away the level for the rest. This matches studies 13, 47 and others: a plain measure ties or beats its persistence version.

Results: [report.json](results/s51_volume_and_topology/report.json), [post_hoc.json](results/s51_volume_and_topology/post_hoc.json).

## 52. The headline with the late-volume weight (`s52_headline_late_volume`)

**What.** The user chose on December 11 to add the late-volume weight to the recommended book (`tdaeq.late_day.recommended`; `late_volume=False` gives the earlier book, and every study before 51 calls it that way, so they reproduce; study 41 was re-run and all 279 of its numbers came out unchanged). This study repeats study 41 exactly with the weighted book:

- The 3:50 versions use late concentration up to 3:50.
- The 3:40 versions use it up to 3:40 (share of open-to-3:40 volume traded 3:00–3:40), so nothing after the signal is used.
- The PCA-only comparison and the earnings-calendar books carry the same weight.

All its numbers are in the top block of this file, with study 41's alongside.

| | Study 41 (no weight) | Study 52 (weight) |
|---|---:|---:|
| Fast: Sharpe / % a year at 10x / break-even | 4.77 / 58% / 0.76¢ | 4.94 / 63% / 0.81¢ |
| Worked: Sharpe / % a year at 10x / break-even | 4.57 / 52% / 0.68¢ | 4.74 / 56% / 0.74¢ |
| 3:40 worked to 3:50 | 3.64 | 3.82 |
| Worked, after the effective spread | 1.95 (18% a year) | 2.20 (21% a year) |
| Auctions in and out, after the SEC fee | 1.51 | 1.63 |
| Night fast + day arm / night worked + day arm | 5.14 / 5.01 | 5.31 / 5.19 (+0.17, 0.07 to 0.26 / +0.18, 0.09 to 0.27) |
| TDA + PCA minus PCA only, worked, before / after the effective spread | +0.22 / +0.06 | +0.19 / +0.02 |
| Unseen 17 days, fast / worked, bps a day | 1.05 / 0.93 | 1.22 / 1.26 |

Results: [report.json](results/s52_headline_late_volume/report.json), [day_and_night.json](results/s52_headline_late_volume/day_and_night.json), [daily_returns.csv](results/s52_headline_late_volume/daily_returns.csv).

## 53. The yearly-ring lead: real, TDA's, and worth anything? (`s53_ring_volume_lead`)

**Question.** Study 51's largest interaction: the volume effect is about 3.5 times as large on stocks on a yearly H1 ring (+3.92 bps per dollar, 0.78 to 7.21), just short of certain after its 6-test correction. Everything here comes after seeing that, on the same data, so it can raise or lower belief in the lead but cannot confirm it. What would count as support was written down before running (C1–C4 below). Method as in study 51.

| Check, fixed before running | Result | Support? |
|---|---|:---:|
| **C1. Is it the ring, or a plain fact about ring stocks?** On grouped stocks, add the same interaction for study 43's plain measures: correlation with the own group, the highest correlation with another group, past hedge error | Ring **+4.26 (0.67 to 7.98)** with all three in the model; none of the plain interactions is certain (−3.6, −1.2, −3.8). Ring stocks differ little on them (own-group correlation 0.61 against 0.63; best other group 0.42 against 0.40) | yes |
| **C2. Ring labels shuffled among each day's held stocks** (1,000 times; within sectors, 500) | The real value beats 99.5% of shuffles (99% within sectors) | yes, but see F1 |
| **C3. Dose-response:** ring stocks split at the median of their ring's H1 lifetime ÷ the day's significance ceiling (1.19) | Strong rings **+7.41 (2.87 to 12.02)**; weak rings +0.49 (−3.81 to 5.18) | yes |
| **C4. Robustness** | 20-day blocks +3.92 (0.62 to 7.32); 120-day +3.92 (1.28 to 6.67); without 2020 +3.10 (0.24 to 5.89); without taking the market out +3.13 (−1.17 to 8.34); worked timing +3.64 (−0.85 to 9.32) | mostly: the raw outcomes are noisier |

**Checks added after seeing those** (not tests):

- **F1. A fairer shuffle.** Ring membership lasts weeks, so re-drawing labels independently every day makes chance look too narrow. With the same shuffle kept for each 60-day block, the real value beats 98.6% of 500 shuffles: **p = 0.014**. That agrees with the bootstrap: better than chance, but not certain after correcting for study 51's 6 tests (that needs p below 0.008).
- **F2. Thirds of ring persistence:** weakest −0.73 (−5.94 to 4.57), middle +5.53 (0.18 to 10.79), strongest +6.85 (1.26 to 12.44). Strong minus weak rings: **+6.92 (0.68 to 13.13)**.
- **F3. By period (strong rings):** +6.61 (1.60 to 11.96) before 2024, +9.41 (−2.54 to 18.87) from 2024.
- **F4. When it happens.** On strong rings the effect is overnight: close → official open +7.56 (2.61 to 13.42), against −1.37 (−3.52 to 0.71) from 3:50 to 4:00. The plain volume effect is the other way round: half of it arrives before 4:00 (study 49).

**The book.** Strong-ring stocks carry 5.5% of the book's dollars (all ring stocks 11%).

| Variant (in sample; nothing adopted) | Fast book | Auction book (holds only close → open) |
|---|---:|---:|
| Volume weight as in the recommended book | 4.94 | 2.19 (2.10 without the weight) |
| Steepness 2 on ring stocks | 4.94 (+0.004, −0.05 to 0.06) | 2.20 (+0.007, −0.04 to 0.05) |
| Steepness 2 on strong-ring stocks only | | 2.21 (+0.017, −0.02 to 0.05) |
| Ring stocks with a quiet last hour (bottom third) left out | 4.92 (−0.01, −0.11 to 0.08) | |

**What it means.**

- **As a finding, it held up under scrutiny.** Three things support it:
  - It is not explained by the plain measures of a stock sitting between groups.
  - It grows with the ring's persistence, which was predicted in advance and passed.
  - It holds in both periods.

  This is the first H1 result in the project that a plain measure does not reproduce. The H1 lifetime itself carries information: on a stock that sits on a long-lived ring, a late move made on a quiet last hour keeps going overnight, and one made on a crowded last hour reverses overnight. A plausible reading: a quiet-hour move on such a stock is news shared around the ring, while a crowded-hour move is closing pressure.
- **But it is not certain.** It was found after looking (study 51 tried 6 things), and the fair shuffle gives p = 0.014, short of the 0.008 a 6-test correction needs. Only new data can confirm it. On 303 other stocks it reversed (study 56).
- **It is worth nothing in money.** The effect is large per dollar but sits on about 5 cents of each dollar. It also lives overnight, the part of the book that has faded since 2023 (study 36). Even the auction book, which holds only that part, gains +0.02 at most.
- **For the report:** a genuine, clearly labelled TDA finding about when late moves reverse, not a trading improvement.

Results: [report.json](results/s53_ring_volume_lead/report.json), [follow_up.json](results/s53_ring_volume_lead/follow_up.json), [follow_up_auction.json](results/s53_ring_volume_lead/follow_up_auction.json).

## 54. How rings are born and how they close (`s54_ring_birth_and_closing`)

**Question.** Studies 38–53 described a ring by the stocks on one loop drawn through it, and counted rings. Here the question is the process. As the correlation bar is lowered, links (pairs of stocks) arrive one at a time. A ring is born when a link closes a loop, and it dies when a link across the loop fills it in. Which stocks make those two links? How do rings close over calendar time: do the industries on either side come together? Does a closing tell us anything a plain measure does not? Added during the study: take liquidity into account, and test other mean-reversion effects over longer horizons.

**Why this is a good place to look, and the catch.** Every birth and every death in this filtration is the arrival of one specific pair, so each ring names two pairs:

- **The birth link:** the weakest link of the loop, whose arrival closes it.
- **The closing link:** the pair across the hole whose arrival fills it.

The loop drawn through a ring is one of many valid drawings (two drawings share 74% of their stocks, study 43), but the two links are unique. The catch: each link's value is just that pair's correlation. So the plain competitor is the pair's own statistics. What topology adds is *which* pairs it picks.

![How a ring is born and closes](results/s54_ring_birth_and_closing/how_a_ring_is_born_and_closes.png)

**Method** (design fixed before results; study 38's significant rings; 2017 – November 9, 2026).

- **A. The links:** what they are, and how often each is found again, against the drawn loop.
- **B. The process:** every bar followed from day to day. Each day's diagram is matched to the next day's by the cheapest one-to-one matching, a "vineyard"; a bar ends when it is matched to the diagonal, meaning it has shrunk to nothing. When a significant ring fades, the lost lifetime is split into "converged" (the closing pair's correlation rose) and "broke" (the birth link's correlation fell).
  - *Changed after the first run:* the pre-set rule followed a ring by keeping its birth or closing link. It lost track of 94% of rings, because the links change most days.
- **C. Primary test.** Each closing link's correlation over the next 63 traded days, against the 20 most similar ordinary pairs of the same day on five plain measures:
  - its correlation now;
  - the correlation the top 15 principal components imply;
  - its strongest two-step connection, max over k of min(corr(i,k), corr(k,j)), the plain network measure of a square about to close;
  - its change over the last 63 days;
  - liquidity.

  Same-sector status is matched exactly. *Corrected after the first run:* the implied correlation was first computed in a rescaled form. Both versions give the same answer.
- **D. Mean reversion at four horizons**, with books built like the recommended book:
  - the night book;
  - 1-, 5- and 21-day books that bet against the past h days' move up to 3:50, buy or sell at the close, and hold h days.

  Test: do closing-link stocks earn a different return per dollar than other held stocks, controlling for move size, dollar volume, Amihud price impact (|return| per dollar traded), and a plain measure of cross-group pull and its change? Bonferroni 4. The prediction was *less* reversal: a stock coming together with another group has moved for a lasting reason.

**What the links are.**

- **Birth links:** correlation 0.32 (10th–90th percentile 0.26–0.41). None lie inside a TDA group. Only 3,329 of 6,834 selected birth links join two assigned groups. The other 3,505 have at least one ungrouped endpoint. [Study 58 counts](results/s58_astra_audit/links.csv) 42% are within one sector.
- **Closing links:** correlation 0.17 (0.12–0.26), and 22% within one sector. Both stocks are on the drawn loop only 16% of the time (one 49%, neither 35%). The hole is filled by a pair near the loop, not necessarily on it.
- **Industries.** Birth links mostly join stocks of one industry family. From 2024, tech–tech links are 3.4 times as common as chance and industrials–industrials 5.0 times. Closing links join different families: industrials–tech before 2024 (2.0 times chance), and energy–industrials (2.7) and staples–health care (3.5) from 2024.

| Found again (share of rings) | Birth link | Closing link | Drawn loop |
|---|---:|---:|---:|
| Next traded day | 78% | 66% | 81% |
| 21 traded days later | 25% | 11% | 30% |
| The year's window resampled in 10-day blocks | 7.8% | 1.2% | 7.1% |

The birth link is unique and as stable as the loop, so it is the better name for a ring. The closing link is the least stable of the three. Many weak cross pairs sit at similar correlations, and noise decides which one arrives last.

**How rings close over time.**

![How rings faded](results/s54_ring_birth_and_closing/how_rings_fade.png)

- **Matching diagram points gives long tracks.** The matching procedure identified 142 tracks selected at least once by November 9.
  - The median matched track spans 363.5 sessions using the full file and 355 when stopped on November 9, with 18 days above the ceiling. Requiring successive named links to share at least one stock gives a median 24-session segment containing first selection. [Study 58 sensitivity](results/s58_astra_audit/tracks.csv)
  - Along the way its closing link changes about 87 times and its birth link 58 times.
  - Study 44's "rings last 2 days" counted the significance flag, not the hole.
  - Near the diagonal the bars are crowded, so a hole's identity there is less certain. While a ring is significant the matching is clean: the median daily move is 0.003, and 95% of matched bars share a link stock.
- **Rings fade by both routes.** Of the 131 holes that faded before November 9, 43% faded mainly because the pair across came together (closing correlation up a median 0.05). The other 57% faded because a link of the loop weakened (birth correlation down a median 0.07). The fade takes about half a year (median 126 traded days after the last significant day).
- **Not tied to the market's correlation.** Quarter by quarter, the converged share has rank correlation −0.22 with the change in the market's average correlation, and the count of broken rings +0.30. With 34 quarters both are noisy, and neither is the predicted sign. Only 2022, the year interest rates rose fast, mostly converged (7 of 9).
- **Examples from 2025–26 of rings that faded by converging:**
  - GE Vernova–Western Digital, power equipment and disk drives, both part of the AI build-out (August 2025);
  - HCA–Johnson & Johnson (April 2025);
  - Accenture–Union Pacific (May 2025);
  - Gallagher–Boston Scientific (January 2026).

**Does a closing link predict that its stocks come together?** (Part C, the primary test)

| 1,301 closing links on 470 dates (correlation now 0.18) | Correlation over the next 63 days |
|---|---:|
| Closing links | 0.110 |
| Their look-alike pairs | 0.116 |
| All pairs | 0.028 |

| Closing link minus | Difference (95% interval) |
|---|---:|
| All pairs | +0.081 (0.059 to 0.103) |
| Pairs with the same correlation now | −0.024 (−0.048 to 0.000) |
| **Look-alike pairs (all five plain measures)** | **−0.007 (−0.023 to 0.012)** |

- **The other comparisons:**
  - stronger half of rings −0.009, weaker half −0.005;
  - before 2024 −0.004, from 2024 −0.013;
  - birth links −0.011 (−0.024 to 0.002).

  None is certain.
- **Merging (secondary):** none of the 1,301 closing links ended up in one TDA group 63 days later, against 0.15% of look-alikes.
- **No.** If anything, the pair across a hole stays slightly further apart than pairs with the same correlation now. The hole is structure, not noise about to fill in, and the factor model and the two-step measure already know that.

**Mean reversion at other horizons, and liquidity** (Part D).

| Book (before costs, 2017 – Nov 9, 2026) | Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | bps per dollar: least / middle / most traded third |
|---|---:|---:|---:|---:|
| Night (3:50 → official open) | 4.94 (4.12 to 5.85) | 5.38 / 3.90 | 1.95 | 1.99 / 2.05 / 1.66 |
| 1 day (close → close) | 0.66 (−0.08 to 1.47) | 0.57 / 0.87 | 0.63 | 1.26 / 1.21 / −0.84 |
| 5 days | 0.77 (0.19 to 1.38) | 0.56 / 1.34 | 0.64 | 2.60 / 3.54 / 3.28 |
| 21 days | 0.76 (0.24 to 1.32) | 0.87 / 0.52 | 0.67 | 7.5 / 25.5 / 8.6 |

Longer-horizon reversal exists in these 200 stocks but is weak, about a sixth of the night book's Sharpe. Liquidity shows no steady gradient inside the 200, except that the most traded third does not reverse over one day. The Amihud thirds tell the same story.

| Closing-link stocks minus other held stocks, bps per dollar | 95% interval | Bonferroni 4 |
|---|---:|---:|
| **Night** | **+2.95 (1.01 to 5.04)** | **0.49 to 5.80** |
| **1 day** | **+6.82 (2.91 to 11.32)** | **1.75 to 12.66** |
| 5 days | +0.52 (−10.7 to 11.0) | −13.7 to 13.7 |
| 21 days | +33.5 (−7.8 to 74.2) | −21.5 to 84.7 |

This is the opposite of the prediction: closing-link stocks reverse *more*. Overnight they earn about 2.5 times the book's average per dollar. Birth-link stocks (−0.38) and other loop stocks (+0.35) show nothing at night.

**Checks after seeing that** (not tests):

- **Volatility.** Per-dollar returns grow with a stock's volatility, and the design left it out. Adding it changes nothing (+2.96, +6.82), and so does measuring the return per unit of risk. Closing-link stocks are of average volatility.
- **Edge-of-structure measures:** correlation with the nearest stock, having no TDA group, and average correlation with all stocks. Unchanged (+2.99, +6.84). Closing-link stocks are ordinary on these measures.
- **A fair shuffle.** The flags were shuffled across stocks, keeping the same shuffle for each 60-day block, 500 times. The real value is beaten by 0.4% of shuffles at night and by none over one day.
- **The plain competitor at the level of pairs:**
  - For every closing link, the single most similar ordinary pair of the same day was taken (Part C's measures). Its two stocks hold about the same share of dollars (2.8% against 2.7%).
  - Those look-alike stocks show nothing: −1.15 (−2.88 to 0.69) at night and −2.04 over one day.
  - Closing-link stocks minus look-alike stocks: **+4.26 (1.54 to 6.96) at night, +8.98 (2.82 to 16.03) over one day.**
- **Where it holds:**
  - before 2024 +2.50 (0.53 to 4.71), from 2024 +4.03 (−0.26 to 9.21);
  - without 2020 +2.31 (0.40 to 4.47);
  - ends of stronger rings (lifetime ÷ ceiling above the median) +4.32 (1.04 to 7.76), weaker rings +1.71 (−0.49 to 3.90);
  - ends on the drawn loop +3.71, off it +2.84.
- **Timing.** The 1-day effect is half overnight (+2.73, 0.65 to 5.17) and half the next day (+3.95, 1.03 to 7.00).
- **The book** (in sample, nothing adopted). Closing-link stocks hold 2.7% of the dollars. Weighting them 1.5 times: 4.94 → 4.97 (+0.03, 0.004 to 0.06). Twice: +0.05 (−0.01 to 0.10).

**Asked after the write-up** (December 11; after the fact, `follow_up_3`):

- **Other horizons for the primary test.** Closing link minus look-alike pairs: +0.010 (−0.010 to 0.031) over the next 21 days, −0.007 over 63, −0.010 (−0.027 to 0.008) over 126. No horizon shows the pair coming together.
- **A book of ring stocks only.** Each day, take the night book's positions on closing-link ends only, about 6 stocks (92% of days have some), scale them to $1 gross, and take the market out:

| Book of only… (before costs, in sample) | Night: Sharpe (95% interval) | bps a day | 1 day: Sharpe (95% interval) |
|---|---:|---:|---:|
| The full book (about 190 stocks) | 4.94 (4.12 to 5.86) | 1.95 | 0.66 (−0.09 to 1.51) |
| **Closing-link ends (about 6 stocks)** | **1.39 (0.85 to 1.99)** | 3.87 | **1.09 (0.50 to 1.71)** |
| Look-alike ends | 0.82 (0.16 to 1.47) | 1.95 | 0.25 (−0.43 to 0.94) |
| Birth-link ends | 0.47 (−0.04 to 0.95) | 1.25 | 0.71 (0.10 to 1.28) |
| Loop-only stocks (about 14) | 1.20 (0.55 to 1.90) | 1.89 | 0.41 (−0.24 to 1.03) |
| The same number of held stocks at random (200 draws) | median 0.70 (middle 95%: 0.11 to 1.27) | | median 0.12 (−0.42 to 0.69) |

  - The closing-link book earns twice the full book per dollar. It holds 6 stocks instead of 190, though, so its Sharpe is far lower.
  - It holds up in both periods at night (1.39 before 2024, 1.45 from 2024), and its correlation with the full book is 0.12.
  - It beats 99% of random draws at night and all of them over one day. Against the look-alike book the Sharpe difference is +0.58 (−0.08 to 1.22) at night and +0.83 (−0.07 to 1.79) over one day: likely, but not certain at this size.
  - The limit is breadth: there are only about 6 such stocks a day.

**Other secondary tests** (Bonferroni 3).

- **Study 53's lead at the links.** The volume interaction at link stocks minus loop-only stocks is +0.31 (−7.35 to 9.11): no difference.
- **The original papers' idea, market-wide.** "Closing pressure" (holes narrowing over the past month) does not forecast next month's change in average correlation once its own recent change is known: +0.04 standard deviations (−0.07 to 0.15).

**What it means.**

- **Closing as you described it is real and can be named, but it does not forecast that the two sides come together** (at 21, 63 or 126 days). What it does forecast is the stronger reversal below.
  - A selected birth link rarely lies inside an assigned group. The pair that fills a ring often crosses sectors.
  - Holes fade about as often by convergence as by a link breaking.
  - The holes topology finds do not close faster than plain statistics predict, and market-wide closing pressure says nothing about coming correlation. That agrees with studies 7, 27 and 45: market-wide ring summaries mirror the average correlation.
- **The best name for a ring is its birth link.** It is unique absent ties and about as stable as the drawn loop. How long the same stocks remain involved depends on the matching rule (study 58).
- **The unexpected result: stocks at the ends of a closing link reverse more,** overnight and over the next day.
  - It is not explained by liquidity, volatility, edge-of-structure measures, or the most similar ordinary pairs.
  - It is larger on stronger rings.
  - It came from a test fixed in advance (two-sided, Bonferroni 4) that predicted the opposite sign. So the effect has passed a fair test, but the reason is a guess. One reading, not tested: a closing-link stock is tied to two sides of a loop of industries. A late move that neither side shares is then unlikely to be news.
  - Over 5 and 21 days the intervals are too wide to tell.
- **It is the strongest H1 result here by the standard of its tests, and it is worth little in money:** 2.7% of the dollars, +0.03 if weighted up. Like study 53, it is a research finding that new data should confirm. On 303 other stocks it did not (study 55).

Results: [report.json](results/s54_ring_birth_and_closing/report.json) (first run: [report_first_run.json](results/s54_ring_birth_and_closing/report_first_run.json)), [follow_up.json](results/s54_ring_birth_and_closing/follow_up.json), [follow_up_2.json](results/s54_ring_birth_and_closing/follow_up_2.json), [follow_up_3.json](results/s54_ring_birth_and_closing/follow_up_3.json), [ring_links.csv](results/s54_ring_birth_and_closing/ring_links.csv) (every significant ring's two links, named), [vines.csv](results/s54_ring_birth_and_closing/vines.csv), [closings_by_quarter.csv](results/s54_ring_birth_and_closing/closings_by_quarter.csv), [link_pairs.csv](results/s54_ring_birth_and_closing/link_pairs.csv), [what_closing_predicts.png](results/s54_ring_birth_and_closing/what_closing_predicts.png).

## 55. Does study 54's closing-link result hold on 303 other stocks? (`s55_replication_new_stocks`)

*A research check on other stocks, not a book to trade: the trading book and all its numbers stay the 200's ([summary](#the-other-303-stocks-a-research-check-not-the-trading-book)).*

**Question.** Study 54 found, with a test fixed in advance, that stocks at the ends of a closing link reverse more: +2.95 bps per dollar at night and +6.82 over one day. One study can be luck. The size is also likely overstated: study 54 looked at four horizons and three kinds of ring stock, and this was the one that stood out, and the number picked for standing out tends to be larger than the truth. The clean check is new stocks with nothing changed.

**Method** (fixed and hashed before any of these stocks was downloaded: [DESIGN.md](results/s55_replication_new_stocks/DESIGN.md); the changes since are listed at its end, and none touched a test).

- **The stocks:** the rest of the S&P 500. These are every stock ranked after the 200 in the same October 27, 2026 fund holdings, none of them in the 200. There are 303: International Paper is left out because the vendor's adjusted prices for it are negative, and Dow Inc has no data. Median 289 eligible a day, against 193 in the 200. Same sources, checks and dates (2017 – November 9, 2026).
- **Everything rebuilt on the 303 alone, with no setting changed:** correlations, TDA groups, principal components, significant rings and their links, and the books.
- **Primary tests (two):** study 54's Part D regression, at night and over one day. The result replicates if the interval corrected for two tests (Bonferroni 2) lies above zero.
- **The code was checked first on the 200,** where it reproduces study 54's numbers exactly.

**The book on new stocks** (description, not a test):

| Before costs, 2017 – November 9, 2026 | The 200 (study 54) | The 303 new stocks |
|---|---:|---:|
| Night book (fast): Sharpe (95% interval) | 4.94 (4.12 to 5.85) | **5.78 (4.81 to 6.80)** |
| …before 2024 / 2024 on | 5.38 / 3.90 | 5.65 / 6.11 |
| …bps a day | 1.95 | 2.01 |
| 1-day book: Sharpe (95% interval) | 0.66 (−0.08 to 1.47) | 1.02 (0.33 to 1.84) |
| Stocks eligible a day (median) | 193 | 289 |
| Significant rings a day (median) / days with one | 3 / 92% | 2 / 85% |
| Closing-link stocks' share of the night book's dollars | 2.7% | 1.5% |

The book earns about the same per dollar on stocks it never saw. Its Sharpe is higher because it spreads the same bet over 1.5 times as many stocks: day-to-day risk falls roughly with the square root of the number of separate bets, and 4.94 × √1.5 ≈ 6.0. This is a test on new stocks, not on new time: the dates are the same, the list has the same hindsight, and these smaller stocks cost more to trade, so study 52's after-cost numbers do not carry over.

**Primary result: it does not replicate.**

| Closing-link stocks minus other held stocks, bps per dollar | The 200 (study 54) | The 303 new stocks | New stocks, 2-test interval | Replicates? |
|---|---:|---:|---:|:---:|
| **Night** | +2.95 (1.01 to 5.04) | **+1.12 (−1.02 to 3.55)** | −1.22 to 3.98 | no |
| **1 day** | +6.82 (2.91 to 11.32) | **+1.69 (−2.64 to 6.52)** | −3.20 to 7.02 | no |

- **The sign is the same, but the size is about 40% of study 54's at night and 25% over one day,** and neither interval rules out zero.
- **How much the failure alone says.** The new test is about as precise as the old one. Had the true effect been as large as in the 200, a test this size would have passed about 6 times in 10 at night and 3 times in 4 over one day (a rough normal approximation from the interval widths). So the failure alone does not prove the effect is zero. The stronger evidence is the smaller estimates. The 1-day size seen in the 200 (+6.82) lies just outside the new interval.

**Secondary results** (reported, not tests):

- **Study 54's extra controls** (volatility, nearest-stock correlation, no TDA group, average correlation): +1.11 at night, +1.55 over one day. Unchanged.
- **Against look-alike pairs:** closing-link ends minus the ends of the most similar ordinary pairs, +2.21 (−0.42 to 5.13) at night (the 200: +4.26) and −0.45 (−5.56 to 4.73) over one day (the 200: +8.98).
- **Stronger against weaker rings: reversed.** At night, strong-ring ends −0.18 and weak-ring ends +2.54; strong minus weak −2.72 (−6.21 to 0.59). In the 200 it was +2.60 (−1.33 to 6.49). Neither is certain, so "larger on stronger rings" does not hold up.
- **The book of closing-link stocks only** (about 4 stocks a day):
  - Night: Sharpe 0.97 (0.34 to 1.63), 2.48 bps a day. The same number of held stocks at random: median 0.51 (middle 95%: −0.14 to 1.18), and 8% of random draws do at least as well (the 200: 1.39, and 1%). Look-alike ends 0.20; closing minus look-alike +0.77 (−0.04 to 1.59).
  - One day: 0.26 (−0.18 to 0.75) against a random median of 0.14; 34% of draws do at least as well (the 200: 1.09, and none).
- **Do closing-link pairs come together over 63 days** more than look-alike pairs? +0.008 (−0.016 to 0.033): no, as in the 200.

**What it means.**

- **Study 54's closing-link effect did not replicate.** The most likely reading is that most of its size was luck, plus the inflation that comes from picking the number that stood out. If a real effect remains, it is near 1 bps per dollar at night: too small to detect with these stocks, and worth nothing to the book on 1.5% of its dollars. Its link to ring strength reversed.
- **Study 54's "no" answers stay "no":** the pair that fills a ring does not come together faster than plain statistics predict.
- **The more useful result is the reversal itself:** with every rule fixed on the 200, it earns the same per dollar on the other 303 stocks of the S&P 500, before and from 2024. That says the effect is general. It does not make a book of these stocks, or of all 500, the recommendation: they are smaller, cost more to trade, and their costs were not measured.
- **Tested next, in study 56:** study 53's yearly-ring volume lead (it reversed), the late-volume weight (it held), and TDA's gain in the book (smaller).

Results: [report_rest.json](results/s55_replication_new_stocks/report_rest.json) (the new stocks), [report_200.json](results/s55_replication_new_stocks/report_200.json) (the code check on the 200), [DESIGN.md](results/s55_replication_new_stocks/DESIGN.md) with [DESIGN.sha256](results/s55_replication_new_stocks/DESIGN.sha256).

## 56. The book's other claims on the 303 new stocks (`s56_new_stocks_book_claims`)

*A research check on other stocks, not a book to trade: the trading book and all its numbers stay the 200's ([summary](#the-other-303-stocks-a-research-check-not-the-trading-book)).*

**Question.** Study 55 showed that the night book holds on the other 303 stocks of the S&P 500. Four more claims rested on the 200 alone. Two were found after looking: the late-volume weight (studies 48–49) and the yearly-ring lead (studies 51, 53). The other two are TDA's gain in the book (studies 45, 49). The new stocks test each once, with nothing changed.

**Method** (fixed and hashed before any of these numbers was computed on the new stocks: [DESIGN.md](results/s56_new_stocks_book_claims/DESIGN.md)).

- Same stocks, dates and rebuilding as study 55.
- **Four primary tests, Bonferroni 4.** A claim replicates if its interval corrected for four tests lies above zero.
- **Written down in advance: how likely each test was to pass if the 200's size were true.** About 98% for the volume effect and 88% for TDA in the day + night book, but only 46% for the ring lead and 36% for TDA in the night book. So a failure of the last two would say little by itself.
- **The code was checked first on the 200,** where it reproduces every published number exactly.
- **Same methods, same shape.** Every piece is rebuilt on the 303 with the same settings, and the TDA groups come out alike: median group size 2 on both, 63% of stocks grouped (69% on the 200), 84% of groups inside one sector (90%), average correlation inside a group 0.56 (0.57). Details in [group_shapes_rest.json](results/s56_new_stocks_book_claims/group_shapes_rest.json) and [group_shapes_200.json](results/s56_new_stocks_book_claims/group_shapes_200.json) (added after the results, as description).

**Primary results.**

| Claim (before costs, 2017 – November 9, 2026) | The 200 | The 303 new stocks (95% interval) | New stocks, 4-test interval | Replicates? |
|---|---:|---:|---:|:---:|
| P1. Late moves on a crowded last hour reverse more: heaviest minus lightest third of late concentration, bps per dollar (study 48) | +1.34 | **+1.83 (1.23 to 2.43)** | 1.10 to 2.54 | **yes** |
| P2. …and more so on yearly H1 ring stocks: the interaction, bps (study 51) | +3.92 | **−3.24 (−5.98 to −0.49)** | −6.65 to 0.45 | no: the opposite sign |
| P3. TDA groups add to the night book: Sharpe, TDA + PCA minus PCA only (study 49) | +0.35 | +0.12 (−0.35 to 0.62) | −0.49 to 0.75 | no |
| P4. TDA groups add to the day + night book: the same (studies 45, 49) | +0.61 | +0.34 (−0.12 to 0.84) | −0.26 to 0.95 | no |

**The late-volume weight holds** (P1, with secondaries S1 and S2).

- **Per dollar, the reversal grows with late concentration:** 0.79 bps in the lightest third, 1.55 in the middle, 2.62 in the heaviest (the 200: 1.11, 1.67, 2.45). The gap is +1.78 before 2024 and +1.95 from 2024.
- **In the book:**

| Night book on the new stocks | Without the weight | With it | Change in Sharpe (95% interval) | Change in bps a day |
|---|---:|---:|---:|---:|
| Fast (filled at 3:50) | 5.54 | 5.78 | +0.24 (−0.01 to 0.49) | +0.18 (0.14 to 0.23) |
| Worked 3:50–4:00 | 4.53 | 4.80 | +0.27 (0.05 to 0.50) | +0.16 (0.12 to 0.21) |

  On the 200 the weight added +0.17 and +0.18. It was chosen after looking at the 200; on stocks it never saw it does at least as well.

**The yearly-ring lead does not hold** (P2, with S3–S5).

- **On the new stocks the volume effect is smaller on yearly-ring stocks,** not larger: −3.24. The 95% interval is below zero, though not after the 4-test correction.
- **Strong rings carried the lead in the 200** (+7.41). Here they are the most negative: −5.58 (−9.93 to −1.57), against −0.85 on weak rings.
- **Against 500 block shuffles** (study 53's fair version), 97.6% of shuffles give a larger value; in the 200, 1.4% did. With the plain between-groups measures in the model, the value is −4.38.
- **So study 53's lead was a feature of the 200, not of rings.**

**TDA's gain in the book is smaller on the new stocks** (P3 and P4, with S6–S8).

| Sharpe before costs, fast night | The 200: night | The 200: night + day arm | New stocks: night | New stocks: night + day arm |
|---|---:|---:|---:|---:|
| TDA + PCA (the book) | 4.94 | 5.31 | 5.78 | 6.70 |
| PCA only | 4.59 | 4.70 | 5.66 | 6.36 |
| Plain clustering groups + PCA (as many stocks grouped as TDA) | 4.72 | 4.88 | 5.45 | 6.27 |

| Difference in Sharpe (95% interval) | The 200 | The 303 new stocks |
|---|---:|---:|
| Day arm alone: TDA + PCA minus PCA only | +0.46 (0.16 to 0.79) | +0.33 (−0.03 to 0.72) |
| Night, TDA groups minus plain clustering, each blended with PCA | +0.21 (−0.16 to 0.54) | **+0.32 (0.07 to 0.61)** |
| Night + day, the same | +0.43 (−0.03 to 0.73) | **+0.43 (0.13 to 0.80)** |
| TDA half alone minus PCA half alone, night | −0.44 (−1.12 to 0.21) | −1.10 (−1.87 to −0.31) |
| The nearest-peer (H0 merge height) weight: the book minus the book without it | +0.14 (0.06 to 0.24) | **+0.13 (0.04 to 0.24)** |

- **TDA groups are better groups than plain clustering, again.** On the new stocks, plain groups add nothing to PCA (−0.21 at night, −0.09 for night + day), while TDA groups add a little (+0.12, +0.34). TDA beats plain clustering by +0.32 and +0.43, and both are certain at 95%. This comparison was fixed in advance as a secondary result, not as a corrected test.
  - Plain clustering is cut at the group count that groups as many stocks as TDA does each day (181 a day). The 200's fixed cut of 100 groups would group 237 of these stocks and does worse still (TDA minus plain +0.69 at night).
- **But on these stocks PCA alone is strong, and TDA adds a third to a half as much to it as in the 200.** Neither gain is certain. The advance power estimate assumed the precision seen on the 200. The interval on the 303 includes both zero and the 200’s +0.61. Comparing the two estimates requires accounting for their shared dates.
- **The nearest-peer weight holds** (+0.13 against +0.14 on the 200).

**The books on the new stocks** (description): the night book worked 3:50–4:00 scores 4.80 (3.96 to 5.67), the day arm 3.91 (3.17 to 4.78), and night + day 6.70 (5.88 to 7.51), all before costs. The day arm is weaker from 2024 (4.21 before, 3.11 from); the night book is not.

**What it means.**

- **The effects the strategy uses also appear on stocks it was not built on:** the night reversal, the day arm and the late-volume effect, at about the same return per dollar. The dates are the same as before, so this is new stocks, not new time. The trading book stays the 200: these smaller stocks cost more to trade, and their costs were not measured.
- **Both H1 ring results that plain measures did not reproduce failed on new stocks:** study 53's volume lead (reversed here) and study 54's closing-link effect (study 55). The ring findings of this project look like features of one sample.
- **What TDA contributes to the book, on the evidence of both sets:**
  - H0 groups that beat plain clustering;
  - a nearest-peer weight worth about +0.13;
  - a smaller, uncertain gain on top of the standard factor hedge (+0.12 at night and +0.34 for night + day on the new stocks, against +0.35 and +0.61 on the 200).

Results: [report_rest.json](results/s56_new_stocks_book_claims/report_rest.json) (the new stocks), [report_200.json](results/s56_new_stocks_book_claims/report_200.json) (the code check on the 200), [DESIGN.md](results/s56_new_stocks_book_claims/DESIGN.md) with [DESIGN.sha256](results/s56_new_stocks_book_claims/DESIGN.sha256).

## 57. Research with more stocks: peer quality and ring formation on the 303, and the whole S&P 500 (`s57_more_stocks_research`)

*Research on more stocks, not a book to trade: the trading book and all its numbers stay the 200's ([summary](#the-other-303-stocks-a-research-check-not-the-trading-book)).*

**Question.** Studies 55–56 checked trading effects on the other 303 stocks. This study asks research questions that need no book:

- **Part A:** do TDA's peers beat plain clustering on stocks they were never tuned on? This is the clearest TDA result on the 200 (study 42).
- **Part B:** does study 54's description of how rings are born and close hold on the 303?
- **Part C:** what does the whole S&P 500 look like as one set of 503 stocks?

**Method** (fixed and hashed before any of these numbers was computed on the new stocks: [DESIGN.md](results/s57_more_stocks_research/DESIGN.md)).

- **Part A, a test, as study 42.** Every 20 traded days, groups are built from the past 252 days. Each stock is scored by how well its move over the next 20 days correlates with its group's average move (itself left out). Two methods are compared on the stocks both of them group, and the 95% interval comes from blocks of 6 windows.
  - Primary (two tests, Bonferroni 2, before and from 2024): TDA minus average linkage cut to group as many stocks as TDA.
  - Study 42's fixed cut of 100 groups lumps the 303 into large groups (study 56), so the matched cut is the fair rival.
  - If the 200's sizes were true, this test would pass about 91% of the time before 2024 and almost always from 2024.
- **Part B, description with pass marks set in advance:** study 54's Parts A and B rerun unchanged, with six statements to check.
- **The code was checked first on the 200,** where it reproduces study 42 and study 54 exactly. On the 200 the matched cut averages about 95 groups, close to study 42's 100.

**Part A: TDA's peers beat plain clustering on the new stocks too.**

| Peers' correlation over the next 20 days: difference (95% interval) | The 200, before 2024 | The 200, from 2024 | The 303, before 2024 | The 303, from 2024 |
|---|---:|---:|---:|---:|
| **TDA minus average linkage grouping as many stocks** (the test) | +0.008 (0.005 to 0.011) | +0.019 (0.014 to 0.023) | **+0.022 (0.016 to 0.029)** | **+0.019 (0.015 to 0.023)** |
| …its 2-test interval | | | 0.015 to 0.030 | 0.015 to 0.024 |
| TDA minus average linkage, 100 groups (study 42's cut) | +0.006 | +0.016 | +0.043 | +0.050 |
| TDA minus SEC industry codes, 4 digits | +0.038 | +0.095 | +0.054 | +0.060 |
| TDA minus sectors | +0.17 | +0.20 | +0.13 | +0.13 |
| TDA minus each stock's 3 nearest stocks | +0.015 | +0.014 | +0.008 | +0.008 |
| TDA's own score, on the stocks both methods group | 0.62 | 0.65 | 0.64 | 0.68 |

- **It replicates in both periods,** and before 2024 by more than on the 200.
- **The size, in plain terms.** Over the next month, a stock's move correlates about 0.64 with the average of its TDA peers, against about 0.62 with peers from plain clustering. The gap is small, but its interval is narrow and well above zero.
- **Against the alternatives a desk would use,** TDA peers beat SEC industry codes by 0.05–0.06 and sectors by 0.13.
- **The fair comparison needs a matched cut.** With study 42's fixed 100 groups, plain clustering looks much worse on the 303 (+0.04 to +0.05), only because 100 groups lumps 303 stocks into large groups.

**Part B: the description of how rings are born and close holds.**

| Study 54's statement | The 200 | The 303 | Holds? |
|---|---:|---:|:---:|
| B1. At most 1% of birth links lie inside an assigned TDA group | 0% inside one group | 0.1% | yes |
| B2. Closing links join different sectors more often than birth links | 22% within one sector, against 42% | 18% against 40% | yes |
| B3. The closing link is the least stable: found again the next day (birth link / closing link / loop) | 78 / 66 / 81% | 76 / 64 / 78% | yes |
| …and 21 days later | 25 / 11 / 30% | 19 / 11 / 21% | yes |
| B4. The birth link is about as stable as the drawn loop | 3 points apart | 2 points apart | yes |
| B5. Median days on a coordinate-matched track / above the ceiling (full file) | 363 / 18 | 458 / 16 | yes |
| B6. Rings fade by both routes: share of the closed holes that converged | 43% of 131 | 45% of 138 | yes |

The other descriptions agree too:
- birth links correlate 0.35 and closing links 0.20 (the 200: 0.32 and 0.17);
- the matching day to day is as clean (95% of matched bars share a link stock);
- fading is again not tied to the market's correlation (quarterly rank correlations −0.17 and +0.27, against −0.22 and +0.30).

So study 54's description repeats on the 303 as its pass marks were written, while the return effects built on rings (studies 53–54) did not (studies 55–56). Two marks are weaker than their first wording (study 58). B1 holds because birth links almost never fall inside one group, but only about half join two different groups; the rest touch a stock with no group. B5's long tracks come from matching diagram points by position alone; when consecutive days must share a named stock, the typical track lasts about a month (24 sessions on the 200, 29 on the 303).

**Part C: the whole S&P 500 as one set** (503 stocks; description only, since it contains the 200).

| Median over traded days, 2017 – November 9, 2026 | The 200 alone | The 303 alone | All 503 |
|---|---:|---:|---:|
| Stocks eligible / in a TDA group | 193 / 133 | 289 / 181 | 482 / 317 |
| TDA groups; the largest | 43; 13 | 55; 21 | 95; 24 |
| TDA groups inside one sector | 90% | 84% | 89% |
| Average correlation inside a group: TDA / plain clustering grouping as many stocks | 0.57 / 0.55 | 0.56 / 0.54 | 0.59 / 0.58 |
| Peer score, TDA minus plain clustering (matched), before / from 2024 | +0.008 / +0.019 | +0.022 / +0.019 | +0.010 / +0.017 |
| Significant rings a day; days with one | 3; 92% | 2; 85% | 3; 97% |
| Holes significant at least once / closed by November 9; share of the closed that converged | 142 / 131; 43% | 148 / 138; 45% | 190 / 169; 50% |
| Study 54's six ring statements (B1–B6) | hold | hold | hold |

- **The two sets mix.** On the 503, 47% of TDA groups hold stocks from both sets. A grouped stock from the 200 finds 42% of its group-mates among the 303, and 98% of rings hold stocks from both sets.
- **Adding the 303 reshuffles the 200's groups somewhat.**
  - Of the pairs from the 200 that share a group when the 200 are grouped alone, 58% still share one among the 503.
  - On the stocks grouped both ways, the adjusted Rand index is 0.83. (This is a standard score of how alike two groupings are: 1 means identical, 0 means no more alike than chance.)
  - The 303's groups change less: 76% of pairs stay together, with an index of 0.94.
- **The 200's stocks find better peers in the larger set.** Consider the 200's stocks that are grouped both ways. Peers chosen among all 503 track their next 20 days better than peers chosen among the 200 alone: +0.018 (0.013 to 0.022) before 2024 and +0.028 (0.024 to 0.031) from 2024. This is a research result, not a change to the book. Hedging with those peers would mean trading the 303, whose costs were not measured.
- **Rings among the 503** follow the same account. Position-matched tracks are longer (a median of 554 days, 16 of them significant), which says more about the matching than about how long a ring keeps its stocks (study 58), and half fade by converging. Ring stocks come slightly more from the 200 (45% of ring stock-days, against 40% of eligible stock-days).

**What it means.**

- **TDA's peer-finding result holds on stocks it was not tuned on.** TDA peers beat plain clustering on the 303 (a test fixed in advance) and on all 503 (description), by about 0.01–0.02 in correlation, and they beat industry codes and sectors by more. Among ways of dividing stocks into groups, this is the best-supported TDA result; peers fitted stock by stock track better still (study 58).
- **The description of rings repeats; the return effects built on rings did not.** Study 54's six pass marks hold on the 303 and on the 503 (Part B, C4), with the two qualifications above. The ring effects on returns failed on the 303 (studies 55–56).
- **A larger pool of stocks gives the 200's stocks better peers.** This raises a question for later: hedging the 200 with peers drawn from a wider list. It could matter for the book only once the wider list's trading costs are measured.

Results: [report_rest.json](results/s57_more_stocks_research/report_rest.json) (Parts A and B on the 303), [report_all.json](results/s57_more_stocks_research/report_all.json) (Part C), [report_200.json](results/s57_more_stocks_research/report_200.json) (the code check), [DESIGN.md](results/s57_more_stocks_research/DESIGN.md) with [DESIGN.sha256](results/s57_more_stocks_research/DESIGN.sha256).

## 58. Independent equity audit

[Full report, figures and replication commands](results/s58_astra_audit/README.md)

- **Peer quality.** H0 continues to beat matched average linkage. Fitting each stock to its ten nearest neighbors reduced squared tracking error by 21–24% versus volatility-scaled H0 peers. The 303 stocks can also supply signals without becoming positions. Subtracting their peer ranks did not improve the trading book.
- **H1.** The original B1 numerical test passes. Only 48.7% of the 200’s selected birth links and 42.5% of the 303’s connect two assigned groups. Long matches in the diagram need not preserve the identities of the companies.
- **Trading.** A common threshold for skipping weak signals improved full-history results at similar risk in an exploratory test. At unit gross it increased opening-auction participation substantially. The recent-period evidence remains inconclusive.
- **Follow-up.** The open leads are tested in [study 60](#60-closing-the-leads-from-astras-audit-s60_astra_leads); the deck and the headline are checked in study 59.

## 59. Checking the headline, the presentation and TDA's place in the book (`s59_slide_check`, by Astra)

[Full report](results/s59_slide_check/README.md) · [design](results/s59_slide_check/DESIGN.md)

- **The headline reproduces exactly.** Read from the December 11 commit's saved daily returns: night fast + day arm 5.310, fast night 4.938, worked night 4.744 (largest daily difference below 3 × 10⁻¹⁶). Study 58's 4.15 is the worked night with the prior-year earnings calendar, a sensitivity check of the calendar, not a different headline (see "Knowing earnings dates in advance" above).
- **The TDA groups rebuild independently,** from the single-linkage tree with study 30's selection, on all 2,473 days.
- **The deck's charts match their sources** (6,044 plotted values; the three geometry images byte for byte). Three things to know when presenting it (the deck was not changed):
  - Slides 5 and 7 plot residuals from a regression fitted on the same year, which forces every cumulative residual to end at zero. They show the three triples moving together, not a reversal.
  - The tree on the slide is rebuilt on the 30 pictured stocks; on the full tree 388 of the 435 joining heights are lower.
  - On slide 8 the earliest merge (0.099) is GOOG with GOOGL, two share classes of one company. Without GOOG the first merge is at 0.337.
- **Where TDA's gain in the book comes from** (night fast + day arm, gross Sharpe; TDA + PCA minus the alternative + PCA, 95% interval):

| Alternative first half | Difference |
|---|---:|
| PCA alone (no first half) | +0.61 (0.31 to 0.96) |
| One cut of the same single-linkage tree | +1.63 (1.21 to 2.19) |
| Average linkage grouping as many stocks | +0.43 (−0.03 to 0.73) |
| Average linkage, 100 groups | +0.42 (0.03 to 0.71) |
| The TDA half without the nearest-peer weight | +0.20 (0.11 to 0.33) |
| Average linkage with the same persistence selection | +0.14 (−0.09 to 0.35) |
| Average linkage on exactly the TDA half's stocks | +0.13 (−0.06 to 0.28); fast nights alone +0.20 (0.04 to 0.35) |

  Persistence selection matters most: it turns the single-linkage tree from the worst grouping into the best, largely by choosing which stocks get a group at all. Given the same stocks, TDA's own groups beat average linkage by a little, certainly only on fast nights.
- **A timing slip in the day arm.** Its 10 a.m. holdings left out stocks whose 3:50 exit price turned out to be missing, which is not known at 10 a.m. (600 stock-days on 75 days). Holding them, with the exit read from the raw bar or the close, moves the night + day result from 5.310 to 5.287 and PCA alone from 4.700 to 4.698. The night book is unaffected: replacing its outcome check with the corporate-action rule changes no holding (study 58).

## 60. Closing the leads from Astra's audit (`s60_astra_leads`)

**Question.** Astra's audit (studies 58–59) left three open questions:

1. Per-stock peers track better than TDA groups. Do they also make a better hedge in the book?
2. Does the no-trade interval's gain depend on the 200's particular stocks?
3. Why do last year's earnings dates lower the Sharpe from 4.74 to 4.15?

**Method** (fixed and hashed before any number was computed: [DESIGN.md](results/s60_astra_leads/DESIGN.md)). Every date here has been seen before, so these are fair tests of the questions, not tests on new data. The code reproduces study 52 (4.938, 4.744, 2.197), study 58 and study 56's 303 book.

**1. Per-stock peers as the hedge (the test).** The book's TDA half is replaced by a *local half*:

- each stock's peers are its 10 nearest stocks, weighted by study 58's fit;
- each stock is bet against how far its 3:50 move is from its peers' moves, with the book's three tilts;
- each bet is hedged dollar for dollar with the stock's own peers.

For a group of two this gives the same trade as the TDA half. The PCA half is unchanged. Gross Sharpe, fast night, 2017 – November 9:

| | The 200 (the book) | The 303 (research check) |
|---|---:|---:|
| The book: TDA + PCA | 4.94 | 5.78 |
| Local + PCA | 4.88 | 6.00 |
| Local on the TDA half's stocks + PCA | 4.96 | 6.16 |
| **P1. Local + PCA minus the book** (two-test interval) | **−0.06 (−0.37 to 0.25)** | +0.22 (−0.15 to 0.61) |
| **P2. Same stocks, minus the book** (two-test interval) | **+0.02 (−0.23 to 0.27)** | **+0.38 (0.11 to 0.72)** |
| The halves alone: local minus TDA (95%) | +0.54 (0.05 to 1.08) | +1.12 (0.55 to 1.76) |
| …on the same stocks | +0.27 (−0.12 to 0.66) | +0.80 (0.36 to 1.34) |
| Worked timing, after the effective spread: local + PCA minus the book | +0.00 (−0.24 to 0.26) | no costs measured |

- **On the 200, the two hedges are interchangeable.** Neither test finds a difference, at either timing or after costs.
- **On the 303, the per-stock hedge is better.** On the same stocks the gain is certain after the two-test correction.
- **Alone, the per-stock half is better on both sets.** Part of that is breadth (it can trade every stock), but on the 303 it is better on the same stocks too.
- **So TDA groups are a good hedge, not the best one.** The book's numbers do not change, and nothing here makes the per-stock half the better choice for the 200. A forward test could run both side by side at no extra cost.

**2. The no-trade interval's break-even cost.** Study 58's rule gives zero weight to small leftover signals inside each half's neutral regression. Matched to the original book's risk, it carries about 65% of the gross exposure and gives up 0.21 bps a day before costs. It wins after costs if trading costs more than a **break-even** of 0.21 / (1 − 0.65) per gross dollar.

| | The 200 | The 303 |
|---|---:|---:|
| Break-even cost, bps per gross dollar a day (95%) | 0.61 (0.26 to 0.95) | 0.55 (0.18 to 0.92) |
| Measured cost (effective half-spread + fee) | 0.96 (0.99 for the rule's own book) | not measured; higher for smaller stocks |
| Net gain at matched risk, measured costs, bps a day | +0.10 (−0.02 to 0.22) | — |
| Sensitivity (not a choice): width ÷ 4 / ÷ 9, net gain on the 200 | −0.18 / +0.09 (0.02 to 0.17) | break-even 0.94 / 0.50 |

The break-even is about the same on both sets and below the 200's measured cost, so the gain is not peculiar to the 200's stocks. It is small, though: about +0.1 bps a day on a book earning 0.8 after costs. It needs a forward test, and it uses more of the opening auction per dollar (study 58). The rule stays a candidate with its settings frozen; the recommended book is unchanged.

**3. Why last year's earnings dates cost 0.6 of Sharpe** (the 200, worked timing). The proxy (last year's night + 364 days, ±1 session) holds 2,771 stock-nights on which the stock in fact reported:

- **Most are rescheduled reports.** 2,468 of them (89%) came within 14 days of last year's date, a median of 6 days off. The other 303 were further off or had no report a year earlier.
- **They carry the extra risk.** Removing the rescheduled nights' profit and loss cuts the proxy book's daily variance from 46.6 to 37.0; the irregular nights only take it to 45.1.

| Worked night, before costs | Sharpe | Daily risk, bps |
|---|---:|---:|
| Filing times (study 52, the headline) | 4.74 | 5.95 |
| Last year's dates (study 58) | 4.15 | 6.83 |
| Last year's dates, also skipping the rescheduled reports | 4.62 | 6.07 |
| Last year's dates, also skipping the irregular ones | 4.23 | 6.74 |

**Rescheduled reports explain almost all of the gap.** Large companies announce their report dates weeks ahead, so a desk with an earnings calendar would skip them. This data cannot show when each date was announced. Still, the realistic figure is near 4.6–4.7, not 4.15. The irregular filings, some of them possibly unannounced, account for the remaining 0.12.

**Through the last night before overnight trading** (December 13, after the results; entries to December 3, exit at the December 4 open; 17 more sessions). The book scores 4.92 fast and 4.73 worked (4.94 and 4.74 to November 9). P1 is −0.07 (−0.37 to 0.24) and P2 +0.01 on the 200, and +0.22 and +0.39 (0.13 to 0.72) on the 303: nothing changes. Those sessions have been looked at many times, so they add data but not a clean test. November 20 alone was +18.9 of the book's +20.8 bps over the 17 sessions.

Results: [report_200.json](results/s60_astra_leads/report_200.json), [report_rest.json](results/s60_astra_leads/report_rest.json), [daily_bps_200.csv](results/s60_astra_leads/daily_bps_200.csv), [daily_bps_rest.csv](results/s60_astra_leads/daily_bps_rest.csv).

## 61. Final numbers through December 3 (`s61_final_numbers`)

**Why.** The studies end their results on November 9, and the day-arm fix (study 59) came after study 52. For the report and slides, one window and one version are needed.

**What.** No new design. The one choice, fixed before running, is the end date: the last entry whose exit came before overnight sessions began (December 3, sold at the December 4 open). It reruns study 41's code with the weight (= study 52), the fixed day arm, every hedge with the weight, the late-volume effect, study 60's earnings and no-trade checks, and on the 303 the book, per-stock peers and the late-volume effect. Cut at November 9, each part reproduces its source study exactly.

**Results** (full list in [NUMBERS.md](results/s61_final_numbers/NUMBERS.md)):

- **The book:** fast 4.92 (4.08 to 5.76, 62% a year at 10x), worked 4.73 (3.85 to 5.60, 56%). After the effective spread, 2.50 fast and 2.18 worked.
- **Night + day:** 5.29 (4.54 to 6.20). TDA + PCA beats PCA alone there by +0.59 (0.28 to 0.92).
- **Hedges:** fitted per-stock peers tie TDA groups in the book (−0.07 fast, +0.01 worked). TDA groups beat sectors by +1.64 and one cut of the same tree by +1.93. Against plain clustering they gain +0.31, which is not certain.
- **The late-volume effect** is +1.30 bps per dollar (0.72 to 1.86) on the 200 and +1.86 on the 303. It was −4.7 over the 17 extra sessions, which is noise at that length. The weight still added return on those days: 1.05 → 1.22 bps a day fast.
- **The 303:** the book was flat over the 17 extra sessions (−0.02 bps a day).

## 62. Night + day after costs (`s62_night_day_costs`)

**Why.** Asked December 15 for the slides: once night + day is introduced, its numbers should be the ones quoted, costs included. On study 61's window only the night book had costs. The day arm's cost (study 35) was on an older book and ended November 9.

**What.** No new design: study 61's books with study 35's cost rules. The day arm enters at the morning spread. At 3:50 its exit and the night's entry are netted and pay the 3:50 spread. The opening auction has no spread, and the SEC fee applies throughout. The gross series and the night-alone costs reproduce study 61 exactly.

**Results** (NUMBERS.md, section 2):
- **After the effective spread:** night fast + day 1.52 (0.70 to 2.33), 24% a year at 10x; worked + day 1.33. The night alone: 2.50 fast, 2.18 worked.
- **Adding the day arm after costs:** −0.98 (−1.59 to −0.45), certain. It adds 1.25 bps a day before costs and 1.32 bps a day of modeled costs (1.23 spread, 0.09 fees), because its morning trades pay about twice the 3:50 spread. At the midpoint it still adds +0.40, which is not certain.
- **TDA + PCA minus PCA only in night + day, after the spread:** +0.25 (−0.08 to 0.52), not certain.
- **So** after rough costs the night arm alone is the book to test. The day arm would need much cheaper morning trading to help.

## How the intervals are computed

Every 95% interval in this file uses the same method (`tdaeq/evaluate.py`: `sharpe_ci`, `sharpe_difference_ci`, `block_resamples`).

- **Block bootstrap.**
  - Cut the daily returns into 60-day blocks.
  - Build a fake history of the same length from blocks picked at random, with replacement.
  - Compute its Sharpe. Repeat 1,000 times (4,000 in study 27).
  - The interval runs from the 2.5th to the 97.5th percentile.
  - Blocks rather than single days, because calm and turbulent days come in runs. Shuffling single days would make results look steadier than they are. 20- and 120-day blocks give the same answers.
- **Comparisons (A minus B)** resample both strategies on the same blocks, so shared good and bad stretches cancel. "Certain" means the interval of the difference excludes zero. Two similar books (daily correlation 0.98) can show a small gain as certain. Two dissimilar books (0.88) need a larger gain for the same certainty.
- **Two periods.** Results are also given before 2024 and from 2024 on. A gain that appears in only one period is treated with suspicion.
- **Many tests at once.** When many ideas are tried together, the interval is widened to keep the overall error at 5% (Bonferroni: 99.6% for study 27's 13 tests). The gain must also be positive in both periods.
- **Not covered by the intervals:**
  - picking the best of many versions (e.g. the TDA share in study 31);
  - having looked at 2017 – November 9 many times;
  - trading costs.

## Caveats that apply to everything

- **The stock list was chosen with hindsight.** It is the 200 largest US stocks as of 2026, and sector labels are a 2026 snapshot. Anything that holds one kind of stock for a long time is flattered by this (measured in study 9). Short-term reversal signals are much less affected.
- **Returns are before costs except in studies 12, 35, 41 and 42**, with trades assumed to fill at the close or the open (or, from study 10 on, at the last trade price 10 minutes before the close).
- **The open price.** Through study 35 the "next open" is the daily bar's open: the first trade of the day, which is the opening auction price on only 54–73% of stock-days. It flattered every night book by about 0.6 Sharpe. From study 36 on, the book is sold at the official opening-auction price (study 36).
- **Split and spin-off nights.** Through study 36 the book could hold a stock through a wrongly adjusted spin-off (for example RTX's fake −71% night in April 2020). From study 37 on it does not (see the errors section).
- **Earnings dates are taken from SEC filings made after the event.** A desk with an earnings calendar would know almost all of them in advance, but this data cannot show it. With calendars built from last year's dates the fast book scores 4.37 instead of 4.77 (study 41). Almost all of that gap comes from reports that moved a few days from last year's date, which a calendar would show (study 60).
- **The stock list is from October 2026 holdings of a large-company fund (IVV),** so companies that shrank or disappeared are missing.
- **Close-to-close results use the close as both signal and trade price.** That includes the headline numbers of studies 3, 4 and 9.
- **The late-volume weight was chosen after seeing its effect** (study 48). Its pre-set per-dollar test passed, but the weighting was not designed in advance, and the 17 unseen days are too few to confirm it. In a separate research check on 303 other stocks, the per-dollar effect held (study 56). Study 41 keeps the book without it.
- **No date before November 10, 2026 is unseen.** The old experiments looked at 2024 onward, and studies 8 and 9 scored several learners on 2019 onward. Only new data is a clean test. Study 55's 303 stocks are new stocks, but not new time.

## Errors found and fixed in this pass

- **Spin-offs adjusted wrongly by the data vendor (found December 8, study 37).** On April 2, 2020, RTX (then United Technologies) spun off Carrier and Otis. The adjusted prices show this as a fake −71% night. The book held RTX that night, and the fake move made April 2, 2020 its "worst day" (−72 bps, −7.2% at 10x). Smaller fake moves: TT −12% (2020), MMM +7% (2024), WDC +12% (2025), TDG +6% (2025). Splits are adjusted correctly.
  - **Fix, from study 37 on:** no stock is held through a night where its price adjustment changes by more than 3%: a split, spin-off or special dividend, 82 stock-nights in ten years. A desk knows these dates weeks ahead. That day's return is also replaced by SPY's in the 252-day history, so one bad day does not distort a year of correlations (`tdaeq.data.corporate_actions`).
  - **Effect on the recommended book (fast timing, daily open):** Sharpe 5.09 → 5.39. Skipping the nights gives +0.25, of which the RTX night alone is +0.23. The cleaner history gives +0.05. Any cutoff from 2% to 10% gives the same 5.39.
  - **Studies 1–35 were not re-run.** Their numbers include the error. The headline above uses study 41, which has the fix.

- **Found by Astra's review (study 42, December 8).**
  - **Study 2 scored rivals on different stocks.** On identical stocks TDA peers lead plain clustering slightly instead of tying it (section 2).
  - **Study 27's text** gave the wrong window (252 days) for its sizing measures; the code used 120.
  - **Study 38's mechanism test** mixed scaled and unscaled returns; re-run (section 38).
  - **Capacity** was measured against entry volume only; the exit against the opening auction is the tighter limit.
- **Found by Astra's audit (studies 58–59, December 13).**
  - **Birth links "always bridge two TDA groups"** (study 54) overstated it: they almost never lie inside one group, but only about half join two assigned groups; the rest touch a stock with no group. Corrected in sections 54 and 57.
  - **"A hole lasts about a year"** (study 54) depended on matching diagram points by position alone. When consecutive days must share a named stock, the typical track lasts about a month. Corrected in sections 54 and 57.
  - **The blend's neutrality** was described as neutral inside every group and to every component. Only each half is; the blend is cash and SPY neutral, with a median largest net group position of 2.1% of gross.
  - **The day arm's 10 a.m. holdings** used whether the 3:50 exit price existed (600 stock-days). Corrected result 5.29 instead of 5.31 (section 59).
  - **Study 56's design** called its four-test interval 99.375%; it is 98.75%. The code was right.
  - **Study 54's vineyard** printed a missing link as the panel's last stock ("ZTS-ZTS"); found December 12, fixed, no result affected.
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
| Recommended book: late move at 3:50, half TDA + half PCA hedge, reporters out, late-volume weight (study 52, official open) | 4.9, 63% a year at 10x | 39% a year at 0.2¢ a share and midpoint fills; break-even 0.81¢ | Profitable only with very cheap execution |
| Recommended book at 3:50, paying what typical trades paid (study 52) | 4.9 | Net Sharpe 2.5, 25% a year at 10x | Depends on execution; 0.5 if crossing the quoted spread |
| **Recommended book, 3:50 signal worked to 4:00, paying what typical trades paid (study 52)** | **4.7** | **Net Sharpe 2.2, 21% a year at 10x** | **Historical VWAP scenario. Sharpe 0.1 crossing the quoted spread. See study 58 for calendar and size checks** |
| Recommended book, closing auction in and opening auction out (study 52) | 2.2 | Net Sharpe 1.6 after the SEC fee, 15% a year at 10x; 0.6 from 2024 on | Fading: the close-to-open reversal is near zero from 2023 (study 36) |
| Day arm, 10:00–3:50 (studies 33–35, 45) | 3.1 | Net Sharpe −1.3 at the effective spread; 2.7 at the midpoint | Depends on execution, which this data cannot measure |
| Night fast + day arm (studies 45, 52) | 5.3 | Not measured on the final data (5.42 → 1.66 at the effective spread on the old open, study 35) | The best book before costs; TDA's clearest trading gain (+0.62 over PCA alone) |

Next steps:

1. **Forward test with paper orders** at 3:50 (and in the auctions), to measure real fill prices against the midpoint. This is the deciding test, since from 2024 on most of the gain comes between 3:50 and the close. Two frozen variants can be scored alongside at no extra cost: the no-trade interval (studies 58, 60) and the per-stock peer half (study 60).
2. **After 23/5 trading (from December 6, 2026):** check that the daily bars still mean the 9:30 auction and the 4:00 close, then repeat study 36's night pieces once a few months of nights exist.
3. **A stock list without hindsight,** widened to mid-size stocks, and peer quality (with coverage) re-scored on it. Studies 55–57 used the rest of the S&P 500 as a research check, not as a wider book, and peer quality held there (study 57); the hindsight remains, since all 503 are today's S&P 500.
4. **An earnings calendar as it was known at the time,** to replace the SEC filing times. Study 60 narrows what is at stake: about 0.1 of Sharpe, from the irregular filings, not 0.6.
5. **Financing, price impact and opening-auction size** at $100M gross. None can be measured with this data; the exits are large next to the opening auction (study 42).

On the TDA side, the clearest result is peer quality: on identical stocks, TDA peers track a stock's future moves slightly better than plain clustering and far better than sectors or industry codes (studies 2, 42). It also holds on the other 303 S&P 500 stocks, in a test fixed in advance (study 57). A plain per-stock method, each stock's fitted mix of its 10 nearest stocks, tracks better than any grouping (study 58), and as the book's hedge it matches the TDA groups on the 200 and beats them on the other 303 (study 60): the book needs a good peer-neutral half next to PCA, and TDA groups are one, not the best. In the book they are worth keeping as one of two hedges, though after costs the gain over PCA alone is not certain (+0.06 without the late-volume weight, +0.02 with it; studies 41, 52). In a separate research check on the other 303 S&P 500 stocks, TDA groups again beat plain clustering in the blend (+0.32 at night, +0.43 with the day arm), but their gain over PCA alone is smaller than on the 200 and not certain even before costs (+0.12, +0.34; study 56). H1 rings (studies 38, 43, 45, 46), groups built from other pieces of the return (study 39), and persistence of the late moves themselves on the peer map (study 47) were tried and did not help the book. Two H1 results were not reproduced by a plain measure, both small, and neither held on new stocks. On stocks on long-lived rings, a quiet last hour marked late moves that do not reverse overnight (studies 51, 53; found after looking, p = 0.014); on the other 303 stocks the effect reversed (study 56). Stocks at the ends of the pair that fills a ring reversed more at night and over the next day (study 54; a pre-set test, but with the opposite sign to the prediction), but the same test on the other 303 S&P 500 stocks did not confirm it (study 55). The pair that fills a ring does not forecast that its stocks come together, and ring closings say nothing about the market's coming correlation (study 54). The description of how rings are born and close repeats on the 303 and on all 503 (study 57), with two parts weaker than first worded (study 58), but the return effects built on rings did not hold on new stocks. For explaining the structure, the persistence diagram has a plain reading: a group with a long bar lasts for years, and the long-lived peers are real business twins; rings come and go within weeks (study 44). A Mapper picture of the universe is the one remaining idea, for the report rather than the book.
