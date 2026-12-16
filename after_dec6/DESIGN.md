# Design, fixed before any result after December 4 was seen (written December 16, 2026)

**Question.** US exchanges began a night session on Sunday, December 6, 2026 (9 pm – 4 am). The opening and closing auctions did not change. Over the first seven nights and days:

- Does the late-day reversal book still behave?
- Where in the night does it now earn?
- Do moves in other windows, at night or during the day, also reverse?

**Status.** Exploratory: 7 nights and 7 days. Before costs. Nothing here changes the main project's numbers (`equity/results/s61_final_numbers/NUMBERS.md`, which end December 3).

## Windows

- **New nights:** entries on December 4, 7, 8, 9, 10, 11 and 14. Each exits at the next official open (December 7 – 15). The December 4 night spans the weekend and the first night session.
- **New days:** December 7 – 15, 7 sessions.
- **Left out:** the December 15 night, which ends at today's open (December 16). Today's daily bars are not final.
- **Baseline ("before"):** entries from January 2, 2024 to December 3, 2026. This is the recent regime; the project's settings were chosen on data before 2024.
  - The main book is also shown on its full history, 2017 – December 3.
  - Night quote midpoints exist on every 5th night only.
  - Night prices between 8 pm and 4 am exist only from September 2024, and only from Blue Ocean, the one venue open at night before December 6.

## Yardstick

Seven days are far too few to estimate anything. The question each row asks is whether the seven new days look like a normal seven-day stretch of the baseline. For each measure:

- **Typical range:** the 5th to 95th percentile of 7-day averages in the baseline.
  - Daily series: every run of 7 consecutive days.
  - Every-5th-night series: 7 nights drawn at random, 10,000 draws.
- **Percentile:** where the new 7-day average falls in that distribution.
- **How to read it:** about 40 rows are reported. By chance alone, about 4 of them (10%) will fall outside the 5–95 range. A change is claimed only far outside it, and even then only as something to watch.

## Part 1. The book as it is

- **Night book:** `late_day.recommended`, which is TDA + PCA, the nearest-peer and late-volume weights, and skipping tonight's earnings reporters.
  - Fast: fill at the 3:50 price.
  - Worked: fill at the 3:50–4:00 average.
  - Both sell at the official open.
  - Also its halves alone, TDA only and PCA only (fast).
- **Day arm:** study 61's `day_arm`, which includes study 59's fix.
- **Night fast + day:** combined as in study 61.
- **Check:** recomputed on the new data vintage, the baseline must match study 61 up to dividend re-adjustment.

## Part 2. Where the night earns (fast book)

Each stock's trade, from the 3:50 entry to the official open, is split at these checkpoints:

| Piece | From | To |
|---|---|---|
| a | 3:50 trade | official close |
| b | official close | 4:30 pm midpoint |
| c | 4:30 pm | 8 pm midpoint |
| d | 8 pm | 4 am midpoint (the night session); new nights also split at midnight |
| e | 4 am | 8 am midpoint |
| f | 8 am | pre-open midpoint |
| g | pre-open midpoint | official open |

- **Midpoint** means the national best bid and offer midpoint, used where the quoted spread is at most 200 bps. Otherwise the checkpoint keeps the previous price, as in study 36.
- **Pieces add up to the trade:** each piece is a raw price difference over the entry price. Piece g is the trade minus the others, so any dividend adjustment at the open falls in the auction piece.
- **Also reported:**
  - the same pieces at last-trade prices (30-minute bars; Blue Ocean bars in the baseline);
  - the position-weighted half-spread at each checkpoint;
  - night-session activity: the share of the 200 with any trade from 8 pm to 4 am, and night volume as a share of the regular session.

## Part 3. Other exits

- **The path:** the same fast holdings, followed from the 3:50 entry through every night checkpoint, the official open, then each half-hour bar close of the next day (10:00 … 3:30) and the next 3:50 price.
- **Prices:** midpoints at night, trades in the day.
- **Baseline:** the every-5th-night subset, so night and day points come from the same nights.
- **Exits read off the path:** the closing auction, 8 pm, 4 am, the official open (the book's own exit), 10:00, and the next 3:50.

## Part 4. Do other windows reverse?

- **The book in each case:**
  - signal: the log price change over a formation window F;
  - the same machinery: centred ranks, TDA + PCA blend, 1/variance weights, the nearest-peer weight on the TDA half;
  - equal moves share a rank, as in the day arm; stale night quotes often give exactly equal moves;
  - no late-volume weight, because it belongs to the 3:50 signal;
  - left out: stocks with an earnings release or corporate action inside F or H;
  - return measured over the holding window H that follows.
- **Which day's fit:** night windows use the fit of the day the night starts. Windows on the next day's session use that day's fit, as the day arm does.
- **Prices:**
  - night windows use midpoints;
  - day windows use trades;
  - a stock needs a price at F's start and end;
  - a missing price at H's end keeps the last one.

| # | Formation F | Holding H |
|---|---|---|
| 1 | open-to-3:50 move (the book's signal) | 3:50 → official open (reference: the book without the late-volume weight) |
| 2 | same | 3:50 → official close |
| 3 | after hours: close → 8 pm | 8 pm → 4 am (the night session) |
| 4 | after hours | 8 pm → official open |
| 5 | night session: 8 pm → 4 am | 4 am → official open |
| 6 | night session | official open → 10:00 |
| 7 | pre-market: 4 am → pre-open | official open → 10:00 |
| 8 | whole night: close → official open | official open → 10:00 |
| 9 | whole night | 10:00 → 3:50 |
| 10 | first half hour: open → 10:00 | 10:00 → 3:50 |
| 11 | one half-hour bar | the next half-hour bar (the 11 pairs from 10:00 to 3:30, averaged each day) |

## Part 5. Situations (fast book)

- **Late-volume effect:** study 48's measure, top minus bottom third of late concentration at the same move size, in bps per dollar.
- **Heavy against light night trading:** stocks whose shares traded from 8 pm to 4 am, as a share of their regular session to 3:50, are above against below that night's median.
  - Why this and not "any trade against none": with exchanges open, most of the 200 may trade a little every night, which would leave the "none" group nearly empty.
  - Measured per dollar of positions, after removing β × SPY's move, for the full trade and for the night-session piece.
  - The baseline uses Blue Ocean volume from September 2024.
