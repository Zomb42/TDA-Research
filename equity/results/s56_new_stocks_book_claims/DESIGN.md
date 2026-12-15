# Study 56: the book's other claims on the 303 new stocks (design)

Fixed on December 12, 2026, after study 55 and before any of the numbers below was computed on the new stocks. Any
later change is listed at the end under "Changes", with its date and reason.

**Why.** Study 55 found that the night book holds on the other 303 S&P 500 stocks with every rule unchanged, and
that study 54's closing-link effect does not. Four other claims rest on the 200 alone. Two were found after looking:
the late-volume weight (studies 48–49) and the yearly-ring lead (studies 51, 53). The other two are TDA's
contribution to the book (studies 45, 49). The new stocks test all four once, with nothing changed.

**Data and rules.** As in study 55: the 303 stocks (`TDAEQ_UNIVERSE=rest`), 2017 – November 9, 2026. Groups,
components, rings, weights and books are rebuilt on those stocks alone, with every setting as in the 200. The code is
run on the 200 first, where it must reproduce the published numbers (listed below), and then once on the new stocks.

**Primary tests (four, Bonferroni 4).** A claim replicates if its interval corrected for four tests (99.375%) lies
above zero.

| | Claim | Measured as (as in the study named) | The 200 | Chance of passing if the 200's size were true |
|---|---|---|---:|---:|
| P1 | Late moves on a crowded last hour reverse more | Per-dollar night return, heaviest third minus lightest third of late concentration, inside fifths of move size; book without the weight (study 48, test b) | +1.34 bps (97.5%: 0.68 to 2.00) | about 98% |
| P2 | The volume effect is larger on yearly H1 ring stocks | Late concentration × ring interaction in study 51's regression | +3.92 bps (0.78 to 7.21) | about 46% |
| P3 | TDA groups add to the night book | Sharpe, weighted TDA + PCA minus weighted PCA only, fast timing (study 49) | +0.35 (0.02 to 0.67) | about 36% |
| P4 | TDA groups add to the day + night book | Sharpe, weighted fast night + day arm, TDA + PCA minus PCA only in both (studies 45, 49) | +0.61 (0.31 to 0.96) | about 88% |

The chances are rough (a normal approximation from the 200's interval widths, at the four-test level). They say
what a failure would mean: for P1 and P4 a failure would be strong evidence against the claim; for P2 and P3 a
failure is likely even if the claim is true, and only the estimate's size is informative.

**Secondary (reported, not tests).**
- S1. The book with and without the late-volume weight: Sharpe at the fast and worked timings, the change in mean
  return (bps a day) and in Sharpe with 95% intervals, before and from 2024 (studies 49, 52).
- S2. Study 48's per-dollar levels by third of late concentration.
- S3. The ring lead's dose-response: strong-ring and weak-ring interactions (median split of lifetime ÷ ceiling),
  and strong minus weak (study 53 C3, F3).
- S4. The ring interaction against 500 block shuffles (each stock's ring flags moved to another stock, the same
  shuffle within each 60-day block; study 53 F1).
- S5. The ring interaction with study 43's plain between-groups measures in the model (study 53 C1).
- S6. The day arm alone: Sharpe, and TDA + PCA minus PCA only (study 45).
- S7. The plain competitor for P3 and P4: average-linkage groups in place of TDA groups (study 37's version), cut
  two ways: at the group count that groups as many stocks as TDA does each day, which adapts to the larger list, and
  at 100 groups as in the 200. TDA minus plain, in the night book and in day + night.
- S8. The halves alone (TDA half, PCA half, weighted) and the nearest-peer weight (the book with it minus without).

**Reproduction on the 200 (must match before the new stocks are run).** P1 +1.344, P2 +3.915, P3 +0.353,
P4 +0.610, S1 fast Sharpe change +0.169, S3 strong ring +7.41, S4 share of shuffles at or above the real value
0.014, S6 day arm Sharpe 3.06 and TDA + PCA minus PCA only +0.463.

**Changes**

- December 12, before the run on the new stocks, no change to the rules: the code check on the 200
  (`report_200.json`) reproduces every listed number exactly (P1 +1.344, P2 +3.915, P3 +0.353, P4 +0.610, S1 +0.169,
  S3 +7.41, S4 0.014, S6 3.056 and +0.463), and the worked-timing books (4.744 with the weight, 4.566 without)
  match study 52.
- December 13, wording only (found by Astra, study 58): the interval "corrected for four tests" is the 0.625th to
  99.375th percentile, a 98.75% two-sided interval, not "99.375%" as written above. The code always used the
  intended Bonferroni correction (0.05 / 4 split over two tails), so no result changes.
