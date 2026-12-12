// Builds TDA_equity_talk.pptx for the December 4, 2026 talk.
// Numbers: equity/RESULTS.md (studies 22-35) and figures/data.json (make_figures.py).
//   cd presentation && node build_deck.js
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const D = JSON.parse(fs.readFileSync(__dirname + "/figures/data.json", "utf8"));
const S = JSON.parse(fs.readFileSync(__dirname + "/figures/data_story.json", "utf8"));
const HP = JSON.parse(fs.readFileSync(__dirname + "/figures/hedge_pct.json", "utf8"));   // make_story_figures.py

const INK = "222222", MUTED = "6B6B6B", TEAL = "0F766E", BLUE = "257DE0", ORANGE = "F47230",
  GREY = "A8A8A8", TILE = "F2F5F5", DARK = "15302E", WHITE = "FFFFFF";
const FIG = __dirname + "/figures/";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";                       // 13.333 x 7.5 in
pres.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };
pres.title = "Using TDA to enhance a factor‑neutral long‑short strategy";

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: WHITE },
  objects: [
    { placeholder: { options: { name: "kicker", type: "body", x: 0.6, y: 0.28, w: 8, h: 0.35, fontSize: 13, bold: true, color: TEAL, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.6, w: 12.1, h: 0.75, fontSize: 32, bold: true, color: INK, margin: 0, valign: "top", align: "left" }, text: "" } },
  ],
  slideNumber: { x: 12.35, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color: "8A8A8A" },
});
pres.defineSlideMaster({ title: "DARK", background: { color: DARK }, objects: [] });

// ---------- helpers
const T = (o) => Object.assign({ isTextBox: true, fontFace: "Calibri", color: INK, margin: 0, valign: "top" }, o);
function content(section, kicker, title) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(kicker, { placeholder: "kicker" });
  s.addText(title, { placeholder: "title", align: "left" });
  return s;
}
function caption(s, text, y = 6.9) {
  // fine print removed from slides (Dec 4): keep the text in the speaker notes instead
  s.addNotes("[Fine print] " + text + "\n\n");
}
function tile(s, x, y, w, h, name) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: TILE }, line: { color: TILE }, rectRadius: 0.08, objectName: name });
}
function line(s, text, y, opts = {}) {
  s.addText(text, T(Object.assign({ x: 0.6, y, w: 12.1, h: 0.5, fontSize: 20 }, opts)));
}
function numberDot(s, x, y, n, color = TEAL) {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.42, h: 0.42, fill: { color }, line: { color } });
  s.addText(String(n), T({ x, y, w: 0.42, h: 0.42, fontSize: 16, bold: true, color: WHITE, align: "center", valign: "middle" }));
}
const AX = { catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 12, valAxisLabelFontSize: 12,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", valGridLine: { color: "E6E6E6", size: 0.75 },
  catGridLine: { style: "none" }, catAxisLineColor: "BFBFBF", valAxisLineShow: false };
const f1 = (x) => x.toFixed(1), f2 = (x) => x.toFixed(2);

// =====================================================================================================
// 1. Title
pres.addSection({ title: "Opening" });
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Opening" });
  s.addText("Using TDA to enhance a factor‑neutral long‑short strategy",
    T({ x: 0.9, y: 2.2, w: 11.3, h: 1.9, fontSize: 40, bold: true, color: WHITE, valign: "bottom" }));
  s.addText("Topological data analysis on 200 US stocks, 2016–2026", T({ x: 0.9, y: 4.35, w: 11, h: 0.5, fontSize: 22, color: "CFE3E1" }));
  s.addText("TDA Research  ·  December 4, 2026", T({ x: 0.9, y: 6.4, w: 8, h: 0.4, fontSize: 16, color: "9FC1BE" }));
  s.addNotes("The question for today: we take a standard long-short strategy that bets against short-term moves while staying neutral to the market and to common factors, and ask whether topology can make it better. We turned 200 stocks into a shape. Does that shape help? " +
    "Short answer: yes, as a hedge. The money comes from a plain pattern, and topology helps decide what to bet it against. " +
    "Plan: a two-minute market primer, the shape, how the strategy evolved from a noisy daily reversal to a late-day one, the final strategy step by step, then what's next.");
}

// 2. Stocks move together
pres.addSection({ title: "The market" });
{
  const s = content("The market", "THE BASICS", "Stocks mostly move together");
  const t = D.together;
  s.addChart(pres.charts.LINE, [
    { name: "Mastercard (MA)", labels: t.dates, values: t.MA },
    { name: "Visa (V)", labels: t.dates, values: t.V },
  ], Object.assign({ x: 0.5, y: 1.45, w: 7.9, h: 5.3, chartColors: [BLUE, ORANGE], lineSize: 2.5, lineDataSymbol: "none",
    showLegend: true, legendPos: "t", legendFontSize: 14, legendFontFace: "+mn-lt", legendColor: INK,
    catAxisLabelFrequency: 10, valAxisMinVal: 80, valAxisMaxVal: 130, valAxisMajorUnit: 10,
    showValAxisTitle: true, valAxisTitle: "Price, start = 100", valAxisTitleFontSize: 12, valAxisTitleColor: MUTED }, AX));
  const tiles = [["Buy", "profit if it rises"], ["Sell short", "profit if it falls"], ["Hedge", "do both, so shared moves cancel"]];
  tiles.forEach(([h, b], i) => {
    const y = 1.9 + i * 1.5;
    tile(s, 8.75, y, 4.0, 1.25, "tile" + i);
    s.addText(h, T({ x: 8.95, y: y + 0.18, w: 3.6, h: 0.4, fontSize: 20, bold: true, color: TEAL }));
    s.addText(b, T({ x: 8.95, y: y + 0.65, w: 3.6, h: 0.45, fontSize: 16, color: "444444" }));
  });
  s.addNotes(`Two credit-card networks, Mastercard and Visa, over the last year. Their daily moves correlate ${f2(t.corr_MA_V)}. ` +
    "Three words we'll use: buying, short selling (betting on a fall), and hedging: holding both so the shared moves cancel. If I buy Visa and short Mastercard, a day when both rise 1% costs me nothing. One basis point is 0.01%.");
}

// 2b. Sharpe ratio
{
  const s = content("The market", "THE BASICS", "How we score a strategy: the Sharpe ratio");
  const Q = S.intuition.sharpe_demo;
  Q.labels = Q.labels.map((_, k) => String(Math.round((k * 5) / 252)));
  s.addChart(pres.charts.LINE, [
    { name: `Smooth: Sharpe ${f1(Q.sharpe_smooth)}`, labels: Q.labels, values: Q.smooth },
    { name: `Bumpy: Sharpe ${f1(Q.sharpe_bumpy)}`, labels: Q.labels, values: Q.bumpy },
  ], Object.assign({ x: 0.5, y: 1.45, w: 7.9, h: 5.3, chartColors: [TEAL, GREY], lineSize: 2, lineDataSymbol: "none",
    showLegend: true, legendPos: "t", legendFontSize: 14, legendFontFace: "+mn-lt", legendColor: INK,
    catAxisLabelFrequency: 50, catAxisMajorTickMark: "none", valAxisMajorUnit: 10,
    showCatAxisTitle: true, catAxisTitle: "Years", catAxisTitleFontSize: 12, catAxisTitleColor: MUTED,
    showValAxisTitle: true, valAxisTitle: "Total return, %", valAxisTitleFontSize: 12, valAxisTitleColor: MUTED }, AX));
  s.addText([{ text: "Sharpe =", options: { breakLine: true } }, { text: "yearly return ÷ yearly swings" }],
    T({ x: 8.8, y: 1.9, w: 4.0, h: 1.1, fontSize: 22, bold: true, color: TEAL }));
  s.addText([{ text: "Both lines earn 10% a year.", options: { breakLine: true } }, { text: "Only the ride differs." }],
    T({ x: 8.8, y: 3.4, w: 4.0, h: 1.0, fontSize: 18 }));
  s.addText([{ text: "S&P 500:  ", options: { color: "444444" } }, { text: f1(D.spy_sharpe), options: { bold: true } }],
    T({ x: 8.8, y: 4.8, w: 4.0, h: 0.5, fontSize: 18 }));
  s.addNotes("Before any results, how we score them. The Sharpe ratio is the yearly return divided by the yearly volatility, the size of the ups and downs. " +
    "These two made-up strategies both make 10% a year. The teal one gets there smoothly, the grey one with big swings. Same return, four times the Sharpe. " +
    "Why not just compare returns? With leverage you can double both return and risk, so return alone can be dialled up. The Sharpe ratio doesn't change with leverage: it measures the quality of the idea. " +
    "That's why every Sharpe in this talk comes with the yearly % gain at our leverage, 10 times. " +
    "For reference: the S&P 500 had a Sharpe of about 0.9 over our period. Published reversal strategies make 1 to 2 after costs. Above 2 before costs is unusual.");
}

// 3. Regression: one stock's move split into three parts
{
  const s = content("The market", "THE BASICS", "Regression splits a stock's move into parts");
  const R = S.intuition.aapl_reg, A = S.intuition.aapl_day;
  s.addImage({ path: FIG + "aapl_regression.png", x: 0.5, y: 1.5, w: 4.9, h: 4.2, altText: "Apple vs SPY daily returns with regression line" });
  s.addText("One dot per day, past year", T({ x: 0.6, y: 5.8, w: 4.8, h: 0.4, fontSize: 15, color: "444444", align: "center" }));
  const x0 = 5.8, y0 = 2.2;
  s.addText(`Apple, ${A.date}`, T({ x: x0, y: y0 - 0.6, w: 7.0, h: 0.4, fontSize: 18, bold: true }));
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x0, y: y0, w: 1.5, h: 1.3, fill: { color: DARK }, line: { color: DARK }, rectRadius: 0.08 });
  s.addText([{ text: `+${f1(A.ret)}%`, options: { bold: true, fontSize: 26, breakLine: true } }, { text: "its move", options: { fontSize: 13 } }],
    T({ x: x0, y: y0, w: 1.5, h: 1.3, color: WHITE, align: "center", valign: "middle" }));
  s.addText("=", T({ x: x0 + 1.5, y: y0, w: 0.4, h: 1.3, fontSize: 28, bold: true, align: "center", valign: "middle" }));
  const parts = [[`+${f1(A.market)}%`, "Market", GREY], [`+${f1(A.factors)}%`, "Hidden factors", BLUE], [`+${f1(A.own)}%`, "Own part", TEAL]];
  parts.forEach(([v, name, c], i) => {
    const x = x0 + 1.9 + i * 1.75;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: y0, w: 1.45, h: 1.3, fill: { color: c }, line: { color: c }, rectRadius: 0.08 });
    s.addText([{ text: v, options: { bold: true, fontSize: 24, breakLine: true } }, { text: name, options: { fontSize: 13 } }],
      T({ x, y: y0, w: 1.45, h: 1.3, color: WHITE, align: "center", valign: "middle" }));
    if (i < 2) s.addText("+", T({ x: x + 1.45, y: y0, w: 0.3, h: 1.3, fontSize: 24, bold: true, align: "center", valign: "middle" }));
  });
  s.addText("shared with other stocks", T({ x: x0 + 1.9, y: y0 + 1.4, w: 3.2, h: 0.35, fontSize: 13, color: MUTED, align: "center" }));
  s.addShape(pres.shapes.LINE, { x: x0 + 1.95, y: y0 + 1.4, w: 3.1, h: 0, line: { color: "BFBFBF", width: 1.5 } });
  s.addText([{ text: "Hedge", options: { bold: true, color: TEAL } }, { text: " the shared parts. " },
    { text: "Bet", options: { bold: true, color: TEAL } }, { text: " on the own part." }],
    T({ x: x0, y: 4.6, w: 7.0, h: 0.6, fontSize: 22 }));
  s.addNotes("Why do stocks move together? Start with a regression. Each dot is one day: SPY's return across, Apple's up. " +
    `The fitted slope, beta, is ${f2(R.beta)}: on a day SPY rises 1%, Apple tends to rise about ${f2(R.beta)}%. ` +
    `Now one real day, ${A.date}. Apple rose ${f1(A.ret)}%. The market explains only ${f1(A.market)}%: beta times SPY's ${f1(A.spy)}%. ` +
    `Another ${f1(A.factors)}% is shared with similar stocks: hidden drivers like the tech cycle, which we estimate the same way, a regression with 15 columns (PCA factors) instead of one. ` +
    `What's left, ${f1(A.own)}%, is Apple's own part. ` +
    "That split is the core assumption of this talk. The strategy hedges away the shared parts and bets only on the own part. The better we capture the shared parts, the cleaner the bet.");
}

// 4. Groups after removing SPY
{
  const s = content("The market", "THE BASICS", "Remove the market: stocks still move in groups");
  const G = S.intuition.group_corr;
  s.addImage({ path: FIG + "group_lines.png", x: 0.4, y: 1.6, w: 12.5, h: 3.5, altText: "Cumulative returns after removing SPY, by group" });
  line(s, [{ text: "Same group: ", options: { bold: true, color: TEAL } }, { text: `correlation ${f1(Math.min(G["Big banks"], G["Oil refiners"], G["Chip equipment"]))}–${f1(Math.max(G["Big banks"], G["Oil refiners"], G["Chip equipment"]))}      ` },
    { text: "Different groups: ", options: { bold: true, color: "9A9A9A" } }, { text: `${f2(G["One from each group"])}` }], 5.5, { fontSize: 22, align: "center" });
  line(s, "These groups are the hidden drivers. TDA finds them from prices alone.", 6.15, { fontSize: 18, align: "center", color: "444444" });
  s.addNotes("Now remove the market from every stock: subtract beta times SPY, the regression from the last slide, and add up what's left over the past year. " +
    `Within each group the leftover lines still move together: refiners ${f2(G["Oil refiners"])}, big banks ${f2(G["Big banks"])}, chip equipment ${f2(G["Chip equipment"])}. ` +
    `Take one stock from each group and the lines have nothing to do with each other: ${f2(G["One from each group"])}. ` +
    "So after the market there's still structure, and it comes in groups. If we can find the groups from prices alone, we can hedge each stock against its own group. That's the job we give topology.");
}

// 4b. Data and assumptions
{
  const s = content("The market", "THE BASICS", "Data and assumptions");
  const cols = [
    ["Data", ["200 largest US stocks + SPY", "Daily prices 2016–2026", "Intraday prices from 2017", "Earnings dates (SEC filings)"]],
    ["Assumptions", ["Before fees, trades at mid price", "Only past data used each day", "Designed on 2017–2023, checked on 2024–2026", "Stock list uses hindsight"]],
  ];
  cols.forEach(([head, items], k) => {
    const x = 0.6 + k * 6.2;
    tile(s, x, 1.7, 5.9, 4.4, "col" + k);
    s.addText(head, T({ x: x + 0.35, y: 1.95, w: 5.3, h: 0.5, fontSize: 24, bold: true, color: TEAL }));
    s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
      T({ x: x + 0.35, y: 2.7, w: 5.3, h: 3.2, fontSize: 20, paraSpaceAfter: 14 }));
  });
  s.addNotes("Where the numbers come from. Two hundred large US stocks plus SPY; daily prices back to January 2016 and intraday prices every 10 to 30 minutes from 2017, last traded price on all US exchanges. Earnings release times from SEC filings. " +
    "Bid and ask quotes at 3:50 on every 5th day let us check costs. " +
    "All results are before fees, with trades at the midpoint of bid and ask. Each day uses only the past 252 trading days. " +
    "We designed on 2017–2023 and checked on 2024 to November 9, 2026; the 12 days after that were never looked at during research. " +
    "Uncertainty intervals come from resampling 60-day blocks. One honest limitation: the stock list is today's largest companies, which uses hindsight.");
}

// 5. Stocks as a shape
pres.addSection({ title: "What we learned" });
{
  const s = content("What we learned", "THE SHAPE", "Turning 200 stocks into a shape");
  s.addText([
    { text: "ρ", options: { bold: true } }, { text: " = correlation of daily moves (market removed, past 252 days)   →   " },
    { text: "d = √(2(1 − ρ))", options: { bold: true } }, { text: "   →   H0 tree" }],
    T({ x: 0.6, y: 1.5, w: 12.1, h: 0.45, fontSize: 17, fontFace: "Cambria Math" }));
  s.addImage({ path: FIG + "h0_tree.png", x: 0.6, y: 2.1, w: 12.1, h: 4.28, altText: "H0 tree of 30 stocks with persistent groups" });
  line(s, [{ text: "Teal", options: { bold: true, color: TEAL } }, { text: " = a persistent group   ·   " },
    { text: "grey", options: { bold: true, color: "9A9A9A" } }, { text: " = no close peer   ·   all 200 stocks: ~45 groups" }], 6.45, { fontSize: 16 });
  s.addNotes("Each stock is a point. The distance between two stocks comes from how correlated their daily moves were over the past year, after removing the market. " +
    "H0 tracks how these points join into clumps as we raise a distance threshold; this tree is that merge history, which is single-linkage clustering. " +
    "We read it by persistence, as HDBSCAN does: a branch is a group if it survives a long range of thresholds before merging. " +
    "What comes out is sensible: oil refiners, oil producers, chip equipment, utilities, Mastercard and Visa, the big banks. " +
    "Some stocks, like Apple, Microsoft and Tesla, have no close peer, and we leave them ungrouped. That 'no peer' flag turns out to matter.");
}


// 5b. Persistence diagram
{
  const s = content("What we learned", "THE SHAPE", "Persistence diagram: real groups merge early");
  const P = S.persistence;
  s.addImage({ path: FIG + "persistence.png", x: 0.9, y: 1.45, w: 11.5, h: 4.5, altText: "Persistence diagrams, real versus scrambled stocks" });
  line(s, [{ text: "H0 (teal): ", options: { bold: true, color: TEAL } }, { text: `real stocks merge from ${f2(P.real.h0_min_death)}; scrambled, nothing before ${f2(P.scrambled.h0_min_death)}.   ` },
    { text: "H1 (orange): ", options: { bold: true, color: ORANGE } }, { text: "rings die at once." }], 6.15, { fontSize: 17, align: "center" });
  s.addNotes("This is the standard topology picture, the persistence diagram, for all 200 stocks on November 9, 2026. As the distance threshold rises, each dot records something being born and dying. " +
    "Teal dots are H0: every stock starts as its own clump at zero, and dies when it merges into another clump. On the right we shuffle each stock's days independently, which keeps each stock's volatility but destroys its links to other stocks. " +
    `In that noise world, everything merges at about the same distance, around 1.3. In the real data, merges are spread out, and some are very early: Google's two share classes at ${f2(P.real.h0_min_death)}, then the two big railroads. ${P.real.h0_below_1} of 199 merges happen below 1.0. Those early merges are the tight peer groups. ` +
    "Orange dots are H1, rings. They sit right on the diagonal in both pictures: rings appear and fill in almost immediately, which is why ring features never became a signal.");
}

// 6. What did not work
{
  const s = content("What we learned", "WHAT WE TRIED", "What did not work");
  const cards = [
    ["Rings (H1)", "Only tracked how correlated the whole market was"],
    ["1D barcodes of a price path", "Equal distance travelled − range. No forecasting gain"],
    ["Machine learning", "Ridge, boosted trees, neural net: found only the late-day effect a one-line rule finds"],
    ["Shape to time trades", "Did not help decide when or how much to trade"],
  ];
  cards.forEach(([h, b], i) => {
    const x = 0.6 + (i % 2) * 6.2, y = 1.7 + Math.floor(i / 2) * 2.0;
    tile(s, x, y, 5.9, 1.75, "card" + i);
    s.addText("✕", T({ x: x + 0.3, y: y + 0.28, w: 0.5, h: 0.5, fontSize: 24, bold: true, color: ORANGE }));
    s.addText(h, T({ x: x + 0.9, y: y + 0.3, w: 4.8, h: 0.45, fontSize: 21, bold: true }));
    s.addText(b, T({ x: x + 0.9, y: y + 0.85, w: 4.8, h: 0.8, fontSize: 16, color: "444444" }));
  });
  line(s, [{ text: "What held up: ", options: { bold: true, color: TEAL } }, { text: "the H0 groups, used as a hedge." }], 5.9, { fontSize: 22 });
  s.addNotes("Briefly, what didn't work. Every time, we compared the topological measure with a plain measure of the same thing. " +
    "Ring features, H1, mostly tracked the market's average correlation. " +
    "The 1D barcode of a single price path, from the topological attention paper, turned out to equal a simple quantity exactly: distance travelled minus range. Adding it to forecasters, on daily or 5-minute paths, added nothing. " +
    "Machine learning with 39 plain features: ridge regression, boosted trees and a small neural network. They doubled the Sharpe on paper, but only because they found the late-day reversal; a one-line rule does as well, and once we removed the closing price from the features they fell back. " +
    "Using shape summaries to decide when to trade added nothing. What survived is the H0 groups as a map of who moves with whom, used as a hedge.");
}

// 6b. Where we started: the daily reversal, close to close (study 4)
{
  const s = content("What we learned", "HOW THE STRATEGY EVOLVED", "Where we started: bet against today's move");
  const A = S.daily_start;
  const names = ["TDA peer groups", "Plain fine groups", "Sectors", "Market only"];
  const lab = (k) => `${k}: Sharpe ${f1(A.sharpe[k])}, ${A.pct_yr_10x[k].toFixed(0)}%/yr`;
  s.addChart(pres.charts.LINE, names.map((k) => ({ name: lab(k), labels: A.dates, values: A[k].map((v) => +(v * 10).toFixed(1)) })),
    Object.assign({ x: 0.5, y: 1.45, w: 8.6, h: 5.3, chartColors: [TEAL, BLUE, ORANGE, GREY], lineSize: 2, lineDataSymbol: "none",
      showLegend: true, legendPos: "t", legendFontSize: 12, legendFontFace: "+mn-lt", legendColor: INK,
      catAxisLabelFrequency: 52, catAxisMajorTickMark: "none", valAxisMajorUnit: 50,
      showValAxisTitle: true, valAxisTitle: "Total return at 10×, %", valAxisTitleFontSize: 12, valAxisTitleColor: MUTED }, AX));
  const pts = [["Idea", "today's losers vs peers bounce tomorrow"], ["Peer hedge", `Sharpe ${f1(A.sharpe["Market only"])} → ${f1(A.sharpe["TDA peer groups"])}`], ["Problem", "~1 bp a day: less than trading costs"]];
  pts.forEach(([h, b], i) => {
    s.addText(h, T({ x: 9.4, y: 1.8 + i * 1.6, w: 3.4, h: 0.45, fontSize: 20, bold: true, color: TEAL }));
    s.addText(b, T({ x: 9.4, y: 2.3 + i * 1.6, w: 3.4, h: 0.8, fontSize: 17 }));
  });
  s.addNotes("This is where the strategy started. The textbook short-term reversal: stocks that fell most today, compared with their peers, bounce a bit tomorrow. Buy them, short the winners, hold one day, trading at the close. " +
    `Same bet, hedged four ways, shown at 10 times leverage. Hedged only against the market, Sharpe ${f1(A.sharpe["Market only"])}, ${A.pct_yr_10x["Market only"].toFixed(0)}% a year but with big swings: the worst fall was ${Math.abs(A.max_dd_pct["Market only"] * 10).toFixed(0)}% at this leverage. Industry sectors barely help. ` +
    `Hedging against tight peer groups, either TDA groups or a fine plain clustering, more than doubles the Sharpe to ${f1(A.sharpe["TDA peer groups"])}. So the hedge mattered from day one. ` +
    "But the edge is about one basis point a day, less than it costs to trade. The question became: which part of the day's move actually reverses? (Study 4; 2017 to Nov 9, 2026; before fees.)");
}

// 6c. Zooming in
{
  const s = content("What we learned", "HOW THE STRATEGY EVOLVED", "Zooming in: the late-day move is what reverses");
  const V = S.daily_vs_late;
  s.addChart(pres.charts.LINE, [
    { name: `Late-day move: Sharpe ${f1(V.sharpe.late)}, ${V.pct_yr_10x.late.toFixed(0)}%/yr`, labels: V.dates, values: V.late_10x },
    { name: `Whole day's move: Sharpe ${f1(V.sharpe.daily)}, ${V.pct_yr_10x.daily.toFixed(0)}%/yr`, labels: V.dates, values: V.daily_10x },
  ], Object.assign({ x: 0.5, y: 1.45, w: 8.6, h: 5.3, chartColors: [TEAL, GREY], lineSize: 2, lineDataSymbol: "none",
    showLegend: true, legendPos: "t", legendFontSize: 13, legendFontFace: "+mn-lt", legendColor: INK,
    catAxisLabelFrequency: 52, catAxisMajorTickMark: "none", valAxisMajorUnit: 50,
    showValAxisTitle: true, valAxisTitle: "Total return at 10×, %", valAxisTitleFontSize: 12, valAxisTitleColor: MUTED }, AX));
  const pts = [["Split the day", "early part: Sharpe 0.45\nlate part: Sharpe 2.0"], ["Trade it", "signal 3:40, buy 3:50,\nsell next open"], ["Result", "similar return,\nmuch smoother"]];
  pts.forEach(([h, b], i) => {
    s.addText(h, T({ x: 9.4, y: 1.8 + i * 1.6, w: 3.4, h: 0.45, fontSize: 20, bold: true, color: TEAL }));
    s.addText(b, T({ x: 9.4, y: 2.3 + i * 1.6, w: 3.4, h: 0.9, fontSize: 17 }));
  });
  s.addNotes("The next step was to ask which part of the day's move reverses. Splitting each day's move at the day's average traded price: the early part barely reverses, Sharpe about 0.45; the late part, from the average price to the close, has a Sharpe of 2. " +
    "With intraday prices we made it tradable: measure the late move by 3:40, trade at 3:50, sell at the next morning's open, so the signal and the trade never share a price. " +
    `Both books at 10 times leverage with the same TDA hedge. The yearly gain is similar, ${V.pct_yr_10x.daily.toFixed(0)}% against ${V.pct_yr_10x.late.toFixed(0)}%, but the late-day line is far smoother: Sharpe ${f1(V.sharpe.late)} against ${f1(V.sharpe.daily)}. ` +
    "That 2.2 is the 'first version' on the results slides; everything after improves on it. (Studies 4, 9–11; 2017 to Nov 9, 2026; before fees.)");
}

// 3. One trading day
{
  const s = content("What we learned", "HOW THE STRATEGY EVOLVED", "Where the late-day trade sits in the day");
  const y = 3.0;
  s.addShape(pres.shapes.RECTANGLE, { x: 0.9, y, w: 6.6, h: 0.55, fill: { color: "E4ECEB" }, line: { color: "E4ECEB" } });
  s.addShape(pres.shapes.RECTANGLE, { x: 7.5, y, w: 0.6, h: 0.55, fill: { color: "BFD8D5" }, line: { color: "BFD8D5" } });
  s.addShape(pres.shapes.RECTANGLE, { x: 8.1, y, w: 4.3, h: 0.55, fill: { color: "2E3E3D" }, line: { color: "2E3E3D" } });
  s.addText("Trading day: prices move with every trade", T({ x: 1.1, y, w: 6.2, h: 0.55, fontSize: 15, color: "333333", valign: "middle" }));
  s.addText("Overnight: news arrives, little trading", T({ x: 8.3, y, w: 4.0, h: 0.55, fontSize: 15, color: WHITE, valign: "middle" }));
  const marks = [
    [0.9, "9:30", "Open auction", false],
    [7.5, "3:50 pm", "We read the signal and trade", true],
    [8.1, "4:00 pm", "Close auction", false],
    [12.4, "9:30 next day", "We sell everything in the open auction", true],
  ];
  marks.forEach(([x, time, what, ours], i) => {
    const above = i % 2 === 1;
    s.addShape(pres.shapes.LINE, { x, y: above ? y - 0.55 : y + 0.55, w: 0, h: above ? 0.55 : 0.25, line: { color: ours ? TEAL : "8A8A8A", width: 2 } });
    const tx = Math.min(Math.max(x - 1.2, 0.6), 10.3);
    const align = x > 12 ? "right" : x < 1 ? "left" : "center";
    const bx = x > 12 ? 10.3 : x < 1 ? 0.6 : tx;
    s.addText([{ text: time, options: { bold: true, breakLine: true } }, { text: what }],
      T({ x: bx, y: above ? y - 1.45 : y + 0.88, w: 2.4, h: 0.85, fontSize: 14, color: ours ? TEAL : "444444", align, valign: above ? "bottom" : "top" }));
  });
  s.addShape(pres.shapes.LINE, { x: 7.5, y: y + 1.75, w: 4.9, h: 0, line: { color: TEAL, width: 2, beginArrowType: "oval", endArrowType: "triangle" } });
  s.addText("Our position: held from 3:50 pm to the next open", T({ x: 7.5, y: y + 1.85, w: 4.9, h: 0.35, fontSize: 14, color: TEAL, align: "center" }));
  line(s, [{ text: "Size: ", options: { bold: true, color: TEAL } }, { text: "$10M of capital × 10 leverage = $100M of positions, ~190 stocks" }], 5.9);
  s.addNotes("To make the timing concrete. US stocks trade from 9:30 to 4:00. The first and last prices of the day are set in auctions, where everyone's orders are matched at one price. " +
    "Our strategy reads a signal at 3:50, trades, holds overnight, and sells everything in the next morning's opening auction. Nothing is held during the day. " +
    "We assume an institution: ten million dollars of capital at ten times leverage, so 100 million dollars of positions, about 0.4 million per stock. " +
    "Retail trading costs would kill this; institutional costs are fractions of a cent per share.");
}

// 7. The pattern
{
  const s = content("What we learned", "WHAT WE TRIED", "The pattern: late moves partly reverse overnight");
  const P = D.pattern;
  const labels = ["Fell most", "2", "3", "4", "5", "6", "7", "8", "9", "Rose most"];
  s.addChart(pres.charts.BAR, [{ name: "Move by next open vs peers (bps)", labels, values: P.next_open_bps.map((v) => +v.toFixed(2)) }],
    Object.assign({ x: 0.5, y: 1.45, w: 8.3, h: 5.15, barDir: "col", chartColors: [BLUE, BLUE], invertedColors: [ORANGE],
      showValue: true, dataLabelFormatCode: "0.0", dataLabelFontSize: 12, dataLabelColor: INK, dataLabelPosition: "outEnd",
      showLegend: false, valAxisMinVal: -3, valAxisMaxVal: 3, valAxisMajorUnit: 1, valAxisLabelFormatCode: "0",
      showCatAxisTitle: true, catAxisTitle: "Late move vs peer group, in tenths (3:50 price vs average since the open)",
      showValAxisTitle: true, valAxisTitle: "Move by the next open vs peers (bps)", catAxisTitleFontSize: 12, valAxisTitleFontSize: 12,
      catAxisTitleColor: MUTED, valAxisTitleColor: MUTED, catAxisLabelPos: "low" }, AX));
  const callouts = [
    ["+" + f1(P.next_open_bps[0]) + " bps", `next morning, for stocks that fell most late (−${Math.abs(P.late_bps[0]).toFixed(0)} bps vs peers)`, BLUE],
    ["−" + f1(Math.abs(P.next_open_bps[9])) + " bps", `next morning, for stocks that rose most late (+${P.late_bps[9].toFixed(0)} bps)`, ORANGE],
  ];
  callouts.forEach(([big, small, c], i) => {
    s.addText(big, T({ x: 9.2, y: 1.6 + i * 1.75, w: 3.5, h: 0.7, fontSize: 40, bold: true, color: c }));
    s.addText(small, T({ x: 9.2, y: 2.3 + i * 1.75, w: 3.5, h: 0.7, fontSize: 14, color: "444444" }));
  });
  s.addText("About 5% of the late move comes back. Tiny per stock, but repeated on ~190 stocks every night.",
    T({ x: 9.2, y: 5.15, w: 3.5, h: 1.2, fontSize: 15, bold: true }));
  caption(s, "Each stock compared with its TDA peer group; 2017 – Nov 9, 2026; earnings nights left out. Known effect: Baltussen, Da & Soebhag (2024).");
  s.addNotes("This is the pattern that makes money, and it is not topological. Take each stock's move late in the day, compared with its peer group. " +
    "Sort stocks into tenths. The ones that fell most relative to their peers gain back a little by the next morning; the ones that rose most give a little back. " +
    "It's about 5% of the move, a couple of basis points. Small, but it happens on 190 stocks every night, and the bets mostly don't move together, so it adds up. " +
    "A likely reason: big orders near the close push prices temporarily, and they relax overnight. Finance papers have found the same thing, so this is a known effect.");
}

// 8. Hedges
{
  const s = content("What we learned", "WHAT WE TRIED", "Hedging is where the shape helps");
  const H = D.hedges;
  const names = Object.keys(H).reverse();
  const hl = names.map((k) => `${k}  (${HP[k].pct_yr_10x.toFixed(0)}%/yr)`);
  s.addChart(pres.charts.BAR, [{ name: "Sharpe", labels: hl, values: names.map((k) => +H[k].toFixed(2)) }],
    Object.assign({ x: 0.5, y: 1.45, w: 12.2, h: 4.6, barDir: "bar", chartColors: [DARK, BLUE, TEAL, GREY, GREY],
      showValue: true, dataLabelFormatCode: "0.0", dataLabelFontSize: 16, dataLabelColor: INK, dataLabelPosition: "outEnd",
      showLegend: false, valAxisMinVal: 0, valAxisMaxVal: 6, valAxisMajorUnit: 1, catAxisLabelFontSize: 16,
      showValAxisTitle: true, valAxisTitle: "Sharpe ratio (bars); % a year at 10× in brackets", valAxisTitleFontSize: 12, valAxisTitleColor: MUTED }, AX));
  line(s, "Same bet, same timing. Only what each stock is hedged against changes.", 6.2, { fontSize: 20, align: "center" });
  caption(s, "Signal and trade at 3:50, earnings nights left out, 2017 – Nov 9, 2026.");
  s.addNotes("Here is the same bet hedged five ways. Hedging against the whole market only gives a Sharpe near 2. Standard industry sectors: about 3. " +
    "The TDA peer groups: about 4, so the shape-based peers are much better than the standard industry labels. " +
    "But PCA with 15 factors, the standard tool in quant finance, does a bit better on its own. " +
    "The best is half of each: they make different mistakes, so averaging them lowers risk. That half-and-half book is our final strategy.");
}

// 9. Persistence matters
{
  const s = content("What we learned", "WHAT WE TRIED", "Persistence is what makes the H0 tree usable");
  // chain schematic
  const pts = [[1.0, 3.5], [1.9, 2.7], [2.9, 2.35], [3.9, 2.6], [4.7, 3.3], [5.0, 4.3]];
  pts.slice(1).forEach(([x, y], i) => {
    const [x0, y0] = pts[i];
    s.addShape(pres.shapes.LINE, { x: Math.min(x0, x) + 0.2, y: Math.min(y0, y) + 0.2, w: Math.abs(x - x0), h: Math.abs(y - y0),
      flipV: (y < y0) !== (x < x0), line: { color: TEAL, width: 2.5 } });
  });
  pts.forEach(([x, y], i) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: 0.4, h: 0.4, fill: { color: WHITE }, line: { color: TEAL, width: 2.5 } });
    s.addText("ABCDEF"[i], T({ x, y, w: 0.4, h: 0.4, fontSize: 14, bold: true, align: "center", valign: "middle", color: TEAL }));
  });
  s.addShape(pres.shapes.LINE, { x: 1.2, y: 3.9, w: 3.8, h: 0.6, line: { color: ORANGE, width: 1.5, dashType: "dash" } });
  s.addText("A and F are far apart", T({ x: 2.3, y: 4.35, w: 2.4, h: 0.35, fontSize: 13, color: ORANGE }));
  s.addText("One cut of the H0 tree joins stocks through chains of close neighbours, so A and F land in the same group.",
    T({ x: 0.6, y: 5.05, w: 5.2, h: 1.0, fontSize: 15, color: "444444" }));
  // comparison table
  const hdr = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: TEAL }, align: "center" } });
  const c = (t, o = {}) => ({ text: t, options: Object.assign({ align: "center" }, o) });
  s.addTable([
    [{ text: "Typical day", options: { bold: true, color: WHITE, fill: { color: TEAL } } }, hdr("One cut"), hdr("Persistence (HDBSCAN)")],
    [{ text: "Largest group" }, c("45 stocks"), c("13 stocks", { bold: true })],
    [{ text: "Correlation inside groups" }, c("0.32"), c("0.53", { bold: true })],
    [{ text: "Sharpe of the hedged book" }, c("2.4"), c("4.1", { bold: true })],
  ], { x: 6.1, y: 1.9, w: 6.6, colW: [3.0, 1.4, 2.2], rowH: 0.62, fontSize: 16, fontFace: "Calibri", color: INK, valign: "middle",
    border: { type: "solid", pt: 0.75, color: "D9D9D9" }, fill: { color: WHITE } });
  s.addText("Both versions group the same number of stocks. Persistence keeps each branch at the height where it lasts longest, so no cut height has to be chosen.",
    T({ x: 6.1, y: 4.75, w: 6.6, h: 1.1, fontSize: 15, color: "444444" }));
  caption(s, "Median day, 2017 – Nov 9, 2026. Gain from persistence: +1.7 Sharpe (95% interval 1.0 to 2.6).");
  s.addNotes("One more topology result, and the cleanest one. The H0 tree is single linkage. If you cut it at one height, stocks chain together: " +
    "A is close to B, B to C, and so on, so A and F end up in one big group even though they barely move alike. On a typical day one cut gives a 45-stock group. " +
    "Reading the same tree by persistence, which is what HDBSCAN does, keeps tight branches and gives groups of at most about 13. " +
    "Same number of stocks grouped, but the hedge is far better: Sharpe 4.1 against 2.4. And we never had to choose how many groups there are.");
}

// 10. Ranking and earnings
{
  const s = content("What we learned", "WHAT WE TRIED", "Ranking keeps one news move from running the book");
  s.addImage({ path: FIG + "ranking.png", x: 0.6, y: 1.45, w: 11.5, h: 3.72, altText: "Bet sizes from raw moves versus ranks" });
  const R = D.ranking;
  const stats = [
    [`${(R.largest_position_raw_median * 100).toFixed(1)}% → ${(R.largest_position_rank_median * 100).toFixed(1)}%`, "largest single bet on a typical day, raw → ranked"],
    [`${f1(R.sharpe_raw)} → ${f1(R.sharpe_rank)}`, "Sharpe of the PCA book, raw → ranked"],
    ["31% of the risk", "from stocks reporting earnings that night (1.6% of dollars): left out"],
  ];
  stats.forEach(([big, small], i) => {
    const x = 0.6 + i * 4.15;
    tile(s, x, 5.35, 3.85, 1.35, "stat" + i);
    s.addText(big, T({ x: x + 0.25, y: 5.47, w: 3.4, h: 0.55, fontSize: 22, bold: true, color: TEAL }));
    s.addText(small, T({ x: x + 0.25, y: 6.02, w: 3.4, h: 0.6, fontSize: 13, color: "444444" }));
  });
  s.addNotes("Two fixes that matter a lot. First, ranking. Big late moves are often real news, and news doesn't reverse. " +
    "In this illustration, if we size bets by the raw move, the one news stock takes half the book. If we use each stock's rank instead, it just gets the top rank's share. " +
    "On the real data, ranking shrinks the largest single bet and raises the Sharpe of the PCA book from about 4.1 to 4.9. " +
    "Second, earnings. Stocks reporting earnings that night are less than 2% of the money but almost a third of the risk, because they jump overnight on the news. " +
    "The report dates are scheduled weeks ahead, so we simply leave those stocks out. That was the single biggest improvement.");
}

// 11. The final strategy, step by step
pres.addSection({ title: "The final strategy" });
{
  const s = content("The final strategy", "THE FINAL STRATEGY", "The strategy, step by step (every trading day)");
  const steps = [
    ["Before the open", "From the past 252 days: each stock's SPY beta, volatility, TDA group, 15 PCA loadings"],
    ["Signal at 3:50", "Late move = ln(price at 3:50 ÷ average price since the open)"],
    ["Rank it", "Order the ~190 moves and scale the ranks to −0.5 … +0.5"],
    ["Skip earnings", "Leave out stocks reporting tonight"],
    ["Two hedged books", "TDA book: each stock against its group. PCA book: against SPY and 15 factors. Bet against the leftover"],
    ["Blend", "50% each, scaled to $1 long + short ($100M at 10× leverage)"],
    ["Trade, then exit", "Trade at 3:50; sell everything in the next open auction"],
  ];
  steps.forEach(([h, b], i) => {
    const row = i < 4 ? 0 : 1;
    const w = row === 0 ? 2.85 : 3.88;
    const x = row === 0 ? 0.6 + i * 3.08 : 0.6 + (i - 4) * 4.11;
    const y = row === 0 ? 1.6 : 4.15;
    tile(s, x, y, w, 2.3, "step" + i);
    numberDot(s, x + 0.25, y + 0.25, i + 1);
    s.addText(h, T({ x: x + 0.8, y: y + 0.28, w: w - 1.0, h: 0.4, fontSize: 17, bold: true }));
    s.addText(b, T({ x: x + 0.25, y: y + 0.85, w: w - 0.5, h: 1.35, fontSize: 14, color: "444444" }));
  });
  s.addNotes("Here is the whole strategy. Before the market opens, we compute everything slow from the past year: each stock's sensitivity to the market, its volatility, its TDA group and its PCA loadings. " +
    "At 3:50 we read the late move: today's price against the average price since the open. We replace it with its rank, and drop tonight's earnings reporters. " +
    "Then we build two books. Each one removes what the hedge explains and bets against what's left: the TDA book compares each stock with its group, the PCA book with 15 factors. " +
    "We average them, scale to a fixed size, trade at 3:50, and sell everything at the next open. The next slide shows the math of step 5.");
}

// 12. The math, with an example
{
  const s = content("The final strategy", "THE FINAL STRATEGY", "Step 5 in math, with an example");
  const L = [
    [{ text: "For each book, one row per stock:", options: { bold: true } }],
    [{ text: "X = what to be neutral to", options: {} }],
    [{ text: "   TDA: a 0/1 column per group, and SPY beta", options: { color: "444444" } }],
    [{ text: "   PCA: a constant, SPY beta, 15 loadings", options: { color: "444444" } }],
    [{ text: "Fit:  minimise Σ w (r − Xb)²,   w = 1/σ²", options: { bold: true } }],
    [{ text: "Leftover:  e = r − Xb", options: { bold: true } }],
    [{ text: "Position:  h = − w·e / Σ|w·e|", options: { bold: true } }],
    [{ text: "Least squares gives Xᵀ(w·e) = 0, so the book has zero exposure to every group, SPY and every factor.", options: { color: TEAL } }],
  ];
  s.addText(L.map((runs, i) => runs.map((r, k) => ({ text: r.text, options: Object.assign({ breakLine: i < L.length - 1 && k === runs.length - 1 }, r.options) }))).flat(),
    T({ x: 0.6, y: 1.6, w: 5.6, h: 5.0, fontSize: 17, fontFace: "Cambria Math", paraSpaceAfter: 9 }));
  const hdr = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: TEAL }, align: "center" } });
  const pos = (t) => ({ text: t, options: { bold: true, align: "center", color: t.startsWith("+") ? BLUE : t.startsWith("−") ? ORANGE : INK } });
  const c = (t) => ({ text: t, options: { align: "center" } });
  s.addTable([
    [hdr("Stock"), hdr("Rank r"), hdr("Group average"), hdr("Leftover e"), hdr("Position")],
    [{ text: "MPC (refiner)" }, c("+0.40"), c("+0.10"), c("+0.30"), pos("−30%")],
    [{ text: "VLO (refiner)" }, c("+0.10"), c("+0.10"), c("0.00"), pos("0%")],
    [{ text: "PSX (refiner)" }, c("−0.20"), c("+0.10"), c("−0.30"), pos("+30%")],
    [{ text: "MA (cards)" }, c("−0.30"), c("−0.10"), c("−0.20"), pos("+20%")],
    [{ text: "V (cards)" }, c("+0.10"), c("−0.10"), c("+0.20"), pos("−20%")],
  ], { x: 6.6, y: 1.65, w: 6.1, colW: [1.7, 1.0, 1.3, 1.1, 1.0], rowH: 0.55, fontSize: 15, fontFace: "Calibri", color: INK, valign: "middle",
    border: { type: "solid", pt: 0.75, color: "D9D9D9" } });
  s.addText("TDA book, two groups. Ranks are among all ~190 stocks that day; equal weights and no beta column, to keep the arithmetic simple. " +
    "Each group nets to zero; the positions add to 100% of the book.",
    T({ x: 6.6, y: 5.25, w: 6.1, h: 1.2, fontSize: 14, color: "444444" }));
  caption(s, "TDA book only: w also includes a 0.5–1.5 multiplier for how close each stock's nearest peer is (its H0 merge height).");
  s.addNotes("This is a weighted regression you already know. The rows are stocks, the columns are what we want to be neutral to. " +
    "We regress today's ranks on those columns; the fitted part is what the groups or factors explain, the leftover is each stock's own surprise. " +
    "We bet against the leftover, scaled so the book adds to one dollar. Because it's least squares, the leftovers are orthogonal to every column, " +
    "so the book has exactly zero exposure to each group, to the market and to each factor. " +
    "Example: three refiners with ranks 0.4, 0.1 and minus 0.2 average 0.1. MPC rose more than its group, so we sell it; PSX fell behind, so we buy it; VLO is in line, so no bet. " +
    "Mastercard and Visa work the same way. In the real book, each stock's weight is 1 over its variance, times a factor for how close its nearest peer is: tighter peers mean a cleaner bet.");
}

// 13. Results
{
  const s = content("The final strategy", "THE FINAL STRATEGY", "Results, before fees");
  const C = D.cumulative;
  s.addChart(pres.charts.LINE, [
    { name: "Final, trade at 3:50", labels: C.dates, values: C.fast },
    { name: "Final, ten minutes to trade", labels: C.dates, values: C.ten },
    { name: "First version", labels: C.dates, values: C.original },
  ], Object.assign({ x: 0.5, y: 1.45, w: 8.2, h: 5.2, chartColors: [TEAL, BLUE, GREY], lineSize: 2, lineDataSymbol: "none",
    showLegend: true, legendPos: "t", legendFontSize: 13, legendFontFace: "+mn-lt", legendColor: INK,
    catAxisLabelFrequency: 52, catAxisMajorTickMark: "none", valAxisMinVal: 0, valAxisMajorUnit: 100,
    showValAxisTitle: true, valAxisTitle: "Total return at 10× leverage, % (not compounded)", valAxisTitleFontSize: 12, valAxisTitleColor: MUTED }, AX));
  const stats = [
    ["5.1", "Sharpe, 50% a year at 10× (3.9 and 39% with ten minutes to trade)"],
    ["0.20%", "of capital per day on average at 10× (2.0 bps per $ of positions); 66% of days up"],
    ["Every year", "positive at 10×: +18% (2023) to +102% (2020)"],
    ["12 new days", "never seen in research: 2.1 bps a day vs 2.0 expected"],
  ];
  stats.forEach(([big, small], i) => {
    const y = 1.5 + i * 1.3;
    s.addText(big, T({ x: 9.1, y, w: 3.7, h: 0.6, fontSize: 30, bold: true, color: TEAL }));
    s.addText(small, T({ x: 9.1, y: y + 0.58, w: 3.7, h: 0.65, fontSize: 13, color: "444444" }));
  });
  caption(s, "2017 – Nov 9, 2026. First version: 3:40 signal, TDA groups only, no earnings filter (Sharpe 2.2). Yearly figures are simple sums at 10×.");
  s.addNotes("Results, all before fees. At 10 times leverage the final book adds up to about 490% over ten years without compounding, roughly 50% a year; 65% a year if reinvested. " +
    "The Sharpe ratio is 5.1 if we can trade instantly at 3:50, and 3.9 if we need ten minutes to compute and place the orders. " +
    "It made money in every year, and 2 out of 3 days. The worst year was 2023, still up 18%. " +
    "The 12 trading days after we stopped researching behaved as expected. That's too few to prove anything, but it shows nothing broke.");
}

// 13b. Year by year
{
  const s = content("The final strategy", "THE FINAL STRATEGY", "Year by year: % gain and profit, before fees");
  const Y = S.intuition.yearly;
  s.addChart(pres.charts.BAR, [
    { name: "Trade at 3:50", labels: Y.years, values: Y.fast },
    { name: "Ten minutes to trade", labels: Y.years, values: Y.ten },
  ], Object.assign({ x: 0.5, y: 1.45, w: 6.4, h: 5.1, barDir: "col", barGapWidthPct: 60, chartColors: [TEAL, BLUE],
    showValue: true, dataLabelFormatCode: "0", dataLabelFontSize: 10, dataLabelColor: INK, dataLabelPosition: "outEnd",
    showLegend: true, legendPos: "t", legendFontSize: 13, legendFontFace: "+mn-lt", legendColor: INK, valAxisMinVal: 0, catAxisLabelFontSize: 11,
    showValAxisTitle: true, valAxisTitle: "Gain in the year, % of capital (10×, before fees)", valAxisTitleFontSize: 12, valAxisTitleColor: MUTED }, AX));
  s.addChart(pres.charts.LINE, [
    { name: "Trade at 3:50", labels: Y.profit_dates, values: Y.profit_fast },
    { name: "Ten minutes to trade", labels: Y.profit_dates, values: Y.profit_ten },
  ], Object.assign({ x: 7.0, y: 1.45, w: 5.9, h: 3.9, chartColors: [TEAL, BLUE], lineSize: 2, lineDataSymbol: "none",
    showLegend: false, catAxisLabelFrequency: 52, catAxisMajorTickMark: "none", valAxisMinVal: 0, valAxisLabelFormatCode: "$0\"M\"",
    showValAxisTitle: true, valAxisTitle: "Cumulative profit on $10M capital", valAxisTitleFontSize: 12, valAxisTitleColor: MUTED }, AX));
  tile(s, 7.2, 5.45, 5.5, 1.2, "yy");
  s.addText([{ text: `$${Y.total_fast_musd.toFixed(0)}M profit on $10M`, options: { bold: true, color: TEAL, fontSize: 18, breakLine: true } },
    { text: `about ${Y.avg_fast.toFixed(0)}% a year (${Y.avg_ten.toFixed(0)}% with ten minutes to trade, $${Y.total_ten_musd.toFixed(0)}M). Worst year 2023, still +${Y.fast[6].toFixed(0)}%.`, options: { fontSize: 13, color: "444444" } }],
    T({ x: 7.4, y: 5.55, w: 5.1, h: 1.0 }));
  caption(s, "Before fees, not compounded; $10M capital at 10× leverage. 2017 starts in February; *2026 runs to Nov 9.");
  s.addNotes("Here is the same result in money. Each bar is the gain in one year as a share of capital, at 10 times leverage, before fees. " +
    `Every year is positive. The best was 2020, when markets were most volatile, at about ${Y.fast[3].toFixed(0)}%; the worst was 2023 at about ${Y.fast[6].toFixed(0)}%. ` +
    `On the right, cumulative profit on ten million dollars of capital: about ${Y.total_fast_musd.toFixed(0)} million dollars over almost ten years if we trade at 3:50, ${Y.total_ten_musd.toFixed(0)} million with ten minutes to trade. ` +
    "Again, before fees and without reinvesting. Fees are the subject of the reality-check slide.");
}

// 14. How we got here, and what TDA adds
{
  const s = content("The final strategy", "THE FINAL STRATEGY", "How we got here, and what TDA adds");
  const steps = [["First version", 2.21], ["+ ranks, daily groups", 2.39], ["+ signal at 3:50", 3.25], ["+ skip earnings", 3.85],
    ["+ nearest-peer weight", 4.10], ["+ blend with PCA", 5.13]];
  s.addChart(pres.charts.BAR, [{ name: "Sharpe", labels: steps.map((x) => x[0]), values: steps.map((x) => x[1]) }],
    Object.assign({ x: 0.5, y: 1.45, w: 6.7, h: 5.15, barDir: "col", chartColors: [GREY, GREY, GREY, GREY, TEAL, DARK],
      showValue: true, dataLabelFormatCode: "0.0", dataLabelFontSize: 14, dataLabelColor: INK, dataLabelPosition: "outEnd",
      showLegend: false, valAxisMinVal: 0, valAxisMaxVal: 6, valAxisMajorUnit: 1, catAxisLabelFontSize: 11,
      showValAxisTitle: true, valAxisTitle: "Sharpe ratio, before fees", valAxisTitleFontSize: 12, valAxisTitleColor: MUTED }, AX));
  const mark = (t, c) => ({ text: t, options: { bold: true, align: "center", color: c } });
  s.addTable([
    [{ text: "Comparison", options: { bold: true, color: WHITE, fill: { color: TEAL } } }, { text: "Sharpe gain", options: { bold: true, color: WHITE, fill: { color: TEAL }, align: "center" } },
      { text: "Sure?", options: { bold: true, color: WHITE, fill: { color: TEAL }, align: "center" } }],
    [{ text: "Persistence vs one cut of the tree" }, mark("+1.7", INK), mark("yes", TEAL)],
    [{ text: "TDA groups vs sectors" }, mark("+1.5", INK), mark("yes", TEAL)],
    [{ text: "TDA groups vs plain clustering" }, mark("+0.2", INK), mark("no", MUTED)],
    [{ text: "TDA alone vs PCA alone" }, mark("−0.8", INK), mark("PCA wins", ORANGE)],
    [{ text: "Adding 10–30% TDA to PCA" }, mark("+0.1 to +0.3", INK), mark("yes", TEAL)],
  ], { x: 7.6, y: 1.6, w: 5.1, colW: [2.9, 1.2, 1.0], rowH: 0.6, fontSize: 14, fontFace: "Calibri", color: INK, valign: "middle",
    border: { type: "solid", pt: 0.75, color: "D9D9D9" } });
  s.addText("“Sure” = the 95% interval excludes zero. The teal bar is the topological step (H0 merge-height weight).", T({ x: 7.6, y: 5.45, w: 5.1, h: 0.6, fontSize: 13, color: MUTED }));
  caption(s, "Of the climb from 2.2, +0.9 is timing (reading at 3:50 instead of 3:40), not a better idea.");
  s.addNotes("How the Sharpe climbed from 2.2. Ranking and daily rebuilds helped a little. Reading the signal at 3:50 instead of 3:40 helped a lot, but that's timing, not insight. " +
    "Skipping earnings nights: +0.6. Weighting by H0 merge height, the one revisited topological idea that passed a strict multiple-testing check: +0.25. Blending with PCA: +1. " +
    "On the right, the honest scorecard for TDA. Persistence beats a single cut of the tree, and TDA groups beat industry sectors, both clearly. " +
    "Against a plain clustering method the gain is small and not certain, and PCA alone beats TDA alone. But a small share of TDA reliably improves the PCA book.");
}

// 15. Reality check
{
  const s = content("The final strategy", "THE FINAL STRATEGY", "Reality check");
  const tiles = [
    ["Fees decide it", "The edge is ~2 bps a day. The bid–ask spread is ~3 bps, so orders must be patient or go through the auctions. Break-even fee: 0.84¢ a share (0.65¢ with ten minutes to trade)."],
    ["Data limits", "The stock list uses hindsight, and the strategy has never placed a real order. Only 12 days are truly unseen."],
    ["A known effect", "Published versions of this trade earn a Sharpe of about 1–2 after fees. Our new part is the careful test of what topology adds."],
  ];
  tiles.forEach(([h, b], i) => {
    const x = 0.6 + i * 4.15;
    tile(s, x, 1.6, 3.85, 4.0, "real" + i);
    numberDot(s, x + 0.3, 1.9, i + 1, i === 0 ? ORANGE : TEAL);
    s.addText(h, T({ x: x + 0.3, y: 2.55, w: 3.25, h: 0.45, fontSize: 20, bold: true }));
    s.addText(b, T({ x: x + 0.3, y: 3.1, w: 3.25, h: 2.9, fontSize: 16, color: "444444" }));
  });
  s.addNotes("Three honest caveats. First, fees. The strategy earns about 2 basis points per dollar a day. Crossing the bid-ask spread costs more than that, " +
    "so it only works with patient orders or auction trading, and with fees below about 0.8 cents a share. That's realistic for an institution, impossible for retail. " +
    "Second, the stock list is today's biggest companies, and we never traded it for real. Third, this kind of reversal is published; " +
    "after-fee Sharpe ratios in the literature are 1 to 2. So the contribution is less 'a new money machine' and more a careful answer to what topology adds to a known trade.");
}

// 16. Future work, one slide
pres.addSection({ title: "Next" });
{
  const s = content("Next", "FUTURE WORK", "Next steps");
  const cards = [
    ["Other times of day", "5.5", "Sharpe in theory: same hedge on two published intraday reversals, all three together (before costs)"],
    ["Where TDA beats PCA", "+0.5", "Sharpe from adding TDA to a morning trade. TDA alone 2.9 vs PCA 2.6. Dies after morning spreads"],
    ["Real trading costs", "2.0", "Sharpe after measured costs if we trade only in the closing and opening auctions (18%/yr at 10×)"],
  ];
  cards.forEach(([h, big, b], i) => {
    const x = 0.6 + i * 4.15;
    tile(s, x, 1.7, 3.85, 4.4, "fw" + i);
    s.addText(h, T({ x: x + 0.3, y: 1.95, w: 3.3, h: 0.5, fontSize: 20, bold: true }));
    s.addText(big, T({ x: x + 0.3, y: 2.6, w: 3.3, h: 1.0, fontSize: 48, bold: true, color: TEAL }));
    s.addText(b, T({ x: x + 0.3, y: 3.8, w: 3.3, h: 2.1, fontSize: 16, color: "444444" }));
  });
  line(s, [{ text: "Next: ", options: { bold: true, color: TEAL } }, { text: "paper-trade the auction version; a stock list without hindsight." }], 6.35, { fontSize: 20 });
  s.addNotes("Three directions, one slide. First, other times of day: the same hedge works for two published intraday reversals, betting against the overnight gap from 10 am, and against the move up to 3:30 until the close. They barely overlap with our trade, so in theory all three together reach a Sharpe of about 5.5 at the realistic timing, before costs, with more than twice the trading. " +
    "Second, the one place TDA beats PCA outright: the morning trade against the overnight jump. TDA groups alone score 2.9 against PCA's 2.6, and adding TDA to PCA gains about half a point, certain after multiple-test correction. A plausible reason: overnight news hits a tight group together, and that part does not reverse. The catch: morning bid-ask spreads are wide, and paying them turns it into a loss. " +
    "Third, real costs. With real quotes and trades on every 5th day since 2017: crossing the spread on every order leaves almost nothing, but sending orders to the closing auction and selling in the opening auction keeps a Sharpe of about 2.0 after costs, 18% a year at 10 times. Published versions of this trade are 1 to 2 after costs. " +
    "Next step: paper-trade the auction version, and rebuild the stock list without hindsight.");
}

// 19. Takeaways
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Next" });
  s.addText("Takeaways", T({ x: 0.9, y: 0.8, w: 11, h: 0.8, fontSize: 36, bold: true, color: WHITE }));
  const pts = [
    ["The shape is a good map.", "H0 read by persistence finds tight peer groups and flags stocks with no peer. Persistence is what makes the tree usable."],
    ["The money is a plain pattern.", "Late-day moves partly reverse overnight. Topology helps decide what to bet it against."],
    ["Hedged with TDA + PCA: Sharpe 5.1, ~50%/yr at 10×, before fees.", "Fees and a live test are the open questions."],
  ];
  pts.forEach(([h, b], i) => {
    const y = 2.0 + i * 1.6;
    numberDot(s, 0.9, y + 0.05, i + 1, "2C8A82");
    s.addText(h, T({ x: 1.6, y, w: 10.8, h: 0.5, fontSize: 24, bold: true, color: WHITE }));
    s.addText(b, T({ x: 1.6, y: y + 0.55, w: 10.8, h: 0.8, fontSize: 18, color: "CFE3E1" }));
  });
  s.addText("Questions?", T({ x: 0.9, y: 6.6, w: 6, h: 0.5, fontSize: 20, color: "9FC1BE" }));
  s.addNotes("Three things to remember. The shape is a good map of which stocks move together, and persistence is the part that makes it work. " +
    "The money comes from a plain pattern, the overnight reversal of late moves; topology's job is the hedge. " +
    "Combined with the standard factor hedge, the strategy has a Sharpe of 5.1 before fees, and the open questions are fees and a live test. Thanks, happy to take questions.");
}

pres.writeFile({ fileName: __dirname + "/TDA_equity_talk.pptx" }).then((f) => {
  require("child_process").execSync(`zip -dq "${f}" "*/" || true`);
  console.log("wrote", f);
});
