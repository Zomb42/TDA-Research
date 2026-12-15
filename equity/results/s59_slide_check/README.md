# Verification of the equity results

December 13, 2026 · 200 stocks · February 2, 2017 through November 9, 2026 · 2,456 entry dates

**The combined strategy's published gross Sharpe is 5.31.** Study 58 highlighted a different row, the overnight trade with a later fill and a prior-year earnings estimate. Its 4.15 should have been labeled as a sensitivity check. Both rows existed in the December 11 commit before the audit. The presentation and all seven portfolio reference files are byte-identical to that commit. No slides, reference results or strategy code were changed by this check.

## What the existing data establish

[Read-only check against Git](git_reference.json) · [Standard-library calculation](../../studies/s59_git_reference.py) · [Original combined result](../s52_headline_late_volume/day_and_night.json) · [Original earnings-calendar table](../s52_headline_late_volume/report.json)

All entries are annualized daily Sharpe before spreads, fees, impact, borrow and financing. Each row uses the same history. The day arm enters at the 10–10:30 volume-weighted price following the 10 a.m. signal and exits ten minutes before the close. Fast nights assume a fill at the signal's last trade. Worked nights use the subsequent ten minutes' volume-weighted average price. Times are for regular sessions.

| Portfolio | Original record | Recomputed |
|---|---|---:|
| Day plus fast night, original earnings filter | Study 49 daily combined returns and study 52 | **5.309692** |
| Day plus worked night, original filter | Study 52 | 5.192328 |
| Fast night alone, original filter | Study 52 | 4.937602 |
| Worked night alone, original filter | Study 52 | 4.744484 |
| Worked night alone, prior-year proxy | Study 52 earnings calendar, ±1 trading day | **4.149586** |

I read the old daily returns directly from Git revision `06843674521ab7721fab8485e6d9eef7e3266c94`. Study 49 already saves the combined series. A second calculation added study 36’s day returns to study 52’s night returns using the original risk weights. The largest discrepancy across all 2,456 combined days was below 3 × 10⁻¹⁶ per dollar. The 17 additional entries through December 3 give **5.314** for all 2,473 dates. This extension was already inspected.

The day multiplier uses the night standard deviation divided by the day standard deviation over the preceding 126 sessions, clipped to 0.25–4, with 1 for the first 60 days. Annualized Sharpe is √252 times daily mean divided by sample standard deviation. For the combined result the inputs in basis points are 3.197 and 9.558. For 4.15 they are 1.785 and 6.827. In particular, the calendar change barely moved the worked night mean from 1.780, but raised its daily volatility from 5.954. The original filter uses realized SEC filing times. The proxy shifts last year's dates forward 364 days and excludes one session on either side. Neither is a verified archive of advance earnings announcements.

Study 52's own estimate after the effective spread and fixed fee is 1.927 for the proxy night. Study 58's separate 1.43 → 1.75 experiment adds 0.1¢ per share each way, changes the hedge and scales exposure. All 30 cost and sizing combinations reproduced from study 58's daily cash flows. This verifies their arithmetic only. No fills are observed.

## Does the presentation agree?

All [6,044 numeric points](chart_values.csv) across ten native charts match at the displayed precision using the historical data versions. All three geometry images match the local sources byte for byte. The slides are useful checks on the earlier design.

- **Slides 14–15 and 19–21.** Only the night was traded for the 5.13 result. Directly recomputing the original [study 30 daily returns](../s30_merge_and_cut/daily_returns.csv) gives 2.384 for one cut of the tree, 4.098 with persistence, 4.903 for principal components alone and 5.131 for the blend. Study 26 independently gives the same 5.131. The version with a 3:40 signal traded by 3:50 was 3.855. Slide 19 plots a running sum at 10× exposure on common dates sampled every fifth session. Its last displayed point is November 2. Slide 20 uses the full study 26 series. Neither line is a Sharpe series. [Deck calculations](deck.json)
- **What changed.** The earlier implementation used a daily bar's first trade, despite the auction description. With the later data and action corrections, holding the old unweighted design fixed gives 5.391 on daily opens and 4.768 on official opens with fallback. Adding late-volume weighting gives 4.938. The original 5.31 then includes the day arm. Same-price fills, corporate action knowledge, a stock list chosen in hindsight and realized filing times remain assumptions.
- **Slides 5 and 7.** The three hand-picked industry triples really are three selected groups. Their past-year correlations were 0.874, 0.698 and 0.831, vs 0.017 for one of each. A regression intercept forces every cumulative residual to end at zero when fitted on that same year. Fitting only on preceding days still gives 0.885, 0.699 and 0.835 vs approximately zero. This supports co-movement. The endpoints provide no evidence for a reversal. The tree is recomputed on the 30 pictured names and colored with the 200-stock assignments. Retaining paths through the other stocks lowers 388 of 435 pairwise joining heights. The tree used for trading includes the full eligible set. [Residual check](slide5.csv) · [Tree diagnostics](geometry.json)
- **Slide 8.** The earliest merge at 0.099 joins GOOG and GOOGL. Dropping GOOG moves the first merge to 0.337 and leaves 124 of the 125 merges below distance 1. The 108 actual H1 loops include one spanning 1.144 to 1.267. None of 99 market-preserving or 99 sector-and-market-preserving scrambles reached its 0.123 span. There were many more short loops in the scrambles. This is one selected date and a distance range, with no direct inference about days or profits. The 5.31 book never uses H1. [All runs](slide8.csv) · [Longest loop](longest.json)
- **Slides 13 and 17–18.** The decile chart uses a median 131 stocks after peer and event exclusions. The 190 names describe the blend. The code ranks within each eligible half after exclusions. The H0 half also weights nearest-peer strength. Each half satisfies its own regression constraints. Only cash and SPY neutrality are shared in the blend. In particular, group neutrality applies to the H0 half.

## TDA checks against prior results

The H0 tree links stocks as the permitted distance increases. The project uses single linkage on SPY-adjusted returns and selects stable branches with HDBSCAN. Rebuilding from the tree via study 30 reproduced **all 2,473 daily group assignments**, comparing pairs and ungrouped status. A separate weighted within-group centering and beta regression matched the library's H0 positions to 6 × 10⁻¹⁵ or better. The typical largest group was 13 vs 45 for one cut, as on slide 15. The median was 133 grouped stocks for both. Counts matched exactly on 85% of dates. [Daily checks](group_check.csv) · [Summary](checks.json)

**The earlier peer result also reproduces.** I read the original price files, estimated the SPY regression by covariance, used study 30's selection routine, enumerated average-linkage cuts and fitted the local regressions directly on the observations. The code calls no study 57 or 58 scoring functions. For the next 20 days I compared each stock with its contemporaneous peers using weights frozen before the test. These are tracking measurements, with no trading or price forecast.

| Study 57's exact common targets | Plain average linkage | H0 | H0 scaled by volatility | Ten fitted neighbors | Squared error reduction vs scaled H0 |
|---|---:|---:|---:|---:|---:|
| 200 before 2024 | 0.614 | 0.622 | 0.624 | 0.652 | 18.7% |
| 200 from 2024 | 0.631 | 0.650 | 0.651 | 0.684 | 20.2% |
| Other 303 before 2024 | 0.616 | 0.638 | 0.639 | 0.668 | 19.4% |
| Other 303 from 2024 | 0.664 | 0.683 | 0.684 | 0.711 | 20.4% |

The center columns are correlations. Study 57 only scores stocks covered by both grouping methods. Study 58 used corrected histories and the broader set of H0-covered targets. On that sample the original 20.9–24.1% reduction in squared tracking error reproduced across all 242 stock-set windows. **On the narrower original sample it is 18.7–20.4%.** The fitted neighbors can differ for every stock. They need not produce usable disjoint groups. [Independent comparison](peer_reference.csv) · [Code](../../studies/s59_peer_reference.py)

## Additional diagnostics, separate from published results

**Where the gain came from.** Study 49’s stored combined returns give 4.700 for principal components (PCA) alone and 5.310 for the H0 and PCA blend. The change is +0.610 [0.306, 0.960]. Daily volatility fell from 10.47 to 9.56 basis points, while the mean rose from 3.10 to 3.20. Using the blend only by day gave 4.969 and only at night 5.021. Sharing the same day scaling still gave a +0.599 difference. The separate 303-stock check in [study 56](../s56_new_stocks_book_claims/report_rest.json) found +0.343 [−0.123, 0.842]. Both stock sets share the same dates.

| Alternative to the 5.310 day and fast night blend | Gross Sharpe | H0 blend minus alternative, 95% interval |
|---|---:|---:|
| One cut of the H0 tree plus PCA | 3.676 | +1.634 [1.210, 2.186] |
| Average linkage plus PCA, matched coverage count | 4.879 | +0.431 [−0.031, 0.733] |
| Average linkage plus PCA, cut at 100 | 4.888 | +0.421 [0.025, 0.711] |
| H0 plus PCA without nearest-peer weighting | 5.108 | +0.201 [0.111, 0.327] |
| Average linkage with the same persistence rule plus PCA | 5.168 | +0.142 [−0.088, 0.350] |
| Average linkage plus PCA, exact H0 stock list | 5.184 | +0.126 [−0.060, 0.282] |

The last control inherits H0's screen. It holds the eligible names, tilts and PCA half fixed, then regroups the first half. It absorbs singletons and recovers the group count where feasible. It averaged 0.64 fewer groups at night and recovered 82% of H0 peer pairs. H0's gap was +0.195 [0.036, 0.354] on fast nights, +0.180 [0.006, 0.352] on worked nights and −0.044 [−0.194, 0.084] by day. From 2024 the combined comparison was 4.48 vs 4.53. Persistence clearly helps the single-linkage tree. The exact tree's advantage over other strong groupings is less certain.

**A timing issue in the original day arm.** The 10 a.m. holdings depend on whether a later return exists. Removing that eligibility check affected 600 stock-days over 75 sessions. For this diagnostic 375 missing entries stayed in cash, 86 exits came from the original 3:40–3:50 bar and 139 missing exits used the daily close. The combined result moved from 5.310 to 5.287 and PCA alone from 4.700 to 4.698. The combined change was −0.023 [−0.075, 0.012]. Omitting the 75 dates altogether gives 5.244 vs 4.619. These are sensitivity checks. Missing execution prices remain unknown. [Day check](day_recheck.csv) · [Fallback counts](day_sources.json)

All new intervals use 2,000 paired resamples of 60-session blocks to retain common market shocks and serial dependence. They are pointwise, conditional on the tested settings. The same history has been used repeatedly. No result establishes live performance.

[Design and follow-ups](DESIGN.md) · [All results](performance.csv) · [Paired differences](paired.csv) · [Day and night attribution](attribution.csv) · [Same names](same_names.csv) · [Subperiods](same_names_periods.csv)

## Reproduce

From the repository root, in the existing tda environment, with the default universe and saved caches, run the scripts below in order. The first three rebuild the returns, investigate the day mask and compare first-half hedges. Geometry diagnostics write only in this separate results directory. The Git comparison reads the original commit directly.

```sh
python equity/studies/s59_slide_check.py
python equity/studies/s59_day_check.py
python equity/studies/s59_same_names.py
python equity/studies/s59_deck.py
python equity/studies/s59_geometry.py
python equity/studies/s59_diagram.py
python equity/studies/s59_git_reference.py
python equity/studies/s59_peer_reference.py
python equity/tests/test_s59.py
```
