# Talk decks (December 15, 2026)

Read this before touching any deck. The equity work stops at December 3, 2026 (the last entry before overnight exchange trading began on December 6). The master talk is `TDA_master.pptx`. The user may revisit the market in January.

## Files

| File | What it is |
|---|---|
| **`TDA_master.pptx`** | **The master talk**: 43 slides + 5 backup, built December 15 by `build_master.js` (numbers from study 61, night + day costs from study 62). Speaker notes carry the talk track and sources. |
| `build_master.js` | Its builder (pptxgenjs). Every number comes from `figures/master/data.json`. |
| `make_master_figures.py` → `figures/master/*.png`, `data.json` | Geometry pictures (stock map, links growing, H0 tree, persistence H0/H1, the coarse-data illustration, group lines) and every slide number, from study 61 plus the archived first test and study 19. |
| `make_story_figures.py`, `make_figures.py` | Builders from the December 4 talk, kept because the master deck still uses some of their outputs: `figures/data_story.json` (read by `make_master_figures.py`), `figures/aapl_regression.png` and `figures/ranking.png`. **Do not rerun `make_figures.py`**: its cache is gone. The December 4 deck builder (`build_deck.js`) is in `_archive/presentation_dec4/`. |

The user's earlier decks (`TDA_equity_talk_old.pptx`, `TDA_equity_talk_old2.pptx`) were deleted by the user on December 16; they remain in git history.

**Rebuild:**

```
/Users/derickshi/anaconda3/envs/tda/bin/python presentation/make_master_figures.py   # ~2 min
cd presentation && node build_master.js
```

Validate with the pptx skill's `scripts/office/validate.py`; it needs Python 3.10 or later, so run it with the tda env.

**Visual check** (no LibreOffice here):
1. Copy the deck into `~/Library/Containers/com.microsoft.Powerpoint/Data/Documents`.
2. Export a PDF through PowerPoint with AppleScript: open it, `save thePres … as save as PDF`, then close **only that presentation**. Never close the user's other open decks.
3. Render the pages with pymupdf and look at every slide.

**Hand edits (keep all of them):** the user edits `TDA_master.pptx` in PowerPoint: text, titles, comments, pictures and moved shapes. A rebuild overwrites the file, so before every rebuild:
1. Back up the saved file, and build a fresh copy to the scratchpad.
2. Compare the two: text with `slide_text.py`, then pictures and shape positions (`<p:pic>` and `<a:off>` per slide).
3. Fold every change into `build_master.js` word for word, and put the user's pictures in `figures/master/user/`.
4. If PowerPoint has the deck open, check it is saved first. Afterwards, ask the user to close their copy without saving and reopen it.

## Numbers

**Quote only [equity/results/s61_final_numbers/NUMBERS.md](../equity/results/s61_final_numbers/NUMBERS.md)**: entries February 2, 2017 – December 3, 2026. Night + day after costs come from study 62 (NUMBERS.md section 2), the interval examples from section 11. Traps:
- RESULTS.md's November 9 numbers are slightly different: 4.94 vs 4.92, 4.74 vs 4.73, 5.31 vs 5.29, 2.20 vs 2.18.
- Yearly % and "% a year" are compounded; the $48M / $44M / $79M profits are simple sums. NUMBERS.md's first cost table gives simple % (21% worked); the slides use compounded (22%).
- History slides say so on the slide: the first test (Sharpe 0.19) and random groups (study 19, first version, TDA 2.21 → 40% a year).

## How the master deck is built up (one direction, no going back)

| Slides | Section | What it does |
|---|---|---|
| 1–3 | Why | Title (the user's wording). 2: what a stock is; 200 price lines with Apple highlighted; "can we make sense of this noise across the whole market?" 3: prices drift from fair value for minutes to days (illustration); buy undervalued, sell overvalued; time-scale strip (nanoseconds / this talk / company financials). Both written from the user's own notes (December 15). No hedging here: it is first defined in slide 6's notes. |
| 4–6 | Explaining a move | Regression step 1: Apple = market + leftover. Groups after removing the market (β fitted on the year before, Astra's fix). Step 2: +0.3 market, +1.5 shared, +2.1 own. |
| 7–11 | First try | Daily residual reversal (*151 Trading Strategies*, SPY + 3 PCA factors): Sharpe 0.19, with the Sharpe ratio and the 10× set-up explained here. 8: how sure are we, the block bootstrap drawn as shapes (history strip → 60-day stretches glued into a re-run → 1,000 Sharpes); the first try's interval (−0.72 to 1.21) holds zero; single days would be too sure (−0.47 to 0.81). Why daily data is too coarse (an illustration). Timeline ("Prices get deviated"). Deciles on the final data. |
| 12–18 | Better peers | What explains a move (market 14%, 15 factors 47%, own 40%). Stocks as points, d = √(2(1−ρ)). Links growing with distance. The H0 tree + HDBSCAN on all 200. One cut chains (2.22 vs 4.15). Persistence diagram H0 (GOOG–GOOGL first). Random groups. |
| 19–31 | The night arm | Hedge bars. Four steps. The math in full, one step per slide, as native shapes: step 1 rank, step 2 regression r = Xb + e as matrix blocks with a 5-stock example, step 3 h = −we/Σ\|we\| and Xᵀh = 0. 24–25 (the user, December 15: "too handwavy"): the PCA half's columns (market out, standardize, Z ≈ U S Vᵀ, ℓ = s·V, drawn as matrices) with the real December 3 X and what the first four patterns are; then the same five stocks through both halves on December 3 (refiners agree, card networks differ). Step 4 blend and the night return (26). Enhancement ladder (27). Crowded last hour (28). 29: the two weights in full (m_near, m_vol formulas, December 3 values for MPC, JPM, NVDA). 30: full recipe diagram with an orange enhancements box and matching numbers where each enters. Results (fast 4.92 / 62%, worked 4.73 / 56%). December 3 numbers: `pca_example` in data.json, from `make_master_figures.py`. |
| 32–34 | The day arm | Same math, different clock (3.07). Night + day 5.29 / 121%, the arms correlate 0.10 (the user's comment); TDA + PCA vs PCA +0.59. 34: comparing two books on the same re-run days: +0.59 (0.28 to 0.92) against (−0.58 to 1.77) if each book got its own days. |
| 35–37 | Results | From here everything is night + day (the user, December 15). Every year positive (the peak). After costs (study 62): night + day 1.52 against the night alone 2.50; the day arm doesn't cover its spreads. What TDA adds: night + day rows first (+0.59; +0.25 after costs, not certain), hedge rows marked "night arm". |
| 38–40 | Rings | A ring needs 4 stocks; H1 diagram. A real ring born (MRNA–PFE) and filled (ADI–PFE), with a line on why the closing matters (the user's comment). Ring return effects failed on the 303. |
| 41–43 | Close | Known vs what this adds. January next steps. Takeaways. |
| B1–B5 | Backup | What did not work. Earnings calendars (realistic worked figure about 4.6–4.7). The 303 check. Data and assumptions. Per-stock peers. |

**Choices made without asking** (the user may revisit):
- Deciles (slide 10) are measured against the day's average stock. They show losers bouncing more than winners fall; about 1% of the late move comes back.
- Slide 9's label is the user's own "Prices get deviated".
- The BTC/Kalshi aside from the December 4 deck is in slide 42's notes.
- Slides 1 (photo, title moved up), 2, 6, 7, 14, 16, 18, 34, 36, 41 and B3 carry the user's own hand edits from December 15, kept word for word.
- December 16: the user changed "15 loadings" to "15 loading factors" on slides 24 and 25 and added a note paragraph on slide 32 (all kept word for word). At the user's request, slide 1 also says "TDA self-study research project under Professor Erin Chambers, Fall 2026", as do both PDF reports.
- Astra's review (`SLIDES_REPORT_AUDIT.md`, December 15) was applied where it checked out:
  - slide 7: the first try bought at the next open and sold that day's close;
  - slide 9: it traded after the overnight give-back;
  - the 9:30–3:50 average-price label (10); VLO/V as illustrative scores (22–23); reporters dropped before each half ranks (20, 30);
  - earnings dates disclosed at the headline (31, with last year's dates 4.15 worked; 4.6 is hypothetical);
  - "interval excludes zero" and "inconclusive" in place of "certain" and "tie";
  - "modeled costs" (36); NYSE Arca named (42); ring caveats (39–40).
  - The user's own lines on 6 and 16 were kept, against Astra's suggestion.
- Slide 26 says the 50/50 TDA/PCA split was not tuned: 30/70 scored 5.19 against 5.13 (study 31, an earlier book, to November 9), within noise (the user, December 15).
- Length: 43 main slides, a little past a 30–40 minute talk. First cuts if long: move 25 or 29 to backup; merge 17 and 18; drop 20 (slide 30 repeats it).

## The user's standing preferences

- **Intuitive above all**: build intuition before numbers. One straight build-up with no back-and-forth on the final topic. Basics only when needed: the Sharpe ratio sits on the first-test slide, and assumptions are sprinkled in.
- **Show the math in full** with clear native-shape diagrams: rank, regress the rank, bet against the leftover, blend.
- Few words on slides; the talk goes in speaker notes, with no fine print on slides.
- Put "% a year at 10×" next to every Sharpe. The headline is before costs; costs get one rough slide.
- Every TDA result sits next to its plain competitor.
- The trading book is the 200; the 303 are a research sample only.
- Do not modify `equity/REVIEW.md`. Commit only when asked.

## Still open

1. The report is in `report/` (December 15): an arXiv-style PDF built from `report/report.md`, written for professors and an advisor. See `report/README.md`.
2. The January forward test: freeze the rules before looking at any data after December 6. Check that the daily bars still mean the 9:30 auction and the 4:00 close. A new download needs the user's approval then.
