---
title: "TDA Enhancements to an Equity Factor-neutral Long-short Mean Reversal Strategy"
author: '`Derick Shi\\[2pt] \normalsize University of Notre Dame\\[2pt] \normalsize TDA self-study research project under Professor Erin Chambers, Fall 2026`{=latex}'
date: "December 15, 2026"
abstract: |
  We examine whether topological data analysis (TDA) can identify better peers for hedging late-day price moves in US equities. The sample consists of 200 large US stocks from February 2017 to December 3, 2026. At 3:50 pm, stocks are ranked by the deviation of their price from their volume-weighted average price since the open; the strategy takes positions against the part of each rank that the hedge does not explain and exits at the next morning's opening auction. Peers are obtained from the zero-dimensional persistent homology (H0) of the network of stocks linked by the correlation of their market-adjusted returns, that is, from the single-linkage tree read by persistence through HDBSCAN. Assuming fills at the 3:50 price and before costs, these groups yield an overnight Sharpe ratio of 4.15, compared with 2.51 for sectors, 2.22 for a single cut of the same tree and 3.84 for average-linkage clustering; the difference from average linkage is inconclusive. Blended in equal parts with a 15-factor principal-component hedge, the strategy attains 4.92 (95% block-bootstrap interval 4.08 to 5.76), or 4.73 under a more realistic fill. A morning strategy built in the same way is nearly uncorrelated with the overnight one (correlation 0.10), and in the combined portfolio the TDA component adds +0.59 (0.28 to 0.92) over principal components alone. After modeled spreads and fees, the overnight strategy alone outperforms the combination, and whether the blend outperforms principal components after costs remains unresolved. Concentration of trading volume in the last hour predicts a larger reversal, a result that replicates on the remaining 303 S&P 500 stocks; the return effects of one-dimensional topological features (rings) do not. The backtest relies on a stock list and earnings dates known only in hindsight.

  \medskip\noindent\textbf{Keywords:} short-term reversal; statistical arbitrage; topological data analysis; persistent homology; HDBSCAN; block bootstrap.\quad \textbf{JEL:} G11, G12, G14, C14.
fontsize: 11pt
papersize: letter
geometry: margin=1in
numbersections: true
link-citations: true
colorlinks: true
linkcolor: linkblue
citecolor: linkblue
urlcolor: linkblue
bibliography: references.bib
---

# Introduction {#sec:intro}

A stock's price represents the market's valuation of the company, yet prices fluctuate far more than changes in the underlying business would justify. Over the three months to December 3, 2026, Apple's price moved by more than 1% on 27 of 60 trading days, although its business did not change at that pace. Some of these moves reflect news. Others arise from the trading process itself: a fund that must build a large position by the close pushes the price up, and part of that move reverses once the buying stops.

This paper concerns the second kind of move, at horizons of minutes to days: longer than the latency competition among high-frequency traders, and shorter than the months and years over which fundamentals determine prices. We use no accounting data. Instead, we study the market's own structure, namely how stocks co-move and how a move that is not shared with similar stocks behaves afterwards. If part of such a move is temporary price pressure, a trader can take the opposite side, buying stocks that were pushed down and selling short those that were pushed up. (*Short selling* means borrowing shares, selling them now and buying them back later.) Such trading is compensated for supplying liquidity, and in doing so it moves prices back towards fair value.

The difficulty lies in separating pressure from news. A stock's daily return combines three components: the move of the market as a whole; a component shared with similar companies, such as the oil price for refiners or interest rates for banks; and a component specific to the stock. Only the last can reflect pressure on a single stock. The shared components are removed by *hedging*, that is, by holding offsetting positions in similar stocks so that a day on which an entire group rises leaves the portfolio unaffected. The quality of the trade therefore depends on the quality of the peers. This paper asks whether topological data analysis (TDA), the study of the shape of data, identifies better peers than the standard alternatives: industry sectors, conventional clustering, and statistical factors from principal component analysis (PCA).

The setting is a late-day reversal strategy on 200 large US stocks. At 3:50 pm we measure each stock's move relative to its average traded price since the open, rank these moves, and take positions against them while remaining neutral to the market and to the peers; all positions are closed at the next morning's opening auction. That late-day moves in individual stocks partly reverse is documented [@baltussen2025], as is the fact that reversals are stronger relative to industry peers [@da2014]. Our contribution lies in the construction of the peers and in a careful comparison with simpler alternatives:

1. **Persistence-selected peer groups as the hedge.**
   - Each stock is treated as a point, and links are added as the admissible distance increases. The groups are the persistent branches of the resulting tree (the H0 persistence of the network).
   - These groups provide a substantially better hedge than sectors (+1.64 in Sharpe ratio, 95% interval 1.05 to 2.20) and than the same tree cut at a single height (+1.93, 1.16 to 2.75).
   - Blended with a 15-factor PCA hedge, the strategy has a Sharpe ratio of 4.92 (4.08 to 5.76) before costs over February 2017 – December 3, 2026, or 4.73 under a realistic fill. Both figures exclude earnings announcements using filing times known only ex post; with the previous year's dates instead, the realistic figure is 4.15.
2. **Where TDA adds over principal components.**
   - In the overnight strategy (the night arm) alone, TDA adds +0.36 (0.02 to 0.67) over PCA; the interval narrowly excludes zero.
   - A second arm, traded in the morning with the same construction, is nearly uncorrelated with the night arm. In the combined book (5.29) the TDA half adds +0.59 (0.28 to 0.92).
   - Relative to conventional correlation clustering and to peers fitted stock by stock, the differences are small and inconclusive: the use of return-based peers matters more than the topological machinery itself.
3. **Concentrated late-day volume predicts a larger reversal.** The effect is +1.30 bps per dollar (0.72 to 1.86) on the 200 stocks, and +1.86 (1.28 to 2.48) on the remaining 303 S&P 500 stocks over the same dates, in a single test whose design was fixed in advance.
4. **Costs and a negative result.**
   - After approximate spread costs, the night arm alone is the better strategy (Sharpe ratios of 2.18 to 2.50), and the morning arm is no longer profitable.
   - One-dimensional features, rings of stocks, are a genuine and stable part of the correlation structure, but their return effects did not replicate on new stocks.

Throughout, every TDA result is reported alongside a simpler competitor built from the same data, and every Sharpe ratio is accompanied by a 95% interval from a block bootstrap (Section \ref{sec:first}). Settings were chosen on data before 2024, and results are reported separately for the periods before 2024 and from 2024 onward.

The paper follows the order in which the work was carried out: the decomposition of a move (Section \ref{sec:explain}), a daily version that failed and the inference procedure (Section \ref{sec:first}), the late-day reversal (Section \ref{sec:late}), peers from topology (Section \ref{sec:topology}), the book and its results (Sections \ref{sec:book}–\ref{sec:results}), the late-volume effect, the morning arm and costs (Sections \ref{sec:volume}–\ref{sec:costs}), rings (Section \ref{sec:rings}), and what TDA adds (Section \ref{sec:discussion}).

# Related work {#sec:related}

**Short-term reversal.** Weekly and monthly losers outperform winners in the following period [@lehmann1990; @jegadeesh1990], and part of this profit arises from cross-stock reactions rather than from overreaction [@lo1990]. @da2014 show that the reversal strengthens once industry moves are removed, and strengthens further for the part of a move not explained by news. At the end of the trading day, @baltussen2025 document that individual stocks' moves in the last 30 minutes reverse and attribute this to price pressure at the close, while @bogousslavsky2023 find that closing-auction price deviations reverse fully overnight. Our strategy trades this pattern and asks how best to hedge it.

**Statistical arbitrage with factor hedges.** @avellaneda2010 trade the residuals of US stocks against sector funds or principal components. @kakushadze2018 collect the cross-sectional residual-reversal construction we use in Sections \ref{sec:first} and \ref{sec:book}: a weighted regression of the signal on exposures, with positions proportional to minus the weighted residual.

**Correlation-based peers and topology.** @mantegna1999 introduced the distance $d=\sqrt{2(1-\rho)}$ and the minimum spanning tree as an economic taxonomy of stocks, and @gower1969 showed that the minimum spanning tree carries exactly the information of single-linkage clustering. Persistent homology [@edelsbrunner2002; @zomorodian2005; @carlsson2009] tracks the features of a filtration of spaces, here the network of stocks as the admissible distance grows, and HDBSCAN [@campello2013; @mcinnes2017] selects clusters from a hierarchy by their persistence. In finance, TDA has mainly been used to describe market stress and regime changes [@gidea2018; @gidea2017]. We apply it to a narrower and more testable task, the construction of a trading strategy's hedge, and compare it with conventional clustering on the same inputs.

**Testing Sharpe ratios.** Daily returns are serially dependent, so we resample blocks of days [@kunsch1989], wrapped around the end of the sample [@politis1992]. Two strategies are compared on the same resampled days, in the spirit of @ledoit2008.

# Data and conventions {#sec:data}

**Stocks.** The trading universe is a fixed list of 200 stocks: the 200 largest holdings by market value of an S&P 500 index fund on October 28, 2026. SPY, an exchange-traded fund tracking the S&P 500, represents the market. The remaining 303 S&P 500 stocks, downloaded later, serve only as a research sample on which claims are tested once, with the design fixed in advance; they are never part of the book, and they cover the same dates rather than a later period. Sectors follow the index provider's current classification.

**Prices.** Consolidated-tape data come from Alpaca's free market-data service. They comprise daily bars from January 2016, both raw and adjusted for splits and dividends; intraday bars, at 30-minute frequency from the open to 3:30 pm and at 10-minute frequency thereafter, which give the last traded price at 3:40 and 3:50 pm and the volume-weighted average price from the open up to each time (on half days, times count back from the early close); and the official opening-auction price of each stock's listing exchange. The opening auction is the single price at which the exchange matches the orders collected before 9:30 am. Nights with a split, spin-off or special dividend are never held.

**Earnings.** Earnings dates are the SEC EDGAR filing times of 8-K reports with item 2.02 (results of operations). A stock whose results are released while the book would hold it is excluded that night (Section \ref{sec:book}). The headline results use these filing times, which are known only ex post (Appendix \ref{app:earnings}).

**Spreads.** The cost estimates (Section \ref{sec:costs}) use the national best bid and offer, and trades, in the seconds before 10:00, 10:15, 10:30, 3:45 and 3:50 pm on every fifth trading day. The *spread* is the difference between the best ask and the best bid; a trade that crosses it pays half of it relative to the midpoint.

**Window.** Positions are entered from February 2, 2017 to December 3, 2026, a total of 2,473 trading days, the last closed at the December 4 open. On December 6, 2026, NYSE Arca opened an exchange overnight session from 9 pm to 4 am. Overnight trading previously took place on an alternative trading system (Blue Ocean), but an exchange session may attract substantially more volume and alter the overnight window in which this strategy operates, so the sample ends before the change. Settings were chosen on data before November 10, 2026. The 17 subsequent sessions, from November 10 to December 3, were not used to choose any setting, although earlier studies had examined them; they are also reported separately. "Before 2024" denotes the period on which settings were chosen, and "2024 on" the check period.

**Conventions.** Positions on each day are scaled to one dollar of gross exposure, $\sum_i |h_i| = 1$. Returns are per dollar of positions, before trading costs unless stated otherwise, and quoted in basis points (bps, 0.01%). The *Sharpe ratio* is the annualized mean return divided by its annualized volatility, $\sqrt{252}\,\bar R/\hat\sigma_R$ for daily returns $R_t$. It is invariant to leverage and therefore measures the quality of a strategy independently of its size; the S&P 500 had a Sharpe ratio of 0.84 over the window. To express results in money, we assume an institutional trading firm with \$10M of capital supporting \$100M of positions (10$\times$ gross leverage). This level of leverage is feasible because the book is dollar- and $\beta$-neutral (Section \ref{sec:book}). Investors can already borrow to buy stocks, but a one-directional leveraged position must be financed: the borrowed cash carries interest, and the capital committed has an opportunity cost. Here, each day the book holds about \$50M long and \$50M short, so the proceeds of the short sales finance the long positions, no cash is spent on net, and the firm's \$10M serves only as margin collateral, which itself continues to earn interest. Since a move of the whole market has almost no effect on the book's value, brokers apply lower margin requirements to such hedged portfolios under the portfolio-margin or prime-brokerage terms available to institutions; a retail margin account would allow far less leverage for positions held overnight. Neutrality does not remove risk: the book still bears the risk of its stock-specific positions, which is what its reported volatility and drawdowns measure. Stock-borrow fees and any difference between the interest paid and received on the two sides are not modeled; for these large, liquid stocks both are small. "% a year" compounds daily returns at that leverage, and dollar profits are simple sums. No orders were placed: every fill is an assumption, and Section \ref{sec:costs} should be read as an approximate sensitivity analysis. Numbered studies (for example, study 36) refer to the analysis scripts listed in Appendix \ref{app:repro}.

# Decomposing a move {#sec:explain}

To separate temporary pressure from fair repricing, we first decompose each move. Let $r_{i,t}$ be stock $i$'s daily log return on day $t$, and $m_t$ SPY's. On the 252 trading days (one year) before each day, every stock is fitted to the market:
\begin{equation}\label{eq:market}
r_{i,s} = a_i + \beta_i\, m_s + u_{i,s}, \qquad s = t-252,\dots,t-1 .
\end{equation}
The slope $\beta_i$ measures the stock's sensitivity to the market. For Apple on July 15, 2026, $\beta = 0.84$. Apple rose 3.94% that day while SPY rose 0.40%, so the market accounts for $0.84\times 0.40 \approx 0.33$ points, and 3.6 points remain. We work with returns rather than prices so that all stocks are on a common scale.

The residuals $u_{i,s}$ are not pure noise. Figure \ref{fig:groups} cumulates them over the past year for three groups of similar companies, with $\beta$ estimated on the year *before* the one shown (estimating it on the same year would force every line to end near zero). Oil refiners move almost in unison (mean residual correlation 0.90), as do large banks (0.72) and chip-equipment makers (0.86), whereas one stock taken from each group shows no relation ($-0.03$). Part of the residual is therefore shared with similar companies, through the oil price for refiners or interest rates for banks.

![Residual returns after the market component is removed, summed over the 252 trading days to December 3, 2026, for three groups of three similar companies and for one company from each group. $\beta$ is fitted on the preceding year.](figures/fig_groups.pdf){#fig:groups}

We describe the shared component in two ways, both based on the standardized residuals and their correlations, which all later sections use:
\begin{equation}\label{eq:geometry}
z_{i,s} = \frac{u_{i,s}-\bar u_i}{s_i}, \qquad \rho_{ij} = \frac{1}{251}\sum_{s} z_{i,s} z_{j,s}, \qquad d_{ij} = \sqrt{2(1-\rho_{ij})},
\end{equation}
where $s_i$ is the standard deviation of stock $i$'s residual. The distance $d_{ij}$ is the Euclidean distance between the two standardized return paths divided by $\sqrt{251}$ [@mantegna1999]. It is 0 for perfectly correlated stocks, $\sqrt2\approx1.41$ for unrelated ones and 2 for opposite ones.

**Statistical factors (PCA).** Write the standardized residuals as a $252\times N$ matrix $Z$ with singular value decomposition $Z = U S V^\top$. The $k$-th principal direction is the $k$-th column of $V$. In return units, stock $i$'s *loading* on factor $k$ is
\begin{equation}\label{eq:loadings}
\ell_{ik} = s_i V_{ik}.
\end{equation}
It measures how much stock $i$ moves when the $k$-th common pattern moves. On December 3, 2026, across the 200 stocks, the market explains 14% of a typical stock's daily variance, 15 factors explain a further 47%, and 40% is idiosyncratic.

The first three factors explain 30% of the standardized residuals, and fifteen explain 54%. The factors are statistical and unlabelled, but on December 3 they admit a clear economic interpretation. The first (17% of the variance) contrasts memory and storage makers (MU, STX) with software and services (ADBE, ACN). The third (5%) is oil and gas, with the three refiners MPC, VLO and PSX as its three largest loadings. The fourth (4%) contrasts banks and brokers with consumer staples and pharmaceutical companies. PCA captures much of the shared component, but far from all of it, which leaves room for a different notion of similarity.

**Peer groups.** The second description is a partition of the stocks into groups of close peers, built from the distances \eqref{eq:geometry}. Section \ref{sec:topology} builds the groups with topology.

A move thus decomposes into market, shared and idiosyncratic components. For Apple on July 15, 2026, $3.94 = 0.33 + 1.48 + 2.12$ points, where the shared component is the part explained, through 15 factors, by the same day's moves of other stocks. This decomposition organizes the rest of the paper. The market and shared components affect many stocks at once and are hedged; the idiosyncratic component is the position taken, on the premise that whatever part of it was caused by pressure should revert.

# A first attempt and statistical inference {#sec:first}

## A daily residual reversal

The first attempt (October 2026) followed the textbook construction [@kakushadze2018; @avellaneda2010]:
1. Every day, take each stock's return from close to close.
2. Regress it across stocks on SPY's $\beta$ and three PCA loadings, fitted on the previous 120 days.
3. At the next morning's open, buy the stocks whose idiosyncratic component fell most and sell those whose idiosyncratic component rose most.
4. Sell everything at that day's close.

The positions come from the same regression machinery as the final book (Section \ref{sec:book}). Over February 3, 2017 – October 27, 2026 it earned 0.30 bps a day per dollar, a Sharpe ratio of 0.19, or 7.5% a year at 10$\times$ without reinvestment (Figure \ref{fig:inference}a). With reinvestment, volatility drag at that leverage would have eliminated the gain entirely (about $-0.4$% a year). The question is whether this result can be distinguished from zero.

![Statistical inference for the first attempt. (a) Its cumulative gain at 10$\times$ leverage, not reinvested. (b) Its Sharpe ratio in 1,000 bootstrap resamples built from 60-day blocks; teal bars are the middle 95%, and the grey line shows the narrower range obtained by resampling single days.](figures/fig_inference.pdf){#fig:inference}

## The block bootstrap

Since only one history is available, we generate alternative histories by resampling it.

\begin{definition}[Circular block bootstrap]\label{def:boot}
Let $x_1,\dots,x_T$ be daily returns and $\ell$ a block length. One resample draws $K=\lceil T/\ell\rceil$ starting days $U_1,\dots,U_K$ uniformly from $\{1,\dots,T\}$ and glues together the stretches
\[
x_{U_k},\; x_{U_k+1},\;\dots,\; x_{U_k+\ell-1}\qquad(\text{indices modulo } T),
\]
keeping the first $T$ values. The statistic (here the Sharpe ratio) is computed on each of $B$ resamples. The 95\% interval runs from the 2.5th to the 97.5th percentile of the $B$ values.
\end{definition}

Wrapping around the end gives every day the same chance to appear [@politis1992]. We use $\ell=60$ trading days (about three months). Single Sharpe ratios use $B=1{,}000$; gaps between two books and averages use $B=2{,}000$, with seed 0 throughout.

**Why blocks.** Volatility clusters in time: March 2020 was not one bad day but a bad month. Resampling single days would scatter a volatile week across the resampled history, making the resamples too similar to one another and the interval too narrow. For the first attempt, 60-day blocks give an interval of $-0.72$ to 1.21, and single days give $-0.47$ to 0.81. Both contain zero, so the first attempt cannot be distinguished from luck (Figure \ref{fig:inference}b). Blocks of 20 and 120 days give similar results.

**Comparing two strategies.** To test whether book $A$ outperforms book $B$, each resample uses the *same* blocks, in the same order, for both books and records the difference $\mathrm{SR}(A)-\mathrm{SR}(B)$. Books built on the same stocks experience the same market conditions, so a volatile stretch lowers both Sharpe ratios together and barely moves the difference; Section \ref{sec:dayarm} shows how much this matters (Figure \ref{fig:paired}). We say that a difference's **interval excludes zero** when it does, and call the difference **inconclusive** otherwise. When several tests are made together, the interval is widened to hold the overall error rate at 5% (Bonferroni), and this is stated.

The intervals do not account for the selection of the best among several versions, for the repeated examination of the years before November 10, 2026 during development, or for trading costs; Section \ref{sec:discussion} returns to these points.

# The late-day reversal {#sec:late}

The first attempt measured a full day's move and traded only at the next morning's open, by which time much of the reversal may already have occurred. Figure \ref{fig:late}a illustrates the mechanism for a single stock. In the last hour, a large buyer, for example a fund that must hold the stock by the close, pushes the price up. Since nothing about the company has changed, part of the move reverses by the next morning. Obvious mispricings are corrected within seconds by high-frequency traders; what persists is pressure from large orders, which dissipates over hours. A close-to-close strategy observes this pressure only within a full day's return, mixed with other information, and the reversal occurs overnight, before the first attempt's entry at the next open. We therefore enter at 3:50 pm and exit at the next morning's opening auction.

![(a) An illustration, not data, of a late push that partly reverses by the next open. (b) The next-open move of each decile of the late move, both measured with the market's part removed and against the day's average stock, entries from February 2017 to December 3, 2026.](figures/fig_late.pdf){#fig:late}

We therefore focus on the end of the trading day. Let $P_{i,t}$ be stock $i$'s price at 3:50 pm on day $t$ and $\mathrm{VWAP}_{i,t}$ its average traded price (weighted by volume) from 9:30 to 3:50. The *late move* is
\begin{equation}\label{eq:signal}
x_{i,t} = \ln\!\left(\frac{P_{i,t}}{\mathrm{VWAP}_{i,t}}\right).
\end{equation}
Measuring relative to the day's average price rather than the opening price makes the signal less sensitive to a single print at the open, and captures where the stock ended relative to where most of the day's trading took place. The book trades at 3:50 and closes all positions at the next official open.

Figure \ref{fig:late}b sorts each day's stocks into deciles of the late move, with both the move and the subsequent return measured net of the market and relative to the day's average stock. The decile that fell most (−0.93% on average) rose 1.78 bps by the next open, while the decile that rose most (+0.92%) fell 0.37 bps. About 1.2% of the late move reverses overnight, more for losers than for winners. The effect is small per stock: net of the market, the bottom decile lagged the average stock by 93 bps at 3:50 and recovered only 1.8 bps by the open. Isolating an effect of this size requires hedging away everything else, which the following sections construct. @baltussen2025 document the same pattern across US stocks and attribute it to price pressure at the close. The remainder of the paper concerns measuring the late move against the right peers.

# Peers from topology {#sec:topology}

## Stocks as points in a filtration

Each stock is represented as a point, and the distances $d_{ij}$ of \eqref{eq:geometry} measure how far apart they are. With the market removed, the points lie in 252 dimensions, one per day. To decide which stocks are close, we link two stocks whenever $d_{ij}\le\varepsilon$ and let $\varepsilon$ increase.

\begin{definition}[Vietoris--Rips filtration]
For $\varepsilon\ge0$, the Vietoris--Rips complex $\mathrm{VR}_\varepsilon$ has the stocks as vertices and every set $\sigma$ of stocks with $d_{ij}\le\varepsilon$ for all $i,j\in\sigma$ as a simplex: links (pairs), filled triangles (triples), and so on. As $\varepsilon$ grows, $\mathrm{VR}_\varepsilon\subseteq\mathrm{VR}_{\varepsilon'}$ for $\varepsilon\le\varepsilon'$. This nested family is a \emph{filtration}.
\end{definition}

Figure \ref{fig:filtration} draws the links on a two-dimensional map of the stocks on December 3, 2026 (multidimensional scaling of the distances). At $d<0.80$ (correlation above 0.68), only tight pairs and small clusters are linked: 31 clusters, the largest with 7 stocks, with 112 stocks still isolated. At $d<0.95$ the clusters grow and the largest has 21 stocks, and at $d<1.10$ most stocks have merged into a single cluster of 165. No single threshold is appropriate: a small one leaves most stocks without peers, and a large one merges everything.

![The filtration on December 3, 2026. Each panel links every pair of stocks closer than the threshold, drawn on a two-dimensional map of the 200 stocks. Teal points belong to a cluster of two or more.](figures/fig_filtration.pdf){#fig:filtration}

Persistent homology records how the shape of $\mathrm{VR}_\varepsilon$ changes as $\varepsilon$ grows [@edelsbrunner2002; @zomorodian2005; @carlsson2009]. In dimension zero (H0) the features are connected components. Each stock is born as its own component at $\varepsilon=0$, and a component *dies* when it merges into another; every merge is recorded with the distance at which it occurs.

\begin{proposition}[H0 is single linkage]\label{prop:h0}
The finite death values of H0 in the Vietoris--Rips filtration are exactly the merge heights of single-linkage clustering, and exactly the edge lengths of a minimum spanning tree of the complete graph with weights $d_{ij}$.
\end{proposition}

\begin{proof}
Connectivity of $\mathrm{VR}_\varepsilon$ depends only on its links, because triangles and higher simplices do not change which vertices are connected. Add links in increasing order of length, as Kruskal's algorithm does. A link either joins two different components, which is one H0 death at its length and one edge of the minimum spanning tree, or it lies inside a component and changes nothing in H0. Single linkage merges the two clusters whose closest pair is closest, which is the same link (Gower and Ross, 1969).
\end{proof}

The H0 description is therefore the familiar single-linkage tree (Figure \ref{fig:tree}). Its *persistence diagram* (Figure \ref{fig:persistence}a) plots each merge as a point, born at 0 and dying at its merge height. On the actual stocks, 130 of the 199 merges occur below distance 1, that is, at a correlation above one half. To verify that this reflects structure rather than chance, we shuffle each stock's residual history in time, which preserves each stock's distribution of returns but destroys co-movement; no merge then occurs before distance 1.21 (Figure \ref{fig:persistence}b). The first merge in the actual data is GOOG and GOOGL at 0.10, Alphabet's two share classes, which serves as a sanity check. Over the whole sample, 94% of the tree's merges occur at a shorter distance than 99% of the merges in shuffled data (study 1).

![Persistence diagrams on December 3, 2026, for real stocks and for the same stocks with each history shuffled in time. (a, b) H0: each point is one merge. (c, d) H1: each point is a ring, born when a loop closes and dying when it fills in (Section \ref{sec:rings}).](figures/fig_persistence.pdf){#fig:persistence}

## Persistent groups: HDBSCAN on the H0 tree

To convert the tree into groups without choosing a height, we use the persistence of its branches. HDBSCAN [@campello2013; @mcinnes2017] operates on a hierarchy of clusters indexed by the density level $\lambda=1/d$. With its smoothing parameter set to a single point (`min_samples` $=1$), the mutual-reachability distance it uses equals $d_{ij}$ itself, so its hierarchy is exactly the single-linkage tree of Proposition \ref{prop:h0}. With minimum cluster size $m=2$, a split of a branch counts only if both sides retain at least two stocks; otherwise the departing stocks are said to *fall out* of the branch.

The stability of a branch $C$ is
\begin{equation}\label{eq:stability}
S(C) = \sum_{p\in C}\bigl(\lambda_p - \lambda_{\text{birth}}(C)\bigr),
\end{equation}
where $\lambda_{\text{birth}}(C)$ is the level at which $C$ appears and $\lambda_p$ the level at which stock $p$ leaves it, by falling out or by $C$ splitting.

Intuitively, HDBSCAN scores each branch by how many stocks remain together, and for how long, as the distance threshold varies; the refiners of Figure \ref{fig:groups}, which join early and remain together, score highly. HDBSCAN selects the set of non-overlapping branches with the largest total stability. It proceeds from the leaves upward and retains a branch if its stability exceeds the combined stability of the best selection among its children. Each group is thus selected at its own height, and the number of groups is determined by the data rather than chosen in advance. Stocks in no selected branch receive no group, since they have no close peer.

![The H0 (single-linkage) tree of the 200 stocks on December 3, 2026. Coloured links lie inside one HDBSCAN group; the five named groups are labelled, other groups are teal, and grey links join stocks that are in no common group.](figures/fig_tree.pdf){#fig:tree}

We use the `scikit-learn` implementation [@pedregosa2011] on the distance matrix of \eqref{eq:geometry}, rebuilt every day from the previous 252 days. On December 3, 2026 it finds 53 groups, the largest with 11 stocks, and leaves 23% of stocks without a group. On a typical day there are 43 groups, the median has 2 stocks, the largest 13, 69% of stocks are grouped, and 90% of groups lie inside one sector (study 56). Familiar groups emerge without any industry information: oil refiners, large banks, chip-equipment makers, card networks and utilities.

**Why persistence matters.** Single linkage merges two clusters as soon as any single pair between them is close. Cut at one height, it is prone to chaining: A is close to B, B to C, and so on, until A shares a group with F although the two barely co-move. On a typical day, a single cut of the same tree produces a 45-stock group (study 30), whereas persistence keeps the largest group at about 13. The consequence for the hedge is large (Section \ref{sec:results}): the same strategy hedged against single-cut groups has a Sharpe ratio of 2.22, against 4.15 with persistence-selected groups, a gain of +1.93 (1.16 to 2.75).

**Membership versus size.** Small groups provide a tighter hedge than sectors regardless of their membership. To separate the two effects, we kept TDA's group sizes each day and filled them with randomly drawn stocks from the same sector, 300 times (study 19, on the first version of the book). Random small groups outperform whole sectors (median 1.63 against 1.43), but the best of the 300 draws reached 1.96, against 2.21 for the TDA groups (Figure \ref{fig:random}). Random groups that ignore sectors provide no hedge at all: 0.74, against 0.79 for the market alone. About a quarter of TDA's gain over sectors therefore comes from small group size, and the remainder from selecting stocks that actually co-move.

![Random groupings of the same sizes as TDA's, members drawn at random within each sector, 300 times (study 19, the first version of the book, 2017–2026). Lines: sectors and TDA groups.](figures/fig_random_groups.pdf){#fig:random width=60%}

**Out-of-sample peer quality.** The groups are estimated on the past year. Over the following 20 days, a stock's correlation with its TDA peers exceeds its correlation with peers defined by industry codes by about 0.05–0.06, and with its sector by 0.13 (study 57). Relative to average-linkage clustering cut to group the same share of stocks, TDA's peers track slightly better: +0.008 before 2024 and +0.019 from 2024 on. Peers fitted separately for each stock track better than any grouping, with about 20% lower squared tracking error (studies 58–59); we return to them in Section \ref{sec:discussion}.

# The night book {#sec:book}

Each trading day at 3:50 pm the strategy proceeds in four steps: it ranks the late moves, regresses the ranks on the exposures to be neutralized, takes positions against the residual, and blends two hedges. Algorithm \ref{alg:night} summarizes the procedure; this section describes and motivates each step.

## Step 1: rank the late moves

Stocks reporting earnings that night are removed first. Each half of the book then ranks its own stocks: the TDA half only the stocks with a group, the PCA half every eligible stock. Among the $n$ stocks of a half, the late moves $x_{i,t}$ of \eqref{eq:signal} are replaced by centred ranks,
\begin{equation}\label{eq:rank}
q_i = \frac{\operatorname{rank}(x_i) - \tfrac12}{n} - \frac12 \in \left(-\tfrac12, \tfrac12\right),
\end{equation}
with rank 1 for the most negative move. Ranks preserve the ordering of the moves while bounding the influence of any single stock: a stock that jumps on news cannot dominate the book, and the scale of the signal does not vary with market volatility.

## Step 2: regress the ranks on the hedge

Let $X$ be an $n\times p$ matrix whose columns are the exposures the book must neutralize, and $W=\operatorname{diag}(w_1,\dots,w_n)$ positive weights. Weighted least squares projects the ranks onto these columns,
\begin{equation}\label{eq:wls}
\hat b = \argmin_{b\in\R^p} \sum_{i=1}^n w_i \bigl(q_i - x_i^\top b\bigr)^2 = (X^\top W X)^{-1} X^\top W q,
\qquad e = q - X\hat b ,
\end{equation}
where $x_i^\top$ is row $i$ of $X$. The residual $e_i$ is the part of stock $i$'s ranked late move not explained by its peers or factors, its idiosyncratic *surprise*. The two halves of the book use different choices of $X$.

**The TDA half.** Only stocks in a TDA group of at least two members (after exclusions) are included. With groups $g_1,\dots,g_G$ and indicator columns $\one_{g}$ ($1$ if the stock is in group $g$, else 0),
\begin{equation}\label{eq:xtda}
X^{\mathrm{TDA}} = \bigl[\,\one_{g_1},\ \dots,\ \one_{g_G},\ \beta\,\bigr].
\end{equation}
Regressing on group indicators subtracts each group's weighted average, so $e_i$ is stock $i$'s late move relative to its own peers, with the market component absorbed by the $\beta$ column.

*An example* (illustrative scores, equal weights, $\beta$ omitted). Three refiners score $+0.40$ (MPC), $+0.10$ (VLO) and $-0.20$ (PSX), and two card networks $-0.30$ (MA) and $+0.10$ (V). The refiners average $+0.10$ and the card networks $-0.10$. Valero and Visa both score $+0.10$. Valero matches the refiner average, so its residual is zero. Visa's group averages $-0.10$, leaving $+0.20$. The book therefore takes no position in Valero and sells Visa short: the same move carries different information relative to different peers. (Five exact ranks from \eqref{eq:rank} would be $-0.4$, $-0.2$, $0$, $0.2$ and $0.4$.)

**The PCA half.** Every eligible stock takes part, with
\begin{equation}\label{eq:xpca}
X^{\mathrm{PCA}} = \bigl[\,\one,\ \beta,\ \ell_{\cdot 1},\ \dots,\ \ell_{\cdot K}\,\bigr], \qquad K = \min(15, \lfloor n/3\rfloor),
\end{equation}
with the loadings of \eqref{eq:loadings}. Both $\beta$ and the loadings are estimated before the open from the same year of returns and re-estimated daily; at 3:50, the ranks $q$ of Step 1, not returns, are regressed on them.

**Weights.** $w_i = m_i/\hat\sigma_i^2$, where $\hat\sigma_i$ is the standard deviation of stock $i$'s daily return over the previous 252 days, and $m_i$ is a product of multipliers described below ($m_i=1$ in the base book). Each multiplier lies between 0.5 and 1.5, so their product in the TDA half lies between 0.25 and 2.25. A volatile stock's late move is a noisier measure of pressure and therefore receives less weight. This is the standard weighting for regressions with heteroskedastic errors, and it also prevents volatile stocks from dominating the book's risk.

## Step 3: positions against the residual

The positions are minus the weighted surprise, scaled to one dollar:
\begin{equation}\label{eq:holdings}
h = -\frac{W e}{\lVert W e\rVert_1}, \qquad\text{i.e.}\qquad h_i = -\frac{w_i e_i}{\sum_j |w_j e_j|}.
\end{equation}
Positions are proportional to minus the weighted surprise: the largest short positions are in stocks whose late move rose most relative to their peers, scaled up for low-volatility stocks and for high multipliers, and the largest long positions are in those that fell most.

\begin{proposition}[Neutrality]\label{prop:neutral}
The positions \eqref{eq:holdings} have zero exposure to every column of $X$: $X^\top h = 0$.
\end{proposition}

\begin{proof}
The normal equations of \eqref{eq:wls} are $X^\top W (q - X\hat b) = X^\top W e = 0$. Hence $X^\top h = -X^\top W e/\lVert We\rVert_1 = 0$.
\end{proof}

For the TDA half, Proposition \ref{prop:neutral} says that $\one_g^\top h = 0$ for every group: within each group, long and short positions offset. Every included stock is in exactly one group, so $\sum_g \one_g = \one$ and the half is also dollar-neutral ($\one^\top h=0$) and $\beta$-neutral ($\beta^\top h = 0$). For the PCA half, the same holds for the constant, $\beta$ and every loading. A day on which all refiners rise, or on which the market or one of the 15 factors moves, has no effect on the half hedged against it. (The code divides each column by its root-mean-square before solving, which changes neither the span of $X$ nor $e$, and stops if $\lVert X^\top h\rVert_\infty > 10^{-9}$.)

## The two halves on one day {#sec:oneday}

Table \ref{tab:dec3} applies both halves to the five stocks of the example on December 3, 2026, exactly as the book does, using the actual ranks and weights. In the PCA half, the refiners' loadings on the oil-and-gas factor are about $+1.6$ (the stock's % move on a day the factor moves one standard deviation), while the card networks' are near zero. The card networks instead share a loading of about $-0.85$ on the first factor.

```{=latex}
\begin{table}[htbp]
\centering\small
\caption{December 3, 2026: the rank $q_i$, the part the regression explains $x_i^\top\hat b$, the residual $e_i$ and the position $h_i$ (\% of each half's dollar; a typical stock holds about 0.5\%), in each half. The PCA half's $X$ has 17 columns, the TDA half's 53 groups and $\beta$. Rounded.}\label{tab:dec3}
\begin{tabular}{@{}l rrrr rrrr@{}}
\toprule
 & \multicolumn{4}{c}{PCA half (200 stocks)} & \multicolumn{4}{c}{TDA half (154 stocks)} \\
\cmidrule(lr){2-5}\cmidrule(l){6-9}
 & $q_i$ & $x_i^\top\hat b$ & $e_i$ & $h_i$ & $q_i$ & $x_i^\top\hat b$ & $e_i$ & $h_i$ \\
\midrule
MPC (refiner) & $-0.25$ & $-0.28$ & $+0.03$ & $-0.07\%$ & $-0.26$ & $-0.25$ & $-0.01$ & $+0.09\%$ \\
VLO (refiner) & $-0.08$ & $-0.28$ & $+0.20$ & $-0.44\%$ & $-0.09$ & $-0.25$ & $+0.16$ & $-1.09\%$ \\
PSX (refiner) & $-0.37$ & $-0.20$ & $-0.16$ & $+0.48\%$ & $-0.37$ & $-0.25$ & $-0.12$ & $+1.00\%$ \\
MA (cards) & $+0.34$ & $+0.19$ & $+0.15$ & $-0.79\%$ & $+0.35$ & $+0.33$ & $+0.02$ & $-0.35\%$ \\
V (cards) & $+0.30$ & $+0.21$ & $+0.09$ & $-0.47\%$ & $+0.31$ & $+0.33$ & $-0.02$ & $+0.35\%$ \\
\bottomrule
\end{tabular}
\end{table}
```

For the refiners the two halves agree. All three were pushed down late, largely as the oil factor or their group predicts; VLO fell less than predicted, so both halves sell it short, and PSX fell more, so both buy it. For the card networks the halves differ. MA and V rose together, which the TDA half attributes to their group's move, leaving a small offsetting pair, whereas the PCA half's broad factors explain only $+0.19$ and $+0.21$ of the rise, so it sells both. A broad factor cannot recognize that two stocks are each other's closest peer, and a group cannot capture a pattern that cuts across groups. These complementary errors are what the blend averages. The PCA half's largest exposure to any of its 17 columns that day was $6\times10^{-16}$.

## Step 4: blend and trade

The two halves are averaged and rescaled to one dollar,
\begin{equation}\label{eq:blend}
h_t = \frac{\tfrac12 h^{\mathrm{TDA}}_t + \tfrac12 h^{\mathrm{PCA}}_t}{\bigl\lVert \tfrac12 h^{\mathrm{TDA}}_t + \tfrac12 h^{\mathrm{PCA}}_t\bigr\rVert_1},
\end{equation}
with $h^{\mathrm{TDA}}_{i,t}=0$ for stocks outside the groups. Both halves are dollar- and $\beta$-neutral, and so is the blend. It is not exactly neutral to every group or factor, but as the average of two hedges whose errors differ (Section \ref{sec:oneday}), it is less volatile than either.

The book trades at 3:50 and closes all positions in the next official opening auction. With $O_{i,t+1}$ the opening-auction price (adjusted for any dividend), the night's return is
\begin{equation}\label{eq:night}
R_t^{\text{fast}} = \sum_i h_{i,t}\left(\frac{O_{i,t+1}}{P_{i,t}} - 1\right), \qquad
R_t^{\text{worked}} = \sum_i h_{i,t}\left(\frac{O_{i,t+1}}{V_{i,t}} - 1\right).
\end{equation}
The *fast* version assumes every trade is filled at the 3:50 price. The *worked* version spreads the trades over 3:50–4:00 at $V_{i,t}$, the volume-weighted average price over those ten minutes; a stock that did not trade in that interval is not held. Since \$100M cannot be traded at a single price, the worked version is the more realistic one. At 10$\times$ leverage the gain on capital is $10\,R_t$.

## Enhancements {#sec:enh}

Table \ref{tab:ladder} builds the final book from the base strategy one change at a time, and indicates where each change enters the formulation above.

1. **Exclusion of earnings announcements.** A stock whose quarterly results are filed after 3:50 pm on day $t$ and before the next open is removed from \eqref{eq:wls}, since earnings moves reflect news and do not revert. The headline uses SEC filing times, which are known only ex post. With the previous year's dates instead ($\pm1$ trading day) the worked Sharpe ratio is 4.15; a calendar that also anticipated rescheduled reports would give about 4.6, a hypothetical figure (Appendix \ref{app:earnings}).
2. **Blending with the PCA half,** as in \eqref{eq:blend}.
3. **The nearest-peer weight (TDA half).** Each stock's closest correlation, $\rho_i^\ast = \max_{j\ne i}\rho_{ij}$, is the height at which it first merges in the H0 tree, $d_i^\ast=\sqrt{2(1-\rho_i^\ast)}$. Among the day's grouped stocks, $m^{\mathrm{near}}_i = 1 + q(\rho^\ast_i)$, with the centred rank $q$ of \eqref{eq:rank}. A stock with a very close peer has a cleaner residual, so its position is scaled up.
4. **The late-volume weight (both halves).** $m^{\mathrm{vol}}_i = 1 + q(L_i)$, with ties sharing a rank and stocks without volume data at 1. Here $L_{i,t}$ is the stock's *late concentration* (Section \ref{sec:volume}):
   \begin{equation}\label{eq:late}
   L_{i,t} = \ln\frac{\text{volume}_{i,t}(\text{3:00–3:50})}{\text{volume}_{i,t}(\text{9:30–3:50})} - \med_{\tau=t-20}^{t-1}\ \ln\frac{\text{volume}_{i,\tau}(\text{3:00–3:50})}{\text{volume}_{i,\tau}(\text{9:30–3:50})}.
   \end{equation}

In full, the weights are $w_i = m^{\mathrm{near}}_i m^{\mathrm{vol}}_i/\hat\sigma_i^2$ in the TDA half and $w_i = m^{\mathrm{vol}}_i/\hat\sigma_i^2$ in the PCA half. Each weight enters twice: the fit \eqref{eq:wls} places more weight on heavily weighted stocks, and the position \eqref{eq:holdings} is proportional to $w_i e_i$. On December 3, MPC's closest stock was VLO ($\rho^\ast = 0.89$, among the highest that day), so $m^{\mathrm{near}} = 1.46$. It traded 20.5% of its volume between 3:00 and 3:50 against a usual 17.1%, so $L = +0.18$ and $m^{\mathrm{vol}} = 1.29$, and its weight in the TDA half was 1.88 times its base weight. JPM's closest stock was WFC at 0.70, near the median that day, so $m^{\mathrm{near}} = 1.01$. NVDA, which had no group, had a quiet last hour (8.5% against 10.0%, $L=-0.16$), which reduced its weight in the PCA half to 0.64.

| Step | Where it enters | Sharpe ratio |
|:---------------------------------------------|:-----------------------------|-------------:|
| Base: TDA half, 3:50 signal, ranks, groups rebuilt daily | steps 1–3 | 3.18 |
| + leave out tonight's earnings reporters | rows of \eqref{eq:wls} | 3.83 |
| + blend 50/50 with the PCA half | \eqref{eq:blend} | 4.63 |
| + nearest-peer weight in the TDA half | $w_i\times m^{\mathrm{near}}_i$ | 4.76 |
| + late-volume weight in both halves | $w_i\times m^{\mathrm{vol}}_i$ | 4.92 |

Table: How the gains add up: the night book filled at the 3:50 price, February 2017 – December 3, 2026, before costs. \label{tab:ladder}

The last two steps warrant caveats. The late-volume weight adds +0.17 (0.02 to 0.32) at the fast timing and +0.18 (0.03 to 0.33) at the worked timing, but it was adopted after study 48's result was known, so this is not a clean out-of-sample test. The nearest-peer weight added +0.13 (0.05 to 0.23) when it was adopted (study 37, before the late-volume weight).

\begin{algorithm}[t]
\caption{The night book on day $t$}\label{alg:night}
\begin{algorithmic}[1]
\State \textbf{Before the open:} from the 252 days before $t$, compute $\beta_i$, $\hat\sigma_i$, the residual correlations $\rho_{ij}$ and distances $d_{ij}$ \eqref{eq:geometry}, the 15 loadings \eqref{eq:loadings}, the HDBSCAN groups and the nearest-peer correlations $\rho_i^\ast$
\State \textbf{At 3:50 pm:} late moves $x_i \gets \ln(P_i/\mathrm{VWAP}_i)$ and late concentrations $L_i$
\State Drop stocks whose earnings come out before the next open
\For{each half $H\in\{\mathrm{TDA},\mathrm{PCA}\}$}
  \State $q \gets$ centred ranks of $x$ among the half's stocks \eqref{eq:rank}
  \State $X \gets X^{H}$ \eqref{eq:xtda} or \eqref{eq:xpca}; $\;w_i \gets m_i/\hat\sigma_i^2$
  \State $e \gets q - X(X^\top W X)^{-1}X^\top W q$; $\;h^{H} \gets -We/\lVert We\rVert_1$ \Comment{$X^\top h^{H}=0$}
\EndFor
\State $h \gets$ blend of the halves, rescaled to $\lVert h\rVert_1 = 1$ \eqref{eq:blend}; trade at 3:50 (or over 3:50--4:00)
\State \textbf{Next morning:} sell everything in the opening auction
\end{algorithmic}
\end{algorithm}

## The equal split {#sec:split}

The split between the two halves was not optimized. Study 31 varied the TDA share from 0% (PCA alone) to 100% (TDA alone) in steps of 10%, on an earlier version of the book with data to November 9 (Figure \ref{fig:share}). A 30% TDA share scored slightly higher than 50/50 (5.19 against 5.13 at the fast timing), but the difference, +0.06 ($-0.13$ to 0.25), is within noise, and the curve is flat between 20% and 50%. The best share also varied over time: 30% on the years before 2024, and 40–60% from 2024 on. Tuning the share on the same data would mostly fit noise, so the book retains the 50/50 split. The curve also indicates that the halves are complementary: at the fast timing, every blend from 10% to 60% TDA outperforms both PCA alone and TDA alone.

![Sharpe ratio of the blend by its TDA share (study 31: an earlier version of the book, data to November 9, 2026). The book uses 50/50.](figures/fig_share.pdf){#fig:share width=60%}

# Night-book results {#sec:results}

Table \ref{tab:timing} gives the book at four timings. Filled at the 3:50 price, it has a Sharpe ratio of 4.92 (95% interval 4.08 to 5.76), 1.94 bps a day per dollar, about 62% a year at 10$\times$. Filled realistically over 3:50–4:00, it has 4.73 (3.85 to 5.60), about 56% a year. Forming the signal ten minutes earlier, at 3:40, reduces performance substantially, indicating that the pressure is concentrated at the very end of the day. All figures exclude earnings announcements using filing times known only ex post; with the previous year's dates, the worked figure is 4.15 (Appendix \ref{app:earnings}).

| Timing | Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | % a year at 10$\times$ | Break-even fee |
|:---------------------------------|------------------:|------------:|-------:|---------:|-------------:|
| **Fast:** signal 3:50, filled at the 3:50 price | **4.92** (4.08 to 5.76) | 5.38 / 3.88 | 1.94 | 62% | 0.81¢ a share |
| **Worked:** signal 3:50, filled at the 3:50–4:00 average | **4.73** (3.85 to 5.60) | 5.21 / 3.62 | 1.78 | 56% | 0.74¢ |
| Signal 3:40, filled at the 3:40–3:50 average | 3.80 (3.14 to 4.60) | 3.91 / 3.55 | 1.53 | 46% | 0.62¢ |
| Signal 3:40, filled at the 3:50 price | 3.54 (2.81 to 4.30) | 3.89 / 2.71 | 1.38 | 41% | 0.55¢ |

Table: The night book, entries February 2, 2017 – December 3, 2026, before costs. The break-even fee is the fee per share that would bring the return to zero at \$10M of capital and 10$\times$ leverage. \label{tab:timing}

**Risk.** At 10$\times$ the fast book has 9.9% volatility a year. Its worst day was $-4.0$% of capital (March 11, 2020), and its largest fall from a peak $-8.6$%. The worked book has 9.5%, $-4.3$% and $-8.8$%. The book is profitable on 65% of days. Without reinvestment, \$10M would have earned about \$48M (fast) and \$44M (worked). It was profitable in every calendar year, from +22% (2023) to +184% (2020) at the fast timing (Figure \ref{fig:nightday}b). Performance is weaker from 2024 on (3.88 against 5.38) but remains strong.

![(a) The night book's total gain at 10$\times$ leverage, not reinvested. (b) The same signal, timing and weights under different hedges: Sharpe ratio at the fast timing, February 2017 – December 3, 2026 (full table in Appendix \ref{app:hedges}).](figures/fig_night.pdf){#fig:night}

**The role of the hedge.** Figure \ref{fig:night}b and Table \ref{tab:hedges} hold the signal, the timing and the weights fixed and vary only what each stock is hedged against. "TDA's stocks" restricts a book to the stocks that have a TDA group, so that the comparison uses identical stocks. Hedging against the market alone gives 1.22 and against sectors 2.51, while TDA groups give 4.15, well above sectors (+1.64) and a single cut of the same tree (+1.93). Average-linkage clustering cut to group as many stocks as TDA comes close (3.84); the difference, +0.31, is inconclusive. PCA alone is slightly better than TDA alone (4.56 against 4.15, inconclusive). The blend of the two is best at the fast timing, +0.36 over PCA alone (0.02 to 0.67), an interval that narrowly excludes zero; at the worked timing the gain is +0.19 ($-0.15$ to 0.52), which is inconclusive. PCA alone earns slightly more per year at 10$\times$ (63% against 62% for the blend), but the blend's returns are less volatile, so its Sharpe ratio is higher. Finally, peers fitted to each stock, its 10 nearest stocks weighted by a regression (study 58, suggested by an independent review of this work), outperform TDA groups alone (+0.51), but in the blend with PCA they are level with the book ($-0.07$, inconclusive).

| Comparison (same days, paired) | Fast | Worked | Interval excludes 0? |
|:---------------------------------------|---------------------:|---------------------:|:---------------|
| TDA groups minus the market alone | +2.93 (2.21 to 3.66) | +2.65 (1.93 to 3.38) | yes |
| TDA groups minus sectors | +1.64 (1.05 to 2.20) | +1.60 (1.03 to 2.15) | yes |
| Persistence minus one cut of the same tree | +1.93 (1.16 to 2.75) | +1.76 (1.00 to 2.58) | yes |
| TDA groups minus average-linkage clustering | +0.31 ($-0.30$ to 0.90) | +0.21 ($-0.38$ to 0.80) | no |
| TDA groups minus PCA, each alone | $-0.41$ ($-1.13$ to 0.22) | $-0.69$ ($-1.40$ to $-0.04$) | worked only (PCA better) |
| **The book (TDA + PCA) minus PCA alone** | **+0.36** (0.02 to 0.67) | +0.19 ($-0.15$ to 0.52) | fast only |
| The book minus average-linkage clustering + PCA | +0.23 ($-0.13$ to 0.56) | +0.16 ($-0.18$ to 0.49) | no |
| Per-stock peers + PCA minus the book | $-0.07$ ($-0.33$ to 0.20) | +0.01 ($-0.24$ to 0.28) | no |
| Per-stock peers minus TDA groups, each alone | +0.51 (0.03 to 1.03) | +0.60 (0.13 to 1.10) | yes |

Table: Paired differences in Sharpe ratio, night book, February 2017 – December 3, 2026, with 95% intervals from 2,000 bootstrap resamples of the same days for both books. \label{tab:hedges}

**The 17 additional sessions.** No setting was chosen on these sessions, although earlier studies had examined them. From November 10 to December 3, 2026, the fast book earned 1.22 bps a day, against 1.95 on average before. It was profitable on 9 of 17 days, and a single day, November 20, accounted for 18.9 of the 20.8 bps total. With a standard error of about 1.5 bps a day for a 17-day average, these sessions indicate only that the strategy has not clearly deteriorated.

# Concentrated late-day volume {#sec:volume}

The late-volume weight rests on the following comparison. Consider two stocks with late moves of the same size. For one, the last hour was quiet; for the other, an unusually large share of the day's volume was concentrated in 3:00–3:50, a high late concentration $L$ in \eqref{eq:late}. If late moves on heavy, concentrated volume more often reflect a trader who *had* to trade, while late moves on light volume more often reflect information, the former should reverse more.

**Test** (study 48, design fixed before results, 2017 – November 9). Each night's return is taken net of the market, that is, minus $\beta$ times SPY's 3:50-to-open return. Each day, held stocks are sorted into terciles of $L$ and quintiles of move size. Within each size quintile, we compare the per-dollar night return of the top and bottom terciles of $L$ and then average over quintiles, so that concentrated and quiet moves are compared at the same size. The primary test, abnormal total volume (relative to its 20-day median), found no effect: +0.12 bps ($-0.51$ to 0.88). Late concentration, the secondary test (Bonferroni for two tests), had an interval excluding zero: +1.34 (0.68 to 2.00).

On the full window the gap is +1.30 bps per dollar (0.72 to 1.86): the most concentrated tercile reverses by 2.46 bps against 1.16 for the quietest. It is similar before 2024 and from 2024 on (+1.33 and +1.23).

![Reversal by the next open, per dollar held and with the market removed, for the quietest and the most concentrated terciles of late concentration at the same move size. Left: the 200 stocks. Right: 303 other S\&P 500 stocks, tested once with the design fixed in advance.](figures/fig_volume.pdf){#fig:volume width=60%}

The finding was also tested on new stocks. On the remaining 303 S&P 500 stocks, which were never used to build anything, over the same dates and with the design fixed in advance (study 56), the gap is +1.86 (1.28 to 2.48), or 2.63 against 0.76 bps (Figure \ref{fig:volume}), and it is positive both before 2024 and from 2024 on.

The effect is not an artifact of the signal construction. Heavy late volume pulls the day's average price towards the late price and shrinks $x_i$, but when stocks are matched on the actual 3:30–3:50 move instead, the gap remains +1.07 (0.48 to 1.66). This is consistent with the view that short-horizon reversal compensates liquidity providers for absorbing temporary order flow. The book does not use $L$ to determine the direction of a position, only its size through $m^{\mathrm{vol}}$.

# The day arm and the combined book {#sec:dayarm}

The same procedure is applied a second time each day, over a different window. The day arm's signal is each stock's move from yesterday's close to 10:00 am, which includes the overnight gap and the first half hour:
\begin{equation}\label{eq:day}
y_{i,t} = \ln\frac{P_{i,t}(\text{10:00})}{C_{i,t-1}} .
\end{equation}
It enters over 10:00–10:30 at the average price and exits at 3:50, as the night arm does. Ranking, the two regressions, the positions against the residual and the blend are those of Section \ref{sec:book}, with two differences: stocks with exactly equal moves share a rank, and there is no late-volume multiplier. Stocks whose results were released after the previous day's 3:50 are excluded. The set of traded stocks is determined at 10:00 without knowledge of whether a 3:50 price will exist, a correction made after the independent review (study 59).

The day arm has a Sharpe ratio of 3.07 (2.37 to 3.78), 1.79 bps a day, about 55% a year at 10$\times$. TDA's contribution is larger here than at night: PCA alone gives 2.63, TDA alone 2.81, and the blend beats PCA alone by +0.44 (0.14 to 0.76).

**Combining the arms.** The two arms are nearly uncorrelated (daily correlation 0.10), so losses in one rarely coincide with losses in the other. With $n_t$ and $d_t$ the two arms' daily returns, the combined book scales the day arm to the night arm's recent risk:
\begin{equation}\label{eq:combine}
R^{\text{both}}_t = n_t + k_t\, d_t, \qquad k_t = \clip\!\left(\frac{\hat\sigma_n(t)}{\hat\sigma_d(t)},\ \tfrac14,\ 4\right),
\end{equation}
where $\hat\sigma$ is the standard deviation over the previous 126 trading days (at least 60), and $k_t=1$ before there is enough history. The night positions are sold in the opening auction and the day positions bought over 10:00–10:30. At 3:50 the day positions are exchanged for the next night's, trading only the difference.

![(a) Total gain at 10$\times$ leverage, not reinvested, of the night arm (fast), the day arm and their combination \eqref{eq:combine}. (b) Gain in each calendar year at 10$\times$, compounded within the year; 2017 starts February 2 and 2026 ends December 3.](figures/fig_nightday.pdf){#fig:nightday}

Night plus day has a Sharpe ratio of 5.29 (4.54 to 6.20) before costs, or 3.19 bps a day and about 121% a year at 10$\times$ (Figure \ref{fig:nightday}): 5.60 before 2024 and 4.52 from 2024 on. At 10$\times$ it has 15.2% annual volatility, a worst day of $-6.2$% (March 11, 2020) and a maximum drawdown of $-6.4$%. It is profitable on 67% of days and in every year, and \$10M would have earned about \$79M without reinvestment. With the worked night fill it scores 5.17 (4.38 to 6.04).

Adding the day arm to the night arm improves the Sharpe ratio by +0.37 ($-0.22$ to 1.07), which is inconclusive, while the combined book trades about 1.4 times as much.

The combined book provides the clearest evidence for TDA. With the TDA half, it outperforms its PCA-only version by **+0.59** (0.28 to 0.92), or +0.47 (0.16 to 0.81) with the worked fill, and the gain is larger from 2024 on (+0.87) than before (+0.45). This is TDA's strongest trading result.

The interval is obtained by resampling the same days for both books (Figure \ref{fig:paired}). The two books hold largely the same stocks, and their daily returns have a correlation of 0.91, so a volatile stretch lowers both Sharpe ratios together and barely moves the difference: paired resamples give 0.28 to 0.92, whereas resampling each book's days independently would give $-0.58$ to 1.77, too wide to be informative.

![The gap in Sharpe ratio between night + day with and without its TDA half, in 2,000 bootstrap resamples that use the same 60-day blocks for both books (teal, middle 95% filled) and in resamples that draw each book's blocks independently (outline). The dashed line is zero.](figures/fig_paired.pdf){#fig:paired width=62%}

# Trading costs {#sec:costs}

Every trade that crosses the spread pays part of it. We price each book using spreads measured at the times it trades (study 35's rules, applied to the final books in study 62). This is an approximate sensitivity analysis, not a record of actual fills.

On day $t$, with night positions $N_t$, day positions $D_t$ and scale $k_t$, the dollars traded are:
- $|k_t D_{i,t}|$ at the morning entry, paying the morning half-spread $c^{\text{am}}_i$ (average of 10:00, 10:15 and 10:30);
- $|N_{i,t}-k_t D_{i,t}|$ at the 3:50 handover, netted and paying the 3:50 half-spread $c^{\text{pm}}_i$;
- $|N_{i,t}|$ at the opening auction, which has no spread.

The net return is then
\begin{equation}\label{eq:costs}
R^{\text{net}}_t = R^{\text{both}}_t - \sum_i c^{\text{am}}_i\,|k_t D_{i,t}| - \sum_i c^{\text{pm}}_i\,|N_{i,t}-k_tD_{i,t}| - \phi\cdot \tfrac12\,\mathrm{traded}_t .
\end{equation}
Here $\phi = 0.206$ bps is the SEC fee on dollars sold, and a dollar-neutral book sells about half of what it trades. The night alone is the case $D\equiv 0$.

Half-spreads are each stock's median over the sampled days of each quarter, applied to every day of that quarter. Three fills are compared:
- the *midpoint*: no spread, the fee only;
- the *effective* half-spread: the distance of actual round-lot trades from the midpoint, that is, what trades actually paid;
- the *quoted* half-spread: paying the full spread on every trade.

\needspace{15\baselineskip}

| Book | Before costs | Fee only (midpoint) | After the effective spread | Crossing the quoted spread |
|:-------------------|----------:|-----------:|----------------------------------:|-------------:|
| Night fast + day | 5.29 | 4.80 | **1.52** (0.70 to 2.33); 24% a year | $-2.36$ |
| Night worked + day | 5.17 | 4.66 | 1.33 (0.46 to 2.13); 20% a year | $-2.60$ |
| Night fast alone | 4.92 | 4.40 | **2.50** (1.59 to 3.32); 28% a year | 0.48 |
| Night worked alone | 4.73 | 4.18 | 2.18 (1.26 to 3.02); 22% a year | 0.06 |
| Day arm alone | 3.07 | 2.71 | $-1.25$ ($-2.26$ to $-0.36$) | $-5.89$ |

Table: Sharpe ratios after trading costs (studies 35 and 62), February 2017 – December 3, 2026. "% a year" is at 10$\times$ leverage, compounded. \label{tab:costs}

![Sharpe ratio of night + day and of the night alone, filled at 3:50, before costs and under three assumptions about the spread paid.](figures/fig_costs.pdf){#fig:costs width=62%}

After costs the ranking reverses (Table \ref{tab:costs}, Figure \ref{fig:costs}). At the effective spread, the night arm alone retains 2.50 (fast) or 2.18 (worked), about 28% and 22% a year at 10$\times$, while night plus day falls to 1.52. After costs, adding the day arm lowers the Sharpe ratio by 0.98 ($-1.59$ to $-0.45$), an interval that excludes zero.

The day arm adds 1.25 bps a day before costs and 1.32 bps a day of modeled costs (1.23 of spread and 0.09 of fees). Its trades take place in the morning, when the effective half-spread paid is about twice that at 3:50 (1.57 against 0.75 bps, weighted by position; study 35). Its return is therefore fully absorbed by costs while its risk remains, and on its own the day arm loses money after spreads.

**The night arm in more detail.** Trading only in the closing and opening auctions, which carry no spread, gives 1.63 (0.72 to 2.52). Paying the full quoted spread nearly eliminates even the night arm's return: 0.48 fast and 0.06 worked. The fast book breaks even at a fee of 0.81¢ a share and the worked book at 0.74¢. After the spread, the worked book is weaker from 2024 on (1.13, against 2.64 before). TDA's advantage over PCA alone also narrows after costs, to +0.25 ($-0.08$ to 0.52) in night plus day and +0.02 ($-0.29$ to 0.31) at night with the worked fill, both inconclusive.

In summary, both arms are strong before costs, but after approximate costs only the night arm clearly remains profitable. Only live trading can settle the question.

# Rings: one-dimensional structure {#sec:rings}

H0 describes connected components; the next level, H1, describes *rings*: loops of links in $\mathrm{VR}_\varepsilon$ that enclose a hole.

\begin{definition}[Birth and closing links]
In the Vietoris--Rips filtration every birth and death value of H1 is the length of one link. A ring is \emph{born} when a link closes a loop that no triangles fill; this \emph{birth link} is the loop's longest, that is, its least correlated, link. It \emph{dies} when the last triangle filling the hole appears; the link that completes that triangle, a link across the loop, is the \emph{closing link}.
\end{definition}

Other links across the loop usually arrive earlier and fill part of the hole; the closing link completes the filling. Its two stocks lie on a drawn loop only 16% of the time (study 54): the pair that fills the hole usually lies near the loop rather than on it.

A triangle $\{i,j,k\}$ enters $\mathrm{VR}_\varepsilon$ at $\max(d_{ij},d_{jk},d_{ik})$, the moment its last link does. Hence a loop of three stocks is filled as soon as it exists, and a ring needs at least four stocks. When no two distances are equal, the birth and closing links are unique pairs. A loop drawn through a ring is not unique: two drawings share 74% of their stocks (study 43). We compute H1 with Ripser [@bauer2021; @tralie2018].

**Significance of rings.** A ring is counted as significant if it persists longer than every ring in 20 shuffled copies of the data that preserve each stock's relation to SPY and to its sector (study 38), a market-plus-sectors null refreshed every 21 days. There are about 3 significant rings a day (2.8; none on 8% of days), with about 20 stocks on them. They are loose loops, with a median of 8 stocks spanning 5 groups and 3 sectors. The set of ring stocks overlaps 75% from one day to the next and 30% a month apart. On December 3, 2026, the actual stocks show 104 small rings, the longest-lived persisting 0.13, against 0.07 when each history is shuffled in time (Figure \ref{fig:persistence}c,d). The same pattern holds on the other 303 stocks and on all 503 (study 57).

![(a) A real six-stock ring across three sectors on April 10, 2025; numbers are correlations of market-removed returns over the past year. The orange birth link (MRNA–PFE) closes the loop; the dashed closing link (ADI–PFE) completes the filling. Other links across, which arrive earlier, are not drawn; here both ends of the closing link lie on the drawn loop, which happens in only 16% of rings. (b) Two ring return effects found on the 200 stocks and checked once on 303 new stocks.](figures/fig_ring.pdf){#fig:ring}

**Birth and closing of a ring.** Figure \ref{fig:ring}a shows a ring from April 10, 2025, through Moderna, Analog Devices, TE Connectivity, Illinois Tool Works, Johnson & Johnson and Pfizer, spanning three sectors. Links appear in order of decreasing correlation. The weakest link of the loop, MRNA–PFE at a correlation of 0.31, arrives last and closes it, so the ring is born. Pairs across the loop then link and fill parts of the hole; the last of them, ADI–PFE at 0.12, completes the filling, and the ring dies.

The closing link makes a ring testable: it identifies a specific pair of stocks that were previously connected only the long way around the loop. If rings carry information relevant for trading, such pairs should behave differently from ordinary pairs. Over calendar time, rings fade about as often because the pair across converges (43%) as because a link of the loop weakens (57%). However, a closing link does not forecast that its two stocks will converge faster than the 20 most similar ordinary pairs: $-0.007$ ($-0.023$ to 0.012) in correlation (study 54's primary test).

**Ring return effects did not replicate on new stocks.** Two effects appeared significant on the 200 stocks (Figure \ref{fig:ring}b). First, for stocks on a long-lived ring, the late-volume effect of Section \ref{sec:volume} was 3.92 bps stronger (0.78 to 7.21; study 51); after correcting for the six tests run alongside it, its interval ($-0.01$ to 8.74) narrowly included zero, and the effect grew with the ring's persistence (study 53). Second, stocks at the ends of a closing link reversed 2.95 bps more at night (1.01 to 5.04) and 6.82 more over one day (study 54); this interval excluded zero even after a four-test correction, although the sign was opposite to the prediction.

Both effects were then tested exactly once on the 303 other stocks over the same dates, with the design fixed in advance (studies 55–56). The volume effect on ring stocks had the opposite sign, $-3.24$ ($-5.98$ to $-0.49$), and the closing-link effect shrank to +1.12 at night and +1.69 over a day, both inconclusive. Rings also do not improve the hedge: leaving ring stocks out of the TDA half changes the book by $-0.09$ ($-0.24$ to 0.06; study 38). Nor do they improve a forecast of hedge error (study 43) or the timing of failed nights (studies 45–46).

The topological structure itself, both groups and rings, is similar on new stocks, but the ring return effects are not. We therefore treat them as chance findings among the many ideas tested on the 200 stocks; with 200 stocks there are also few rings a day, which makes ring-level tests noisy. For these reasons the trading book uses only H0.

# Discussion: what TDA adds {#sec:discussion}

Table \ref{tab:score} collects the comparisons that bear on topology, each against a simpler competitor.

\needspace{13\baselineskip}

| Comparison | Gain in Sharpe (95% interval) | Interval |
|:---------------------------------------------------|-----------------------------:|:-------------|
| TDA + PCA vs PCA alone, night + day | +0.59 (0.28 to 0.92) | excludes 0 |
| …the same, after the effective spread | +0.25 ($-0.08$ to 0.52) | inconclusive |
| TDA groups vs sectors (night) | +1.64 (1.05 to 2.20) | excludes 0 |
| Persistence vs one cut of the same tree (night) | +1.93 (1.16 to 2.75) | excludes 0 |
| TDA + PCA vs PCA alone (night) | +0.36 (0.02 to 0.67) | narrowly excludes 0 |
| TDA groups vs average-linkage clustering (night) | +0.31 ($-0.30$ to 0.90) | inconclusive |
| Fitted per-stock peers + PCA vs the book (night) | $-0.07$ ($-0.33$ to 0.20) | inconclusive |

Table: What TDA adds, fast timing. Hedges were compared on the night arm, where they were built; the day arm was run with TDA + PCA, PCA alone and TDA alone. \label{tab:score}

Taken together, these comparisons support a measured conclusion. Topology offers a principled way to identify peers from returns alone, without industry information, and persistence is essential to it: the same tree read at a single height is a poor hedge. The resulting groups complement principal components, most clearly when the night and day arms are combined. The advantage over simpler methods is modest, however: correlation clustering cut to the same coverage and peers fitted to each stock come close, with inconclusive differences. The one-dimensional features, rings, describe the market's structure but did not predict returns.

**Limitations.**
1. *Costs are approximate.* Spreads are sampled on every fifth day and applied as quarterly medians. There is no model of market impact for a \$100M book, and no orders were placed.
2. *Earnings dates.* The headline excludes earnings announcements using SEC filing times, which are known only ex post. With the previous year's dates the worked Sharpe ratio is 4.15; about 4.6 would require a calendar that anticipated rescheduled reports (Appendix \ref{app:earnings}).
3. *Hindsight in the stock list.* The 200 are today's largest stocks, so the list favours companies that grew. A list chosen without hindsight is part of the next test.
4. *Data reuse.* The years before November 10, 2026 were examined in over 60 studies, and the intervals do not account for selection among versions. The 17 additional sessions are too few to confirm anything, and earlier studies had already examined them. Settings were fixed on data before 2024, but much of the design was learned on the same data, and the 303 other stocks test new stocks over the same dates rather than a later period.
5. *Fills.* The fast fill at the 3:50 price is optimistic at this size, which is why the worked fill and the auction-only version are also reported.
6. *Market structure.* Since 2023 the reversal has occurred mostly between 3:50 and about 4:30 pm, while the opening auction gives back about 1 bp (study 36). The exchange overnight session that NYSE Arca opened on December 6, 2026 may change both. Overnight trading on an alternative trading system was already present in our data from late 2024 (study 36).

# Conclusion and next steps {#sec:conclusion}

A small but persistent part of each late-day move reverses overnight, and a carefully hedged portfolio can capture it: before costs, every year from 2017 to 2026 was profitable. Topology contributes through the hedge. Representing stocks as points and selecting the persistent components of their correlation network identifies peers that hedge substantially better than sectors or a single cut of the same tree, although simpler return-based methods come close. Combined with principal components, these groups produce the strongest strategy before costs, particularly once the morning arm is added. After estimated costs, however, the overnight strategy alone outperforms the combination of both windows, so the night arm is the strategy we retain. Whether the blend outperforms principal components after costs remains an open question.

The study window ends on December 3, 2026, the last entry before NYSE Arca opened an exchange overnight session on December 6. Because this change may alter the overnight window in which the reversal takes place, data from the new regime are not pooled with the sample studied here. The next steps are as follows:
1. Fix the trading rules as specified in this paper, and evaluate them on data from the new regime without further changes.
2. Measure whether, and at what point in the night, the reversal persists under exchange overnight trading.
3. Run the fixed strategy forward, alongside the auction-only version.
4. Compare fitted per-stock peers with the TDA groups on a stock list chosen without hindsight.

# References {.unnumbered}

::: {#refs}
:::

\clearpage
\appendix

# Notation {#app:notation}

| Symbol | Meaning |
|:-----------------------|:---------------------------------------------------------------------------|
| $r_{i,t}$, $m_t$ | daily log return of stock $i$ and of SPY on day $t$ |
| $\beta_i$, $u_{i,s}$ | slope on SPY and residual in the market model \eqref{eq:market}, past 252 days |
| $z_{i,s}$, $\rho_{ij}$, $d_{ij}$ | standardized residuals, their correlation and distance \eqref{eq:geometry} |
| $\ell_{ik}$ | loading of stock $i$ on principal factor $k$ \eqref{eq:loadings} |
| $\hat\sigma_i$ | standard deviation of $r_{i,\cdot}$ over the past 252 days |
| $x_{i,t}$, $y_{i,t}$ | night (3:50) and day (10:00) signals \eqref{eq:signal}, \eqref{eq:day} |
| $q_i$ | centred rank \eqref{eq:rank} |
| $X$, $W$, $e$ | exposures, weights and residual of the regression \eqref{eq:wls} |
| $h_i$ | positions, $\sum_i|h_i|=1$ \eqref{eq:holdings} |
| $m^{\mathrm{near}}_i$, $m^{\mathrm{vol}}_i$ | nearest-peer and late-volume multipliers, 0.5 to 1.5 |
| $L_{i,t}$ | late concentration \eqref{eq:late} |
| $P_{i,t}$, $V_{i,t}$, $O_{i,t+1}$ | 3:50 price, 3:50–4:00 average price, next official opening-auction price |
| $R_t$ | daily return per dollar of positions; at 10$\times$ the gain on capital is $10R_t$ |

# Settings and implementation {#app:settings}

| Item | Setting |
|:---------------|:-----------------------------------------------------------------------------------|
| History | 252 trading days for $\beta$, $\hat\sigma$, correlations, PCA and groups; rebuilt every day |
| Eligibility | 272 days of complete history; days with fewer than 30 stocks in a half are not traded |
| Groups | HDBSCAN on precomputed $d_{ij}$, minimum cluster size 2, `min_samples` 1, excess-of-mass selection (`scikit-learn`) |
| PCA | singular value decomposition of standardized residuals; $K=\min(15,\lfloor n/3\rfloor)$ factors |
| Signal | $\ln(P^{3{:}50}/\mathrm{VWAP}_{9{:}30-3{:}50})$, centred ranks |
| Weights | $m/\hat\sigma^2$, $\hat\sigma$ floored at $10^{-4}$ a day |
| Exclusions | earnings filed after 3:50 and before the next open; nights with splits, spin-offs or special dividends |
| Exit | the listing exchange's official opening-auction price (the daily bar's open where no auction print was found) |
| Day arm | signal at 10:00, entry 10:00–10:30 average, exit 3:50; scaled by \eqref{eq:combine} with 126-day risk |
| Intervals | circular block bootstrap, 60-day blocks, seed 0; 1,000 resamples for a Sharpe ratio, 2,000 for a difference |
| Costs | quarter-median half-spreads sampled every 5th day at 10:00, 10:15, 10:30, 3:45, 3:50; SEC fee 0.206 bps of sales |
| Topology | Ripser for H0 and H1 [@bauer2021; @tralie2018]; significant rings beat 20 market-plus-sectors scrambles |

# The full hedge comparison {#app:hedges}

| Hedge (each stock hedged against…) | Fast Sharpe | % a year at 10$\times$ | Worked Sharpe |
|:---------------------------------------------------|--------------:|---------------:|--------------:|
| The market only (TDA's stocks) | 1.22 | 32% | 1.20 |
| The H0 tree cut at one height | 2.22 | 45% | 2.09 |
| Sectors (TDA's stocks) | 2.51 | 51% | 2.25 |
| Average-linkage clustering, cut to group as many stocks as TDA | 3.84 | 52% | 3.64 |
| Average-linkage clustering, 100 groups | 3.85 | 52% | 3.66 |
| **TDA groups** (H0 tree, persistence selection) | **4.15** | 53% | **3.85** |
| Fitted per-stock peers (each stock's 10 nearest) | 4.66 | 55% | 4.45 |
| …the same, on TDA's stocks only | 4.40 | 54% | 4.19 |
| PCA, 15 factors | 4.56 | 63% | 4.54 |
| Average-linkage clustering + PCA, 50/50 | 4.69 | 61% | 4.57 |
| Per-stock peers + PCA, 50/50 | 4.85 | 62% | 4.74 |
| …per-stock peers on TDA's stocks + PCA | 4.93 | 62% | 4.80 |
| **TDA groups + PCA, 50/50 (the book)** | **4.92** | 62% | **4.73** |

Table: Every hedge with the same signal, timing and weights (late-volume weight included), February 2017 – December 3, 2026, before costs. \label{tab:allhedges}

# Knowing earnings dates in advance {#app:earnings}

| Earnings calendar | Reporters caught | Stock-nights left out | Fast | Worked | Worked, after the effective spread |
|:-----------------------------------|-----------:|-----------:|--------:|---------:|----------------:|
| SEC filing times (known only afterwards; the headline) | 100% | 1.6% | 4.92 | 4.73 | 2.18 |
| Last year's night, $\pm1$ trading day | 63% | 4.8% | 4.42 | 4.15 | 1.93 |
| Last year's night, $\pm5$ trading days | 92% | 17% | 4.41 | 4.11 | 1.90 |
| None: reporters kept | 0% | 0% | 3.76 | 3.53 | 1.58 |

Table: The night book under different earnings calendars. \label{tab:earnings}

Last year's dates ($\pm1$ day) miss 2,775 held stock-nights. Of these, 89% are reports that moved by up to 14 days from last year's date (a median of 6). Those are dates an earnings calendar would show. Skipping the moved reports too gives 4.61 worked, but that needs the new dates in advance, so it is a hypothetical upper figure. Known in advance, last year's dates give 4.15.

# The other 303 S&P 500 stocks {#app:rest}

The other 303 stocks of the S&P 500 were downloaded after the book was designed and used only to check claims, each test being specified before the data were examined. They are different stocks over the same dates.

| Claim | The 200 (the book) | The 303 (check) | Held? |
|:------------------------------------------|-------------------:|----------------------:|:--------|
| The reversal: night book (fast), bps a day | 1.94 | 2.00 | yes |
| The same, Sharpe ratio | 4.92 | 5.73 | yes |
| Crowded last hour, bigger reversal | +1.30 | +1.86 | yes |
| TDA + PCA vs PCA alone, night | +0.36 | +0.13, inconclusive | smaller |
| Volume effect on yearly-ring stocks | +3.92 | $-3.24$ | no |
| Closing-link stocks reverse more (night) | +2.95 | +1.12, inconclusive | no |

Table: Claims made on the 200 stocks, checked on 303 others. The 303 book's higher Sharpe ratio comes from having more stocks; its return per dollar is about the same. \label{tab:rest}

On the 303, fitted per-stock peers on TDA's stocks + PCA beat the book by +0.39 (0.13 to 0.72, two-test interval). This is the only comparison in which the simpler competitor clearly outperforms. The 303 are a research sample, kept separate from the trading book. A realistic trading book will likely stay at about 200 stocks or fewer, for operational reasons.

# What did not work {#app:failed}

- **Ring totals as features** (studies 7–8). Total ring lifetime mostly mirrors the market's average correlation ($-0.79$) and did not time trades.
- **One-dimensional barcodes of a price path** (studies 13–14). Their total length equals the distance travelled minus the range, so they carry no new information.
- **Machine learning beyond the late-day effect** (study 9). Forecasts added no predictive value for these large, liquid stocks.
- **Shape-based trade timing** (study 27).
- **Abnormal volume as a weight** (study 48). The book got worse: $-0.33$ ($-0.50$ to $-0.18$).
- **Late moves that stand out among their peers, measured by persistence** (study 47). Weighting by prominence gives $-0.10$ ($-0.23$ to 0.02). A simple check of whether any close peer moved further selects the same stocks.
- **Rings in the hedge, in a hedge-error forecast, or in the timing of failed nights** (studies 38, 43, 45–46).
- **Candidates for the forward test, not part of the book.**
  - Sizing up on quarterly index-expiry days, when the reversal is about three times as strong: +0.11, inconclusive (study 40).
  - A no-trade interval for weak signals (study 60). It trades 115 stocks a day instead of 184 and breaks even at 0.62 bps per gross dollar (0.27 to 0.96), against a measured cost of 0.96.

# Reproducibility {#app:repro}

Code and results live in the project repository:
- `equity/tdaeq/` is the library: data loading, geometry, groups, the neutral book, the bootstrap.
- `equity/studies/sNN_*.py` are the studies cited by number.
- Every number in the paper comes from `equity/results/s61_final_numbers/NUMBERS.md` (study 61), study 62 (night + day after costs) or the study named next to it.

The figures are made by `report/make_report_figures.py`. The PDF is built from `report/report.md` with pandoc and Tectonic (`report/build.sh`).

Data:
- consolidated-tape daily and intraday bars, quotes and trades from Alpaca's free market-data service, frozen as dated snapshots;
- SEC EDGAR 8-K filing times;
- index-fund holdings for the stock list.

All results are before fees unless stated otherwise, and no orders were placed.
