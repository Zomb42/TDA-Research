# Review: what changed in the equity study, November 19 – December 3, 2026

Studies 20–31. Full details are in [RESULTS.md](RESULTS.md). All numbers are **before trading costs** and cover 2017 – November 9, 2026 unless marked. "Certain" means the 95% interval (60-day block bootstrap) does not include zero; method in [RESULTS.md](RESULTS.md#how-the-intervals-are-computed).

## In one paragraph

Two weeks ago the best strategy was the late-day reversal hedged with TDA peer groups. It had a Sharpe of 2.2, and only the auction-to-auction version survived measured costs. Since then:

- Four improvements stacked:
  - reading the signal at 3:50;
  - rebuilding groups daily;
  - ranking the signal;
  - leaving out stocks that report earnings that night.
- Blending the TDA book with a standard principal-component (PCA) hedge added more.
- One topological idea added a little more: weighting each stock by its nearest-peer distance, which is its H0 merge height.

The best book now has a Sharpe of 5.1 if it trades at 3:50, and 3.9 if it needs ten minutes to trade. On TDA's role: the standard factor hedge (PCA) beats the TDA groups on their own. A 10–30% TDA share makes the PCA book certainly better at the fast timing, but not certainly at the realistic ten-minute timing. The topological step that clearly matters is **reading the H0 tree by persistence** (HDBSCAN's selection). Without it, the groups chain together and the hedge loses 1.7 Sharpe.

## The best book now

Every trading day:

1. **Signal.** log(price at 3:50 ÷ average traded price since the open), ranked across the day's stocks from −0.5 to +0.5.
2. **Leave out** tonight's earnings reporters (from SEC filing times).
3. **TDA book.** Bet against the signal. Hold equal dollars long and short inside every TDA group, with no SPY exposure. Weights are 1/variance × (0.5 to 1.5 by nearest-peer closeness).
4. **PCA book.** The same bet, neutral to SPY and to the top 15 principal components.
5. **Combine 50% TDA + 50% PCA** and rescale to $1 gross. Sell everything at the next open. Code: `late_day.recommended`.

Any TDA share from 20% to 50% scores the same within noise. 30% is the top of the curve but only +0.06 / +0.11 over 50/50, and 50/50 is slightly better from 2024 on, so the book stays 50/50.

| Book | Fast: signal and fill at 3:50 | Ten minutes: signal 3:40, filled 3:40–3:50 |
|---|---:|---:|
| **50/50 (recommended)** | **5.13** (4.32 to 6.17) | **3.85** (3.07 to 5.07) |
| 30% TDA + 70% PCA (top of the share curve) | 5.19 | 3.97 |
| PCA alone | 4.90 | 3.84 |
| TDA book alone | 4.10 | 2.97 |
| Original book from two weeks ago (3:40 signal, TDA only) | 2.21 | 2.21 |

The ten-minute column is the realistic one: you need time to compute the book and work the orders.

**From the original 2.21 to the TDA book alone 4.10**, one change at a time (fast timing, same data and dates; each step's gain has a 95% interval):

| Step | Sharpe | Average day | Daily volatility | Gain from this step |
|---|---:|---:|---:|---:|
| Original: 3:40 signal, filled at 3:50, raw signal, groups rebuilt every 5 days | 2.21 | 1.41 bps | 10.1 bps | |
| Groups rebuilt daily | 2.27 | 1.49 | 10.4 | +0.07 (−0.15 to 0.24) |
| Rank the signal | 2.39 | 1.30 | 8.7 | +0.12 (−0.17 to 0.45) |
| Read the signal at 3:50 instead of 3:40 | 3.25 | 1.74 | 8.5 | **+0.86 (0.51 to 1.18)** |
| Leave out tonight's earnings reporters | 3.85 | 1.70 | 7.0 | **+0.60 (0.17 to 1.06)** |
| Weight by nearest-peer closeness (H0 merge height) | 4.10 | 1.72 | 6.7 | **+0.25 (0.10 to 0.41)** |

- **Almost half the gap (+0.86) is timing, not a better idea.** Reading at 3:50 catches the last ten minutes of the move, which is the part that reverses most. But it assumes you can compute and trade instantly at 3:50. With the original's 3:40 timing, the other changes give 2.21 → 2.78. With ten minutes to trade (3:40 signal, filled at the 3:40–3:50 average), the TDA book is 2.97.
- **After the timing step, every gain is lower risk, not higher return.** The average day stays at about 1.7 bps while daily volatility falls from 8.5 to 6.7 bps. Ranking stops a few huge moves from dominating; leaving out reporters removes the overnight earnings jumps (1.6% of dollars, 31% of the variance); the weighting tilts toward stocks whose hedge is tightest.
- The order matters a little: each gain is measured given the steps above it.

![Sharpe by TDA share](results/s31_best_book/1_sharpe_by_share.png)

![Cumulative return at equal risk](results/s31_best_book/2_cumulative.png)

In the second chart every book is levered to the same risk (10% volatility a year), so the gaps between the lines are the Sharpe gaps.

## What it makes per day (50/50 book)

| | Fast | Ten minutes |
|---|---:|---:|
| Average day, per $1 traded long + short | 2.00 bps (0.02%) | 1.59 bps |
| Median day | 1.87 bps | 1.50 bps |
| Days that make money | 66% | 64% |
| Worst day | −72 bps | −103 bps |
| Average day on capital at 10x leverage | **0.20%** | **0.16%** |
| A year at 10x (simple / compounded) | 50% / 65% | 40% / 48% |

On the 12 trading days after November 9, which no study saw, it made 2.1 bps a day at both timings, against 2.0 (fast) and 1.6 (ten minutes) expected.

## Does TDA add anything? Each TDA share minus PCA alone

This is the test of TDA's value in the blend: the same book with and without the TDA part.

| TDA share | Fast | Ten minutes |
|---|---:|---:|
| 10% | **+0.13 (0.06 to 0.21)** | +0.07 (−0.02 to 0.18) |
| 20% | **+0.23 (0.08 to 0.40)** | +0.12 (−0.07 to 0.35) |
| 30% | **+0.29 (0.06 to 0.54)** | +0.13 (−0.16 to 0.48) |
| 40% | +0.29 (−0.03 to 0.63) | +0.09 (−0.29 to 0.56) |
| 50% (recommended) | +0.23 (−0.17 to 0.67) | +0.01 (−0.46 to 0.58) |
| 100% (TDA book alone) | **−0.81 (−1.55 to −0.03)** | −0.87 (−1.57 to 0.02) |

Bold = the interval does not include zero.

- **Fast timing:** a 10–30% share adds a certain gain. At 50% the estimated gain is the same size (+0.23), but it is no longer certain.
- **Why the same gain can be certain at 20% and not at 50%.** A 20% book is almost the PCA book: their daily returns correlate 0.98. Most day-to-day noise is shared and cancels when the two are compared, so a small difference is measured precisely. A 50% book correlates only 0.88 with PCA, so the comparison is noisier. "Not certain" at 50% means *harder to measure*, not *helps less*.
- **Ten-minute timing:** no share adds a certain gain. At the realistic timing we cannot show that TDA improves the PCA book.
- **By period:** the gain is small before 2024 and larger from 2024 on. Fast, 50%: +0.04 before 2024 and +0.66 from 2024. Ten minutes, 50%: −0.25 and +0.80.
- **Plain average-linkage groups play the same role** (+0.16 at 20%, certain), and TDA's edge over them is not certain (+0.07 to +0.17).
- Ten shares were tried, so picking the share with the most certain result is itself a small selection effect. The 10–30% pattern is smooth, not one lucky share, which makes it more believable.

## What we tried in these two weeks

**Things that made the book better**

| Study | Idea | Result |
|---|---|---|
| 21 | Stack the small gains: signal and trade at 3:50, groups rebuilt daily, ranked signal | 2.20 → 3.24 (+1.04, certain) |
| 23 | Leave out tonight's earnings reporters | Largest single gain: +0.6 (TDA book), +1.0 (PCA book). Reporters are 1.6% of dollars but 31% of the risk |
| 22, 26 | Blend the TDA book with a PCA-15 book | The two books' daily returns correlate only 0.54, so the blend has less risk for the same return |
| 27 | Weight by nearest-peer distance (H0 merge height); 13 topological ideas tested with a multiple-test correction | The only one that passes: +0.25 for the TDA book, +0.17 in the blend (certain) |
| 31 | TDA share in the blend | 20–50% flat; 30% top at both timings but not certainly better than 50/50, so the book stays 50/50 |

**Things that did not help**

| Study | Idea | Result |
|---|---|---|
| 20 | HDBSCAN's density step (`min_samples` above 1) | Worse: k = 5 loses 0.62 (certain). k = 1 (plain H0) is right |
| 24 | Weekends bounce back more | Slightly, not reliably |
| 25 | Size up on high-VIX or high-dispersion days | Profit and risk rise together; Sharpe unchanged |
| 27 | Coarser groups, market-shape (H0/H1) sizing, group-wide late move, 9 others | Fail |
| 29 | One regression with TDA groups and 15 components together | 4.81 against the blend's 5.13. Too many constraints in one equation remove signal along with risk |

**What TDA contributes (studies 22, 28, 30)**

| Question | Answer | Certain? |
|---|---|:---:|
| TDA groups vs sectors as a hedge | +1.52 | yes |
| TDA groups vs PCA 15, each used alone | PCA better by 0.81 | yes |
| Does a small TDA share improve the PCA book? | +0.23 at 20%, +0.23 at 50% | fast 10–30%: yes; 50% or ten-minute timing: no |
| Do plain average-linkage groups do the same in that role? | Nearly: +0.16 at 20% | yes |
| TDA groups vs plain groups | TDA slightly ahead (+0.07 to +0.17) | no |
| Persistence selection vs one cut, both on the H0 tree | +1.71 | yes |
| Single vs average linkage, both with persistence selection | tie (−0.10) | no |

Slide version:

> Reading the H0 tree by persistence finds small, tight peer groups and flags stocks with no peer, without being told how many groups there are. Cut at a single height, the same tree chains a third of the stocks into one group and the hedge loses 1.7 Sharpe. The resulting groups beat sectors clearly and plain clustering slightly. They do not beat the standard factor hedge alone. A small share of them makes that hedge certainly better at the fast timing, and probably, but not certainly, at the slower one.

## Ideas taken from published papers (study 32, December 3)

| Idea (paper) | Result, before costs |
|---|---|
| Bet against the overnight move during the next day (Della Corte et al.; their gross Sharpe is 24) | Real, but two-thirds of it is gone by 9:35. A clean version (signal at 10:00, trade 10:00–10:30, exit 3:50) scores 3.05 and barely correlates with the night book (0.10) |
| Bet against the move up to 3:30 until the close (Baltussen, Da & Soebhag) | 5.63, positive every year, 1.15 bps a day |
| Weight stocks more in the days before earnings (So & Wang) | Doesn't help (−0.09) |
| **Night book (ten-minute) + both new legs** | **5.50 against 3.85 (+1.64, 1.07 to 2.38)**, with about three times the trading |

The paper's Sharpe of 24 uses the open price as the entry price. That isn't tradable, because the signal needs the open. This is the same kind of gap as our 3:50 fast timing against the ten-minute one.

## After the meeting: costs measured (studies 33–35, December 3)

The day arm made the combined book better before costs, and TDA was significant there (study 33). But real quotes and trades show that its morning entry costs about as much as it earns. For a trader who pays the spread it loses money, so it is dropped as a trading arm (at midpoint fills it still scores 2.70). Its TDA result stands as evidence on its own: the persistence-based groups hedge shared overnight news better than 15 principal components, in all four timing versions, after the multiple-test correction (studies 33–34). The night book survives. Entered in the closing auction and exited in the opening auction, it pays no spread: net Sharpe 1.97 (1.05 to 2.88) after the SEC fee. Trading at 3:50 instead scores 2.68 if fills cost what typical trades paid, and 0.64 if every order crosses the full quoted spread. Details: [RESULTS.md, study 35](RESULTS.md#35-what-the-day-and-night-arms-pay-to-trade-s35_day_night_costs).

## Caveats to say out loud

- **Before costs.** At 10x leverage, every 0.1 bp of cost per dollar traded removes about 5% of capital a year. The 50/50 fast book breaks even at 0.84¢ a share and the ten-minute one at 0.65¢. Fills at the quote midpoint are assumed.
- **Hindsight in the stock list.** The 200 stocks are the largest as of 2026.
- **2020 is about a fifth of the profit.** Every year is positive, though.
- **The 2017 – November 9 period was looked at many times.** Only the 12 days after November 9 are truly unseen, and they agree with history. Twelve days can only show that nothing broke.
- **Not tested:** real fills (a paper-trading forward test).

Code: [studies/s31_best_book.py](studies/s31_best_book.py). Results: [results/s31_best_book/](results/s31_best_book/).
