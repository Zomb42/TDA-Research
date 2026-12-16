# TDA slides and report audit for Opus

Review proposals only · December 15, 2026 · [Saved master](presentation/TDA_master.pptx), slides 1–40 and five backups · [Report](report/report.pdf), 28 pages · [Source](report/report.md)

**When a stock moves, how much of that move does it share with its peers?** The late move supplies the signal. Topology finds peers for the hedge. Keep the Apple example, the four-step calculation and the ring tests that failed to replicate. No new slides needed.

## Three changes to try first

### 1. Make the opening auction the turning point

**Slides 2–11 · §§1, 4–6.** On slide 6 replace the question about “true” value with “Apple rose 2.1 percentage points more than the model explains. Does any of that gap reverse?” Treat price pressure as a hypothesis. Use this transition on slide 9 and at the start of §6.

> Our first test measured a full day’s move and waited until the next open to trade. What if the reversal had already happened by then? We tried entering at 3:50 instead. The next morning’s open became our exit.

Label the 9:30–3:50 span on slide 10 “Volume-weighted average price.” Read one bar on 11 aloud. “After adjusting for the market, the bottom tenth lagged the average stock by 93 basis points. By the open they’d regained just 1.8 on average. How can we isolate something that small?”

### 2. Let two rows explain why peers matter

**Slides 13–16 and 21–24 · §§7–8.** Follow the refiners from slide 5 into the map and tree. On 15 explain that HDBSCAN scores how many stocks stay together as the distance threshold changes. On 16 cut the paragraph to “A chain of close neighbors can put A and F in the same group.” Keep the 45 versus 13 comparison.

**Use the same example in slide 22’s notes and after Eq. (7).**

> Valero and Visa both score +0.10. Valero matches the refiner average, so its residual is zero. Visa’s group averages −0.10, leaving +0.20. We leave Valero alone and short Visa.

Highlight VLO and V across slides 22–23. Label the inputs “Illustrative scores, equal weights, β omitted.” Five exact ranks from Eq. (6) would be −0.4, −0.2, 0, 0.2, 0.4.

### 3. Give each result one comparison

**Slides 19, 28–34 and 40 · §§9, 11–12, 14–15.** Pause on 19. PCA alone earned 63% a year versus 62% for the blend at 10× before costs. Why did the blend have a higher Sharpe? Its returns fluctuated less.

Use these as speaker notes. Each row gives the change in annualized Sharpe for the 200 stocks with immediate 3:50 fills and paired 95% intervals.

| What changed? | Before costs | After modeled effective spreads and fee |
|---|---:|---:|
| Add daytime trading to the overnight portfolio, keeping the blended hedge | +0.37 (−0.22 to 1.07) | −0.98 (−1.59 to −0.45) |
| Switch from PCA alone to the blend, keeping both trading windows | +0.59 (0.28 to 0.92) | +0.25 (−0.08 to 0.52) |

**Bridge into slide 35 and §13.** “Groups helped us decide what to hedge. Could loops in the same network tell us which moves would reverse?” On 37, distinguish the late-volume effect, which repeated on the other 303 stocks, from the extra effect attributed to loops, which did not.

**Slide 40 and §15.** “The groups beat sectors. Simpler ways of finding peers came close. After estimated costs, overnight trading alone did better than trading both windows. Whether the blend beats PCA after costs remains open.”

## Where to make room

- **Talk.** Roughly 5,700 words of main notes take 42 minutes at 135 words per minute, before pauses. For 35 minutes, aim for 4,200 words. Move 18’s older result and 27’s recap to backup. Keep 20 as the overview. Explain blocks on 8, pairing on 31 and only the cost reversal on 33.
- **Paper.** Cut the eight-line roadmap on pp. 2–3. Move Figure 2c’s +0.59 comparison to §11, once readers know both portfolios. Keep Table 4 on one page. The current break on pp. 19–20 separates the rows readers need to compare.

<details>
<summary><strong>Suggested replacement abstract</strong></summary>

> Can topological data analysis identify better peers for hedging late-day stock moves? We study 200 large US stocks from February 2017 through December 3, 2026. At 3:50 p.m. we rank stocks by how far their prices sit above or below their own volume-weighted average price since the open. We take positions against the part of each rank that the hedge cannot explain and exit at the next opening auction. We build peer groups by tracking which stocks stay connected as we vary the correlation threshold after removing market movements. Assuming immediate fills before costs, these groups achieved an overnight Sharpe ratio of 4.15, compared with 2.51 for sectors and 3.84 for average-linkage clustering. The gap with average linkage was inconclusive. Combining the groups with principal components raised the overnight Sharpe to 4.92. After modeled spreads and fees, overnight trading alone outperformed the combined day and night strategy. The backtest uses a stock list and earnings information known in hindsight.

</details>

<details>
<summary><strong>Opus review checklist with evidence</strong></summary>

Line numbers refer to the December 15 report source at `8b3407f`. Review each item independently. Preserve hand edits in the saved master. The builder overwrites it.

Use [the first experiments](equity/FINDINGS_V1.md) for the original timing and [studies 61–62](equity/results/s61_final_numbers/NUMBERS.md) for the final window. The [December 13 review](equity/results/s59_slide_check/README.md) explains the earlier figures and the correction to day-trade eligibility. The current 5.29 already includes that correction.

- [ ] **First test · 7–9, lines 148–154 and 185.** [Study 0](equity/studies/s00_baseline_check.py#L29) separates the close-to-close signal from the next open-to-close holding period. [Figure code](presentation/make_master_figures.py#L491) annualizes the arithmetic mean. On the 2,446 archived returns at 10×, 7.548% arithmetic becomes **−0.36% compounded** using `prod(1 + 10*r)^(252/2446) − 1`. Use −0.4% for consistency or label 7.5% arithmetic. Keep Sharpe 0.19 and the unreinvested chart.
- [ ] **Portfolio construction · 19–24, 27, 29, lines 298, 306, 403 and 454.** In [the implementation](equity/tdaeq/late_day.py#L103), exclusions come before ranking separately in each half. Move “rank” inside each branch on 27. Eligible stocks and weights can differ. Each multiplier lies between 0.5 and 1.5. Their product can exceed that range. Size follows the weighted residual. Only dollar and market-beta neutrality carry through the blend. The [day version](equity/studies/s61_final_numbers.py#L88) averages tied ranks and omits the late-volume multiplier.
- [ ] **Hindsight · 25, 28, 42, lines 49, 102–103, 337, 426, 579–581 and 666.** Say “17 additional sessions.” [Study 58](equity/results/s58_astra_audit/README.md#L15) and [study 59](equity/results/s59_slide_check/README.md#L21) document prior inspection. The 303 test different stocks on the same dates. At the first headline, disclose realized filing times. With 3:50–4:00 average fills, 4.73 uses hindsight and 4.15 uses last year’s dates ±1 session, both before costs. The 4.6–4.7 estimate is hypothetical.
- [ ] **Inference · 31, 34, 37, lines 174, 412–424 and 547–566.** Use “interval excludes zero” or “inconclusive” in place of “certain” or “tie.” In 37’s notes remove “both passed.” [Study 51](equity/RESULTS.md#L2065) gives −0.01 to 8.74 after six tests for the ring-volume interaction. The [closing-link result](equity/RESULTS.md#L2259) cleared its correction. Neither replicated on the 303.
- [ ] **Costs · 33 and 40, lines 489–517.** Say “1.25 bps more return per day before costs and 1.32 bps more in modeled costs.” [Study 62](equity/results/s62_night_day_costs/report.json) includes about 1.23 bps of extra spread and 0.09 of extra fees. Under quoted spreads, night alone scores 0.48 fast and 0.06 worked. Use “nearly erased” in place of “wipes everything out.”
- [ ] **Rings and timing · 35–39, lines 526–544 and 583.** On 36 and Figure 13a, note that intermediate links are omitted. The final link completes a filling with other triangles already present. [Study 54](equity/RESULTS.md#L2195) finds both endpoints on the drawn loop only 16% of the time. On 39, name the [NYSE Arca hours expansion](https://www.nyse.com/trade/equities/extended-hours-trading) on December 6. [Study 36](equity/RESULTS.md#L1454) already used some overnight trading data.

**Verification.** Reviewed the saved slides and notes, a LibreOffice rendering and the PDF. Recomputed the comparison table from [study 61 daily returns](equity/results/s61_final_numbers/daily_returns_more.csv) and [study 62 modeled returns](equity/results/s62_night_day_costs/daily_net_returns.csv) using 2,000 paired 60-session block resamples. The check starts with saved returns. It does not reconstruct them from raw trades.

</details>
