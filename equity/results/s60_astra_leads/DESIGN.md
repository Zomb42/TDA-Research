# Study 60 · Closing the leads from Astra's audit (studies 58–59)

Fixed on December 13, 2026, before any number below was computed. Any later change is listed at the end under
"Changes", with its date and reason. The trading book stays the 200; the other 303 are a research sample only.
Dates: 2017 – November 9, 2026, as in every recent study. Every date has been seen before, so these tests are fair
for the questions they ask, but they are not tests on new data.

## Lead 1 (the test): do fitted local peers make a better hedge than TDA groups in the book?

Study 58 found that a stock's next 20 days are tracked better by a fitted mix of its 10 nearest stocks than by its
TDA group (21–24% less squared tracking error). It tested those peers only as a change to the signal, which hurt.
Their use as the hedge was left open. That is the question here, and it is also the fairest test of TDA's place
in the book: a plain per-stock peer method against the TDA groups, inside the same book.

**The local half** (replaces the TDA half; the PCA half is unchanged). Each traded day:

- Stocks: those the PCA half may hold tonight (same eligibility, earnings filter and corporate-action rule).
- Each stock's basket: its 10 nearest other stocks in that list, by the past 252 days' SPY-removed correlation.
  Weights from study 58's nonnegative ridge fit (`s58_geometry.local_weights`, penalty 0.25), summing to 1.
  Refit daily, from data before the day, like the TDA groups.
- Signal: the book's 3:50 move, as centred ranks over the list (s). Each stock's distance from its basket:
  e = s − W s.
- Bet on each stock: b = −v e, with v = 1/variance × late-volume weight × nearest-peer weight (the book's three
  tilts; the nearest-peer weight is the rank of the stock's highest past correlation with any other stock in
  the list, 0.5–1.5, as the TDA half ranks it among its stocks).
- Each bet is hedged dollar for dollar with its own basket: positions h = b − Wᵀ b. This is the per-stock version
  of the TDA half, where each group nets to zero; for a group of two the two constructions give the same trade.
- Remove what remains of cash and SPY-beta exposure by least squares, scale to $1 gross. Days with fewer than 30
  stocks hold nothing, as in the book.
- Blend 50/50 with the book's PCA half (`late_day.blend`), exactly as the book blends its TDA half.

**Primary tests** (two, Bonferroni 2; gross Sharpe, fast night: 3:50 last trade to the next official open;
60-day blocks, 2,000 draws, `s33_day_night.diff_test`):

- **P1.** Local + PCA minus the book (TDA + PCA, `late_day.recommended`).
- **P2.** The same, with the local half restricted to the stocks the TDA half holds that day (baskets drawn from
  that list too). This separates better peers from more stocks: the local half can trade every eligible stock,
  while the TDA half trades only grouped ones.

Reading: a 2-test interval above zero means the local half is better; below zero, the TDA half is better;
across zero, no certain difference. No power calculation is possible without a size to aim at; differences in
Sharpe between related books have had 95% intervals about ±0.3 wide (study 59), so smaller differences will not
be distinguished.

**Secondary** (description, 95% intervals): the worked timing (3:50–4:00 average price) before and after study
52's cost model (effective half-spread + fixed fee); before and from 2024; each half alone; local + PCA minus PCA
alone; stocks held a day; the same P1 and P2 on the other 303 as a research check (gross, fast night; no costs
exist for them). **Code check:** the book must reproduce study 52 (fast 4.938, worked 4.744, worked after the
effective spread 2.197), and the local half must be cash and SPY neutral and $1 gross.

## Lead 2: does the no-trade interval's gain carry to other stocks?

Study 58 found, after looking, that a common no-trade interval (each half's neutral regression with an
insensitive region of width = the day's median forecast round-trip cost / 6, `s58_costs.threshold_halves`) beat
the book at similar risk after costs: +0.166 bps a day with a 0.1¢ per-share charge, +0.099 (not certain)
without. The gain comes from trading less gross for nearly as much return, so it can be summarized as a
**break-even cost**: the round-trip cost per gross dollar above which the rule wins at matched risk,
c* = −(gross difference at matched risk) / (1 − average scale). Matched risk uses study 58's trailing 126-day
scaling, capped at $1.

- On the 200: reproduce study 58's flat-rule numbers, then report c* (95% interval) and compare it with the
  book's measured cost per gross dollar. Divisors 4 and 9 are shown as a sensitivity check, not to choose one.
- On the 303 (research only): the same rule with the 200's daily interval width (their own costs are not
  known), study 58's calendar proxy for the 303. Report c* with its interval. **Reading fixed now:** the 303 are
  smaller and cost more to trade than the 200, so if c* on the 303 lies below the 200's measured cost per gross
  dollar, the rule's gain is not peculiar to the 200's stocks. Otherwise it may be.

Either way, the rule stays a candidate for the forward paper test (next step 1), with its settings frozen as
above.

## Lead 3: why does the prior-year earnings calendar lower the Sharpe? (description)

Study 52's book skips stocks whose earnings were filed that night (SEC filing times, known only afterwards). The
prior-year proxy (last year's night + 364 days, ±1 session) gives nearly the same mean but more volatility (study
58: 1.785 vs 1.780 bps a day, 6.83 vs 5.95). On the 200, worked timing:

- the stock-nights held under the proxy but skipped under the filing times: how many, and how much of the proxy
  book's extra variance they carry;
- for each, how far the filing was from last year's nearest filing + 364 days. A shift of up to 14 days is
  counted as a rescheduled report (dates of large companies are announced weeks ahead); larger or no match as
  irregular. Report the variance each kind carries.

If the extra volatility comes from rescheduled reports, a real earnings calendar (as any desk has) would avoid it,
and the filing-time book is the closer guide; if from irregular filings, the proxy is.

## Changes

- December 13, after the runs, no change to any rule. Code checks passed: on the 200 the book reproduces study 52
  (fast 4.938, worked 4.744, worked after the effective spread 2.197) and Lead 2's 1/6 rule reproduces study 58
  (gross 2.485 bps a day, 115 stocks, average scale 0.652, net gain at matched risk +0.099); on the 303 the book
  reproduces study 56 (fast 5.777). The local half was checked to be cash and SPY neutral and $1 gross every day.
