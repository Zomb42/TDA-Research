# Final numbers, through December 3, 2026 (study 61)

**The report and the slides quote numbers from this file only.** Code: [s61_final_numbers.py](../../studies/s61_final_numbers.py); night + day after costs: [s62_night_day_costs.py](../../studies/s62_night_day_costs.py) ([its results](../s62_night_day_costs/report.json)). Raw values: [numbers_200.json](numbers_200.json), [numbers_rest.json](numbers_rest.json), [headline_report.json](headline_report.json). Daily series: [daily_returns.csv](daily_returns.csv) for the four night timings, and [daily_returns_more.csv](daily_returns_more.csv) for the day arm, night + day and every hedge.

**Window.** Entries from February 2, 2017 to December 3, 2026, 2,473 trading days. Each night's position is sold at the next official open; the last exit is December 4. NYSE Arca began an exchange overnight session (9 pm – 4 am) on December 6, so this is everything before that change (overnight trading already existed on an alternative venue, Blue Ocean). The earlier studies stopped at November 9 and reported the 17 later sessions separately (so those sessions had been looked at, though no setting was chosen on them). Those 17 sessions are included here, and are also shown alone in the last section. "Before 2024" is the period the settings were chosen on; "2024 on" is the check period.

**Conventions.**
- Everything is before fees, except in the cost section.
- The 200 stocks are the trading book. The other 303 S&P 500 stocks are a research sample, shown only in their own section.
- Sharpe means yearly return divided by yearly volatility.
- Intervals are 95% intervals from resampling 60-day blocks (1,000 resamples for one Sharpe, 2,000 for a difference or a mean; a difference resamples the same days for both books). "Certain" means the interval excludes zero. Section 11 shows why blocks and why the same days.
- "% a year at 10x" compounds daily returns at 10 times leverage.
- bps means basis points (0.01%), per dollar of gross positions.
- The recommended book includes the late-volume weight (adopted December 11) and the day-arm fix (study 59).

**Checks.** Cut at November 9, every number here reproduces its source study exactly:
- fast night 4.938 and worked night 4.744 (study 52);
- night + day with the fixed day arm 5.287 (study 59);
- the book minus PCA alone +0.35 (study 49);
- the late-volume effect +1.34 (study 48);
- on the 303, the book 5.777 and the late-volume effect +1.83 (study 56).

## 1. The night book (the recommended book)

| Timing | Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | % a year at 10x | Break-even fee |
|---|---:|---:|---:|---:|---:|
| **Fast:** signal at 3:50, filled at the 3:50 price | **4.92** (4.08 to 5.76) | 5.38 / 3.88 | 1.94 | 62% | 0.81¢ a share |
| **Worked:** signal at 3:50, filled at the 3:50–4:00 average traded price (the realistic one) | **4.73** (3.85 to 5.60) | 5.21 / 3.62 | 1.78 | 56% | 0.74¢ |
| Signal at 3:40, filled at the 3:40–3:50 average | 3.80 (3.14 to 4.60) | 3.91 / 3.55 | 1.53 | 46% | 0.62¢ |
| Signal at 3:40, filled at the 3:50 price | 3.54 (2.81 to 4.30) | 3.89 / 2.71 | 1.38 | 41% | 0.55¢ |
| The first version (3:40 signal, TDA groups only, no earnings filter; studies 10–11, through November 9, old data) | 2.21 | | | 40% | |

Risk at 10x:
- **Fast:** 9.9% volatility a year, worst day −4.0% (March 11, 2020), largest fall from a peak −8.6%.
- **Worked:** 9.5% volatility, worst day −4.3% (also March 11, 2020), largest fall −8.8%.

Days up, and profit without reinvesting (simple sums, $10M of capital at 10x):

| Book | Days up | Total profit | Average a year |
|---|---:|---:|---:|
| Fast | 65% | $48M | 49% |
| Worked | 65% | $44M | 45% |
| Night fast + day | 67% | $79M | 81% |

The compounded rates in the tables (62%, 56%, 121%) are higher because gains are reinvested.

**Year by year,** % gain at 10x, compounded within each year (2017 starts February 2; 2026 ends December 3):

| | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fast | 38 | 58 | 61 | 184 | 74 | 79 | 22 | 24 | 79 | 38 |
| Worked | 33 | 56 | 67 | 165 | 69 | 66 | 10 | 19 | 72 | 32 |
| Night fast + day arm | 50 | 92 | 130 | 351 | 222 | 181 | 37 | 59 | 122 | 82 |

**How the gains add up** (fast timing):

| Step | Sharpe |
|---|---:|
| Tuned TDA book (3:50 signal, groups rebuilt daily, ranked signal) | 3.18 |
| + leave out tonight's earnings reporters | 3.83 |
| + blend 50/50 with the PCA book | 4.63 |
| + nearest-peer (H0 merge height) weight in the TDA half | 4.76 |
| + late-volume weight in both halves | 4.92 |

**The late-volume weight's gain:**
- Fast: 4.76 → 4.92, +0.17 (0.02 to 0.32).
- Worked: 4.55 → 4.73, +0.18 (0.03 to 0.33).
- Over the 17 sessions after November 9 it also helped: 1.05 → 1.22 bps a day fast, 0.93 → 1.26 worked.
- The weight was chosen after seeing study 48, so this is not a clean test.

## 2. After trading costs (rough sensitivity, not observed fills)

The costs are spreads measured on every 5th trading day and applied as quarterly medians (study 35), plus the SEC fee. No real order was ever placed.

| Book | At the quote midpoint | After the effective spread | Crossing the quoted spread |
|---|---:|---:|---:|
| Fast | 4.40 | **2.50** (1.59 to 3.32); 0.99 bps a day, 25% a year at 10x | 0.48 |
| Worked | 4.18 | **2.18** (1.26 to 3.02); 0.82 bps a day, 21% a year; before 2024 / 2024 on 2.64 / 1.13 | 0.06 |
| 3:40 signal, 3:40–3:50 fill | 3.29 | 1.49 | −0.55 |
| In at the closing auction, out at the opening auction (3:50 signal) | | 1.63 (0.72 to 2.52); before 2024 / 2024 on 2.05 / 0.67 | |

In this table "% a year" is 252 times the mean daily return (not compounded). Compounded at 10x, as on the slides: fast 28%, worked 22% after the effective spread.

**Night + day after costs (study 62, asked December 15).** Same window, books and spreads as above. The day arm enters at the morning spread (average of 10:00, 10:15, 10:30). At 3:50 the day arm's exit and the night's entry are netted and pay the 3:50 spread. The night exits in the opening auction. % a year at 10x compounded.

| Book | Before costs | Fee only (at the midpoint) | After the effective spread | Crossing the quoted spread |
|---|---:|---:|---:|---:|
| Night fast + day | 5.29 | 4.80 | **1.52** (0.70 to 2.33); 0.91 bps a day, 24% a year; before 2024 / 2024 on 2.04 / 0.21 | −2.36 |
| Night worked + day | 5.17 | 4.66 | 1.33 (0.46 to 2.13); 0.76 bps a day, 20% a year; 1.87 / −0.04 | −2.60 |
| Night fast alone | 4.92 | 4.40 | 2.50 (1.59 to 3.32); 28% a year | 0.48 |
| Night worked alone | 4.73 | 4.18 | 2.18 (1.26 to 3.02); 22% a year | 0.06 |
| Day arm alone (study 59's fix) | 3.07 | 2.71 | −1.25 (−2.26 to −0.36) | −5.89 |

- Adding the day arm after the effective spread: −0.98 (−1.59 to −0.45) fast, −0.86 (−1.44 to −0.35) worked. Certain: after costs the night alone is the better book. At the midpoint the day arm still adds +0.40 (−0.17 to 1.07), not certain.
- Why: the day arm adds 1.25 bps a day before costs and 1.32 bps a day of modeled costs (1.23 of spread, 0.09 of fees). Its morning entries pay about twice the 3:50 effective spread (1.57 against 0.75 bps, position-weighted; study 35), and the combined book trades 1.4 times as much.
- TDA + PCA minus PCA only in night + day, after the effective spread: +0.25 (−0.08 to 0.52) fast, +0.15 (−0.17 to 0.42) worked; not certain (before costs +0.59).
- Checks: study 62's gross series equal study 61's, and its night-alone costs equal the table above.

## 3. The day arm and the night + day book

The day arm bets against each stock's move from yesterday's close to 10:00, relative to its peers. It enters over 10:00–10:30 and exits at 3:50. It uses study 59's fix: which stocks are traded at 10:00 is decided without knowing whether a 3:50 price will exist. The night + day book scales the day arm to the night book's risk over the trailing 126 days.

| Book | Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | % a year at 10x |
|---|---:|---:|---:|---:|
| Day arm, TDA + PCA | 3.07 (2.37 to 3.78) | 3.23 / 2.65 | 1.79 | 55% |
| Day arm, PCA only / TDA only | 2.63 / 2.81 | | | |
| **Night fast + day arm** | **5.29** (4.54 to 6.20) | 5.60 / 4.52 | 3.19 | 121% |
| Night worked + day arm | 5.17 (4.38 to 6.04) | 5.53 / 4.28 | 2.97 | 109% |

- At 10x, night fast + day has 15.2% volatility a year, a worst day of −6.2% (March 11, 2020) and a largest fall of −6.4%.
- The night and day arms correlate 0.10.
- Night + day minus the night alone is not certain: +0.37 (−0.22 to 1.07) fast, +0.44 (−0.13 to 1.12) worked. The combined book also trades about 1.4 times as much.

## 4. What each hedge gives (night book, same bet, same timing; everything with the late-volume weight)

"TDA's stocks" means the book is restricted to the stocks that have a TDA group, so the comparison uses identical stocks.

| Hedge (each stock bet against…) | Fast Sharpe | % a year at 10x | Worked Sharpe |
|---|---:|---:|---:|
| The market only (TDA's stocks) | 1.22 | 32% | 1.20 |
| The H0 tree cut at one height | 2.22 | 45% | 2.09 |
| Sectors (TDA's stocks) | 2.51 | 51% | 2.25 |
| Plain clustering: average linkage, cut to group as many stocks as TDA | 3.84 | 52% | 3.64 |
| Plain clustering, 100 groups | 3.85 | 52% | 3.66 |
| **TDA groups** (H0 tree, persistence selection) | **4.15** | 53% | **3.85** |
| Fitted per-stock peers (each stock's 10 nearest, study 58) | 4.66 | 55% | 4.45 |
| …the same, on TDA's stocks only | 4.40 | 54% | 4.19 |
| PCA, 15 components | 4.56 | 63% | 4.54 |
| Plain clustering + PCA, 50/50 | 4.69 | 61% | 4.57 |
| Per-stock peers + PCA, 50/50 | 4.85 | 62% | 4.74 |
| …per-stock peers on TDA's stocks + PCA | 4.93 | 62% | 4.80 |
| **TDA groups + PCA, 50/50 (the book)** | **4.92** | 62% | **4.73** |

| Comparison (same days, paired) | Fast | Worked | Certain? |
|---|---:|---:|---|
| TDA groups minus the market alone | +2.93 (2.21 to 3.66) | +2.65 (1.93 to 3.38) | yes |
| TDA groups minus sectors | +1.64 (1.05 to 2.20) | +1.60 (1.03 to 2.15) | yes |
| Persistence selection minus one cut of the same tree | +1.93 (1.16 to 2.75) | +1.76 (1.00 to 2.58) | yes |
| TDA groups minus plain clustering (matched count) | +0.31 (−0.30 to 0.90) | +0.21 (−0.38 to 0.80) | no |
| TDA groups minus PCA, each alone | −0.41 (−1.13 to 0.22) | −0.69 (−1.40 to −0.04) | no at fast; PCA better at worked |
| **The book (TDA + PCA) minus PCA alone** | **+0.36 (0.02 to 0.67)** | +0.19 (−0.15 to 0.52) | fast only |
| …after the effective spread, worked | | +0.02 (−0.29 to 0.31) | no |
| The book minus plain clustering + PCA | +0.23 (−0.13 to 0.56) | +0.16 (−0.18 to 0.49) | no |
| Per-stock peers + PCA minus the book (study 60's test fixed in advance) | −0.07 (−0.33 to 0.20) | +0.01 (−0.24 to 0.28) | no: a tie |
| …on TDA's stocks only | +0.01 (−0.20 to 0.23) | +0.07 (−0.14 to 0.31) | no: a tie |
| Per-stock peers minus TDA groups, each alone | +0.51 (0.03 to 1.03) | +0.60 (0.13 to 1.10) | yes (it trades every stock) |
| **Day arm:** TDA + PCA minus PCA only | +0.44 (0.14 to 0.76) | | yes |
| Day arm: TDA only minus PCA only | +0.18 (−0.44 to 0.82) | | no |
| **Night + day:** TDA + PCA minus PCA only | **+0.59 (0.28 to 0.92)** | +0.47 (0.16 to 0.81) | yes (TDA's strongest trading result) |

The nearest-peer (H0 merge height) weight: +0.13 (0.05 to 0.23) in the blend (study 37, through November 9, without the late-volume weight; not recomputed).

## 5. The late-volume effect

"Late concentration" is the share of a stock's open-to-3:50 volume that traded from 3:00 to 3:50, compared with its own median share over the previous 20 days. The effect is the night return per dollar (market taken out) for the top third of late concentration minus the bottom third, compared at the same move size.

| | The 200 | The 303 (research sample) |
|---|---:|---:|
| Top minus bottom third, bps per dollar | **+1.30** (0.72 to 1.86) | **+1.86** (1.28 to 2.48) |
| Top third / bottom third | 2.46 / 1.16 | 2.63 / 0.76 |
| Before 2024 / 2024 on | +1.33 / +1.23 | +1.78 / +2.05 |
| The 17 sessions after November 9 alone | −4.70 (17 days: noise of several bps) | |

On the 200, the test fixed in advance (study 48, through November 9) gave +1.34 (0.68 to 2.00, two-test interval). The 303 was tested once, with the design fixed in advance (study 56). Nothing in the late volume decides long or short. The weight only sizes positions (studies 49–50).

## 6. Knowing earnings dates in advance (worked timing unless marked)

| Earnings calendar | Reporters caught | Stock-nights left out | Fast | Worked | Worked after the effective spread |
|---|---:|---:|---:|---:|---:|
| SEC filing times (known only afterwards; the headline) | 100% | 1.6% | 4.92 | 4.73 | 2.18 |
| Last year's night, ±1 trading day | 63% | 4.8% | 4.42 | 4.15 | 1.93 |
| Last year's night, ±5 trading days | 92% | 17% | 4.41 | 4.11 | 1.90 |
| None: reporters kept | 0% | 0% | 3.76 | 3.53 | 1.58 |

Last year's dates (±1 day) miss 2,775 held stock-nights. Of these, 2,472 (89%) are reports that moved within 14 days of last year's date (a median of 6 days). Those are the dates an earnings calendar would show. The worked Sharpe in each case:
- last year's dates: 4.15;
- also skipping the moved reports: 4.61;
- also skipping irregular reports instead: 4.23;
- filing times: 4.73.

So the realistic figure is about 4.6–4.7.

## 7. A no-trade interval for weak signals (study 60's candidate)

Skip stocks whose rank is within a cost-based distance of the middle (width = the day's median forecast cost ÷ 6), then scale up to match risk.
- It trades 115 stocks a day instead of 184.
- It breaks even at **0.62 bps per gross dollar** (0.27 to 0.96). The book's measured cost (effective spread + fee) is 0.96.
- After that cost, at matched risk, it gains +0.10 bps a day (−0.02 to 0.22), which is not certain.
- With width ÷ 9 the gain is +0.09 (0.01 to 0.16); with ÷ 4 it is −0.18.
- On the 303 the break-even is 0.55 (0.18 to 0.92), from study 60 through November 9.
- It is a forward-test candidate, not part of the book.

## 8. The other 303 S&P 500 stocks (a research sample, not the book)

| | Fast | Worked |
|---|---:|---:|
| The book's Sharpe | 5.73 (4.78 to 6.72); 2.00 bps a day | 4.78 (3.99 to 5.61); 1.58 bps a day |
| The book minus PCA alone | +0.13 (−0.33 to 0.63) | −0.11 (−0.54 to 0.38) |
| Per-stock peers + PCA minus the book (two-test interval) | +0.22 (−0.13 to 0.61) | +0.32 (−0.02 to 0.68) |
| …on TDA's stocks only (two-test interval) | **+0.39 (0.13 to 0.72)** | **+0.40 (0.12 to 0.76)** |

The Sharpe is higher than the 200's only because there are more stocks; the return per dollar is about the same (2.00 against 1.94 bps). Over the 17 sessions after November 9, the 303 book was flat (−0.02 bps a day; 9 of 17 days up).

## 9. The 17 sessions after November 9, alone (no setting was chosen on them)

| Book | bps a day (its 2017 – November 9 average) | Days up | Largest day |
|---|---:|---:|---|
| Night fast | 1.22 (1.95) | 9 of 17 | November 20: 18.9 of the 20.8 bps total |
| Night worked | 1.26 (1.78) | 10 of 17 | November 20: 23.2 bps |
| Day arm | 3.58 (1.78) | 12 of 17 | November 20: 22.2 bps |
| Night fast + day | 3.70 (3.19) | 12 of 17 | November 20: 34.0 bps |

A 17-day average is uncertain by about 1.5 bps a day for the night book and 2.5 for night + day. These sessions show only that nothing has clearly broken.

## 10. Research results that do not depend on the end date (quote with their study)

These are descriptive or were tested once with a design fixed in advance. Their windows end November 9, and adding 17 days cannot change them meaningfully.

- **Groups are real** (study 1): 94% of links between groups are closer than 99% of links in scrambled data. Total ring lifetime mirrors the market's average correlation (−0.79).
- **Peer quality** (correlation of a stock with its peers over the next 20 days; study 57):
  - TDA beats plain clustering cut to the same coverage: +0.008 before 2024 and +0.019 from 2024 on the 200; +0.022 and +0.019 on the 303.
  - TDA beats industry codes by 0.05–0.06 and sectors by 0.13.
  - Fitted per-stock peers track better than any grouping: about 20% less squared tracking error than TDA peers (18.7–20.4% on identical stocks; studies 58–59).
- **Group shape** (study 56): on a typical day the 200 have 43 TDA groups (median size 2, largest 13), 69% of stocks grouped, 90% of groups inside one sector. Cut at one height, the same tree makes a 45-stock group (study 30).
- **H1 rings:**
  - About 3 significant rings a day, with about 20 stocks on them (study 38).
  - Only about half of birth links join two groups; rings keep their named stocks for about a month (studies 54, 58).
  - The description repeats on the 303 and on all 503 (study 57).
  - Both ring return effects failed on the 303. The yearly-ring volume lead was +3.92 on the 200 and −3.24 on the 303 (studies 53, 56). Closing-link stocks reversing more was +2.95 on the 200 and +1.12, not certain, on the 303 (studies 54–55).
  - Rings do not improve the hedge (study 38), a hedge-error forecast (study 43) or the timing of failed nights (studies 45–46).
- **What did not work** (studies 7–9, 13–14, 27): ring totals as features, 1D barcodes of a price path (their total length is exactly distance travelled minus range), machine learning beyond the late-day effect, and shape-based trade timing.
- **Where the gain sits in time** (study 36): since 2023 the reversal happens between 3:50 and about 4:30 pm, and the opening auction gives back about 1 bp. This was before the overnight session existed.
- **Quarterly index-expiry days** (study 40): the reversal is about 3 times as strong. Sizing up on those days adds +0.11, not certain.

## 11. How the intervals work (slides 8 and 31; computed in presentation/make_master_figures.py)

Each resample picks a random 60-trading-day stretch, wrapping around the end, until it has as many days as the history; seed 0.
- **Why blocks:** calm and stormy weeks come in runs. The first try (archived, 2,446 days) has a Sharpe of 0.19: (−0.72 to 1.21) from 60-day blocks, (−0.47 to 0.81) from single days, which is too narrow.
- **Why the same days for both books:** night + day, TDA + PCA minus PCA only, is +0.59. Resampling the same days for both gives (0.28 to 0.92). Resampling each book on its own days gives (−0.58 to 1.77). The two books' daily returns correlate 0.91.
