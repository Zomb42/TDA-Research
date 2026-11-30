# Earnings announcement times, SEC EDGAR

Retrieved November 29, 2026 by `market_data/download_equity_earnings.py` from the SEC's free public filing index (`data.sec.gov/submissions`, plus each company's older-filings pages). No key or account. Requests sent a generic research User-Agent.

`earnings_8k.csv` has one row per 8-K or 8-K/A filing whose items include 2.02, "Results of Operations and Financial Condition", which is how US companies furnish their earnings press release. There are 8,836 filings for the 200 stocks from 2016 on. The columns are the symbol, the SEC company number (CIK), the accession number, the filing and report dates, and the acceptance time in UTC and New York time. `session` is "before open" (before 9:30), "during" or "after close" (from 16:00).

Checks (equity study 23):

- **Coverage:** a median of 4 original 8-Ks a stock a year in every year.
- **Overnight moves:** on report nights the median SPY-removed overnight move is 2.2%, against 0.3% on other nights.
- **Known gaps:** ExxonMobil (none) and BlackRock (few) announce results without item 2.02. Companies listed after 2016 start at their listing.
- **Extra filings:** a few companies file extra item-2.02 forms, such as bank mid-quarter updates.

The acceptance time can trail the press release by minutes. It is the filing time, not the moment the news went out.
