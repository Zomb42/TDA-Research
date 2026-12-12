# Equity study: what does the shape of stock relationships tell us?

Data: 200 large US stocks plus SPY, daily, January 2016 – November 9, 2026 (`market_data/datasets/equity_daily_expanded_2016_2026-11-09`). Later studies use extensions to November 27, December 2 and December 4, SEC earnings times, and from study 36 the official auction prices (`tdaeq/data.py`: `LATEST`, `EARNINGS`, `EXTENDED`).

**Current best strategy:** the recommended late-day book at the top of [RESULTS.md](RESULTS.md) (studies 21–27, plus the late-volume weight of studies 48–52 from December 11), built by `tdaeq.late_day.recommended` (`late_volume=False` gives the book before December 11). Its numbers are study 52 (study 41 without the weight): official open, spin-off fix, worked 3:50–4:00 fills. What changed November 19 – December 3 (studies 20–31), with charts: [REVIEW.md](REVIEW.md); it and the December 4 talk deck predate studies 36–52. Astra's independent review: [ASTRA_AUDIT.md](ASTRA_AUDIT.md) and study 42.

Three questions, and how TDA is used for each:

| Question | TDA's job | How we score it |
|---|---|---|
| **A. Shared movement** — which stocks move together? | Find peer groups and market-wide shape | Do the groups still move together over the next 20 days? |
| **B. Neutral portfolio** — can we cancel common risk? | Give a cleaner picture of which stocks share risk | Realized volatility of the portfolio afterwards |
| **C. Reversal** — does a surprise move bounce back? | Say which surprises are likely noise | Rank correlation between the signal and the next return |
| **D. Strategy** — combine whatever works | — | Return and Sharpe on dates not used to design it |

What the earlier 23 experiments found: [FINDINGS_V1.md](FINDINGS_V1.md).

## Layout

```
tdaeq/      shared library (data, factors, clusters, topology, signals, portfolio, risk, evaluate, plots,
            late_day = the recommended book, volume = shares traded up to 3:50 or 3:40)
studies/    one script per question; each writes to results/<name>/
results/    figures and tables written by the studies
RESULTS.md  what the studies found
tests/      checks on the library
literature/ the exact maths of the reversal strategy
```

## Running

```sh
conda run -n tda python equity/tests/test_tdaeq.py            # library checks
conda run -n tda python equity/studies/s00_baseline_check.py  # new code reproduces the old numbers
conda run -n tda python equity/studies/<study>.py             # any study
```

## Rules for every study

1. **Time split.** Design on dates before 2024. Confirm once on 2024 – Nov 9, 2026 (these dates were already looked at by the old experiments, so treat them as a weak check). Data after Nov 9, 2026 is the real test.
2. **Noise first.** A shape only counts if scrambled data does not produce it.
3. **Plain competitor.** Every TDA number sits next to a simple method using the same inputs.
4. **Before costs**, with fills at the daily open and close.
5. **Know the two traps** (both measured in `s09_ml_forecast`): the stock list was chosen with hindsight, and close-to-close results use the close as both signal and trade price.

## Results

Full write-up with figures: **[RESULTS.md](RESULTS.md)**.

| Study | Question | Result |
|---|---|---|
| `s00_baseline_check` | Does the new library reproduce the old numbers? | Yes, all six |
| `s01_noise_floor` | How much of the shape is real? | H0 links are real (94% beat noise at 252 days); total ring lifetime is lower than in noise and mirrors average correlation |
| `s02_peer_groups` | Do long-lived H0 branches make good peer groups? | Peer correlation 0.62 against 0.41 for sectors. Scored on identical stocks (study 42), slightly better than average linkage at 100 groups (+0.006 / +0.016) |
| `s03_signal_search` | Is there any bounce? | Small; the steadiest form is the 1-day move relative to TDA peers (positive in 10 of 10 years) |
| `s04_peer_reversal_book` | Does it make a strategy? | Gross Sharpe 0.81 against 0.30 for market-neutral; breaks even at 0.8 bps of cost, so not profitable after costs |
| `s05_when_is_the_bounce` | Does tightness or VIX strengthen it? | No stable pattern |
| `s06_risk_estimates` | Do tree-based risk estimates help? | Better than raw, worse than standard shrinkage |
| `s07_market_shape` | Does shape warn of risk? | No; classic summaries are 80–85% explained by average correlation |
| `s08_path_shape` | Does the barcode of a stock's own path (Zeng et al. 2021) help forecast it? | No; gain in rank correlation +0.0011 and +0.0015, both intervals include zero |
| `s09_ml_forecast` | Does machine learning without topology help? | It doubles the gross Sharpe (0.9 to about 2.0), but a one-line rule on the late part of the day's move matches it, and the effect needs a trade at the close it is measured on |
| `s10_late_day_tradable` | Is the late-day reversal tradable? | It is visible before the close: seen 20 minutes before, traded 10 minutes before, Sharpe 2.2 before costs (1.6 to 3.0). It breaks even at 0.70 bps per dollar traded, about the size of trading costs |
| `s11_late_day_characterize` | Does the TDA hedge matter, and where does the profit come from? | TDA peers 2.21 against 1.43 for sectors and 0.88 for the market; positive in every sector and year; tuning on early years picks a worse version |
| `s12_late_day_costs` | Is it profitable after measured spreads and fees? | Ordinary orders lose money (spread 3.2 bps). Closing auction in, opening auction out: net Sharpe 0.97 (0.30 to 1.63), 1.4% a year per dollar of gross |
| `s13_intraday_barcode` | Does the 1D-sweep barcode of the day's 5-minute path say which late moves reverse? | No: its total is exactly distance travelled minus range, the rest is 72–74% explained by plain path measures, and adding it does not improve any forecast |
| `s14_learned_filter` | Does learning the curve the barcode is taken of (the paper's Remark 3.2) help? | No: the same as the model without the barcode (Sharpe difference 0.00), and below the one-line rule |
| `s15_straight_runs` | Do straight runs into 3:40 reverse more than choppy ones (seen by chance in study 13)? | Not confirmed on 1,961 unseen days: every third reverses, gap +1.5 bps (−1.5 to 4.5) |
| `s16_tuning` | Would small changes to the settings make it better? (576 versions, 2017–2026) | No: the current settings rank 18th; nothing beats them consistently, and tuning that cannot see the years it is scored on does no better |
| `s17_exit_timing` | Sell at the open, a few minutes later, or hold longer? | Sell at the open: Sharpe 2.21 against 1.20 at 10:00 and 1.64 at the next close; the first 5 minutes after the open move against the book |
| `s18_combining_and_speed` | Do blended versions, other strategies, or a faster signal help? | Fair blends add a little (2.34 against 2.26); the 5-day reversal is uncorrelated but weak (+0.1); a signal read and traded at 3:50 at the midpoint earns +0.46 bps a day, and it is not bid-ask bounce |
| `s19_grouping_checks` | Does it matter which stocks TDA groups together, and do the correlation window and rebuild frequency matter? | Members shuffled within sectors: median 1.63, best of 300 1.96, never TDA's 2.21. More frequent rebuilds help, mostly reached by every 5 days (daily +0.04 on average); shorter windows do not help; slightly better settings exist but do not hold across periods |
| `s20_density_k` | Does HDBSCAN's density step (`min_samples` k) help with the smallest group kept at 2? | No: k = 1 and 2 are identical by construction, k = 3 gives 2.06 and k = 5 gives 1.59 (−0.62, interval excludes zero). Daily rebuilds +0.07 overall, not better from 2024 on |
| `s21_combined_tuning` | Do the small gains add up, and what do per-share fees do at $10M × 10x? | Yes: signal and trade at 3:50, groups rebuilt daily, ranked signal gives Sharpe 3.24 (current 2.20), 53% a year at 10x before fees, and keeps its edge at the midpoint. At 1¢ a share it loses money; break-even is about 0.75¢ |
| `s22_pca_hedge` | Does the standard hedge (SPY + top K principal components) match the TDA groups? | Yes, or better: PCA 25 on all stocks 3.94 against TDA 3.24 (+0.70, 0.07 to 1.34), all of it before 2024 (tie from 2024 on). TDA groups + 5 components 3.56 (+0.32, 0.12 to 0.54); half of each book 4.06 |
| `s23_earnings` | Do earnings nights hurt the book, and can a report predict its peers' moves? | Reporters are 1.6% of the dollars but 31% of the variance; leaving them out: +0.59 (TDA book), +1.02 (PCA book). Their late moves do not reliably reverse; a reporter's opening jump does not predict its peers' later moves (TDA, sector or nearest-5 peers) |
| `s24_weekends` | Does the late move bounce back harder over a weekend? | A little, not reliably: 10.5% of the late move given back over weekends against 6.2% on weeknights (difference −5 to +15 points); big moves the same share; the whole Friday move does not reverse |
| `s25_sizing` | Can the book be sized up on favourable days? | No: VIX and the spread of late moves predict profit but also risk in proportion; no rule beats constant size on unfitted years; a volatility target halves the worst day at the same Sharpe |
| `s26_recommended` | The recommended book in full, at two trade timings | Half TDA (nearest-peer weighted) + half PCA-15, reporters out. Signal and fill at 3:50: Sharpe 5.13, 65% a year at 10x before fees, break-even 0.84¢ a share. Signal at 3:40, orders worked to 3:50: 3.85, 48%, break-even 0.65¢. 12 unseen days in line with history |
| `s27_tda_revisited` | Do earlier topological ideas work on the late-day book? (13 tests, multiple-test intervals) | One passes: weighting by nearest-peer correlation (H0 merge height) +0.25 for the TDA book (0.04 to 0.47), positive in all 10 years; recommended book 4.96 → 5.13. Coarser groups, other weightings, H0/H1 market-shape sizing and the group-wide late move fail |
| `s28_plain_blend` | Is the blend gain TDA's, or would plain peer groups give it? | TDA a slightly better PCA partner: blend 5.13 against 4.96 with plain average-linkage groups (+0.17, −0.09 to 0.43); at a 20% share plain groups add nearly as much to PCA as TDA (+0.16 against +0.23); at the ten-minute timing the blend does not beat PCA alone |
| `s29_joint_regression` | One regression with TDA groups and components together, instead of two halves blended? | No: joint K = 15 scores 4.81 against the blend's 5.13 (−0.32, −0.73 to 0.06); ahead from 2024 on, behind before; grouped stocks only 4.29 |
| `s30_merge_and_cut` | Merge rule (single vs average linkage) × cut rule (persistence selection vs one cut): which matters? | The cut rule, on the H0 tree: one cut chains a third of stocks into one group and loses 1.71 Sharpe (0.99 to 2.61). With persistence selection, single and average linkage tie (−0.10). Average linkage + persistence ≈ average + a well-chosen cut |
| `s31_best_book` | Which TDA share is best, and how does the best book compare with everything else? | Flat from 20% to 50%; 30% on top at both timings (5.19 fast, 3.97 ten-minute), +0.06 / +0.11 over 50/50, not certain. 30% TDA beats PCA alone at the fast timing (+0.29, 0.06 to 0.54) and the original book by +2.99 |
| `s32_paper_ideas` | Do published ideas add to the book (overnight-move reversal during the day, pre-earnings reversal, move-to-3:30 reversal into the close)? | Two do, before costs. Day leg clean 3.05 (the paper's open-price version is not tradable; two-thirds of the edge is in the first 5 minutes). Move to 3:30 → close 5.63, positive every year. Night (ten-minute) + both: 5.50 against 3.85 (+1.64, 1.07 to 2.38). Pre-earnings weighting does not help |
| `s33_day_night` | Day arm + night book only (no overlapping close arm); is TDA significant there? | Night ten-minute + day (equal risk) 4.46 against 3.85 (+0.61, 0.11 to 1.27). TDA + PCA vs PCA only in the combination: +0.38 (0.06 to 0.88), p = 0.008, ahead in 8 of 10 years. In the day arm TDA groups beat PCA alone (2.85 vs 2.58), unlike the night book |
| `s34_day_arm_checks` | Does the day arm depend on its exact times? (data to December 2) | No: signal at 10:30 or exit at 3:30 all stay profitable (2.26–3.06), and TDA + PCA beats PCA only in all four (Bonferroni). Edge sits early. 15 unseen days positive |
| `s35_day_night_costs` | Do the day and night arms survive measured spreads? (quotes and trades at 10:00–10:30 and 3:45–3:50, every 5th day) | Day arm: no (net −1.27 at what trades paid; adding it hurts). Night book: closing auction in, opening auction out, fee only, net 1.97 (1.05 to 2.88); at 3:50 net 2.68 at what trades paid, 0.64 crossing the quoted spread |
| `s36_day_night_pieces` | Is the daily "open" the auction price? Where, from 3:50 pm to the next open, does the night book earn? (auction prints, extended-hours bars, night quotes; data to December 4) | The daily open equals the official auction price on only 54–73% of stock-days and flattered every night book by about 0.6 Sharpe. From 2023 the gain sits between 3:50 and about 4:30 pm; the opening auction gives about 1 bp back; the close-to-open book earns almost nothing. Day arm: mostly bets against the first half hour |
| `s37_claims_official_open` | Every TDA claim at the daily vs official open; data fix for wrongly adjusted spin-offs | Every row moved by at most 0.21; conclusions stand. Spin-off fix (RTX's fake −71% night): +0.30. With it, TDA vs PCA alone is a tie and the 50% share over PCA is +0.39 (certain alone, not after study 36's 3-timing correction) |
| `s38_rings` | H1 rings traced to their stocks: are ring stocks hedged worse by TDA groups? | About 3 rings a day beat a market-plus-sectors world (20 stocks, close at correlation 0.32). Ring stocks slightly harder to hedge by group (+9%, just certain, after a units fix); leaving them to the PCA half −0.09, not certain |
| `s39_group_pieces` | TDA groups built from overnight moves, late moves or post-PCA returns instead of daily returns | All worse in the blend, each certain: −0.66, −0.42, −1.03 |
| `s40_flow_days` | Is the reversal stronger on heavy-flow days (month-ends, options expiry, quarterly index days)? | Quarterly days 5.1 vs 1.7 bps (+3.4, certain), almost all after the close (against matched days +3.9, not certain: study 42); month-ends and options expiry not certain; doubling size +0.11, not certain |
| `s41_headline` | The headline numbers on the final data (official open, spin-off fix) | Fast 4.77 (3.95 to 5.66); 3:50 signal worked to 4:00: 4.57, 1.95 after the effective spread; 3:40 signal 3.64. TDA + PCA vs PCA after costs +0.06, not certain. Calendars from last year's earnings dates recover about half the earnings gain. Closing auction in / opening out 1.51, but 0.57 from 2024 on |
| `s42_independent_review` | Independent review by Astra (another agent): reproduce, correct, add execution checks | Reproduced studies 37/41 exactly. Study 2 scored rivals on different stocks; on identical stocks TDA peers lead slightly. Exits are large next to the opening auction (median 6.9%, 95th percentile 66% at $100M). Earnings filter uses after-the-fact dates |
| `s43_ring_hedge_forecast` | Does sitting on an H1 ring forecast a stock's future hedge error beyond plain measures? | No: 0.02% less error (−0.03% to 0.08%). Loops are valid (99.9% pass the cocycle check), ring stocks hedge 14% worse, but past hedge error and correlations already explain it |
| `s44_peer_lifetimes` | How often are stocks peers, how long do groups and rings last, and does a long bar in the persistence diagram mean a lasting group? | The 54 pairs that are peers on 80%+ of days are textbook twins within one sector. Groups with long bars are together again a year later far more often at the same tightness (57% vs 30% to 99% vs 69%), but the bar does not improve next-month peer correlation (0.05%, not certain). Rings are fleeting: 30% still there after a month, almost none after six |
| `s45_day_arm_and_rings` | The day arm on the final data (before costs), and do H1 rings predict nights when the reversal fails? | Day arm 3.06; night fast + day 5.14, where TDA + PCA beats PCA alone by +0.62 (certain). Rings do not predict failed nights: the ring count's correlation with the night's return is +0.06, the opposite sign, and flat from 2024 |
| `s46_intraday_rings` | Rings built from the last 10 days of 30-minute returns: do they mark stocks or nights where the reversal fails? | No. A new, fast-changing structure (15% overlap with yearly rings), but ring stocks reverse as well as others (+0.34 bps per dollar, not certain); ring counts predict nothing; leaving them out −0.13. Plain cross-group pull hints the other way (−1.5, not certain) |
| `s47_late_move_prominence` | The day's late moves as heights on a 5-closest-peers map: does a move that stands out (0-dimensional persistence) reverse more, and are days of isolated moves better nights? | Per stock yes: "peaks" earn 2.6 against 1.4 bps per dollar, +1.4 at the same move size (checked after the fact). But persistence adds nothing over the plain "did a close peer move further?", weighting the book by it −0.10, and day-level isolation predicts nothing |
| `s48_volume_and_reversal` | From Liu and Stentoft (2026): does volume say which late moves are order pressure (reverse) and which are news (stick)? | Abnormal volume for the day: no difference (+0.12 bps per dollar, not certain), and weighting by it −0.33. Late concentration (share of the day's volume traded 3:00–3:50, against the stock's norm): top third 2.45 against 1.11 bps per dollar at the same move size (+1.34, certain), robust to every check. Weighting the book by it, chosen after seeing that: +0.17 fast, +0.18 worked; adopted December 11 (studies 51–52) |
| `s49_late_volume_weight` | What does study 48's late-volume weight do: capital, hedges, timing, halves, day + night? | Capital, hedges and trading unchanged ($1 gross, all neutral, same spread paid). It moves about 11% of the dollars toward stocks with a crowded last hour: +0.125 bps a day, risk +3%, Sharpe 4.77 → 4.94. Half the gain arrives 3:50–4:00. TDA half +0.12 (not certain), PCA half +0.21; TDA's contribution unchanged. Day + night 5.14 → 5.31. A morning version for the day arm hurts (−0.18) |
| `s50_late_volume_and_tda` | The late-volume weight: % a year, relation to the price-move rank, enhancement or hedge, and does TDA interact? | At 10x: 57.6% → 62.5% fast, 51.5% → 55.8% worked, 112% → 121% day + night; higher in all 10 years. Unrelated to the price-move rank (−0.01). An enhancement: the tilt is a 23¢ self-financing stream with Sharpe 1.5, correlation 0.04 with the book. It is the stock's own crowded last hour that matters, not its group's: the same with TDA groups, sectors or 5 closest peers, so TDA does not interact |
| `s51_volume_and_topology` | Does the volume effect interact with H1 rings, H0 merge height, having a group, or late-move peaks? Is a persistence version of the volume measure better? | No certain interaction. Lead: on yearly H1 ring stocks the volume effect is about 3.5 times as large (+3.92, 0.78 to 7.21; just short of certain after a 6-test correction; 8 of 10 years), but a stronger weight there adds nothing (+0.004). Peaks and volume add up. The persistence version is worse (−0.15) |
| `s52_headline_late_volume` | The headline numbers with the late-volume weight in the recommended book (study 41 repeated) | Fast 4.94 (63% a year at 10x), worked 4.74 (56%), 2.20 after the effective spread (21%); night + day 5.31; TDA + PCA vs PCA alone unchanged |
| `s53_ring_volume_lead` | Study 51's yearly-ring lead: is it real, is it TDA's, is it worth anything? | Not explained by plain between-groups measures (+4.26 with them in); grows with ring persistence (strong rings +7.4, weak +0.5; difference +6.9, 0.7 to 13.1); acts overnight. A fair shuffle test gives p = 0.014: better than chance, not certain after 6 tries. Worth nothing in money (5.5% of dollars; best book +0.02). The first H1 result a plain measure does not reproduce |
| `s54_ring_birth_and_closing` | How rings are born and close: which pair closes each loop (birth link) and which fills it (closing link); do rings close by industries coming together; mean reversion at 1, 5 and 21 days with liquidity | Birth links always bridge two TDA groups and are as stable as the loop; closing links are the least stable piece. Rings fade by converging 43%, breaking 57%, unrelated to market correlation. Closing links do not come together more than look-alike pairs (−0.007, −0.023 to 0.012). Closing-link stocks reverse more: +2.95 bps per dollar at night, +6.82 over one day (certain, opposite to the prediction; look-alike pairs show nothing). 1-, 5-, 21-day reversal books: Sharpe 0.66, 0.77, 0.76. Worth +0.03; not adopted |
