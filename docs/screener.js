// Stock screener. Loaded only on #screener (scLoad() in the dashboard template; bump ?v= there when this file changes).
// Data: /scan.json, written by bot/scan.py on every data run ({cols, rows}). Filtering runs in the browser.
// Rule: a stock without a value for a metric never matches a filter on it, and shows a dash.
window.SCN = (() => {
  // ---------- metrics: key -> [label, column heading, group, format, explanation, quick picks [label, min, max]]
  const G = ["Price & size", "Today", "Pre-market & after hours", "Performance", "Trend", "Momentum signals", "Volatility & range", "Float & short interest",
    "Valuation", "Growth & estimates", "Profitability", "Financial strength", "Dividends", "Smart money", "Risk", "Scores"];
  const M = {
    p: ["Price", "Price", 0, "$", "Latest trade.", [["$1–10", 1, 10], ["$10–50", 10, 50], ["Over $20", 20, null]]],
    sp: ["In the S&P 500", "S&P 500", 0, ["No", "Yes"], "Member of the S&P 500 index.", [["Yes", 1, 1]]],
    cap: ["Market value", "Mkt cap", 0, "$b", "Share price × shares outstanding.", [["Small: $300M–2B", 3e8, 2e9], ["Mid: $2–10B", 2e9, 1e10], ["Large: $10B+", 1e10, null], ["Mega: $200B+", 2e11, null]]],
    adv: ["Dollars traded per day (20-day avg)", "Avg $ vol", 0, "$b", "How much money changes hands on a normal day. Low numbers mean it can be hard to get in and out.", [["$5M+", 5e6, null], ["$20M+", 2e7, null], ["$100M+", 1e8, null]]],
    av: ["Shares traded per day (20-day avg)", "Avg vol", 0, "#", "Average daily share volume over the last 20 days.", [["500K+", 5e5, null], ["2M+", 2e6, null]]],
    d1: ["Change today", "Today", 1, "%+", "Versus the previous close.", [["Up 2%+", 2, null], ["Up 5%+", 5, null], ["Down 5%+", null, -5]]],
    gap: ["Gap at the open", "Gap", 1, "%+", "Opening price versus the previous close. Day traders often start at 4%.", [["Up 4%+", 4, null], ["Up 10%+", 10, null], ["Down 4%+", null, -4]]],
    chgo: ["Change since the open", "From open", 1, "%+", "Whether the move held, grew or faded after the open.", [["Up 2%+", 2, null], ["Faded 2%+", null, -2]]],
    rv: ["Relative volume", "Rel vol", 1, "x", "Today's volume versus normal for this time of day (20-day average, adjusted for how volume usually builds). 1 is normal.", [["1.5× or more", 1.5, null], ["3× or more", 3, null], ["5× or more", 5, null]]],
    v: ["Volume today", "Volume", 1, "#", "Shares traded so far.", [["1M+", 1e6, null], ["10M+", 1e7, null]]],
    dv: ["Dollars traded today", "$ volume", 1, "$b", "Volume × price.", [["$10M+", 1e7, null], ["$100M+", 1e8, null]]],
    ft: ["Float traded today", "Float traded", 1, "%", "Today's volume as a share of all freely tradable shares. Above 100%, every share has changed hands on average.", [["5%+", 5, null], ["25%+", 25, null]]],
    pos: ["Position in today's range", "Day range", 1, "bar", "0 = at the day's low, 100 = at the day's high.", [["Near the high", 80, null], ["Near the low", null, 20]]],
    rat: ["Range used (% of ATR)", "ATR used", 1, "%0", "Today's high-to-low range versus the average true range. Over 100%, the stock has already moved more than it normally does.", [["Under 70%", null, 70], ["Over 150%", 150, null]]],
    vw: ["Distance from VWAP", "vs VWAP", 1, "%+", "VWAP is the average price paid today, weighted by volume. Calculated for the 200 busiest stocks.", [["Above", 0, null], ["Below", null, 0]]],
    orb: ["Opening-range break", "Open range", 1, ["Inside", "Above", "Below"], "Price versus the high and low of the first 15 minutes. Calculated for the 200 busiest stocks.", [["Above", 1, 1], ["Below", -1, -1]]],
    pm: ["Pre-market change", "Pre-mkt", 2, "%+", "4:00–9:30 AM ET. Empty at other times.", [["Up 3%+", 3, null], ["Down 3%+", null, -3]]],
    ah: ["After-hours change", "After hrs", 2, "%+", "Since the 4:00 PM ET close. Empty during the day.", [["Up 3%+", 3, null], ["Down 3%+", null, -3]]],
    w1: ["1 week", "1W", 3, "%+", "5 trading days.", [["Up 5%+", 5, null], ["Down 5%+", null, -5]]],
    m1: ["1 month", "1M", 3, "%+", "21 trading days.", [["Up 10%+", 10, null], ["Down 10%+", null, -10]]],
    m3: ["3 months", "3M", 3, "%+", "63 trading days.", [["Up 20%+", 20, null], ["Down 20%+", null, -20]]],
    m6: ["6 months", "6M", 3, "%+", "126 trading days.", [["Up 30%+", 30, null]]],
    ytd: ["Year to date", "YTD", 3, "%+", "Since the last close of the previous year.", [["Up", 0, null], ["Down 20%+", null, -20]]],
    y1: ["1 year", "1Y", 3, "%+", "252 trading days, dividends included.", [["Up 50%+", 50, null]]],
    rs: ["Relative strength rank", "RS rank", 3, "n", "1–99. How the last 12 months compare with every other stock here, with the latest quarter counted double. 90 beats 90% of them.", [["80+", 80, null], ["90+", 90, null]]],
    mom: ["12-month momentum, skipping the last month", "Mom 12–1", 3, "%+", "The version used in academic and fund research, because the latest month tends to reverse.", [["Over 30%", 30, null]]],
    t9: ["vs 9-day EMA", "vs EMA9", 4, "%+", "Distance from the 9-day exponential average.", [["Above", 0, null]]],
    t21: ["vs 21-day EMA", "vs EMA21", 4, "%+", "Distance from the 21-day exponential average.", [["Above", 0, null]]],
    t20: ["vs 20-day average", "vs 20D", 4, "%+", "Distance from the 20-day average.", [["Above", 0, null], ["Within 2%", -2, 2]]],
    t50: ["vs 50-day average", "vs 50D", 4, "%+", "Distance from the 50-day average.", [["Above", 0, null], ["Within 3%", -3, 3]]],
    t150: ["vs 150-day average", "vs 150D", 4, "%+", "Distance from the 150-day average.", [["Above", 0, null]]],
    t200: ["vs 200-day average", "vs 200D", 4, "%+", "Distance from the 200-day average, the usual line between a long uptrend and a downtrend.", [["Above", 0, null], ["Below", null, 0]]],
    x50: ["50-day vs 200-day average", "50 vs 200", 4, "%+", "Positive means the 50-day average is above the 200-day one.", [["50 above 200", 0, null]]],
    sl200: ["200-day average, change in a month", "200D slope", 4, "%+", "Positive means the long-term average is rising.", [["Rising", 0, null]]],
    adx: ["Trend strength (ADX 14)", "ADX", 4, "n", "Strength of a trend in either direction. Above 25 is usually called trending; below 20, no clear trend.", [["25+", 25, null], ["Under 20", null, 20]]],
    tt: ["Trend template (out of 8)", "Template", 4, "n/8", "Rules popularized by trader Mark Minervini: price above rising 50/150/200-day averages in the right order, 30%+ above the 52-week low, within 25% of the high, RS rank 70+.", [["All 8", 8, 8], ["7 or more", 7, null]]],
    hi: ["From 52-week high", "From high", 4, "%+", "0 means a new high today.", [["Within 5%", -5, null], ["Down 30%+", null, -30]]],
    lo: ["Above 52-week low", "From low", 4, "%+", "0 means a new low today.", [["Within 5%", null, 5], ["30%+ above", 30, null]]],
    b20: ["vs the prior 20-day high", "vs 20D high", 4, "%+", "Above 0 means the price broke above its highest point of the previous 20 days.", [["Breakout", 0, null], ["Within 2%", -2, 0]]],
    b20l: ["vs the prior 20-day low", "vs 20D low", 4, "%+", "Below 0 means the price broke below its lowest point of the previous 20 days.", [["Breakdown", null, 0]]],
    rsi: ["RSI (14)", "RSI", 5, "rsi", "0–100. Under 30 is commonly called oversold, over 70 overbought. On its own it did not predict returns in our tests.", [["Under 30", null, 30], ["40–60", 40, 60], ["Over 70", 70, null]]],
    rsi2: ["RSI (2)", "RSI 2", 5, "rsi", "A very short version used for quick dips.", [["Under 10", null, 10], ["Over 90", 90, null]]],
    sk: ["Stochastic (14)", "Stoch", 5, "rsi", "Where the price sits in its 14-day range.", [["Under 20", null, 20], ["Over 80", 80, null]]],
    mh: ["MACD histogram (% of price)", "MACD", 5, "%+", "Positive means short-term momentum is above its own average.", [["Positive", 0, null], ["Negative", null, 0]]],
    mx: ["MACD crossed today", "MACD cross", 5, ["–", "Up", "Down"], "The MACD line crossed its signal line in this session.", [["Crossed up", 1, 1], ["Crossed down", -1, -1]]],
    bb: ["Bollinger position", "%B", 5, "n", "0 = lower band, 100 = upper band (20 days, 2 standard deviations).", [["Below the band", null, 0], ["Above the band", 100, null]]],
    b30: ["vs 30-day average", "vs 30D", 5, "%+", "The oversold measure used in our own backtest.", [["Down 10%+", null, -10]]],
    st: ["Days up or down in a row", "Streak", 5, "n+", "3 = three up days in a row, −3 = three down days.", [["3+ up", 3, null], ["3+ down", null, -3]]],
    ud: ["Up-day vs down-day volume", "U/D vol", 5, "x", "Volume on up days ÷ volume on down days, last 50 days. Above 1 means more buying than selling pressure.", [["1.2+", 1.2, null]]],
    atr: ["Average true range ($)", "ATR", 6, "$", "How many dollars the stock normally moves in a day (14 days). Used for stops and position size.", [["$1+", 1, null], ["$5+", 5, null]]],
    atrp: ["Average true range (%)", "ATR %", 6, "%", "The normal daily move as a share of the price.", [["3%+", 3, null], ["5%+", 5, null], ["Under 2%", null, 2]]],
    adr: ["Average daily range (%)", "ADR %", 6, "%", "Average high-to-low range of the last 20 days.", [["4%+", 4, null], ["7%+", 7, null]]],
    rng: ["Today's range (%)", "Range", 6, "%", "Today's high versus today's low.", [["5%+", 5, null]]],
    bw: ["Bollinger band width (%)", "BB width", 6, "%", "Small numbers mean price has gone quiet (a squeeze).", [["Under 6%", null, 6]]],
    tt10: ["10-day range (%)", "10D range", 6, "%", "Highest high to lowest low of the last 10 days. Tight ranges often come before bigger moves, in either direction.", [["Under 6%", null, 6], ["Under 10%", null, 10]]],
    vc: ["Volatility contraction", "Vol ratio", 6, "x", "Volatility of the last 10 days ÷ the last 60. Under 1 means calming down.", [["Under 0.7", null, 0.7]]],
    nr7: ["Narrowest range in 7 days", "NR7", 6, ["–", "Yes"], "Today's range is the smallest of the last 7 sessions.", [["Yes", 1, 1]]],
    isd: ["Inside day", "Inside", 6, ["–", "Yes"], "Today's high and low are both inside yesterday's range.", [["Yes", 1, 1]]],
    vol: ["Volatility (30-day, yearly rate)", "Vol 30D", 6, "%0", "Standard deviation of daily returns, scaled to a year.", [["Under 25%", null, 25], ["Over 60%", 60, null]]],
    fl: ["Float", "Float", 7, "#", "Shares that can actually be traded. Fewer shares means bigger moves on heavy volume.", [["Under 20M", null, 2e7], ["Under 50M", null, 5e7], ["Under 100M", null, 1e8]]],
    sf: ["Short interest (% of float)", "Short %", 7, "%", "Shares sold short and not yet bought back. Reported twice a month.", [["10%+", 10, null], ["20%+", 20, null]]],
    dtc: ["Days to cover", "Days cover", 7, "n1", "How many days of normal volume short sellers would need to buy back.", [["5+", 5, null], ["10+", 10, null]]],
    ssc: ["Short interest, change in a month", "Short chg", 7, "%+", "Versus the previous month.", [["Up 20%+", 20, null], ["Down 20%+", null, -20]]],
    pe: ["P/E (last 12 months)", "P/E", 8, "n1", "Price ÷ earnings per share. Empty when the company lost money.", [["Under 15", null, 15], ["Under 25", null, 25]]],
    fpe: ["Forward P/E", "Fwd P/E", 8, "n1", "Price ÷ analysts' earnings estimate for next year.", [["Under 15", null, 15], ["Under 25", null, 25]]],
    peg: ["PEG ratio", "PEG", 8, "n2", "P/E ÷ expected growth. Around 1 is often called fair.", [["Under 1", null, 1], ["Under 1.5", null, 1.5]]],
    ee: ["EV / EBITDA", "EV/EBITDA", 8, "n1", "Value of the whole business (debt included, cash removed) ÷ operating cash earnings. Not shown for financials.", [["Under 8", null, 8], ["Under 12", null, 12]]],
    es: ["EV / sales", "EV/Sales", 8, "n1", "Value of the whole business ÷ revenue.", [["Under 2", null, 2], ["Under 5", null, 5]]],
    ps: ["Price / sales", "P/S", 8, "n1", "Market value ÷ revenue.", [["Under 2", null, 2], ["Under 5", null, 5]]],
    pb: ["Price / book", "P/B", 8, "n1", "Market value ÷ shareholders' equity.", [["Under 1", null, 1], ["Under 3", null, 3]]],
    fy: ["Free cash flow yield", "FCF yield", 8, "%", "Free cash flow ÷ market value. Not shown for financials.", [["5%+", 5, null], ["8%+", 8, null]]],
    ey: ["Earnings yield", "Earn yield", 8, "%", "Earnings ÷ price, the P/E upside down.", [["6%+", 6, null]]],
    up: ["Analyst target vs price", "Target", 8, "%+", "Average target of at least 3 analysts. Targets are often too optimistic.", [["20%+ above", 20, null]]],
    rec: ["Analyst rating", "Rating", 8, "n1", "1 = strong buy, 5 = sell. At least 3 analysts.", [["2 or better", null, 2], ["3 or worse", 3, null]]],
    rg: ["Revenue growth", "Rev growth", 9, "%+", "Latest quarter versus the same quarter a year earlier.", [["10%+", 10, null], ["25%+", 25, null]]],
    eg: ["Earnings growth", "EPS growth", 9, "%+", "Latest quarter versus the same quarter a year earlier.", [["15%+", 15, null], ["25%+", 25, null]]],
    fg: ["Expected earnings growth", "Exp growth", 9, "%+", "Analysts' estimate for next year versus this year.", [["10%+", 10, null], ["20%+", 20, null]]],
    er: ["Estimate change in 30 days", "Est. change", 9, "%+", "How much analysts moved this year's earnings estimate in the last month.", [["Raised 2%+", 2, null], ["Cut 2%+", null, -2]]],
    su: ["Last earnings surprise", "Surprise", 9, "%+", "Reported earnings per share versus the estimate.", [["Beat by 5%+", 5, null], ["Missed", null, 0]]],
    r3: ["Revenue growth, 3 years", "Rev 3Y", 9, "%+", "Average per year, from annual reports. From SEC filings, for companies that file them.", [["10%+", 10, null]]],
    ed: ["Days until earnings", "Earnings in", 9, "d", "Next report date; many are estimates until the company confirms.", [["Within 7 days", 0, 7], ["More than 14 days away", 14, null]]],
    gm: ["Gross margin", "Gross mgn", 10, "%", "What is left of each sales dollar after direct costs.", [["40%+", 40, null], ["60%+", 60, null]]],
    om: ["Operating margin", "Op margin", 10, "%", "Profit from the business itself ÷ revenue, latest quarter.", [["10%+", 10, null], ["20%+", 20, null]]],
    nm: ["Net margin", "Net mgn", 10, "%", "Net income ÷ revenue.", [["Profitable", 0, null], ["15%+", 15, null]]],
    em: ["EBITDA margin", "EBITDA mgn", 10, "%", "Operating cash earnings ÷ revenue.", [["20%+", 20, null]]],
    roe: ["Return on equity", "ROE", 10, "%", "Net income ÷ shareholders' equity.", [["15%+", 15, null], ["25%+", 25, null]]],
    roa: ["Return on assets", "ROA", 10, "%", "Return earned on everything the company owns.", [["5%+", 5, null], ["10%+", 10, null]]],
    ri: ["Return on invested capital", "ROIC", 10, "%", "After-tax operating profit ÷ equity plus debt minus cash. Not shown for financials, real estate or utilities.", [["10%+", 10, null], ["20%+", 20, null]]],
    ga: ["Gross profit / assets", "GP/Assets", 10, "%", "A quality measure from academic research (Novy-Marx). From SEC filings, for companies that file them.", [["33%+", 33, null]]],
    de: ["Debt / equity", "Debt/Eq", 11, "x", "Total debt ÷ shareholders' equity.", [["Under 0.5", null, 0.5], ["Under 1", null, 1]]],
    nd: ["Net debt / EBITDA", "ND/EBITDA", 11, "x", "Years of operating cash earnings needed to pay off debt. Negative means more cash than debt.", [["Net cash", null, 0], ["Under 2", null, 2]]],
    cr: ["Current ratio", "Current", 11, "x", "Short-term assets ÷ short-term bills.", [["1.5+", 1.5, null]]],
    qr: ["Quick ratio", "Quick", 11, "x", "Like the current ratio, without inventory.", [["1+", 1, null]]],
    fs: ["Piotroski F-score", "F-score", 11, "n/9", "9 yes/no checks on profit, debt and efficiency from annual reports. 8–9 is strong, 0–2 weak. From SEC filings, for companies that file them.", [["8 or 9", 8, null], ["3 or less", null, 3]]],
    az: ["Altman Z-score", "Altman Z", 11, "n1", "Bankruptcy-risk formula. Above 3 is considered safe, under 1.8 at risk. Not shown for financials, real estate or utilities.", [["Safe: 3+", 3, null], ["At risk: under 1.8", null, 1.8]]],
    ac: ["Accruals (% of assets)", "Accruals", 11, "%+", "Profit not backed by cash. Lower is better quality. From SEC filings, for companies that file them.", [["Negative", null, 0]]],
    shc: ["Share count, change in a year", "Shares chg", 11, "%+", "Negative means the company is buying back stock. From SEC filings, for companies that file them.", [["Shrinking 1%+", null, -1], ["Growing 3%+", 3, null]]],
    dy: ["Dividend yield", "Div yield", 12, "%", "Yearly dividend ÷ price. Very high yields often mean a cut is expected.", [["2%+", 2, null], ["3–8%", 3, 8]]],
    ib: ["Insider buying, 30 days", "Insider $", 13, "$b", "Open-market purchases by executives, directors and large owners (SEC Form 4).", [["Any", 1, null], ["$100K+", 1e5, null], ["$1M+", 1e6, null]]],
    inb: ["Insiders who bought", "Insiders", 13, "n", "How many different insiders bought in the last 30 days.", [["2 or more", 2, null]]],
    cg: ["Members of Congress who bought", "Congress", 13, "n", "Members of Congress who disclosed a purchase in the last 45 days.", [["Any", 1, null], ["2 or more", 2, null]]],
    mg: ["Big managers adding minus cutting", "Mgrs net", 13, "n+", "Of the large 13F filers we track: how many added shares last quarter, minus how many cut. S&P 500 only.", [["More adding", 1, null], ["20+ net", 20, null]]],
    nh: ["Held by institutions", "Inst. own", 13, "%0", "Share of the company held by funds and other institutions.", [["Under 30%", null, 30], ["Over 80%", 80, null]]],
    ih: ["Held by insiders", "Insider own", 13, "%", "Share of the company held by executives, directors and large owners.", [["10%+", 10, null]]],
    beta: ["Beta (1 year)", "Beta", 14, "n2", "How much the stock moves when the S&P 500 moves 1%.", [["Under 0.8", null, 0.8], ["Over 1.5", 1.5, null]]],
    vol1: ["Volatility (1 year)", "Vol 1Y", 14, "%0", "Standard deviation of daily returns over a year.", [["Under 25%", null, 25]]],
    iv: ["Stock-specific volatility", "Idio vol", 14, "%0", "The part of volatility the overall market doesn't explain.", [["Under 25%", null, 25]]],
    cor: ["Correlation with the S&P 500", "Corr", 14, "n2", "1 = moves exactly with the market, 0 = unrelated.", [["Under 0.3", null, 0.3]]],
    dd: ["Worst drop in a year", "Max drop", 14, "%+", "Largest fall from a high to a later low, closing prices.", [["Less than 20%", -20, null]]],
    fa: ["All-round score", "Score", 15, "n", "1–99. Average of the five scores below, ranked against companies worth $300M+. A ranking, not a forecast.", [["Top 10%", 90, null], ["Top 25%", 75, null]]],
    fv: ["Value score", "Value", 15, "n", "Earnings yield, cash flow yield, EV/EBITDA, price/sales. 99 = cheapest.", [["80+", 80, null]]],
    fq: ["Quality score", "Quality", 15, "n", "Return on equity and assets, operating margin, low debt.", [["80+", 80, null]]],
    fgr: ["Growth score", "Growth", 15, "n", "Revenue, earnings and expected earnings growth.", [["80+", 80, null]]],
    fm: ["Momentum score", "Momentum", 15, "n", "12-month (skipping the last month) and 6-month returns.", [["80+", 80, null]]],
    flv: ["Stability score", "Stability", 15, "n", "Low volatility and low beta.", [["80+", 80, null]]],
  };
  // ---------- ready-made screens. Thresholds are the commonly published ones, not a promise that they work.
  const P = {
    "Day trading": [
      ["Gap up on volume", "Opened 4%+ higher with at least twice the normal volume", { gap: [4], rv: [2], p: [2], dv: [5e6] }, "rv"],
      ["Gap down on volume", "Opened 4%+ lower on heavy volume", { gap: [null, -4], rv: [2], p: [2], dv: [5e6] }, "rv"],
      ["Low-float runners", "Under 20M tradable shares, up 5%+, 3× volume", { fl: [null, 2e7], d1: [5], rv: [3], p: [1] }, "d1"],
      ["Highest relative volume", "3× normal volume and $10M+ traded", { rv: [3], dv: [1e7] }, "rv"],
      ["Opening-range breakout", "Above the first 15 minutes' high and above VWAP", { orb: [1, 1], vw: [0], rv: [1.5] }, "rv"],
      ["Opening-range breakdown", "Below the first 15 minutes' low and below VWAP", { orb: [-1, -1], vw: [null, 0], rv: [1.5] }, "rv"],
      ["Gap down, now recovering", "Opened 2%+ lower, up 2%+ since", { gap: [null, -2], chgo: [2], dv: [5e6] }, "chgo"],
      ["Short squeeze watch", "15%+ of the float sold short, up 3%+ on volume", { sf: [15], d1: [3], rv: [1.5] }, "sf"],
      ["Big daily movers", "Normally move 5%+ a day and trade $20M+", { adr: [5], adv: [2e7], p: [5] }, "adr"],
      ["Pre-market gainers", "Up 3%+ before the open (4:00–9:30 AM ET)", { pm: [3], adv: [2e6] }, "pm"],
      ["After-hours gainers", "Up 3%+ since the close", { ah: [3], adv: [2e6] }, "ah"],
      ["After-hours losers", "Down 3%+ since the close", { ah: [null, -3], adv: [2e6] }, "ah", 1],
    ],
    "Swing trading": [
      ["Trend template", "Passes all 8 uptrend rules", { tt: [8, 8], adv: [5e6] }, "rs"],
      ["20-day breakout", "New 20-day high on 1.5× volume, above the 50-day average", { b20: [0], rv: [1.5], t50: [0], adv: [5e6] }, "rv"],
      ["Pullback in an uptrend", "Above a rising 200-day average, RSI cooled to 30–45", { t200: [0], sl200: [0], m6: [10], rsi: [30, 45], adv: [5e6] }, "m6"],
      ["2-day dip in an uptrend", "RSI(2) under 10 while above the 200-day average", { rsi2: [null, 10], t200: [0], adv: [1e7] }, "rsi2", 1],
      ["Tight range near the high", "10-day range under 7%, within 10% of the 52-week high", { tt10: [null, 7], vc: [null, 0.8], hi: [-10], rs: [70], adv: [5e6] }, "rs"],
      ["Market leaders", "Stronger than 90% of stocks, worth $1B+", { rs: [90], cap: [1e9], t50: [0], adv: [1e7] }, "rs"],
      ["MACD crossed up", "Crossed above its signal line today, above the 50-day average", { mx: [1, 1], t50: [0], adv: [5e6] }, "rs"],
      ["Volatility squeeze", "Bollinger bands under 6% wide", { bw: [null, 6], adv: [2e7], atrp: [1] }, "bw", 1],
      ["Narrowest day in 7", "Quiet day in an uptrend", { nr7: [1, 1], t50: [0], rs: [70], adv: [1e7] }, "rs"],
      // the rule from research/backtest_oversold.py + backtest_portfolio.py: keep it identical to the tested one (S&P 500, 21-day change <= -15%, no RSI)
      ["Oversold (tested)", "S&P 500, down 15%+ in 30 days. 2016–2026: next 30 days averaged +2.7% vs +1.5%, but trailed holding since mid-2021", { sp: [1, 1], m1: [null, -15] }, "m1", 1],
      ["Oversold, all stocks", "Same 15%+ drop, $1B+ companies. Not tested outside the S&P 500", { m1: [null, -15], cap: [1e9], adv: [5e6] }, "m1", 1],
      ["Earnings this week", "Report due within 7 days", { ed: [0, 7], cap: [1e9] }, "ed", 1],
      ["Strong downtrend", "ADX 25+, below the 50 and 200-day averages", { adx: [25], t50: [null, 0], t200: [null, 0], adv: [1e7] }, "adx"],
    ],
    "Funds & long-term": [
      ["Top all-round score", "Top 10% on value, quality, growth, momentum and stability together", { fa: [90] }, "fa"],
      ["Quality at a fair price", "ROE 15%+, EV/EBITDA under 15, 4%+ cash flow yield", { roe: [15], ee: [null, 15], fy: [4], nd: [null, 3], cap: [1e9] }, "fq"],
      ["Deep value", "EV/EBITDA under 8 and 8%+ free cash flow yield", { ee: [null, 8], fy: [8], cap: [3e8] }, "ee", 1],
      ["Quality growth", "Revenue up 15%+, 15%+ operating margin and ROE", { rg: [15], om: [15], roe: [15], cap: [1e9] }, "rg"],
      ["Compounders", "ROIC 15%+, sales up 8%+ a year for 3 years, share count not rising", { ri: [15], r3: [8], shc: [null, 0] }, "ri"],
      ["Growth at a reasonable price", "PEG under 1.5, 10%+ expected growth", { peg: [null, 1.5], fg: [10], cap: [1e9] }, "peg", 1],
      ["Estimates rising", "Analysts raised this year's estimate 3%+ in a month", { er: [3], cap: [1e9] }, "er"],
      ["Strong balance sheet", "F-score 8+ and Altman Z above 3", { fs: [8], az: [3] }, "fs"],
      ["12-month momentum", "Up 40%+ excluding the last month, worth $2B+", { mom: [40], cap: [2e9], t200: [0] }, "mom"],
      ["Low volatility", "Beta under 0.7 and yearly volatility under 22%", { beta: [null, 0.7], vol1: [null, 22], cap: [2e9] }, "vol1", 1],
      ["Dividend income", "Yields 3–8% with manageable debt", { dy: [3, 8], nd: [null, 3.5], nm: [5], cap: [2e9] }, "dy"],
      ["Distress risk", "Altman Z under 1.8", { az: [null, 1.8] }, "az", 1],
    ],
    "Smart money": [
      ["Insider buying", "Insiders bought $100K+ in 30 days", { ib: [1e5] }, "ib"],
      ["Several insiders buying", "2 or more different insiders bought", { inb: [2] }, "inb"],
      ["Insiders buying the drop", "Insider purchases in stocks 20%+ off their high", { ib: [5e4], hi: [null, -20] }, "ib"],
      ["Congress members buying", "Disclosed purchases in the last 45 days", { cg: [1] }, "cg"],
      ["Big managers adding", "15+ more large managers added than cut last quarter", { mg: [15] }, "mg"],
      ["Heavily shorted", "20%+ of the float short, 5+ days to cover", { sf: [20], dtc: [5] }, "sf"],
      ["Shorts building", "Short interest up 25%+ in a month, 8%+ of float", { ssc: [25], sf: [8] }, "ssc"],
      ["Shares shrinking", "Buybacks cut the share count 3%+ in a year", { shc: [null, -3] }, "shc", 1],
    ],
  };
  const VIEWS = { Overview: "d1 rv cap k sec rs hi pe fa", "Day trade": "d1 gap chgo rv v dv fl ft pos vw orb atr atrp rat sf pm ah", Swing: "d1 k w1 m1 m3 rs tt t20 t50 t200 rsi adx hi b20 atrp ud ed",
    Signals: "d1 rsi rsi2 sk mh mx bb bw b30 st vc tt10 nr7 isd adx", Valuation: "cap pe fpe peg ee es ps pb fy ey dy up rec", Growth: "cap rg eg fg er su r3 ed", Profitability: "cap gm om nm em roe roa ri ga",
    "Balance sheet": "cap de nd cr qr fs az ac shc dy", Ownership: "cap ib inb cg mg nh ih fl sf dtc ssc", "Risk & scores": "cap beta vol1 iv cor dd fa fv fq fgr fm flv" };
  const KEY = "cc-scan-v1", SKEY = "cc-screens-v1", COLKEY = "cc-scan-cols-v1";
  const OLD = { rev_g: "rg", fcf_y: "fy", fcf_m: null };   // names used by links and saved screens before December 12, 2026
  const ls = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch (e) { return d; } }, save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
  const NUL = '<span class="sc-n">–</span>';
  let root, J = null, ROWS = [], BY = {}, hits = [], S = blank(), open = new Set(), sel = -1, timer = null, mounted = false, loading = null, err = "", shown = 60, lastScroll = 0;
  function blank() { return { f: {}, sec: [], ind: "", uni: "all", mode: "Day trading", pre: "", view: "Overview", sort: ["cap", -1], lay: "table" }; }
  const q$ = s => root.querySelector(s), qa = s => [...root.querySelectorAll(s)];

  // ---------- formatting
  const big = (v, c = "") => { const a = Math.abs(v), s = v < 0 ? "−" : ""; const t = a >= 1e12 ? [1e12, "T"] : a >= 1e9 ? [1e9, "B"] : a >= 1e6 ? [1e6, "M"] : a >= 1e3 ? [1e3, "K"] : [1, ""]; const n = a / t[0]; return s + c + n.toFixed(t[1] && n < 100 ? (n < 10 ? 2 : 1) : 0) + t[1]; };
  const sign = (v, d, u) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(d)}${u}`;
  const dec = v => Math.abs(v) >= 100 ? 0 : Math.abs(v) >= 10 ? 1 : 2;
  function txt(k, v) {
    const t = M[k][3];
    if (v == null) return "–";
    if (Array.isArray(t)) return t[v < 0 ? 2 : v] ?? "–";
    switch (t) {
      case "$": return v >= 1 || v <= 0 ? money(v) : "$" + v.toFixed(4);
      case "$b": return big(v, "$"); case "#": return big(v);
      case "%+": return sign(v, dec(v), "%"); case "%": return v.toFixed(dec(v)).replace("-", "−") + "%"; case "%0": return Math.round(v) + "%";
      case "x": return v.toFixed(dec(v)).replace("-", "−") + "×"; case "n1": return v.toFixed(1).replace("-", "−"); case "n2": return v.toFixed(2).replace("-", "−");
      case "n+": return sign(v, 0, ""); case "d": return v === 0 ? "Today" : v + "d"; case "n/8": return v + "/8"; case "n/9": return v + "/9";
      default: return String(Math.round(v)).replace("-", "−");
    }
  }
  const heat = v => v == null ? "" : `<span class="sc-sc" style="--h:${v}">${v}</span>`;
  const spark = (k, up, w = 92, h = 26) => { if (!k) return ""; const n = k.length; let d = ""; for (let i = 0; i < n; i++) d += `${i ? "L" : "M"}${(i / (n - 1) * w).toFixed(1)} ${(h - 2 - (k.charCodeAt(i) - 48) / 74 * (h - 4)).toFixed(1)}`;
    return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" aria-hidden="true"><path d="${d}" fill="none" stroke="var(--${up ? "up" : "down"})" stroke-width="1.4" vector-effect="non-scaling-stroke"/></svg>`; };
  function cell(r, k) {
    if (k === "k") return spark(r.k, r.k && r.k.charCodeAt(r.k.length - 1) >= r.k.charCodeAt(0));
    if (k === "sec") return `<span class="sc-sec" title="${esc(r.ind || "")}">${esc(r.sec || "–")}</span>`;
    const v = r[k], t = M[k][3];
    if (k === "p") return `<span data-lp="${esc(r.s)}" data-f="money">${txt(k, LQ.data[r.s]?.price ?? v)}</span>`;
    if (k === "d1") { const x = LQ.data[r.s]?.pct ?? v; return x == null ? NUL : `<span data-lc="${esc(r.s)}" data-f="plain"><span class="${x >= 0 ? "up" : "down"}">${txt(k, x)}</span></span>`; }
    if (v == null) return NUL;
    if (M[k][2] === 15 || k === "rs") return heat(v);
    if (t === "%+" || t === "n+") return `<span class="${v > 0 ? "up" : v < 0 ? "down" : ""}">${txt(k, v)}</span>`;
    if (t === "rsi") return `<span class="${v < 30 ? "down" : v > 70 ? "up" : ""}">${Math.round(v)}</span>`;
    if (t === "bar") return `<span class="sc-bar" title="${Math.round(v)}% of the day's range"><i style="left:${Math.max(0, Math.min(100, v))}%"></i></span>`;
    if (Array.isArray(t)) return `<span class="${v > 0 && t.length === 3 ? "up" : v < 0 ? "down" : v ? "" : "sc-n"}">${txt(k, v)}</span>`;
    if (k === "rv") return `<span class="${v >= 2 ? "sc-hot" : ""}">${txt(k, v)}</span>`;
    if (k === "ed") return `<span title="${r.ede ? "Estimated date" : "Confirmed date"}">${r.ede ? "~" : ""}${txt(k, v)}</span>`;
    return txt(k, v);
  }
  // "2.5M", "$10B", "-4%" -> number
  const parse = s => { const m = String(s).replace(/[$,%×x\s+]/g, "").replace("−", "-").match(/^(-?\d*\.?\d+)([kmbt])?$/i); return m ? +m[1] * ({ k: 1e3, m: 1e6, b: 1e9, t: 1e12 }[(m[2] || "").toLowerCase()] || 1) : null; };
  const edit = (k, v) => v == null ? "" : /^\$b|^#/.test(M[k][3]) ? big(v).replace(/\.0+(?=[KMBT])/, "").replace("−", "-") : String(v);
  function chip(k, [a, b]) {
    const t = M[k][3], n = M[k][0];
    if (Array.isArray(t)) return `${n}: ${txt(k, a)}`;
    return a != null && b != null ? (a === b ? `${n}: ${txt(k, a)}` : `${n}: ${txt(k, a)} to ${txt(k, b)}`) : a != null ? `${n} ≥ ${txt(k, a)}` : `${n} ≤ ${txt(k, b)}`;
  }

  // ---------- share links: f=gap~>~4,rv~>~2&sec=Energy|Materials
  function pack() {
    const f = []; for (const [k, [a, b]] of Object.entries(S.f)) { if (a != null) f.push(`${k}~>~${a}`); if (b != null) f.push(`${k}~<~${b}`); }
    const o = { v: 2, f: f.join(","), sec: S.sec.join("|"), ind: S.ind, uni: S.uni === "sp" ? "sp" : "", s: S.sort.join("~") };
    return new URLSearchParams(Object.entries(o).filter(([, x]) => x !== "")).toString();
  }
  function unpack(q) {
    const u = new URLSearchParams(q), v2 = u.get("v") === "2", f = {};
    for (const x of (u.get("f") || "").split(",").slice(0, 40)) { let [k, op, v] = x.split("~"); k = k in OLD ? OLD[k] : k; if (!M[k] || v === "" || !isFinite(+v)) continue; v = +v * (!v2 && k === "cap" ? 1e9 : 1); (f[k] ||= [null, null])[op === ">" ? 0 : 1] = v; }
    if (u.get("ins") === "1") f.ib = [1, null]; if (u.get("con") === "1") f.cg = [1, null];
    const s = (u.get("s") || "").split("~");
    Object.assign(S, { f, sec: (u.get("sec") || "").split("|").filter(Boolean), ind: u.get("ind") || "", uni: u.get("uni") === "sp" || !v2 ? "sp" : "all", pre: "", sort: M[s[0]] ? [s[0], s[1] === "1" ? 1 : -1] : ["cap", -1] });
  }

  // ---------- filtering
  const pass = (r, f) => { for (const k in f) { const v = r[k], [a, b] = f[k]; if (v == null || (a != null && v < a) || (b != null && v > b)) return false; } return true; };
  const inUni = r => (S.uni !== "sp" || r.sp) && (!S.sec.length || S.sec.includes(r.sec)) && (!S.ind || r.ind === S.ind);
  const norm = f => Object.fromEntries(Object.entries(f).map(([k, v]) => [k, [v[0] ?? null, v[1] ?? null]]));
  function run() {
    hits = ROWS.filter(r => inUni(r) && pass(r, S.f));
    const [k, d] = S.sort, str = k === "s" || k === "sec";
    const val = r => k === "d1" ? LQ.data[r.s]?.pct ?? r.d1 : r[k];
    hits.sort((x, y) => { const a = val(x), b = val(y); return a == null ? (b == null ? 0 : 1) : b == null ? -1 : (str ? (a < b ? -1 : a > b ? 1 : 0) : a - b) * d || (y.cap || 0) - (x.cap || 0); });
    sel = -1; shown = 60;
  }
  function changed(keep) { if (!keep) S.pre = ""; save(KEY, S); run(); draw(); }
  const cols = () => { const base = S.view === "Custom" ? ls(COLKEY, VIEWS.Overview.split(" ")).filter(k => M[k] || k === "k" || k === "sec") : VIEWS[S.view].split(" "); return [...base, ...Object.keys(S.f).filter(k => !base.includes(k) && k !== "p" && k !== "sp")]; };

  // ---------- plain-English screens: "profitable small caps with insider buying" -> filters. Rules only (no AI): instant, free, predictable.
  const SECT = { "information technology": /\b(tech|technology|software|semiconductors?|chips?)\b/, "health care": /\b(health ?care|healthcare|biotech|pharma|medical)\b/, financials: /\b(financials?|banks?|insurers?|insurance)\b/,
    industrials: /\bindustrials?\b|\bdefen[cs]e\b|\baerospace\b/, "consumer discretionary": /\b(consumer discretionary|retail(ers)?|discretionary)\b/, "consumer staples": /\b(consumer staples|staples)\b/, energy: /\b(energy|oil|gas)\b/,
    materials: /\b(materials|mining|miners|chemicals?)\b/, "real estate": /\b(real estate|reits?)\b/, "communication services": /\b(communication services|media|telecom)\b/, utilities: /\butilit(y|ies)\b/ };
  const WORDS = [   // [pattern, filters, sort key]; the first matching size/sector word wins, later patterns add to the screen
    [/\bpenny stocks?\b/, { p: [null, 5] }], [/\bmicro[- ]?caps?\b/, { cap: [5e7, 3e8] }], [/\bsmall[- ]?caps?\b/, { cap: [3e8, 2e9] }], [/\bmid[- ]?caps?\b/, { cap: [2e9, 1e10] }],
    [/\bmega[- ]?caps?\b/, { cap: [2e11, null] }], [/\b(large|big)[- ]?caps?\b/, { cap: [1e10, null] }],
    [/\b(unprofitable|losing money|money[- ]losing)\b/, { nm: [null, 0] }], [/\bprofitable\b/, { nm: [0.01, null] }],
    [/\b(several|multiple|many|2\+?) insiders?\b/, { inb: [2, null] }, "inb"], [/\binsiders? (buy\w*|bought|purchas\w*)|\binsider (buys|purchases)\b/, { ib: [1, null] }, "ib"],
    [/\b(congress|politicians?|senators?|lawmakers?)\b/, { cg: [1, null] }, "cg"], [/\b(funds|institutions|hedge funds|managers) (are )?(buying|adding)\b/, { mg: [1, null] }, "mg"],
    [/\b(high|big|large) (dividend|yield)s?\b|\bhigh[- ]yield/, { dy: [4, null] }, "dy"], [/\bdividends?\b|\bpays? a dividend\b|\bincome stocks?\b/, { dy: [0.01, null] }, "dy"],
    [/\b(cheap|undervalued|value stocks?|low p\/?e)\b/, { pe: [0.01, 15] }, "pe"], [/\bdeep value\b/, { ee: [null, 8], fy: [8, null] }, "fy"],
    [/\b(fast[- ]growing|high[- ]growth|hyper[- ]?growth)\b/, { rg: [25, null] }, "rg"], [/\b(growing|growth stocks?)\b/, { rg: [10, null] }, "rg"],
    [/\boversold\b/, { rsi: [null, 30] }, "rsi"], [/\boverbought\b/, { rsi: [70, null] }, "rsi"],
    [/\b(near|at|close to) (their |its |the )?(52[- ]week |yearly |all[- ]time )?highs?\b|\bnew highs?\b/, { hi: [-5, null] }, "hi"], [/\b(near|at|close to) (their |its |the )?(52[- ]week |yearly )?lows?\b|\bnew lows?\b/, { lo: [null, 10] }, "lo"],
    [/\b(beaten[- ]down|crashed|down big|fallen)\b/, { hi: [null, -40] }, "hi"],
    [/\babove (the |their )?200[- ]?(day|d|dma)\b/, { t200: [0, null] }], [/\bbelow (the |their )?200[- ]?(day|d|dma)\b/, { t200: [null, 0] }], [/\babove (the |their )?50[- ]?(day|d|dma)\b/, { t50: [0, null] }], [/\bbelow (the |their )?50[- ]?(day|d|dma)\b/, { t50: [null, 0] }],
    [/\bdown ?trends?\b|\bdowntrending\b/, { t50: [null, 0], t200: [null, 0] }], [/\b(up ?trends?|uptrending|trending up)\b/, { t50: [0, null], t200: [0, null] }],
    [/\b(heavily shorted|high short interest|short squeeze|squeeze)\b/, { sf: [15, null] }, "sf"],
    [/\b(unusual|high|heavy|big) volume\b|\bvolume spike\b/, { rv: [2, null] }, "rv"], [/\bgap(ped|ping)? up\b/, { gap: [3, null] }, "gap"], [/\bgap(ped|ping)? down\b/, { gap: [null, -3] }, "gap"],
    [/\b(top )?gainers\b|\bup big today\b/, { d1: [3, null] }, "d1"], [/\b(top )?losers\b|\bdown big today\b/, { d1: [null, -3] }, "d1"],
    [/\b(low|little|no) debt\b|\bdebt[- ]free\b/, { de: [null, 0.5] }, "de"], [/\bbuy ?backs?\b|\bbuying back\b/, { shc: [null, -1] }, "shc"],
    [/\b(low[- ]volatility|low[- ]vol|defensive|low beta)\b/, { beta: [null, 0.8] }, "beta"], [/\b(high[- ]volatility|volatile|high beta)\b/, { beta: [1.5, null] }, "beta"],
    [/\bearnings (this|within a) week\b|\breport(ing)? (this|within a) week\b/, { ed: [0, 7] }, "ed"], [/\bearnings (next week|soon|coming up)\b/, { ed: [0, 14] }, "ed"],
    [/\bbeat (earnings|estimates)\b|\bearnings beat\b/, { su: [0.01, null] }, "su"], [/\b(estimates|analysts) (rising|raising|going up)\b|\bupgrades?\b/, { er: [1, null] }, "er"],
    [/\b(high[- ]quality|quality)\b/, { roe: [15, null], de: [null, 1] }, "roe"], [/\b(leaders?|momentum|outperform(ing|ers)?)\b/, { rs: [80, null] }, "rs"], [/\b(weak|laggards?|underperform(ing|ers)?)\b/, { rs: [null, 20] }, "rs"],
  ];
  const NAMES = [["fpe", /forward p\/?e/], ["pe", /p\/?e( ratio)?/], ["peg", /peg/], ["rsi", /rsi/], ["dy", /(dividend )?yield(ing|s)?|dividend/], ["roe", /roe|return on equity/], ["sf", /short interest|short %|short float/],
    ["fl", /float/], ["cap", /market cap(italization)?|market value|cap/], ["rg", /revenue growth|sales growth|revenue/], ["eg", /earnings growth|eps growth/], ["beta", /beta/], ["rv", /relative volume|rvol/],
    ["de", /debt\/?equity|debt to equity|debt/], ["nm", /net margin|profit margin/], ["gm", /gross margin/], ["om", /operating margin/], ["ps", /p\/?s|price to sales/], ["pb", /p\/?b|price to book/], ["p", /price|shares?|stocks?/]];
  const NUM = String.raw`\$?(-?\d+(?:\.\d+)?)\s*([kmbt]\b|million|billion|trillion)?\s*%?`, MULT = { k: 1e3, m: 1e6, million: 1e6, b: 1e9, billion: 1e9, t: 1e12, trillion: 1e12 };
  const ON = { over: 0, above: 0, "more than": 0, "greater than": 0, ">": 0, ">=": 0, "at least": 0, under: 1, below: 1, "less than": 1, "<": 1, "<=": 1, "at most": 1 };
  function ask(text) {
    let t = " " + text.toLowerCase().replace(/[’']/g, "").replace(/s&p ?500|s&p|sp ?500|spx/g, " sp500 ") + " ";
    const f = {}, did = [], sorts = [], put = (o, s) => { for (const k in o) f[k] = [...o[k]]; if (s) sorts.push(s); };
    let uni = "all", sec = [];
    if (/\bsp500\b/.test(t)) { uni = "sp"; did.push("S&P 500"); t = t.replace(/\bsp500\b/g, " "); }
    // "pe under 20", "market cap over 10b", "yield above 3%"
    const ops = Object.keys(ON).sort((a, b) => b.length - a.length).map(o => o.replace(/[<>=]/g, m => "\\" + m)).join("|");
    for (const [k, re] of NAMES) t = t.replace(new RegExp(`\\b(${re.source})\\s*(?:is |of )?(${ops})\\s*${NUM}`, "g"), (all, _n, ...g) => {
      const op = ON[g.find(x => x in ON)], i = g.findIndex(x => x in ON), num = +g[i + 1], m = MULT[g[i + 2]] || 1; if (!isFinite(num)) return all;
      const v = num * m * (k === "cap" && !g[i + 2] && num < 5000 ? 1e9 : 1); (f[k] ||= [null, null])[op] = v; sorts.push(k); did.push(M[k][0]); return " "; });
    // "up 20% this month", "down 10% today"
    t = t.replace(/\b(up|down|gained|lost|fell|rose)\s+(?:over |more than )?(\d+(?:\.\d+)?)\s*%?\s*(today|this week|in a week|this month|in a month|in 3 months|this year|ytd|in a year)\b/g, (a, d, n, w) => {
      const k = { today: "d1", "this week": "w1", "in a week": "w1", "this month": "m1", "in a month": "m1", "in 3 months": "m3", "this year": "ytd", ytd: "ytd", "in a year": "y1" }[w], up = /up|gain|rose/.test(d);
      f[k] = up ? [+n, null] : [null, -n]; sorts.push(k); did.push(M[k][0]); return " "; });
    t = t.replace(/\b(under|below|less than)\s+\$(\d+(?:\.\d+)?)\b/g, (a, o, n) => { f.p = [null, +n]; did.push("Price"); return " "; }).replace(/\b(over|above|more than)\s+\$(\d+(?:\.\d+)?)\b(?!\s*[kmbt])/g, (a, o, n) => { f.p = [+n, null]; did.push("Price"); return " "; });
    for (const [s, re] of Object.entries(SECT)) if (re.test(t)) { const real = ROWS.find(r => (r.sec || "").toLowerCase() === s)?.sec || s.replace(/\b\w/g, c => c.toUpperCase()); sec.push(real); did.push(real); t = t.replace(new RegExp(re.source, "g"), " "); }
    for (const [re, o, s] of WORDS) { const m = t.match(re); if (!m) continue; if (!Object.keys(o).some(k => f[k])) { put(o, s); did.push(m[0].trim().replace(/^\w/, c => c.toUpperCase())); } t = t.replace(new RegExp(re.source, "g"), " "); }
    const left = t.replace(/\b(stocks?|companies|company|shares?|names|with|and|that|are|is|which|who|the|a|an|in|of|for|by|on|this|last|past|month|week|year|days?|recent(ly)?|show me|find|me|list|bought|buying|buys|purchases|selling|sold|\d+|all|some|have|has|having|where|plus|or|but|lots|good|best|top|great|nice|us|u\.s\.|american)\b|[^a-z0-9]+/g, " ").trim();
    return { f, uni, sec, did, sorts, left };
  }

  // ---------- drawing
  const ICON = { x: "M6 6l12 12M18 6L6 18", chev: "M9 6l6 6-6 6", table: "M4 6h16M4 12h16M4 18h16", grid: "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z", find: "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4", sl: "M4 7h10M18 7h2M4 17h2M10 17h10M14 4v6M8 14v6" };
  const ico = (n, s = 16) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${ICON[n]}"/></svg>`;
  let askT = null;
  function apply(text, typing) {
    const el = q$("#sc-heard"); if (!text.trim()) { el.textContent = ""; return; }
    const r = ask(text);
    if (!r.did.length) { if (!typing) el.innerHTML = `Didn't recognise that. Try words like <i>small caps</i>, <i>profitable</i>, <i>insider buying</i>, <i>Congress</i>, <i>dividend</i>, <i>tech</i>, <i>P/E under 20</i> or <i>up 10% this month</i>.`; return; }
    const pri = ["cg", "ib", "inb", "mg", "d1", "w1", "m1", "ytd", "y1", "rv", "gap"], sk = r.sorts.find(k => pri.includes(k)) || r.sorts[0] || "cap", up = ["pe", "fpe", "peg", "ps", "pb", "de", "beta", "rsi", "lo", "ed"].includes(sk) || (r.f[sk] && r.f[sk][0] == null && r.f[sk][1] != null && r.f[sk][1] <= 0);
    Object.assign(S, { f: r.f, uni: r.uni, sec: r.sec, ind: "", sort: [sk, up ? 1 : -1] }); changed();
    el.innerHTML = `Screening for: <b>${esc([...new Set(r.did)].join(" · "))}</b>${r.left ? ` <span>Ignored: “${esc(r.left.slice(0, 60))}”</span>` : ""} <span>Change any filter below.</span>`;
  }
  function csv(b) {
    if (!hits.length) return say(b, "Nothing to download");
    const C = ["p", ...cols().filter(k => M[k] && k !== "p")], q = v => /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v;
    const rows = [["Symbol", "Company", "Sector", ...C.map(k => M[k][0])], ...hits.map(r => [r.s, r.n || "", r.sec || "", ...C.map(k => r[k] == null ? "" : String(Array.isArray(M[k][3]) ? txt(k, r[k]) : r[k]))])];
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([rows.map(x => x.map(v => q(String(v))).join(",")).join("\r\n")], { type: "text/csv" }));
    a.download = `screen-${new Date().toISOString().slice(0, 10)}.csv`; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); say(b, hits.length.toLocaleString("en-US") + " rows");
  }
  function frame() {
    root.innerHTML = `<form class="sc-ask" id="sc-ask" role="search"><input id="sc-aq" placeholder="Describe a screen, e.g. profitable small caps with insider buying" autocomplete="off" aria-label="Describe a screen in plain English" enterkeyhint="search"><button class="sc-b" type="submit">Screen</button></form><p class="sc-heard" id="sc-heard" role="status"></p>
    <div class="sc-modes" role="tablist" aria-label="Screen type">${[...Object.keys(P), "My screens"].map(m => `<button role="tab" data-mode="${esc(m)}">${esc(m)}</button>`).join("")}</div>
    <div class="sc-pre" id="sc-pre"></div>
    <div class="sc-body"><aside class="sc-side" id="sc-side" aria-label="Filters">
      <div class="sc-sh"><b>Filters</b><button class="sc-l" data-a="reset">Clear all</button><button class="sc-ib sc-mob" data-a="close" aria-label="Close filters">${ico("x")}</button></div>
      <label class="sc-find">${ico("find", 15)}<input id="sc-q" placeholder="Find a metric, e.g. float" autocomplete="off" aria-label="Find a metric"></label>
      <div id="sc-uni"></div><div id="sc-cats"></div></aside>
    <div class="sc-main"><div class="sc-bar1"><div class="sc-count" id="sc-count" role="status"></div><button class="sc-b sc-mob" data-a="open">${ico("sl")} Filters</button>
        <div class="sc-act"><button class="sc-b" data-a="save"><span>Save<span class="sc-wd"> screen</span></span></button><button class="sc-b" data-a="link">Copy link</button><button class="sc-b" data-a="csv" title="Download the results as a spreadsheet file">CSV</button>
        <div class="sc-seg" role="group" aria-label="Layout"><button data-lay="table" title="Table" aria-label="Table">${ico("table")}</button><button data-lay="grid" title="Charts" aria-label="Charts">${ico("grid")}</button></div></div></div>
      <div class="sc-chips" id="sc-chips"></div>
      <div class="sc-views" id="sc-views"></div><div class="sc-pick" id="sc-pick" hidden></div>
      <div class="sc-out" id="sc-out" tabindex="0" aria-label="Results"></div>
      <p class="note sc-note" id="sc-note"></p></div></div>`;
    root.onclick = click; root.onchange = input; root.oninput = e => { if (e.target.id === "sc-q") cats(); if (e.target.id === "sc-aq") { clearTimeout(askT); askT = setTimeout(() => apply(e.target.value, true), 450); } };
    q$("#sc-ask").onsubmit = e => { e.preventDefault(); clearTimeout(askT); apply(q$("#sc-aq").value); };
    q$("#sc-out").onscroll = () => { if (S.lay === "table") rowsDraw(); };
    q$("#sc-out").onkeydown = key;
  }
  function pres() {
    qa("[data-mode]").forEach(b => { b.classList.toggle("on", b.dataset.mode === S.mode); b.setAttribute("aria-selected", b.dataset.mode === S.mode); });
    const el = q$("#sc-pre");
    if (S.mode === "My screens") {
      const my = ls(SKEY, []).filter(x => x && x.n && typeof x.q === "string");
      el.innerHTML = my.length ? my.map((x, i) => `<div class="sc-p"><button data-my="${i}"><b>${esc(x.n)}</b><span>Saved in this browser</span></button><button class="sc-ib" data-del="${i}" aria-label="Delete ${esc(x.n)}">${ico("x", 13)}</button></div>`).join("")
        : `<div class="sc-empty">Set some filters, then choose “Save screen”. Saved screens appear here, in this browser only.</div>`; return;
    }
    el.innerHTML = P[S.mode].map(([n, d, f], i) => { const c = J ? ROWS.filter(r => pass(r, norm(f))).length : ""; return `<div class="sc-p${S.pre === n ? " on" : ""}"><button data-pre="${i}" aria-pressed="${S.pre === n}"><b>${esc(n)}<em>${c}</em></b><span>${esc(d)}</span></button></div>`; }).join("");
  }
  function uni() {
    const secs = [...new Set(ROWS.map(r => r.sec).filter(s => s && s !== "Miscellaneous"))].sort(), inds = [...new Set(ROWS.filter(r => !S.sec.length || S.sec.includes(r.sec)).map(r => r.ind).filter(Boolean))].sort();
    q$("#sc-uni").innerHTML = `<div class="sc-seg sc-full" role="group" aria-label="Stocks to search"><button data-uni="all" class="${S.uni === "all" ? "on" : ""}">All U.S. stocks</button><button data-uni="sp" class="${S.uni === "sp" ? "on" : ""}">S&amp;P 500</button></div>
      <select id="sc-sec" aria-label="Sector"><option value="">${S.sec.length > 1 ? S.sec.length + " sectors" : "All sectors"}</option>${secs.map(s => `<option${S.sec.length === 1 && S.sec[0] === s ? " selected" : ""}>${esc(s)}</option>`).join("")}</select>
      <select id="sc-ind" aria-label="Industry"><option value="">All industries</option>${inds.map(s => `<option${S.ind === s ? " selected" : ""}>${esc(s)}</option>`).join("")}</select>`;
  }
  function hist(k) {
    const v = ROWS.filter(inUni).map(r => r[k]).filter(x => x != null); if (v.length < 8) return `<p class="sc-d">No data for this right now.</p>`;
    v.sort((a, b) => a - b); const log = /^\$b|^#/.test(M[k][3]) || k === "p", tr = x => log ? Math.log10(Math.max(x, 1e-4)) : x;
    const lo = tr(v[Math.floor(v.length * .02)]), hi = tr(v[Math.floor(v.length * .98)]), N = 30, c = Array(N).fill(0), [a, b] = S.f[k] || [null, null];
    for (const x of v) c[Math.max(0, Math.min(N - 1, Math.floor((tr(x) - lo) / ((hi - lo) || 1) * N)))]++;
    const mx = Math.max(...c), back = i => { const x = lo + (i + .5) / N * (hi - lo); return log ? 10 ** x : x; };
    return `<svg class="sc-h" viewBox="0 0 240 44" preserveAspectRatio="none" aria-hidden="true">${c.map((n, i) => { const x = back(i), on = (a == null || x >= a) && (b == null || x <= b), h = Math.max(1, Math.sqrt(n / mx) * 42); return `<rect x="${i * 8}" y="${44 - h}" width="7" height="${h}" class="${on ? "on" : ""}"/>`; }).join("")}</svg>
      <div class="sc-ax"><span>${txt(k, log ? 10 ** lo : lo)}</span><span>middle ${txt(k, v[v.length >> 1])}</span><span>${txt(k, log ? 10 ** hi : hi)}</span></div>`;
  }
  function metric(k) {
    const [n, , , t, d, quick] = M[k], on = S.f[k], o = open.has("m:" + k);
    if (!o) return `<button class="sc-m${on ? " on" : ""}" data-m="${k}" aria-expanded="false">${esc(n)}${on ? `<i></i>` : ""}</button>`;
    const same = q => on && (on[0] ?? null) === (q[1] ?? null) && (on[1] ?? null) === (q[2] ?? null);
    return `<div class="sc-mo"><button class="sc-m on" data-m="${k}" aria-expanded="true">${esc(n)}</button><p class="sc-d">${esc(d)}</p>${Array.isArray(t) ? "" : hist(k)}
      <div class="sc-qk">${quick.map((q, i) => `<button data-k="${k}" data-q="${i}" class="${same(q) ? "on" : ""}">${esc(q[0])}</button>`).join("")}</div>
      ${Array.isArray(t) ? "" : `<div class="sc-mm"><input data-k="${k}" data-e="0" placeholder="Min" inputmode="text" value="${esc(edit(k, on?.[0]))}" aria-label="${esc(n)} minimum"><span>to</span><input data-k="${k}" data-e="1" placeholder="Max" inputmode="text" value="${esc(edit(k, on?.[1]))}" aria-label="${esc(n)} maximum"></div>`}
      ${on ? `<button class="sc-l" data-rm="${k}">Remove filter</button>` : ""}</div>`;
  }
  function cats() {
    const q = (q$("#sc-q").value || "").trim().toLowerCase(), all = Object.keys(M);
    q$("#sc-cats").innerHTML = G.map((g, i) => { const ks = all.filter(k => M[k][2] === i && (!q || (M[k][0] + " " + M[k][1] + " " + g + " " + M[k][4]).toLowerCase().includes(q))); if (!ks.length) return "";
      const n = ks.filter(k => S.f[k]).length, o = q || open.has("g:" + i);
      return `<section class="sc-c"><button class="sc-ch" data-g="${i}" aria-expanded="${!!o}">${ico("chev", 14)}<span>${esc(g)}</span>${n ? `<em>${n}</em>` : `<small>${ks.length}</small>`}</button>${o ? `<div class="sc-ms">${ks.map(metric).join("")}</div>` : ""}</section>`; }).join("") || `<div class="sc-empty">No metric called “${esc(q)}”.</div>`;
  }
  function chips() {
    const f = Object.entries(S.f);
    q$("#sc-chips").innerHTML = (S.uni === "sp" ? `<button data-uni="all">S&amp;P 500 only ${ico("x", 12)}</button>` : "") + S.sec.map(s => `<button data-xs="${esc(s)}">${esc(s)} ${ico("x", 12)}</button>`).join("") + (S.ind ? `<button data-xi="1">${esc(S.ind)} ${ico("x", 12)}</button>` : "")
      + f.map(([k, v]) => `<span class="sc-chip"><button data-go="${k}" title="Edit">${esc(chip(k, v))}</button><button data-rm="${k}" aria-label="Remove ${esc(M[k][0])}">${ico("x", 12)}</button></span>`).join("");
    q$("#sc-count").innerHTML = J ? `<b>${hits.length.toLocaleString("en-US")}</b> of ${ROWS.length.toLocaleString("en-US")} stocks${S.pre ? ` <span>· ${esc(S.pre)}</span>` : ""}` : "";
    q$("#sc-views").innerHTML = S.lay === "grid" ? "" : [...Object.keys(VIEWS), "Custom"].map(v => `<button data-view="${esc(v)}" class="${S.view === v ? "on" : ""}">${esc(v)}</button>`).join("") + (S.view === "Custom" ? `<button class="sc-l" data-a="pick">Choose columns</button>` : "");
    qa("[data-lay]").forEach(b => { b.classList.toggle("on", b.dataset.lay === S.lay); b.setAttribute("aria-pressed", b.dataset.lay === S.lay); });
    const pk = q$("#sc-pick"); if (S.view !== "Custom" || S.lay === "grid") pk.hidden = true;
    if (!pk.hidden) { const c = new Set(ls(COLKEY, VIEWS.Overview.split(" "))); pk.innerHTML = `<label><input type="checkbox" data-c="k"${c.has("k") ? " checked" : ""}>Price chart</label><label><input type="checkbox" data-c="sec"${c.has("sec") ? " checked" : ""}>Sector</label>` + Object.keys(M).filter(k => k !== "p").map(k => `<label title="${esc(M[k][4])}"><input type="checkbox" data-c="${k}"${c.has(k) ? " checked" : ""}>${esc(M[k][0])}</label>`).join(""); }
  }
  const RH = 42;
  function out() {
    const el = q$("#sc-out"); el.className = "sc-out" + (S.lay === "grid" ? " grid" : "");
    if (!J) { el.innerHTML = err ? `<div class="sc-empty">${esc(err)} <button class="sc-l" data-a="retry">Try again</button></div>` : `<div class="sc-sk">${"<i></i>".repeat(12)}</div>`; return; }
    if (!hits.length) {
      const ks = Object.keys(S.f), no = ks.filter(k => !ROWS.some(r => r[k] != null));
      const best = ks.filter(k => !no.includes(k)).map(k => { const f = { ...S.f }; delete f[k]; return [k, ROWS.filter(r => inUni(r) && pass(r, f)).length]; }).sort((a, b) => b[1] - a[1])[0];
      el.innerHTML = `<div class="sc-empty"><b>No stocks match right now.</b><br>${no.length ? `${esc(M[no[0]][0])} has no data at the moment. ${esc(M[no[0]][4])}` : best && best[1] ? `Removing “${esc(chip(best[0], S.f[best[0]]))}” would show ${best[1]}. <button class="sc-l" data-rm="${best[0]}">Remove it</button>` : "Loosen a few filters."}</div>`; return;
    }
    if (S.lay === "grid") { const k = S.sort[0];
      el.innerHTML = hits.slice(0, shown).map(r => `<a class="sc-g" href="#s/${encodeURIComponent(r.s)}"><div><b>${esc(r.s)}</b>${cell(r, "d1")}</div><span class="sc-gn">${esc(r.n)}</span>${spark(r.k, r.k && r.k.charCodeAt(47) >= r.k.charCodeAt(0), 220, 64)}<div class="sc-gf"><span data-lp="${esc(r.s)}" data-f="money">${txt("p", r.p)}</span>${M[k] && k !== "d1" && k !== "p" ? `<span>${esc(M[k][1])} ${txt(k, r[k])}</span>` : `<span>${txt("cap", r.cap)}</span>`}</div></a>`).join("")
        + (hits.length > shown ? `<button class="sc-b sc-more" data-a="more">Show more (${(hits.length - shown).toLocaleString("en-US")} left)</button>` : ""); return; }
    const C = cols(), th = (k, t, tip, cls = "") => `<th class="${cls}" aria-sort="${S.sort[0] === k ? (S.sort[1] > 0 ? "ascending" : "descending") : "none"}"><button data-s="${k}" title="${esc(tip)}">${esc(t)}<i>${S.sort[0] === k ? (S.sort[1] > 0 ? "▲" : "▼") : ""}</i></button></th>`;
    el.innerHTML = `<table class="sc-t"><thead><tr>${th("s", "Company", "Sort by symbol", "sc-f")}${th("p", "Price", M.p[4], "r")}${C.map(k => k === "k" ? `<th>48 days</th>` : k === "sec" ? th("sec", "Sector", "Sort by sector") : th(k, M[k][1], M[k][0] + ". " + M[k][4], (S.f[k] ? "flt " : "") + "r")).join("")}</tr></thead><tbody></tbody></table>`;
    el.scrollTop = 0; rowsDraw(true);
  }
  let win = "";
  function rowsDraw(force) {
    const el = q$("#sc-out"), tb = el.querySelector("tbody"); if (!tb) return;
    const n = hits.length, a = Math.max(0, Math.floor(el.scrollTop / RH) - 8), b = Math.min(n, a + Math.ceil((el.clientHeight || 700) / RH) + 18), id = a + ":" + b; if (!force && id === win) return; win = id;
    const C = cols(), pad = h => h > 0 ? `<tr class="sc-pad" style="height:${h}px"><td colspan="${C.length + 2}"></td></tr>` : "", W = new Set(WATCH());
    tb.innerHTML = pad(a * RH) + hits.slice(a, b).map((r, i) => `<tr data-i="${a + i}" class="${a + i === sel ? "sel" : ""}"><td class="sc-f"><div><button class="sc-w${W.has(r.s) ? " on" : ""}" data-w="${esc(r.s)}" aria-label="${W.has(r.s) ? "Remove from" : "Add to"} watchlist" title="Watchlist">${W.has(r.s) ? "★" : "☆"}</button><span><a class="sym" href="#s/${encodeURIComponent(r.s)}">${esc(r.s)}</a><small>${esc(r.n)}</small></span></div></td><td class="r">${cell(r, "p")}</td>${C.map(k => `<td class="${k === "k" || k === "sec" ? "" : "r"}">${cell(r, k)}</td>`).join("")}</tr>`).join("") + pad((n - b) * RH);
  }
  const WATCH = () => { try { return SCN.watch.list(); } catch (e) { return []; } };
  function note() {
    if (!J) return; const t = new Date(J.t);
    q$("#sc-note").innerHTML = `${ROWS.length.toLocaleString("en-US")} U.S.-listed companies that trade enough to matter, updated about every 10 minutes (last: ${t.toLocaleString("en-US", { month: "short", day: "numeric", hour: "numeric", minute: "2-digit", timeZone: "America/New_York" })} ET). Prices can be delayed 15 minutes. A dash means the number isn't available or wouldn't be meaningful, and it never matches a filter.
      These screens find candidates to research. They don't predict which stocks will rise: <a href="/signal-scorecard">see the verified signals</a>. Not financial advice.`;
  }
  function draw() { if (!mounted) return; pres(); uni(); cats(); chips(); out(); note(); }

  // ---------- events
  function click(e) {
    const b = e.target.closest("button,[data-i]"); if (!b) return; const d = b.dataset;
    if (d.w) { SCN.watch.toggle(d.w); rowsDraw(true); return; }
    if (d.i != null) { if (!e.target.closest("a")) { sel = +d.i; location.hash = "s/" + encodeURIComponent(hits[sel].s); } return; }
    if (d.mode) { S.mode = d.mode; save(KEY, S); pres(); return; }
    if (d.pre != null) { const s = P[S.mode][+d.pre]; if (S.pre === s[0]) { S.f = {}; return changed(); }
      S.f = norm(s[2]); S.pre = s[0]; S.sort = [s[3], s[4] || -1]; S.uni = "all"; S.sec = []; S.ind = ""; S.view = { "Day trading": "Day trade", "Swing trading": "Swing", "Smart money": "Ownership" }[S.mode] || "Overview"; return changed(true); }
    if (d.my != null) { unpack(ls(SKEY, [])[+d.my].q); return changed(); }
    if (d.del != null) { const m = ls(SKEY, []); m.splice(+d.del, 1); save(SKEY, m); return pres(); }
    if (d.uni) { S.uni = d.uni; return changed(true); }
    if (d.xs) { S.sec = S.sec.filter(x => x !== d.xs); return changed(true); } if (d.xi) { S.ind = ""; return changed(true); }
    if (d.g != null) { const k = "g:" + d.g; open.has(k) ? open.delete(k) : open.add(k); return cats(); }
    if (d.m) { const k = "m:" + d.m; open.has(k) ? open.delete(k) : open.add(k); return cats(); }
    if (d.q != null) { const x = M[d.k][5][+d.q], v = [x[1] ?? null, x[2] ?? null], on = S.f[d.k]; if (on && on[0] === v[0] && on[1] === v[1]) delete S.f[d.k]; else S.f[d.k] = v; return changed(); }
    if (d.rm) { delete S.f[d.rm]; return changed(); }
    if (d.go) { open.add("g:" + M[d.go][2]); open.add("m:" + d.go); q$("#sc-q").value = ""; cats(); q$("#sc-side").classList.add("open"); q$(`[data-m="${d.go}"]`)?.scrollIntoView({ block: "center" }); return; }
    if (d.view) { S.view = d.view; save(KEY, S); if (d.view === "Custom") q$("#sc-pick").hidden = false; chips(); return out(); }
    if (d.lay) { S.lay = d.lay; save(KEY, S); chips(); return out(); }
    if (d.s) { S.sort = S.sort[0] === d.s ? [d.s, -S.sort[1]] : [d.s, d.s === "s" || d.s === "sec" ? 1 : -1]; save(KEY, S); run(); const x = q$("#sc-out").scrollLeft; out(); q$("#sc-out").scrollLeft = x; return; }
    const A = { reset: () => { Object.assign(S, { f: {}, sec: [], ind: "", uni: "all", sort: ["cap", -1] }); changed(); }, open: () => q$("#sc-side").classList.add("open"), close: () => q$("#sc-side").classList.remove("open"),
      pick: () => { q$("#sc-pick").hidden = !q$("#sc-pick").hidden; chips(); }, retry: () => { err = ""; out(); load(); }, more: () => { shown += 60; const t = q$("#sc-out").scrollTop; out(); q$("#sc-out").scrollTop = t; },
      save: () => { if (!Object.keys(S.f).length && !S.sec.length && !S.ind) return say(b, "Add a filter first"); const n = (prompt("Name this screen:", S.pre || "My screen") || "").trim().slice(0, 40); if (!n) return; save(SKEY, [...ls(SKEY, []).filter(x => x.n !== n), { n, q: pack() }].slice(-30)); S.mode = "My screens"; save(KEY, S); pres(); say(b, "Saved"); },
      csv: () => csv(b),
      link: async () => { const u = location.origin + "/stock-screener#screener/" + pack(); try { await navigator.clipboard.writeText(u); say(b, "Link copied"); } catch (x) { prompt("Copy this link:", u); } } };
    A[d.a]?.();
  }
  function say(b, t) { const o = b.dataset.o ||= b.innerHTML; b.textContent = t; setTimeout(() => b.innerHTML = o, 1600); }
  function input(e) {
    const t = e.target, d = t.dataset;
    if (t.id === "sc-sec") { S.sec = t.value ? [t.value] : []; S.ind = ""; return changed(true); }
    if (t.id === "sc-ind") { S.ind = t.value; return changed(true); }
    if (d.c) { const c = ls(COLKEY, VIEWS.Overview.split(" ")).filter(k => k !== d.c); if (t.checked) c.push(d.c); save(COLKEY, c); return out(); }
    if (d.e) { const v = t.value.trim() === "" ? null : parse(t.value); if (t.value.trim() && v == null) { t.classList.add("bad"); t.title = "Use a number, like 5 or 2.5M"; return; } const f = S.f[d.k] ? [...S.f[d.k]] : [null, null]; f[+d.e] = v; if (f[0] == null && f[1] == null) delete S.f[d.k]; else S.f[d.k] = f; changed(); q$(`input[data-k="${d.k}"][data-e="${d.e === "0" ? 1 : 0}"]`)?.focus({ preventScroll: true }); }
  }
  function key(e) {
    if (S.lay !== "table" || !hits.length || e.target.tagName === "BUTTON" || e.target.tagName === "A") return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); sel = Math.max(0, Math.min(hits.length - 1, sel + (e.key === "ArrowDown" ? 1 : -1))); const el = q$("#sc-out"), y = sel * RH; if (y < el.scrollTop) el.scrollTop = y; else if (y + 2 * RH > el.scrollTop + el.clientHeight) el.scrollTop = y + 2 * RH - el.clientHeight; rowsDraw(true); }
    else if (e.key === "Enter" && sel >= 0) location.hash = "s/" + encodeURIComponent(hits[sel].s);
    else if (e.key.toLowerCase() === "w" && sel >= 0 && !e.ctrlKey && !e.metaKey) { SCN.watch.toggle(hits[sel].s); rowsDraw(true); }
  }

  // ---------- data
  function load() {
    return loading ||= fetch("/scan.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : Promise.reject(new Error(r.status))).then(j => {
      if (J && J.t === j.t) return; J = j; ROWS = j.rows.map(a => { const o = {}; j.cols.forEach((c, i) => o[c] = a[i]); return o; }); BY = Object.fromEntries(ROWS.map(r => [r.s, r])); err = "";
      const el = mounted && q$("#sc-out"), y = el ? [el.scrollTop, el.scrollLeft] : [0, 0], editing = mounted && root.contains(document.activeElement) && document.activeElement.tagName === "INPUT"; run(); if (editing) { chips(); out(); note(); } else draw(); if (el) { el.scrollTop = y[0]; el.scrollLeft = y[1]; }
    }).catch(() => { if (!J) { err = "The market data didn't load."; if (mounted) out(); } }).finally(() => loading = null);
  }
  function mount(el, q) {
    if (!mounted || root !== el) { root = el; S = { ...blank(), ...ls(KEY, {}) }; S.f = Object.fromEntries(Object.entries(S.f || {}).filter(([k, v]) => M[k] && Array.isArray(v))); if (!VIEWS[S.view] && S.view !== "Custom") S.view = "Overview"; if (!P[S.mode]) S.mode = S.mode === "My screens" ? S.mode : "Day trading"; css(); frame(); mounted = true; }
    if (q === "oversold") { S.mode = Object.keys(P).find(m => P[m].some(x => x[0] === "Oversold (tested)")); const x = P[S.mode].find(x => x[0] === "Oversold (tested)");
      Object.assign(S, { f: norm(x[2]), pre: x[0], sort: [x[3], x[4] || -1], uni: "all", sec: [], ind: "", view: "Overview" }); save(KEY, S); }
    else if (q) { unpack(q); save(KEY, S); } run(); draw(); load();
    clearInterval(timer); timer = setInterval(() => { if (!document.hidden && root.offsetParent) load(); }, 300e3);
  }
  function css() {
    if (document.getElementById("sc-css")) return; const s = document.createElement("style"); s.id = "sc-css";
    s.textContent = `.wrap:has(#view-screener.on){max-width:1720px}
#sc-root{--rh:${RH}px;font-size:13px} #sc-root button{font:inherit;color:inherit;background:none;border:0;cursor:pointer;padding:0} #sc-root :focus-visible{outline:2px solid var(--accent);outline-offset:1px;border-radius:4px}
.sc-ask{display:flex;gap:8px;margin-bottom:6px} #sc-root .sc-ask input{flex:1;min-width:0;background:var(--panel);border:1px solid var(--line2);border-radius:6px;padding:10px 12px;color:var(--text);font:inherit;font-size:15px} #sc-root .sc-ask input:focus{outline:0;border-color:var(--accent)}
.sc-heard{margin:0 0 14px;min-height:18px;font-size:12.5px;color:var(--muted)} .sc-heard b{color:var(--strong);font-weight:600} .sc-heard span{margin-left:6px}
.sc-modes{display:flex;gap:22px;border-bottom:1px solid var(--line);overflow-x:auto;scrollbar-width:none} #sc-root .sc-modes button{padding:0 0 10px;font-size:15px;font-weight:600;color:var(--muted);border-bottom:2px solid transparent;margin-bottom:-1px;white-space:nowrap} #sc-root .sc-modes button.on{color:var(--strong);border-color:var(--accent)}
.sc-pre{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));border-bottom:1px solid var(--line);margin-bottom:20px;padding:10px 0;gap:2px 12px} .sc-p{display:flex;border-radius:6px} .sc-p:hover{background:var(--hover)} .sc-p.on{background:var(--panel2);box-shadow:inset 2px 0 0 var(--accent)}
#sc-root .sc-p>button:first-child{flex:1;display:flex;flex-direction:column;justify-content:flex-start;align-items:stretch;text-align:left;padding:8px 10px} .sc-p b{display:flex;justify-content:space-between;gap:8px;color:var(--strong);font-weight:600} .sc-p em{font-style:normal;font-weight:500;color:var(--muted);font-variant-numeric:tabular-nums} .sc-p span{display:block;font-size:12px;line-height:1.4;color:var(--muted);margin-top:2px}
.sc-body{display:grid;grid-template-columns:264px minmax(0,1fr);gap:28px;align-items:start} .sc-side{position:sticky;top:72px;max-height:calc(100vh - 88px);overflow-y:auto;scrollbar-width:thin;padding-right:6px}
.sc-sh{display:flex;align-items:center;gap:10px;margin-bottom:10px} .sc-sh b{flex:1;font-size:14px;color:var(--strong)} #sc-root .sc-l{color:var(--accent);font-size:12.5px} #sc-root .sc-l:hover{text-decoration:underline} #sc-root .sc-ib{padding:6px;color:var(--muted);line-height:0} #sc-root .sc-ib:hover{color:var(--text)}
.sc-find{display:flex;align-items:center;gap:8px;border:1px solid var(--line2);border-radius:6px;padding:0 10px;color:var(--muted);margin-bottom:10px} #sc-root .sc-find input{flex:1;min-width:0;background:none;border:0;outline:0;color:var(--text);font:inherit;padding:8px 0} .sc-find:focus-within{border-color:var(--accent)}
#sc-root select{width:100%;margin-top:8px;background:var(--panel);color:var(--text);border:1px solid var(--line2);border-radius:6px;padding:8px;font:inherit} .sc-seg{display:inline-flex;border:1px solid var(--line2);border-radius:6px;overflow:hidden} #sc-root .sc-seg button{padding:7px 10px;color:var(--muted);line-height:1.2} #sc-root .sc-seg button.on{background:var(--panel2);color:var(--strong);font-weight:600} .sc-seg button+button{border-left:1px solid var(--line2)!important} .sc-full{display:flex} .sc-full button{flex:1}
#sc-cats{margin-top:12px;border-top:1px solid var(--line)} .sc-c{border-bottom:1px solid var(--line)} #sc-root .sc-ch{display:flex;width:100%;align-items:center;gap:8px;padding:10px 0;font-weight:600;color:var(--text);text-align:left} .sc-ch svg{color:var(--muted);transition:transform .12s} .sc-ch[aria-expanded=true] svg{transform:rotate(90deg)} .sc-ch span{flex:1} .sc-ch small{color:var(--muted);font-weight:400;font-size:12px} .sc-ch em{font-style:normal;background:var(--accent);color:var(--bg);border-radius:9px;min-width:18px;text-align:center;font-size:11px;line-height:18px;font-weight:700}
.sc-ms{padding:0 0 10px 22px} #sc-root .sc-m{display:flex;align-items:center;justify-content:space-between;width:100%;text-align:left;padding:5px 0;color:var(--soft);line-height:1.35} #sc-root .sc-m:hover,#sc-root .sc-m.on{color:var(--strong)} .sc-m.on{font-weight:600} .sc-m i{width:6px;height:6px;border-radius:50%;background:var(--accent)}
.sc-mo{padding:2px 0 12px} .sc-d{margin:0 0 8px;font-size:12px;line-height:1.45;color:var(--muted)} .sc-h{width:100%;height:44px;display:block} .sc-h rect{fill:var(--line2)} .sc-h rect.on{fill:var(--accent)} .sc-ax{display:flex;justify-content:space-between;font-size:11px;color:var(--muted);margin:3px 0 8px;font-variant-numeric:tabular-nums}
.sc-qk{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px} #sc-root .sc-qk button{border:1px solid var(--line2);border-radius:5px;padding:4px 8px;font-size:12px;color:var(--soft)} #sc-root .sc-qk button:hover{border-color:var(--muted)} #sc-root .sc-qk button.on{border-color:var(--accent);color:var(--accent)}
.sc-mm{display:flex;align-items:center;gap:8px;color:var(--muted);margin-bottom:6px} #sc-root .sc-mm input{width:100%;min-width:0;background:var(--panel);border:1px solid var(--line2);border-radius:5px;padding:6px 8px;color:var(--text);font:inherit} #sc-root .sc-mm input.bad{border-color:var(--down)}
.sc-bar1{display:flex;align-items:center;gap:12px;flex-wrap:wrap} .sc-count{flex:1;color:var(--muted);font-size:14px} .sc-count b{font-size:20px;color:var(--strong);font-variant-numeric:tabular-nums} .sc-act{display:flex;gap:8px;align-items:center} #sc-root .sc-b{display:inline-flex;align-items:center;gap:7px;border:1px solid var(--line2);border-radius:6px;padding:7px 12px;color:var(--text)} #sc-root .sc-b:hover{border-color:var(--muted)}
.sc-chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0} .sc-chips:empty{display:none} .sc-chip,#sc-root .sc-chips>button{display:inline-flex;align-items:center;gap:6px;background:var(--panel2);border-radius:5px;font-size:12.5px;color:var(--text)} #sc-root .sc-chips>button{padding:5px 8px} #sc-root .sc-chip button{padding:5px 0 5px 9px} #sc-root .sc-chip button+button{padding:5px 8px 5px 0;color:var(--muted);line-height:0} #sc-root .sc-chip button:hover{color:var(--strong)}
.sc-views{display:flex;gap:18px;margin-top:14px;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid var(--line)} .sc-views:empty{border:0;margin-top:10px} #sc-root .sc-views button{white-space:nowrap;padding:0 0 8px;color:var(--muted);border-bottom:2px solid transparent;margin-bottom:-1px} #sc-root .sc-views button.on{color:var(--strong);font-weight:600;border-color:var(--strong)} #sc-root .sc-views .sc-l{color:var(--accent);margin-left:auto}
.sc-pick:not([hidden]){display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:4px 14px;max-height:240px;overflow:auto;padding:12px 0;border-bottom:1px solid var(--line)} .sc-pick label{display:flex;gap:7px;align-items:center;color:var(--soft);font-size:12.5px;cursor:pointer}
.sc-out{height:calc(100vh - 190px);min-height:440px;overflow:auto;overscroll-behavior-x:contain;scrollbar-width:thin} .sc-out:focus-visible{outline-offset:-2px!important}
#sc-root .sc-t{border-collapse:separate;border-spacing:0;width:100%;font-variant-numeric:tabular-nums} #sc-root .sc-t th{position:sticky;top:0;z-index:2;background:var(--bg)!important;padding:0;border-bottom:1px solid var(--line2)!important;text-align:left;white-space:nowrap} #sc-root .sc-t th button{padding:9px 10px;width:100%;text-align:left;font-size:12px;font-weight:600;color:var(--muted)} #sc-root .sc-t th.r button{text-align:right} #sc-root .sc-t th button:hover{color:var(--strong)} .sc-t th i{font-style:normal;font-size:8px;margin-left:3px} #sc-root .sc-t th[aria-sort$=ending] button{color:var(--strong)} #sc-root .sc-t th.flt button{color:var(--accent)} #sc-root .sc-t th:not(:has(button)){padding:9px 10px;font-size:12px!important}
#sc-root .sc-t td{height:var(--rh);box-sizing:border-box;padding:0 10px!important;border-bottom:1px solid var(--line)!important;white-space:nowrap;background:var(--bg)} #sc-root .sc-t .r{text-align:right} #sc-root .sc-t tr.sc-pad td{border:0!important;padding:0!important;height:auto} #sc-root .sc-t tbody tr{cursor:pointer} #sc-root .sc-t tbody tr:hover td,#sc-root .sc-t tr.sel td{background:var(--panel2)!important} #sc-root .sc-t tr.sel .sc-f{box-shadow:inset 2px 0 0 var(--accent)}
#sc-root .sc-t .sc-f{position:sticky;left:0;z-index:1;padding-left:0!important} #sc-root .sc-t th.sc-f{z-index:3} #sc-root .sc-t th.sc-f button{padding-left:30px} .sc-f>div{display:flex;align-items:center;gap:6px;width:198px} .sc-f span{min-width:0;display:block} .sc-f small{display:block;font-size:11.5px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;line-height:1.3} .sc-f .sym{font-size:13.5px;line-height:1.25} #sc-root .sc-w{flex:none;width:24px;font-size:15px;color:var(--line2);line-height:1} #sc-root .sc-w:hover{color:var(--muted)} #sc-root .sc-w.on{color:var(--gold)}
.sc-n{color:var(--muted);opacity:.55} .sc-hot{font-weight:700;color:var(--strong)} .sc-sec{color:var(--muted);font-size:12.5px} .sc-bar{display:inline-block;position:relative;width:58px;height:3px;background:var(--line2);border-radius:2px;vertical-align:middle} .sc-bar i{position:absolute;top:-4px;width:3px;height:11px;margin-left:-1px;border-radius:1px;background:var(--strong)}
.sc-sc{display:inline-block;min-width:30px;text-align:center;border-radius:4px;padding:2px 4px;font-weight:600;background:color-mix(in srgb,var(--up) calc(max(0,var(--h) - 50)*.7%),color-mix(in srgb,var(--down) calc(max(0,50 - var(--h))*.7%),var(--panel2)))}
.sc-out.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(204px,1fr));gap:20px 24px;align-content:start;padding:14px 2px} .sc-g{color:var(--text);text-decoration:none;border-top:1px solid var(--line2);padding-top:8px;min-width:0} .sc-g:hover{border-color:var(--accent)} .sc-g>div{display:flex;justify-content:space-between;gap:8px;font-variant-numeric:tabular-nums} .sc-g b{color:var(--strong);font-size:14px} .sc-g svg{width:100%;height:64px;margin:6px 0 4px;display:block} .sc-gn{display:block;font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis} .sc-gf{font-size:12.5px;color:var(--soft)} .sc-more{grid-column:1/-1;justify-self:center}
.sc-empty{padding:34px 0;color:var(--muted);line-height:1.6;grid-column:1/-1} .sc-pre .sc-empty{padding:12px 10px} .sc-empty b{color:var(--strong);font-size:15px} .sc-sk{padding-top:10px} .sc-sk i{display:block;height:20px;margin:0 0 22px;border-radius:4px;background:var(--panel2);animation:scp 1.2s ease-in-out infinite alternate} @keyframes scp{to{opacity:.45}} .sc-note{margin-top:14px;max-width:900px;line-height:1.55} #sc-root .sc-mob{display:none}
body:has(#view-screener.on) .topin{max-width:1720px}
@media (max-width:980px){.sc-body{grid-template-columns:minmax(0,1fr)} #sc-root .sc-mob{display:inline-flex} .sc-side{position:fixed;inset:0;z-index:90;max-height:none;background:var(--bg);padding:16px 18px 40px;display:none} .sc-side.open{display:block}
 .sc-pre{display:flex;overflow-x:auto;scrollbar-width:none;scroll-snap-type:x proximity} .sc-p{flex:0 0 216px;scroll-snap-align:start} .sc-count{flex-basis:100%} .sc-act{margin-left:auto} .sc-bar1{gap:8px} .sc-wd{display:none} #sc-root .sc-b{padding:7px 10px} .sc-side{top:57px!important;z-index:40} .sc-f>div{width:132px} .sc-out{height:calc(100vh - 150px)} .sc-out.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 16px}}
@media (prefers-reduced-motion:reduce){.sc-sk i,.sc-ch svg{animation:none;transition:none}}`;
    document.head.appendChild(s);
  }
  // "Trading stats" card on stock pages: the same numbers, for one stock
  const CARD = [["Today", "rv gap chgo vw orb ft"], ["Daily range", "atr atrp adr rat"], ["Trend", "rs tt t20 t50 t200 adx b20"], ["Float and shorts", "fl sf dtc ssc"], ["Risk", "beta vol1 iv dd"], ["Quality", "fs az ri nd er"], ["Scores (1–99)", "fa fv fq fgr fm flv"]];
  const card = r => CARD.map(([t, ks]) => { const k = ks.split(" ").filter(x => r[x] != null); return k.length ? `<h3 class="tsh">${t}</h3><div class="kv">${k.map(x => `<b title="${esc(M[x][4])}">${esc(M[x][0])}</b><span>${M[x][3] === "%+" ? `<span class="${r[x] > 0 ? "up" : r[x] < 0 ? "down" : ""}">${txt(x, r[x])}</span>` : txt(x, r[x])}</span>`).join("")}</div>` : ""; }).join("");
  // stock pages: one dense grid with the numbers people look up first
  const SNAP = [["Valuation", "cap pe fpe peg ps pb ee"], ["Growth", "rg r3 eg fg su er ed"], ["Profitability", "gm om nm roe roa ri fy"], ["Financial health", "de cr nd fs az shc dy"],
    ["Performance", "w1 m1 m3 m6 ytd y1 rs"], ["Technical", "t20 t50 t200 rsi hi lo tt"], ["Trading", "rv av atrp vol1 beta gap vw"], ["Shares", "fl ih nh sf dtc ssc up"]];
  const snCell = (r, x) => `<b title="${esc(M[x][0] + ". " + M[x][4])}">${esc(M[x][1])}</b><span>${r[x] == null ? '<i>–</i>' : M[x][3] === "%+" ? `<span class="${r[x] > 0 ? "up" : r[x] < 0 ? "down" : ""}">${txt(x, r[x])}</span>` : txt(x, r[x])}</span>`;
  const snap = r => `<div class="snap">${SNAP.map(([t, ks]) => `<div><h3>${t}</h3><div class="sn">${ks.split(" ").map(x => snCell(r, x)).join("")}</div></div>`).join("")}</div>
    ${r.fa != null || r.fv != null ? `<div class="snsc"><h3>Rank against all stocks, 1–99</h3>${"fa fv fq fgr fm flv".split(" ").map(x => `<span title="${esc(M[x][4])}">${esc(M[x][0].replace(" score", ""))} <b>${r[x] ?? "–"}</b></span>`).join("")}</div>` : ""}`;
  return { mount, card, snap, metrics: M, presets: P, watch: { list: () => [], toggle: () => {} } };
})();
