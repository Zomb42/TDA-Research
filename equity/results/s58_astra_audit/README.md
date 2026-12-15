# Study 58 · What the equity strategy earns, and what topology adds

**Independent audit · December 13, 2026**

[Trading experiment](#which-trades-are-worth-taking) · [Peer test](#who-tracks-a-stock-best) · [Ring audit](#how-long-does-a-ring-last) · [Reproduction](#reproduction)

The late-day reversal is visible at prices recorded **after** the signal. The hardest part is keeping it after trading costs. The most promising change I found was to skip weak signals while constructing each hedge. The strongest new scientific result was different. Allowing each stock its own mix of neighbors reduced next-month squared tracking error by **21–24%** relative to volatility-scaled topological groups. Using those neighbors to change the trading signal reduced mean profit.

I would retain the existing strategy as a research benchmark and take the simpler trading filter into a new test. The data do not establish a deployable strategy at the illustrated $100 million gross size.

## What reproduced

- All nine library tests, six historical baseline comparisons and [five new checks](../../tests/test_s58.py) passed. I rebuilt study 52’s fast and worked returns for all 2,473 dates, including an independent read of the final bars. Maximum absolute daily difference was below 10⁻¹⁵ per dollar. The worked Sharpe was **4.744 before costs and 2.197 in study 52’s cost model**. [Checks](audit.json)
- All six study 57 differences against average linkage matched within 10⁻¹⁰. The all-stock fallback calculation had returned missing values. Omitting just four undefined stock-window pairs before 2024 per affected panel gives H0 leads of **0.0123** on the 303 and **0.0062** on all 503. [Reproduction and corrected fallback](replication.csv)
- The 200 stocks remain the only positions. All 503 come from the October 2026 holdings snapshot, so disappeared companies are missing. The 303 provide a second set of stocks on the **same dates**. The 2024 split and the 17 later sessions have been inspected by earlier studies. All new comparisons are exploratory.

One small reporting correction affects [study 56’s design](../s56_new_stocks_book_claims/DESIGN.md). For four tests the [code](../../studies/s56_new_stocks_book_claims.py) takes the 0.625th and 99.375th percentiles. That is a **98.75%** two-sided interval. The design called it 99.375%. The code uses the intended correction. Only the late-volume claim passed. The day-plus-night estimate on the 303 was +0.34 [−0.26, +0.95], which also allows the original +0.61. A failure to reproduce significance alone cannot establish a difference between stock sets.

## What the original trade earns

The strategy sells relative winners and buys relative losers at the end of the day. I used the 3:50 p.m. signal, the following ten minutes’ volume-weighted average price (VWAP), and the next opening auction with study 52’s fallback. Every figure is per dollar of long plus short exposure. One basis point (bp) is 0.01%. Sharpe is mean daily return divided by daily standard deviation, multiplied by √252.

For the main audit I excluded dates within one trading session of last year's earnings night shifted forward 364 days. This avoids using tonight’s future filing time. Study 52’s original exclusion produced almost the same gross mean, **1.780 vs 1.785 bp/day**, but less volatility, **5.95 vs 6.83 bp/day**. Its higher Sharpe largely reflects the risks it avoids.

| Prior-year calendar | Sessions | Gross bp/day | Gross Sharpe | After effective spread and fee, bp/day | Sharpe, 95% interval | Sharpe crossing the quote |
|---|---:|---:|---:|---:|---:|---:|
| Through Nov 9, 2026 | 2,456 | 1.785 | 4.15 | 0.826 | 1.93 [1.06, 2.78] | 0.08 |
| Before 2024 | 1,739 | 1.970 | 4.75 | 1.004 | 2.43 [1.29, 3.42] | 0.99 |
| From 2024 | 717 | 1.335 | 2.88 | 0.395 | 0.85 [−0.45, 2.02] | −1.88 |

**Where the edge went.** From 2024, entry to the close earned 0.937 bp/day and the remaining night earned 0.398. The modeled spread and fee took 0.940. The steadier first part barely covered that cost. The remaining profit depended on a much noisier overnight move. The annual results after these costs were −0.60, +1.37 and +0.43 bp/day in 2024, 2025 and partial 2026. Excluding 2025 for a concentration check gives −0.13. [Daily returns](daily_bps.csv) · [Annual results](annual.csv)

**Which changes mattered?** After the effective spread and fee, the blend earned 0.826 bp/day, vs 0.846 for principal components (PCA) alone and 0.812 for average linkage plus PCA. Its Sharpe advantage over PCA was +0.155 [−0.118, +0.423]. The late-volume weight added **0.112 bp/day** [0.048, 0.178]. Its pre-close contribution was +0.052 before 2024 and +0.057 afterward. Giving narrower-spread stocks more weight using the previous quarter’s quotes saved 0.072 bp/day in modeled costs but surrendered 0.027 gross. The net change was +0.045 [−0.013, +0.106]. [All variants](performance.csv) · [Paired differences](paired.csv)

### Three constraints on interpretation

1. **The combined portfolio is cash and SPY neutral.** Only the H0 half nets to zero inside each peer group. Only the PCA half cancels all 15 component exposures. In the blend, the median largest absolute net group position was **2.09% of gross**, reaching 9.50%. On three sparse days fewer than 30 grouped names remained, leaving only PCA. These are corrections to the description. The saved returns used the actual holdings. [Exposures](exposures.csv)
2. **Eligibility still assumes known corporate actions.** The library looks at whether the outcome exists when forming holdings. Replacing that check with the project’s action mask left holdings exactly unchanged. Of 470,592 candidate stock-days, 70 were excluded by the next day's adjustment factor. No other opening outcome was missing after fallback. Four potential entries without a final bar stayed in cash. There is no historical announcement calendar here to verify advance knowledge of those actions. Finalized bar data also cannot establish what arrived by 3:50. [Alpaca documents late bar updates](https://docs.alpaca.markets/us/docs/real-time-stock-pricing-data).
3. **Spreads are estimates.** Study 35 uses each stock’s quarterly median measured around 3:50, plus a fixed 0.206 bp charge. That charge is a scenario across all years. The [SEC’s 2026 rate notice](https://www.sec.gov/rules-regulations/fee-rate-advisories/2026-2) dates the $20.60 per million rate to April 4, 2026. On 491 sampled days, direct effective half-spreads exceeded the medians by **0.049 bp** [0.018, 0.087] on identical positions covering 80% of dollars. Quoted half-spreads exceeded them by 0.143 [0.084, 0.228] on 98% coverage. These snapshots do not measure our ten-minute fills. No market impact, stock borrow or financing is charged. [Spread checks](spread_check.csv)

## Which trades are worth taking?

I added a no-trade interval **inside** each half’s regression. A small deviation from the hedge gets zero weight. A larger deviation receives weight only for the part outside the interval. The fit moves to keep the half’s original neutrality constraints. This avoids breaking the hedge by deleting small positions afterward.

The first version used stock-specific costs from the previous quarter, the fixed fee and 0.1¢ per share each way at the signal price. I divided those basis points by six to get the rank threshold, a rough scale chosen from the observed history. A follow-up control gave every stock the **same threshold**, the daily median of those estimates. The simpler control had the highest mean. Its difference from the stock-specific version was uncertain.

| At $1 gross, 2017 through Nov 9, 2026 | Gross bp/day | Gross Sharpe | Modeled bp/day | Modeled Sharpe | Median names | 95th percentile exit as % of print at $100M |
|---|---:|---:|---:|---:|---:|---:|
| Original blend, prior-year calendar | 1.785 | 4.15 | 0.612 | 1.43 | 184 | 69% |
| Stock-specific thresholds | 2.170 | 3.30 | 1.129 | 1.72 | 106 | 109% |
| Common threshold | 2.485 | 3.62 | 1.268 | 1.85 | 115 | 118% |
| Common threshold, PCA alone | 2.420 | 3.36 | 1.199 | 1.67 | 103 | 127% |

Here and in the figure, modeled results include the effective half-spread, fixed fee **and 0.1¢ per share each way**. At equal gross the common threshold increased daily volatility from 6.80 to 10.87 bp. Its profit increase came from larger gross reversals. Its costs per dollar actually rose slightly.

![Annual results under trailing risk scaling](trading.png)

**At similar risk**, I scaled each alternative using the preceding 126 days’ gross volatility, capped at $1 gross. The common threshold averaged $0.65 gross. Daily volatility was 7.07 vs 6.80 bp. It earned 0.779 vs 0.612 bp/day, a paired **+0.166** [0.050, 0.284]. Sharpe rose from 1.43 to **1.75**, a gain of +0.32 [0.05, 0.60]. It earned less gross by 0.214 bp/day and saved 0.380 in costs. Lower turnover at similar risk is the interesting result. PCA alone with the common threshold reached 1.56. [Risk-scaled results](risk_performance.csv) · [Paired intervals](risk_paired.csv)

The benefit depends on costs. Without the extra per-share charge, the risk-scaled mean gain drops to +0.099 [−0.016, +0.218] bp/day. The threshold was a follow-up comparison and should be frozen before further evaluation. For a clean test I would compare the unchanged blend, common threshold and threshold with PCA alone on the same future sessions. The primary outcome would be the difference in daily returns at comparable risk, including both legs’ actual execution costs.

**Why I would keep testing it.** From 2024 the risk-scaled gain was +0.194 bp/day [−0.070, +0.446]. At unit gross, crossing the quoted spread plus both fees still lost 0.525 bp/day in that period. Across the 17-session extension the common threshold earned 30.22 cumulative bp at unit gross under the effective-spread scenario, of which November 20 supplied 54.35. At $100M gross, 20.8% of matched exit dollars would exceed the entire recorded opening print. The historical 95th percentile reaches 10% of the print at about $8.5M gross, vs $14.4M for the starting book. These are linear size comparisons, not estimates of feasible capacity. [Size](cost_capacity.csv) · [Yearly](cost_annual.csv) · [All cost cases](cost_performance.csv)

## Who tracks a stock best?

H0 describes how groups form as the required correlation weakens. Persistence selection gives a compact, disjoint partition with some stocks left out. It beat average linkage at matched coverage on both sets, including after correcting corporate actions. It also beat groups with shuffled membership by 0.46–0.57 in correlation. The stronger test lets two stocks choose different neighbors even when they belong to the same group.

![Next-month peer correlation on identical targets](peers.png)

For each stock I took its ten closest other stocks by past SPY-adjusted correlation. I fitted nonnegative weights to 252 sessions of volatility-scaled returns with a ridge penalty of 0.25 on the correlation scale. The penalty discourages reliance on one noisy estimate. I normalized weights to sum to one, froze them and scored the next 20 sessions with study 57’s one-session gap. All four methods in the figure use the same grouped targets. Study 57’s matched-cluster intersection is narrower, so its score levels differ.

| Nearest-ten fit minus scaled H0 | Correlation gain | Interval adjusted for four comparisons | Reduction in mean squared tracking error |
|---|---:|---:|---:|
| 200, before 2024 | +0.032 | 0.027 to 0.037 | 20.9% |
| 200, from 2024 | +0.035 | 0.026 to 0.045 | 22.2% |
| 303, before 2024 | +0.035 | 0.031 to 0.039 | 21.8% |
| 303, from 2024 | +0.035 | 0.028 to 0.043 | 24.1% |

**What drove the gain?** Keeping H0’s peer count per stock and simply choosing that many nearest neighbors gained 0.005–0.008 over scaled H0. Fitting weights only within the H0 groups helped, yet still trailed the ten-neighbor fit by 0.015–0.027. H0 remains useful when the task requires disjoint groups. A flexible mix is a stronger benchmark for tracking individual returns. [All settings](peers.csv) · [Per-window scores](windows.csv)

**The other 303 can contribute information without becoming positions.** Searching all 503 improved the fitted peers’ correlation for the original 200 by 0.037 before 2024 and 0.034 afterward. But subtracting peers’ 3:50 signal ranks before reranking and applying the existing hedges hurt returns. At the effective spread plus fixed fee, the unchanged blend scored 1.93, versus 1.31 using 200-stock H0 ranks, 1.36 with matched average linkage, 1.54 with 503-stock H0, 1.61 with three nearest among 503, and 1.67 or 1.83 with fitted peers among 200 or 503. This tests one use of peers in the signal. It leaves their possible use as a replacement hedge open.

## How long does a ring last?

H1 records loops. A birth link completes a loop and a death link fills it. Each pair is identifiable when its distance is unique. Counting a link as outside one group includes stocks that have no group at all.

| Selected birth links | Same H0 group | Two distinct H0 groups | Only one assigned | Neither assigned | Distinct average-linkage groups |
|---|---:|---:|---:|---:|---:|
| 200 | 0 | 3,329 (48.7%) | 2,819 | 686 | 41.3% |
| 303 | 6 | 2,352 (42.5%) | 2,462 | 718 | 41.7% |
| 503 | 0 | 3,818 (45.2%) | 3,603 | 1,027 | — |

Study 57’s numerical criterion of at most 1% inside a group passes. The stronger statement that every birth joins two assigned groups fails. These are repeated daily observations. [All links and plain comparisons](links.csv)

**The identity of a loop is a separate issue.** Study 54 matches nearby points in successive diagrams using only their birth and death distances. Its median paths lasted 363.5 and 458.5 sessions on the two lists. Those calculations extend past the stated cutoff. Stopping on November 9 gives **355 and 453**. I then split a path whenever consecutive points shared no stock across their two named links. The segment containing each path’s first selected day lasted a median **24 and 29 sessions**. Just 0 of 142 and 1 of 148 paths stayed intact throughout.

On transitions starting from a selected bar, about 95% still shared a name, well above the 8% and 5% shuffled matches. That share fell to 73% and 61% for other transitions. There is genuine local continuity. The year-long interpretation depends strongly on how points are matched. A loop can change both links and still represent related structure, so 24 and 29 days are sensitivity checks, not true lifetimes. [Track diagnostics](tracks.csv)

## Reproduction

[Initial design](DESIGN.md) · [Signal follow-up](FOLLOWUP.md) · [Track and cost follow-ups](SECOND_PASS.md) · [Code](../../studies/)

Use the existing tda environment from the project root with the saved December data and caches from studies 52 and 55–57. Leave TDAEQ_UNIVERSE unset. The scripts below write their results in this folder. The intermediate rank arrays are local and can be rebuilt.

```sh
conda activate tda
python equity/tests/test_tdaeq.py
python equity/studies/s00_baseline_check.py
python equity/tests/test_s58.py
python equity/studies/s58_geometry.py
python equity/studies/s58_tracks.py
python equity/studies/s58_signals.py
python equity/studies/s58_portfolio.py
python equity/studies/s58_costs.py
python equity/studies/s58_figure.py
```

Intervals use 4,000 paired circular block resamples with seed 58. Consecutive dates share market conditions, so each draw keeps 60 sessions together, 12 sampled spread days or six 20-session peer windows. The peer periods have 86 and 35 windows. Intervals are pointwise 95% unless labeled otherwise. They do not adjust for the history of strategy selection. In the CSVs, prior means the original blend with the prior-year calendar, filings uses retrospective earnings dates, liquid tilts toward narrower spreads, cost applies stock-specific thresholds and flat uses a common threshold. The suffix 01c means 0.1¢ per share each way.
