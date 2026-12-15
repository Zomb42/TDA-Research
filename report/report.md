---
title: "TDA Enhancements to an Equity Factor-neutral Long-short Mean Reversal Strategy"
author: '`Derick Shi\\[2pt] \normalsize University of Notre Dame`{=latex}'
date: "December 15, 2026"
abstract: |
  Stock prices move away from fair value for minutes to days when large orders push them, and part of each push comes back. We study one such pattern on 200 large US stocks: at 3:50 pm we bet against each stock's move since the open, hedge the bet against groups of similar stocks, and sell at the next morning's opening auction. The question is whether topological data analysis (TDA) finds better peers for the hedge. Each stock becomes a point, with distance $d=\sqrt{2(1-\rho)}$ to the others, where $\rho$ is the correlation of daily returns after the market is removed. We read the zero-dimensional persistent homology (H0) of the growing network of links, which is the single-linkage tree, and keep the groups that persist (HDBSCAN). Hedged against these groups and blended half and half with a 15-factor principal-component hedge, the book has a Sharpe ratio of 4.92 (95% block-bootstrap interval 4.08 to 5.76) before trading costs, from February 2017 to December 3, 2026: about 62% a year at 10$\times$ leverage, or 4.73 with a realistic fill. Persistence is what makes the groups work: the same tree cut at one height gives 2.22, and sectors give 2.51. A morning arm built the same way is nearly unrelated to the night arm (correlation 0.10) and lifts the combined book to 5.29. There, the TDA half adds +0.59 (0.28 to 0.92) over principal components alone. After rough spread costs the night arm alone is the better book (2.18 to 2.50), and the morning arm no longer pays for itself. A crowded last hour predicts a larger reversal, and this held on 303 other S&P 500 stocks. One-dimensional features (rings) are a stable part of the correlation structure, but their return effects did not hold on new stocks.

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

A stock is a share of a company. Companies sell shares to raise money, so in a sense a stock's price is what the company is worth. Yet prices bounce around even when the company stays the same. Over the three months to December 3, 2026, Apple's price moved by more than 1% on 27 of 60 trading days, and Apple's business did not change that fast. Some of these moves are news. Others are the act of trading itself: a fund that must own a large position by the close pushes the price up, and when the buying stops, part of the push comes back.

This paper is about the second kind of move, at horizons of minutes to days. That is longer than the nanosecond competition among speed traders, and shorter than the months and years over which company financials set prices. We do not use company financials at all. We study the market's own structure: how stocks move together, and how a move that is not shared with similar stocks behaves afterwards. If part of such a move is temporary pressure, a trader can bet against it. They buy what was pushed down for no reason and sell what was pushed up. Selling a stock one does not own is called *short selling*: one borrows shares, sells them now and buys them back later. Trading like this earns money, and it also helps push prices back towards fair value.

The difficulty is telling pressure from news. A stock's daily move mixes three parts:
- the move of the whole market;
- a part shared with similar companies, such as the oil price for refiners and interest rates for banks;
- a part that is the stock's own.

Only the own part can be pressure on one stock. The shared parts are removed by *hedging*: holding offsetting positions in similar stocks, so that a day when a whole group rises costs nothing. The quality of the bet therefore depends on the quality of the peers. This paper asks whether topological data analysis (TDA), the mathematics of the shape of data, finds better peers than the usual choices. Those choices are industry sectors, plain clustering and statistical factors from principal component analysis (PCA).

The setting is a late-day reversal on 200 large US stocks. At 3:50 pm we measure each stock's move against its average traded price since the open and rank the moves. We bet against them while staying neutral to the market and to the peers, and sell everything at the next morning's opening auction. That late-day moves of individual stocks partly reverse is known [@baltussen2025], as is the fact that reversals are cleaner against industry peers [@da2014]. What is new here is how the peers are built, and a careful comparison with plain alternatives. Our contributions:

1. **Persistence-selected peer groups as the hedge.**
   - Each stock is a point, and links appear as the allowed distance grows. The groups are the branches of the resulting tree (the H0 persistence of the network) that last.
   - These groups hedge far better than sectors (+1.64 in Sharpe ratio, 95% interval 1.05 to 2.20) and than the same tree cut at a single height (+1.93, 1.16 to 2.75).
   - Blended with a 15-factor PCA hedge, the book has a Sharpe ratio of 4.92 (4.08 to 5.76) before costs over February 2017 – December 3, 2026, or 4.73 with a realistic fill.
2. **Where TDA adds over principal components.**
   - At night alone, TDA adds +0.36 (0.02 to 0.67) over PCA, just certain.
   - A second, morning arm uses the same construction and is nearly unrelated to the night arm. In the combined book (5.29) the TDA half adds +0.59 (0.28 to 0.92).
   - Against plain correlation clustering and against peers fitted to each stock, the gains are small or tied. The idea of return-based peers matters more than the topological machinery.
3. **A crowded last hour predicts a bigger reversal.** The effect is +1.30 bps per dollar (0.72 to 1.86) on the 200 stocks, and +1.86 (1.28 to 2.48) on 303 other S&P 500 stocks, tested once with the design fixed in advance.
4. **Costs and a negative result.**
   - After rough spread costs the night arm alone is the better book (2.18 to 2.50), and the morning arm no longer pays.
   - One-dimensional features, rings of stocks, are a real and stable part of the correlation structure. But their return effects did not hold on new stocks.

Throughout, every TDA result is shown next to a plain competitor built from the same data, and every Sharpe ratio comes with a 95% interval from a block bootstrap (Section \ref{sec:first}). Settings were chosen on data before 2024, and results are reported separately before 2024 and from 2024 on.

The paper follows the order in which the work was done:
- Section \ref{sec:explain} splits a move into parts.
- Section \ref{sec:first} shows that a first, daily version fails, and how we measure how sure we are.
- Section \ref{sec:late} moves to the end of the day.
- Section \ref{sec:topology} builds the peers from topology.
- Sections \ref{sec:book}–\ref{sec:results} give the book in full and its results.
- Sections \ref{sec:volume}–\ref{sec:costs} cover the late-volume effect, the morning arm and costs.
- Section \ref{sec:rings} covers rings.
- Section \ref{sec:discussion} weighs what TDA adds.

# Related work {#sec:related}

**Short-term reversal.**
- Weekly and monthly losers outperform winners in the next period [@lehmann1990; @jegadeesh1990]. Part of the profit comes from stocks reacting to each other rather than from overreaction [@lo1990].
- @da2014 show that the reversal is stronger once industry moves are removed, and stronger still for the part of a move that is not explained by news.
- At the end of the trading day, @baltussen2025 document that individual stocks' moves in the last 30 minutes reverse, and attribute it to price pressure at the close.
- @bogousslavsky2023 find that closing-auction price deviations reverse fully overnight.

Our book bets on exactly this pattern, and asks how to hedge it.

**Statistical arbitrage with factor hedges.** @avellaneda2010 trade the residuals of US stocks against sector funds or principal components. @kakushadze2018 collect the cross-sectional residual-reversal construction we use in Sections \ref{sec:first} and \ref{sec:book}: a weighted regression of the signal on exposures, with positions proportional to minus the weighted residual.

**Correlation-based peers and topology.**
- @mantegna1999 introduced the distance $d=\sqrt{2(1-\rho)}$ and the minimum spanning tree as an economic taxonomy of stocks. @gower1969 showed that the minimum spanning tree carries exactly the information of single-linkage clustering.
- Persistent homology [@edelsbrunner2002; @zomorodian2005; @carlsson2009] tracks features of a filtration of spaces, here the network of stocks as the allowed distance grows.
- HDBSCAN [@campello2013; @mcinnes2017] selects clusters from a hierarchy by their persistence.
- In finance, TDA has mostly been used to describe market stress and regime changes [@gidea2018; @gidea2017]. We use it for a narrower and more testable job, building the hedge of a trading book, and we compare it with plain clustering on the same inputs.

**Testing Sharpe ratios.** Daily returns are dependent over time, so we resample blocks of days [@kunsch1989], wrapped around the end of the sample [@politis1992]. Two strategies are compared on the same resampled days, in the spirit of @ledoit2008.

# Data and conventions {#sec:data}

**Stocks.**
- The trading book uses a fixed list of 200 stocks: the 200 largest holdings by market value of an S&P 500 index fund on October 28, 2026.
- SPY, a fund that holds the S&P 500, stands for the market.
- The other 303 S&P 500 stocks were downloaded later. They are used only as a research sample, to test claims once with the design written down in advance, and are never part of the book.
- Sectors are the index provider's current classification.

**Prices.** Consolidated-tape data from Alpaca's free market-data service:
- daily bars from January 2016, raw and adjusted for splits and dividends;
- intraday bars: 30-minute bars from the open to 3:30 pm and 10-minute bars after that. They give the last traded price at 3:40 and 3:50 pm and the average traded price from the open up to each time (on half days, times count back from the early close);
- the official opening-auction price of each stock's listing exchange.

The opening auction is the single price at which the exchange matches the orders collected before 9:30 am. Nights with a split, spin-off or special dividend are never held.

**Earnings.** The SEC EDGAR filing time of each 8-K report with item 2.02 (results of operations). A stock whose results come out while the book would hold it is left out that night (Section \ref{sec:book}).

**Spreads.** For the cost estimates (Section \ref{sec:costs}): the national best bid and offer, and trades, in the seconds before 10:00, 10:15, 10:30, 3:45 and 3:50 pm, on every fifth trading day. The *spread* is the gap between the best price to sell (bid) and the best price to buy (ask). A trade that crosses it pays half of it, relative to the midpoint.

**Window.** Positions are entered from February 2, 2017 to December 3, 2026: 2,473 trading days, the last sold at the December 4 open.
- US exchanges began trading overnight sessions on December 6, 2026. That changes the quiet overnight window this strategy lives in, so the study stops there.
- Settings were chosen on data before November 10, 2026. The 17 sessions from November 10 to December 3 were seen by no study before they were added, and are also reported alone.
- "Before 2024" is the period on which settings were chosen; "2024 on" is the check period.

**Conventions.**
- Positions on each day are scaled to one dollar of gross exposure, $\sum_i |h_i| = 1$. Returns are per dollar of positions, before trading costs unless marked, and quoted in basis points (bps, 0.01%).
- The *Sharpe ratio* is the yearly return divided by its yearly volatility, $\sqrt{252}\,\bar R/\hat\sigma_R$ for daily returns $R_t$. It does not change with leverage, so it measures the quality of an idea. The S&P 500 had 0.84 over the window.
- To translate into money, we assume \$10M of capital holding \$100M of positions (10$\times$ leverage), as a trading firm would. "% a year" compounds daily returns at that leverage, and profits in dollars are simple sums.
- No order was ever placed: every fill is an assumption, and Section \ref{sec:costs} is a rough sensitivity check.

# Explaining a move {#sec:explain}

To tell a drift from a fair move, we first split each move into parts. Let $r_{i,t}$ be stock $i$'s daily log return on day $t$, and $m_t$ SPY's. On the 252 trading days (one year) before each day, every stock is fitted to the market:
\begin{equation}\label{eq:market}
r_{i,s} = a_i + \beta_i\, m_s + u_{i,s}, \qquad s = t-252,\dots,t-1 .
\end{equation}
The slope $\beta_i$ says how much the stock moves when the market moves 1%. For Apple on July 15, 2026, $\beta = 0.84$. Apple rose 3.94% that day while SPY rose 0.40%, so the market explains $0.84\times 0.40 \approx 0.33$ points, and 3.6 points are left over. We work with returns, not prices, so every stock is on the same scale.

The leftovers $u_{i,s}$ are not just noise. Figure \ref{fig:groups} adds them up over the past year for three groups of similar companies, with $\beta$ fitted on the year *before* the one shown. Fitting it on the same year would force every line to end near zero. Oil refiners move almost as one (mean correlation of leftovers 0.90), as do big banks (0.72) and chip-equipment makers (0.86). One stock taken from each group shows no relation ($-0.03$). Part of the leftover is shared with similar companies: the oil price for refiners, interest rates for banks.

![Leftover returns after the market is removed, summed over the 252 trading days to December 3, 2026, for three groups of three similar companies and for one company from each group. $\beta$ is fitted on the preceding year.](figures/fig_groups.pdf){#fig:groups}

We use two ways to describe the shared part. Both start from the standardized leftovers and their correlations, which every later section uses:
\begin{equation}\label{eq:geometry}
z_{i,s} = \frac{u_{i,s}-\bar u_i}{s_i}, \qquad \rho_{ij} = \frac{1}{251}\sum_{s} z_{i,s} z_{j,s}, \qquad d_{ij} = \sqrt{2(1-\rho_{ij})},
\end{equation}
where $s_i$ is the standard deviation of stock $i$'s leftover. The distance $d_{ij}$ is the Euclidean distance between the two standardized return paths divided by $\sqrt{251}$ [@mantegna1999]. It is 0 for perfectly correlated stocks, $\sqrt2\approx1.41$ for unrelated ones and 2 for opposite ones.

**Statistical factors (PCA).** Write the standardized leftovers as a $252\times N$ matrix $Z$ with singular value decomposition $Z = U S V^\top$. The $k$-th principal direction is the $k$-th column of $V$. In return units, stock $i$'s *loading* on factor $k$ is
\begin{equation}\label{eq:loadings}
\ell_{ik} = s_i V_{ik}.
\end{equation}
It says how much stock $i$ moves when the $k$-th common pattern moves. On December 3, 2026, across the 200 stocks:
- the market explains 14% of a typical stock's daily variance;
- 15 factors explain a further 47%;
- 40% is the stock's own.

The first three factors explain 30% of the standardized leftovers, and fifteen explain 54%. PCA captures much of the shared part, but far from all of it, which leaves room for a different notion of "similar".

**Peer groups.** The second description is a partition of the stocks into groups of close peers, built from the distances \eqref{eq:geometry}. Section \ref{sec:topology} builds the groups with topology.

So a move splits as market + shared + own. For Apple on July 15, 2026: $3.94 = 0.33 + 1.48 + 2.12$ points, where the shared part is what the same day's moves of other stocks explain through 15 factors. The plan of the whole paper follows from this split. The market and shared parts hit many stocks at once, so we hedge them. The own part is the bet: if it was only pressure, part of it should come back.

# A first try, and how sure we are {#sec:first}

## A daily residual reversal

The first try (October 2026) was the textbook construction [@kakushadze2018; @avellaneda2010]:
1. Every day, take each stock's return from close to close.
2. Regress it across stocks on SPY's $\beta$ and three PCA loadings, fitted on the previous 120 days.
3. Buy the stocks whose own part fell most and sell those whose own part rose most.
4. Hold for one day.

The positions come from the same regression machinery as the final book (Section \ref{sec:book}). Over February 3, 2017 – October 27, 2026 it earned 0.30 bps a day per dollar: a Sharpe ratio of 0.19, or 7.5% a year at 10$\times$ (Figure \ref{fig:inference}a). That is close to nothing. Is it even different from nothing?

![How sure we are. (a) The first try's total gain at 10$\times$ leverage, not reinvested. (b) Its Sharpe ratio in 1,000 re-runs of history built from 60-day stretches; teal bars are the middle 95%, and the grey line above shows the narrower range that single-day re-runs give. (c) The gap in Sharpe ratio between the night + day book with and without its TDA half, in 2,000 re-runs that use the same days for both books (teal), and in re-runs that draw each book's days separately (outline).](figures/fig_inference.pdf){#fig:inference}

## The block bootstrap

We have one history, so we make new ones out of it.

\begin{definition}[Circular block bootstrap]\label{def:boot}
Let $x_1,\dots,x_T$ be daily returns and $\ell$ a block length. One re-run draws $K=\lceil T/\ell\rceil$ starting days $U_1,\dots,U_K$ uniformly from $\{1,\dots,T\}$ and glues together the stretches
\[
x_{U_k},\; x_{U_k+1},\;\dots,\; x_{U_k+\ell-1}\qquad(\text{indices modulo } T),
\]
keeping the first $T$ values. The statistic (here the Sharpe ratio) is computed on each of $B$ re-runs. The 95\% interval runs from the 2.5th to the 97.5th percentile of the $B$ values.
\end{definition}

Wrapping around the end gives every day the same chance to appear [@politis1992]. We use $\ell=60$ trading days (about three months). Single Sharpe ratios use $B=1{,}000$; gaps between two books and averages use $B=2{,}000$, with seed 0 throughout.

**Why blocks.** Calm and stormy weeks come in runs: March 2020 was not one bad day but a bad month. Re-running single days would scatter a stormy week across the re-run and make the re-runs too similar to each other, so the interval would be too narrow. For the first try, 60-day stretches give an interval of $-0.72$ to 1.21. Single days give $-0.47$ to 0.81. Zero is inside both, and the first try cannot be told from luck (Figure \ref{fig:inference}b). Results with 20-day and 120-day blocks are similar.

**Comparing two books.** To ask whether book $A$ beats book $B$, each re-run uses the *same* stretches in the same order for both books, and records the gap $\mathrm{SR}(A)-\mathrm{SR}(B)$. Books built on the same stocks live through the same days, so a stormy stretch lowers both Sharpe ratios together and hardly moves the gap. Figure \ref{fig:inference}c shows this for a comparison made in Section \ref{sec:dayarm}. Paired re-runs give an interval of 0.28 to 0.92 for a gap of +0.59, while re-running each book on its own days would give $-0.58$ to 1.77, too wide to say anything. The two books' daily returns correlate 0.91. A gap is called **certain** when its interval leaves out zero. When several tests are made at once, the interval is widened to keep the overall error at 5% (Bonferroni), and this is said.

What the intervals do not cover:
- picking the best of several versions;
- the fact that the years before November 10, 2026 were looked at many times while the book was developed;
- trading costs.

Section \ref{sec:discussion} returns to this.

# The late-day reversal {#sec:late}

Why did the first try fail? Daily data is too coarse. Picture one stock on one day (Figure \ref{fig:late}a, an illustration). In the last hour, a large buyer, say a fund that must own the stock by the close, pushes the price up. Nothing about the company changed, so by the next morning part of the push comes back. Obvious mistakes are corrected within seconds by fast traders. What lingers is pressure from large orders, which fades over hours. A close-to-close strategy sees the push inside today's return and the give-back inside tomorrow's, each mixed with a whole day of other moves.

![(a) An illustration, not data, of a late push that partly reverses by the next open. (b) The next-open move of each tenth of the late move, both measured with the market's part removed and against the day's average stock, entries from February 2017 to December 3, 2026.](figures/fig_late.pdf){#fig:late}

So we zoom in on the end of the day. Let $P_{i,t}$ be stock $i$'s price at 3:50 pm on day $t$ and $\mathrm{VWAP}_{i,t}$ its average traded price (weighted by volume) from 9:30 to 3:50. The *late move* is
\begin{equation}\label{eq:signal}
x_{i,t} = \ln\!\left(\frac{P_{i,t}}{\mathrm{VWAP}_{i,t}}\right).
\end{equation}
Measuring against the day's average price rather than the open makes the signal less sensitive to a single print at the open. It also concentrates it on where the stock ended relative to where most of the day's trading happened. The book trades at 3:50 and sells everything at the next official open.

Does the late move come back? Figure \ref{fig:late}b sorts each day's stocks into tenths of the late move, both measured with the market's part removed and against the day's average stock. The tenth that fell most (−0.93% on average) rose 1.78 bps by the next open. The tenth that rose most (+0.92%) fell 0.37 bps. About 1.2% of the late move comes back overnight, more for losers than for winners. That is small per stock, but it repeats every day across 200 stocks, and the next sections hedge away most of the noise around it. @baltussen2025 find the same pattern across US stocks and attribute it to price pressure at the close. The rest of the paper is about measuring the late move against the right peers.

# Peers from topology {#sec:topology}

## Stocks as points, links as the distance grows

Every stock is a point, and the distances $d_{ij}$ of \eqref{eq:geometry} say how far apart they are. With the market removed, the points live in 252 dimensions, one per day. Which stocks count as close? Draw a link between two stocks whenever $d_{ij}\le\varepsilon$, and let $\varepsilon$ grow.

\begin{definition}[Vietoris--Rips filtration]
For $\varepsilon\ge0$, the Vietoris--Rips complex $\mathrm{VR}_\varepsilon$ has the stocks as vertices and every set $\sigma$ of stocks with $d_{ij}\le\varepsilon$ for all $i,j\in\sigma$ as a simplex: links (pairs), filled triangles (triples), and so on. As $\varepsilon$ grows, $\mathrm{VR}_\varepsilon\subseteq\mathrm{VR}_{\varepsilon'}$ for $\varepsilon\le\varepsilon'$. This nested family is a \emph{filtration}.
\end{definition}

Figure \ref{fig:filtration} draws the links on a two-dimensional map of the stocks on December 3, 2026 (multidimensional scaling of the distances).
- At $d<0.80$ (correlation above 0.68), only tight pairs and small clumps link: 31 clumps, the largest with 7 stocks, and 112 stocks still alone.
- At $d<0.95$ the clumps grow; the largest has 21 stocks.
- At $d<1.10$ everything has run together into one clump of 165.

No single threshold is right. Too small and most stocks have no peers; too large and everything is one blob.

![The filtration on December 3, 2026. Each panel links every pair of stocks closer than the threshold, drawn on a two-dimensional map of the 200 stocks. Teal points belong to a clump of two or more.](figures/fig_filtration.pdf){#fig:filtration}

Persistent homology records how the shape of $\mathrm{VR}_\varepsilon$ changes as $\varepsilon$ grows [@edelsbrunner2002; @zomorodian2005; @carlsson2009]. In dimension zero (H0) the features are the connected clumps. Each stock is born as its own clump at $\varepsilon=0$, and a clump *dies* when it merges into another. Every merge is recorded with the distance at which it happens.

\begin{proposition}[H0 is single linkage]\label{prop:h0}
The finite death values of H0 in the Vietoris--Rips filtration are exactly the merge heights of single-linkage clustering, and exactly the edge lengths of a minimum spanning tree of the complete graph with weights $d_{ij}$.
\end{proposition}

\begin{proof}
Connectivity of $\mathrm{VR}_\varepsilon$ depends only on its links, because triangles and higher simplices do not change which vertices are connected. Add links in increasing order of length, as Kruskal's algorithm does. A link either joins two different clumps, which is one H0 death at its length and one edge of the minimum spanning tree, or it lies inside a clump and changes nothing in H0. Single linkage merges the two clusters whose closest pair is closest, which is the same link (Gower and Ross, 1969).
\end{proof}

The H0 picture is therefore the familiar single-linkage tree (Figure \ref{fig:tree}). Its *persistence diagram* (Figure \ref{fig:persistence}a) plots each merge as a point, born at 0 and dying at its merge height.
- On the real stocks, 130 of the 199 merges happen below distance 1, a correlation above one half.
- To check that this is structure and not chance, shuffle each stock's leftover history in time. This keeps each stock's ups and downs but destroys who moves with whom. Then no merge happens before distance 1.21 (Figure \ref{fig:persistence}b).
- The first merge on real data is GOOG and GOOGL at 0.10: Alphabet's two share classes, a useful sanity check.
- Over the whole sample, 94% of the tree's merges happen at a shorter distance than 99% of the merges in scrambled data (study 1).

![Persistence diagrams on December 3, 2026, for real stocks and for the same stocks with each history shuffled in time. (a, b) H0: each point is one merge. (c, d) H1: each point is a ring, born when a loop closes and dying when it fills in (Section \ref{sec:rings}).](figures/fig_persistence.pdf){#fig:persistence}

## Keeping the groups that last: HDBSCAN on the H0 tree

To turn the tree into groups without choosing a height, we use the persistence of its branches. HDBSCAN [@campello2013; @mcinnes2017] works on a hierarchy of clusters, indexed by the density level $\lambda=1/d$.
- With its smoothing parameter set to one point (`min_samples` $=1$), the mutual-reachability distance it uses equals $d_{ij}$ itself, so its hierarchy is exactly the single-linkage tree of Proposition \ref{prop:h0}.
- With minimum cluster size $m=2$, a split of a branch counts only if both sides keep at least two stocks. Otherwise the stocks that leave are said to *fall out* of the branch.

The stability of a branch $C$ is
\begin{equation}\label{eq:stability}
S(C) = \sum_{p\in C}\bigl(\lambda_p - \lambda_{\text{birth}}(C)\bigr),
\end{equation}
where $\lambda_{\text{birth}}(C)$ is the level at which $C$ appears and $\lambda_p$ the level at which stock $p$ leaves it, by falling out or by $C$ splitting.

HDBSCAN keeps the set of non-overlapping branches with the largest total stability. It works from the leaves up, and keeps a branch if its stability beats the sum of the best choices among its children. Each group is thus chosen at its own height, and the number of groups is not chosen by us at all. Stocks in no selected branch get no group: they have no close peer.

![The H0 (single-linkage) tree of the 200 stocks on December 3, 2026. Coloured links lie inside one HDBSCAN group; the five named groups are labelled, other groups are teal, and grey links join stocks that are in no common group.](figures/fig_tree.pdf){#fig:tree}

We use the `scikit-learn` implementation [@pedregosa2011] on the distance matrix of \eqref{eq:geometry}, rebuilt every day from the previous 252 days. On December 3, 2026 it finds 53 groups, the largest with 11 stocks, and leaves 23% of stocks without a group. On a typical day there are 43 groups, the median has 2 stocks, the largest 13, 69% of stocks are grouped, and 90% of groups lie inside one sector (study 56). Familiar groups appear without being told the industries: oil refiners, big banks, chip-equipment makers, card networks and utilities.

**Why persistence matters.** Single linkage joins two clumps as soon as any one pair between them is close. Cut at one height, it chains: A is close to B, B to C, and so on, until A sits in a group with F although they barely move alike. On a typical day, one cut of the same tree makes a 45-stock group (study 30), while persistence keeps the largest group at about 13. Section \ref{sec:results} shows what this does to the hedge. The same bet, hedged against the one-cut groups, has a Sharpe ratio of 2.22, and against the persistence groups 4.15: a gain of +1.93 (1.16 to 2.75).

**Is it the members or just the sizes?** Small groups are a tighter hedge than sectors whatever their members, so we kept TDA's exact group sizes each day and filled them with random stocks from the same sector, 300 times (study 19, on the first version of the book).
- Random small groups beat whole sectors: median 1.63 against 1.43.
- But the best of 300 reached 1.96, against 2.21 for the TDA groups (Figure \ref{fig:random}).
- Random groups that ignore sectors are no hedge at all: 0.74, against 0.79 for the market alone.

About a quarter of TDA's gain over sectors comes from making groups small. The rest comes from choosing the stocks that actually move together.

![Random groupings of the same sizes as TDA's, members drawn at random within each sector, 300 times (study 19, the first version of the book, 2017–2026). Lines: sectors and TDA groups.](figures/fig_random_groups.pdf){#fig:random width=60%}

**Do the groups track the future?** The groups are built from the past year. Over the next 20 days, a stock's correlation with its TDA peers is about 0.05–0.06 higher than with peers from industry codes, and 0.13 higher than with its sector (study 57). Against plain average-linkage clustering cut to group the same share of stocks, TDA's peers track slightly better: +0.008 before 2024 and +0.019 from 2024 on. Peers fitted separately for each stock track better than any grouping, with about 20% less squared tracking error (studies 58–59). We return to them in Section \ref{sec:discussion}.

# The night book, in full {#sec:book}

Each trading day at 3:50 pm the book runs four steps: rank the late moves, regress the ranks on what we want to be neutral to, bet against the leftover, and blend two hedges. Algorithm \ref{alg:night} summarizes them. This section gives each step and why it is there.

## Step 1: rank the late moves

Among the $n$ stocks eligible on day $t$, the late moves $x_{i,t}$ of \eqref{eq:signal} are replaced by centred ranks,
\begin{equation}\label{eq:rank}
q_i = \frac{\operatorname{rank}(x_i) - \tfrac12}{n} - \frac12 \in \left(-\tfrac12, \tfrac12\right),
\end{equation}
with rank 1 for the most negative move. Ranks keep the order of the moves but cap the influence of any one stock. A single stock that jumps on news cannot take over the book, and the scale of the signal does not drift with the market's volatility.

## Step 2: regress the ranks on the hedge

Let $X$ be an $n\times p$ matrix whose columns are the things the book must not be exposed to, and $W=\operatorname{diag}(w_1,\dots,w_n)$ positive weights. Weighted least squares explains as much of the ranks as possible with those columns,
\begin{equation}\label{eq:wls}
\hat b = \argmin_{b\in\R^p} \sum_{i=1}^n w_i \bigl(q_i - x_i^\top b\bigr)^2 = (X^\top W X)^{-1} X^\top W q,
\qquad e = q - X\hat b ,
\end{equation}
where $x_i^\top$ is row $i$ of $X$. The leftover $e_i$ is the part of stock $i$'s ranked late move that its peers or factors do not explain: its own *surprise*. There are two choices of $X$, one per half of the book.

**The TDA half.** Only stocks in a TDA group of at least two take part, after any exclusions. With groups $g_1,\dots,g_G$ and indicator columns $\one_{g}$ ($1$ if the stock is in group $g$, else 0),
\begin{equation}\label{eq:xtda}
X^{\mathrm{TDA}} = \bigl[\,\one_{g_1},\ \dots,\ \one_{g_G},\ \beta\,\bigr].
\end{equation}
Regressing on group indicators subtracts each group's weighted average, so $e_i$ is stock $i$'s late move against its own peers, with the market's part handled by the $\beta$ column.

**The PCA half.** Every eligible stock takes part, with
\begin{equation}\label{eq:xpca}
X^{\mathrm{PCA}} = \bigl[\,\one,\ \beta,\ \ell_{\cdot 1},\ \dots,\ \ell_{\cdot K}\,\bigr], \qquad K = \min(15, \lfloor n/3\rfloor),
\end{equation}
with the loadings of \eqref{eq:loadings}. Both use the same year of data, rebuilt every day.

**Weights.** $w_i = m_i/\hat\sigma_i^2$, where $\hat\sigma_i$ is the standard deviation of stock $i$'s daily return over the previous 252 days, and $m_i$ is a multiplier between 0.5 and 1.5 described below ($m_i=1$ in the base book). A volatile stock's late move is a noisier measure of pressure, so it counts less. This is the usual weighting for regressions whose errors have different variances, and it also keeps volatile stocks from dominating the book's risk.

## Step 3: bet against the leftover

The positions are minus the weighted surprise, scaled to one dollar:
\begin{equation}\label{eq:holdings}
h = -\frac{W e}{\lVert W e\rVert_1}, \qquad\text{i.e.}\qquad h_i = -\frac{w_i e_i}{\sum_j |w_j e_j|}.
\end{equation}
The stock whose late move rose most relative to its peers is sold most, and the one that fell most is bought most.

\begin{proposition}[Neutrality]\label{prop:neutral}
The positions \eqref{eq:holdings} have zero exposure to every column of $X$: $X^\top h = 0$.
\end{proposition}

\begin{proof}
The normal equations of \eqref{eq:wls} are $X^\top W (q - X\hat b) = X^\top W e = 0$. Hence $X^\top h = -X^\top W e/\lVert We\rVert_1 = 0$.
\end{proof}

For the TDA half, Proposition \ref{prop:neutral} says that $\one_g^\top h = 0$ for every group: inside each group, purchases and sales cancel. Every included stock is in exactly one group, so $\sum_g \one_g = \one$ and the half is also dollar-neutral ($\one^\top h=0$) and $\beta$-neutral ($\beta^\top h = 0$). For the PCA half, the same holds for the constant, $\beta$ and every loading. A day when all refiners rise, or when the market or one of the 15 factors moves, costs nothing to the half built against it. (The code divides each column by its root-mean-square before solving, which changes neither the span of $X$ nor $e$, and stops if $\lVert X^\top h\rVert_\infty > 10^{-9}$.)

## Step 4: blend, trade, sell

The two halves are averaged and rescaled to one dollar,
\begin{equation}\label{eq:blend}
h_t = \frac{\tfrac12 h^{\mathrm{TDA}}_t + \tfrac12 h^{\mathrm{PCA}}_t}{\bigl\lVert \tfrac12 h^{\mathrm{TDA}}_t + \tfrac12 h^{\mathrm{PCA}}_t\bigr\rVert_1},
\end{equation}
with $h^{\mathrm{TDA}}_{i,t}=0$ for stocks outside the groups. Both halves are dollar- and $\beta$-neutral, so the blend is too. It is not exactly neutral to every group or every factor, but it is the average of two good hedges that make different mistakes, so it swings less than either.

The book trades at 3:50 and sells everything in the next official opening auction. With $O_{i,t+1}$ the opening-auction price (adjusted for any dividend), the night's return is
\begin{equation}\label{eq:night}
R_t^{\text{fast}} = \sum_i h_{i,t}\left(\frac{O_{i,t+1}}{P_{i,t}} - 1\right), \qquad
R_t^{\text{worked}} = \sum_i h_{i,t}\left(\frac{O_{i,t+1}}{V_{i,t}} - 1\right).
\end{equation}
The *fast* version assumes every trade is filled at the 3:50 price. The *worked* version spreads the trades over 3:50–4:00 and pays $V_{i,t}$, the average traded price over those ten minutes. A stock that did not trade then stays in cash. One hundred million dollars cannot all trade at one price, so the worked version is the realistic one. At 10$\times$ leverage the gain on capital is $10\,R_t$.

## Enhancements, one at a time {#sec:enh}

Table \ref{tab:ladder} builds the final book from the base, changing one thing at a time. Each step enters the math in a specific place.

1. **Leave out tonight's earnings reporters.** A stock whose quarterly results are filed after 3:50 pm on day $t$ and before the next open loses its row in \eqref{eq:wls}. Earnings moves are news and do not come back. The headline uses SEC filing times, which are only known afterwards. With a real earnings calendar the realistic worked Sharpe ratio is about 4.6–4.7 instead of 4.73 (Appendix \ref{app:earnings}).
2. **Blend with the PCA half,** as in \eqref{eq:blend}.
3. **The nearest-peer weight (TDA half).** Each stock's closest correlation, $\rho_i^\ast = \max_{j\ne i}\rho_{ij}$, is the height at which it first merges in the H0 tree, $d_i^\ast=\sqrt{2(1-\rho_i^\ast)}$. Among the day's grouped stocks, $m^{\mathrm{near}}_i = 1 + q(\rho^\ast_i)$, with the centred rank $q$ of \eqref{eq:rank}. A stock with a very close peer has a cleaner leftover, so its bet is sized up.
4. **The late-volume weight (both halves).** $m^{\mathrm{vol}}_i = 1 + q(L_i)$, with ties sharing a rank and stocks without volume data at 1. Here $L_{i,t}$ is the stock's *late concentration* (Section \ref{sec:volume}):
   \begin{equation}\label{eq:late}
   L_{i,t} = \ln\frac{\text{volume}_{i,t}(\text{3:00–3:50})}{\text{volume}_{i,t}(\text{9:30–3:50})} - \med_{\tau=t-20}^{t-1}\ \ln\frac{\text{volume}_{i,\tau}(\text{3:00–3:50})}{\text{volume}_{i,\tau}(\text{9:30–3:50})}.
   \end{equation}

In full, the weights are $w_i = m^{\mathrm{near}}_i m^{\mathrm{vol}}_i/\hat\sigma_i^2$ in the TDA half and $w_i = m^{\mathrm{vol}}_i/\hat\sigma_i^2$ in the PCA half.

| Step | Where it enters | Sharpe ratio |
|:---------------------------------------------|:-----------------------------|-------------:|
| Base: TDA half, 3:50 signal, ranks, groups rebuilt daily | steps 1–3 | 3.18 |
| + leave out tonight's earnings reporters | rows of \eqref{eq:wls} | 3.83 |
| + blend 50/50 with the PCA half | \eqref{eq:blend} | 4.63 |
| + nearest-peer weight in the TDA half | $w_i\times m^{\mathrm{near}}_i$ | 4.76 |
| + late-volume weight in both halves | $w_i\times m^{\mathrm{vol}}_i$ | 4.92 |

Table: How the gains add up: the night book filled at the 3:50 price, February 2017 – December 3, 2026, before costs. \label{tab:ladder}

The last two steps carry caveats. The late-volume weight adds +0.17 (0.02 to 0.32) at the fast timing and +0.18 (0.03 to 0.33) at the worked timing. It was chosen after seeing study 48's result, so this is not a clean test. The nearest-peer weight added +0.13 (0.05 to 0.23) when it was adopted (study 37, before the late-volume weight).

\begin{algorithm}[t]
\caption{The night book on day $t$}\label{alg:night}
\begin{algorithmic}[1]
\State \textbf{Before the open:} from the 252 days before $t$, compute $\beta_i$, $\hat\sigma_i$, the leftover correlations $\rho_{ij}$ and distances $d_{ij}$ \eqref{eq:geometry}, the 15 loadings \eqref{eq:loadings}, the HDBSCAN groups and the nearest-peer correlations $\rho_i^\ast$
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

## Why half and half? {#sec:split}

We did not tune the split between the two halves. Study 31 tried TDA shares from 0% (PCA alone) to 100% (TDA alone) in steps of 10%, on an earlier version of the book with data to November 9 (Figure \ref{fig:share}).
- 30% TDA and 70% PCA scored a little higher than 50/50: 5.19 against 5.13 at the fast timing.
- That difference, +0.06 ($-0.13$ to 0.25), is within noise, and the curve is flat from 20% to 50%.
- The best share also moved over time. Picked on the years before 2024 it is 30%; from 2024 on, 40–60% did best.

Tuning the share on the same data would mostly fit noise, so the book stays at 50/50. The curve also shows that the halves complement each other: at the fast timing, every blend from 10% to 60% TDA beats both PCA alone and TDA alone.

![Sharpe ratio of the blend by its TDA share (study 31: an earlier version of the book, data to November 9, 2026). The book uses 50/50.](figures/fig_share.pdf){#fig:share width=60%}

# Night-book results {#sec:results}

Table \ref{tab:timing} gives the book at four timings. Filled at the 3:50 price, it has a Sharpe ratio of 4.92 (95% interval 4.08 to 5.76), 1.94 bps a day per dollar, about 62% a year at 10$\times$. Filled realistically over 3:50–4:00, it has 4.73 (3.85 to 5.60), about 56% a year. Signalling ten minutes earlier, at 3:40, loses a lot, which says the pressure is concentrated at the very end of the day.

| Timing | Sharpe (95% interval) | Before 2024 / 2024 on | bps a day | % a year at 10$\times$ | Break-even fee |
|:---------------------------------|------------------:|------------:|-------:|---------:|-------------:|
| **Fast:** signal 3:50, filled at the 3:50 price | **4.92** (4.08 to 5.76) | 5.38 / 3.88 | 1.94 | 62% | 0.81¢ a share |
| **Worked:** signal 3:50, filled at the 3:50–4:00 average | **4.73** (3.85 to 5.60) | 5.21 / 3.62 | 1.78 | 56% | 0.74¢ |
| Signal 3:40, filled at the 3:40–3:50 average | 3.80 (3.14 to 4.60) | 3.91 / 3.55 | 1.53 | 46% | 0.62¢ |
| Signal 3:40, filled at the 3:50 price | 3.54 (2.81 to 4.30) | 3.89 / 2.71 | 1.38 | 41% | 0.55¢ |

Table: The night book, entries February 2, 2017 – December 3, 2026, before costs. The break-even fee is the fee per share that would bring the return to zero at \$10M of capital and 10$\times$ leverage. \label{tab:timing}

**Risk.** At 10$\times$ the fast book has 9.9% volatility a year. Its worst day was $-4.0$% of capital (March 11, 2020), and its largest fall from a peak $-8.6$%. The worked book has 9.5%, $-4.3$% and $-8.8$%. The book is up on 65% of days. Without reinvesting, \$10M would have made about \$48M fast and \$44M worked. It made money in every calendar year, from +22% (2023) to +184% (2020) at the fast timing (Figure \ref{fig:nightday}b). The result is weaker from 2024 on (3.88 against 5.38) but still strong.

![(a) The night book's total gain at 10$\times$ leverage, not reinvested. (b) The same bet, timing and weights under different hedges: Sharpe ratio at the fast timing, February 2017 – December 3, 2026 (full table in Appendix \ref{app:hedges}).](figures/fig_night.pdf){#fig:night}

**What the hedge does.** Figure \ref{fig:night}b and Table \ref{tab:hedges} hold the bet, the timing and the weights fixed and change only what each stock is hedged against.

"TDA's stocks" restricts a book to the stocks that have a TDA group, so that the comparison uses identical stocks.
- The market alone gives 1.22 and sectors 2.51. TDA groups give 4.15: far better than sectors (+1.64) and than one cut of the same tree (+1.93).
- Plain average-linkage clustering, cut to group as many stocks as TDA, comes close (3.84). The gap, +0.31, is not certain.
- PCA alone is a little better than TDA alone (4.56 against 4.15, not certain).
- The blend of the two is best at the fast timing, +0.36 over PCA alone (0.02 to 0.67), just certain. At the worked timing the blend's gain over PCA is +0.19 ($-0.15$ to 0.52), not certain.
- Peers fitted to each stock, its 10 nearest stocks weighted by a regression (study 58, suggested by an independent review of this work), beat TDA groups alone (+0.51). In the blend with PCA they tie with the book ($-0.07$).

| Comparison (same days, paired) | Fast | Worked | Certain? |
|:---------------------------------------|---------------------:|---------------------:|:---------------|
| TDA groups minus the market alone | +2.93 (2.21 to 3.66) | +2.65 (1.93 to 3.38) | yes |
| TDA groups minus sectors | +1.64 (1.05 to 2.20) | +1.60 (1.03 to 2.15) | yes |
| Persistence minus one cut of the same tree | +1.93 (1.16 to 2.75) | +1.76 (1.00 to 2.58) | yes |
| TDA groups minus plain clustering | +0.31 ($-0.30$ to 0.90) | +0.21 ($-0.38$ to 0.80) | no |
| TDA groups minus PCA, each alone | $-0.41$ ($-1.13$ to 0.22) | $-0.69$ ($-1.40$ to $-0.04$) | PCA better at worked |
| **The book (TDA + PCA) minus PCA alone** | **+0.36** (0.02 to 0.67) | +0.19 ($-0.15$ to 0.52) | fast only |
| The book minus plain clustering + PCA | +0.23 ($-0.13$ to 0.56) | +0.16 ($-0.18$ to 0.49) | no |
| Per-stock peers + PCA minus the book | $-0.07$ ($-0.33$ to 0.20) | +0.01 ($-0.24$ to 0.28) | no: a tie |
| Per-stock peers minus TDA groups, each alone | +0.51 (0.03 to 1.03) | +0.60 (0.13 to 1.10) | yes |

Table: Paired differences in Sharpe ratio, night book, February 2017 – December 3, 2026, with 95% intervals from 2,000 re-runs of the same days for both books. \label{tab:hedges}

**The 17 sessions no study had seen.** From November 10 to December 3, 2026, the fast book made 1.22 bps a day, against 1.95 on average before. It was up on 9 of 17 days, and one day, November 20, made 18.9 of the 20.8 bps total. A 17-day average is uncertain by about 1.5 bps a day, so these sessions show only that nothing has clearly broken.

# A crowded last hour {#sec:volume}

Where does the late-volume weight come from? Compare two stocks with the same size of late move.
- For one, the last hour was quiet.
- For the other, an unusually large share of the day's trading was crowded into 3:00–3:50: high late concentration $L$ in \eqref{eq:late}.

If late moves on heavy, crowded trading are someone who *had* to trade, pushing the price, and late moves on a quiet tape are more often information, the crowded one should reverse more.

**Test** (study 48, design fixed before results, 2017 – November 9). Each night's return has the market taken out: minus $\beta$ times SPY's 3:50-to-open return. Each day, held stocks are split into thirds of $L$ and fifths of move size. Inside each size fifth, compare the per-dollar night return of the top and bottom thirds of $L$, then average over fifths, so that crowded and quiet moves are compared at the same size.
- The primary test was abnormal volume (total volume against its 20-day median), and found nothing: +0.12 bps ($-0.51$ to 0.88).
- Late concentration, the secondary test (Bonferroni for two tests), was certain: +1.34 (0.68 to 2.00).

On the full window the gap is +1.30 bps per dollar (0.72 to 1.86): the crowded third reverses by 2.46 bps against 1.16 for the quiet third. It is similar before 2024 and from 2024 on (+1.33 and +1.23).

![Reversal by the next open, per dollar held and with the market removed, for the quietest and the most crowded third of late concentration at the same move size. Left: the 200 stocks. Right: 303 other S\&P 500 stocks, tested once with the design fixed in advance.](figures/fig_volume.pdf){#fig:volume width=60%}

This is the one finding we could test on entirely new stocks. On the other 303 S&P 500 stocks, never used to build anything, with the design written down first (study 56), the gap is +1.86 (1.28 to 2.48): 2.63 against 0.76 bps (Figure \ref{fig:volume}). It is positive both before 2024 and from 2024 on.

The effect is not an artefact of the signal. Heavy late volume pulls the day's average price towards the late price and shrinks $x_i$. But matched on the actual 3:30–3:50 move instead, the gap is still +1.07 (0.48 to 1.66). The reading agrees with the view that short-horizon reversal pays liquidity providers for absorbing temporary order flow. The book does not use $L$ to decide whether to buy or sell, only to size positions through $m^{\mathrm{vol}}$.

# The day arm, and night plus day {#sec:dayarm}

The same machine runs a second time each day, on a different clock. The day arm's signal is each stock's move from yesterday's close to 10:00 am, which includes the overnight gap and the first half hour:
\begin{equation}\label{eq:day}
y_{i,t} = \ln\frac{P_{i,t}(\text{10:00})}{C_{i,t-1}} .
\end{equation}
It enters over 10:00–10:30 at the average price and exits at 3:50, just as the night arm trades. Ranking, the two regressions, the bet against the leftover and the blend are exactly those of Section \ref{sec:book}. Stocks whose results came out after the previous day's 3:50 are left out. Which stocks trade is decided at 10:00 without knowing whether a 3:50 price will exist, a correction from the independent review (study 59).

The day arm has a Sharpe ratio of 3.07 (2.37 to 3.78), 1.79 bps a day, about 55% a year at 10$\times$. Here TDA's half matters more than at night: PCA alone gives 2.63, TDA alone 2.81, and the blend beats PCA alone by +0.44 (0.14 to 0.76).

**Combining the arms.** The two arms are nearly unrelated: day by day their returns correlate 0.10. A bad night is usually not a bad day. With $n_t$ and $d_t$ the two arms' daily returns, the combined book scales the day arm to the night arm's recent risk:
\begin{equation}\label{eq:combine}
R^{\text{both}}_t = n_t + k_t\, d_t, \qquad k_t = \clip\!\left(\frac{\hat\sigma_n(t)}{\hat\sigma_d(t)},\ \tfrac14,\ 4\right),
\end{equation}
where $\hat\sigma$ is the standard deviation over the previous 126 trading days (at least 60), and $k_t=1$ before there is enough history. The night positions are sold in the opening auction and the day positions bought over 10:00–10:30. At 3:50 the day positions are swapped for the next night's, trading only the difference.

![(a) Total gain at 10$\times$ leverage, not reinvested, of the night arm (fast), the day arm and their combination \eqref{eq:combine}. (b) Gain in each calendar year at 10$\times$, compounded within the year; 2017 starts February 2 and 2026 ends December 3.](figures/fig_nightday.pdf){#fig:nightday}

Night plus day has a Sharpe ratio of 5.29 (4.54 to 6.20) before costs: 3.19 bps a day, about 121% a year at 10$\times$ (Figure \ref{fig:nightday}).
- Before 2024 it scores 5.60 and from 2024 on 4.52.
- At 10$\times$ it has 15.2% volatility a year, a worst day of $-6.2$% (March 11, 2020) and a largest fall of $-6.4$%.
- It is up on 67% of days, every year is positive, and \$10M would have made about \$79M without reinvesting.
- With the worked night fill it scores 5.17 (4.38 to 6.04).

Adding the day arm to the night arm helps by +0.37 ($-0.22$ to 1.07), which is not certain, and the combined book trades about 1.4 times as much.

This is where TDA earns its place most clearly. With the TDA half, the combined book beats its PCA-only version by **+0.59** (0.28 to 0.92), or +0.47 (0.16 to 0.81) with the worked fill. The gain is larger from 2024 on (+0.87) than before (+0.45). It is TDA's strongest trading result. The interval comes from re-running the same days for both books (Figure \ref{fig:inference}c).

# Trading costs {#sec:costs}

Every trade pays part of the spread. We price each book with spreads measured at the times it trades (study 35's rules, applied to the final books in study 62). This is a rough sensitivity check, not observed fills.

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
- the *effective* half-spread: the distance of actual round-lot trades from the midpoint, that is, what trades really paid;
- the *quoted* half-spread: paying the full gap to the other side every time.

| Book | Before costs | Fee only (midpoint) | After the effective spread | Crossing the quoted spread |
|:-------------------|----------:|-----------:|----------------------------------:|-------------:|
| Night fast + day | 5.29 | 4.80 | **1.52** (0.70 to 2.33); 24% a year | $-2.36$ |
| Night worked + day | 5.17 | 4.66 | 1.33 (0.46 to 2.13); 20% a year | $-2.60$ |
| Night fast alone | 4.92 | 4.40 | **2.50** (1.59 to 3.32); 28% a year | 0.48 |
| Night worked alone | 4.73 | 4.18 | 2.18 (1.26 to 3.02); 22% a year | 0.06 |
| Day arm alone | 3.07 | 2.71 | $-1.25$ ($-2.26$ to $-0.36$) | $-5.89$ |

Table: Sharpe ratios after trading costs (studies 35 and 62), February 2017 – December 3, 2026. "% a year" is at 10$\times$ leverage, compounded. \label{tab:costs}

![Sharpe ratio of night + day and of the night alone, filled at 3:50, before costs and under three assumptions about the spread paid.](figures/fig_costs.pdf){#fig:costs width=62%}

After costs the order flips (Table \ref{tab:costs}, Figure \ref{fig:costs}). Paying the effective spread, the night alone keeps 2.50 (fast) or 2.18 (worked), about 28% and 22% a year at 10$\times$. Night plus day falls to 1.52. Adding the day arm after costs lowers the Sharpe ratio by 0.98 ($-1.59$ to $-0.45$), which is certain.

The reason is simple. The day arm adds 1.25 bps a day before costs and 1.32 bps a day of spreads. Its trades happen in the morning, when the effective half-spread the book pays is about twice that at 3:50 (1.57 against 0.75 bps, weighted by position; study 35). Nothing is left, but its risk stays. On its own the day arm loses money after spreads.

**The night arm in more detail.**
- Trading only in the closing and opening auctions, which pay no spread, gives 1.63 (0.72 to 2.52).
- Paying the full quoted spread wipes everything out.
- The fast book breaks even at 0.81¢ a share and the worked book at 0.74¢.
- After the spread, the worked book is weaker from 2024 on: 1.13, against 2.64 before.
- TDA's edge over PCA alone also shrinks after costs: +0.25 ($-0.08$ to 0.52) in night plus day, and +0.02 ($-0.29$ to 0.31) at night with the worked fill. Neither is certain.

The honest summary: before costs both arms are strong; after rough costs only the night arm clearly survives, and only real trading would settle the question.

# Rings: one-dimensional structure {#sec:rings}

H0 describes clumps. The next level, H1, describes *rings*: loops of links in $\mathrm{VR}_\varepsilon$ that enclose a hole.

\begin{definition}[Birth and closing links]
In the Vietoris--Rips filtration every birth and death value of H1 is the length of one link. A ring is \emph{born} when a link closes a loop that no triangles fill; this \emph{birth link} is the loop's longest, that is, its least correlated, link. It \emph{dies} when the last triangle filling the hole appears; the link that completes that triangle, a link across the loop, is the \emph{closing link}.
\end{definition}

A triangle $\{i,j,k\}$ enters $\mathrm{VR}_\varepsilon$ at $\max(d_{ij},d_{jk},d_{ik})$, the moment its last link does. So a loop of three stocks is filled as soon as it exists, and a ring needs at least four stocks. When no two distances are equal, the birth and closing links are unique pairs. A loop drawn through a ring is not unique: two drawings share 74% of their stocks (study 43). We compute H1 with Ripser [@bauer2021; @tralie2018].

**Rings are real.** A ring counts as significant if it lives longer than every ring in 20 scrambled copies of the data that keep each stock's link to SPY and to its sector (study 38). This is a market-plus-sectors world, refreshed every 21 days.
- There are about 3 significant rings a day (2.8; none on 8% of days), with about 20 stocks on them.
- They are loose loops: a median of 8 stocks, through 5 groups and 3 sectors.
- The set of ring stocks overlaps 75% from one day to the next and 30% a month apart.
- On December 3, 2026, the real stocks show 104 small rings, the longest living 0.13. When each history is shuffled in time, the longest lives 0.07 (Figure \ref{fig:persistence}c,d).
- The same picture holds on the other 303 stocks and on all 503 (study 57).

![(a) A real six-stock ring across three sectors on April 10, 2025; numbers are correlations of market-removed returns over the past year. The orange birth link (MRNA–PFE) closes the loop; the dashed closing link (ADI–PFE) fills it in. (b) Two ring return effects found on the 200 stocks and checked once on 303 new stocks.](figures/fig_ring.pdf){#fig:ring}

**How a ring closes matters.** Figure \ref{fig:ring}a shows a real ring from April 10, 2025: Moderna, Analog Devices, TE Connectivity, Illinois Tool Works, Johnson & Johnson and Pfizer, from three sectors.
- Links appear from the most correlated pair down. The weakest link of the loop, MRNA–PFE at correlation 0.31, arrives last and closes it: the ring is born.
- Later, a pair across the loop, ADI–PFE at 0.12, fills it: the ring dies.

The closing link is what makes a ring testable. It names one specific pair, two stocks that so far were connected only the long way round the loop. If rings carry information for trading, those stocks should behave differently from ordinary pairs. Over calendar time, rings fade about as often because the pair across comes together (43%) as because a link of the loop weakens (57%). But a closing link does not forecast that its two stocks will come together faster than the 20 most similar ordinary pairs: $-0.007$ ($-0.023$ to 0.012) in correlation (study 54's primary test).

**Ring return effects did not survive new stocks.** Two effects looked real on the 200 stocks (Figure \ref{fig:ring}b).
- *The volume effect on yearly-ring stocks.* For stocks on a long-lived ring, the late-volume effect of Section \ref{sec:volume} was 3.92 bps stronger (0.78 to 7.21; study 51). This was just short of certain after correcting for six tests, and grew with the ring's persistence (study 53).
- *Closing-link stocks.* Stocks at the ends of a closing link reversed 2.95 bps more at night (1.01 to 5.04) and 6.82 more over one day (study 54). That was certain after a four-test correction, though opposite in sign to what was predicted.

Both were then tested exactly once on the 303 new stocks, with the design written down first (studies 55–56). The volume effect on ring stocks came out with the opposite sign: $-3.24$ ($-5.98$ to $-0.49$). The closing-link effect shrank to +1.12 at night and +1.69 over a day, neither certain. Rings also do not improve the hedge. Leaving ring stocks out of the TDA half changes the book by $-0.09$ ($-0.24$ to 0.06; study 38). Nor do they improve a forecast of hedge error (study 43) or the timing of failed nights (studies 45–46).

So the shape itself, groups and rings, looks the same on new stocks, but the ring return effects do not. We treat them as chance findings among the many ideas tried on the 200 stocks. With 200 stocks there are also few rings a day, which makes ring-level tests noisy. This is why the trading book uses only H0.

# Discussion: what TDA adds {#sec:discussion}

Table \ref{tab:score} collects the comparisons that bear on topology, each against a plain competitor.

| Comparison | Gain in Sharpe (95% interval) | Verdict |
|:---------------------------------------------------|-----------------------------:|:-------------|
| TDA + PCA vs PCA alone, night + day | +0.59 (0.28 to 0.92) | clear |
| …the same, after the effective spread | +0.25 ($-0.08$ to 0.52) | not certain |
| TDA groups vs sectors (night) | +1.64 (1.05 to 2.20) | clear |
| Persistence vs one cut of the same tree (night) | +1.93 (1.16 to 2.75) | clear |
| TDA + PCA vs PCA alone (night) | +0.36 (0.02 to 0.67) | just certain |
| TDA groups vs plain clustering (night) | +0.31 ($-0.30$ to 0.90) | not certain |
| Fitted per-stock peers + PCA vs the book (night) | $-0.07$ ($-0.33$ to 0.20) | tie |

Table: What TDA adds, fast timing. Hedges were compared on the night arm, where they were built; the day arm was run with TDA + PCA, PCA alone and TDA alone. \label{tab:score}

The fair reading:
- Topology is a good, principled way to find peers from returns alone, without being told the industries.
- Persistence is what makes it work: the same tree read at one height is a poor hedge.
- Its groups complement principal components, most clearly when the night and day arms are combined.
- It is not magic. Plain correlation clustering cut to the same coverage, and peers fitted to each stock, come close or tie.
- The one-dimensional features, rings, describe the market but did not predict returns.

**Limitations.**
1. *Costs are rough.* Spreads are sampled on every fifth day and applied as quarterly medians. There is no model of market impact for a \$100M book, and no order was ever placed.
2. *Earnings dates.* The headline leaves out reporters using SEC filing times, which are only known afterwards. With a realistic calendar the worked Sharpe ratio is about 4.6–4.7 (Appendix \ref{app:earnings}).
3. *The stock list has hindsight.* The 200 are today's largest stocks, so the list favours companies that grew. A list chosen without hindsight is part of the next test.
4. *Data reuse.* The years before November 10, 2026 were examined in over 60 studies. Intervals do not cover choosing among versions. The 17 unseen sessions are too few to confirm anything, and the settings were fixed before 2024, but much of the design was learned on the same data.
5. *Fills.* The fast fill at the 3:50 price is optimistic for this size, which is why the worked fill and the auction-only version are reported.
6. *A new market.* Since 2023 the reversal has happened mostly between 3:50 and about 4:30 pm, while the opening auction gives back about 1 bp (study 36). Overnight exchange sessions, which began on December 6, 2026, may change both.

# Conclusion and next steps {#sec:conclusion}

A small part of each late-day move comes back overnight, and a carefully hedged book harvests it: before costs, every year from 2017 to 2026 was positive. Topology's job is the hedge. Turning stocks into points and reading the persistent clumps of their network finds peers far better than sectors or a single cut of the same tree. Together with principal components it gives the best book, especially once a morning arm is added. Rough costs cut the result substantially and remove the morning arm's value, so the book to carry forward is the night arm.

December 3, 2026 is a natural stopping point. The next steps, for January:
1. Freeze the rules in writing before any data after December 6 is seen.
2. Measure whether the overnight reversal survives overnight trading.
3. Run the frozen book forward, with the auction-only version beside it.
4. Run fitted per-stock peers side by side with the TDA groups, on a stock list chosen without hindsight.

::: {#refs}
:::

\appendix

# Notation {#app:notation}

| Symbol | Meaning |
|:-----------------------|:---------------------------------------------------------------------------|
| $r_{i,t}$, $m_t$ | daily log return of stock $i$ and of SPY on day $t$ |
| $\beta_i$, $u_{i,s}$ | slope on SPY and leftover in the market model \eqref{eq:market}, past 252 days |
| $z_{i,s}$, $\rho_{ij}$, $d_{ij}$ | standardized leftovers, their correlation and distance \eqref{eq:geometry} |
| $\ell_{ik}$ | loading of stock $i$ on principal factor $k$ \eqref{eq:loadings} |
| $\hat\sigma_i$ | standard deviation of $r_{i,\cdot}$ over the past 252 days |
| $x_{i,t}$, $y_{i,t}$ | night (3:50) and day (10:00) signals \eqref{eq:signal}, \eqref{eq:day} |
| $q_i$ | centred rank \eqref{eq:rank} |
| $X$, $W$, $e$ | exposures, weights and leftover of the regression \eqref{eq:wls} |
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
| PCA | singular value decomposition of standardized leftovers; $K=\min(15,\lfloor n/3\rfloor)$ factors |
| Signal | $\ln(P^{3{:}50}/\mathrm{VWAP}_{9{:}30-3{:}50})$, centred ranks |
| Weights | $m/\hat\sigma^2$, $\hat\sigma$ floored at $10^{-4}$ a day |
| Exclusions | earnings filed after 3:50 and before the next open; nights with splits, spin-offs or special dividends |
| Exit | the listing exchange's official opening-auction price (the daily bar's open where no auction print was found) |
| Day arm | signal at 10:00, entry 10:00–10:30 average, exit 3:50; scaled by \eqref{eq:combine} with 126-day risk |
| Intervals | circular block bootstrap, 60-day blocks, seed 0; 1,000 re-runs for a Sharpe ratio, 2,000 for a gap |
| Costs | quarter-median half-spreads sampled every 5th day at 10:00, 10:15, 10:30, 3:45, 3:50; SEC fee 0.206 bps of sales |
| Topology | Ripser for H0 and H1 [@bauer2021; @tralie2018]; significant rings beat 20 market-plus-sectors scrambles |

# The full hedge comparison {#app:hedges}

| Hedge (each stock bet against…) | Fast Sharpe | % a year at 10$\times$ | Worked Sharpe |
|:---------------------------------------------------|--------------:|---------------:|--------------:|
| The market only (TDA's stocks) | 1.22 | 32% | 1.20 |
| The H0 tree cut at one height | 2.22 | 45% | 2.09 |
| Sectors (TDA's stocks) | 2.51 | 51% | 2.25 |
| Plain clustering, cut to group as many stocks as TDA | 3.84 | 52% | 3.64 |
| Plain clustering, 100 groups | 3.85 | 52% | 3.66 |
| **TDA groups** (H0 tree, persistence selection) | **4.15** | 53% | **3.85** |
| Fitted per-stock peers (each stock's 10 nearest) | 4.66 | 55% | 4.45 |
| …the same, on TDA's stocks only | 4.40 | 54% | 4.19 |
| PCA, 15 factors | 4.56 | 63% | 4.54 |
| Plain clustering + PCA, 50/50 | 4.69 | 61% | 4.57 |
| Per-stock peers + PCA, 50/50 | 4.85 | 62% | 4.74 |
| …per-stock peers on TDA's stocks + PCA | 4.93 | 62% | 4.80 |
| **TDA groups + PCA, 50/50 (the book)** | **4.92** | 62% | **4.73** |

Table: Every hedge with the same bet, timing and weights (late-volume weight included), February 2017 – December 3, 2026, before costs. \label{tab:allhedges}

# Knowing earnings dates in advance {#app:earnings}

| Earnings calendar | Reporters caught | Stock-nights left out | Fast | Worked | Worked, after the effective spread |
|:-----------------------------------|-----------:|-----------:|--------:|---------:|----------------:|
| SEC filing times (known only afterwards; the headline) | 100% | 1.6% | 4.92 | 4.73 | 2.18 |
| Last year's night, $\pm1$ trading day | 63% | 4.8% | 4.42 | 4.15 | 1.93 |
| Last year's night, $\pm5$ trading days | 92% | 17% | 4.41 | 4.11 | 1.90 |
| None: reporters kept | 0% | 0% | 3.76 | 3.53 | 1.58 |

Table: The night book under different earnings calendars. \label{tab:earnings}

Last year's dates ($\pm1$ day) miss 2,775 held stock-nights. Of these, 89% are reports that moved by up to 14 days from last year's date (a median of 6). Those are dates an earnings calendar would show. Skipping the moved reports too gives 4.61 worked, so the realistic figure is about 4.6–4.7.

# The other 303 S&P 500 stocks {#app:rest}

The other 303 stocks of the S&P 500 were downloaded after the book was designed and used only to check claims, each test fixed before looking.

| Claim | The 200 (the book) | The 303 (check) | Held? |
|:---------------------------------|------------------------:|--------------------------:|:-----------|
| The reversal, night book (fast) | 1.94 bps a day (Sharpe 4.92) | 2.00 bps a day (Sharpe 5.73) | yes |
| Crowded last hour, bigger reversal | +1.30 | +1.86 | yes |
| TDA + PCA vs PCA alone, night | +0.36 | +0.13, not certain | smaller |
| Volume effect on yearly-ring stocks | +3.92 | $-3.24$ | no |
| Closing-link stocks reverse more (night) | +2.95 | +1.12, not certain | no |

Table: Claims made on the 200 stocks, checked on 303 others. The 303 book's higher Sharpe ratio comes from having more stocks; its return per dollar is about the same. \label{tab:rest}

On the 303, fitted per-stock peers on TDA's stocks + PCA beat the book by +0.39 (0.13 to 0.72, two-test interval). This is the one place where the plain competitor wins clearly. The 303 are a research sample, kept separate from the trading book. A realistic trading book will likely stay at about 200 stocks or fewer, for operational reasons.

# What did not work {#app:failed}

- **Ring totals as features** (studies 7–8). Total ring lifetime mostly mirrors the market's average correlation ($-0.79$) and did not time trades.
- **One-dimensional barcodes of a price path** (studies 13–14). Their total length is exactly the distance travelled minus the range: nothing new.
- **Machine learning beyond the late-day effect** (study 9). Forecasts added nothing for these large, liquid stocks.
- **Shape-based trade timing** (study 27).
- **Abnormal volume as a weight** (study 48). The book got worse: $-0.33$ ($-0.50$ to $-0.18$).
- **Late moves that stand out among their peers, measured by persistence** (study 47). Weighting by prominence gives $-0.10$ ($-0.23$ to 0.02). A plain "did any close peer move further?" picks the same stocks.
- **Rings in the hedge, in a hedge-error forecast, or in the timing of failed nights** (studies 38, 43, 45–46).
- **Candidates for the forward test, not part of the book.**
  - Sizing up on quarterly index-expiry days, when the reversal is about three times as strong: +0.11, not certain (study 40).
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

All results are before fees unless marked, and no order was ever placed.
