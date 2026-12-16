// Builds TDA_master.pptx: the master talk, with numbers through December 3, 2026 (entries; the last exit is the
// December 4 open, before overnight trading began on December 6).
// Numbers: figures/master/data.json, written by make_master_figures.py from study 61 (equity/results/s61_final_numbers,
// NUMBERS.md); history slides say so. Old pictures reused: figures/aapl_regression.png, figures/ranking.png.
//   cd presentation && /Users/derickshi/anaconda3/envs/tda/bin/python make_master_figures.py && node build_master.js
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const D = JSON.parse(fs.readFileSync(__dirname + "/figures/master/data.json", "utf8"));
const FIG = __dirname + "/figures/", MF = FIG + "master/";

const INK = "222222", MUTED = "6B6B6B", TEAL = "0F766E", BLUE = "257DE0", ORANGE = "F47230", PURPLE = "8E44AD",
  GREY = "A8A8A8", TILE = "F2F5F5", DARK = "15302E", WHITE = "FFFFFF", SOFT = "444444", PALE = "E4F0EE", LINEC = "D9D9D9";
const MATH = "Cambria Math";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };
pres.title = "TDA Enhancements to an Equity Factor-neutral Long-short Mean Reversal Strategy";
pres.author = "Derick Shi";

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: WHITE },
  objects: [
    { placeholder: { options: { name: "kicker", type: "body", x: 0.6, y: 0.28, w: 10, h: 0.35, fontSize: 13, bold: true, color: TEAL, margin: 0 }, text: "" } },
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
function tile(s, x, y, w, h, color = TILE) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color }, line: { color }, rectRadius: 0.08 });
}
function box(s, x, y, w, h, text, o = {}) {
  const fill = o.fill || TILE;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: o.line || fill, width: o.lineWidth || 1 }, rectRadius: 0.08 });
  s.addText(text, T({ x: x + 0.12, y, w: w - 0.24, h, fontSize: o.fontSize || 15, color: o.color || INK, align: o.align || "center",
    valign: "middle", bold: o.bold, fontFace: o.fontFace || "Calibri" }));
}
function seg(s, x1, y1, x2, y2, line) {
  s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipH: x2 < x1, flipV: y2 < y1, line });
}
function arrow(s, x1, y1, x2, y2, color = MUTED, width = 1.75) {
  seg(s, x1, y1, x2, y2, { color, width, endArrowType: "triangle" });
}
function numberDot(s, x, y, n, color = TEAL) {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.42, h: 0.42, fill: { color }, line: { color } });
  s.addText(String(n), T({ x, y, w: 0.42, h: 0.42, fontSize: 16, bold: true, color: WHITE, align: "center", valign: "middle" }));
}
// Horizontal bars drawn as shapes, so each bar can carry its own label and colour.
function hbars(s, rows, o) {
  const { x = 0.6, y = 1.8, labelW = 3.4, barW = 4.4, rowH = 0.64, max = 5, valW = 1.8, fontSize = 16 } = o;
  rows.forEach((r, i) => {
    const yy = y + i * rowH, bh = rowH * 0.56, by = yy + (rowH * 0.8 - bh) / 2;
    s.addText(r.label, T({ x, y: yy, w: labelW - 0.2, h: rowH * 0.8, fontSize, align: "right", valign: "middle", bold: r.bold, color: r.labelColor || INK }));
    const bw = Math.max(0.03, (barW * Math.max(r.value, 0)) / max);
    s.addShape(pres.shapes.RECTANGLE, { x: x + labelW, y: by, w: bw, h: bh, fill: { color: r.color }, line: { color: r.color } });
    s.addText(r.text, T({ x: x + labelW + bw + 0.12, y: yy, w: valW, h: rowH * 0.8, fontSize, valign: "middle", bold: r.bold }));
  });
}
// Time as colour, for the re-run pictures: light teal at the start of history, dark at the end.
const ramp = (f) => {
  const a = [0xcf, 0xe3, 0xe1], b = [0x15, 0x30, 0x2e], t = Math.min(Math.max(f, 0), 1);
  return a.map((v, i) => Math.round(v + (b[i] - v) * t).toString(16).padStart(2, "0")).join("").toUpperCase();
};
function historyStrip(s, x, y, w, h, slices = 80) {
  for (let i = 0; i < slices; i++) {
    const c = ramp((i + 0.5) / slices);
    s.addShape(pres.shapes.RECTANGLE, { x: x + (i * w) / slices, y, w: w / slices + 0.006, h, fill: { color: c }, line: { color: c } });
  }
}
// One re-run: 60-day stretches glued in the order drawn, each coloured by the time of its middle day.
function rerunStrip(s, x, y, w, h, starts, days) {
  const bw = w / starts.length;
  starts.forEach((st, i) => {
    const c = ramp((st + 30 / days) % 1);
    s.addShape(pres.shapes.RECTANGLE, { x: x + i * bw + 0.012, y, w: bw - 0.024, h, fill: { color: c }, line: { color: c } });
  });
}
// Histogram drawn as shapes: bars whose middle lies in [low, high] in `inside`, the rest grey. Returns value -> x.
function histo(s, o) {
  const { x, yb, w, h, lo, step, counts, max, low, high, inside = TEAL, outside = "C9C9C9" } = o;
  const bw = w / counts.length, xp = (v) => x + ((v - lo) / (counts.length * step)) * w;
  counts.forEach((c, i) => {
    if (!c) return;
    const mid = lo + (i + 0.5) * step, hh = Math.max(0.02, (c / max) * h), col = mid >= low && mid <= high ? inside : outside;
    s.addShape(pres.shapes.RECTANGLE, { x: x + i * bw + 0.01, y: yb - hh, w: bw - 0.02, h: hh, fill: { color: col }, line: { color: col } });
  });
  seg(s, x, yb, x + w, yb, { color: "8A8A8A", width: 1 });
  return xp;
}
const AX = { catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 12, valAxisLabelFontSize: 12,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", valGridLine: { color: "E6E6E6", size: 0.75 },
  catGridLine: { style: "none" }, catAxisLineColor: "BFBFBF", valAxisLineShow: false, catAxisLabelPos: "low", catAxisMajorTickMark: "none" };
// value-axis minimum: 0 when the curve never falls more than 5 points below zero (here it dips to −0.3 in the first week)
const floorTo = (vals, step) => (Math.min(...vals) > -5 ? 0 : Math.floor(Math.min(...vals) / step) * step);
const LEG = { showLegend: true, legendPos: "t", legendFontSize: 14, legendFontFace: "+mn-lt", legendColor: INK };
const valTitle = (t) => ({ showValAxisTitle: true, valAxisTitle: t, valAxisTitleFontSize: 12, valAxisTitleColor: MUTED, valAxisTitleFontFace: "+mn-lt" });
const catTitle = (t) => ({ showCatAxisTitle: true, catAxisTitle: t, catAxisTitleFontSize: 12, catAxisTitleColor: MUTED, catAxisTitleFontFace: "+mn-lt" });
const m = (x, d = 2) => (x < 0 ? "−" : "") + Math.abs(x).toFixed(d);          // number with a true minus sign
const sg = (x, d = 2) => (x < 0 ? "−" : "+") + Math.abs(x).toFixed(d);         // signed
const pc = (x) => Math.round(x) + "%";
const iv = (o) => `${sg(o.diff)} (${m(o.low)} to ${m(o.high)})`;               // a difference with its 95% interval
const hdr = (t, o = {}) => ({ text: t, options: Object.assign({ bold: true, color: WHITE, fill: { color: TEAL }, align: "center" }, o) });
const cc = (t, o = {}) => ({ text: t, options: Object.assign({ align: "center" }, o) });
const R_ = (text, o = {}) => ({ text, options: Object.assign({ fontFace: MATH }, o) });             // a run of math text
const S_ = (text, o = {}) => ({ text, options: Object.assign({ fontFace: MATH, subscript: true }, o) }); // a subscript run
const TABLE = { fontFace: "Calibri", color: INK, valign: "middle", border: { type: "solid", pt: 0.75, color: LINEC } };

const N = D.night, F = N.fast, W = N.worked, H = D.hedges, HD = D.hedge_diffs;
const SRC = "Numbers: study 61 (equity/results/s61_final_numbers/NUMBERS.md), entries February 2, 2017 to December 3, 2026, before trading costs unless marked. " +
  "Every Sharpe ratio is yearly; every % a year is at 10× leverage, compounded.";

// =====================================================================================================
// A. WHY
pres.addSection({ title: "Why" });
// 1. Title
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Why" });
  s.addText("TDA Enhancements to an Equity Factor‑neutral Long‑short Mean Reversal Strategy",
    T({ x: 0.967, y: 1.125, w: 11.4, h: 2.5, fontSize: 40, bold: true, color: WHITE, valign: "bottom" }));
  s.addText("200 large US stocks · February 2017 to December 3, 2026", T({ x: 0.9, y: 3.75, w: 11, h: 0.5, fontSize: 22, color: "CFE3E1" }));
  // the user's photo and placement (added in PowerPoint, December 15)
  s.addImage({ path: MF + "user/title_photo.jpg", x: 8.523, y: 4.25, w: 4.442, h: 2.961, altText: "Data displayed on screen" });
  s.addText("Derick Shi  ·  TDA Application Research  ·  December 2026", T({ x: 0.9, y: 6.3, w: 8, h: 0.4, fontSize: 16, color: "9FC1BE" }));
  s.addText("TDA self-study research project under Professor Erin Chambers, Fall 2026", T({ x: 0.9, y: 6.72, w: 7.55, h: 0.35, fontSize: 14, color: "9FC1BE" }));
  s.addNotes("The question: we take a strategy that bets on prices coming back, while staying neutral to the market and to groups of similar stocks, and ask whether topology, the mathematics of shape, makes it better. " +
    "The plan is one straight build-up. Why prices wander. How to split a move into parts. A first try that failed, and why. The late-day trade. How topology finds the peers to hedge against. " +
    "Then the full recipe with the math, the day arm, the results year by year, a quick look at trading costs, and at the end the rings.\n\n" + SRC);
}

// 2. What a stock is, and the noise (the user's motivation, December 15)
{
  const s = content("Why", "WHY", "Prices bounce around even when the company doesn't");
  const M = D.many_stocks, A2 = D.aapl_moves;
  s.addImage({ path: MF + "many_stocks.png", x: 0.5, y: 1.5, w: 7.4, h: 5.0, altText: "Prices of 200 large US stocks over the last three months, Apple highlighted" });
  s.addText("What is a stock?", T({ x: 8.3, y: 1.75, w: 4.4, h: 0.5, fontSize: 22, bold: true }));
  s.addText("Companies sell shares to raise money, so in a sense the price is what the company is worth.", T({ x: 8.3, y: 2.4, w: 4.4, h: 1.2, fontSize: 18, color: SOFT }));
  s.addText("Yet prices bounce around even when the company stays the same.", T({ x: 8.3, y: 3.8, w: 4.4, h: 0.9, fontSize: 18 }));
  s.addText("Can we make sense of this noise across the whole market, not just one company?", T({ x: 8.3, y: 5.0, w: 4.4, h: 1.2, fontSize: 20, bold: true, color: TEAL }));
  s.addNotes("A stock is a share in a company. Companies sell stock to raise money, and in some sense a stock's price stands for the value of the company. " +
    "But prices bounce around, often randomly, even when the company has stayed the same. " +
    `Each grey line here is one of the ${M.stocks} large US stocks in this project over the last three months; Apple is in teal. Apple moved more than 1% on ${Math.round(A2.share_over_1pct * A2.days)} of the last ${A2.days} trading days, and its business did not change that fast. ` +
    "And there are a lot of different stocks. I'm curious to make sense of this random noise, to understand the market as a whole, not just one company.\n\n" +
    "Prices from September 4 to December 3, 2026, start = 100.");
}

// 3. Trading, and drifts from fair value (the user's scope, December 15)
{
  const s = content("Why", "WHY", "Prices can drift from fair value for minutes to days");
  s.addImage({ path: MF + "fair_value.png", x: 0.5, y: 1.5, w: 7.6, h: 3.8, altText: "Illustration of a price drifting above and below an unseen fair value" });
  s.addText("Trading matches buyers and sellers: supply and demand for a piece of a company.", T({ x: 8.45, y: 1.7, w: 4.25, h: 1.0, fontSize: 18 }));
  s.addText("Sometimes the price drifts from fair value: hype, or no reason at all.", T({ x: 8.45, y: 2.95, w: 4.25, h: 1.0, fontSize: 18, color: SOFT }));
  s.addText("Buy when it's undervalued for no reason. Sell when it's overvalued.", T({ x: 8.45, y: 4.2, w: 4.25, h: 1.0, fontSize: 19, bold: true, color: TEAL }));
  box(s, 0.6, 5.65, 3.9, 0.7, [{ text: "Nanoseconds: ", options: { bold: true } }, { text: "speed trading" }], { fill: TILE, color: MUTED, fontSize: 16 });
  box(s, 4.7, 5.65, 3.9, 0.7, [{ text: "Minutes to days: ", options: { bold: true } }, { text: "this talk" }], { fill: TEAL, color: WHITE, fontSize: 16 });
  box(s, 8.8, 5.65, 3.9, 0.7, [{ text: "Months to years: ", options: { bold: true } }, { text: "company financials" }], { fill: TILE, color: MUTED, fontSize: 16 });
  s.addText("We study the market's own structure, not company financials.", T({ x: 0.6, y: 6.45, w: 12.1, h: 0.4, fontSize: 15, color: SOFT, align: "center" }));
  s.addNotes("Prices changing also gives an opportunity to trade. Trading is how society matches supply and demand for the value of companies: buyers and sellers meet at a price. " +
    "I'm not looking at the very short term, nanoseconds, where speed traders compete. And not at months or years, where company financials and fundamental analysis set the price. " +
    "I'm interested in the middle: minutes to days, where a price can drift away from its fair value. We can all point to the media and see stocks that look overhyped, sometimes after a famous person like Elon Musk talks about them, or undervalued for no good reason. " +
    "I don't study company financials; I study the market structure behind these drifts. " +
    "If we understand that mechanism, we can buy when a stock is undervalued for no reason and sell when it is overvalued. You can sell even a stock you don't own: short selling means borrowing shares, selling them now and buying them back later. " +
    "Trading like that pushes prices back toward fair value, so it helps stocks be priced properly, and it is a fantastic opportunity to trade and make money. " +
    "Fair value is never seen directly, which is why this picture is an illustration. The rest of the talk is about telling a drift from a real move.");
}

// =====================================================================================================
// B. EXPLAINING A MOVE
pres.addSection({ title: "Explaining a move" });
const A = D.aapl;
// 4. Regression step 1
{
  const s = content("Explaining a move", "EXPLAINING A MOVE", "Regression, step 1: take out the market");
  s.addImage({ path: FIG + "aapl_regression.png", x: 0.5, y: 1.5, w: 5.25, h: 4.5, altText: "Apple against SPY, daily returns, with the regression line" });
  s.addText(`One dot per day for a year. Slope β = ${A.beta.toFixed(2)}`, T({ x: 0.5, y: 6.1, w: 5.25, h: 0.4, fontSize: 15, color: SOFT, align: "center" }));
  s.addText([R_("r"), S_("Apple"), R_("  =  β × r"), S_("SPY"), R_("  +  leftover")], T({ x: 6.2, y: 1.7, w: 6.5, h: 0.6, fontSize: 26, fontFace: MATH }));
  s.addText(`β = ${A.beta.toFixed(2)}: when SPY moves 1%, Apple moves ${A.beta.toFixed(2)}% on average`, T({ x: 6.2, y: 2.45, w: 6.5, h: 0.4, fontSize: 16, color: SOFT }));
  s.addText(`Apple, ${A.date}`, T({ x: 6.2, y: 3.3, w: 6.5, h: 0.4, fontSize: 18, bold: true }));
  const bx = [[6.2, 1.8, `+${A.ret.toFixed(1)}%`, "Apple", DARK], [8.45, 1.8, `+${A.market.toFixed(1)}%`, "market", GREY], [10.7, 1.9, `+${(A.ret - A.market).toFixed(1)}%`, "leftover", TEAL]];
  bx.forEach(([x, w, v, name, c], i) => {
    box(s, x, 3.8, w, 1.3, [{ text: v, options: { bold: true, fontSize: 26, breakLine: true } }, { text: name, options: { fontSize: 14 } }], { fill: c, color: WHITE });
    if (i < 2) s.addText(i === 0 ? "=" : "+", T({ x: x + w, y: 3.8, w: 0.45, h: 1.3, fontSize: 28, bold: true, align: "center", valign: "middle" }));
  });
  s.addText(`${A.beta.toFixed(2)} × SPY's +${A.spy.toFixed(2)}%`, T({ x: 8.45, y: 5.2, w: 1.8, h: 0.35, fontSize: 13, color: MUTED, align: "center" }));
  s.addText("Returns in %, not prices, so every stock is on the same scale.", T({ x: 6.2, y: 5.95, w: 6.5, h: 0.4, fontSize: 16, color: SOFT }));
  s.addNotes("To tell a drift from a fair move, we first need to explain each move. Regression splits a move into parts. Each dot is one day: SPY's return across, Apple's down. SPY is a fund that holds the 500 largest US stocks, so it stands for the market. " +
    `The line through the dots has slope beta, ${A.beta.toFixed(2)}: when the market moves 1%, Apple moves about ${A.beta.toFixed(2)}% on average. ` +
    `On ${A.date} Apple rose ${A.ret.toFixed(1)}% while SPY rose ${A.spy.toFixed(2)}%. The market explains ${A.market.toFixed(1)}%, beta times SPY's move. The other ${(A.ret - A.market).toFixed(1)}% is left over. ` +
    "We work with percentage returns, not prices, so a $20 stock and a $500 stock are on the same scale.");
}

// 5. Groups after removing the market
{
  const s = content("Explaining a move", "EXPLAINING A MOVE", "Without the market, stocks still move in groups");
  s.addImage({ path: MF + "group_lines.png", x: 0.55, y: 1.55, w: 12.2, h: 3.42, altText: "Return with SPY's part removed, three groups of three stocks and one stock from each group" });
  const g = D.group_corr, names = ["Oil refiners", "Big banks", "Chip equipment", "One from each group"];
  [0.15, 0.39, 0.63, 0.87].forEach((f, i) => {
    const one = i === 3;
    s.addText(`correlation ${m(g[names[i]])}`, T({ x: 0.55 + 12.2 * f - 1.4, y: 5.1, w: 2.8, h: 0.45, fontSize: 18, bold: true, align: "center", color: one ? MUTED : TEAL }));
  });
  s.addText("After removing the market, similar companies still move together. Stocks from different groups don't.",
    T({ x: 0.6, y: 5.95, w: 12.1, h: 0.5, fontSize: 18 }));
  s.addNotes("Now take each stock's leftover, its move with the market part removed, and add it up over the past year. " +
    "Three oil refiners move almost as one: their leftovers correlate 0.90 on average. Big banks 0.72, chip-equipment makers 0.86. Take one stock from each group and the correlation is about zero. " +
    "So the leftover is not just noise. Part of it is shared with similar companies: the oil price for refiners, interest rates for banks. " +
    "Detail: beta was fitted on the year before the one shown. Fitting it on the same year would force every line to end near zero.\n\n" +
    "Picture: the 252 trading days before December 3, 2026.");
}

// 6. Regression step 2
{
  const s = content("Explaining a move", "EXPLAINING A MOVE", "Regression, step 2: a shared part and an own part");
  s.addText([R_("r"), S_("Apple"), R_("  =  β × r"), S_("SPY"), R_("  +  shared part  +  own part")], T({ x: 0.6, y: 1.7, w: 12.1, h: 0.6, fontSize: 26, fontFace: MATH }));
  const parts = [[0.6, 2.2, `+${A.ret.toFixed(1)}%`, `Apple, ${A.date}`, DARK], [3.3, 2.4, `+${A.market.toFixed(1)}%`, "market", GREY],
    [6.2, 2.9, `+${A.factors.toFixed(1)}%`, "shared with similar stocks", BLUE], [9.6, 2.9, `+${A.own.toFixed(1)}%`, "Apple's own", TEAL]];
  parts.forEach(([x, w, v, name, c], i) => {
    box(s, x, 2.8, w, 1.5, [{ text: v, options: { bold: true, fontSize: 28, breakLine: true } }, { text: name, options: { fontSize: 15 } }], { fill: c, color: WHITE });
    if (i < 3) s.addText(i === 0 ? "=" : "+", T({ x: x + w, y: 2.8, w: 0.5, h: 1.5, fontSize: 28, bold: true, align: "center", valign: "middle" }));
  });
  seg(s, 3.3, 4.55, 9.1, 4.55, { color: GREY, width: 1.5 });
  s.addText("Hedge these: they hit many stocks at once", T({ x: 3.3, y: 4.7, w: 5.8, h: 0.45, fontSize: 18, color: SOFT, align: "center" }));
  seg(s, 9.6, 4.55, 12.5, 4.55, { color: TEAL, width: 1.5 });
  s.addText("Bet on this one: does it come back?", T({ x: 9.6, y: 4.7, w: 2.9, h: 0.8, fontSize: 18, bold: true, color: TEAL, align: "center" }));
  s.addText("Is the residual from the predicted portion temporary? If it’s positive, will it become negative to meet the “true” value?", T({ x: 0.6, y: 5.85, w: 12.1, h: 0.85, fontSize: 18, color: SOFT }));
  s.addNotes(`Same day, one more split. Of Apple's ${(A.ret - A.market).toFixed(1)}% leftover, ${A.factors.toFixed(1)}% is shared with other stocks: it is what the same day's moves of similar stocks explain. Only ${A.own.toFixed(1)}% is Apple's own. ` +
    "This is the whole plan in one picture. The market part and the shared part hit many stocks at once, so we hedge them away. " +
    "Hedging means holding positions that offset each other: buy one refiner and short another, and a day when all refiners rise costs us nothing; what is left is only the part where they differ. The own part is the bet: if it was only pressure, it should partly come back. " +
    "Here the shared part comes from 15 statistical factors fitted on the past year. That method is called PCA, and we will meet it properly in a moment. " +
    `In numbers: Apple rose ${A.own.toFixed(1)} points more than the market and its peers explain. Does any of that gap reverse? Our hypothesis is that part of it is price pressure, and pressure should partly come back.`);
}

// =====================================================================================================
// C. FIRST TRY
pres.addSection({ title: "First try" });
// 7. First try
{
  const s = content("First try", "FIRST TRY (OCTOBER 2026)", "First Try: bet that the own part comes back");
  const f = D.first_test;
  s.addChart(pres.charts.LINE, [{ name: "First try", labels: f.dates, values: f.values }],
    Object.assign({ x: 0.5, y: 1.5, w: 7.7, h: 4.35, chartColors: [GREY], lineSize: 2.5, lineDataSymbol: "none", showLegend: false,
      catAxisLabelFrequency: 49, valAxisLabelFormatCode: "0" }, AX, valTitle("Total gain at 10×, %, not reinvested")));
  s.addText("Each day: measure each stock's own part from close to close; at the next open buy the biggest fallers, short the biggest risers, sell at that day's close. Daily price movements. Shared part: SPY + 3 statistical factors (PCA).",
    T({ x: 0.6, y: 5.9, w: 7.6, h: 0.95, fontSize: 15, color: SOFT }));
  tile(s, 8.6, 1.6, 4.1, 2.25);
  s.addText("Sharpe ratio", T({ x: 8.85, y: 1.78, w: 3.7, h: 0.4, fontSize: 20, bold: true, color: TEAL }));
  s.addText("= yearly return ÷ yearly swings", T({ x: 8.85, y: 2.25, w: 3.7, h: 0.4, fontSize: 18 }));
  s.addText(`S&P 500: ${D.spy_sharpe.toFixed(2)}.  About 1 is good.`, T({ x: 8.85, y: 2.95, w: 3.7, h: 0.4, fontSize: 16, color: SOFT }));
  s.addText(f.sharpe.toFixed(2), T({ x: 8.6, y: 4.1, w: 4.1, h: 0.9, fontSize: 54, bold: true, color: ORANGE }));
  s.addText(`first try's Sharpe · ${f.pct_per_year_10x.toFixed(1)}% a year at 10×, not reinvested`, T({ x: 8.6, y: 5.0, w: 4.1, h: 0.7, fontSize: 16 }));
  s.addText("10× = $10M of capital holding $100M of positions", T({ x: 8.6, y: 5.95, w: 4.1, h: 0.7, fontSize: 15, color: MUTED }));
  s.addNotes("The first try came straight from the book 151 Trading Strategies: a residual reversal. Every day, take each stock's own part, its move after the market and 3 statistical factors are removed, " +
    "buy the stocks whose own part fell the most and short the ones that rose the most, at the next morning's open, and sell at that day's close. " +
    "PCA, principal component analysis, finds the few patterns that best summarize how all the stocks move together. Each pattern is a factor, and each stock has a loading factor on it. " +
    "To score a strategy we use the Sharpe ratio: the yearly return divided by the yearly swings. It does not change with leverage, so it measures the quality of the idea. " +
    `The S&P 500 had ${D.spy_sharpe.toFixed(2)} over these years; about 1 is good. The first try scored ${f.sharpe.toFixed(2)}, about ${f.pct_per_year_10x.toFixed(1)}% a year at 10 times leverage without reinvesting; reinvested, the swings at 10 times would have eaten all of it (about −0.4% a year), ` +
    "which means $10 million of capital holding $100 million of positions, as a trading firm would. That is close to nothing. Is it even different from zero?\n\n" +
    `History: archived first test, ${f.start} to ${f.end}, 200 stocks, 120-day window, SPY + 3 factors, close to close.`);
}

// 8. How sure are we? The block bootstrap (asked December 15)
{
  const s = content("First try", "FIRST TRY · HOW SURE ARE WE?", "How sure are we? Re-run history from 60-day stretches");
  const B = D.boot_first, X = 0.6, Wd = 6.5;
  const step = (n, y, t) => {
    numberDot(s, X, y, n);
    s.addText(t, T({ x: X + 0.6, y: y - 0.04, w: Wd - 0.6, h: 0.5, fontSize: 16, valign: "middle" }));
  };
  step(1, 1.6, `Real history: ${B.days.toLocaleString("en-US")} trading days, oldest to newest`);
  historyStrip(s, X, 2.2, Wd, 0.42);
  B.years.forEach((f, i) => s.addText(String(2018 + 2 * i), T({ x: X + f * Wd - 0.3, y: 2.67, w: 0.6, h: 0.28, fontSize: 12, color: MUTED, align: "center" })));
  const bw = (60 / B.days) * Wd;
  s.addShape(pres.shapes.RECTANGLE, { x: X + B.starts[0] * Wd, y: 2.14, w: bw, h: 0.54, fill: { color: WHITE, transparency: 100 }, line: { color: ORANGE, width: 2.25 } });
  step(2, 3.2, `Pick a random 60-day stretch (about 3 months), ${B.blocks} times, repeats allowed, and glue them together`);
  rerunStrip(s, X, 3.85, Wd, 0.42, B.starts, B.days);
  s.addShape(pres.shapes.RECTANGLE, { x: X, y: 3.79, w: Wd / B.starts.length, h: 0.54, fill: { color: WHITE, transparency: 100 }, line: { color: ORANGE, width: 2.25 } });
  s.addText("one re-run: a new history of the same length", T({ x: X, y: 4.32, w: Wd, h: 0.3, fontSize: 12, color: MUTED }));
  step(3, 4.85, "Score the re-run: its Sharpe ratio");
  step(4, 5.45, "Repeat 1,000 times. The middle 95% of the scores is the interval");
  // the first try's 1,000 re-runs
  const yb = 4.35, hx = 7.75, hw = 4.95;
  s.addText("The first try, re-run 1,000 times", T({ x: hx, y: 1.6, w: hw, h: 0.4, fontSize: 16, bold: true }));
  const xp = histo(s, { x: hx, yb, w: hw, h: 2.0, lo: B.lo, step: B.step, counts: B.counts, max: 90, low: B.low, high: B.high });
  [-1, 0, 1, 2].forEach((v) => s.addText(String(v).replace("-", "−"), T({ x: xp(v) - 0.3, y: yb + 0.06, w: 0.6, h: 0.28, fontSize: 13, color: MUTED, align: "center" })));
  s.addText("Sharpe ratio of each re-run", T({ x: hx, y: yb + 0.34, w: hw, h: 0.3, fontSize: 12, color: MUTED, align: "center" }));
  seg(s, xp(0), yb, xp(0), yb - 2.15, { color: ORANGE, width: 2, dashType: "dash" });
  s.addText("zero", T({ x: xp(0) - 0.8, y: yb - 2.17, w: 0.72, h: 0.3, fontSize: 14, bold: true, color: ORANGE, align: "right" }));
  s.addText([{ text: `${B.sharpe.toFixed(2)} (${m(B.low)} to ${m(B.high)})`, options: { bold: true, fontSize: 20, color: TEAL, breakLine: true } },
    { text: "Zero is inside the interval: the first try could be luck.", options: { bold: true, fontSize: 17, color: ORANGE } }],
    T({ x: hx, y: 4.95, w: hw, h: 1.0 }));
  tile(s, 0.6, 6.15, 12.1, 0.72);
  s.addText(`Why stretches, not single days? Calm and stormy weeks come in runs, like March 2020. Re-running single days breaks the runs and makes us too sure: ${m(B.single_low)} to ${m(B.single_high)}.`,
    T({ x: 0.8, y: 6.15, w: 11.7, h: 0.72, fontSize: 15, valign: "middle" }));
  s.addNotes("How sure are we that a Sharpe ratio is real and not luck? We only have one history, so we make new ones out of it. " +
    `Take the ${B.days.toLocaleString("en-US")} trading days of the first try. Pick a random stretch of 60 trading days, about three months, and do it ${B.blocks} times, allowing the same stretch to be picked twice. Glue the stretches together: that is a new history of the same length, one re-run. Score it. ` +
    "Do this 1,000 times. Most re-runs score near the real Sharpe; some are luckier, some unluckier. The middle 95% of the scores is the 95% interval: a range we are fairly confident contains the true Sharpe. " +
    "Why stretches and not single days? Markets have calm and stormy periods that last weeks, like March 2020. If we shuffled single days, a stormy week would be scattered across the re-run and the re-runs would look too similar to each other, so the interval would be too narrow. " +
    `For the first try, single days would give ${m(B.single_low)} to ${m(B.single_high)}; 60-day stretches give ${m(B.low)} to ${m(B.high)}. ` +
    `The first try scored ${B.sharpe.toFixed(2)}, and its interval runs from ${m(B.low)} to ${m(B.high)}. Zero is inside, so we can't tell it from luck. ` +
    "Every interval in this talk is made this way. When we compare two versions, we re-run the same days for both and look at the gap; more on that later. " +
    "So the first try is no better than nothing. Why did it fail?\n\n" +
    `Re-runs: 60-day stretches with random starts, wrapping around the end of history (a circular block bootstrap), seed 0; the first try's archived daily returns, ${B.start} to ${B.end}. The orange box marks the first stretch drawn in the re-run shown.`);
}

// 9. Too coarse
{
  const s = content("First try", "WHY IT FAILED", "Daily data is too coarse");
  s.addImage({ path: MF + "coarse.png", x: 0.5, y: 1.9, w: 7.9, h: 3.69, altText: "Illustration of one day's price path with a late push that partly reverses the next morning" });
  s.addText("Daily data sees one number per day: close to close.", T({ x: 8.75, y: 1.9, w: 3.95, h: 0.9, fontSize: 18 }));
  s.addText("And the first try traded at the next open: by then, the overnight give-back had already happened.", T({ x: 8.75, y: 3.05, w: 3.95, h: 1.3, fontSize: 18, color: SOFT }));
  s.addText("So zoom in: measure the late move, trade at 3:50, sell at the next open.", T({ x: 8.75, y: 4.65, w: 3.95, h: 1.2, fontSize: 20, bold: true, color: TEAL }));
  s.addNotes("This is an illustration, not data. Picture one stock on one day. It drifts during the day, then in the last hour someone needs to buy a lot, say a fund that must own the stock by the close, and pushes the price up. " +
    "Nothing changed about the company, so the next morning part of that push comes back. " +
    "Obvious small mistakes get corrected within seconds by fast traders. What lingers is pressure from large orders, which fades over hours while information spreads. " +
    "A daily strategy sees only close to close, so the push is buried inside a whole day of other moves. And our first test measured a full day's move and waited until the next open to trade. " +
    "What if the reversal had already happened by then? It had: the give-back happens overnight, before the open. So we tried entering at 3:50 instead, and the next morning's open became our exit.");
}

// 10. Where the trade sits
{
  const s = content("First try", "ZOOMING IN", "Zoom in: where the trade sits in the day");
  const y = 3.0;
  s.addShape(pres.shapes.RECTANGLE, { x: 0.9, y, w: 4.4, h: 0.55, fill: { color: "E4ECEB" }, line: { color: "E4ECEB" } });
  s.addShape(pres.shapes.RECTANGLE, { x: 5.3, y, w: 2.2, h: 0.55, fill: { color: "FBE3D6" }, line: { color: "FBE3D6" } });
  s.addShape(pres.shapes.RECTANGLE, { x: 7.5, y, w: 0.6, h: 0.55, fill: { color: "BFD8D5" }, line: { color: "BFD8D5" } });
  s.addShape(pres.shapes.RECTANGLE, { x: 8.1, y, w: 4.3, h: 0.55, fill: { color: "2E3E3D" }, line: { color: "2E3E3D" } });
  s.addText("Trading day", T({ x: 1.1, y, w: 4.0, h: 0.55, fontSize: 15, color: "333333", valign: "middle" }));
  s.addText("Prices get deviated", T({ x: 5.4, y, w: 2.05, h: 0.55, fontSize: 14, color: "A4441A", valign: "middle", bold: true }));
  s.addText("Overnight: little trading", T({ x: 8.3, y, w: 4.0, h: 0.55, fontSize: 15, color: WHITE, valign: "middle" }));
  const marks = [[0.9, "9:30", "Opening auction", false], [7.5, "3:50 pm", "We measure the late move and trade", true],
    [8.1, "4:00 pm", "Closing auction", false], [12.4, "9:30 next day", "We sell everything in the opening auction", true]];
  marks.forEach(([x, time, what, ours], i) => {
    const above = i % 2 === 1;
    s.addShape(pres.shapes.LINE, { x, y: above ? y - 0.55 : y + 0.55, w: 0, h: above ? 0.55 : 0.25, line: { color: ours ? TEAL : "8A8A8A", width: 2 } });
    const align = x > 12 ? "right" : x < 1 ? "left" : "center";
    const bx = x > 12 ? 10.0 : x < 1 ? 0.6 : x - 1.3;
    s.addText([{ text: time, options: { bold: true, breakLine: true } }, { text: what }],
      T({ x: bx, y: above ? y - 1.45 : y + 0.88, w: 2.6, h: 0.85, fontSize: 14, color: ours ? TEAL : SOFT, align, valign: above ? "bottom" : "top" }));
  });
  seg(s, 0.9, y - 0.16, 7.5, y - 0.16, { color: SOFT, width: 1.25, beginArrowType: "oval", endArrowType: "oval" });
  s.addText("Volume-weighted average price since 9:30 (VWAP)", T({ x: 0.9, y: y - 0.52, w: 5.2, h: 0.32, fontSize: 13, color: SOFT }));
  s.addShape(pres.shapes.LINE, { x: 7.5, y: y + 1.75, w: 4.9, h: 0, line: { color: TEAL, width: 2, beginArrowType: "oval", endArrowType: "triangle" } });
  s.addText("Our position: held from 3:50 pm to the next open", T({ x: 7.5, y: y + 1.85, w: 4.9, h: 0.35, fontSize: 14, color: TEAL, align: "center" }));
  s.addText([{ text: "Size: ", options: { bold: true, color: TEAL } }, { text: "$10M of capital × 10 = $100M of positions, about 190 stocks, about $0.5M each" }],
    T({ x: 0.6, y: 5.95, w: 12.1, h: 0.5, fontSize: 18 }));
  s.addNotes("US stocks trade from 9:30 to 4:00. The first and last prices of the day are set in auctions, where everyone's orders are matched at one price. " +
    "The bracket marks the volume-weighted average price, the average price of every share traded from 9:30 to 3:50. The late move compares the 3:50 price with it. " +
    "In the last stretch of the day, big orders push prices around: funds that must trade at the close, rebalancing, people closing positions. " +
    "At 3:50 we measure how far each stock has been pushed, trade, hold overnight, and sell everything in the next morning's opening auction. Nothing is held during the day. " +
    "Size: an institution with $10 million of capital at 10 times leverage, so $100 million of positions spread over about 190 stocks. All results are before trading fees; a professional trading firm pays far less than a retail investor.");
}

// 11. The pattern
{
  const s = content("First try", "ZOOMING IN", "A small part of the late move comes back by morning");
  const dc = D.deciles, labels = dc.late_bps.map((v) => (v > 0 ? "+" : "−") + Math.abs(Math.round(v)));
  s.addChart(pres.charts.BAR, [
    { name: "Rose", labels, values: dc.next_bps.map((v) => (v > 0 ? v : 0)) },
    { name: "Fell", labels, values: dc.next_bps.map((v) => (v < 0 ? v : 0)) },
  ], Object.assign({ x: 0.5, y: 1.5, w: 8.3, h: 5.2, barDir: "col", barGrouping: "stacked", barGapWidthPct: 35, chartColors: [BLUE, ORANGE],
    showLegend: false, valAxisMinVal: -1, valAxisMaxVal: 2, valAxisMajorUnit: 0.5, valAxisLabelFormatCode: "0.0" }, AX,
    valTitle("Move by the next open, bps"), catTitle("Late move today, in tenths (average of each tenth, bps)")));
  s.addText(sg(dc.next_bps[0], 1) + " bps", T({ x: 9.1, y: 1.8, w: 3.6, h: 0.75, fontSize: 40, bold: true, color: BLUE }));
  s.addText("by the next open, for stocks pushed down most at the end of the day", T({ x: 9.1, y: 2.55, w: 3.6, h: 0.8, fontSize: 16, color: SOFT }));
  const worst = Math.min(...dc.next_bps.slice(5));
  s.addText(`${m(dc.next_bps[9], 1)} to ${m(worst, 1)} bps`, T({ x: 9.1, y: 3.65, w: 3.6, h: 0.6, fontSize: 30, bold: true, color: ORANGE }));
  s.addText("for stocks pushed up", T({ x: 9.1, y: 4.25, w: 3.6, h: 0.4, fontSize: 16, color: SOFT }));
  s.addText("1 bp = 0.01%. Tiny per stock, but it repeats for ~190 stocks every night.", T({ x: 9.1, y: 5.15, w: 3.6, h: 1.0, fontSize: 18, bold: true, color: TEAL }));
  s.addNotes("This is the pattern the whole strategy trades. Every night since 2017, we sort the stocks by their late move: how far the price at 3:50 is from the day's average traded price, with the market's part removed. " +
    "Then we split them into ten equal groups, from pushed down most to pushed up most, and look at what each group does by the next morning's opening auction. " +
    "Both moves are measured against the average stock that night, so a night when everything rises doesn't count. " +
    `Stocks pushed down hardest rose ${dc.next_bps[0].toFixed(1)} basis points by the open. Stocks pushed up slipped back. A basis point is one hundredth of a percent. ` +
    "Losers bounce more than winners fall, and only about 1% of the late move comes back. Tiny per stock, but it is consistent across about 190 stocks and thousands of nights, and that consistency is what a hedged book can harvest. " +
    `Read one bar: after adjusting for the market, the bottom tenth lagged the average stock by ${Math.abs(Math.round(dc.late_bps[0]))} basis points at 3:50, and by the open it had regained just ${dc.next_bps[0].toFixed(1)}. How can we isolate something that small? By hedging away everything else, which needs good peers.\n\n` +
    "All entries to December 3, 2026; tonight's earnings reporters excluded.");
}

// =====================================================================================================
// D. BETTER PEERS, WITH TOPOLOGY
pres.addSection({ title: "Better peers" });
// 12. What explains a stock
{
  const s = content("Better peers", "BETTER PEERS", "What explains a stock's daily moves?");
  const v = D.variance;
  s.addText("A typical stock's daily ups and downs over the past year, split by regression", T({ x: 0.6, y: 1.6, w: 12.1, h: 0.4, fontSize: 16, color: SOFT }));
  const parts = [["Market", v.market, GREY], ["Shared with other stocks (15 factors)", v.factors_15, BLUE], ["Own", v.own, TEAL]];
  let x = 0.6;
  parts.forEach(([name, share, c]) => {
    const w = 12.1 * share;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 2.15, w, h: 0.95, fill: { color: c }, line: { color: WHITE, width: 2 } });
    s.addText(`${name}  ${pc(share * 100)}`, T({ x: x + 0.12, y: 2.15, w: w - 0.24, h: 0.95, fontSize: 17, bold: true, color: WHITE, valign: "middle" }));
    x += w;
  });
  const k = v.residual_explained_by_k;
  tile(s, 0.6, 3.55, 5.85, 2.0);
  s.addText("PCA factors", T({ x: 0.85, y: 3.72, w: 5.4, h: 0.4, fontSize: 20, bold: true, color: BLUE }));
  s.addText(`Patterns built from all 200 stocks at once. 3 factors explain ${pc(k[2] * 100)} of what the market leaves; 15 explain ${pc(k[14] * 100)}.`,
    T({ x: 0.85, y: 4.2, w: 5.4, h: 1.2, fontSize: 17 }));
  tile(s, 6.85, 3.55, 5.85, 2.0);
  s.addText("Peers", T({ x: 7.1, y: 3.72, w: 5.4, h: 0.4, fontSize: 20, bold: true, color: TEAL }));
  s.addText("A refiner is best explained by other refiners. Close stocks explain close stocks, as in pairs trading.",
    T({ x: 7.1, y: 4.2, w: 5.4, h: 1.2, fontSize: 17 }));
  s.addText("How do we find each stock's closest peers from the data alone?", T({ x: 0.6, y: 5.95, w: 12.1, h: 0.5, fontSize: 20, bold: true, color: TEAL }));
  s.addNotes(`Over the past year, the market explains about ${pc(v.market * 100)} of a typical stock's daily ups and downs. Another ${pc(v.factors_15 * 100)} is shared with other stocks, and the rest, about ${pc(v.own * 100)}, is the stock's own. ` +
    "The first try used PCA for the shared part. PCA builds each factor from all 200 stocks at once, so a factor is a broad average. " +
    `With 3 factors it explains only ${pc(k[2] * 100)} of what the market leaves behind; even 15 factors explain ${pc(k[14] * 100)}. ` +
    "The alternative is the pairs-trading intuition: an oil refiner is best explained by the other refiners. Close stocks explain close stocks. " +
    "So the question becomes: how do we find each stock's closest peers, without being told the industries? That is where topology comes in.");
}

// 13. Stocks as points
{
  const s = content("Better peers", "BETTER PEERS: TOPOLOGY", "Stocks as points: close points move together");
  s.addImage({ path: MF + "stock_map.png", x: 0.5, y: 1.5, w: 6.1, h: 5.25, altText: "Map of the 200 stocks with five named groups highlighted" });
  s.addText("Each stock is a point.", T({ x: 7.0, y: 1.7, w: 5.7, h: 0.5, fontSize: 22, bold: true }));
  s.addText("Its coordinates: its last 252 daily returns, with the market part removed.", T({ x: 7.0, y: 2.3, w: 5.7, h: 0.8, fontSize: 18, color: SOFT }));
  s.addText("d = √(2(1 − ρ))", T({ x: 7.0, y: 3.3, w: 5.7, h: 0.55, fontSize: 26, fontFace: MATH, color: TEAL }));
  s.addText("distance between two stocks; ρ = their correlation", T({ x: 7.0, y: 3.88, w: 5.7, h: 0.4, fontSize: 15, color: MUTED }));
  s.addTable([
    [hdr("ρ"), hdr("d"), hdr("meaning")],
    [cc("1"), cc("0"), { text: "move as one" }],
    [cc("0"), cc("1.41"), { text: "unrelated" }],
    [cc("−1"), cc("2"), { text: "move opposite" }],
  ], Object.assign({ x: 7.0, y: 4.45, w: 5.4, colW: [1.2, 1.2, 3.0], rowH: 0.42, fontSize: 16 }, TABLE));
  s.addText("The map squeezes 252 dimensions into 2, so it is only a sketch. December 3, 2026.",
    T({ x: 7.0, y: 6.3, w: 5.7, h: 0.5, fontSize: 13, color: MUTED }));
  s.addNotes("Here is the idea that turns stocks into a shape. Each stock becomes a point. Its coordinates are its last 252 daily returns, about one year, with the market's part removed. So each point lives in 252 dimensions. " +
    "Two stocks that move together are close; two unrelated stocks are far apart. The distance is a simple function of their correlation: correlation 1 gives distance 0, correlation 0 gives 1.41, correlation minus 1 gives 2. " +
    "This map squeezes the 252 dimensions down to 2 so we can look at it, which distorts it. But you can already see the refiners, the banks, the chip-equipment makers and the card networks sitting together. " +
    "Topology asks: what is the shape of this cloud of points?");
}

// 14. Filtration
{
  const s = content("Better peers", "BETTER PEERS: TOPOLOGY", "Link stocks as the allowed distance grows");
  s.addImage({ path: MF + "filtration.png", x: 0.55, y: 1.5, w: 12.2, h: 4.07, altText: "The same map with links drawn at three distance thresholds" });
  s.addText("Small distance: only tight pairs link. Larger: clumps grow and merge, until one giant clump.", T({ x: 0.6, y: 5.8, w: 12.1, h: 0.45, fontSize: 18 }));
  s.addText("H0 records each merge, and the distance it happens at. How do we find the “optimal” distance?", T({ x: 0.6, y: 6.3, w: 12.1, h: 0.45, fontSize: 18, bold: true, color: TEAL }));
  const fl = D.filtration;
  s.addNotes("Now draw a link between two stocks whenever their distance is below some threshold, and slowly raise the threshold. " +
    `At ${fl[0].threshold.toFixed(2)}, correlation above ${fl[0].corr.toFixed(2)}, only tight pairs and small clumps link; ${fl[0].alone} stocks are still alone. ` +
    `At ${fl[1].threshold.toFixed(2)} the clumps grow, the largest has ${fl[1].largest} stocks. At ${fl[2].threshold.toFixed(2)}, everything has run together into one clump of ${fl[2].largest}. ` +
    "This growing network is called a filtration. Topology tracks what happens as it grows. H0, the zero-dimensional homology, is a fancy name for something simple: the clumps, which topologists call connected components, and the distance at which each one merges into another. " +
    "The problem: no single threshold is right. Too small and most stocks have no peers; too big and everything is one blob.");
}

// 15. HDBSCAN on the tree
{
  const s = content("Better peers", "BETTER PEERS: TOPOLOGY", "Keep the groups that last: HDBSCAN on the H0 tree");
  s.addImage({ path: MF + "tree.png", x: 0.55, y: 1.45, w: 12.2, h: 4.18, altText: "Tree of merges for all 200 stocks with HDBSCAN groups coloured" });
  const G = D.groups_today;
  const tx = [["Each join is two clumps merging (H0). Its height is the distance."],
    ["HDBSCAN keeps the branches that last longest before joining a bigger one. No cut height to pick."],
    [`December 3: ${G.groups} groups, the largest ${G.largest} stocks. ${pc((1 - G.grouped_share) * 100)} of stocks have no close peer.`]];
  tx.forEach(([t], i) => {
    tile(s, 0.6 + i * 4.1, 5.8, 3.9, 0.98);
    s.addText(t, T({ x: 0.75 + i * 4.1, y: 5.8, w: 3.6, h: 0.98, fontSize: 15, valign: "middle", color: i === 1 ? TEAL : INK, bold: i === 1 }));
  });
  s.addNotes("Record every merge of the growing network and you get this tree. Each stock is a leaf at the bottom; each join is two clumps merging, and its height is the distance where it happens. " +
    "It is the H0 picture, and it is the same as single-linkage clustering. " +
    "How do we pick groups from it? Cutting it at one height has the problem we just saw. HDBSCAN reads the tree by persistence instead: it scores each branch by how many stocks stay together, and for how long, as the distance threshold changes, and keeps the branches with the best scores. Follow the refiners from the earlier slide: they join early and stay together, so they score well. " +
    "So each group is chosen at its own height, and the number of groups is not chosen by us at all. " +
    `On December 3 that gives ${G.groups} groups, the largest with ${G.largest} stocks, and about ${pc((1 - G.grouped_share) * 100)} of the stocks are left without a close peer: they get no group. ` +
    "Coloured: the five named groups; other groups in teal; grey links are not inside a group. Groups are rebuilt every day from the past 252 days, and the smallest allowed group is 2 stocks.");
}

// 16. One cut chains
{
  const s = content("Better peers", "BETTER PEERS: TOPOLOGY", "One cut of the tree chains; persistence doesn't");
  const pts = [[1.0, 3.5], [1.9, 2.7], [2.9, 2.35], [3.9, 2.6], [4.7, 3.3], [5.0, 4.3]];
  pts.slice(1).forEach(([x, y], i) => seg(s, pts[i][0] + 0.2, pts[i][1] + 0.2, x + 0.2, y + 0.2, { color: TEAL, width: 2.5 }));
  pts.forEach(([x, y], i) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: 0.4, h: 0.4, fill: { color: WHITE }, line: { color: TEAL, width: 2.5 } });
    s.addText("ABCDEF"[i], T({ x, y, w: 0.4, h: 0.4, fontSize: 14, bold: true, align: "center", valign: "middle", color: TEAL }));
  });
  seg(s, 1.2, 3.9, 5.0, 4.5, { color: ORANGE, width: 1.5, dashType: "dash" });
  s.addText("A and F are far apart", T({ x: 2.3, y: 4.4, w: 2.6, h: 0.35, fontSize: 14, color: ORANGE }));
  s.addText("One cut joins stocks through chains of close neighbours, so A and F land in one group. Choosing a smaller distance will lead to a more optimal group, but we might run into this same issue with another example if we only have one overall linking distance",
    T({ x: 0.6, y: 5.0, w: 5.3, h: 1.75, fontSize: 15, color: SOFT }));
  const oc = H["H0 tree, one cut"], tg = H["TDA groups"];
  s.addTable([
    [{ text: "", options: { fill: { color: TEAL } } }, hdr("One cut"), hdr("Persistence (HDBSCAN)")],
    [{ text: "Largest group, typical day" }, cc("45 stocks"), cc("13 stocks", { bold: true })],
    [{ text: "Sharpe of the hedged book" }, cc(oc.sharpe.toFixed(2)), cc(tg.sharpe.toFixed(2), { bold: true })],
    [{ text: "% a year at 10×" }, cc(pc(oc.pct)), cc(pc(tg.pct), { bold: true })],
  ], Object.assign({ x: 6.2, y: 1.9, w: 6.5, colW: [2.9, 1.4, 2.2], rowH: 0.62, fontSize: 16 }, TABLE));
  s.addText(`Gain from persistence: ${iv(HD["persistence selection minus one cut of the same tree"])}.`, T({ x: 6.2, y: 4.6, w: 6.5, h: 0.45, fontSize: 18, bold: true, color: TEAL }));
  s.addText("Same tree, same bet. Only the way groups are read from the tree differs.", T({ x: 6.2, y: 5.2, w: 6.5, h: 0.8, fontSize: 16, color: SOFT }));
  s.addNotes("Why persistence matters. Single linkage joins two clumps as soon as any one pair between them is close. So if you cut the tree at one height, stocks chain: A is close to B, B to C, and so on, and A ends up grouped with F even though they barely move alike. " +
    "On a typical day one cut makes a 45-stock group; read by persistence, the largest group has about 13. " +
    `Same tree, same bet, only the grouping differs, and the hedged book goes from a Sharpe of ${oc.sharpe.toFixed(2)} to ${tg.sharpe.toFixed(2)}. ` +
    `The yearly gain looks similar, ${pc(oc.pct)} against ${pc(tg.pct)}, because the one-cut book makes about the same money with far bigger swings: its hedge is worse. ` +
    "This is the cleanest result about topology in the project.\n\nBook: the TDA half alone, night, fast timing. Group sizes: studies 30 and 56.");
}

// 17. Persistence diagram H0
{
  const s = content("Better peers", "BETTER PEERS: TOPOLOGY", "Real stocks merge early; scrambled ones don't");
  s.addImage({ path: MF + "persistence_h0.png", x: 0.5, y: 2.0, w: 8.4, h: 3.29, altText: "H0 persistence diagrams, real stocks and the same stocks with links scrambled" });
  const P = D.persistence;
  const txt = [["Each dot is one merge. Its height is the distance at which it happens.", INK, false],
    [`Real: ${P.real.h0.below_1} of ${P.real.h0.count} merges happen below distance 1 (correlation above 0.5).`, INK, false],
    [`Scrambled: none below ${P.scrambled.h0.min_death.toFixed(2)}.`, INK, false],
    [`First merge: ${D.first_merge[0]} and ${D.first_merge[1]} at ${D.first_merge[2].toFixed(2)}, one company's two share classes.`, TEAL, true]];
  txt.forEach(([t, c, b], i) => s.addText(t, T({ x: 9.2, y: 1.9 + i * 1.15, w: 3.5, h: 1.0, fontSize: 16, color: c, bold: b })));
  s.addNotes("A persistence diagram is a compact picture of the whole tree. Each dot is one merge: it is born at distance 0, as a single stock, and dies at the height where it joins another clump. " +
    `On real stocks, ${P.real.h0.below_1} of the ${P.real.h0.count} merges happen below distance 1, which means a correlation above one half. ` +
    `Now scramble each stock's history in time, which keeps each stock's ups and downs but destroys who moves with whom. Then nothing merges before ${P.scrambled.h0.min_death.toFixed(2)}. ` +
    `So the groups are real structure, not chance. The very first merge is ${D.first_merge[0]} and ${D.first_merge[1]}, Alphabet's two share classes: a good sanity check.\n\nDecember 3, 2026.`);
}

// 18. Random groups
{
  const s = content("Better peers", "CHECK (FIRST VERSION OF THE BOOK, STUDY 19)", "Random groups of the same sizes don't come close");
  const R = D.random_groups;
  const x0 = 0.9, xw = 7.5, yb = 5.6, hh = 3.6, lo = 1.2, hi = 2.4;
  const xp = (v) => x0 + ((v - lo) / (hi - lo)) * xw;
  R.bins.forEach((b, i) => {
    const e = parseFloat(b), c = R.counts[i];
    if (e < lo || c === 0) return;
    const h = (c / 100) * hh;
    s.addShape(pres.shapes.RECTANGLE, { x: xp(e) + 0.02, y: yb - h, w: (0.1 / (hi - lo)) * xw - 0.04, h, fill: { color: "C9C9C9" }, line: { color: "C9C9C9" } });
  });
  seg(s, x0, yb, x0 + xw, yb, { color: "8A8A8A", width: 1 });
  for (let v = 1.2; v <= 2.41; v += 0.2) {
    s.addText(v.toFixed(1), T({ x: xp(v) - 0.3, y: yb + 0.08, w: 0.6, h: 0.3, fontSize: 13, color: MUTED, align: "center" }));
  }
  s.addText("Sharpe of the hedged book", T({ x: x0, y: yb + 0.42, w: xw, h: 0.35, fontSize: 13, color: MUTED, align: "center" }));
  [[R.sectors, ORANGE, `Sectors ${R.sectors.toFixed(2)}`], [R.tda, TEAL, `TDA ${R.tda.toFixed(2)}`]].forEach(([v, c, label]) => {
    seg(s, xp(v), yb, xp(v), yb - 3.85, { color: c, width: 2.5 });
    s.addText(label, T({ x: xp(v) - 1.0, y: yb - 4.25, w: 2.0, h: 0.35, fontSize: 15, bold: true, color: c, align: "center" }));
  });
  s.addText(`${R.n} random groupings`, T({ x: xp(1.85), y: 3.9, w: 2.2, h: 0.35, fontSize: 14, color: MUTED }));
  s.addText(`${R.n} random groupings: same group sizes, members drawn at random within each sector.`, T({ x: 9.0, y: 1.8, w: 3.7, h: 1.3, fontSize: 16 }));
  s.addText(`Best of ${R.n}: ${R.max.toFixed(2)}`, T({ x: 9.0, y: 3.2, w: 3.7, h: 0.45, fontSize: 18, bold: true, color: MUTED }));
  s.addText(`TDA: ${R.tda.toFixed(2)} (40% a year at 10×)`, T({ x: 9.0, y: 3.7, w: 3.7, h: 0.45, fontSize: 18, bold: true, color: TEAL }));
  s.addText([{ text: "The shape picks the right members, not just the right sizes.", options: { bold: true, color: TEAL, fontSize: 18, breakLine: true } },
    { text: "There is inherent shared reversing feature based off market timing though.", options: { color: SOFT, fontSize: 16 } }],
    T({ x: 9.0, y: 4.5, w: 3.7, h: 2.0, paraSpaceBefore: 6 }));
  s.addNotes("One more check that the groups mean something. Maybe any small groups would hedge as well? " +
    `We kept the exact group sizes TDA chose each day but filled them with random stocks from the same sector, ${R.n} times. ` +
    `Random small groups do beat whole sectors, median ${R.median.toFixed(2)} against ${R.sectors.toFixed(2)}, because a small group is a tighter hedge. But the best of the ${R.n} random groupings reached ${R.max.toFixed(2)}, and TDA's groups got ${R.tda.toFixed(2)}. ` +
    "So it is the members that matter, not just the sizes. " +
    "This test was run on the first version of the book with older data, which is why its numbers are lower than today's; the first version made about 40% a year at 10 times.");
}

// =====================================================================================================
// E. THE NIGHT ARM
pres.addSection({ title: "The night arm" });
// 19. Hedges
{
  const s = content("The night arm", "THE NIGHT ARM", "Hedging is where the shape helps");
  const rows = [["Market only", "market only, TDA's stocks", GREY], ["One cut of the H0 tree", "H0 tree, one cut", "9CC9C3"], ["Sectors", "sectors, TDA's stocks", GREY],
    ["Plain clustering", "plain clustering, matched count", GREY], ["TDA groups", "TDA groups", TEAL], ["PCA, 15 factors", "PCA 15", GREY],
    ["TDA + PCA, 50/50 (the book)", "TDA + PCA (the book)", DARK]];
  s.addText("Sharpe ratio (% a year at 10×), night, filled at the 3:50 price", T({ x: 4.0, y: 1.5, w: 6.5, h: 0.35, fontSize: 13, color: MUTED }));
  hbars(s, rows.map(([label, k, c]) => ({ label, value: H[k].sharpe, color: c, text: `${H[k].sharpe.toFixed(2)} (${pc(H[k].pct)})`, bold: k.startsWith("TDA") })),
    { x: 0.6, y: 1.9, labelW: 3.4, barW: 4.4, rowH: 0.64, max: 5, valW: 1.7, fontSize: 16 });
  const cm = [[`TDA groups beat sectors by ${sg(HD["TDA groups minus sectors"].diff)}`, INK], ["PCA alone is a little ahead of TDA alone", INK],
    [`Together is best: ${sg(HD["the book (TDA + PCA) minus PCA 15"].diff)} over PCA alone`, TEAL]];
  cm.forEach(([t, c], i) => s.addText(t, T({ x: 10.45, y: 2.0 + i * 1.45, w: 2.3, h: 1.2, fontSize: 16, color: c, bold: c === TEAL })));
  s.addNotes("Now the payoff of the topology. Same bet, same stocks, same timing; only what we hedge against changes. " +
    `Hedging against the market alone gives a Sharpe of ${H["market only, TDA's stocks"].sharpe.toFixed(2)}. Sectors, the standard industry labels, ${H["sectors, TDA's stocks"].sharpe.toFixed(2)}. TDA's groups, ${H["TDA groups"].sharpe.toFixed(2)}: ` +
    `${sg(HD["TDA groups minus sectors"].diff)} over sectors, with a 95% interval of ${m(HD["TDA groups minus sectors"].low)} to ${m(HD["TDA groups minus sectors"].high)}. ` +
    `A plain correlation clustering cut to the same number of groups gets ${H["plain clustering, matched count"].sharpe.toFixed(2)}, close behind. PCA with 15 factors alone gets ${H["PCA 15"].sharpe.toFixed(2)}, a little more than TDA alone. ` +
    `The best is both: half the book hedged with TDA groups, half with PCA, ${H["TDA + PCA (the book)"].sharpe.toFixed(2)}, which is ${iv(HD["the book (TDA + PCA) minus PCA 15"])} over PCA alone. ` +
    `Pause on one detail: PCA alone makes ${pc(H["PCA 15"].pct)} a year at 10 times, the blend ${pc(H["TDA + PCA (the book)"].pct)}. Why does the blend have the higher Sharpe ratio? Its returns swing less: the two hedges make different mistakes, which partly cancel. ` +
    "The next slides show exactly how one half is built.\n\nThe market-only and sector books use the same stocks as the TDA half. " + SRC);
}

// 20. Four steps
{
  const s = content("The night arm", "THE NIGHT ARM", "The night arm in four steps");
  box(s, 0.6, 1.55, 12.1, 0.55, "Each morning, from the past 252 days: β to SPY, volatility σ, 15 PCA loading factors, TDA groups", { fill: PALE, fontSize: 16, color: SOFT });
  const steps = [["Late move → rank", "s = ln(price at 3:50 ÷ average price since 9:30)", "rank r from −½ to +½"],
    ["Regress the rank", "r = X b + e", "X: what we hedge, groups or factors"],
    ["Bet against the leftover", "h = −w e ÷ Σ|w e|", "zero exposure to every column of X"],
    ["Blend, trade, sell", "½ TDA + ½ PCA", "trade at 3:50, sell in the 9:30 opening auction"]];
  steps.forEach(([h, f, d], i) => {
    const x = 0.6 + i * 3.15;
    tile(s, x, 2.5, 2.75, 3.0);
    numberDot(s, x + 0.2, 2.7, i + 1);
    s.addText(h, T({ x: x + 0.75, y: 2.68, w: 1.9, h: 0.75, fontSize: 18, bold: true, valign: "middle" }));
    s.addText(f, T({ x: x + 0.2, y: 3.6, w: 2.4, h: 0.9, fontSize: 16, fontFace: MATH, color: TEAL }));
    s.addText(d, T({ x: x + 0.2, y: 4.55, w: 2.4, h: 0.85, fontSize: 15, color: SOFT }));
    if (i < 3) arrow(s, x + 2.78, 4.0, x + 3.12, 4.0, TEAL, 2);
  });
  s.addText("Tonight's earnings reporters are left out first. Then the TDA half (grouped stocks only) and the PCA half each rank their own stocks and run the same steps; only X changes.", T({ x: 0.6, y: 5.85, w: 12.1, h: 0.8, fontSize: 17 }));
  s.addNotes("Here is the whole night arm in four steps; the next slides take them one at a time, with the TDA half first and then the PCA half. " +
    "Before the market opens, everything that needs history is computed from the past year: each stock's beta to the market, its volatility, its PCA loading factors, and the TDA groups. " +
    "At 3:50: one, measure each stock's late move and turn it into a rank. Two, regress the ranks on what we want to be hedged against. Three, bet against what the regression can't explain. " +
    "Four, average the TDA version and the PCA version, trade at 3:50, and sell everything in the next morning's opening auction.");
}

// 21. Step 1
{
  const s = content("The night arm", "THE NIGHT ARM · STEP 1", "Step 1: the late move, then its rank");
  tile(s, 0.6, 1.55, 6.0, 1.15);
  s.addText("Late move", T({ x: 0.8, y: 1.65, w: 5.6, h: 0.35, fontSize: 16, bold: true, color: TEAL }));
  s.addText("sᵢ = ln( price at 3:50 ÷ average traded price 9:30–3:50 )", T({ x: 0.8, y: 2.05, w: 5.7, h: 0.5, fontSize: 17, fontFace: MATH }));
  tile(s, 6.8, 1.55, 5.9, 1.15);
  s.addText("Rank across the day's ~190 stocks", T({ x: 7.0, y: 1.65, w: 5.5, h: 0.35, fontSize: 16, bold: true, color: TEAL }));
  s.addText("rᵢ = (rank of sᵢ − ½) ÷ n − ½      from −0.5 to +0.5", T({ x: 7.0, y: 2.05, w: 5.6, h: 0.5, fontSize: 17, fontFace: MATH }));
  s.addImage({ path: FIG + "ranking.png", x: 0.85, y: 2.95, w: 11.6, h: 3.75, altText: "Illustration: bets from the raw move against bets from the rank, with one news move" });
  s.addNotes("Step 1. The late move compares the price at 3:50 with the average price the stock traded at since the open. If the price is well above where the day traded, it was pushed up late. " +
    "We use the logarithm of the ratio, which for small moves is just the percentage difference. " +
    "Then we don't use the raw size. We rank the stocks: the one pushed down most gets minus one half, the one pushed up most plus one half, evenly spaced in between. " +
    "Why rank? This illustration shows it. With the raw moves, one stock that jumped 6% on real news would take half the book. With ranks, it is just the top of the list. " +
    "Big moves are often news, and news doesn't come back. Ranking keeps one news move from running the book.\n\nThe bars are an illustration, not data.");
}

// 22. Step 2
{
  const s = content("The night arm", "THE NIGHT ARM · STEP 2", "Step 2: regress the rank on what we hedge");
  const names = ["MPC (refiner)", "VLO (refiner)", "PSX (refiner)", "MA (cards)", "V (cards)"], hl = [false, true, false, false, true];
  const r = ["+0.40", "+0.10", "−0.20", "−0.30", "+0.10"], e = ["+0.30", "0.00", "−0.30", "−0.20", "+0.20"];
  const X = [["1", "0"], ["1", "0"], ["1", "0"], ["0", "1"], ["0", "1"]];
  const top = 1.75, rh = 0.5, opt = Object.assign({ rowH: rh, fontSize: 16 }, TABLE);
  s.addTable([[{ text: "" }]].concat(names.map((n, i) => [{ text: n, options: { align: "right", bold: hl[i], color: hl[i] ? ORANGE : INK } }])),
    Object.assign({}, opt, { x: 0.4, y: top, w: 1.65, colW: [1.65], border: { type: "none" }, fontSize: 14 }));
  s.addTable([[hdr("r")]].concat(r.map((v, i) => [cc(v, { bold: hl[i], color: hl[i] ? ORANGE : INK })])), Object.assign({}, opt, { x: 2.15, y: top, w: 0.9, colW: [0.9] }));
  s.addText("=", T({ x: 3.05, y: top + rh, w: 0.45, h: rh * 5, fontSize: 28, bold: true, align: "center", valign: "middle" }));
  s.addTable([[hdr("refiners"), hdr("cards")]].concat(X.map((row) => row.map((v) => cc(v)))), Object.assign({}, opt, { x: 3.5, y: top, w: 2.2, colW: [1.1, 1.1] }));
  s.addTable([[hdr("b")], [cc("+0.10")], [cc("−0.10")]], Object.assign({}, opt, { x: 5.85, y: top + rh * 1.5, w: 0.95, colW: [0.95] }));
  s.addText("+", T({ x: 6.8, y: top + rh, w: 0.45, h: rh * 5, fontSize: 28, bold: true, align: "center", valign: "middle" }));
  s.addTable([[hdr("e", { fill: { color: ORANGE } })]].concat(e.map((v) => [cc(v, { bold: true })])), Object.assign({}, opt, { x: 7.25, y: top, w: 0.9, colW: [0.9] }));
  s.addText("X b is each group's average. VLO and V both score +0.10: VLO matches its refiners (e = 0), V is 0.20 above its cards' −0.10.", T({ x: 0.6, y: 4.85, w: 7.6, h: 0.95, fontSize: 17 }));
  s.addText("Illustrative scores, not exact ranks; equal weights; β omitted. Five exact ranks would be −0.4, −0.2, 0, +0.2, +0.4.", T({ x: 0.6, y: 5.9, w: 7.6, h: 0.6, fontSize: 14, color: MUTED }));
  tile(s, 8.6, 1.75, 4.1, 1.95);
  s.addText("Fit b by weighted least squares", T({ x: 8.8, y: 1.88, w: 3.8, h: 0.35, fontSize: 16, bold: true, color: TEAL }));
  s.addText("minimise Σ wᵢ (rᵢ − Xᵢ b)²", T({ x: 8.8, y: 2.35, w: 3.8, h: 0.45, fontSize: 18, fontFace: MATH }));
  s.addText("wᵢ = 1/σᵢ²: noisy stocks count less", T({ x: 8.8, y: 2.95, w: 3.8, h: 0.6, fontSize: 15, color: SOFT }));
  tile(s, 8.6, 3.95, 4.1, 2.45);
  s.addText("What X holds", T({ x: 8.8, y: 4.08, w: 3.8, h: 0.35, fontSize: 16, bold: true, color: TEAL }));
  s.addText([{ text: "TDA half:", options: { bold: true, breakLine: true } }, { text: "a 0/1 column per group, and β", options: { breakLine: true } },
    { text: " ", options: { fontSize: 6, breakLine: true } }, { text: "PCA half:", options: { bold: true, breakLine: true } }, { text: "a constant, β, and 15 loading factors" }],
    T({ x: 8.8, y: 4.5, w: 3.8, h: 1.8, fontSize: 16 }));
  s.addNotes("Step 2 is a regression you already know, with stocks as the rows. On the left, the day's ranks r, one per stock. " +
    "X holds what we want to be hedged against. In the TDA half that is one column per group, a 1 if the stock is in that group and 0 otherwise, plus each stock's beta to the market. In the PCA half it is a constant, beta, and the 15 PCA loading factors; after step 3 we open those up. " +
    "We fit b by weighted least squares. The weight is 1 over the stock's variance, so stocks that are noisy anyway count less. " +
    "With group columns, the fitted part X b is simply each group's average rank: the refiners averaged plus 0.10, the card networks minus 0.10. " +
    "The leftover e is how far each stock is from its own group: MPC was pushed up 0.30 more than the other refiners. That leftover is the stock's own surprise, the part we bet on. " +
    "Look at Valero and Visa: both score plus 0.10. Valero matches the refiner average, so its leftover is zero. Visa's group averages minus 0.10, leaving plus 0.20. So we leave Valero alone and short Visa: the same move means different things against different peers. " +
    "These are illustrative scores with equal weights and no beta, to keep the arithmetic easy; five exact ranks would be minus 0.4, minus 0.2, 0, plus 0.2 and plus 0.4. " +
    "Every TDA-half stock is in a group, so ungrouped stocks are traded only by the PCA half.");
}

// 23. Step 3
{
  const s = content("The night arm", "THE NIGHT ARM · STEP 3", "Step 3: bet against the leftover");
  s.addText("hᵢ = − wᵢ eᵢ ÷ Σⱼ |wⱼ eⱼ|", T({ x: 0.6, y: 1.65, w: 6.4, h: 0.75, fontSize: 32, fontFace: MATH, color: TEAL }));
  s.addText([{ text: "minus: ", options: { bold: true } }, { text: "bet against the surprise", options: { breakLine: true } },
    { text: "÷ Σ: ", options: { bold: true } }, { text: "longs plus shorts add up to $1" }],
    T({ x: 0.6, y: 2.55, w: 6.4, h: 0.85, fontSize: 17, color: SOFT }));
  tile(s, 0.6, 3.7, 6.4, 2.5, PALE);
  s.addText("Why the book is exactly hedged", T({ x: 0.85, y: 3.85, w: 6.0, h: 0.4, fontSize: 18, bold: true, color: TEAL }));
  s.addText("Least squares leaves e with no overlap with any column of X:", T({ x: 0.85, y: 4.3, w: 6.0, h: 0.4, fontSize: 16 }));
  s.addText("Xᵀ(w·e) = 0   so   Xᵀh = 0", T({ x: 0.85, y: 4.78, w: 6.0, h: 0.5, fontSize: 22, fontFace: MATH }));
  s.addText("Zero exposure to every group, to the market (β) and to every factor.", T({ x: 0.85, y: 5.4, w: 6.0, h: 0.7, fontSize: 16 }));
  const pos = (t) => cc(t, { bold: true, color: t.startsWith("+") ? BLUE : t.startsWith("−") ? ORANGE : INK });
  s.addTable([
    [hdr("Stock"), hdr("Leftover e"), hdr("Position h")],
    [{ text: "MPC (refiner)" }, cc("+0.30"), pos("−30%")],
    [{ text: "VLO (refiner)", options: { bold: true, color: ORANGE } }, cc("0.00"), pos("0%")],
    [{ text: "PSX (refiner)" }, cc("−0.30"), pos("+30%")],
    [{ text: "MA (cards)" }, cc("−0.20"), pos("+20%")],
    [{ text: "V (cards)", options: { bold: true, color: ORANGE } }, cc("+0.20"), pos("−20%")],
  ], Object.assign({ x: 7.4, y: 1.65, w: 5.3, colW: [1.9, 1.7, 1.7], rowH: 0.5, fontSize: 16 }, TABLE));
  s.addText([{ text: "Refiners: −30% + 0% + 30% = 0", options: { breakLine: true } }, { text: "Cards: +20% − 20% = 0" }],
    T({ x: 7.4, y: 4.9, w: 5.3, h: 0.8, fontSize: 17, bold: true, color: TEAL }));
  s.addText("Blue = buy, orange = sell short. Long 50%, short 50%.", T({ x: 7.4, y: 5.85, w: 5.3, h: 0.4, fontSize: 15, color: SOFT }));
  s.addNotes("Step 3 turns the leftovers into positions. Each stock's position is minus its weight times its leftover, divided by the total, so the absolute positions add up to one dollar. " +
    "The minus sign is the bet: pushed up more than its group, we sell it; pushed down more, we buy it. " +
    "In the example, MPC was pushed up 0.30 more than the refiners, so we short 30%. PSX lagged by 0.30, so we buy 30%. Valero is in line with its group, so no bet, while Visa, with the same score, is shorted 20%. " +
    "With real weights, size follows the weighted leftover: a big surprise on a calm, crowded-into stock gets the biggest position. " +
    "Now the key property. Least squares leaves residuals with zero overlap with every column of X; that is what the fit's normal equations say. Our positions are those residuals times the weights, so they are exactly hedged: " +
    "within every group the longs and shorts cancel, the book has zero beta, and in the PCA half zero exposure to every factor. If all refiners jump together tomorrow, we neither gain nor lose.");
}

// 24. The PCA half: where its columns come from (numbers: data.json pca_example, December 3)
{
  const P = D.pca_example;
  const s = content("The night arm", "THE NIGHT ARM · THE PCA HALF", "The PCA half: where its 15 columns come from");
  const stepHead = (y, n, t) => { numberDot(s, 0.6, y, n, BLUE); s.addText(t, T({ x: 1.15, y: y - 0.02, w: 4.95, h: 0.45, fontSize: 18, bold: true, valign: "middle" })); };
  // banner: these columns are built before the open; the 3:50 steps (rank, then regress the ranks) do not change
  tile(s, 0.6, 1.5, 12.1, 0.52, PALE);
  s.addText([{ text: "Before the open: ", options: { bold: true, color: TEAL } }, { text: "build these columns from the past year.      ", options: {} },
    { text: "At 3:50: ", options: { bold: true, color: TEAL } }, { text: "rank the late moves, then regress the ranks on them.", options: {} }],
    T({ x: 0.8, y: 1.5, w: 11.7, h: 0.52, fontSize: 15, valign: "middle" }));
  // left: three steps, all from the past 252 days, lettered so they are not mistaken for the trading steps 1–4
  stepHead(2.2, "A", "Take out the market");
  s.addText([R_("u"), S_("t,i"), R_(" = R"), S_("t,i"), R_(" − α"), S_("i"), R_(" − β"), S_("i"), R_(" R"), S_("t,SPY")], T({ x: 1.15, y: 2.65, w: 4.95, h: 0.42, fontSize: 19 }));
  s.addText("each stock's daily leftover over the past 252 days", T({ x: 1.15, y: 3.07, w: 4.95, h: 0.32, fontSize: 14, color: SOFT }));
  stepHead(3.5, "B", "Put every stock on one scale");
  s.addText([R_("z"), S_("t,i"), R_(" = ( u"), S_("t,i"), R_(" − ū"), S_("i"), R_(" ) ÷ s"), S_("i")], T({ x: 1.15, y: 3.95, w: 4.95, h: 0.42, fontSize: 19 }));
  s.addText("sᵢ: the leftover's volatility. Z is 252 days × 200 stocks.", T({ x: 1.15, y: 4.37, w: 4.95, h: 0.32, fontSize: 14, color: SOFT }));
  stepHead(4.8, "C", "Find the shared patterns");
  // Z ≈ U S Vᵀ drawn as matrices, keeping the 15 strongest patterns
  const mat = (x, y, w, h, t) => {
    s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: "DCEBFB" }, line: { color: BLUE, width: 1.25 } });
    s.addText(t, T({ x, y, w, h, fontSize: 17, fontFace: MATH, align: "center", valign: "middle" }));
  };
  const my = 5.27;
  mat(1.15, my, 0.8, 0.9, "Z");
  s.addText("≈", T({ x: 2.0, y: my, w: 0.45, h: 0.9, fontSize: 24, align: "center", valign: "middle", fontFace: MATH }));
  mat(2.6, my, 0.36, 0.9, "U");
  mat(3.85, my, 0.36, 0.36, "S");
  mat(4.95, my, 0.95, 0.36, "Vᵀ");
  [[0.95, 1.2, "days × stocks"], [2.18, 1.2, "patterns by day"], [3.48, 1.1, "their strengths"], [4.73, 1.4, "each stock's part"]].forEach(([x, w, t]) =>
    s.addText(t, T({ x, y: my + 0.93, w, h: 0.3, fontSize: 13, color: MUTED, align: "center" })));
  s.addText([R_("ℓ"), S_("i,k"), R_(" = s"), S_("i"), R_(" V"), S_("i,k"), { text: "   loading factor: stock i's part in pattern k", options: { fontSize: 14, color: SOFT } }],
    T({ x: 1.15, y: 6.55, w: 5.2, h: 0.38, fontSize: 18, valign: "middle" }));
  // right: the real X for the step-2 stocks
  s.addText("X for the PCA half on December 3: 1, β, and the 15 loading factors", T({ x: 6.6, y: 2.2, w: 6.1, h: 0.4, fontSize: 16, bold: true, color: BLUE }));
  const names = ["MPC", "VLO", "PSX", "MA", "V"], R = P.rows;
  const big = (v) => Math.abs(v) >= 0.8;
  const cell = (v) => cc(sg(v), big(v) ? { bold: true, fill: { color: "DCEBFB" } } : {});
  const hb = (t) => hdr(t, { fill: { color: BLUE } });
  s.addTable([[hb(""), hb("1"), hb("β"), hb("ℓ₁"), hb("ℓ₂"), hb("ℓ₃"), hb("ℓ₄"), hb("… ℓ₁₅")]].concat(names.map((n) =>
    [{ text: n + (n === "MA" || n === "V" ? " (cards)" : " (refiner)"), options: { align: "left" } }, cc("1"), cc(sg(R[n].beta))]
      .concat(R[n].loading_1sd_pct.map(cell)).concat([cc("…", { color: MUTED })]))),
    Object.assign({ x: 6.6, y: 2.68, w: 6.1, colW: [1.45, 0.4, 0.65, 0.68, 0.68, 0.68, 0.68, 0.89], rowH: 0.38, fontSize: 14 }, TABLE));
  const pct = (k) => Math.round(100 * P.share[k - 1]) + "%";
  const legend = [["ℓ₁", pct(1), "memory, storage (MU, STX)  ↔  software, services (ADBE, ACN)"],
    ["ℓ₂", pct(2), "software (NOW, CRM)  ↔  AI build-out, industrials (VRT, CAT)"],
    ["ℓ₃", pct(3), "oil and gas (VLO, MPC, PSX)  ↔  travel and others (RCL, BKNG)"],
    ["ℓ₄", pct(4), "banks, brokers (C, WFC, MS)  ↔  staples, drug makers (MO, LLY)"]];
  s.addText(legend.flatMap(([l, p, t], i) => [{ text: `${l}  ${p}   `, options: { bold: true, color: BLUE } }, { text: t, options: i < 3 ? { breakLine: true } : {} }]),
    T({ x: 6.6, y: 5.12, w: 6.1, h: 1.3, fontSize: 13.5, paraSpaceAfter: 3 }));
  s.addText(`% = share of the leftover's daily variance; 15 patterns explain ${Math.round(100 * P.share_15)}%. Loading factors shown as the stock's % move on a day the pattern moves one standard deviation.`,
    T({ x: 6.6, y: 6.45, w: 6.1, h: 0.5, fontSize: 13, color: MUTED }));
  s.addNotes("Now the PCA half, which so far was just 'a constant, beta and 15 loading factors'. Where do the 15 columns come from? " +
    "First, so we don't mix up two regressions: everything on this slide happens before the open, on the past year of returns, and only builds the columns of X. " +
    "At 3:50 nothing changes from steps 1 to 3: we rank the late moves, regress the ranks on these columns, and bet against the leftover. That is why the steps here are lettered, not numbered. " +
    "Three steps, A to C, all from the past 252 days. " +
    "A: take out the market. Regress each stock's daily return on SPY's; what is left, u, is the stock's leftover. " +
    "B: put every stock on one scale. Divide each leftover by its own volatility, so a quiet utility and a jumpy chip stock count the same. That gives a table Z: 252 days by 200 stocks. " +
    "C: find the patterns the stocks share. The singular value decomposition writes Z as U times S times V transposed. Read it as: a few patterns, each with a value every day, that is U; a strength for each, S; and how much each stock takes part in each, V. " +
    "The first pattern is the single strongest way the 200 leftovers move together; the second is the strongest one left after that, at right angles to the first; and so on. We keep 15. " +
    "A stock's loading factor is its part in a pattern, put back into return units by multiplying by its volatility: how much the stock moves when that pattern moves. " +
    "On the right is the real X on December 3 for the five stocks of step 2. The patterns have meaning even though nobody named them. Pattern 1 is memory and storage chips against software and services. Pattern 3 is oil and gas: the three refiners are its top three stocks, all near plus 1.6, while the card networks sit near zero. The cards instead share a large negative loading factor on pattern 1. " +
    `Pattern 1 explains ${pct(1)} of the leftover's day-to-day variance; all 15 together explain ${Math.round(100 * P.share_15)}%. ` +
    "The difference from the TDA half: a group column says in or out. A loading factor says how much, and every stock has some of every pattern. So the PCA half hedges broad, overlapping patterns, the TDA half tight local groups. " +
    "Rescaling a column does not change the hedge, so the loading factors are shown in an easy unit. The sign of a pattern is arbitrary: a pattern and its mirror image are the same pattern. If a day has fewer than 45 usable stocks, the number of patterns drops to a third of the stocks; on a normal day it is 15.");
}

// 25. December 3 through both halves (numbers: data.json pca_example)
{
  const P = D.pca_example, R = P.rows;
  const s = content("The night arm", "THE NIGHT ARM · THE PCA HALF", "December 3: the same five stocks through both halves");
  s.addText([{ text: "Each half ranks its own stocks, fits ", options: {} }, R_("r = X b + e"), { text: " by weighted least squares and holds ", options: {} },
    R_("h = −w e ÷ Σ|w e|"), { text: ". Only X differs.", options: {} }], T({ x: 0.6, y: 1.5, w: 12.1, h: 0.45, fontSize: 17 }));
  const names = ["MPC", "VLO", "PSX", "MA", "V"], kind = { MPC: "refiner", VLO: "refiner", PSX: "refiner", MA: "cards", V: "cards" };
  const pos = (v) => cc(sg(v) + "%", { bold: true, color: v > 0 ? BLUE : ORANGE });
  const hp = (t, o = {}) => hdr(t, Object.assign({ fill: { color: BLUE } }, o)), ht = (t, o = {}) => hdr(t, o);
  const sub = (t, c) => hdr(t, { fill: { color: c }, fontSize: 13 });
  const rowsT = names.map((n) => {
    const a = R[n].pca, b = R[n].tda;
    return [{ text: `${n} (${kind[n]})`, options: { align: "left", bold: n === "MA" || n === "V" } },
      cc(sg(a.r)), cc(sg(a.fit)), cc(sg(a.e), { bold: true }), pos(a.h_pct), cc(sg(b.r)), cc(sg(b.fit)), cc(sg(b.e), { bold: true }), pos(b.h_pct)];
  });
  s.addTable([
    [hdr("", { fill: { color: WHITE } }), hp("PCA half:  X = [1, β, 15 loading factors]", { colspan: 4 }), ht("TDA half:  X = [groups, β]", { colspan: 4 })],
    [sub("Stock", DARK), sub("rank r", BLUE), sub("explained X b", BLUE), sub("leftover e", BLUE), sub("position", BLUE),
      sub("rank r", TEAL), sub("explained X b", TEAL), sub("leftover e", TEAL), sub("position", TEAL)],
  ].concat(rowsT), Object.assign({ x: 0.6, y: 2.15, w: 12.1, colW: [1.7, 1.3, 1.3, 1.3, 1.3, 1.3, 1.3, 1.3, 1.3], rowH: 0.42, fontSize: 15 }, TABLE));
  tile(s, 0.6, 5.3, 5.9, 1.3, PALE);
  s.addText([{ text: "Refiners: the halves agree", options: { bold: true, color: TEAL, breakLine: true } },
    { text: "All three were pushed down late, mostly as the oil pattern or their group predicts. VLO fell less than predicted, so both short it; PSX fell more, so both buy it." }],
    T({ x: 0.8, y: 5.38, w: 5.55, h: 1.15, fontSize: 14.5 }));
  tile(s, 6.8, 5.3, 5.9, 1.3, PALE);
  s.addText([{ text: "Card networks: the halves differ", options: { bold: true, color: TEAL, breakLine: true } },
    { text: `MA and V rose together. To TDA that is their group's move: a small offsetting pair. PCA's broad patterns explain only ${sg(R.MA.pca.fit)} and ${sg(R.V.pca.fit)}, so it shorts both.` }],
    T({ x: 7.0, y: 5.38, w: 5.55, h: 1.15, fontSize: 14.5 }));
  s.addText(`PCA half: ${P.n_pca} stocks, 17 columns. TDA half: ${P.n_tda} grouped stocks, ${P.groups} groups + β. Positions: % of each half's $1 (typical: 0.5%). Rounded.`,
    T({ x: 0.6, y: 6.68, w: 11.6, h: 0.3, fontSize: 13, color: MUTED }));
  s.addNotes("The same five stocks, on the last day of the data, run through both halves exactly as the book does. Each half ranks its own stocks, fits the ranks on its own X, and bets against the leftover. " +
    `The refiners were all pushed down late. In the PCA half, their shared oil loading factor explains most of it: about ${m(Math.abs(R.MPC.pca.fit))} below the middle for MPC and VLO. In the TDA half, the refiner group's average explains it: ${m(Math.abs(R.MPC.tda.fit))} below. ` +
    "Both halves agree on the bets: Valero fell less than its peers, so it is sold short; Phillips 66 fell more, so it is bought; Marathon is close to its prediction, so it gets almost nothing. " +
    `The card networks show the difference. Mastercard and Visa both rose late, by about the same amount. To the TDA half, that is simply the card group moving together: the leftovers are ${sg(R.MA.tda.e)} and ${sg(R.V.tda.e)}, a small offsetting pair. ` +
    `PCA's 15 broad patterns explain only ${sg(R.MA.pca.fit)} and ${sg(R.V.pca.fit)} of their move, so the PCA half sees both as pushed up and shorts both. ` +
    "This is what 'the two halves make different mistakes' means. A broad pattern cannot see that two stocks are each other's closest peer; a group cannot see a pattern that cuts across groups. Averaging the two bets is steadier than either one, which is the blend in step 4. " +
    "Positions are small because the book spreads one dollar over about 200 stocks; the PCA half's exposure to every one of its 17 columns is zero up to rounding, about ten to the minus sixteen.");
}

// 26. Step 4
{
  const s = content("The night arm", "THE NIGHT ARM · STEP 4", "Step 4: blend, trade at 3:50, sell at the open");
  const hsub = (name) => [{ text: "h", options: { fontFace: MATH } }, { text: name, options: { subscript: true, fontFace: MATH } }];
  box(s, 0.6, 1.75, 3.2, 0.95, [{ text: "TDA half  ", options: { bold: true } }].concat(hsub("TDA")), { fill: TEAL, color: WHITE, fontSize: 18 });
  box(s, 0.6, 3.05, 3.2, 0.95, [{ text: "PCA half  ", options: { bold: true } }].concat(hsub("PCA")), { fill: BLUE, color: WHITE, fontSize: 18 });
  arrow(s, 3.85, 2.22, 4.55, 2.6, MUTED);
  arrow(s, 3.85, 3.52, 4.55, 3.15, MUTED);
  box(s, 4.6, 2.2, 3.8, 1.35, [{ text: "h = ½ h", options: { fontFace: MATH } }, { text: "TDA", options: { subscript: true, fontFace: MATH } },
    { text: " + ½ h", options: { fontFace: MATH } }, { text: "PCA", options: { subscript: true, fontFace: MATH, breakLine: true } },
    { text: "rescaled to $1 of positions", options: { fontSize: 14, color: SOFT } }], { fill: TILE, fontSize: 20 });
  arrow(s, 8.45, 2.87, 9.0, 2.87, MUTED);
  box(s, 9.05, 1.75, 3.65, 0.95, [{ text: "3:50 pm: ", options: { bold: true } }, { text: "trade" }], { fill: PALE, fontSize: 18, color: TEAL });
  arrow(s, 10.87, 2.72, 10.87, 3.02, TEAL, 2);
  box(s, 9.05, 3.05, 3.65, 0.95, [{ text: "9:30 next day: ", options: { bold: true } }, { text: "sell in the opening auction" }], { fill: PALE, fontSize: 16, color: TEAL });
  tile(s, 0.6, 4.45, 12.1, 1.35);
  s.addText("Night return:   R = Σᵢ hᵢ × ( Pᵢ at next open ÷ Pᵢ at 3:50 − 1 )", T({ x: 0.85, y: 4.58, w: 11.6, h: 0.55, fontSize: 22, fontFace: MATH }));
  s.addText("At 10×, $10M of capital holds $100M of positions, so the gain on capital is 10 × R.", T({ x: 0.85, y: 5.2, w: 11.6, h: 0.45, fontSize: 16, color: SOFT }));
  s.addText("Why blend: each half is exactly hedged against its own X, and their mistakes differ, so the average is steadier.",
    T({ x: 0.6, y: 5.95, w: 12.1, h: 0.45, fontSize: 17 }));
  s.addText("Why ½ and ½? 30% TDA / 70% PCA scored a little higher (5.19 against 5.13), within noise. We kept 50/50 and did not tune the split.",
    T({ x: 0.6, y: 6.42, w: 12.1, h: 0.45, fontSize: 15, color: SOFT }));
  s.addNotes("Step 4. The TDA half and the PCA half each give a set of positions. We average them and rescale so the positions add up to one dollar. " +
    "Each half is exactly hedged against its own columns. The blend is still neutral to the market, but not exactly to every group or every factor; it is the average of two good hedges that make different mistakes, as we just saw with the card networks, so it swings less. " +
    `That is the ${H["TDA groups"].sharpe.toFixed(2)} and ${H["PCA 15"].sharpe.toFixed(2)} becoming ${H["TDA + PCA (the book)"].sharpe.toFixed(2)} from a few slides ago. ` +
    "We trade at 3:50, hold overnight, and sell everything at the official opening auction price. The night's return is each position times its stock's move from 3:50 to the next open. " +
    "At 10 times leverage, the gain on our capital is ten times that. " +
    "Why exactly half and half? We did not fully optimize the split. Trying TDA shares from 0 to 100% in steps of 10%, 30% TDA and 70% PCA scored a little higher than 50/50, 5.19 against 5.13, but the difference, +0.06 (−0.13 to 0.25), is within noise. " +
    "Anything from 20% to 50% TDA does about equally well, and the best share moved over time: picked on the years before 2024 it is 30%, from 2024 on 40 to 60% did best. Tuning it on the same data would mostly fit noise, so the book stays at 50/50.\n\n" +
    "Split: study 31, an earlier version of the book, data to November 9, filled at the 3:50 price.");
}

// 27. Enhancements
{
  const s = content("The night arm", "THE NIGHT ARM · ENHANCEMENTS", "Enhancements, one at a time");
  const L = D.ladder, keys = Object.keys(L);
  const rows = [["Base: TDA half, ranked, groups rebuilt daily", TEAL, "steps 1–3"], ["+ skip tonight's earnings reporters", GREY, "drop their rows"],
    ["+ blend 50/50 with the PCA half", GREY, "a second X; step 4"], ["+ nearest-peer weight (TDA half)", TEAL, [R_("wᵢ × m"), S_("near")]],
    ["+ late-volume weight (both halves)", BLUE, [R_("wᵢ × m"), S_("vol")]]];
  s.addText("Sharpe ratio, night, filled at the 3:50 price", T({ x: 4.8, y: 1.5, w: 4.5, h: 0.35, fontSize: 13, color: MUTED }));
  s.addText("Where it enters the math", T({ x: 9.85, y: 1.5, w: 2.9, h: 0.35, fontSize: 13, color: MUTED }));
  hbars(s, rows.map(([label, c], i) => ({ label, value: L[keys[i]], color: c, text: L[keys[i]].toFixed(2), bold: i === 4 })),
    { x: 0.6, y: 1.95, labelW: 4.2, barW: 4.0, rowH: 0.72, max: 5, valW: 0.8, fontSize: 16 });
  rows.forEach(([, , where], i) => s.addText(where, T({ x: 9.85, y: 1.95 + i * 0.72, w: 2.9, h: 0.58, fontSize: 16, color: SOFT, valign: "middle" })));
  tile(s, 0.6, 5.7, 12.1, 1.05);
  s.addText([R_("m", { bold: true }), S_("near", { bold: true }), { text: ": 0.5–1.5, by how correlated a stock is with its nearest peer (its H0 merge height).   ", options: {} },
    R_("m", { bold: true }), S_("vol", { bold: true }), { text: ": 0.5–1.5, by the share of its volume traded 3:00–3:50 against its usual share." }],
    T({ x: 0.8, y: 5.75, w: 11.7, h: 0.95, fontSize: 15, valign: "middle" }));
  s.addNotes("How the book got from the base to the final version, one change at a time, each changing one thing in the math. " +
    `The base is the TDA half alone: ${L[keys[0]].toFixed(2)}. Leaving out stocks that report earnings tonight, which removes their rows, gives ${L[keys[1]].toFixed(2)}; earnings moves are real news and don't come back. ` +
    `Blending with the PCA half: ${L[keys[2]].toFixed(2)}. ` +
    `Then two weights that multiply each stock's regression weight. The nearest-peer weight, in the TDA half, comes straight from the H0 tree: a stock that merged very early has a very close peer, so its leftover is a cleaner bet. That gives ${L[keys[3]].toFixed(2)}. ` +
    `The late-volume weight, in both halves, leans into stocks whose trading was unusually crowded into the last hour: ${L[keys[4]].toFixed(2)}, about 62% a year at 10 times. The next slide shows why. ` +
    "Teal steps are the topological ones. In full: the TDA half uses w = m_near × m_vol ÷ σ², the PCA half w = m_vol ÷ σ².\n\n" +
    "Honest note: the headline skips reporters using SEC filing times, known only afterwards. With last year's dates (plus or minus a day) instead, the worked Sharpe is 4.15. A calendar that also caught the reports that moved would give about 4.6, but that is hypothetical (backup slide). " +
    "The late-volume weight was chosen after seeing study 48, so its gain (+0.17, 0.02 to 0.32) is not a clean test.");
}

// 28. Crowded last hour
{
  const s = content("The night arm", "THE NIGHT ARM · ENHANCEMENTS", "A crowded last hour means a bigger reversal");
  const V = D.volume;
  s.addChart(pres.charts.BAR, [
    { name: "Quiet last hour (bottom third)", labels: ["The 200 (the book)", "303 other S&P 500 stocks (check)"], values: [V["200"].bottom, V["303"].bottom] },
    { name: "Crowded last hour (top third)", labels: ["The 200 (the book)", "303 other S&P 500 stocks (check)"], values: [V["200"].top, V["303"].top] },
  ], Object.assign({ x: 0.5, y: 1.5, w: 7.4, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: [GREY, TEAL],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelFontSize: 14, dataLabelColor: INK, dataLabelFontFace: "+mn-lt",
    valAxisMinVal: 0, valAxisMaxVal: 3, valAxisMajorUnit: 1, catAxisLabelFontSize: 14 }, LEG, AX, valTitle("Reversal by the next open, bps per $1 held")));
  s.addText("Late concentration", T({ x: 8.3, y: 1.7, w: 4.4, h: 0.4, fontSize: 18, bold: true, color: TEAL }));
  s.addText("the share of a stock's volume (to 3:50) traded 3:00–3:50, against its usual share", T({ x: 8.3, y: 2.15, w: 4.4, h: 0.8, fontSize: 16, color: SOFT }));
  s.addText("Same size of late move, crowded last hour: about twice the reversal.", T({ x: 8.3, y: 3.2, w: 4.4, h: 0.9, fontSize: 18, bold: true }));
  s.addText(`Gap: ${sg(V["200"].gap.mean_bps)} bps (${m(V["200"].gap.low)} to ${m(V["200"].gap.high)}) on the 200; ${sg(V["303"].gap.mean_bps)} (${m(V["303"].gap.low)} to ${m(V["303"].gap.high)}) on 303 new stocks.`,
    T({ x: 8.3, y: 4.3, w: 4.4, h: 0.9, fontSize: 15, color: SOFT }));
  s.addText("Someone had to trade a lot late. We are paid to take the other side.", T({ x: 8.3, y: 5.4, w: 4.4, h: 0.9, fontSize: 17, color: TEAL, bold: true }));
  s.addNotes("Where does the late-volume weight come from? Compare two stocks with the same size of late move. For one, the last hour was quiet; for the other, an unusually large share of the day's trading was crowded into 3:00 to 3:50. " +
    `The crowded one reverses about twice as much: ${V["200"].top.toFixed(2)} against ${V["200"].bottom.toFixed(2)} basis points per dollar held, on the 200 stocks. ` +
    "The story: a late move on heavy, crowded trading is someone who had to trade, pushing the price; a late move on a quiet tape is more likely to be information. Pressure comes back; information doesn't. " +
    `This is the one finding we could test on new stocks: the other 303 S&P 500 stocks, never used to build anything, over the same dates. It held there, ${sg(V["303"].gap.mean_bps)} basis points. ` +
    "The 303 are a research check, not a book we trade.\n\nBy thirds of late concentration within each night, controlling for the size of the move; all dates to December 3.");
}

// 29. The two weights, in full (numbers: data.json pca_example.weights, December 3)
{
  const P = D.pca_example, Wt = P.weights;
  const s = content("The night arm", "THE NIGHT ARM · ENHANCEMENTS", "The two weights, in full");
  tile(s, 0.6, 1.5, 12.1, 0.95, PALE);
  s.addText([{ text: "Base: ", options: { bold: true } }, R_("w"), S_("i"), R_(" = 1 / σ"), S_("i"), R_("²"), { text: "  (σᵢ: volatility of daily returns, past 252 days).     ", options: {} },
    { text: "TDA half: ", options: { bold: true, color: TEAL } }, R_("w"), S_("i"), R_(" = m"), S_("near,i"), R_(" · m"), S_("vol,i"), R_(" / σ"), S_("i"), R_("²"), { text: "     ", options: {} },
    { text: "PCA half: ", options: { bold: true, color: BLUE } }, R_("w"), S_("i"), R_(" = m"), S_("vol,i"), R_(" / σ"), S_("i"), R_("²")],
    T({ x: 0.8, y: 1.56, w: 11.7, h: 0.42, fontSize: 16, valign: "middle" }));
  s.addText([{ text: "Each weight acts twice: the fit leans on heavier stocks, and the position ", options: {} }, R_("h"), S_("i"), R_(" ∝ w"), S_("i"), R_(" e"), S_("i"), { text: " is bigger for them.", options: {} }],
    T({ x: 0.8, y: 1.98, w: 11.7, h: 0.4, fontSize: 15, color: SOFT, valign: "middle" }));
  const panel = (x, color, title, lines) => {
    tile(s, x, 2.65, 5.9, 2.6);
    s.addText(title, T({ x: x + 0.2, y: 2.75, w: 5.5, h: 0.4, fontSize: 17, bold: true, color }));
    let y = 3.15;
    lines.forEach(([runs, kind]) => {
      const h = kind === "math" ? 0.42 : 0.5;
      s.addText(runs, T({ x: x + 0.2, y, w: 5.5, h, fontSize: kind === "math" ? 17 : 13.5, color: kind === "math" ? INK : SOFT, valign: "middle" }));
      y += h + 0.04;
    });
  };
  panel(0.6, TEAL, "Nearest-peer weight (TDA half)", [
    [[R_("ρ"), S_("i"), R_("* = max"), S_("j≠i"), R_(" ρ"), S_("ij")], "math"],
    ["its highest leftover correlation with any other stock; its H0 merge height is dᵢ = √(2(1 − ρᵢ*))", "text"],
    [[R_("m"), S_("near,i"), R_(" = 1 + q"), S_("i"), R_("(ρ*)")], "math"],
    ["q: centred rank among today's grouped stocks, −½ to +½, so 0.5 to 1.5. A near-twin makes the group average a sharper guess.", "text"]]);
  panel(6.8, BLUE, "Late-volume weight (both halves)", [
    [[R_("L"), S_("i"), R_(" = ln share"), S_("i,today"), R_(" − median"), S_("20 days"), R_(" ln share"), S_("i")], "math"],
    ["share: volume 3:00–3:50 ÷ volume 9:30–3:50; median over the previous 20 days", "text"],
    [[R_("m"), S_("vol,i"), R_(" = 1 + q"), S_("i"), R_("(L)")], "math"],
    ["q: centred rank among today's stocks, ties shared, so 0.5 to 1.5. A crowded last hour is pressure, which comes back.", "text"]]);
  const w = (n) => Wt[n], pc1 = (v) => v.toFixed(1) + "%";
  const row = (n, note) => [{ text: n, options: { bold: true } }, cc(`${w(n).nearest} (${w(n).rho.toFixed(2)})${note || ""}`), cc(w(n).grouped ? w(n).m_near.toFixed(2) : "—"),
    cc(`${pc1(w(n).late_pct)} / ${pc1(w(n).usual_pct)}`), cc(sg(w(n).L)), cc(w(n).m_vol.toFixed(2)),
    cc(w(n).grouped ? (w(n).m_near * w(n).m_vol).toFixed(2) : "—", { bold: true, color: TEAL }), cc(w(n).m_vol.toFixed(2), { bold: true, color: BLUE })];
  s.addTable([
    [hdr("Dec 3"), hdr("nearest peer (ρ*)"), hdr("m near"), hdr("late share: today / usual"), hdr("L"), hdr("m vol"), hdr("TDA × weight"), hdr("PCA × weight", { fill: { color: BLUE } })],
    row("MPC"), row("JPM"), row("NVDA", ", no group")], Object.assign({ x: 0.6, y: 5.42, w: 12.1, colW: [0.95, 2.35, 0.95, 2.6, 0.95, 0.95, 1.65, 1.7], rowH: 0.36, fontSize: 14 }, TABLE));
  s.addNotes("The two weights, written out. Every stock starts with weight one over its variance, from the past year of daily returns: noisy stocks count less. Each enhancement multiplies that weight. " +
    "A weight acts twice: in the fit, the regression pays more attention to heavier stocks; and in the bet, the position is weight times leftover, so a heavier stock gets a bigger position for the same surprise. " +
    "The nearest-peer weight, TDA half only. For each stock, take its highest leftover correlation with any other stock over the past year. That is exactly the height at which it first joins anyone in the H0 tree. " +
    "Rank it among the day's grouped stocks and add one, so the weight runs from 0.5 for the loosest member to 1.5 for the stock with the closest twin. Why: if a stock has a near-twin, its group's average is a sharper estimate of what it should have done, so its leftover is more likely to be real pressure. " +
    "The late-volume weight, both halves. Take the share of the stock's volume up to 3:50 that traded between 3:00 and 3:50, compare it with its usual share, the median of the previous 20 days, on a log scale. Rank across the day's stocks, ties sharing, and add one: 0.5 to 1.5. Why: the previous slide, a crowded last hour reverses about twice as much. " +
    `On December 3: Marathon Petroleum's closest stock is Valero, correlation ${w("MPC").rho.toFixed(2)}, near the top of the day, so its nearest-peer weight is ${w("MPC").m_near.toFixed(2)}. ` +
    `It traded ${pc1(w("MPC").late_pct)} of its volume in the last 50 minutes against a usual ${pc1(w("MPC").usual_pct)}, a crowded close, so its late-volume weight is ${w("MPC").m_vol.toFixed(2)}. Together it counts ${(w("MPC").m_near * w("MPC").m_vol).toFixed(2)} times its base weight in the TDA half. ` +
    `JPMorgan's closest is Wells Fargo at ${w("JPM").rho.toFixed(2)}, the middle of the day, so its nearest-peer weight is about 1. ` +
    `Nvidia has no group; its closest stock correlates only ${w("NVDA").rho.toFixed(2)}, so it is traded only by the PCA half, and its last hour was quiet, ${pc1(w("NVDA").late_pct)} against ${pc1(w("NVDA").usual_pct)}, so it is weighted down to ${w("NVDA").m_vol.toFixed(2)}. ` +
    "Together the two weights range from 0.25 to 2.25, so the same leftover can get up to nine times the position.");
}

// 30. The full recipe
{
  const s = content("The night arm", "THE NIGHT ARM", "The full recipe");
  const head = (x, w, t) => s.addText(t, T({ x, y: 1.5, w, h: 0.4, fontSize: 16, bold: true, color: TEAL }));
  head(0.6, 3.7, "Before the open (history)");
  head(4.75, 5.55, "At 3:50 pm (today)");
  s.addText("Next morning", T({ x: 10.6, y: 4.95, w: 2.1, h: 0.4, fontSize: 16, bold: true, color: TEAL }));
  // column 1
  box(s, 0.6, 2.0, 3.7, 0.7, "Past 252 days of daily returns", { fill: DARK, color: WHITE, fontSize: 15 });
  seg(s, 0.8, 2.7, 0.8, 5.2, { color: MUTED, width: 1.5 });
  [[2.95, "β to SPY, volatility σ"], [3.75, "PCA: 15 loading factors"], [4.55, "H0 tree → HDBSCAN groups, nearest-peer correlation"]].forEach(([y, t], i) => {
    arrow(s, 0.8, y + 0.32 + (i === 2 ? 0.1 : 0), 1.0, y + 0.32 + (i === 2 ? 0.1 : 0), MUTED, 1.5);
    box(s, 1.0, y, 3.3, i === 2 ? 0.85 : 0.65, t, { fill: i === 2 ? PALE : TILE, fontSize: 14, color: i === 2 ? TEAL : INK, bold: i === 2 });
  });
  // column 2
  box(s, 4.75, 2.0, 5.55, 0.6, "Late move: 3:50 price vs average price since 9:30", { fill: TILE, fontSize: 15 });
  arrow(s, 7.52, 2.62, 7.52, 2.82, MUTED, 1.5);
  box(s, 4.75, 2.85, 5.55, 0.55, "Leave out tonight's earnings reporters", { fill: TILE, fontSize: 15 });
  arrow(s, 6.1, 3.42, 6.1, 3.68, MUTED, 1.5);
  arrow(s, 8.95, 3.42, 8.95, 3.68, MUTED, 1.5);
  box(s, 4.75, 3.7, 2.7, 1.55, [{ text: "TDA half", options: { bold: true, breakLine: true } }, { text: "rank grouped stocks", options: { breakLine: true } }, { text: "regress on [groups, β]", options: { breakLine: true } },
    R_("w = m"), S_("near"), R_(" · m"), S_("vol"), R_(" / σ²")], { fill: TEAL, color: WHITE, fontSize: 14 });
  box(s, 7.6, 3.7, 2.7, 1.55, [{ text: "PCA half", options: { bold: true, breakLine: true } }, { text: "rank all stocks", options: { breakLine: true } }, { text: "regress on", options: { breakLine: true } }, { text: "[1, β, 15 loading factors]", options: { breakLine: true } },
    R_("w = m"), S_("vol"), R_(" / σ²")], { fill: BLUE, color: WHITE, fontSize: 14 });
  arrow(s, 6.1, 5.27, 6.1, 5.53, MUTED, 1.5);
  arrow(s, 8.95, 5.27, 8.95, 5.53, MUTED, 1.5);
  box(s, 4.75, 5.55, 5.55, 0.65, [R_("h = ½ h"), S_("TDA"), R_(" + ½ h"), S_("PCA"), { text: ", $1 of positions → trade", options: {} }], { fill: DARK, color: WHITE, fontSize: 15 });
  // column 3
  arrow(s, 10.32, 5.87, 10.58, 5.87, MUTED, 1.5);
  box(s, 10.6, 5.4, 2.1, 0.95, "Sell everything in the 9:30 opening auction", { fill: DARK, color: WHITE, fontSize: 14 });
  // history feeds today
  arrow(s, 4.33, 3.25, 4.72, 3.25, TEAL, 2);
  // enhancements: a box in column 3, and a matching orange number on the diagram where each one enters
  const L = D.ladder, lv = Object.values(L);
  const badge = (x, y, n) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: 0.3, h: 0.3, fill: { color: ORANGE }, line: { color: WHITE, width: 1 } });
    s.addText(String(n), T({ x, y, w: 0.3, h: 0.3, fontSize: 12, bold: true, color: WHITE, align: "center", valign: "middle" }));
  };
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 10.6, y: 1.5, w: 2.1, h: 3.3, fill: { color: "FFF3EA" }, line: { color: ORANGE, width: 1 }, rectRadius: 0.08 });
  s.addText("Enhancements", T({ x: 10.72, y: 1.58, w: 1.9, h: 0.35, fontSize: 15, bold: true, color: ORANGE }));
  const enh = [["Skip tonight's reporters", lv[1] - lv[0]], ["Blend with the PCA half", lv[2] - lv[1]],
    [[R_("m"), S_("near"), { text: ": nearest peer (TDA)", options: {} }], lv[3] - lv[2]], [[R_("m"), S_("vol"), { text: ": late volume (both)", options: {} }], lv[4] - lv[3]]];
  enh.forEach(([t, gain], i) => {
    const y = 2.0 + i * 0.62;
    badge(10.7, y + 0.03, i + 1);
    s.addText((Array.isArray(t) ? t : [{ text: t, options: {} }]).concat([{ text: "  " + sg(gain), options: { bold: true, color: ORANGE } }]),
      T({ x: 11.07, y, w: 1.52, h: 0.58, fontSize: 12.5 }));
  });
  s.addText(`Sharpe ${lv[0].toFixed(2)} → ${lv[4].toFixed(2)}`, T({ x: 10.72, y: 4.45, w: 1.9, h: 0.3, fontSize: 13, bold: true }));
  badge(9.92, 2.97, 1);            // leave out reporters
  badge(9.92, 5.72, 2);            // the blend
  badge(6.78, 3.78, 3);            // TDA weight: nearest peer
  badge(7.11, 3.78, 4);            //             late volume
  badge(9.94, 3.78, 4);            // PCA weight: late volume
  s.addText([R_("m"), S_("near"), { text: ", ", options: {} }, R_("m"), S_("vol"), { text: ": each from 0.5 to 1.5 (nearest-peer closeness; crowded last hour); their product, 0.25 to 2.25", options: {} }],
    T({ x: 0.6, y: 6.45, w: 9.7, h: 0.35, fontSize: 13, color: MUTED }));
  s.addNotes("The whole recipe on one page; this is what runs every trading day. " +
    "Before the open, from the past year of daily returns: each stock's beta and volatility, its 15 PCA loading factors, and from the H0 tree the HDBSCAN groups and each stock's nearest-peer correlation. " +
    "At 3:50: measure the late moves and drop tonight's earnings reporters. Then each half ranks its own stocks, the TDA half only the stocks with a group, and runs its regression: the TDA half on the group columns and beta, the PCA half on a constant, beta and 15 loading factors. " +
    "Each stock's weight is 1 over its variance, times the late-volume multiplier, and in the TDA half also the nearest-peer multiplier. " +
    "Bet against the leftovers, average the halves, scale to one dollar of positions, and trade. Next morning, sell everything in the opening auction. " +
    "The orange box lists the four enhancements on top of the base TDA book, each with its gain in Sharpe ratio from the ladder a few slides back, and the orange numbers show where each one enters the diagram: " +
    "one, tonight's reporters are dropped before ranking; two, the PCA half is blended in; three and four, the two weights multiply the regression weight, the nearest-peer weight in the TDA half only, the late-volume weight in both.");
}

// 31. Night results
{
  const s = content("The night arm", "THE NIGHT ARM · RESULTS", "The night arm: results");
  const c = D.cum_night;
  s.addChart(pres.charts.LINE, [
    { name: "Fast: filled at the 3:50 price", labels: c.fast.dates, values: c.fast.values },
    { name: "Worked: filled at the 3:50–4:00 average", labels: c.worked.dates, values: c.worked.values },
  ], Object.assign({ x: 0.5, y: 1.5, w: 8.2, h: 5.2, chartColors: [TEAL, BLUE], lineSize: 2.25, lineDataSymbol: "none",
    catAxisLabelFrequency: 52, valAxisLabelFormatCode: "0", valAxisMinVal: floorTo(c.fast.values.concat(c.worked.values), 100), valAxisMajorUnit: 100 }, LEG, AX, valTitle("Total gain at 10×, % of capital, not reinvested")));
  s.addText(F.sharpe.toFixed(2), T({ x: 9.0, y: 1.6, w: 3.7, h: 0.85, fontSize: 52, bold: true, color: TEAL }));
  s.addText(`Sharpe, fast · ${pc(F.pct_per_year_10x)} a year at 10×`, T({ x: 9.0, y: 2.45, w: 3.7, h: 0.4, fontSize: 16 }));
  s.addText(W.sharpe.toFixed(2), T({ x: 9.0, y: 3.05, w: 3.7, h: 0.7, fontSize: 40, bold: true, color: BLUE }));
  s.addText(`Sharpe, worked · ${pc(W.pct_per_year_10x)} a year`, T({ x: 9.0, y: 3.75, w: 3.7, h: 0.4, fontSize: 16 }));
  s.addText([{ text: `${pc(F.up_days * 100)} of days up`, options: { breakLine: true } }, { text: `Worst day ${m(F.worst_day_pct_10x, 1)}%`, options: { breakLine: true } },
    { text: `2024 on: ${F.from_2024.toFixed(2)}` }], T({ x: 9.0, y: 4.45, w: 3.7, h: 1.2, fontSize: 17, color: SOFT }));
  s.addText(`Worked is the realistic one: $100M can't all trade at one price. Earnings skipped using filing times known afterwards; with last year's dates, worked ${D.earnings["last year's night +/- 1 trading days"].worked.toFixed(2)}.`,
    T({ x: 9.0, y: 5.4, w: 3.7, h: 1.35, fontSize: 14, color: MUTED }));
  s.addNotes(`The night arm, February 2017 to December 3, 2026. Filled at the 3:50 price, the Sharpe is ${F.sharpe.toFixed(2)}, with a 95% interval of ${F.low.toFixed(2)} to ${F.high.toFixed(2)}, about ${pc(F.pct_per_year_10x)} a year at 10 times. ` +
    `Filled realistically, spreading the trade over 3:50 to 4:00 at the average price, ${W.sharpe.toFixed(2)}, ${pc(W.pct_per_year_10x)} a year. ` +
    `It is up on ${pc(F.up_days * 100)} of days. The worst day was ${m(F.worst_day_pct_10x, 1)}% of capital, in March 2020, and the largest fall from a peak ${m(F.max_drawdown_pct_10x, 1)}%. ` +
    `It is weaker since 2024: ${F.before_2024.toFixed(2)} before, ${F.from_2024.toFixed(2)} after, still strong. ` +
    `Without reinvesting, $10 million would have made about $${Math.round(F.profit_musd_10m)} million. ` +
    `The ${N.last17.days} additional sessions after November 9, on which no setting was chosen, made ${N.last17.bps_per_day.toFixed(2)} basis points a day: positive, but too few days to prove anything. ` +
    `One more honest note: these figures leave out tonight's earnings reporters using filing times only known afterwards. With last year's dates the worked figure is ${D.earnings["last year's night +/- 1 trading days"].worked.toFixed(2)}.\n\n` + SRC);
}

// =====================================================================================================
// F. THE DAY ARM
pres.addSection({ title: "The day arm" });
// 32. Day arm
{
  const s = content("The day arm", "THE DAY ARM", "The day arm: same math, different clock");
  const x0 = 0.9, xw = 11.5, tm = (min) => x0 + (min / 390) * xw, y = 2.35;
  [[0, 30, "E4ECEB"], [30, 60, "BFD8D5"], [60, 380, "EEF3F2"], [380, 390, "2E3E3D"]].forEach(([a, b, c]) =>
    s.addShape(pres.shapes.RECTANGLE, { x: tm(a), y, w: tm(b) - tm(a), h: 0.5, fill: { color: c }, line: { color: c } }));
  s.addText("hold", T({ x: tm(60), y, w: tm(380) - tm(60), h: 0.5, fontSize: 15, color: SOFT, align: "center", valign: "middle" }));
  [[0, "9:30", "open", false, false], [30, "10:00", "measure the move since yesterday's close", true, true], [60, "10:30", "fully in", false, true], [380, "3:50", "exit; the night arm trades", true, true]].forEach(([mn, time, what, above, ours]) => {
    const x = tm(mn);
    s.addShape(pres.shapes.LINE, { x, y: above ? y - 0.35 : y + 0.5, w: 0, h: 0.35, line: { color: ours ? TEAL : "8A8A8A", width: 2 } });
    const bx = mn > 300 ? x - 3.2 : mn === 0 ? x : x - 0.3;
    s.addText([{ text: time + "  ", options: { bold: true } }, { text: what }], T({ x: bx, y: above ? y - 0.75 : y + 0.9, w: mn === 30 ? 5.2 : 3.4, h: 0.4, fontSize: 14,
      color: ours ? TEAL : SOFT, align: mn > 300 ? "right" : "left", valign: above ? "bottom" : "top" }));
  });
  s.addTable([
    [{ text: "", options: { fill: { color: TEAL } } }, hdr("Night arm"), hdr("Day arm")],
    [{ text: "Late move", options: { bold: true } }, { text: "ln(price 3:50 ÷ average since 9:30)" }, { text: "ln(price 10:00 ÷ yesterday's close)" }],
    [{ text: "Held", options: { bold: true } }, { text: "3:50 → next 9:30 open" }, { text: "entered 10:00–10:30 → out at 3:50" }],
    [{ text: "Steps 2–4", options: { bold: true } }, { text: "rank, regress, bet, blend" }, { text: "the same; ties share a rank; no late-volume weight", options: { bold: true, color: TEAL } }],
  ], Object.assign({ x: 0.6, y: 3.85, w: 7.8, colW: [1.4, 3.2, 3.2], rowH: 0.55, fontSize: 15 }, TABLE));
  const Dy = D.day;
  s.addText(Dy.sharpe.toFixed(2), T({ x: 8.9, y: 3.75, w: 3.8, h: 0.8, fontSize: 48, bold: true, color: TEAL }));
  s.addText(`Sharpe · ${pc(Dy.pct_per_year_10x)} a year at 10×`, T({ x: 8.9, y: 4.55, w: 3.8, h: 0.4, fontSize: 16 }));
  s.addText(`Correlation with the night: ${D.night_day.corr.toFixed(2)}`, T({ x: 8.9, y: 5.1, w: 3.8, h: 0.4, fontSize: 16, color: SOFT }));
  s.addText(`TDA + PCA beats PCA alone: ${iv(Dy.tda_gain)}`, T({ x: 8.9, y: 5.6, w: 3.8, h: 0.8, fontSize: 16, bold: true, color: TEAL }));
  s.addNotes("The same machine runs a second time each day. The day arm's signal is each stock's move from yesterday's close to 10:00, the first half hour of trading plus the overnight gap. " +
    "It enters over 10:00 to 10:30 at the average price and exits at 3:50, just as the night arm trades. Ranking, the two regressions, the bet against the leftover and the blend are the same, with two differences: stocks with exactly the same move share a rank, and there is no late-volume weight. " +
    `It earns a Sharpe of ${Dy.sharpe.toFixed(2)}, about ${pc(Dy.pct_per_year_10x)} a year at 10 times, and it is almost unrelated to the night arm: correlation ${D.night_day.corr.toFixed(2)}. ` +
    `Here TDA's half matters more: the blend beats PCA alone by ${iv(Dy.tda_gain)}. ` +
    "Detail: which stocks trade is decided at 10:00 without knowing whether a 3:50 price will exist, a fix from the independent review in study 59.\n\n" +
    // the user's note (added in PowerPoint, December 16)
    "I think it makes sense to consider the noise that builds up over the course of a day but also the noise that comes from the opening market. \n\n" + SRC);
}

// 33. Night + day
{
  const s = content("The day arm", "THE DAY ARM", "Night + day: two nearly unrelated arms");
  const c = D.cum_day, ND = D.night_day;
  s.addChart(pres.charts.LINE, [
    { name: "Night + day", labels: c.both.dates, values: c.both.values },
    { name: "Night", labels: c.night.dates, values: c.night.values },
    { name: "Day", labels: c.day.dates, values: c.day.values },
  ], Object.assign({ x: 0.5, y: 1.5, w: 8.0, h: 5.2, chartColors: [DARK, TEAL, ORANGE], lineSize: 2.25, lineDataSymbol: "none",
    catAxisLabelFrequency: 52, valAxisLabelFormatCode: "0", valAxisMinVal: floorTo(c.both.values.concat(c.night.values, c.day.values), 100), valAxisMajorUnit: 100 }, LEG, AX, valTitle("Total gain at 10×, % of capital, not reinvested")));
  s.addText(ND.sharpe.toFixed(2), T({ x: 8.8, y: 1.6, w: 3.9, h: 0.85, fontSize: 52, bold: true, color: DARK }));
  s.addText(`Sharpe · ${pc(ND.pct_per_year_10x)} a year at 10×`, T({ x: 8.8, y: 2.45, w: 3.9, h: 0.4, fontSize: 16 }));
  s.addText(ND.corr.toFixed(2), T({ x: 8.8, y: 3.0, w: 1.15, h: 0.65, fontSize: 32, bold: true, color: ORANGE, valign: "middle" }));
  s.addText("correlation between the arms' daily returns: nearly unrelated", T({ x: 9.95, y: 3.0, w: 2.75, h: 0.65, fontSize: 14, color: SOFT, valign: "middle" }));
  tile(s, 8.8, 3.85, 3.9, 1.4);
  s.addText("night + k × day", T({ x: 9.0, y: 3.93, w: 3.6, h: 0.45, fontSize: 20, fontFace: MATH, color: TEAL }));
  s.addText("k = night's risk ÷ day's risk over the past 126 days, kept between ¼ and 4", T({ x: 9.0, y: 4.4, w: 3.6, h: 0.8, fontSize: 14, color: SOFT }));
  s.addText(`TDA + PCA beats PCA alone by ${iv(ND.tda_gain)}: TDA's clearest trading result.`, T({ x: 8.8, y: 5.45, w: 3.9, h: 1.1, fontSize: 16, bold: true, color: TEAL }));
  s.addNotes(`The two arms are nearly unrelated: day by day, their returns correlate only ${ND.corr.toFixed(2)}. So adding them smooths the ride, because a bad night is usually not a bad day. We scale the day arm so it carries about the same risk as the night arm, measured over the past half year. ` +
    `Together: a Sharpe of ${ND.sharpe.toFixed(2)}, 95% interval ${ND.low.toFixed(2)} to ${ND.high.toFixed(2)}, about ${pc(ND.pct_per_year_10x)} a year at 10 times, before costs. ` +
    `And this is where TDA earns its place most clearly: with the TDA half, the combined book beats the PCA-only version by ${iv(ND.tda_gain)}. ` +
    "Adding the day arm to the night arm helps by about +0.37 before costs, but that gain is inconclusive: its interval includes zero.\n\n" + SRC);
}

// 34. How sure: compare two books on the same re-run days (asked December 15)
{
  const s = content("The day arm", "THE DAY ARM · HOW SURE ARE WE?", "Generating Confidence Intervals and Comparing Books");
  const B = D.boot_pair, X = 0.6, Wd = 6.3, lw = 1.45;
  s.addText("One re-run of history, used for both books", T({ x: X, y: 1.6, w: Wd, h: 0.4, fontSize: 16, bold: true }));
  [["TDA + PCA", 2.2], ["PCA only", 2.8]].forEach(([lab, y]) => {
    s.addText(lab, T({ x: X, y, w: lw, h: 0.42, fontSize: 15, bold: true, valign: "middle" }));
    rerunStrip(s, X + lw, y, Wd - lw, 0.42, B.starts, B.days);
  });
  s.addText("same stretches, same order", T({ x: X + lw, y: 3.27, w: Wd - lw, h: 0.3, fontSize: 12, color: MUTED }));
  arrow(s, X + Wd / 2 + 0.6, 3.6, X + Wd / 2 + 0.6, 3.85, MUTED, 1.75);
  box(s, X + lw, 3.88, Wd - lw, 0.62, [R_("gap = Sharpe"), S_("TDA + PCA"), R_(" − Sharpe"), S_("PCA only")], { fill: TILE, fontSize: 17 });
  s.addText("Repeat 2,000 times. The middle 95% of the gaps is the interval.", T({ x: X + lw, y: 4.62, w: Wd - lw, h: 0.5, fontSize: 15 }));
  s.addText(`Both books live through the same days: their daily returns correlate ${B.corr.toFixed(2)}. A stormy stretch hits both, so it cancels in the gap.`,
    T({ x: X, y: 5.25, w: Wd, h: 0.8, fontSize: 15, color: SOFT }));
  // the gap's 2,000 re-runs, same days (top) and each book on its own days (bottom), same scale
  const hx = 7.4, hw = 5.3, yb1 = 3.45, yb2 = 5.4, H1 = 1.5;
  const p1 = { x: hx, w: hw, h: H1, lo: B.lo, step: B.step, max: 500 };
  const xp = histo(s, Object.assign({ yb: yb1, counts: B.paired, low: B.low, high: B.high }, p1));
  histo(s, Object.assign({ yb: yb2, counts: B.apart, low: B.apart_low, high: B.apart_high, inside: GREY }, p1));
  s.addText("Same days for both (what we use)", T({ x: hx, y: 1.6, w: hw, h: 0.35, fontSize: 15, bold: true, color: TEAL }));
  s.addText("Each book on its own days", T({ x: hx, y: 3.75, w: hw, h: 0.35, fontSize: 15, bold: true, color: MUTED }));
  const tx = xp(1.1), tw = hx + hw + 0.05 - tx;
  s.addText([{ text: sg(B.diff), options: { bold: true, color: TEAL, fontSize: 20, breakLine: true } }, { text: `interval ${m(B.low)} to ${m(B.high)}`, options: { breakLine: true } },
    { text: "zero is outside the interval", options: { color: SOFT } }], T({ x: tx, y: 2.0, w: tw, h: 1.1, fontSize: 14 }));
  s.addText([{ text: `interval ${m(B.apart_low)} to ${m(B.apart_high)}`, options: { bold: true, color: MUTED, breakLine: true } },
    { text: "zero is inside: inconclusive", options: { color: SOFT } }], T({ x: tx, y: 4.2, w: tw, h: 0.65, fontSize: 14 }));
  seg(s, xp(0), yb1, xp(0), yb1 - 1.55, { color: ORANGE, width: 2, dashType: "dash" });
  seg(s, xp(0), yb2, xp(0), yb2 - 1.2, { color: ORANGE, width: 2, dashType: "dash" });
  s.addText("zero", T({ x: xp(0) - 0.75, y: 1.95, w: 0.7, h: 0.3, fontSize: 14, bold: true, color: ORANGE, align: "right" }));
  [-1, 0, 1, 2].forEach((v) => s.addText(String(v).replace("-", "−"), T({ x: xp(v) - 0.3, y: yb2 + 0.06, w: 0.6, h: 0.28, fontSize: 13, color: MUTED, align: "center" })));
  s.addText("Gap in Sharpe, night + day: TDA + PCA minus PCA only", T({ x: hx, y: yb2 + 0.34, w: hw, h: 0.3, fontSize: 12, color: MUTED, align: "center" }));
  s.addText("A gap counts only when its 95% interval excludes zero. Every comparison in this talk is made this way.",
    T({ x: 0.6, y: 6.25, w: 12.1, h: 0.5, fontSize: 17, bold: true, color: TEAL }));
  s.addNotes(`How sure are we that TDA really helps here? The gap is ${sg(B.diff)} in Sharpe. We use the same re-run idea as for the first try, with one change: each re-run of history is used for both books, the same stretches in the same order, and we record the gap between their Sharpe ratios. ` +
    `Two thousand re-runs give the top picture: the middle 95% of the gaps runs from ${m(B.low)} to ${m(B.high)}. Zero is outside the interval, so we count the gain. ` +
    `Why the same days? The two books hold mostly the same stocks and live through the same market: their daily returns correlate ${B.corr.toFixed(2)}. A stormy stretch lowers both Sharpe ratios together, so it hardly moves the gap. ` +
    `If instead each book got its own random re-run, the bottom picture, the storms would land on one book and not the other, and the interval would run from ${m(B.apart_low)} to ${m(B.apart_high)}: far too wide to say anything. ` +
    "Every comparison in this talk, the scorecard included, uses the same days for both versions.\n\n" +
    `Night + day, filled at the 3:50 price, ${B.days.toLocaleString("en-US")} days to December 3, 2026; 60-day stretches, 2,000 re-runs, seed 0 (study 61's paired test). The bottom picture re-runs the PCA-only book with a different seed.`);
}

// =====================================================================================================
// G. RESULTS: THE PEAK
pres.addSection({ title: "Results" });
// 35. Year by year
{
  const s = content("Results", "RESULTS", "Every year positive");
  const Y = D.years, yrs = Object.keys(Y.fast), labels = yrs.map((y) => (y === "2026" ? "2026*" : y));
  s.addChart(pres.charts.BAR, [
    { name: "Night (fast)", labels, values: yrs.map((y) => Math.round(Y.fast[y])) },
    { name: "Night + day", labels, values: yrs.map((y) => Math.round(Y.night_day[y])) },
  ], Object.assign({ x: 0.5, y: 1.5, w: 12.2, h: 4.55, barDir: "col", barGapWidthPct: 50, chartColors: [TEAL, DARK],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0", dataLabelFontSize: 13, dataLabelColor: INK, dataLabelFontFace: "+mn-lt",
    valAxisMinVal: 0, valAxisMaxVal: 400, valAxisMajorUnit: 100, catAxisLabelFontSize: 14 }, LEG, AX, valTitle("% gain in the year at 10×")));
  s.addText(`Profit on $10M, not reinvested: $${Math.round(D.profit_night_day_musd)}M from night + day ($${Math.round(F.profit_musd_10m)}M from the night arm alone).`,
    T({ x: 0.6, y: 6.15, w: 12.1, h: 0.4, fontSize: 18, bold: true }));
  s.addText("Compounded within each year, before costs. 2017 starts February 2; *2026 ends December 3.", T({ x: 0.6, y: 6.6, w: 11.5, h: 0.35, fontSize: 13, color: MUTED }));
  s.addNotes(`Year by year, the percentage gain on capital at 10 times leverage. The night arm made money every year, from ${Math.round(Math.min(...Object.values(Y.fast)))}% in its weakest year, 2023, to ${Math.round(Math.max(...Object.values(Y.fast)))}% in 2020, when markets were most chaotic and price pressure was everywhere. ` +
    `With the day arm added, every year is higher. Without reinvesting, $10 million would have made about $${Math.round(F.profit_musd_10m)} million from the night arm and $${Math.round(D.profit_night_day_musd)} million from both. ` +
    "These are before trading costs; the next slide is the rough reality check, with both arms.\n\n" + SRC);
}

// 36. After costs: night + day, next to the night alone (asked December 15; study 62)
{
  const s = content("Results", "RESULTS · A ROUGH REALITY CHECK", "Mock Execution Costs");
  const C = D.costs_nd, nd = C["night fast + day"], nf = C["night fast"], nw = C["night worked"], ndw = C["night worked + day"];
  const cats = ["Before costs", "Fee only (filled at the midpoint)", "After the effective spread", "Crossing the quoted spread"];
  const vals = (b) => [b.gross, b.midpoint.net_sharpe, b["effective spread"].net_sharpe, b["cross the spread"].net_sharpe];
  s.addChart(pres.charts.BAR, [{ name: "Night + day", labels: cats, values: vals(nd) }, { name: "Night alone", labels: cats, values: vals(nf) }],
    Object.assign({ x: 0.5, y: 1.5, w: 7.6, h: 4.95, barDir: "col", barGapWidthPct: 55, chartColors: [DARK, TEAL],
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelFontSize: 14, dataLabelColor: INK, dataLabelFontFace: "+mn-lt",
      valAxisMinVal: -3, valAxisMaxVal: 6, valAxisMajorUnit: 1, catAxisLabelFontSize: 13 }, LEG, AX, valTitle("Sharpe ratio, filled at the 3:50 price")));
  const e = nd["effective spread"], ef = nf["effective spread"];
  const addGross = nd.gross_bps - nf.gross_bps, addCost = e.cost_bps_per_day - ef.cost_bps_per_day;
  s.addText("Night + day, after the spread", T({ x: 8.45, y: 1.6, w: 4.25, h: 0.4, fontSize: 16, bold: true }));
  s.addText(e.net_sharpe.toFixed(2), T({ x: 8.45, y: 2.0, w: 4.25, h: 0.8, fontSize: 44, bold: true, color: DARK }));
  s.addText(`interval ${m(e.low)} to ${m(e.high)} · ${pc(e.pct)} a year at 10×`, T({ x: 8.45, y: 2.8, w: 4.25, h: 0.4, fontSize: 15, color: SOFT }));
  s.addText(`Night alone: ${ef.net_sharpe.toFixed(2)} (${pc(ef.pct)} a year)`, T({ x: 8.45, y: 3.35, w: 4.25, h: 0.45, fontSize: 19, bold: true, color: TEAL }));
  s.addText(`Adding the day arm after costs: ${iv(C.day_added)}, interval excludes zero`, T({ x: 8.45, y: 3.95, w: 4.25, h: 0.75, fontSize: 16, bold: true }));
  s.addText(`The day arm adds ${addGross.toFixed(2)} bps a day before costs and ${addCost.toFixed(2)} bps of modeled costs: its morning trades pay about twice the 3:50 spread.`,
    T({ x: 8.45, y: 4.85, w: 4.25, h: 1.1, fontSize: 15, color: SOFT }));
  s.addText("Rough: spreads sampled on every 5th trading day, plus the SEC fee. No real order was ever placed.", T({ x: 0.6, y: 6.55, w: 12.1, h: 0.35, fontSize: 13, color: MUTED }));
  s.addNotes("One slide on costs, as a rough check, not a result. Every trade pays part of the gap between the buying and selling price, the spread. We measured spreads on every fifth trading day and applied them, plus the SEC fee on sales. " +
    `Before costs, night + day is the stronger book: ${nd.gross.toFixed(2)} against ${nf.gross.toFixed(2)} for the night alone. Paying only the fee, at the midpoint price, both lose a little. ` +
    `Paying the effective spread, what trades actually paid on average, night + day falls to ${e.net_sharpe.toFixed(2)}, interval ${m(e.low)} to ${m(e.high)}, about ${pc(e.pct)} a year at 10 times. The night alone falls to ${ef.net_sharpe.toFixed(2)}, about ${pc(ef.pct)} a year. ` +
    `So after costs the order flips: adding the day arm lowers the Sharpe by ${m(-C.day_added.diff)}, interval ${m(C.day_added.low)} to ${m(C.day_added.high)}, which excludes zero. ` +
    `Why: the day arm adds about ${addGross.toFixed(2)} basis points a day before costs, and about ${addCost.toFixed(2)} basis points a day of modeled costs, mostly spreads plus a little in fees. Its trades happen in the morning, when spreads are about twice as wide as at 3:50 (study 35), and the combined book trades about ${(nd.traded / nf.traded).toFixed(1)} times as much. Nothing is left, but its risk stays. ` +
    `On its own, the day arm after the spread is ${m(C["day arm"]["effective spread"].net_sharpe)}. ` +
    `With the realistic worked fill: night + day ${ndw["effective spread"].net_sharpe.toFixed(2)}, the night alone ${nw["effective spread"].net_sharpe.toFixed(2)}; trading the night only in the closing and opening auctions gives ${D.costs["closing auction in, 3:50 signal"]["auctions only"].net_sharpe.toFixed(2)}. Paying the full quoted spread nearly erases even the night alone: ${nf["cross the spread"].net_sharpe.toFixed(2)} fast, ${nw["cross the spread"].net_sharpe.toFixed(2)} worked. ` +
    `After costs, TDA's edge over PCA alone in night + day shrinks to ${iv(C.tda_gain)}: inconclusive. ` +
    "The honest summary: before costs both arms are strong; after rough costs only the night arm clearly survives, and only real trading would settle it.\n\n" +
    "Costs: study 62 (equity/results/s62_night_day_costs), same window and books as study 61; NUMBERS.md section 2.");
}

// 37. What TDA adds (night + day first, asked December 15)
{
  const s = content("Results", "RESULTS", "What TDA adds");
  const verdict = (t) => ({ text: t, options: { align: "center", bold: t === "Excludes 0", color: t === "Excludes 0" ? TEAL : MUTED } });
  const nd = D.night_day.tda_gain, ndc = D.costs_nd.tda_gain;
  const rows = [
    ["TDA + PCA vs PCA alone, night + day", iv(nd), "Excludes 0"],
    ["…the same, after the effective spread", iv(ndc), "Inconclusive"],
    ["TDA groups vs sectors (night arm)", iv(HD["TDA groups minus sectors"]), "Excludes 0"],
    ["Persistence vs one cut of the same tree (night arm)", iv(HD["persistence selection minus one cut of the same tree"]), "Excludes 0"],
    ["TDA groups vs plain clustering (night arm)", iv(HD["TDA groups minus plain clustering (matched count)"]), "Inconclusive"],
    ["Fitted per-stock peers + PCA vs the book (night arm)", iv(HD["per-stock peers + PCA minus the book"]), "Inconclusive"],
  ];
  s.addTable([[hdr("Comparison (filled at the 3:50 price)", { align: "left" }), hdr("Gain in Sharpe (95% interval)"), hdr("Interval")]]
    .concat(rows.map(([a, b, c]) => [{ text: a }, cc(b), verdict(c)])),
    Object.assign({ x: 0.6, y: 1.6, w: 12.1, colW: [6.0, 3.9, 2.2], rowH: 0.5, fontSize: 16 }, TABLE));
  s.addText("Hedges were compared on the night arm, where the hedge was built. The day arm was run with TDA + PCA and with PCA alone.",
    T({ x: 0.6, y: 5.25, w: 12.1, h: 0.35, fontSize: 13, color: MUTED }));
  s.addText("TDA finds good peers from returns alone. Simpler tools built on the same idea come close.", T({ x: 0.6, y: 5.85, w: 12.1, h: 0.8, fontSize: 20, bold: true, color: TEAL }));
  s.addNotes("Here is the honest scorecard for topology, each result next to a plain competitor, each gap with its interval from re-running the same days for both versions. " +
    "The trading result first: in the night-plus-day book, the TDA half adds over PCA alone, and the interval excludes zero. After rough costs that edge shrinks and becomes inconclusive. " +
    "Then the hedges, compared on the night arm, where they were built: TDA's groups hedge far better than sectors, and persistence is far better than one cut of the same tree. " +
    "Inconclusive: a plain correlation clustering, cut to the same number of groups, is not clearly worse. Fitting each stock its own peers, a method suggested by the independent review, is level with the book. " +
    `On the night arm alone, the blend's gain over PCA is ${iv(HD["the book (TDA + PCA) minus PCA 15"])}, its interval just excluding zero. ` +
    `Two changes side by side, both at the 3:50 fill: adding day trading to the night book, ${iv(D.night_day_minus_night)} before costs and ${iv(D.costs_nd.day_added)} after; switching from PCA alone to the blend with both arms, ${iv(D.night_day.tda_gain)} before and ${iv(D.costs_nd.tda_gain)} after. ` +
    "So the fair framing: topology is a good, principled way to find peers without being told the industries, and persistence is what makes it work. It is not magic; methods built on the same idea come close.\n\n" +
    "Intervals: 60-day stretches, 2,000 re-runs, the same days for both versions.");
}

// =====================================================================================================
// H. RINGS
pres.addSection({ title: "Rings" });
// 38. Rings
{
  const s = content("Rings", "H1: RINGS", "Rings: loops of 4 or more stocks");
  // triangle
  s.addShape(pres.shapes.ISOSCELES_TRIANGLE, { x: 0.8, y: 2.0, w: 1.7, h: 1.5, fill: { color: "CFE3E1" }, line: { color: TEAL, width: 2.5 } });
  [[1.65, 2.0], [0.8, 3.5], [2.5, 3.5]].forEach(([x, y]) => s.addShape(pres.shapes.OVAL, { x: x - 0.14, y: y - 0.14, w: 0.28, h: 0.28, fill: { color: TEAL }, line: { color: WHITE, width: 1.5 } }));
  s.addText("3 stocks: the last link fills the triangle at once. No hole.", T({ x: 0.6, y: 3.85, w: 2.2, h: 1.3, fontSize: 15 }));
  // square
  const sq = [[3.3, 2.0], [4.8, 2.0], [4.8, 3.5], [3.3, 3.5]];
  sq.forEach(([x, y], i) => { const [x2, y2] = sq[(i + 1) % 4]; seg(s, x, y, x2, y2, { color: ORANGE, width: 2.5 }); });
  seg(s, 3.3, 2.0, 4.8, 3.5, { color: GREY, width: 1.5, dashType: "dash" });
  sq.forEach(([x, y]) => s.addShape(pres.shapes.OVAL, { x: x - 0.14, y: y - 0.14, w: 0.28, h: 0.28, fill: { color: ORANGE }, line: { color: WHITE, width: 1.5 } }));
  s.addText("4 stocks in a loop: a hole, a ring. It fills when a link across (dashed) arrives.", T({ x: 3.1, y: 3.85, w: 2.0, h: 1.5, fontSize: 15 }));
  s.addText("About 3 significant rings a day, with ~20 stocks on them.", T({ x: 0.6, y: 5.6, w: 4.4, h: 0.9, fontSize: 17, bold: true, color: TEAL }));
  s.addImage({ path: MF + "persistence_h1.png", x: 5.3, y: 1.75, w: 7.4, h: 2.9, altText: "H1 persistence diagrams, real stocks and the same stocks with links scrambled" });
  const P = D.persistence;
  s.addText("Real rings are born at smaller distances and some last longer. Scrambled ones appear late and die fast.", T({ x: 5.4, y: 4.9, w: 7.3, h: 0.8, fontSize: 16, color: SOFT }));
  s.addNotes("Groups helped us decide what to hedge. Could loops in the same network tell us which moves would reverse? " +
    "H0 was about clumps. The next level, H1, is about rings: loops in the network that enclose a hole. " +
    "Three stocks can't make a ring here: as soon as all three links exist, the triangle is filled in, by the rules of how the shape is built. So a ring needs at least 4 stocks linked in a loop, with no link across yet. " +
    "When a link across appears, the hole fills and the ring dies. Like H0, each ring has a birth distance and a death distance, plotted here. " +
    `On December 3, the real stocks show ${P.real.h1.count} small rings; the longest lives ${P.real.h1.max_life.toFixed(2)}, against at most ${P.scrambled.h1.max_life.toFixed(2)} when the links are scrambled. ` +
    "Testing against a market-plus-sectors world, about 3 rings a day are significant, with about 20 stocks on them. Rings are real structure. The question is whether they are useful.");
}

// 39. A ring is born and fills
{
  const s = content("Rings", "H1: RINGS", "How a ring is born and how it fills in");
  const RG = D.ring, cx = 3.4, cy = 4.15, Rr = 1.85;
  const pos = RG.names.map((_, k) => [cx + Rr * Math.cos(((-90 + 60 * k) * Math.PI) / 180), cy + Rr * Math.sin(((-90 + 60 * k) * Math.PI) / 180)]);
  const secColor = { "Health Care": TEAL, "Information Technology": BLUE, Industrials: PURPLE };
  const C = RG.corr;
  for (let k = 0; k < 6; k++) {
    const j = (k + 1) % 6, birth = (k === 5);
    seg(s, pos[k][0], pos[k][1], pos[j][0], pos[j][1], { color: birth ? ORANGE : "9A9A9A", width: birth ? 5 : 2.5 });
    const mx = (pos[k][0] + pos[j][0]) / 2, my = (pos[k][1] + pos[j][1]) / 2, ox = (mx - cx) * 0.28, oy = (my - cy) * 0.28;
    s.addText(C[k][j].toFixed(2), T({ x: mx + ox - 0.35, y: my + oy - 0.17, w: 0.7, h: 0.34, fontSize: 14, bold: birth, color: birth ? ORANGE : SOFT, align: "center", valign: "middle" }));
  }
  const a = RG.names.indexOf(RG.closing[0]), b = RG.names.indexOf(RG.closing[1]);
  seg(s, pos[a][0], pos[a][1], pos[b][0], pos[b][1], { color: DARK, width: 2.5, dashType: "dash" });
  s.addText(RG.closing[2].toFixed(2), T({ x: cx - 0.35, y: (pos[a][1] + pos[b][1]) / 2 - 0.4, w: 0.7, h: 0.34, fontSize: 14, bold: true, color: DARK, align: "center" }));
  RG.names.forEach((nm, k) => {
    const c = secColor[RG.sectors[nm]] || GREY;
    s.addShape(pres.shapes.OVAL, { x: pos[k][0] - 0.43, y: pos[k][1] - 0.43, w: 0.86, h: 0.86, fill: { color: c }, line: { color: WHITE, width: 2 } });
    s.addText(nm, T({ x: pos[k][0] - 0.43, y: pos[k][1] - 0.43, w: 0.86, h: 0.86, fontSize: 13, bold: true, color: WHITE, align: "center", valign: "middle" }));
  });
  s.addText([{ text: "● Health care   ", options: { color: TEAL } }, { text: "● Tech   ", options: { color: BLUE } }, { text: "● Industrials", options: { color: PURPLE } }],
    T({ x: 0.9, y: 6.4, w: 5.2, h: 0.35, fontSize: 14 }));
  s.addText("Only the loop and its closing link are drawn; earlier links across are left out.", T({ x: 0.6, y: 6.78, w: 6.3, h: 0.3, fontSize: 12, color: MUTED }));
  s.addText(`${RG.date}: a real 6-stock ring across 3 sectors`, T({ x: 7.0, y: 1.7, w: 5.7, h: 0.8, fontSize: 20, bold: true }));
  s.addText(`Birth link ${RG.birth[0]}–${RG.birth[1]} (correlation ${RG.birth[2].toFixed(2)}): the last link of the loop. The ring appears.`,
    T({ x: 7.0, y: 2.7, w: 5.7, h: 0.9, fontSize: 17, color: ORANGE, bold: true }));
  s.addText(`Closing link ${RG.closing[0]}–${RG.closing[1]} (${RG.closing[2].toFixed(2)}): a link across. The ring fills in.`,
    T({ x: 7.0, y: 3.8, w: 5.7, h: 0.9, fontSize: 17, color: DARK, bold: true }));
  s.addText("How it closes matters: the closing link names one pair across the loop, two stocks joined only around the ring so far.",
    T({ x: 7.0, y: 4.85, w: 5.7, h: 0.95, fontSize: 17, color: INK }));
  s.addText("Tested: do the stocks at the ends of a closing link behave differently?", T({ x: 7.0, y: 5.95, w: 5.7, h: 0.8, fontSize: 18, bold: true, color: TEAL }));
  s.addNotes(`A real ring from ${RG.date}. Six stocks from three sectors: Moderna, Analog Devices, TE Connectivity, Illinois Tool Works, Johnson & Johnson and Pfizer. ` +
    "The numbers are correlations of their market-removed returns over the past year. Links appear from the most correlated pair down. " +
    `The weakest link of the loop, ${RG.birth[0]} to ${RG.birth[1]}, arrives last and closes the loop: the ring is born. ` +
    `Later, as weaker pairs link, pairs across the loop connect and fill parts of the hole with triangles; the drawing leaves those links out. The last one, ${RG.closing[0]} to ${RG.closing[1]}, completes the filling: the ring dies. ` +
    "In this example both ends of the closing link are on the drawn loop. That happens only 16% of the time; usually the pair that fills the hole sits near the loop, not on it. " +
    "How a ring closes is the important part. The closing link picks out one specific pair: two stocks that so far were connected only the long way round the loop, through the other four. That turns the ring into something concrete we can test. " +
    "If rings carry information for trading, those two stocks should behave differently from ordinary pairs. " +
    "We asked two questions of rings like this. Do the stocks on a ring behave differently in the late-day trade? And do the stocks at the ends of a closing link? On the 200 stocks, both looked yes.");
}

// 40. Did rings predict returns
{
  const s = content("Rings", "H1: RINGS", "Did rings predict returns? Not on new stocks");
  s.addChart(pres.charts.BAR, [
    { name: "The 200 (where it was found)", labels: ["Extra volume effect on ring stocks", "Closing-link stocks reverse more"], values: [3.92, 2.95] },
    { name: "303 new stocks (the check)", labels: ["Extra volume effect on ring stocks", "Closing-link stocks reverse more"], values: [-3.24, 1.12] },
  ], Object.assign({ x: 0.5, y: 1.5, w: 7.4, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: [TEAL, GREY],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "+0.00;-0.00", dataLabelFontSize: 14, dataLabelColor: INK, dataLabelFontFace: "+mn-lt",
    valAxisMinVal: -4, valAxisMaxVal: 5, valAxisMajorUnit: 1, catAxisLabelFontSize: 14 }, LEG, AX, valTitle("Extra reversal, bps per $1 held")));
  s.addText("Both were found on the 200, then tested once on 303 other S&P 500 stocks over the same dates, with the test fixed before looking.", T({ x: 8.3, y: 1.7, w: 4.4, h: 1.3, fontSize: 16 }));
  s.addText("Extra effect on ring stocks: the opposite sign (−3.24, −5.98 to −0.49).", T({ x: 8.3, y: 3.15, w: 4.4, h: 0.8, fontSize: 16, color: SOFT }));
  s.addText("Closing link: +1.12, inconclusive.", T({ x: 8.3, y: 4.0, w: 4.4, h: 0.45, fontSize: 16, color: SOFT }));
  s.addText("The rings repeat on all 503 stocks. Their return effects don't.", T({ x: 8.3, y: 4.85, w: 4.4, h: 1.0, fontSize: 19, bold: true, color: TEAL }));
  s.addText(`The late-volume effect itself held on the 303 (${sg(D.volume["303"].gap.mean_bps)}); only the extra effect on ring stocks failed.`, T({ x: 8.3, y: 5.95, w: 4.4, h: 0.8, fontSize: 15, color: SOFT }));
  s.addNotes("Two ring findings looked real on the 200 stocks. First: the late-volume effect was 3.92 basis points stronger for stocks on a long-lived ring. Second: stocks at the two ends of a closing link reversed 2.95 more at night. " +
    "The closing-link effect cleared its correction for multiple tests; the ring-volume effect fell just short once we corrected for the six tests run alongside it. And we had looked at many ideas on those same stocks, so some will look real by chance. " +
    "So we downloaded the other 303 S&P 500 stocks, different stocks over the same dates, fixed the tests in writing first, and ran each exactly once. The volume effect on ring stocks came out with the opposite sign. The closing-link effect shrank to 1.12 and is not certain. " +
    "The shape itself, groups and rings, looks the same on the new stocks. The return effects did not hold, so we treat them as chance findings. That is a useful negative result, and it is why the trading book uses only H0.\n\n" +
    "Studies 51–56; windows end November 9, 2026.");
}

// =====================================================================================================
// I. CLOSE
pres.addSection({ title: "Close" });
// 41. Known vs new
{
  const s = content("Close", "WHERE THIS SITS", "What was known, and what this work adds");
  const col = (x, title, color, items) => {
    s.addText(title, T({ x, y: 1.6, w: 5.9, h: 0.45, fontSize: 20, bold: true, color }));
    items.forEach(([h, b], i) => {
      tile(s, x, 2.2 + i * 1.45, 5.9, 1.3);
      s.addText(h, T({ x: x + 0.2, y: 2.3 + i * 1.45, w: 5.5, h: 0.4, fontSize: 17, bold: true }));
      s.addText(b, T({ x: x + 0.2, y: 2.72 + i * 1.45, w: 5.5, h: 0.7, fontSize: 14, color: SOFT }));
    });
  };
  col(0.6, "Known", MUTED, [["Late-day moves reverse overnight", "Baltussen, Da & Soebhag, \"End-of-Day Reversal\" (2024–25)"],
    ["Reversal is cleaner against industry peers", "Da, Liu & Schaumburg (Management Science, 2014)"],
    ["Hedging with PCA factors", "Avellaneda & Lee (Quantitative Finance, 2010)"]]);
  col(6.8, "Adds", TEAL, [["Persistence-chosen H0 groups as the hedge", "Far better than sectors or one cut; best blended with PCA"],
    ["A crowded last hour means a bigger reversal", "Found on the 200, held on 303 new stocks"],
    ["H1 rings on stocks: a real shape, no return edge", "Return effects did not hold on new stocks. 200 stocks is a bit sparse for rings"]]);
  s.addNotes("Where this sits. The late-day reversal itself is known: Baltussen, Da and Soebhag document it across US stocks and attribute it to price pressure at the close. That reversals are cleaner against industry peers, and hedging with principal components, are known too. " +
    "What this work adds: using topology, persistence-selected H0 groups, as the hedge for that reversal. I did not find a published test of that. A crowded-last-hour effect that held on new stocks. And a careful negative result on H1 rings. " +
    "The pieces are not new; the combination seems to be.");
}

// 42. Next
{
  const s = content("Close", "NEXT", "Next: January, after overnight trading began");
  const items = [["Freeze the rules now", "Write down the exact book before any January data is seen."],
    ["Did overnight trading change the reversal?", "NYSE Arca opened a 9 pm–4 am session on December 6; far more trading may now happen overnight."],
    ["Forward test on new data", "Run the frozen book on January's data, with the auction-only version next to it."],
    ["Fairer comparisons", "Per-stock peers side by side with TDA; a stock list chosen without hindsight."]];
  items.forEach(([h, b], i) => {
    const x = 0.6 + (i % 2) * 6.2, y = 1.7 + Math.floor(i / 2) * 2.35;
    tile(s, x, y, 5.9, 2.05);
    numberDot(s, x + 0.25, y + 0.28, i + 1);
    s.addText(h, T({ x: x + 0.85, y: y + 0.25, w: 4.85, h: 0.5, fontSize: 19, bold: true, valign: "middle" }));
    s.addText(b, T({ x: x + 0.85, y: y + 0.85, w: 4.85, h: 1.0, fontSize: 16, color: SOFT }));
  });
  s.addNotes("This is a natural stopping point. On December 6, NYSE Arca, an exchange, opened a 9 pm to 4 am overnight session. Some overnight trading already existed on an alternative venue, Blue Ocean, but an exchange session may draw much more, so the window this strategy lives in may change. Everything in this talk uses entries up to December 3. " +
    "Next, in January: first, freeze the rules now, before seeing any new data, so the next test is clean. " +
    "Second, see whether the overnight reversal survives overnight trading. Third, run the frozen book forward on new data, including the version that trades only in the auctions. " +
    "Fourth, two fairer comparisons: per-stock peers next to TDA, and a stock list chosen without hindsight, since today's 200 large stocks were picked knowing they are large today. " +
    "(Also did some work on BTC perpetual-futures liquidity on Kalshi, but that was less tradeable than this.)");
}

// 43. Takeaways
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Close" });
  s.addText("Takeaways", T({ x: 0.9, y: 0.8, w: 11, h: 0.8, fontSize: 36, bold: true, color: WHITE }));
  const pts = [
    ["Late moves partly come back overnight.", `Night arm: Sharpe ${F.sharpe.toFixed(2)}, ${pc(F.pct_per_year_10x)} a year at 10× before costs, every year positive, February 2017 to December 3, 2026.`],
    ["Topology finds good peers to hedge against.", `Persistence-chosen groups beat sectors (${sg(HD["TDA groups minus sectors"].diff, 1)}) and one cut of the tree (${sg(HD["persistence selection minus one cut of the same tree"].diff, 1)}). Simpler ways of finding peers came close. With PCA they lift night + day to ${D.night_day.sharpe.toFixed(2)}.`],
    ["Costs and the new overnight market are the open questions.", `After estimated costs, overnight trading alone did better (about ${D.costs_nd["night worked"]["effective spread"].net_sharpe.toFixed(1)}–${D.costs_nd["night fast"]["effective spread"].net_sharpe.toFixed(1)}) than both windows. Whether the blend beats PCA after costs is open. Rings did not predict returns.`],
  ];
  pts.forEach(([h, b], i) => {
    const y = 2.0 + i * 1.6;
    numberDot(s, 0.9, y + 0.05, i + 1, "2C8A82");
    s.addText(h, T({ x: 1.6, y, w: 10.8, h: 0.5, fontSize: 24, bold: true, color: WHITE }));
    s.addText(b, T({ x: 1.6, y: y + 0.55, w: 10.8, h: 0.8, fontSize: 18, color: "CFE3E1" }));
  });
  s.addText("Questions?", T({ x: 0.9, y: 6.6, w: 6, h: 0.5, fontSize: 20, color: "9FC1BE" }));
  s.addNotes("Three things to remember. A small part of each late move comes back overnight, and a carefully hedged book harvests it: every year positive before costs. " +
    "Topology's job is the hedge: turning stocks into a shape and reading its clumps by persistence finds peers far better than sectors, and together with PCA it gives the best book. " +
    "What is open: trading costs cut the result a lot, and after costs the day arm no longer pays for itself, so the night arm alone is the book to test. Whether the blend beats PCA alone after costs is still open. NYSE Arca's overnight session began December 6, and the ring ideas did not survive new stocks. Thank you, happy to take questions.");
}

// =====================================================================================================
// BACKUP
pres.addSection({ title: "Backup" });
// B1. What did not work
{
  const s = content("Backup", "BACKUP", "What did not work");
  const items = [["Ring totals as features (studies 7–8)", "Total ring lifetime tracks the market's average correlation, but did not time trades."],
    ["1D barcodes of a price path (13–14)", "Their total length is exactly distance travelled minus range: nothing new."],
    ["Machine learning beyond the late-day effect (9)", "Forecasts added nothing for these large, liquid stocks."],
    ["Shape-based trade timing (27)", "Topological signals did not say when the reversal works."],
    ["Rings in the hedge or the timing (38, 43, 45–46)", "Rings did not improve the hedge, a hedge-error forecast or failed-night timing."]];
  items.forEach(([h, b], i) => {
    const y = 1.6 + i * 1.02;
    tile(s, 0.6, y, 12.1, 0.88);
    s.addText(h, T({ x: 0.85, y, w: 5.0, h: 0.88, fontSize: 17, bold: true, valign: "middle" }));
    s.addText(b, T({ x: 5.95, y, w: 6.6, h: 0.88, fontSize: 15, color: SOFT, valign: "middle" }));
  });
  s.addNotes("For questions. These ideas were tested and dropped; details in equity/RESULTS.md under the study numbers shown.");
}

// B2. Earnings calendars
{
  const s = content("Backup", "BACKUP", "Knowing earnings dates in advance");
  const E = D.earnings;
  const rows = [["SEC filing times (known only afterwards; the headline)", "SEC filing times (known afterwards)"], ["Last year's night, ±1 trading day", "last year's night +/- 1 trading days"],
    ["Last year's night, ±5 trading days", "last year's night +/- 5 trading days"], ["None: reporters kept", "none: reporters kept"]];
  s.addTable([[hdr("Earnings calendar", { align: "left" }), hdr("Reporters caught"), hdr("Fast"), hdr("Worked"), hdr("Worked, after spread")]]
    .concat(rows.map(([lab, k]) => [{ text: lab }, cc(pc(E[k].reporters_caught_pct)), cc(E[k].fast.toFixed(2)), cc(E[k].worked.toFixed(2)), cc(E[k].worked_after_effective_spread.toFixed(2))])),
    Object.assign({ x: 0.6, y: 1.6, w: 12.1, colW: [5.3, 1.8, 1.4, 1.4, 2.2], rowH: 0.55, fontSize: 16 }, TABLE));
  s.addText("Last year's dates miss reports that moved (89% of the misses, a median of 6 days). Skipping those too, as a calendar would: 4.61 worked.",
    T({ x: 0.6, y: 4.6, w: 12.1, h: 0.8, fontSize: 17 }));
  s.addText("Known in advance, last year's dates give 4.15 worked. About 4.6 would need a calendar that also knew the moved dates: hypothetical.", T({ x: 0.6, y: 5.5, w: 12.1, h: 0.9, fontSize: 20, bold: true, color: TEAL }));
  s.addNotes("The headline leaves out tonight's earnings reporters using SEC filing times, which are only known afterwards. A trader would use an earnings calendar. " +
    "Last year's dates alone give 4.15 worked; most misses are reports that moved by a few days. Skipping those too gives 4.61, but that assumes we knew the new dates in advance, so it is a hypothetical upper figure. Study 61, section 6.");
}

// B3. The 303 check
{
  const s = content("Backup", "BACKUP", "The other 303 S&P 500 stocks: a research check");
  const Rs = D.rest;
  s.addTable([
    [hdr("Claim", { align: "left" }), hdr("The 200 (the book)"), hdr("The 303 (check)"), hdr("Held?")],
    [{ text: "The reversal, night book" }, cc(`${F.bps_per_day.toFixed(2)} bps a day (Sharpe ${F.sharpe.toFixed(2)})`), cc(`${Rs.fast_bps.toFixed(2)} bps a day (Sharpe ${Rs.fast.toFixed(2)})`), cc("Yes", { bold: true, color: TEAL })],
    [{ text: "Crowded last hour, bigger reversal" }, cc(sg(D.volume["200"].gap.mean_bps)), cc(sg(D.volume["303"].gap.mean_bps)), cc("Yes", { bold: true, color: TEAL })],
    [{ text: "TDA + PCA vs PCA alone, night" }, cc(sg(HD["the book (TDA + PCA) minus PCA 15"].diff)), cc(`${sg(Rs.book_minus_pca.diff)}, inconclusive`), cc("Smaller", { color: MUTED })],
    [{ text: "Volume effect on yearly-ring stocks" }, cc("+3.92"), cc("−3.24"), cc("No", { color: ORANGE, bold: true })],
    [{ text: "Closing-link stocks reverse more" }, cc("+2.95"), cc("+1.12, inconclusive"), cc("No", { color: ORANGE, bold: true })],
  ], Object.assign({ x: 0.6, y: 1.6, w: 12.1, colW: [4.2, 3.2, 3.2, 1.5], rowH: 0.6, fontSize: 16 }, TABLE));
  s.addText("The 303 are a research sample, kept separate. A realistic trading book will likely be closer to 200 stocks or less due to operational issues.", T({ x: 0.6, y: 5.5, w: 12.1, h: 0.9, fontSize: 18, bold: true, color: TEAL }));
  s.addNotes("The other 303 stocks of the S&P 500 were downloaded later and used only to check claims, with each test fixed before looking. They are different stocks over the same dates, not a later period. The reversal and the crowded-last-hour effect held; TDA's gain over PCA was smaller; both ring effects failed. " +
    "Reversal row: entries to December 3 (study 61). Ring rows: studies 53–56, windows to November 9.");
}

// B4. Data and assumptions
{
  const s = content("Backup", "BACKUP", "Data and assumptions");
  const items = [["Stocks", "200 large US stocks plus SPY; the other 303 S&P 500 stocks only as a check"],
    ["Prices", "Daily prices from January 2016; prices and average prices near the close; official opening-auction prices"],
    ["Window", "Entries February 2, 2017 to December 3, 2026; the last exit is the December 4 open"],
    ["History", "252 trading days for β, σ, PCA and the TDA groups, rebuilt every day"],
    ["Earnings", "SEC filing times, known only afterwards; with last year's dates the worked Sharpe is 4.15"],
    ["Money", "$10M of capital at 10×; before fees unless marked"],
    ["Intervals", "95%, from re-running history in 60-day stretches: 1,000 re-runs for a Sharpe, 2,000 for a gap"]];
  items.forEach(([h, b], i) => {
    const y = 1.6 + i * 0.76;
    s.addText(h, T({ x: 0.6, y, w: 2.0, h: 0.65, fontSize: 18, bold: true, color: TEAL, valign: "middle" }));
    s.addText(b, T({ x: 2.7, y, w: 10.0, h: 0.65, fontSize: 17, valign: "middle" }));
  });
  s.addNotes("Fees are left out on purpose: a professional trading firm pays far lower fees than a retail investor. The rough cost slide uses measured spreads plus the SEC fee. " +
    "The 200 stocks are today's large stocks, a mild hindsight that the January test should remove.");
}

// B5. Per-stock peers
{
  const s = content("Backup", "BACKUP", "Per-stock peers: tighter tracking, the same hedge");
  const ps = H["per-stock peers"], ppca = H["per-stock peers + PCA"];
  s.addText("Each stock's peers are its 10 nearest stocks, weighted by a fit. Each stock is bet against how far its 3:50 move is from its own peers' moves, hedged with those peers.",
    T({ x: 0.6, y: 1.6, w: 12.1, h: 0.9, fontSize: 18 }));
  hbars(s, [
    { label: "TDA groups (half alone)", value: H["TDA groups"].sharpe, color: TEAL, text: `${H["TDA groups"].sharpe.toFixed(2)} (${pc(H["TDA groups"].pct)})` },
    { label: "Per-stock peers (half alone)", value: ps.sharpe, color: GREY, text: `${ps.sharpe.toFixed(2)} (${pc(ps.pct)})` },
    { label: "The book: TDA + PCA", value: H["TDA + PCA (the book)"].sharpe, color: DARK, text: `${H["TDA + PCA (the book)"].sharpe.toFixed(2)} (${pc(H["TDA + PCA (the book)"].pct)})`, bold: true },
    { label: "Per-stock peers + PCA", value: ppca.sharpe, color: GREY, text: `${ppca.sharpe.toFixed(2)} (${pc(ppca.pct)})` },
  ], { x: 0.6, y: 2.75, labelW: 3.8, barW: 5.0, rowH: 0.7, max: 5, valW: 1.8, fontSize: 17 });
  s.addText(`Alone, per-stock peers win: ${iv(HD["per-stock peers minus TDA groups, halves alone"])}. In the book, inconclusive: ${iv(HD["per-stock peers + PCA minus the book"])}.`,
    T({ x: 0.6, y: 5.75, w: 12.1, h: 0.8, fontSize: 18, bold: true, color: TEAL }));
  s.addNotes("The independent review suggested fitting each stock its own peers. They track a stock about 20% more closely than TDA's groups, and alone they make a better hedge. " +
    "But blended with PCA, as the book is, they are level with TDA: the gap is inconclusive. Study 60; numbers from study 61.");
}

pres.writeFile({ fileName: __dirname + "/TDA_master.pptx" }).then((f) => {
  require("child_process").execSync(`zip -dq "${f}" "*/" || true`);
  console.log("wrote", f);
});
