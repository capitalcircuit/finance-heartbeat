document.getElementById("app-views").outerHTML = "<section class=\"view on\" id=\"view-stocks\">\n  \n\n  <div class=\"sb-b\" id=\"board\" data-m=\"board\"></div>\n  <article class=\"recap\" data-m=\"recap\">\n    <div id=\"brief\" class=\"brief-card\"></div>\n    <div class=\"recap-m\"><span class=\"sub\"><span id=\"brief-kind\">Market brief</span> <span id=\"brief-time\"></span></span><button type=\"button\" class=\"cx-jump\" id=\"brief-tg\" aria-expanded=\"false\" aria-controls=\"brief-rest\">Full brief</button></div>\n    <div class=\"stale-note\" id=\"brief-stale\" hidden></div>\n    <div id=\"brief-rest\" class=\"brief-card\" hidden></div>\n  </article>\n  <div class=\"hm2\" data-m=\"hm2\">\n    <section><h2><a href=\"/heatmap\">S&amp;P 500</a> <span class=\"tag\" id=\"hm-sp-t\"></span></h2><div id=\"home-heat-sp\"></div></section>\n    <section><h2><a href=\"/crypto\">Crypto</a> <span class=\"tag\">24 hours</span></h2><div id=\"home-heat-cx\"></div></section>\n  </div>\n  <div class=\"home\">\n    <div class=\"home-main\">\n      <div class=\"scroll\" style=\"max-height:none\" data-m=\"strip\"><table class=\"mon\" id=\"strip\"></table></div>\n      <div class=\"card\" id=\"home-sc\" data-m=\"sc\"></div>\n      <div class=\"card\" data-m=\"movers\">\n        <h2>Movers <span class=\"tag\" id=\"scount\"></span></h2>\n        <div class=\"tabs\" id=\"stabs\"></div>\n        <div class=\"scroll\"><table id=\"stable\"></table></div>\n      </div>\n      <div class=\"card\" id=\"stocks-insiders\" data-m=\"ins\"><h2>Insider trades <span class=\"tag\">SEC Form 4</span> <a class=\"ev-l\" href=\"#insiders\">All trades and filters</a></h2>\n        <div class=\"tabs\" id=\"itabs\"></div><div class=\"scroll\"><table id=\"buys\"></table></div></div>\n      <div class=\"card\" data-m=\"con\"><h2>Congress trades <span class=\"tag\">House and Senate, up to 45 days late</span> <a class=\"ev-l\" href=\"#politicians\">All trades and filters</a></h2>\n        <div class=\"tabs\" id=\"ctabs\"></div>\n        <div class=\"scroll\"><table id=\"congress\"></table></div></div>\n    </div>\n    <aside class=\"home-rail\">\n      <section class=\"card\" data-m=\"wl\"><h2>Your watchlist <a class=\"ev-l\" href=\"/watchlist\">Open</a></h2><div id=\"home-wl\"></div></section>\n      <section class=\"card sig-card\" data-m=\"cond\"><h2>SPX regime</h2><div id=\"signals\"></div>\n        <details class=\"allsig\"><summary>All signals</summary><ul class=\"facts\" id=\"facts\"></ul></details></section>\n      <div class=\"card\" id=\"stocks-news\" data-m=\"news\"><h2>Headlines</h2><ul class=\"news\" id=\"news\"></ul></div>\n      <div hidden><div class=\"heat\" id=\"heat\"></div></div>\n    </aside>\n  </div>\n  <div class=\"hcz\"><button type=\"button\" class=\"cx-jump\" id=\"hcz-b\" aria-expanded=\"false\" aria-controls=\"hcz-p\">Customize this page</button><div class=\"card\" id=\"hcz-p\" hidden></div></div>\n\n</section>\n\n<section class=\"view\" id=\"view-crypto\">\n  <div class=\"cx-picks\" id=\"cx-hero\" role=\"group\" aria-label=\"Coin shown in the chart\"></div>\n  <div class=\"cx-any\"><label>Chart another coin <select class=\"eq-sel\" id=\"cx-more\"></select></label> <button type=\"button\" class=\"cx-jump\" onclick=\"document.querySelector('.cx-mkts').scrollIntoView({block:'start'})\">All coins ↓</button> <a class=\"cx-jump\" href=\"/hyperliquid-wallet-tracker\">Track a Hyperliquid wallet →</a></div>\n  <div id=\"cx-live\"></div>\n  <div class=\"card cx-mkts\">\n    <h2>All coins <span class=\"tag\" id=\"cx-live-at\"></span></h2>\n    <div class=\"cx-bar\"><div class=\"seg\" id=\"cx-tabs\"></div>\n      <div class=\"cx-tools\"><label class=\"cx-chk\"><input type=\"checkbox\" id=\"cx-stable\" checked> Hide smaller stablecoins &amp; tokenized funds</label>\n        <input id=\"cx-q\" class=\"eq-sel\" placeholder=\"Search coins and perps\" aria-label=\"Search coins and perps\" autocomplete=\"off\"></div></div>\n    <div class=\"cx-big\" id=\"cx-big\" hidden></div>\n    <div class=\"scroll\" style=\"max-height:78vh\"><table id=\"cx-table\" class=\"cxt\"></table></div>\n    <button type=\"button\" class=\"cx-jump\" id=\"cx-moreb\" onclick=\"CX.max += 200; cxTable(); cxFeed()\" hidden></button>\n    <div class=\"note\" id=\"cx-note\">The 1,000 largest coins by market cap. Prices update while this page is open.</div>\n  </div>\n  <div class=\"card cx-ref\" id=\"cx-ref\" hidden></div>\n  <div class=\"cx-trend\" id=\"cx-trend\" hidden></div>\n  <div class=\"cx-over\" id=\"cx-over\"></div>\n  <div class=\"cx-movers\" id=\"cx-movers\"></div>\n  <div class=\"grid g2\" style=\"margin-top:16px\">\n    <div class=\"card\"><h2>Crypto take</h2><div class=\"brief\" id=\"cbrief\"></div></div>\n    <div class=\"card\"><h2>Crypto headlines</h2><ul class=\"news\" id=\"cnews\"></ul></div>\n  </div>\n</section>\n\n<section class=\"view\" id=\"view-funds\">\n  <div class=\"strip\" id=\"fstrip\"></div>\n  <div class=\"card\" style=\"margin-bottom:16px\">\n    <h2>ETF &amp; mutual fund screener </h2>\n    <div class=\"tabs\" id=\"ftabs\"></div>\n    <div class=\"flt\" id=\"fflt\"><label>Fund<input class=\"eq-sel\" id=\"ff-q\" placeholder=\"Name or ticker…\"></label><label>Kind<select class=\"eq-sel\" id=\"ff-k\"><option value=\"\">ETFs and mutual funds</option><option value=\"ETF\">ETFs</option><option value=\"MUTUALFUND\">Mutual funds</option></select></label>\n      <label>Yearly fee<select class=\"eq-sel\" id=\"ff-e\"><option value=\"\">Any</option><option value=\"0.05\">0.05% or less</option><option value=\"0.1\">0.10% or less</option><option value=\"0.25\">0.25% or less</option><option value=\"0.5\">0.50% or less</option></select></label><label>Yield<select class=\"eq-sel\" id=\"ff-y\"><option value=\"\">Any</option><option value=\"1\">1% or more</option><option value=\"2\">2% or more</option><option value=\"4\">4% or more</option></select></label>\n      <label>5-year return<select class=\"eq-sel\" id=\"ff-r\"><option value=\"\">Any</option><option value=\"5\">5%+ a year</option><option value=\"10\">10%+ a year</option><option value=\"15\">15%+ a year</option></select></label><label>Size<select class=\"eq-sel\" id=\"ff-s\"><option value=\"\">Any</option><option value=\"1e9\">$1B+</option><option value=\"1e10\">$10B+</option><option value=\"1e11\">$100B+</option></select></label></div><div class=\"sub\" id=\"ff-n\"></div>\n    <div class=\"scroll\"><table id=\"ftable\"></table></div>\n  </div>\n  <div class=\"grid g2\">\n    <div class=\"card\"><h2>Fund news <span class=\"tag\">funds that moved most today</span></h2><ul class=\"news\" id=\"fnews\"></ul></div>\n    <div class=\"card\"><h2>How to read this</h2><ul class=\"facts\">\n      <li><b>Expense ratio</b>: yearly fee. 0.03% = $3 a year per $10,000. Index funds are usually the cheapest.</li>\n      <li><b>Yield</b>: trailing income (dividends/interest) as a % of price. 4% or more is shown in green.</li>\n      <li><b>5Y / yr</b>: average yearly return over the last 5 years.</li>\n      <li><b>Morningstar</b>: Morningstar's Overall Rating, 1 to 5 stars, based on risk-adjusted returns against similar funds. Our free data source only carries it for mutual funds, so ETFs show –.</li>\n      <li><b>Size</b>: total money in the fund; bigger funds usually trade more easily.</li>\n      <li><b>Mutual funds</b> price once a day after the market closes, so their \"1D\" is the last closing day.</li>\n      <li>Past performance does not predict future returns. Not financial advice.</li></ul></div>\n  </div>\n</section>\n\n<section class=\"view\" id=\"view-wallet\">\n  <div class=\"card\" style=\"margin-bottom:16px\">\n    <form class=\"hw-f\" id=\"hw-f\" autocomplete=\"off\"><input id=\"hw-in\" type=\"text\" spellcheck=\"false\" placeholder=\"Paste a Hyperliquid wallet address (0x…)\" aria-label=\"Hyperliquid wallet address\">\n      <button type=\"submit\" class=\"sofi-cta\" style=\"border:0;cursor:pointer;padding:10px 18px\">Track</button></form>\n    <div class=\"hw-rec\" id=\"hw-rec\"></div>\n    <nav class=\"hw-go\" id=\"hw-go\" aria-label=\"Wallet tracker sections\"><a href=\"#wallet/sharp\"><b>Sharp whales</b><small>Latest big trades by large, profitable traders</small></a><a href=\"#wallet/long-term\"><b>Long-term traders</b><small>New positions, holdings, moves, past shorts</small></a>\n      <a href=\"#wallet/winners\"><b>Winners, last 24h</b><small>What wallets up $1M+ bought and sold</small></a><a href=\"#wallet/whales\"><b>Whale moves</b><small>$500K+ changes by the 500 largest accounts</small></a>\n      <a href=\"#wallet/coins\"><b>Long vs short</b><small>Which side large accounts are on, by coin</small></a><a href=\"#wallet/top\"><b>Top traders</b><small>Most profit by day, week, month or ever</small></a></nav>\n  </div>\n  <div id=\"hw-w\" hidden>\n    <a class=\"hw-back\" id=\"hw-back\" href=\"#wallet/long-term\">← Back</a>\n    <div class=\"card\" style=\"margin-bottom:16px\"><h2 id=\"hw-h\">Wallet</h2><p class=\"note\" id=\"hw-nt\" style=\"margin:0 0 10px\" hidden></p><div class=\"hw-stats\" id=\"hw-stats\"></div>\n      <div class=\"seg\" id=\"hw-r\" style=\"margin:14px 0 6px\"></div><div class=\"seg\" id=\"hw-m\" style=\"margin:14px 0 6px 8px\"></div>\n      <div class=\"ic-box\" id=\"hw-chart\"></div><div class=\"note\" id=\"hw-cn\"></div>\n      <details class=\"gr-bt\" style=\"margin-top:8px\"><summary><b>What these numbers mean</b> <span class=\"sub\">Show</span></summary><dl class=\"hw-gl\">\n        <dt>Account value</dt><dd>Everything in the account: perp margin plus open profit or loss, plus spot tokens. Perp equity is the perp side alone.</dd>\n        <dt>PnL and Return %</dt><dd>Hyperliquid's own profit-and-loss history for the account, spot and perps together. Return % chains each stretch's PnL over the balance at its start, so money added or taken out doesn't count as a gain or loss.</dd>\n        <dt>Leverage</dt><dd>Total size of open positions divided by perp equity. 3x means a 1% price move against every position costs about 3% of the account.</dd>\n        <dt>PnL % of margin</dt><dd>A position's open profit or loss divided by the margin set aside for it, which is what Hyperliquid calls return on equity.</dd>\n        <dt>Win rate and break-even win rate</dt><dd>The share of completed trades that made money after fees, next to the win rate at which this account's average win and average loss would cancel out. A win rate only means something next to that second number.</dd>\n        <dt>Profit factor</dt><dd>Money made on winning trades divided by money lost on losing ones. Above 1 means the account made money overall.</dd>\n        <dt>Maker fills</dt><dd>The share of fills that rested on the order book (limit orders) instead of taking liquidity. Makers pay lower fees.</dd>\n        <dt>Funding</dt><dd>Hourly payments between longs and shorts that keep the perp price near the spot price. Plus means the account received funding; minus means it paid.</dd>\n        <dt>Liquidation price</dt><dd>The price at which Hyperliquid closes the position because the margin is used up.</dd></dl></details></div>\n    <div class=\"card\" style=\"margin-bottom:16px\"><h2>Open positions <span class=\"tag\" id=\"hw-pt\"></span></h2><div class=\"scroll\"><table id=\"hw-pos\"></table></div></div>\n    <div class=\"grid g2\" style=\"margin-bottom:16px\">\n      <div class=\"card\"><h2>Trading record <span class=\"tag\" id=\"hw-rt\"></span></h2><div class=\"hw-stats\" id=\"hw-rec2\"></div><div class=\"note\" id=\"hw-rn\"></div></div>\n      <div class=\"card\"><h2>By coin</h2><div class=\"scroll\"><table id=\"hw-coins\"></table></div></div></div>\n    <div class=\"card\" style=\"margin-bottom:16px\"><h2>Position length <span class=\"tag\" id=\"hw-ht\"></span></h2><div class=\"hw-stats\" id=\"hw-hs\"></div>\n      <div class=\"scroll\" style=\"margin-top:12px\"><table id=\"hw-hb\"></table></div><div class=\"note\" id=\"hw-hn\"></div></div>\n    <div class=\"card\" style=\"margin-bottom:16px\"><h2>Daily PnL <span class=\"tag\" id=\"hw-dt\"></span></h2><div class=\"hw-stats\" id=\"hw-ds\"></div><div class=\"ic-box\" id=\"hw-days\" style=\"margin-top:10px\"></div><div class=\"note\" id=\"hw-dn\"></div></div>\n    <div class=\"grid g2\" style=\"margin-bottom:16px\">\n      <div class=\"card\"><h2>Money in and out <span class=\"tag\" id=\"hw-ft\"></span></h2><div class=\"hw-stats\" id=\"hw-flow\"></div><div class=\"note\" id=\"hw-fn\"></div></div>\n      <div class=\"card\"><h2>Funding by coin <span class=\"tag\" id=\"hw-fct\"></span></h2><div class=\"scroll\"><table id=\"hw-fc\"></table></div></div></div>\n    <div class=\"card\" style=\"margin-bottom:16px\" id=\"hw-spc\" hidden><h2>Spot balances</h2><div class=\"scroll\"><table id=\"hw-sp\"></table></div></div>\n    <div class=\"card\" style=\"margin-bottom:16px\"><h2>Completed trades <span class=\"tag\">newest first</span></h2><div class=\"scroll\"><table id=\"hw-trades\"></table></div></div>\n    <div class=\"card\" style=\"margin-bottom:16px\"><h2>Open orders</h2><div class=\"scroll\"><table id=\"hw-ord\"></table></div></div>\n  </div>\n  <div class=\"card\" id=\"hw-wh\" style=\"margin-bottom:16px\" hidden><h2><span id=\"hw-whh\">Whale positions</span> <span class=\"tag\" id=\"hw-wht\"></span></h2>\n    <div id=\"hw-whs\" style=\"margin:0 0 12px\"></div><div id=\"hw-whw\" hidden></div><div class=\"scroll\"><table id=\"hw-whx\"></table></div><div class=\"note\" id=\"hw-whn\"></div></div>\n  <div class=\"card\" id=\"hw-lb\"><h2>Top Hyperliquid traders <span class=\"tag\" id=\"hw-lbt\"></span></h2>\n    <div class=\"seg\" id=\"hw-lw\" style=\"margin:0 0 10px\"></div><div class=\"scroll\"><table id=\"hw-lbx\"></table></div><div class=\"note\" id=\"hw-lbn\"></div></div>\n</section>\n<section class=\"view\" id=\"view-outcomes\">\n  <div class=\"card\" style=\"margin-bottom:16px\"><h2>Current odds <span class=\"tag\" id=\"oc-at\"></span></h2>\n    <p class=\"note\" style=\"margin:0 0 10px\">Each share pays $1 if the outcome happens and $0 if not, so its price is the chance traders give it.</p>\n    <div class=\"seg\" id=\"oc-t\" style=\"margin:0 0 10px\"></div>\n    <div style=\"display:flex;gap:8px;flex-wrap:wrap;margin:0 0 10px\"><select class=\"eq-sel\" id=\"oc-l\" aria-label=\"Filter\"></select><select class=\"eq-sel\" id=\"oc-s\" aria-label=\"Sort by\"></select></div>\n    <div class=\"scroll\"><table id=\"oc-x\"></table></div><div class=\"note\" id=\"oc-n\"></div></div>\n</section>\n\n<section class=\"view\" id=\"view-index\">\n  <div class=\"card\" style=\"margin-bottom:16px\">\n    <h2>Index funds <span class=\"tag\">grouped by the index they track · click a fund for its chart</span></h2>\n    <p class=\"sub\" style=\"margin:0 0 12px;max-width:820px\">Funds that track the same index hold the same stocks, so their returns are almost identical.\n      The biggest difference is the <b style=\"color:var(--text)\">expense ratio</b> (the yearly fee). <span style=\"color:var(--up)\">★ Lowest cost</span> marks the cheapest fund in each group.</p>\n    <div class=\"tabs\" id=\"itabs\"></div>\n    <div class=\"scroll\"><table id=\"itable\"></table></div>\n  </div>\n  <div class=\"grid g2\">\n    <div class=\"card\"><h2>What fees cost you <span class=\"tag\">for the funds in the group above</span></h2>\n      <div class=\"calc\">\n        <label>Invest ($)<input id=\"ix-amt\" type=\"number\" min=\"0\" step=\"1000\" value=\"10000\"></label>\n        <label>Add per month ($)<input id=\"ix-mo\" type=\"number\" min=\"0\" step=\"50\" value=\"200\"></label>\n        <label>Years<input id=\"ix-yrs\" type=\"number\" min=\"1\" max=\"60\" step=\"1\" value=\"30\"></label>\n        <label>Return before fees (%/yr)<input id=\"ix-ret\" type=\"number\" min=\"0\" max=\"20\" step=\"0.5\" value=\"7\"></label>\n      </div>\n      <div class=\"scroll\"><table id=\"ix-out\"></table></div>\n      <div class=\"sub\" style=\"margin-top:8px\">Example only; real returns vary.</div></div>\n    <div class=\"card\"><h2>Index fund basics</h2><ul class=\"facts\">\n      <li><b>ETF vs mutual fund</b>: same idea. ETFs trade all day like a stock; mutual funds price once after the close and may need a minimum to start.</li>\n      <li><b>Expense ratio</b>: 0.03% = $3 a year per $10,000. Cheaper is better when funds track the same index.</li>\n      <li><b>S&amp;P 500</b> = 500 large US companies. <b>Total US Market</b> adds mid and small companies (about 3,500 in these funds).</li>\n      <li><b>Size</b> is the whole fund. Vanguard reports the same total for its ETF and mutual fund share classes.</li>\n      <li><b>Yield</b> is trailing income from dividends or interest, as a % of price.</li>\n      <li><b>Morningstar</b> is Morningstar's Overall Rating (1 to 5 stars, risk-adjusted returns against similar funds). Only mutual funds have it in our free data.</li>\n      <li>Past performance does not predict future returns. Not financial advice.</li></ul></div>\n  </div>\n</section>\n\n<section class=\"view\" id=\"view-portfolio\">\n  <div class=\"card\" style=\"margin-bottom:16px\" id=\"portfolio-wl\"><h2>Watchlist <span class=\"tag\">follow stocks without buying · tap ☆ Watch on any stock page</span></h2>\n    <div class=\"pf-bar\" style=\"margin-bottom:10px\"><input id=\"wl-add\" list=\"pf-syms\" placeholder=\"Add or paste tickers: MSFT, VOO, BTC-USD\" autocomplete=\"off\" spellcheck=\"false\" class=\"pf-in\">\n      <button class=\"pf-btn\" id=\"wl-add-btn\">Add</button><label class=\"pf-btn\" title=\"A CSV file with a Symbol or Ticker column, such as a portfolio or watchlist export\">Import CSV<input type=\"file\" id=\"wl-file\" accept=\".csv,.txt,text/csv,text/plain\" hidden></label><span class=\"sub\" id=\"wl-msg\"></span></div>\n    <div id=\"wl-news\"></div>\n    <div id=\"wl-al\"></div>\n    <div class=\"scroll\"><table id=\"wl-table\"></table></div></div>\n  <div class=\"card\" style=\"margin-bottom:16px\">\n    <div class=\"pf-bar\">\n      <h2 style=\"margin:0\">Simulated portfolio</h2>\n      <select id=\"pf-sel\" aria-label=\"Choose portfolio\"></select>\n      <button class=\"pf-btn\" id=\"pf-new\">New</button><button class=\"pf-btn\" id=\"pf-ren\">Rename</button>\n      <button class=\"pf-btn\" id=\"pf-exp\">Export</button><label class=\"pf-btn\">Import<input type=\"file\" id=\"pf-imp\" accept=\"application/json\" hidden></label>\n      <button class=\"pf-btn danger\" id=\"pf-del\">Delete</button>\n    </div>\n    <div class=\"sub\" style=\"margin-top:6px\">Practice with pretend money. Saved only in this browser on this device: use Export to back it up or move it. Prices update every minute.</div>\n    <div class=\"sub\" style=\"margin-top:8px\">Everything you save here lives only on this device: portfolios, watchlist, saved screens and chart settings. <button class=\"pf-btn\" id=\"bk-exp\">Download a backup</button> <label class=\"pf-btn\">Restore a backup<input type=\"file\" id=\"bk-imp\" accept=\"application/json\" hidden></label> <span id=\"bk-msg\"></span></div>\n  </div>\n  <div class=\"strip\" id=\"pf-strip\"></div>\n  <div class=\"grid g2\" style=\"margin-bottom:16px\">\n    <div class=\"card\"><h2>Add a trade</h2>\n      <div class=\"calc pf-form\">\n        <label style=\"flex:1 1 150px\">Symbol<input id=\"pf-sym\" list=\"pf-syms\" placeholder=\"AAPL, VOO, BTC-USD…\" autocomplete=\"off\" spellcheck=\"false\"></label>\n        <label>Buy / Sell<select id=\"pf-side\"><option value=\"buy\">Buy</option><option value=\"sell\">Sell</option></select></label>\n        <label>Shares<input id=\"pf-qty\" type=\"number\" min=\"0\" step=\"any\" value=\"10\"></label>\n        <label>Price ($)<input id=\"pf-px\" type=\"number\" min=\"0\" step=\"any\" placeholder=\"live\"></label>\n        <label>Date<input id=\"pf-date\" type=\"date\"></label>\n      </div>\n      <datalist id=\"pf-syms\"></datalist>\n      <div style=\"display:flex;gap:10px;align-items:center;flex-wrap:wrap\"><button class=\"sofi-cta\" id=\"pf-add\" style=\"border:0;cursor:pointer;padding:10px 18px\">Add trade</button>\n        <span class=\"sub\" id=\"pf-msg\"></span></div>\n    </div>\n    <div class=\"card\"><h2>Performance <span class=\"tag\" id=\"pf-perf-tag\">vs the same money in the S&amp;P 500</span></h2><div id=\"pf-chart\"><div class=\"empty\">Add a trade to see your performance.</div></div></div>\n  </div>\n  <div class=\"card\" style=\"margin-bottom:16px\"><h2>Holdings <span class=\"tag\">click a symbol for its chart, news and dividends</span></h2>\n    <div class=\"scroll\"><table id=\"pf-table\"></table></div><div id=\"pf-alloc\" class=\"pf-alloc\"></div></div>\n  <div class=\"card\"><h2>Trade history</h2><div class=\"scroll\"><table id=\"pf-tx\"></table></div>\n    <div class=\"note\">Simulated trades only, no real money. Dividends, fees and taxes aren't included. Not financial advice.</div></div>\n</section>\n\n<section class=\"view\" id=\"view-screener\"><p id=\"sc-lead\" class=\"sc-lead\" hidden></p><div id=\"sc-root\"></div></section>\n\n<section class=\"view\" id=\"view-inst\"><div id=\"inst-body\" class=\"entpage\"></div></section>\n<section class=\"view\" id=\"view-politicians\"><div id=\"pol-body\" class=\"entpage\"></div></section>\n<section class=\"view\" id=\"view-sector\"><div id=\"sec-body\" class=\"entpage\"></div></section>\n<section class=\"view\" id=\"view-insiders\"><div id=\"ins-body\"></div></section>\n<section class=\"view\" id=\"view-options\"><div id=\"opt-body\"></div></section>\n<section class=\"view\" id=\"view-filings\"><div id=\"fil-body\"></div></section>\n<section class=\"view\" id=\"view-tester\"><div id=\"rt-body\"></div></section>\n<section class=\"view\" id=\"view-gov\"><div id=\"gov-body\"></div></section>\n<section class=\"view\" id=\"view-leaders\"><div id=\"ld-body\" class=\"entpage\"></div></section>\n\n<section class=\"view\" id=\"view-evidence\"><div id=\"ev-root\"></div></section>\n<section class=\"view\" id=\"view-now\"><div id=\"fl-now-body\"></div></section>\n<section class=\"view\" id=\"view-react\"><div id=\"fl-react-body\"></div></section>\n<section class=\"view\" id=\"view-together\"><div id=\"tg-together-body\"></div></section>\n<section class=\"view\" id=\"view-check\"><div id=\"tg-check-body\"></div></section>\n<section class=\"view\" id=\"view-flow\"><div id=\"fl-flow-body\"></div></section>\n\n<section class=\"view\" id=\"view-calendar\">\n  <div class=\"card xp\" id=\"calendar-expect\" style=\"margin-bottom:16px\"><h2>Market-implied expectations <span class=\"tag\" id=\"xp-as\"></span></h2>\n    <div id=\"xp-fed\"></div>\n    <div id=\"xp-opt\"><h3>Price ranges from options</h3><div class=\"tabs\" id=\"xp-tabs\" style=\"margin:0 0 8px\"></div><div class=\"scroll\"><table id=\"xp-t\"></table></div><p class=\"sub\" id=\"xp-n\"></p></div></div>\n  <div class=\"card\" style=\"margin-bottom:16px\"><h2>Market calendar </h2><div class=\"tabs\" id=\"cal-days\" style=\"margin:0\"></div></div>\n  <div class=\"card\" style=\"margin-bottom:16px\" id=\"calendar-ern\"><h2>Earnings <span class=\"tag\" id=\"cal-ern-tag\">companies worth $2B+ and the ones we track</span></h2><div class=\"scroll\"><table id=\"cal-ern\"></table></div></div>\n  <div class=\"grid g2\">\n    <div class=\"card\" id=\"calendar-dvd\"><h2>Ex-Dividend dates </h2><div class=\"scroll\"><table id=\"cal-dvd\"></table></div></div>\n    <div class=\"card\" id=\"calendar-eco\"><h2>Economic calendar <span class=\"tag\">Times ET</span></h2><div class=\"scroll\"><table id=\"cal-eco\"></table></div></div>\n  </div>\n</section>\n\n<section class=\"view\" id=\"view-markets\">\n  <div id=\"markets-wei\"></div>\n  <div class=\"card\" id=\"markets-gc\"><h2>U.S. Treasury yields <span class=\"tag\" id=\"gc-d\"></span></h2><div id=\"gc\"></div></div>\n  <div class=\"card\" style=\"margin-bottom:16px\" id=\"markets-heat\"><h2>S&amp;P 500 heatmap <span class=\"tag\">size = market cap · color = today's move · grouped by sector</span></h2><div id=\"heat-sp\"></div><div class=\"tm-legend\" id=\"heat-legend\"></div></div>\n  <div class=\"card\"><h2>Crypto heatmap <span class=\"tag\">the 60 largest of the top 100, without stablecoins · size = market cap · color = 24h move</span></h2><div id=\"heat-cx\"></div></div>\n</section>\n\n<section class=\"view\" id=\"view-about\"><div class=\"about\">\n  <div class=\"card\"><h2>What this is</h2><p>Capital Circuit is a free market dashboard built on public records: company insider filings, stock trades by members of Congress, fund holdings, company financial statements and market prices. No account is needed.</p>\n    <p>We also test trading signals on real prices and publish the ones that held up as <a href=\"#evidence\">Verified Signals</a>.</p></div>\n  <div class=\"card\" id=\"about-data\"><h2>Where the data comes from</h2><ul>\n    <li><b>Insider trades, financial statements, fund holdings:</b> filings with the U.S. Securities and Exchange Commission (SEC EDGAR).</li>\n    <li><b>Congress trades:</b> Clerk of the House and the Senate's disclosure site, checked about once an hour. Members have up to 45 days to report, and amounts are ranges. A few senators file on paper; those scans can't be read here.</li>\n    <li><b>Government contracts:</b> USAspending.gov. We match contractor names to listed companies ourselves, so some subsidiaries can be missing. Defense contracts arrive about 90 days late.</li>\n    <li><b>Stock, fund and index prices, news and analyst data:</b> Yahoo Finance. Prices can be delayed.</li>\n    <li><b>Live crypto prices and charts:</b> Hyperliquid (perpetual futures), then Coinbase and Gate.io (spot) for coins it doesn't list, then CoinGecko's average price. Market values and rankings: CoinGecko.</li>\n    <li><b>Treasury yields:</b> U.S. Treasury. <b>Earnings, dividend and economic calendars:</b> Yahoo Finance. <b>IPOs:</b> SEC filings, NYSE and Nasdaq. <b>Company news, 13D and 13G stakes:</b> SEC EDGAR, within about 10 minutes to a few hours of filing. <b>Options:</b> Yahoo Finance, about 15 minutes delayed; the activity page is updated once a day after the close. <b>Crypto Fear &amp; Greed:</b> alternative.me. <b>Short sale volume:</b> FINRA.</li><li><b>Market-implied expectations:</b> Fed odds are worked out from 30-day fed funds futures and the New York Fed's overnight rate; price ranges from option prices. The methods are the commonly published ones.</li></ul>\n    <p>Lists refresh about every 10 minutes. Mistakes in the source data can show up here, so check the original filing before relying on a number.</p></div>\n  <div class=\"card\" id=\"about-brief\"><h2>How the market brief is written</h2><p>The brief is generated by our own code from the same data you see on this page, and rewritten with each data update. It states what moved and by how much. The reasons shown next to movers come from fixed rules, such as a large oil move for airlines, so they are likely drivers, not confirmed causes. Each has a label: <b>Company news</b> (earnings or a headline about the company), <b>Common driver</b> (oil, interest rates or Bitcoin moved, and this kind of stock usually follows), <b>Group move</b> (similar stocks moved too) or <b>Clue</b> (unusual volume or a rebound, which doesn't explain the move).</p></div>\n  <div class=\"card\" id=\"about-choices\"><h2>How we decide what to show</h2><ul>\n    <li><b>Public records first.</b> If a filing exists, we use the filing and link to it.</li>\n    <li><b>Show the delay.</b> Congress reports can be 45 days old, 13F filings 45 days after the quarter, defense contracts 90 days. The page says so next to the numbers.</li>\n    <li><b>Test it before calling it a signal.</b> Only signals that held up in our tests, fully or in part, are listed as Verified Signals.</li>\n    <li><b>No guesses dressed up as reasons.</b> If no rule explains a move, we say so.</li>\n    <li><b>No paid placement.</b> The only paid link is the Hyperliquid referral, and it is labeled. The Hyperliquid link is hidden in the United States and other restricted places.</li></ul></div>\n  <div class=\"card\" id=\"about-fix\"><h2>Corrections and checks</h2><ul>\n    <li><b>Corrected filings.</b> When an insider files a corrected Form 4/A, or a member of Congress corrects a report, the new figures replace the old ones and the trade is labeled \"amended\". Trades a House member deletes are removed. If we can't tell which trade a correction belongs to, both stay.</li>\n    <li><b>Filing times.</b> Insider trades show when the SEC accepted the report. The House and the Senate publish only the day.</li>\n    <li><b>Daily check.</b> A separate program compares a random sample with the official filings every day. <a href=\"/data-check\">See the latest result</a>.</li></ul></div>\n  <div class=\"card\" id=\"about-changes\"><h2>Changes</h2><ul class=\"chg\">\n    <li><b>Dec 21, 2026</b> 8-K filings are now ranked: your watchlist first, then serious events (bankruptcies, delisting notices, cyber incidents…), then routine news, with a \"Why here\" note on every row.</li>\n    <li><b>Dec 20, 2026</b> Coin pages: Key stats and the technical snapshot now work for coins with less than a year of history (such as USELESS), and kPEPE-style addresses open the right coin.</li>\n    <li><b>Dec 20, 2026</b> Stock screener: describe a screen in plain words (\"profitable small caps with insider buying\", \"tech with P/E under 20\", \"Congress bought\") and download any result as a CSV file.</li>\n    <li><b>Dec 19, 2026</b> Crypto page: new Funding tab with every Hyperliquid perp's funding rate, Binance and Bybit predicted rates, 7-day averages for the largest perps, which perps have a spot market on Hyperliquid, and how long past funding levels lasted.</li>\n    <li><b>Dec 22, 2026</b> New Hyperliquid wallet tracker: paste any address to see its positions, profit and loss, win rate against its break-even win rate, and every completed trade, plus the top traders on Hyperliquid's leaderboard. Later the same day: a Return % chart (time-weighted, so deposits don't count as gains), % next to each PnL figure, and PnL as a % of margin or trade size.</li>\n    <li><b>Dec 25, 2026</b> Wallet tracker: new \"Long-term traders\" tab with ten profitable wallets that hold for days to months, what they hold now by coin, and how their past shorts did.</li>\n    <li><b>Dec 26, 2026</b> New in the wallet tracker: Sharp Whales, the latest $500K+ trades by large accounts that are up $1M+ and up this month, with what they hold now and what prices did 24 hours to 30 days after past trades like these. Wallet tracker is easier to get around: shortcuts at the top, every section has its own link you can share or bookmark, and a Back link when you open a trader. The Crypto menu at the top now leads straight to each section. The Savings page was removed. Also fixed: the VIX showed 0.00% overnight instead of its last change; tiny changes no longer show as \"−0.00%\"; IPO lists say when their source has stopped answering; and the wallet test figures now come from the full test. \"Long-term traders\" now opens with New positions: what 32 profitable long-term holders started recently and still hold. The Top traders list and wallet pages no longer treat token vaults as traders (one showed a paper loss of $8.7B). There are five short tabs, including Recent moves, a running list of what they open, add to, cut or close. Its past-shorts numbers were corrected: shorts with missing trades are no longer counted.</li>\n    <li><b>Dec 29, 2026</b> Hyperliquid outcome markets (/hyperliquid-outcomes): current odds for games, season winners, the Fed decision and crypto price questions, sortable by start time, volume, 24-hour move, favorite and closest odds, live every 30 seconds. The Fed market is shown next to the odds from fed funds futures.</li>\n    <li><b>Dec 23, 2026</b> Wallet tracker: daily PnL chart (green and red days, best and worst day, streak), money in and out (deposits, withdrawals, transfers), funding paid and received by coin, spot balances, the record split into longs and shorts, a whale summary across all coins (long/short split, most net long and short, last 24 hours of moves) and a guide to what each number means. Also: position length (average, median, winners vs. losers, results by how long trades were held) and how long each open position has been open.</li>\n    <li><b>Dec 22, 2026</b> Every Hyperliquid perp's page now shows the largest positions held by the 500 biggest active accounts, the long/short split among them, and their recent $500K+ moves; the wallet tracker lists those moves across all coins.</li>\n    <li><b>Dec 21, 2026</b> The Savings page no longer has a referral link. It explains what to look for in a high-yield savings account and keeps the calculator.</li>\n    <li><b>Dec 17, 2026</b> The Scorecard is now Verified Signals: it lists only the signals that held up in our tests, fully or in part. The Failed Signals page is gone.</li>\n    <li><b>Dec 17, 2026</b> Market brief in desk shorthand (SPX, UST 10Y, DXY, vol points, implied vs realized), with market internals: advance/decline, share above the 200-day MA, 52-week highs, average constituent vs index. Column and section names use standard terms.</li>\n    <li><b>Dec 16, 2026</b> Cleaner pages: fewer repeated disclaimers, plain section names on stock pages, short source lines, long notes shortened to one line (click to read). The stock you have open updates every 5 seconds during market hours.</li>\n    <li><b>Dec 16, 2026</b> Crypto on phones: all list tabs (Big gain candles, Green in a row, Momentum) now fit on screen.</li>\n    <li><b>Dec 15, 2026</b> Scorecard: its own menu item; each test opens to its rule, sample and method, and eight of them open in the Rule Tester. Data pages say where their numbers come from and how late they arrive.</li>\n    <li><b>Dec 15, 2026</b> Crypto: \"Short setup (tested)\" in the Green in a row list (coins below their 7-day average with 3 or more green hours in a row), with its record on the Scorecard.</li>\n    <li><b>Dec 15, 2026</b> Crypto: a Momentum list (Hyperliquid perps ranked by their last 28 days) with the record of the tested weekly rule, and three new crypto tests on the Scorecard (momentum, take-profit and stop levels, candle and % screens).</li>\n    <li><b>Dec 14, 2026</b> Crypto: a \"Green in a row\" list (green 5-minute, 15-minute or 1-hour candles in a row, and quick 2% or 5% rises, for the 40 busiest Hyperliquid perps) with a test of what happened next: lower slightly more often, but no lower on average.</li>\n    <li><b>Dec 14, 2026</b> Fixed: about 2,900 House trades from the last two years were missing, 28% of the total, because long company names pushed the ticker to a second line in the report. They are all in now, and the Congress tests on the scorecard were run again. The verdict is still no edge.</li>\n    <li><b>Dec 14, 2026</b> New pages: Moving Together (insiders, Congress and large managers on the same side, with a test of whether that helps: it doesn't) and Data Check (our numbers against the official filings, every day).</li>\n    <li><b>Dec 14, 2026</b> Insider and Congress trades: corrected filings are labeled, insider trades show the time the SEC accepted them, and there are new filters, CSV and JSON downloads, links that keep your filters, and saved filters.</li>\n    <li><b>Dec 14, 2026</b> Scorecard: the same signals in rising and falling markets, calm and nervous ones, and with low and high interest rates.</li>\n    <li><b>Dec 14, 2026</b> Search understands plain words (\"senators buying AI stocks last 90 days\") and finds members of Congress and managers. The home page can be rearranged, and the watchlist has optional browser alerts.</li>\n    <li><b>Dec 13, 2026</b> New on the Calendar: What markets expect. Odds for each Fed meeting from futures prices, and likely price ranges for stocks, Bitcoin, Ether, gold, oil and bonds from option prices. Scorecard: eight well-known investing methods tested against simply holding the S&amp;P 500.</li>\n    <li><b>Dec 13, 2026</b> Home page: a scoreboard (indexes, big stocks, crypto, sectors, commodities, farm futures, grocery prices), a one-sentence recap, and large S&amp;P 500 and crypto heatmaps at the top. The full brief opens with one click.</li>\n    <li><b>Dec 13, 2026</b> World markets: 39 stock indexes, 12 exchange rates and 11 commodities with returns from one day to five years, in local currency or U.S. dollars, trend and risk figures, and a chart that compares any of them. Treasury yields have a table of changes.</li>\n    <li><b>Dec 14, 2026</b> Layout fixes: headings line up with their columns in small tables, percentages fit inside the heatmap tiles, the option chain reads correctly on phones, and more company names are filled in.</li>\n    <li><b>Dec 13, 2026</b> Search finds every Hyperliquid perpetual future, also by pair name (\"INIT-USDC\"). The Crypto page has a list of all of them with funding, open interest and volume, and its coin list now covers the 1,000 largest coins instead of 100.</li>\n    <li><b>Dec 13, 2026</b> IPO calendar: companies waiting to go public now come from their own SEC filings, with price range, size and status, instead of only deals that already have a date.</li>\n    <li><b>Dec 13, 2026</b> Crypto: Crypto has its own menu, the full coin list sits right under the chart, and any of the top 100 coins can be charted. Coins that Hyperliquid and Coinbase don't list now use Gate.io, or CoinGecko once a minute. If one source stops answering, the chart moves to the next.</li>\n    <li><b>Dec 13, 2026</b> New pages: Signals Now (what is firing and what worked lately), Earnings Reactions, and Public Flow (buying against similar companies, who is behind the activity, and reporting delays). Stock pages show how the stock moved after past reports.</li>\n    <li><b>Dec 13, 2026</b> Scorecard: tested earnings surprises and the trend labels on stock pages. No edge in either.</li>\n    <li><b>Dec 13, 2026</b> Stock and fund pages now start with a short summary, and show the trend and how it is changing, signal-to-noise for four horizons, strength against the S&amp;P 500, and whether options look cheap.</li>\n    <li><b>Dec 13, 2026</b> Added senators' stock trades, with two years of history.</li>\n    <li><b>Dec 13, 2026</b> Fixed: the Bank of America page showed Bank of Nova Scotia's holdings. The same House member could appear twice under two spellings. Long company names were cut off. Every section has its own address, and pages load only what they need.</li>\n    <li><b>Dec 12, 2026</b> New: options chains and options activity, activist stakes (13D/13G), 8-K company news, an IPO calendar, and a tester that runs simple rules on any ticker.</li>\n    <li><b>Dec 12, 2026</b> Charts have MACD, Bollinger Bands, trend lines and price levels. Quotes say whether they are real-time or delayed. Fixed: coin pages opened as company pages.</li>\n    <li><b>Dec 12, 2026</b> New Insider Trades page with one year of history and filters. Congress trades can be searched and show how late each report was. Links to the original filings.</li>\n    <li><b>Dec 12, 2026</b> Fixed: cluster buys and large insider sales disappeared minutes after they were found. Stock splits were counted as purchases by institutions (CrowdStrike, Amphenol and Monster Beverage last quarter).</li>\n    <li><b>Dec 12, 2026</b> Scorecard on the home page, with results for the last 1, 3 and 5 years and how each test was done. Added a test of cluster buys: no edge.</li>\n    <li><b>Dec 12, 2026</b> Government contractors page, and a test of buying after contract wins: no reliable edge.</li>\n    <li><b>Dec 12, 2026</b> Coin prices and charts now come straight from Hyperliquid.</li>\n    <li><b>Dec 12, 2026</b> The market brief is written by fixed rules instead of an AI model.</li>\n    <li><b>Dec 11, 2026</b> Added SEC financial statements, institutional holdings, House members' portfolios, the portfolio and watchlist, the calendar, and the first signal tests. Fixed: daily moves could show the day before.</li>\n    <li><b>Dec 10, 2026</b> Site launched.</li></ul></div>\n  <div class=\"card\" id=\"about-next\"><h2>What's next</h2><ul>\n    <li>More signals on the scorecard.</li></ul>\n    <p>These are plans, not promises, and have no dates.</p></div>\n  <div class=\"card\" id=\"about-privacy\"><h2>Privacy</h2><ul>\n    <li>We don't ask for your name or email, and there are no accounts.</li>\n    <li>Your portfolio, watchlist, saved screens and filters, home page layout, alert settings and chart settings are stored only in your browser. Clearing your browser data deletes them.</li>\n    <li>Alerts are off until you turn them on. Your browser downloads a list of everyone's newest filings and compares it with your watchlist itself.</li>\n    <li>The site is hosted by Cloudflare, which processes technical data such as your IP address to deliver pages and block abuse.</li>\n    <li>Fonts load from Google. For live coin prices, and for wallets you look up in the Hyperliquid wallet tracker (the address is sent to Hyperliquid; recent addresses are kept in this browser only), your browser connects directly to Hyperliquid, and on crypto pages also to Coinbase, Gate.io and CoinGecko. These companies can see your IP address.</li>\n    <li>The Crypto page checks which country you are visiting from, using Cloudflare, to decide whether to show the Hyperliquid referral link. We don't store it.</li></ul></div>\n  <div class=\"card\" id=\"about-disclaimer\"><h2>Not financial advice</h2><p>Everything here is general information for education. It isn't a recommendation to buy or sell anything and doesn't take your situation into account. Investing can lose money, and past results don't predict future returns.</p>\n    <p>The Hyperliquid link is a paid referral: Capital Circuit receives a share of the trading fees of people who join through it. Capital Circuit isn't affiliated with Hyperliquid or any other data provider named here.</p></div>\n</div></section>";
document.getElementById("app-page").outerHTML = "<div id=\"page\"><div class=\"pg\">\n  <div class=\"pg-head\"><div id=\"pg-logo\"></div><div><h2 id=\"pg-title\"></h2><div class=\"sub\" id=\"pg-sub\"></div></div>\n    <button class=\"x star\" id=\"pg-star\" title=\"Add to your watchlist\">☆ Watch</button><button class=\"x\" id=\"pg-close\">✕ Close</button></div>\n  <nav class=\"fkeys\" id=\"pg-fkeys\" aria-label=\"Sections\"></nav>\n  <div class=\"mbar\" id=\"pg-mbar\"></div>\n  <div class=\"pg-grid\">\n    <div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-read-card\" hidden><h2>Summary <span class=\"tag\" id=\"pg-read-d\"></span></h2><p id=\"pg-read\"></p></div>\n      <div class=\"card\" style=\"padding:0;margin-bottom:16px\" id=\"pg-chart-card\"><div id=\"pg-chart\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-sig-card\" hidden><h2>Trend and signal-to-noise <span class=\"tag\" id=\"pg-sig-d\"></span></h2><div id=\"pg-sig\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-scan-card\" hidden><h2>Statistics <span class=\"tag\" id=\"pg-scan-d\"></span></h2><div id=\"pg-scan\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-smart-card\" hidden><h2>Insiders, Congress and institutions <span class=\"tag\">public records</span></h2><div id=\"pg-smart\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-whale-card\" hidden><h2>Largest Hyperliquid positions <span class=\"tag\" id=\"pg-whale-d\"></span></h2><div id=\"pg-whale\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-opt-card\" hidden><h2>Options <span class=\"tag\" id=\"pg-opt-d\"></span></h2><div id=\"pg-opt\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-news-card\"><h2>Latest news <span class=\"tag\" id=\"pg-news-tag\"></span></h2><ul class=\"news pgnews\" id=\"pg-news\"></ul></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-peer-card\" hidden><h2>Similar companies <span class=\"tag\" id=\"pg-peer-d\"></span></h2><div class=\"scroll\"><table id=\"pg-peers\"></table></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-fin-card\"><h2>Financial statements <span class=\"tag\" id=\"fin-tag\">SEC 10-K &amp; 10-Q filings</span></h2>\n        <div class=\"seg-row\"><div class=\"seg\" id=\"fin-st\"></div><div class=\"seg\" id=\"fin-per\"></div></div>\n        <div id=\"fin-chart\"></div><div class=\"scroll fin-wrap\"><table id=\"fin-table\" class=\"fin\"></table></div><div class=\"note\" id=\"fin-note\"></div></div>\n      <div class=\"card\" id=\"pg-ours\" style=\"margin-bottom:16px\"></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-comp-card\"><h2>Compare </h2>\n        <div class=\"pf-bar\"><input id=\"cmp-in\" class=\"pf-in\" placeholder=\"Add up to 3 tickers: MSFT, QQQ…\" autocomplete=\"off\" spellcheck=\"false\">\n          <div class=\"tabs\" id=\"cmp-r\" style=\"margin:0\"></div></div><div id=\"cmp-chart\" style=\"margin-top:10px\"></div></div>\n      <div class=\"card\" id=\"pg-about-card\"><h2>About</h2><div id=\"pg-about\"></div></div>\n    </div>\n    <div>\n      <div class=\"card\" style=\"margin-bottom:16px\"><h2>Key stats</h2><div id=\"pg-stats\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-val-card\"><h2>Valuation &amp; analysts</h2><div id=\"pg-val\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-earn-card\"><h2>Earnings</h2><div id=\"pg-earn\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-react-card\" hidden><h2>Earnings reactions <span class=\"tag\" id=\"pg-react-d\"></span></h2><div id=\"pg-react\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-div-card\"><h2>Dividends</h2><div id=\"pg-div\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-short-card\" hidden><h2>Short interest <span class=\"tag\">FINRA</span></h2><div id=\"pg-short\"></div></div>\n      <div class=\"card\" style=\"margin-bottom:16px\" id=\"pg-own-card\"><h2>Ownership <span class=\"tag\">13F filings</span></h2><div id=\"pg-own\"></div></div>\n      <div class=\"card\"><h2>Technical snapshot</h2><div id=\"pg-tech\"></div></div>\n    </div>\n  </div>\n</div></div>";


const $ = id => document.getElementById(id);
const px2 = v => v == null ? "–" : (+v).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: v < 1 ? 4 : 2 });
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const flat = (v, d = 2) => Math.abs(v) < .5 / 10 ** d;   // rounds to zero: shown as plain 0.00%, no sign or color
const pct = v => v == null ? '<span class="sub">–</span>' : flat(v) ? '<span class="chg">0.00%</span>'
  : `<span class="chg ${v >= 0 ? "up" : "down"}">${v >= 0 ? "+" : "−"}${Math.abs(v).toFixed(2)}%</span>`;
const usd = v => { v = +v || 0; for (const [d, s] of [[1e12,"T"],[1e9,"B"],[1e6,"M"],[1e3,"K"]]) if (Math.abs(v) >= d) return "$" + (v/d).toFixed(v/d >= 100 ? 0 : 1) + s; return "$" + v.toFixed(0); };
const num = v => v == null ? "–" : (+v).toLocaleString(undefined, {maximumFractionDigits: 2});
document.addEventListener("pointerover", e => { const x = e.target.closest?.(".nm,.nm2,.cx-mn"); if (x && !x.title && x.scrollWidth > x.clientWidth) x.title = x.textContent.trim(); });
const sym = s => `<a class="sym" hre\u0066="#s/${encodeURIComponent(s)}">${esc(s)}</a>`;

function spark(a) {
  if (!a || a.length < 2) return "";
  const w = 90, h = 26, mn = Math.min(...a), mx = Math.max(...a), r = mx - mn || 1;
  const pts = a.map((v, i) => `${(i/(a.length-1)*w).toFixed(1)},${(h - (v-mn)/r*h).toFixed(1)}`).join(" ");
  const c = a[a.length-1] >= a[0] ? "var(--up)" : "var(--down)";
  return `<svg class="spark" width="${w}" height="${h}"><polyline fill="none" stroke="${c}" stroke-width="1.1" points="${pts}"/></svg>`;
}

// phones: long tables show 10 rows and a "Show all" button (CSS decides, so wider screens are unaffected)
function clipRows(el, n) {
  const box = el.parentElement; if (!box?.classList.contains("scroll")) return;
  let b = box.nextElementSibling; if (!b?.classList.contains("more-rows")) { b = document.createElement("button"); b.className = "more-rows"; b.type = "button"; box.after(b); }
  const set = () => { const open = el.dataset.open === "1"; el.classList.toggle("clip", n > 13 && !open); b.hidden = n <= 13; b.textContent = open ? "Show fewer" : `Show all ${n}`; };
  b.onclick = () => { const was = el.dataset.open === "1"; el.dataset.open = was ? "" : "1"; set(); if (was) box.scrollIntoView({ block: "start" }); };
  set();
}
// Sortable table: cols = [{k, t, f(row)->html, r(right-align)}]
function table(el, cols, rows, empty) {
  if (!rows || !rows.length) { el.innerHTML = `<tr><td class="empty">${empty || "Nothing yet."}</td></tr>`; return; }
  let sortK = null, dir = -1;
  const draw = () => {
    const rs = sortK ? [...rows].sort((a, b) => ((a[sortK] ?? -1e18) > (b[sortK] ?? -1e18) ? 1 : -1) * dir) : rows;
    el.innerHTML = "<thead><tr>" + cols.map(c => `<th class="${c.r ? "r" : ""}" data-k="${c.k || ""}">${c.t}${sortK === c.k ? (dir > 0 ? " ▲" : " ▼") : ""}</th>`).join("") +
      "</tr></thead><tbody>" + rs.map(r => "<tr>" + cols.map(c => `<td class="${c.r ? "r" : ""}">${c.f(r)}</td>`).join("") + "</tr>").join("") + "</tbody>";
    clipRows(el, rs.length);
    el.querySelectorAll("th").forEach(th => th.onclick = () => {
      const k = th.dataset.k; if (!k) return; dir = sortK === k ? -dir : -1; sortK = k; draw(); });
  };
  draw();
}

function tabs(el, defs, onPick) {
  el.innerHTML = defs.map((d, i) => `<button class="${i ? "" : "on"}" data-i="${i}">${d.label}</button>`).join("");
  el.querySelectorAll("button").forEach(b => b.onclick = () => {
    el.querySelectorAll("button").forEach(x => x.classList.remove("on")); b.classList.add("on"); onPick(defs[+b.dataset.i]); });
  onPick(defs[0]);
}

const sgn = v => v == null ? "–" : flat(v) ? "0.00%" : (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(2) + "%";
// SEC filings often spell names in capitals; show them the way a newsroom would ("Cleveland-Cliffs Inc.")
const niceName = n => !n || /[a-z]/.test(n) ? (n || "") : n.toLowerCase().replace(/(^|[\s\-\/&(.])([a-z])/g, (m, a, b) => a + b.toUpperCase())
  .replace(/\b(Inc|Corp|Co|Ltd|Plc|Llc|Lp|Sa|Nv|Ag)\b\.?/g, m => m).replace(/\b(Llc|Lp|Plc|Sa|Nv|Ag|Reit|Etf|Usa|Us)\b/g, m => m.toUpperCase());
// SEC Form 4 lists people as "LAST FIRST MIDDLE" (the bot title-cases it: "Miller Charles C Iii"): show "Charles C. Miller III".
const ENTITY_RE = /\bS\.?A\.?(?=\s|$|,)|\bC\.V\.|\b(llc|inc|corp|corporation|co|company|capital|funds?|trust|lp|l\.p\.|partners|partnership|management|holdings|group|ltd|limited|foundation|bank|advis[oe]rs|investments?|associates|plc|sa|ag|nv|gmbh|ventures|equity|master|offshore|opportunit\w*|family)\b/i;
const personName = raw => (raw || "").split(" & ").map(part => {
  let p = part.trim().replace(/\bLlc\b/g, "LLC").replace(/\bLp\b/g, "LP").replace(/\bL\.p\./g, "L.P.");
  if (ENTITY_RE.test(p) || p.includes(",")) return p;
  const w = p.split(/\s+/);
  if (w.length < 2) return p;
  if (w.length > 2 && /^(jr|sr|ii|iii|iv)\.?$/i.test(w[1])) w.push(...w.splice(1, 1));   // "Sechan Ii Robert J": the suffix can follow the last name
  let suf = "";
  if (/^(jr|sr|ii|iii|iv|v)\.?$/i.test(w[w.length - 1])) {
    const x = w.pop().replace(/\.$/, "");
    suf = " " + (/^(jr|sr)$/i.test(x) ? x[0].toUpperCase() + x.slice(1).toLowerCase() + "." : x.toUpperCase());
  }
  if (w.length < 2) return p;
  const last = w.shift();
  return [...w.map(x => /^[A-Za-z]$/.test(x) ? x.toUpperCase() + "." : x), last].join(" ").replace(/\bMc([a-z])/g, (m, c) => "Mc" + c.toUpperCase()) + suf;
}).join(" & ");
// SEC officer titles are often all caps ("EXECUTIVE VICE PRESIDENT"); keep short acronyms (CEO, EVP, SVP)
const roleText = r => (r || "").replace(/\b[A-Z][A-Z'&]{3,}\b/g, x => x[0] + x.slice(1).toLowerCase()).replace(/\b(AND|OF|THE|FOR)\b/g, x => x.toLowerCase());
const shortAmt = n => n >= 1e6 ? (n / 1e6).toFixed(n % 1e6 ? 1 : 0).replace(/\.0$/, "") + "M" : n >= 1e3 ? Math.round(n / 1e3) + "K" : String(n);
const shortDate = d => { if (!d) return "–"; const x = new Date(String(d).slice(0, 10) + "T12:00:00Z"); return isNaN(x) ? esc(d) : x.toLocaleDateString("en-US", { month: "short", day: "numeric", timeZone: "UTC" }); };
function md(s) {  // tiny, safe markdown: **bold**, bullets, paragraphs
  return esc(s || "").split(/\n{2,}/).map(block => {
    const lines = block.split("\n");
    const inl = t => t.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>").replace(/(^|\s)\*(.+?)\*/g, "$1<em>$2</em>");
    if (lines.every(l => /^\s*[-*•]\s+/.test(l))) return "<ul>" + lines.map(l => `<li>${inl(l.replace(/^\s*[-*•]\s+/, ""))}</li>`).join("") + "</ul>";
    return "<p>" + lines.map(l => inl(l.replace(/^#+\s*/, ""))).join("<br>") + "</p>";
  }).join("");
}

// ---------- render ----------
$("updated").textContent = `Lists updated ${String(D.time_label || "").split("· ").pop().replace(/^0/, "")}`;
const S = D.screener || {};
if (S.count) {
  $("breadthTxt").innerHTML = `Breadth: <span class="up">${S.advancers} up</span> · <span class="down">${S.decliners} down</span> of ${S.count}`;
  $("breadthBar").style.width = (S.advancers / S.count * 100).toFixed(1) + "%";
}
const tickHref = s => s === "BTC-USD" ? "#c/BTC" : s === "ETH-USD" ? "#c/ETH" : "#s/" + encodeURIComponent(s);
// Cross-asset monitor. z = today's move / st. dev. of the prior 60 daily moves; vol = 20-day, annualized; 52w = place in the 1-year range
const zTxt = (v, sd) => v == null || !sd ? "–" : `<span class="${Math.abs(v / sd) >= 2 ? "z2" : ""}">${Math.abs(v / sd) < .05 ? "" : v < 0 ? "−" : "+"}${Math.abs(v / sd).toFixed(1)}</span>`;
const bpTxt = (px, v) => { const b = (px - px / (1 + v / 100)) * 100; return flat(b, 1) ? '<span class="chg">0.0 bp</span>' : `<span class="chg">${b < 0 ? "−" : "+"}${Math.abs(b).toFixed(1)} bp</span>`; };
$("strip").innerHTML = `<thead><tr><th>Cross-asset</th><th>Last</th><th>1D</th><th title="Today's move divided by the standard deviation of the prior 60 daily moves. Beyond ±2 is unusual.">1D z-score</th><th>5D</th><th class="o">1M</th><th class="o" title="20-day realized volatility, annualized">Vol 20D</th><th class="o" title="Where the price sits between its 1-year low (0) and high (100)">52W range</th></tr></thead><tbody>` + (D.indices || []).map(r => {
  const y = r.symbol === "^TNX", S1 = esc(r.symbol), m = v => v == null ? "–" : y ? bpTxt(r.last, v) : pct(v);
  return `<tr><td><a hre\u0066="${tickHref(r.symbol)}">${esc(r.name)}</a><span class="ext" data-lx="${S1}"></span></td><td><span data-lp="${S1}" data-f="px2">${px2(r.last)}</span></td><td><span data-lc="${S1}"${y ? ' data-f="bp"' : ""}>${m(r.d1)}</span></td>
    <td><span data-lc="${S1}" data-f="z" data-sd="${r.sd60 || ""}">${zTxt(r.d1, r.sd60)}</span></td><td>${m(r.d5)}</td><td class="o">${m(r.m1)}</td><td class="o">${r.vol20 == null ? "–" : r.vol20.toFixed(0) + "%"}</td>
    <td class="o">${r.pos52 == null ? "–" : `<span class="rg52"><i style="left:${r.pos52}%"></i></span>${String(Math.round(r.pos52)).padStart(3, " ")}`}</td></tr>`; }).join("") + "</tbody>";

// Brief layout: lead sentence, labeled sections, numbered watch list; colored numbers and clickable tickers
const KNOWN = new Set([...(D.names || []).map(x => x[0]), ...((D.funds || {}).all || []).map(x => x.symbol), ...((D.crypto || {}).coins || []).map(c => c.symbol)]);
const NOT_TICKERS = new Set(["VIX", "ETF", "ETFS", "AI", "US", "USD", "CEO", "CFO", "GDP", "CPI", "PPI", "FOMC", "SEC", "IPO", "EPS", "YTD", "ET", "PM", "AM", "BTC", "ETH", "SOL", "NYSE", "LLC", "INC", "THE", "AND", "FOR", "IT", "ON", "A", "I"]);
function richText(t) {  // t is already HTML-escaped
  t = t.replace(/(^|[\s(])([+\-−–])(\d[\d,]*(?:\.\d+)?)\s?(%|\s?bp)/g, (m, a, sg, n, u) => `${a}<span class="${sg === "+" ? "up" : "down"} num">${sg === "+" ? "+" : "−"}${n}${u.trim()}</span>`);
  t = t.replace(/(^|[^\w>])(\d[\d,]*(?:\.\d+)?%)(?![^<]*<\/span>)/g, (m, a, n) => `${a}<span class="num">${n}</span>`);
  t = t.replace(/(^|[^&\w;])([A-Z]{2,5}(?:[.\-][A-Z])?)\b(?![^<]*>)(?!&amp;|&)/g, (m, pre, x) => {
    if (NOT_TICKERS.has(x) || !KNOWN.has(x)) return m;
    const coin = ((D.crypto || {}).coins || []).some(c => c.symbol === x) && !(D.names || []).some(n => n[0] === x);
    return `${pre}<a class="tk" hre\u0066="#${coin ? "c/" : "s/"}${encodeURIComponent(x)}">${x}</a>`; });
  return t.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
}
function briefHTML(ai) {
  const secs = []; let cur = null;
  for (const line of String(ai || "").split("\n")) {
    const h = line.match(/^\s*(?:\*\*|#+\s*)([^*#]{2,40}?)(?:\*\*|:)?\s*$/);
    if (h && !/^\d/.test(h[1])) { cur = { t: h[1].replace(/:$/, "").trim(), lines: [] }; secs.push(cur); continue; }
    if (!cur) { cur = { t: "", lines: [] }; secs.push(cur); }
    if (line.trim()) cur.lines.push(line.trim());
  }
  return secs.map(sx => {
    const body = sx.lines.map(l => esc(l));
    if (/bottom line/i.test(sx.t)) return `<p class="lede">${richText(body.join(" "))}</p>`;
    const items = body.filter(l => /^(\d+[.)]|[-*•])\s+/.test(l));
    const html = items.length === body.length && items.length
      ? `<ol class="watch">${items.map(l => `<li>${richText(l.replace(/^(\d+[.)]|[-*•])\s+/, ""))}</li>`).join("")}</ol>`
      : body.map(l => `<p>${richText(l)}</p>`).join("");
    return sx.t ? `<section class="bsec"><h3>${esc(sx.t)}</h3><div>${html}</div></section>` : `<div class="bsec-plain">${html}</div>`;
  }).join("");
}
let briefAt = null, briefWhen = "";
function briefAge() {  // "· 12 min ago", plus a note when the brief is old (prices elsewhere on the page stay live)
  if (!briefAt || !$("brief-time")) return;
  const m = Math.max(0, Math.round((Date.now() - briefAt) / 6e4)), ago = m < 1 ? "just now" : m < 60 ? `${m} min ago` : `${Math.floor(m / 60)} h ${m % 60} min ago`;
  $("brief-time").textContent = `${briefWhen} · ${ago}`;
  const st = $("brief-stale"); st.hidden = m < 150;
  if (!st.hidden) st.textContent = `This brief was written ${ago}, so its numbers may be out of date. Prices, movers and signals on this page are live.`;
}
setInterval(briefAge, 60000);
function showBrief(ai, aiCrypto, when, kind, source, iso) {
  $("brief-kind").textContent = ai ? ({premarket: "Pre-market brief", overnight: "Overnight brief"})[kind] || "Market brief" : "Market brief";
  const bx = document.createElement("div"); bx.innerHTML = ai ? briefHTML(ai) : ""; const ld = bx.querySelector(".lede") || bx.firstElementChild; ld?.remove();   // the top of the page shows one sentence, the rest opens on request
  $("brief-rest").innerHTML = bx.innerHTML; $("brief-tg").hidden = !bx.innerHTML;
  $("brief").innerHTML = ai ? ld?.outerHTML || ""
    : `<p class="lede">Today's brief is being written. Here are the signals computed from the data so far.</p><ul class="facts">${(D.facts || []).slice(0, 6).map(f => `<li>${richText(esc(f))}</li>`).join("")}</ul>`;
  briefWhen = ai ? (when ? when.replace(/^(\w{3}) 0?/, "$1 · ") : "") : "";
  briefAt = ai && iso && !isNaN(Date.parse(iso)) ? Date.parse(iso) : null;
  $("brief-time").textContent = briefWhen; $("brief-stale").hidden = true; briefAge();
  if (ai && aiCrypto) $("cbrief").innerHTML = briefHTML(aiCrypto);
}
$("brief-tg").onclick = () => { const r = $("brief-rest"), o = r.hidden; r.hidden = !o; $("brief-tg").textContent = o ? "Close brief" : "Full brief"; $("brief-tg").setAttribute("aria-expanded", String(o)); };
showBrief(D.ai, null, D.ai_time, D.ai_kind, D.ai_source, D.ai_iso);
$("facts").innerHTML = (D.facts || []).map(f => `<li>${richText(esc(f))}</li>`).join("") || `<li class="empty">No signals.</li>`;
// Market Signals panel: structured, from the same data
// S&P 500 dip check (RSI(2) < 10) + trend line (200-day average); record from research/backtest_market_dip.py (bot/market_stats.json)
function gaugeHTML() {
  const G = D.mgauge, M = D.mstats; if (!G || !M || !M.dip || !M.trend) return "";
  const p2 = v => (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(2), yrs = (M.period || "").slice(0, 4), yre = (M.period || "").slice(-10, -6);
  const fmtD = d => new Date(d + "T12:00:00").toLocaleDateString("en-US", { month: "short", day: "numeric" });
  const TA = M.trend["Above 200-day avg"], TB = M.trend["Below 200-day avg"], dipNow = G.rsi2 < 10, active = dipNow || (G.days_since_dip != null && G.days_since_dip <= 4), upDip = dipNow ? G.above : G.last_dip_up;
  const row = (t, k, on) => { const x = M.dip[k]; return `<tr class="${on ? "now" : ""}"><td>${t}</td>${["5", "10", "21"].map(h => `<td>${p2(x[h].avg)}</td>`).join("")}<td>${x["21"].up.toFixed(0)}</td><td>${x["5"].n.toLocaleString("en-US")}</td></tr>`; };
  return { rows: `<span>vs 200-day average</span><b class="${G.above ? "up" : "down"}">${G.vs200 >= 0 ? "+" : "−"}${Math.abs(G.vs200).toFixed(1)}%</b><span>RSI(2)${G.live ? ", provisional" : ""}</span><b>${G.rsi2.toFixed(1)}</b>
    ${G.last_dip ? `<span>Last RSI(2) close under 10</span><b>${fmtD(G.last_dip)}${G.days_since_dip != null ? ` (${G.days_since_dip}d)` : ""}</b>` : ""}`,
    table: `<div class="sh">Return after RSI(2) &lt; 10, %</div><table class="mgt"><tr><th>SPY, ${yrs}–${yre}</th><th>5D</th><th>10D</th><th>21D</th><th title="Share of cases up after 21 days">% up</th><th>n</th></tr>
      ${row("Above 200D", "Dip, above 200-day avg (uptrend)", active && upDip)}${row("Below 200D", "Dip, below 200-day avg (downtrend)", active && !upDip)}${row("All days", "All days (baseline)")}</table>
      <div class="mgn">${active ? "Shaded row applies now. " : ""}Mean total return from the next close. Below the 200-day average the worst 10% of months lost ${Math.abs(TB.p10).toFixed(1)}% or more, against ${Math.abs(TA.p10).toFixed(1)}% above it. Historical, not a forecast.</div>` };
}
(function signals() {
  const f0 = (D.facts || []).find(f => /^Regime:/.test(f)) || "", reg = ((f0.match(/^Regime:\s*([A-Z\-]+)/) || [])[1] || "MIXED").toUpperCase();
  const idx = Object.fromEntries((D.indices || []).map(r => [r.name, r])), SS = D.screener || {};
  const secs = (SS.sectors || []).slice().sort((a, b) => b.d1 - a.d1), mx = Math.max(0.5, ...secs.map(x => Math.abs(x.d1)));
  const secRow = x => `<a class="srow" hre\u0066="#sector/${encodeURIComponent(x.sector)}"><span class="sn">${esc(x.sector)}</span><span class="sbar"><i class="${x.d1 >= 0 ? "pos" : "neg"}" style="width:${(Math.abs(x.d1) / mx * 50).toFixed(1)}%"></i></span><span class="${x.d1 >= 0 ? "up" : "down"} sv">${sgn(x.d1)}</span></a>`;
  const cut = new Date(Date.now() - 30 * 864e5).toISOString().slice(0, 10), cg = {};
  for (const t of D.congress || []) if (t.type === "BUY" && t.ticker && t.date >= cut) (cg[t.ticker] ||= new Set()).add(t.politician);
  const smart = [...Object.entries(cg).filter(([, v]) => v.size >= 2).sort((a, b) => b[1].size - a[1].size).slice(0, 4).map(([t, v]) => `<span><a hre\u0066="#s/${encodeURIComponent(t)}">${esc(t)}</a></span><b>${v.size} members</b>`),
    ...(D.clusters || []).slice(0, 3).map(c => `<span><a hre\u0066="#s/${encodeURIComponent(c.ticker)}">${esc(c.ticker)}</a></span><b>${c.insiders} insiders, ${usd(c.total)}</b>`)];
  const fg = (D.crypto || {}).fng;
  const adv = SS.advancers || 0, dec = SS.decliners || 0;
  const g = gaugeHTML() || { rows: "", table: "" };
  $("signals").innerHTML = `<div class="kv2"><span title="From today's index, VIX, rate and breadth moves">Regime</span><b>${esc(reg.replace("-", " ").toLowerCase().replace(/^\w/, c => c.toUpperCase()))}</b>${g.rows}
    ${SS.count ? `<span>Advancing / declining</span><b>${adv} / ${dec}</b>` : ""}${fg ? `<span>Crypto Fear &amp; Greed</span><b>${fg.value} ${esc(fg.label.toLowerCase())}</b>` : ""}</div>
    ${g.table}
    ${secs.length ? `<div class="sh">Sectors, 1D <a class="sub" href="/sectors">All sectors</a></div>${secs.map(secRow).join("")}` : ""}
    ${smart.length ? `<div class="sh">Bought by several insiders or members, 30D</div><div class="kv2">${smart.join("")}</div>` : ""}`;
})();

$("heat").innerHTML = (S.sectors || []).map(s => {
  const a = Math.min(Math.abs(s.d1) / 2.5, 1) * .55 + .08;
  const bg = s.d1 >= 0 ? `rgba(34,197,94,${a})` : `rgba(239,68,68,${a})`;
  return `<a hre\u0066="#sector/${encodeURIComponent(s.sector)}" style="background:${bg}" title="Open the ${esc(s.sector)} sector">${esc(s.sector)}<b>${s.d1 >= 0 ? "+" : ""}${s.d1.toFixed(2)}%</b><span class="sub">5D ${s.d5 >= 0 ? "+" : ""}${s.d5.toFixed(1)}%</span></a>`;
}).join("") || `<div class="empty">No sector data.</div>`;

// which rule fired for a mover, and what kind of evidence it is (signals.explain_movers)
const RULE_K = { company: ["Company news", "Earnings or a headline about this company"], common: ["Common driver", "A market move that usually moves this kind of stock"], group: ["Group move", "Similar stocks moved the same way, the cause is not known"], clue: ["Clue", "Goes with the move but doesn't explain it"] };
const ruleTxt = r => !r.rules ? esc((r.why || [])[0] || "") : !r.rules.length ? '<span class="sub">No driver found in our data</span>' : r.rules.every(x => x[1] === "Headline names it") ? '<span class="rk rk-clue">Clue</span> in the news:'
  : r.rules.filter(([k, t]) => t !== "Headline names it").slice(0, 2).map(([k, t], i) => `<span class="${i ? "sub" : ""}"><span class="rk rk-${k}" title="${RULE_K[k][1]}">${RULE_K[k][0]}</span> ${esc(t)}</span>`).join("<br>");
const scCols = [
  {k: "symbol", t: "Company", f: r => `${sym(r.symbol)}<div class="nm"${r.news ? ` title="${esc(r.news.title)}"` : ""}>${esc(r.name)}</div>${r.why ? `<div class="why why-m">${ruleTxt(r)}</div>` : ""}`},
  {k: "sector", t: "Sector / likely driver", f: r => `${esc(r.sector)}${r.why ? `<div class="drv">${ruleTxt(r)}${r.head ? `<div class="drv-h" title="${esc(r.head)}">${esc(r.head)}</div>` : ""}</div>` : ""}`},
  {k: "price", t: "Price", r: 1, f: r => `<span data-lp="${esc(r.symbol)}" >${px2(r.price)}</span>`},
  {k: "d1", t: "1D", r: 1, f: r => `<span data-lc="${esc(r.symbol)}">${pct(r.d1)}</span>`},
  {k: "d5", t: "5D", r: 1, f: r => pct(r.d5)},
  {k: "m1", t: "1M", r: 1, f: r => pct(r.m1)},
  {k: "m3", t: "3M", r: 1, f: r => pct(r.m3)},
  {k: "off_high", t: "% off 52w high", r: 1, f: r => pct(r.off_high)},
  {k: "rel_vol", t: "Rel. vol", r: 1, f: r => (r.rel_vol >= 2 ? `<b>${r.rel_vol}×</b>` : `${r.rel_vol ?? "–"}×`)},
  {t: "30D", r: 1, f: r => spark(r.spark)},
];
$("scount").textContent = S.count ? `S&P 500 · ${S.count} stocks` : "";
tabs($("stabs"), [
  {label: "Gainers", key: "gainers"}, {label: "Losers", key: "losers"},
  {label: "5D leaders", key: "week_winners"}, {label: "1M leaders", key: "month_momentum"},
  {label: "Near 52W high", key: "near_highs"}, {label: "Unusual volume", key: "unusual_volume"},
  {label: "Watchlist", key: "watchlist"},
], d => table($("stable"), scCols, S[d.key], "Screener data not available yet."));

const scoreBadge = v => {
  if (v == null) return "–";
  const c = v >= 7 ? "var(--up)" : v >= 4 ? "var(--gold)" : "var(--muted)";
  return `<span class="score" style="color:${c};background:${v >= 4 ? "var(--hover)" : "transparent"}">${v}</span>`;
};
const roleBadges = e => {
  const r = e.roles || "", b = [];
  if (/chief executive|ceo|president|chair/i.test(r)) b.push('<span class="badge ceo">Top exec</span>');
  if (/chief financial|cfo/i.test(r)) b.push('<span class="badge ceo">CFO</span>');
  if ((D.cluster_tickers || []).includes(e.ticker)) b.push('<span class="badge cl">Cluster</span>');
  if (e.planned_10b5_1) b.push('<span class="badge plan">10b5-1</span>');
  return b.join("");
};
const buyCols = [
  {k: "ticker", t: "Ticker", f: e => `${sym(e.ticker)}<div class="nm">${esc(niceName(e.issuer))}</div>`},
  {k: "owner", t: "Insider", f: e => `${esc(personName(e.owner))}${roleBadges(e)}<div class="nm">${esc(roleText(e.roles))}</div>`},
  {k: "value", t: "Value", r: 1, f: e => `<b class="up">${usd(e.value)}</b>`},
  {k: "score", t: "Signal", r: 1, f: e => scoreBadge(e.score)},
  {k: "stake_change_pct", t: "Stake Δ", r: 1, f: e => e.stake_change_pct ? `+${e.stake_change_pct}%` : "–"},
  {k: "date", t: "Date", r: 1, f: e => `<span class="sub nowrap" title="${esc((e.why || []).slice(1).join(" · "))}">${shortDate(e.date)}</span>`},
];
const clWho = (c, n) => (c.who || []).filter((w, i, a) => a.findIndex(x => x[0] === w[0]) === i).slice(0, n).map(w => `${ownTxt(w[0])} <span class="sub">${usd(w[2])}</span>`).join(", ");
const clCols = [
  {k: "ticker", t: "Ticker", f: c => `${sym(c.ticker)}<div class="nm">${esc(niceName(c.issuer))}</div>`},
  {k: "insiders", t: "Insiders", r: 1, f: c => `<b>${c.insiders}</b>`}, {k: "total", t: "Total bought", r: 1, f: c => `<b class="up">${usd(c.total)}</b>`},
  {t: "Who", f: c => `<span class="gov-w">${clWho(c, 3)}</span>`}, {k: "last", t: "Latest", r: 1, f: c => `<span class="sub nowrap">${c.last ? shortDate(c.last) : ""}</span>`}];
const inSizes = { k: "value", t: "Value", r: 1, f: e => `<b class="down">${usd(e.value)}</b>` };
tabs($("itabs"), [
  ...((D.clusters || []).length ? [{label: "Cluster buys, 14 days", cols: clCols, rows: D.clusters.slice(0, 15)}] : []),
  {label: "Largest buys, 30 days", cols: buyCols, rows: [...(D.huge_buys || [])].sort((a, b) => b.value - a.value).slice(0, 15)},
  {label: "Largest sales, 30 days", cols: [buyCols[0], buyCols[1], inSizes, buyCols[5]], rows: (D.sells || []).slice(0, 15)},
], d => table($("buys"), d.cols, d.rows, "None in this period."));

const lagDays = (a, b) => Math.round((Date.parse(b) - Date.parse(a)) / 864e5), lagTxt = n => n == null || isNaN(n) ? "–" : `<span class="nowrap${n > 45 ? " down" : " sub"}" title="${n > 45 ? "More than 45 days after the trade. Some filers get extensions" : "Days between the trade and the public report"}">${n} day${n === 1 ? "" : "s"}</span>`;
// same member, stock, day and size filed more than once = one row with a count
const CO_NAME = Object.fromEntries(D.names || []), cleanMember = n => (n || "").replace(/\b(Mr|Mrs|Ms|Dr|Hon)\.? (?=\S)/g, "").replace(/\b([A-Z]) /g, "$1. ");
const cgAsset = t => CO_NAME[t.ticker] || (/^(common |capital )?(stock|shares?|units?|limited partnership units|ordinary shares|class [a-c].*)$/i.test((t.asset || "").trim()) ? "" : t.asset);
const cg = Object.values((D.congress || []).reduce((m, t) => { const k = [t.politician, t.ticker, t.type, t.date, t.amount, t.owner].join("|"); m[k] ? m[k].n++ : m[k] = { ...t, n: 1, lag: lagDays(t.date, t.filed) }; return m; }, {}));
const cgCols = [
  {k: "politician", t: "Member", f: t => `${esc(cleanMember(t.politician))}<div class="nm">${esc(t.chamber)} ${esc(t.district)}${t.owner && t.owner !== "Self" ? " · " + esc(t.owner) : ""}</div>`},
  {k: "ticker", t: "Ticker", f: t => `${sym(t.ticker)}<div class="nm">${esc(cgAsset(t))}</div>`},
  {k: "type", t: "Type", f: t => `<span class="lbl ${t.type === "BUY" ? "up" : t.type === "SELL" ? "down" : ""}">${t.type === "BUY" ? "Buy" : t.type === "SELL" ? "Sell" : esc(t.type)}</span>${t.n > 1 ? ` <span class="sub">×${t.n}</span>` : ""}`},
  {k: "amount_low", t: "Amount", r: 1, f: t => `<span class="nowrap">${esc(String(t.amount).replace(/\$([\d,]+)/g, (m, n) => "$" + shortAmt(+n.replace(/,/g, ""))).replace(/\s*-\s*/, "–"))}</span>`},
  {k: "date", t: "Traded", r: 1, f: t => `<span class="sub nowrap">${shortDate(t.date)}</span>`},
  {k: "lag", t: "Disclosure lag", r: 1, f: t => lagTxt(t.lag)},
];
const topCg = Object.values(cg.filter(t => t.type === "BUY").reduce((m, t) => {
  const x = m[t.ticker] ||= {ticker: t.ticker, asset: t.asset, buys: 0, members: new Set(), min_total: 0};
  x.buys += t.n; x.members.add(t.politician); x.min_total += t.amount_low * t.n; return m; }, {}))
  .map(x => ({...x, members: x.members.size})).sort((a, b) => b.members - a.members || b.min_total - a.min_total).slice(0, 25);
tabs($("ctabs"), [
  {label: "Latest", rows: () => [...cg].sort((a, b) => (b.filed + b.date).localeCompare(a.filed + a.date)).slice(0, 80), cols: cgCols},
  {label: "Biggest", rows: () => [...cg].sort((a, b) => b.amount_low - a.amount_low).slice(0, 60), cols: cgCols},
  {label: "Most Bought", rows: () => topCg, cols: [
    {k: "ticker", t: "Ticker", f: x => `${sym(x.ticker)}<div class="nm">${esc(cgAsset(x))}</div>`},
    {k: "members", t: "Members", r: 1, f: x => x.members},
    {k: "buys", t: "Buys", r: 1, f: x => x.buys},
    {k: "min_total", t: "Min. Total", r: 1, f: x => usd(x.min_total)}]},
], d => table($("congress"), d.cols, d.rows(), "No congressional trades logged yet."));

$("news").innerHTML = (D.news || []).map(n => `<li>${esc(n.title)}</li>`).join("");
// sections with nothing to show are hidden rather than shown empty
if (!(D.news || []).length) $("stocks-news").hidden = true;

// ---------- crypto ----------
const C = D.crypto || {};
const cprice = v => v == null ? "–" : "$" + (v >= 1000 ? (+v).toLocaleString(undefined, {maximumFractionDigits: 0})
  : v >= 1 ? (+v).toFixed(2) : v >= 0.01 ? (+v).toFixed(4) : (+v).toPrecision(3));
const coin = c => `<div class="coin">${c.image ? `<img sr\u0063="${esc(c.image)}" alt="" loading="lazy">` : ""}<div>
  <a class="sym" hre\u0066="#c/${encodeURIComponent(c.symbol)}">${esc(c.symbol)}</a>
  <div class="nm">${esc(c.name)}</div></div></div>`;
const G = C.global || {}, F = C.fng;
const fngColor = v => v < 25 ? "var(--down)" : v < 45 ? "#f97316" : v < 55 ? "var(--gold)" : "var(--up)";
// ---- exchange-style crypto board: live from /api/coins every 30 s while the tab is open ----
const CX = { big: 0, gi: "5m", gk: "s3", perp: [], rest: [], max: 100, rows: (C.coins || []).map(c => ({ s: c.symbol, n: c.name, id: c.id, img: c.image, r: c.rank, p: c.price, h1: c.h1, d1: c.d1, d7: c.d7,
  mc: c.mcap, v: c.volume, hi: null, lo: null, ath: c.ath_off, spark: c.spark || [] })), tab: "all", pick: "BTC", hide: true, q: "", prev: {}, timer: null, live: 0 };
const STABLE_RE = /\b(usd|dollar|euro|eur|treasury|t-?bills?|money market|fund|heloc|gold|stable)\b|^usd|usd$/i;
const isStable = c => ["USDT", "USDC", "DAI", "USDE", "USDS", "FDUSD", "PYUSD", "TUSD", "USD1", "USDD", "RLUSD", "USDG", "BUIDL", "USTB", "JAAA", "XAUT", "PAXG", "EURC", "GHO", "USD0", "BFUSD", "USDF", "OUSD", "USYC", "USDY", "U"].includes(c.s)
  || (Math.abs(c.d7 ?? 9) < 1.2 && Math.abs(c.d1 ?? 9) < 0.8 && STABLE_RE.test(c.n + " " + c.s)) || /^wrapped |staked |^w(btc|eth)$|^steth$/i.test(c.n + "|" + c.s)
  || /heloc|treasur|t-?bills?|money market|\bfund\b|tokenized|\bclo\b/i.test(c.n);  // tokenized funds and loans aren't crypto markets
const cpt = c => c.tx ? "$" + c.tx : cpx(c.p);   // the exchange's own rounding when the price is live
const cpx = v => v == null ? "–" : "$" + (v >= 1000 ? (+v).toLocaleString("en-US", { maximumFractionDigits: 2 }) : v >= 1 ? (+v).toFixed(v >= 100 ? 2 : 3) : v >= 0.01 ? (+v).toFixed(4) : (+v).toPrecision(3));
const chg = (v, d = 2) => v == null ? '<span class="sub">–</span>' : flat(v, d) ? `<span>${(0).toFixed(d)}%</span>` : `<span class="${v >= 0 ? "up" : "down"}">${v >= 0 ? "+" : "−"}${Math.abs(v).toFixed(d)}%</span>`;
const cIcon = (c, sz = 24) => c.img ? `<img class="cx-ic" sr\u0063="${esc(c.img)}" alt="" width="${sz}" height="${sz}" loading="lazy">` : `<span class="cx-ic cx-mono" style="width:${sz}px;height:${sz}px">${esc((c.s || "?")[0])}</span>`;
let gid = 0;
function areaSpark(arr, w, h, up) {
  const a = (arr || []).filter(x => x != null); if (a.length < 2) return "";
  const lo = Math.min(...a), hi = Math.max(...a), sx = w / (a.length - 1), sy = v => h - 2 - (hi === lo ? h / 2 : (v - lo) / (hi - lo) * (h - 4));
  const pts = a.map((v, i) => `${(i * sx).toFixed(1)},${sy(v).toFixed(1)}`).join(" "), col = up ? "var(--up)" : "var(--down)", id = "ga" + (++gid);
  return `<svg class="cx-spark" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" preserveAspectRatio="none"><defs><linearGradient id="${id}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="${col}" stop-opacity=".35"/><stop offset="1" stop-color="${col}" stop-opacity="0"/></linearGradient></defs>
    <polygon points="0,${h} ${pts} ${w},${h}" fill="url(#${id})"/><polyline points="${pts}" fill="none" stroke="${col}" stroke-width="1.6" stroke-linejoin="round"/></svg>`;
}
const rangeBar = c => c.hi && c.lo && c.hi > c.lo ? `<div class="cx-range" title="24h low ${cpx(c.lo)} · high ${cpx(c.hi)}"><span>${cpx(c.lo)}</span><div><i style="left:${Math.max(0, Math.min(100, (c.p - c.lo) / (c.hi - c.lo) * 100)).toFixed(1)}%"></i></div><span>${cpx(c.hi)}</span></div>` : '<span class="sub">–</span>';
const flash = c => { const o = CX.prev[c.id]; return o == null || o === c.p ? "" : c.p > o ? "fl-up" : "fl-dn"; };
function cxDraw() {
  const rows = CX.rows, byS = Object.fromEntries(rows.map(c => [c.s, c])), real = rows.filter(c => !isStable(c));
  // hero cards
  const picks = ["BTC", "ETH", "BNB", "XRP", "SOL", "TRX", "HYPE", "ZEC", "DOGE", "XMR", "LINK", "ADA", "XLM", "BCH", "LTC", "AVAX", "SUI", "UNI"].filter(k => byS[k]).sort((a, b) => (byS[a].r || 999) - (byS[b].r || 999)).slice(0, 16); if (!picks.includes(CX.pick) && byS[CX.pick]) picks[picks.length - 1] = CX.pick;
  if (document.activeElement !== $("cx-more")) $("cx-more").innerHTML = cxAll().filter(c => !isStable(c)).map(c => `<option value="${esc(c.s)}" ${c.s === CX.pick ? "selected" : ""}>${esc(c.s)} · ${esc(c.n)}</option>`).join("") + `<optgroup label="Other Hyperliquid perps">${CX.perp.filter(c => !Object.hasOwn(allCoins, c.s)).sort((a, b) => a.s < b.s ? -1 : 1).map(c => `<option value="${esc(c.s)}" ${c.s === CX.pick ? "selected" : ""}>${esc(c.s)}${c.n !== c.s ? " · " + esc(c.n) : ""}</option>`).join("")}</optgroup>`;
  $("cx-hero").innerHTML = picks.map(k => { const c = byS[k]; return `<button class="cx-pick ${k === CX.pick ? "on" : ""}" data-k="${k}" aria-pressed="${k === CX.pick}">${cIcon(c, 20)}<span><b>${k}</b><span class="cp-c" data-cxc="${k}">${chg(c.d1)}</span></span><span class="cp-p" data-cxp="${k}">${cpt(c)}</span></button>`; }).join("");
  $("cx-hero").querySelectorAll("button").forEach(b => b.onclick = () => { CX.pick = b.dataset.k; $("cx-hero").querySelectorAll("button").forEach(x => { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b); }); $("cx-more").value = CX.pick; cxChart(); });
  $("cx-more").onchange = e => { CX.pick = e.target.value; e.target.blur(); cxDraw(); cxChart(); };
  // overview
  const tot = G.mcap || rows.reduce((a, c) => a + (c.mc || 0), 0), btcD = G.btc_dom ?? (byS.BTC?.mc / tot * 100), ethD = G.eth_dom ?? (byS.ETH?.mc / tot * 100);
  const up = real.filter(c => (c.d1 ?? 0) > 0).length;
  $("cx-over").innerHTML = `<div class="cx-o"><span>Total market cap</span><b>${usd(tot)}</b>${G.mcap_d1 != null ? chg(G.mcap_d1) : ""}</div>
    <div class="cx-o"><span>24h volume</span><b>${usd(G.volume || rows.reduce((a, c) => a + (c.v || 0), 0))}</b><small class="sub">all coins</small></div>
    <div class="cx-o cx-dom"><span>Dominance</span><div class="cx-dbar"><i style="width:${btcD.toFixed(1)}%;background:var(--text)"></i><i style="width:${ethD.toFixed(1)}%;background:var(--muted)"></i></div>
      <small><b>BTC ${btcD.toFixed(1)}%</b> · <b>ETH ${ethD.toFixed(1)}%</b> · others ${(100 - btcD - ethD).toFixed(1)}%</small></div>
    <div class="cx-o"><span>Breadth (24h)</span><b><span class="up">${up}</span> <small class="sub">up</small> · <span class="down">${real.length - up}</span> <small class="sub">down</small></b><div class="bbar"><i style="width:${(up / (real.length || 1) * 100).toFixed(1)}%"></i></div></div>
    ${F ? `<div class="cx-o"><span>Fear &amp; Greed, 0–100</span><b>${F.value}</b><small class="sub">${esc(F.label)}</small></div>` : ""}`;
  // movers
  const list = (title, arr, val) => `<div class="cx-mv"><h3>${title}</h3>${arr.map(c => `<a hre\u0066="#c/${encodeURIComponent(c.s)}">${cIcon(c, 22)}<b>${esc(c.s)}</b><span class="sub cx-mn">${esc(c.n)}</span><span class="cx-mp" data-cxp="${esc(c.s)}">${cpt(c)}</span>${val(c)}</a>`).join("") || '<div class="sub">–</div>'}</div>`;
  const by = (k, d) => real.filter(c => c[k] != null).sort((a, b) => (b[k] - a[k]) * d);
  const trend = (C.trending || []).slice(0, 5).map(t => ({ s: t.symbol, n: t.name, img: t.image, p: byS[t.symbol]?.p ?? (typeof t.p === "number" ? t.p : null), tx: byS[t.symbol]?.tx, d1: byS[t.symbol]?.d1 ?? t.d1 }));
  $("cx-movers").innerHTML = list("Top gainers · 24h", by("d1", 1).slice(0, 5), c => chg(c.d1)) + list("Top losers · 24h", by("d1", -1).slice(0, 5), c => chg(c.d1))
    + list("Highest volume", by("v", 1).slice(0, 5), c => `<span class="sub">${usd(c.v)}</span>`) + list("Trending", trend, c => chg(c.d1));
  cxTable();
}
// Hyperliquid referral: the server sends the link only to visitors outside the US and other restricted places
async function cxRef() {
  if (cxRef.done) return; cxRef.done = 1;
  try {
    const r = await fetch("/api/partner", { cache: "no-store" }), u = r.ok ? (await r.json()).hl : "", el = $("cx-ref");
    if (!u || !u.startsWith("https://app.hyperliquid.xyz/join/")) return;
    el.innerHTML = `<div class="sub">Sponsored · referral</div><p style="margin:6px 0"><b>Hyperliquid</b> is the exchange behind most live coin prices here. <a hre\u0066="${esc(u)}" target="_blank" rel="sponsored noopener">Open Hyperliquid</a></p>
      <div class="sub">Capital Circuit earns a share of the trading fees you pay if you join through this link, and you get a small fee discount. Perpetual futures use leverage and you can lose everything you put in. Not available to people in the United States, Ontario and other restricted places. Not financial advice.</div>`;
    el.hidden = false;
  } catch (e) { cxRef.done = 0; }
}
// Hyperliquid perps: the bot's list first, then the exchange's own figures once a minute while the list is open
async function cxPerps() {
  await ccLoad().catch(() => {}); const H = window.CCX ? await CCX.perps() : {}, L = Object.entries(H);
  if (L.length) { const im = Object.fromEntries(CX.rows.map(c => [c.s, c.img])), q = CX.q0 || {};
    CX.perp = L.map(([s, h]) => ({ s, n: PERP[s]?.n || s, img: im[s], p: q[s]?.p ?? h.px, tx: q[s]?.tx, d1: h.prev ? (h.px / h.prev - 1) * 100 : null, v: h.vol, f: h.fund * 100, oi: h.oi, lev: h.lev, hc: PERP[s]?.hc, mo: PERP[s]?.mo })); }
  if (CX.tab === "perp" || CX.tab === "mom" || CX.tab === "fund") cxTable(); cxFeed();
}
// biggest hourly gain of the last 24 hours: closed candles from the bot's hourly scan, plus the hour that is running now (live price against the last hourly close)
function bigGain(c) {
  const h = c.hc, now = Date.now() / 1000; if (!h) return null;
  const L = h[2].filter(x => now - x[0] < 25 * 3600).map(([t, g, cl]) => ({ t, g, cl })); if (now - h[0] < 3600 && h[1] && c.p) { const g = (c.p / h[1] - 1) * 100; if (g >= 5) L.push({ t: h[0], g, cl: null }); }
  return L.sort((a, b) => b.g - a.g)[0] || null;
}
const agoH = t => { const h = Math.max(0, Math.round((Date.now() / 1000 - t) / 3600 - 1)); return h < 1 ? "last hour" : h + " h ago"; };
function cxBig(on) {   // the filter's buttons and the test result
  const el = $("cx-big"); el.hidden = !on; if (!on) return; const T = (D.evidence.items || []).find(x => x.id === "bigcandle");
  el.innerHTML = `<div class="seg">${[[0, "All perps"], [5, "+5% hour"], [10, "+10% hour"], [20, "+20% hour"]].map(([k, n]) => `<button type="button" class="${CX.big === k ? "on" : ""}" aria-pressed="${CX.big === k}" data-k="${k}">${n}</button>`).join("")}</div><span class="sub">a gain that big within one hour, in the last 24 hours</span>`
    + (CX.big && T ? `<p class="note">${esc(T.short || T.why)} <a href="#evidence/bigcandle">How we tested it</a></p>` : "");
  el.querySelectorAll("button").forEach(b => b.onclick = () => { CX.big = +b.dataset.k; cxTable(); });
}
function cxPerpTable(rows) {
  if (CX.big) { rows = rows.map(c => ({ ...c, bg: bigGain(c) })).filter(c => c.bg && c.bg.g >= CX.big).map(c => ({ ...c, g: c.bg.g, gt: c.bg.t, since: c.bg.cl ? (c.p / c.bg.cl - 1) * 100 : null })).sort((a, b) => b.gt - a.gt);
    return table($("cx-table"), [
      {k: "s", t: "Perp", f: c => `<a class="cx-coin" hre\u0066="#c/${encodeURIComponent(c.s)}">${cIcon(c, 26)}<span><b>${esc(c.s)}-USDC</b><small>${esc(c.n === c.s ? "" : c.n)}</small></span></a>`},
      {k: "g", t: "Biggest hour", r: 1, f: c => chg(c.g, 1)}, {k: "gt", t: "When", r: 1, f: c => `<span class="sub">${c.bg.cl ? agoH(c.gt) : "running now"}</span>`},
      {k: "since", t: "Since then", r: 1, f: c => chg(c.since, 1)},
      {k: "p", t: "Price", r: 1, f: c => `<span class="cx-px" data-cxp="${esc(c.s)}">${cpt(c)}</span>`}, {k: "d1", t: "24h", r: 1, f: c => `<span data-cxc="${esc(c.s)}">${chg(c.d1)}</span>`},
      {k: "v", t: "Volume (24h)", r: 1, f: c => usd(c.v)}, {k: "f", t: "Funding, 1h", r: 1, f: c => chg(c.f, 4)}, {k: "lev", t: "Max leverage", r: 1, f: c => c.lev ? c.lev + "x" : "–"},
    ], rows, `No perp with $250K+ daily volume gained ${CX.big}% within one hour in the last 24 hours.`); }
  table($("cx-table"), [
    {k: "s", t: "Perp", f: c => `<a class="cx-coin" hre\u0066="#c/${encodeURIComponent(c.s)}">${cIcon(c, 26)}<span><b>${esc(c.s)}-USDC</b><small>${esc(c.n === c.s ? "" : c.n)}</small></span></a>`},
    {k: "p", t: "Price", r: 1, f: c => `<span class="cx-px" data-cxp="${esc(c.s)}">${cpt(c)}</span>`},
    {k: "d1", t: "24h", r: 1, f: c => `<span data-cxc="${esc(c.s)}">${chg(c.d1)}</span>`},
    {k: "v", t: "Volume (24h)", r: 1, f: c => usd(c.v)},
    {k: "oi", t: "Open interest", r: 1, f: c => usd(c.oi)},
    {k: "f", t: "Funding, 1h", r: 1, f: c => chg(c.f, 4)},
    {k: "f", t: "Funding, yearly", r: 1, f: c => chg(c.f == null ? null : c.f * 8760, 1)},
    {k: "lev", t: "Max leverage", r: 1, f: c => c.lev ? c.lev + "x" : "–"},
  ], rows, CX.q ? "No perp matches that search." : "Hyperliquid's list isn't available right now.");
}
// ---- green candles in a row: the last 40 candles of the 40 busiest perps, read by the visitor's browser from Hyperliquid ----
const GR_SEC = { "5m": 300, "15m": 900, "1h": 3600 }, GR_K = { "5m": 3, "15m": 4, "1h": 4 }, GR_W = { "5m": "15 min", "15m": "1 hour", "1h": "4 hours" };
const grSet = (iv, key) => { const G = D.evidence.green || {}, set = iv === "1h" ? G.hour : G.min, w = { "5m": "r15", "15m": "r60", "1h": "r240" }[iv];
  return set && (key[0] === "s" ? set[`${iv}_${key}`] : key[0] === "r" ? set[`${w}_${key.slice(1)}`] : set[key]); };
async function cxGreenLoad(force) {
  if (CX.gLoad || !location.protocol.startsWith("http")) return; const iv = CX.gi, nb = CX.gk === "setup" ? 172 : 40;
  if (!force && CX.gData?.iv === iv && CX.gData.nb >= nb && Date.now() - CX.gData.at < 120e3) return;
  CX.gLoad = 1; if (CX.tab === "green") cxTable();
  try { await ccLoad(); if (!CX.perp.length) await cxPerps();
    const top = CX.perp.slice().sort((a, b) => (b.v || 0) - (a.v || 0)).slice(0, 40).map(c => c.s), r = await CCX.runs(iv, top, nb);
    CX.gData = { iv, nb, at: Date.now(), d: r.d, part: r.part, n: top.length };
  } catch (e) {} finally { CX.gLoad = 0; }
  if (CX.tab === "green") { cxTable(); cxFeed(); }
}
function grRow(c, B, iv) {
  const sec = GR_SEC[iv], now = Date.now() / 1000, b = B.filter(x => x.t + sec <= now + 2), cur = B.length && B[B.length - 1].t + sec > now + 2 ? B[B.length - 1] : null;
  let g = 0; for (let i = b.length - 1; i >= 0 && b[i].c > b[i].o; i--) g++;
  const k = GR_K[iv], last = b[b.length - 1], px = c.p ?? cur?.c ?? last?.c;
  return { ...c, g, run: g ? (last.c / b[b.length - g].o - 1) * 100 : null, rise: b.length >= k ? (last.c / b[b.length - k].o - 1) * 100 : null,
    now: cur && px ? (px / cur.o - 1) * 100 : null, done: last ? last.t + sec : null,
    ma: b.length >= 168 ? (last.c / (b.slice(-168).reduce((a, x) => a + x.c, 0) / 168) - 1) * 100 : null };   // last close vs the average of the last 168 closes (meant for 1-hour candles)
}
function cxGreenCtl() {
  const el = $("cx-big"); el.hidden = false; const iv = CX.gi, G = D.evidence.green, w = GR_W[iv];
  const seg = (id, cur, opts) => `<div class="seg" id="${id}">${opts.map(([k, n]) => `<button type="button" class="${cur === k ? "on" : ""}" aria-pressed="${cur === k}" data-k="${k}">${n}</button>`).join("")}</div>`;
  const cell = (x, H) => x ? `${x.h[H][0].toFixed(0)}%` : "–", rows = [["s3", "3 green in a row"], ["s4", "4 in a row"], ["s5", "5 in a row"], ["s6", "6 in a row"], ["r2", `Up 2%+ in ${w}`], ["r5", `Up 5%+ in ${w}`], ["any", "Any moment (for comparison)"]];
  el.innerHTML = `${seg("gr-iv", iv, [["5m", "5-min candles"], ["15m", "15-min"], ["1h", "1-hour"]])}${seg("gr-k", CX.gk, [["s3", "3+ in a row"], ["s5", "5+ in a row"], ["r2", `+2% in ${w}`], ["r5", `+5% in ${w}`], ["setup", "Short setup (tested)"], ["all", "All 40"]])}
    <span class="sub">${CX.gLoad ? "Loading candles…" : CX.gData ? `${CX.gData.n} busiest Hyperliquid perps · candles read ${new Date(CX.gData.at).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" })}${CX.gData.part ? " · Hyperliquid limited the requests, some coins are missing" : ""} · <a href="#" id="gr-re">Refresh</a>` : ""}</span>
    ${G ? `<details class="gr-bt"><summary><b>What happened next, in past data:</b> coins were lower later a bit more often than usual, but on average no lower. <span class="sub">Show the test</span></summary>
      <div class="scroll"><table class="mini rgt"><thead><tr><th>${esc(iv)} candles</th><th class="r">Cases</th><th class="r">Lower 1 h later</th><th class="r">4 h</th><th class="r">24 h</th><th class="r">Average change, 24 h</th><th class="r">Average rise / fall, 24 h</th></tr></thead><tbody>
      ${rows.map(([k, n]) => { const x = grSet(iv, k); return x ? `<tr${k === "any" ? ' class="sub"' : ""}><td>${n}</td><td class="r">${x.n.toLocaleString("en-US")}</td><td class="r">${cell(x, 0)}</td><td class="r">${cell(x, 1)}</td><td class="r">${cell(x, 2)}</td><td class="r">${chg(x.h[2][1])}</td><td class="r"><span class="up">+${x.h[2][2].toFixed(1)}%</span> / <span class="down">−${Math.abs(x.h[2][3]).toFixed(1)}%</span></td></tr>` : ""; }).join("")}
      </tbody></table></div>
      <p class="note">${esc(iv === "1h" ? G.hour.what : G.min.what)}, delisted coins included, $2 million or more traded in the 24 hours before. Measured from the open of the next candle, before fees. After a green run, coins were lower later slightly more often than at a random moment, but when they rose they rose further, so the average change was about the same as any moment: a short taken on these signals made nothing before fees and lost after them.</p></details>` : ""}`;
  el.querySelectorAll("#gr-iv button").forEach(b => b.onclick = () => { CX.gi = b.dataset.k; if (CX.gk === "setup" && CX.gi !== "1h") CX.gk = "s3"; cxTable(); cxGreenLoad(); });
  el.querySelectorAll("#gr-k button").forEach(b => b.onclick = () => { CX.gk = b.dataset.k; if (CX.gk === "setup") CX.gi = "1h"; cxTable(); cxGreenLoad(); });
  const re = $("gr-re"); if (re) re.onclick = e => { e.preventDefault(); cxGreenLoad(true); };
}
function cxGreen() {
  cxGreenCtl(); $("cx-moreb").hidden = true; const iv = CX.gi, D0 = CX.gData?.iv === iv ? CX.gData.d : {}, k = CX.gk, w = GR_W[iv];
  let rows = CX.perp.filter(c => D0[c.s]?.length).map(c => grRow(c, D0[c.s], iv));
  rows = k === "all" ? rows : k === "setup" ? rows.filter(c => c.g >= 3 && c.ma != null && c.ma < 0) : k[0] === "s" ? rows.filter(c => c.g >= +k[1]) : rows.filter(c => (c.rise ?? 0) >= +k[1]);
  rows.sort((a, b) => k === "setup" ? a.g - b.g || a.ma - b.ma : k[0] === "r" ? b.rise - a.rise : b.g - a.g || (b.run ?? 0) - (a.run ?? 0));
  const past = c => { const x = c.g >= 3 ? grSet(iv, "s" + Math.min(c.g, 6)) : (c.rise ?? 0) >= 2 ? grSet(iv, (c.rise >= 5 ? "r5" : "r2")) : null, a = grSet(iv, "any");
    return x && a ? `${x.h[0][0].toFixed(0)}% <span class="sub">vs ${a.h[0][0].toFixed(0)}%</span>` : '<span class="sub">–</span>'; };
  table($("cx-table"), [
    {k: "s", t: "Perp", f: c => `<a class="cx-coin" hre\u0066="#c/${encodeURIComponent(c.s)}">${cIcon(c, 26)}<span><b>${esc(c.s)}-USDC</b><small>${esc(c.n === c.s ? "" : c.n)}</small></span></a>`},
    {k: "g", t: "Green in a row", r: 1, f: c => c.g ? `<b>${c.g}</b>` : '<span class="sub">0</span>'},
    {k: "run", t: "Run return", r: 1, f: c => chg(c.run)},
    {k: "rise", t: `Last ${w}`, r: 1, f: c => chg(c.rise)},
    {k: "now", t: "Current bar", r: 1, f: c => chg(c.now)},
    ...(k === "setup" ? [{k: "ma", t: "vs 7-day average", r: 1, f: c => chg(c.ma, 1)}, {k: "g", t: "Status", f: c => c.g === 3 ? "<b>New: 3rd green hour just closed</b>" : `<span class="sub">${c.g} green hours, already running</span>`}] : []),
    {k: "p", t: "Price", r: 1, f: c => `<span class="cx-px" data-cxp="${esc(c.s)}">${cpt(c)}</span>`},
    {k: "d1", t: "24h", r: 1, f: c => `<span data-cxc="${esc(c.s)}">${chg(c.d1)}</span>`},
    {k: "v", t: "Volume (24h)", r: 1, f: c => usd(c.v)},
    {t: "Lower 1 h later, past", r: 1, f: past},
  ], rows, CX.gLoad || !CX.gData ? "Loading candles from Hyperliquid…" : k === "setup" ? `None of the ${CX.gData.n} busiest perps is below its 7-day average with 3 or more green hours in a row right now.` : k === "all" ? "Hyperliquid didn't send candles. Try Refresh in a minute." : `None of the ${CX.gData.n} busiest perps has ${k[0] === "s" ? k[1] + " or more closed green " + iv + " candles in a row" : "risen " + k[1] + "% or more in the last " + w} right now.`);
  if (k === "setup") { const T = (D.evidence.items || []).find(x => x.id === "shortsetup"); $("cx-note").innerHTML = `Coins below their 7-day average (the last 168 hourly closes) that closed 3 or more green hours in a row. The tested setup: short after the 3rd green hour, take 5%, stop 8%, out within 7 days. ${T ? esc(T.short) + ' <a href="#evidence/shortsetup">How we tested it</a>' : ""}`; return; }
  $("cx-note").textContent = `Closed ${iv} candles only: a candle is green when it closed above its open. "Current bar" is the one still running. "Lower 1 h later, past" is how often coins were lower an hour after the same signal in the backtest, next to any moment. Information, not a trade signal.`;
}
// ---- momentum ranking: the bot's daily 28-day returns (completed UTC days) of Hyperliquid perps with $5M+ average daily volume ----
function cxMom() {
  const el = $("cx-big"); el.hidden = false; $("cx-moreb").hidden = true; const T = (D.evidence.items || []).find(x => x.id === "cxmomentum");
  let rows = CX.perp.filter(c => c.mo && c.mo[2] >= 5e6 && c.mo[3] >= 60).map(c => ({ ...c, m28: c.mo[0], m14: c.mo[1], v30: c.mo[2], since: c.mo[4] && c.p ? (c.p / c.mo[4] - 1) * 100 : null }));
  rows.sort((a, b) => b.m28 - a.m28); const n = rows.length, k = Math.max(1, Math.floor(n / 5)); rows.forEach((c, i) => { c.rk = i + 1; c.grp = i < k ? 1 : i >= n - k ? -1 : 0; });
  el.innerHTML = `<p class="note" style="margin:0"><b>Ranked by the last 28 days.</b> The tested rule buys the top fifth and shorts the bottom fifth in equal amounts, once a week. ${T ? `Record: ${esc(T.short)} <a href="#evidence/cxmomentum">How we tested it</a>` : ""}</p>`;
  table($("cx-table"), [
    {k: "rk", t: "#", r: 1, f: c => `<span class="sub">${c.rk}</span>`},
    {k: "s", t: "Perp", f: c => `<a class="cx-coin" hre\u0066="#c/${encodeURIComponent(c.s)}">${cIcon(c, 26)}<span><b>${esc(c.s)}-USDC</b><small>${esc(c.n === c.s ? "" : c.n)}</small></span></a>`},
    {k: "grp", t: "Group", f: c => c.grp > 0 ? '<b class="up">Top fifth</b>' : c.grp < 0 ? '<b class="down">Bottom fifth</b>' : '<span class="sub">Middle</span>'},
    {k: "m28", t: "28 days", r: 1, f: c => chg(c.m28, 1)}, {k: "m14", t: "14 days", r: 1, f: c => chg(c.m14, 1)},
    {k: "since", t: "Since the daily close", r: 1, f: c => chg(c.since)},
    {k: "p", t: "Price", r: 1, f: c => `<span class="cx-px" data-cxp="${esc(c.s)}">${cpt(c)}</span>`},
    {k: "v30", t: "Avg daily volume, 30 days", r: 1, f: c => usd(c.v30)}, {k: "f", t: "Funding, 1h", r: 1, f: c => chg(c.f, 4)},
  ], rows, CX.perp.length ? "The daily ranking isn't ready yet; it's made once a day after midnight UTC." : "Loading Hyperliquid's list…");
  $("cx-note").textContent = `${n} Hyperliquid perps with $5 million or more average daily volume over 30 days and 60+ days of trading. Returns are close to close on completed UTC days, recalculated once a day. Information, not a trade signal: the rule's record is mixed and depends on a few extreme weeks.`;
}
// ---- funding: every Hyperliquid perp's funding now, Binance/Bybit predicted rates, spot market on Hyperliquid, 7-day average for the largest; read by the visitor's browser ----
const hlInfo = b => fetch("https://api.hyperliquid.xyz/info", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b) }).then(r => { if (!r.ok) throw r.status; return r.json(); });
async function cxFundLoad(force) {
  if (CX.fLoad || !location.protocol.startsWith("http")) return;
  if (!force && CX.fd && Date.now() - CX.fd.at < 60e3) return;
  CX.fLoad = 1; if (CX.tab === "fund") cxTable();
  try {
    if (!CX.perp.length) await cxPerps();
    const H = await CCX.perps(), mark = Object.fromEntries(Object.entries(H).map(([s, h]) => [s, h.k > 1 ? null : h.px]));   // Hyperliquid's own mark (live quotes can belong to another coin with the same ticker)
    const [[sm, sc], pred] = await Promise.all([hlInfo({ type: "spotMetaAndAssetCtxs" }), hlInfo({ type: "predictedFundings" })]);
    const tok = Object.fromEntries(sm.tokens.map(t => [t.index, t.name])), byc = Object.fromEntries(sc.map(c => [c.coin, c])), spot = {};
    for (const u of sm.universe) {
      const b = tok[u.tokens[0]], q = tok[u.tokens[1]], c = byc[u.name]; if (!c || !["USDC", "USDH", "USDT0", "USDE"].includes(q)) continue;
      const s = mark[b] ? b : b?.[0] === "U" && mark[b.slice(1)] ? b.slice(1) : null, px = +c.markPx, v = +c.dayNtlVlm || 0;
      if (!s || !px || Math.abs(px / mark[s] - 1) > .2) continue;   // same ticker, different token
      if (!spot[s] || v > spot[s].v) spot[s] = { v, pair: b + "/" + q };
    }
    const pr = {};
    for (const [s0, L] of pred) { const s = /^k[A-Z]/.test(s0) ? s0.slice(1) : s0, o = {}; for (const [ex, x] of L) if (x && x.fundingRate != null) o[ex] = +x.fundingRate / (x.fundingIntervalHours || 8) * 100; pr[s] = o; }
    CX.fd = { at: Date.now(), spot, pr, h7: CX.fd?.h7 || {} };
  } catch (e) {} finally { CX.fLoad = 0; }
  if (CX.tab === "fund") { cxTable(); cxFeed(); }
  if (CX.fd) cxFund7();
}
async function cxFund7() {   // 7-day average funding for the 12 largest perps by open interest: one request each, 400 ms apart, kept 30 min
  const KEY = "cc-fund7-v1"; let c = {}; try { c = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) {}
  if (c.at && Date.now() - c.at < 30 * 60e3) { CX.fd.h7 = c.d; if (CX.tab === "fund") cxTable(); return; }
  if (CX.f7run) return; CX.f7run = 1; const d = {}, top = CX.perp.slice().sort((a, b) => (b.oi || 0) - (a.oi || 0)).slice(0, 12).map(c => c.s);
  try { for (const s of top) { try { const r = await hlInfo({ type: "fundingHistory", coin: s, startTime: Date.now() - 7 * 864e5 });
      if (r.length) d[s] = r.reduce((a, x) => a + +x.fundingRate, 0) / r.length * 100; } catch (e) { if (e === 429) break; } await new Promise(ok => setTimeout(ok, 400)); }
    localStorage.setItem(KEY, JSON.stringify({ at: Date.now(), d }));
  } catch (e) {} finally { CX.f7run = 0; }
  CX.fd.h7 = d; if (CX.tab === "fund") cxTable();
}
function cxFund() {
  const el = $("cx-big"); el.hidden = false; $("cx-moreb").hidden = true; const F = CX.fd || { spot: {}, pr: {}, h7: {} }, k = CX.fk || "all";
  const pq = CX.q.trim().toLowerCase(), yr = v => v == null ? null : v * 8760;
  el.innerHTML = `<div class="seg" id="fd-k">${[["all", "All perps"], ["spot", "Spot market on Hyperliquid"], ["neg", "Negative funding"]].map(([x, n]) => `<button type="button" class="${k === x ? "on" : ""}" aria-pressed="${k === x}" data-k="${x}">${n}</button>`).join("")}</div>
    <span class="sub">${CX.fLoad ? "Loading funding…" : CX.fd ? `Read ${new Date(CX.fd.at).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" })} · <a href="#" id="fd-re">Refresh</a>` : ""}</span>
    <details class="gr-bt"><summary><b>How long funding lasted, in past data:</b> the last week's rate was a fair guide to the next month. <span class="sub">Show the record</span></summary>
      <div class="scroll"><table class="mini rgt"><thead><tr><th>Average funding, last 7 days</th><th class="r">Next 30 days, average</th><th class="r">Next 30 days, median</th><th class="r">Next 30 days below zero</th><th class="r">Cases (coin-days)</th></tr></thead><tbody>
      ${[["Below 0%/yr", -5.3, -2.0, 58, 1899], ["0 to 5%/yr", 5.9, 6.0, 19, 1285], ["5 to 10%/yr", 8.9, 8.6, 8, 3114], ["10 to 20%/yr", 13.2, 10.9, 4, 3782], ["20 to 40%/yr", 23.1, 16.9, 2, 1347], ["40%/yr and more", 44.8, 39.1, 1, 1063]]
        .map(([n, a, m, p, c]) => `<tr><td>${n}</td><td class="r">${chg(a, 1)}/yr</td><td class="r">${chg(m, 1)}/yr</td><td class="r">${p}%</td><td class="r">${c.toLocaleString("en-US")}</td></tr>`).join("")}
      </tbody></table></div>
      <p class="note">Hourly Hyperliquid funding of 15 large perps, 2023 to December 2026, annualized, % of the position's value. High rates usually fell back about halfway within a month but stayed positive. Collecting it needs an offsetting position (for example the same coin on spot), which has its own costs and risks: fees, price gaps between the two legs, margin calls on the perp side, and the exchange itself.</p></details>`;
  el.querySelectorAll("#fd-k button").forEach(b => b.onclick = () => { CX.fk = b.dataset.k; cxTable(); });
  const re = $("fd-re"); if (re) re.onclick = e => { e.preventDefault(); cxFundLoad(true); };
  let rows = CX.perp.filter(c => c.f != null && (!pq || (c.s + " " + c.n).toLowerCase().includes(pq))).map(c => { const p = F.pr[c.s] || {}, sp = F.spot[c.s];
    return { ...c, fy: yr(c.f), f7: yr(F.h7[c.s]), bin: yr(p.BinPerp), byb: yr(p.BybitPerp), sv: sp?.v, sp: sp?.pair, oiu: c.oi || 0 }; });
  if (k === "spot") rows = rows.filter(c => c.sp); if (k === "neg") rows = rows.filter(c => c.f < 0);
  rows.sort((a, b) => k === "neg" ? a.f - b.f : b.oiu - a.oiu);
  table($("cx-table"), [
    {k: "s", t: "Perp", f: c => `<a class="cx-coin" hre\u0066="#c/${encodeURIComponent(c.s)}">${cIcon(c, 26)}<span><b>${esc(c.s)}-USDC</b><small>${esc(c.n === c.s ? "" : c.n)}</small></span></a>`},
    {k: "f", t: "Funding, 1h", r: 1, f: c => chg(c.f, 4)},
    {k: "fy", t: "Yearly at this rate", r: 1, f: c => chg(c.fy, 1)},
    {k: "f7", t: "7-day average, yearly", r: 1, f: c => chg(c.f7, 1)},
    {k: "bin", t: "Binance, yearly", r: 1, f: c => chg(c.bin, 1)},
    {k: "byb", t: "Bybit, yearly", r: 1, f: c => chg(c.byb, 1)},
    {k: "oiu", t: "Open interest", r: 1, f: c => usd(c.oiu)},
    {k: "v", t: "Volume (24h)", r: 1, f: c => usd(c.v)},
    {k: "sv", t: "Spot on Hyperliquid (24h vol.)", r: 1, f: c => c.sp ? `<span class="sub">${esc(c.sp)}</span> ${usd(c.sv)}` : '<span class="sub">–</span>'},
  ], rows, !CX.perp.length || CX.fLoad && !CX.fd ? "Loading funding from Hyperliquid…" : pq ? "No perp matches that search." : k === "neg" ? "No perp has negative funding right now." : "Hyperliquid's list isn't available right now.");
  $("cx-note").textContent = `Funding on Hyperliquid is paid every hour: plus means longs pay shorts. "Yearly at this rate" assumes this hour's rate stays the same, which it rarely does. Binance and Bybit columns are their next predicted payments, converted to the same yearly scale; empty where they don't list the coin. The 7-day average is shown for the 12 perps with the most open interest. "Spot on Hyperliquid" names the spot pair of the same token (tokens with the same ticker but a different price are left out). Information, not a trade signal.`;
}
const cxAll = () => { const h = new Set(CX.rows.map(c => c.s)); return [...CX.rows, ...CX.rest.filter(c => !h.has(c.s))]; };
function cxTable() {
  const all = cxAll(), pr = qPair(CX.q), pq = (pr || CX.q.trim()).toLowerCase(), hit = c => pr ? c.s === pr : (c.s + " " + c.n).toLowerCase().includes(pq);
  if (CX.tab === "green") return cxGreen();
  if (CX.tab === "mom") return cxMom();
  if (CX.tab === "fund") return cxFund();
  cxBig(CX.tab === "perp"); $("cx-moreb").hidden = true; if (CX.tab === "perp" || pq && !all.some(hit) && CX.perp.some(hit)) { cxNote(); return cxPerpTable(CX.perp.filter(c => !pq || hit(c)).sort((a, b) => (b.v || 0) - (a.v || 0))); }
  let rows = all.filter(c => !CX.hide || !isStable(c) || (CX.tab === "all" || CX.tab === "vol") && /^USD[TC]$/.test(c.s));   // Tether and USDC are among the largest coins: always listed
  const q = pq; if (q) rows = all.filter(hit);
  if (CX.tab !== "all" && CX.tab !== "vol" && !q) rows = rows.filter(c => (c.v || 0) >= 1e6);   // movers: leave out coins that barely trade
  const sorts = { all: (a, b) => (a.r || 999) - (b.r || 999), gain: (a, b) => (b.d1 ?? -1e9) - (a.d1 ?? -1e9), lose: (a, b) => (a.d1 ?? 1e9) - (b.d1 ?? 1e9),
    vol: (a, b) => (b.v || 0) - (a.v || 0), week: (a, b) => (b.d7 ?? -1e9) - (a.d7 ?? -1e9) };
  rows = rows.slice().sort(sorts[CX.tab]); const total = rows.length; rows = rows.slice(0, CX.max);
  const mb = $("cx-moreb"); mb.hidden = total <= CX.max; mb.textContent = `Show 200 more (${rows.length} of ${total.toLocaleString("en-US")} shown)`;
  table($("cx-table"), [
    {k: "r", t: "#", r: 1, f: c => `<span class="sub">${c.r ?? ""}</span>`},
    {k: "s", t: "Coin", f: c => `<a class="cx-coin" hre\u0066="#c/${encodeURIComponent(c.s)}">${cIcon(c, 26)}<span><b>${esc(c.s)}</b><small>${esc(c.n)}</small></span></a>`},
    {k: "p", t: "Price", r: 1, f: c => `<span class="cx-px ${flash(c)}" data-cxp="${esc(c.s)}">${cpt(c)}</span>`},
    {k: "h1", t: "1h", r: 1, f: c => chg(c.h1)},
    {k: "d1", t: "24h", r: 1, f: c => `<span data-cxc="${esc(c.s)}">${chg(c.d1)}</span>`},
    {k: "d7", t: "7d", r: 1, f: c => chg(c.d7)},
    {t: "24h range", f: c => `<span data-cxr="${esc(c.s)}">${rangeBar(c)}</span>`},
    {k: "v", t: "Volume (24h)", r: 1, f: c => usd(c.v)},
    {k: "mc", t: "Market cap", r: 1, f: c => usd(c.mc)},
    {t: "Last 7 days", r: 1, f: c => areaSpark(c.spark, 120, 34, (c.d7 ?? 0) >= 0)},
  ], rows, q ? "No coin matches that search." : "Crypto data not available this run.");
}
$("cx-tabs").innerHTML = [["all", "All"], ["gain", "Gainers"], ["lose", "Losers"], ["vol", "Top volume"], ["week", "7-day winners"], ["perp", "Hyperliquid perps"], ["big", "Big gain candles"], ["green", "Green in a row"], ["mom", "Momentum"], ["fund", "Funding"]].map(([k, t], i) => `<button class="${i ? "" : "on"}" data-k="${k}">${t}</button>`).join("");
$("cx-tabs").querySelectorAll("button").forEach(b => b.onclick = () => { $("cx-tabs").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); CX.tab = b.dataset.k; CX.big = 0; if (CX.tab === "big") { CX.tab = "perp"; CX.big = 10; } CX.max = 100; $("cx-table").parentElement.scrollTop = 0; cxTable(); if (!["green", "mom", "fund"].includes(CX.tab)) cxNote(); if (CX.tab === "perp" || CX.tab === "mom") cxPerps(); else if (CX.tab === "fund") { cxPerps(); cxFundLoad(); } else if (CX.tab === "green") cxGreenLoad(); else cxFeed(); });
$("cx-stable").onchange = e => { CX.hide = e.target.checked; cxTable(); };
$("cx-q").oninput = e => { CX.q = e.target.value; cxTable(); clearTimeout(CX.qt); CX.qt = setTimeout(cxFeed, 600); };
// Market caps, 1h/7d changes and 7-day lines: CoinGecko, asked from the visitor's browser (it blocks Cloudflare's shared
// servers, so /api/coins is only the backup). Prices between polls come from the exchanges (docs/coinchart.js).
async function cxBoard() {
  try {
    const r = await fetch("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=100&page=1&sparkline=true&price_change_percentage=1h,24h,7d");
    if (r.ok) return (await r.json()).map(c => ({ s: String(c.symbol || "").toUpperCase(), n: c.name, id: c.id, img: c.image, r: c.market_cap_rank, p: c.current_price,
      h1: c.price_change_percentage_1h_in_currency, d1: c.price_change_percentage_24h_in_currency, d7: c.price_change_percentage_7d_in_currency, mc: c.market_cap, v: c.total_volume,
      hi: c.high_24h, lo: c.low_24h, ath: c.ath_change_percentage, spark: (c.sparkline_in_7d?.price || []).filter((_, i, a) => i % 3 === 0 || i === a.length - 1) }));
  } catch (e) {}
  return fetch("/api/coins").then(r => r.ok ? r.json() : null).then(j => j?.c || null).catch(() => null);
}
async function cxPoll() {
  clearTimeout(CX.timer); CX.timer = setTimeout(cxPoll, 60e3);
  if (document.hidden || !location.protocol.startsWith("http")) return;
  const rows = await cxBoard();
  if (!CX.timer || !rows?.length) return;
  CX.prev = Object.fromEntries(CX.rows.map(c => [c.id, c.p]));
  const old = Object.fromEntries(CX.rows.map(c => [c.id, c]));
  CX.rows = rows.map(c => ({ ...c, spark: c.spark?.length ? c.spark : old[c.id]?.spark || [] }));
  cxLive(CX.q0 || {}, true); CX.board = Date.now();
  cxDraw(); if (!["green", "mom", "fund"].includes(CX.tab)) cxNote(); if (CX.tab === "perp" || CX.tab === "mom") cxPerps(); else if (CX.tab === "fund") { cxPerps(); cxFundLoad(); } else if (CX.tab === "green") cxGreenLoad(); else cxFeed();
}
const cxFeed = () => { if (window.CCX && CX.timer && !PG_KIND) CCX.feed.watch([...CX.rows.filter(c => !isStable(c)), ...(CX.tab === "perp" || CX.tab === "green" || CX.tab === "mom" || CX.tab === "fund" || CX.q ? CX.perp : []), ...cxAll().filter(c => c.x && !isStable(c))].map(c => ({ s: c.s, p: c.p, x: c.x })), q => cxLive(q)); };   // again after each board update: new coins, fresh reference prices
document.addEventListener("visibilitychange", () => { if (!document.hidden && CX.timer && Date.now() - (CX.board || 0) > 60e3) cxPoll(); });
function cxNote() {
  if (CX.tab === "green" || CX.tab === "mom" || CX.tab === "fund") return;
  if (CX.tab === "perp") { $("cx-note").textContent = `All ${CX.perp.length} perpetual futures on Hyperliquid's main exchange, by 24-hour volume. Prices are the mark price, live. Funding is paid every hour: plus means longs pay shorts. The yearly figure assumes this hour's rate stays the same, which it rarely does.`; return; }
  const n = Object.keys(CX.q0 || {}).length, t = new Date(CX.board || Date.parse(D.generated || "") || Date.now());
  $("cx-note").textContent = `The ${cxAll().length.toLocaleString("en-US")} largest coins by market cap. ${n ? `${n} coins update live from Hyperliquid (Coinbase or Gate.io for coins it doesn't list); the rest, plus` : "Prices,"} market caps, volumes and 7-day moves are from CoinGecko. Coins outside the top 100 that no exchange feed covers are refreshed about every 40 minutes. When two coins share a ticker, the larger one is listed. Top 100${CX.board ? " updated " + t.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" }) : ""}.`;
}
// exchange quotes {BTC: {p, d1, hi, lo}} -> rows, and (unless quiet) the numbers on screen
function cxLive(q, quiet) {
  CX.q0 = { ...(CX.q0 || {}), ...q };
  const seen = new Set();
  for (const c of [...cxAll(), ...CX.perp]) { const x = q[c.s], pk = (c.lev ? "p:" : "") + c.s; if (!x || seen.has(pk)) continue; seen.add(pk);
    const was = c.p; c.p = x.p; c.tx = x.tx; if (x.d1 != null) c.d1 = x.d1; if (x.hi) { c.hi = x.hi; c.lo = x.lo; }
    if (quiet) continue;
    const k = CSS.escape(c.s), t = cpt(c);
    document.querySelectorAll(`#view-crypto [data-cxp="${k}"]`).forEach(el => { if (el.textContent === t) return; el.textContent = t; el.classList.remove("fl-up", "fl-dn"); void el.offsetWidth; el.classList.add(c.p >= was ? "fl-up" : "fl-dn"); });
    document.querySelectorAll(`#view-crypto [data-cxc="${k}"]`).forEach(el => { const h = chg(c.d1); if (el.dataset.h !== h) { el.dataset.h = h; el.innerHTML = h; } });
    if (x.hi) document.querySelectorAll(`#view-crypto [data-cxr="${k}"]`).forEach(el => { el.innerHTML = rangeBar(c); });
  }
  if (!quiet) { cxNote(); $("cx-live-at").innerHTML = `<i class="cx-dot"></i>Live · ${new Date().toLocaleTimeString("en-US")}`; }
}
// The live chart's code is loaded only when a crypto page opens (docs/coinchart.js, a static file).
let ccLoading = null;
const ccLoad = () => window.CCX ? Promise.resolve() : ccLoading ||= new Promise((ok, no) => { const sc = document.createElement("script"); sc.src = "/coinchart.js?v=7"; sc.onload = ok;
  sc.onerror = () => { ccLoading = null; no(new Error("load")); }; document.head.appendChild(sc); });
function cxChart() {
  const c = cxAll().find(x => x.s === CX.pick) || CX.perp.find(x => x.s === CX.pick); if (!c || !window.CCX) return;
  CCX.mount($("cx-live"), c.s, { name: c.n, img: c.img, ref: c.lev ? undefined : c.p, id: c.id, fallback: () => { $("cx-live").innerHTML = '<div class="card">No live chart for this coin right now.</div>'; } });
}
// ---- BTC 50-day trend signal: daily closes from Hyperliquid (one request, cached 30 min in this browser) ----
async function cxTrend() {
  const el = $("cx-trend"), KEY = "cc-btc-trend2";
  let bars;
  try {
    const c = JSON.parse(localStorage.getItem(KEY) || "null");
    if (c && Date.now() - c.at < 30 * 60e3) bars = c.bars;
  } catch (e) {}
  if (!bars) {
    try {
      const end = Date.now(), r = await fetch("https://api.hyperliquid.xyz/info", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ type: "candleSnapshot", req: { coin: "BTC", interval: "1d", startTime: end - 400 * 864e5, endTime: end } }) });
      if (!r.ok) throw 0;
      const day = Math.floor(end / 864e5) * 864e5;   // keep completed UTC days only
      bars = (await r.json()).filter(b => b.t < day).map(b => [b.t, +b.c]);
      localStorage.setItem(KEY, JSON.stringify({ at: Date.now(), bars }));
    } catch (e) { return; }   // leave the card hidden
  }
  if (bars.length < 51) return;
  const sma = i => bars.slice(i - 49, i + 1).reduce((a, b) => a + b[1], 0) / 50;
  const n = bars.length - 1, px = bars[n][1], ma = sma(n), on = px > ma;
  let k = n; while (k > 49 && (bars[k][1] > sma(k)) === on) k--;
  const since = k > 49 ? n - k : null, gap = (px / ma - 1) * 100;
  const fmt = v => "$" + Math.round(v).toLocaleString("en-US");
  const d = new Date(bars[n][0]).toLocaleDateString("en-US", { month: "short", day: "numeric", timeZone: "UTC" });
  const rec = (D.evidence?.items || []).find(x => x.id === "btctrend");
  el.className = "cx-trend " + (on ? "on" : "off");
  el.innerHTML = `<div class="ct-main"><span class="ct-k">Bitcoin 50-day trend rule</span><span class="ct-v">${on ? "Above: trend up" : "Below: trend down"}</span></div>
    <div class="ct-nums"><span>Close ${esc(d)}<b>${fmt(px)}</b></span><span>50-day average<b>${fmt(ma)}</b></span>
      <span>Gap<b class="${gap >= 0 ? "up" : "down"}">${gap >= 0 ? "+" : ""}${gap.toFixed(1)}%</b></span>
      <span>${on ? "Above" : "Below"} for<b>${since == null ? "50+ days" : since + (since === 1 ? " day" : " days")}</b></span></div>
    <div class="ct-note">The rule: hold Bitcoin while its daily close is above the 50-day average, hold cash while below.
      ${rec ? `Tested ${esc(rec.n || "")}: <b>${esc(rec.got)}</b> a year vs ${esc(rec.vs)} for holding Bitcoin. ${esc(rec.why)}` : ""} <a href="#evidence/btctrend">See how it was tested</a></div>`;
  el.hidden = false;
}
const cxStart = () => {
  cxTrend(); if (CX.timer) return; cxPoll(); moreCoins().then(() => { if (CX.timer && !PG_KIND) { cxDraw(); cxNote(); cxFeed(); } });
  ccLoad().then(() => { if (!CX.timer || PG_KIND) return; cxChart(); cxFeed(); }, () => {});
}, cxStop = () => { clearTimeout(CX.timer); CX.timer = null; if (window.CCX) { CCX.feed.stop(); CCX.unmount(); } };
cxDraw();
const cfacts = (D.facts || []).filter(f => /^(Crypto|BTC|ETH|SOL|Trending|IBIT|ETHA)/.test(f));
$("cbrief").innerHTML = D.ai_crypto ? briefHTML(D.ai_crypto)
  : (cfacts.length ? `<ul class="facts">${cfacts.map(f => `<li>${esc(f)}</li>`).join("")}</ul>` : `<div class="empty">No crypto data this run.</div>`);
$("cnews").innerHTML = (D.crypto_news || []).map(n => `<li>${esc(n.title)}</li>`).join("")
  || `<li class="empty">No new crypto headlines.</li>`;

// ---------- funds ----------
const FD = D.funds || {};
$("fstrip").innerHTML = (FD.by_category || []).map(c =>
  `<div class="tick"><div class="n">${esc(c.category)}</div><div class="v">${pct(c.d1)}</div><span class="sub">1M ${c.m1 >= 0 ? "+" : ""}${c.m1.toFixed(1)}% · ${c.count} funds</span></div>`).join("");
// yield in %, highlighted at 4%+; Morningstar Overall Rating as stars (the free source only has it for mutual funds)
const fYield = r => r.yield == null ? "–" : `<span style="color:${r.yield >= 4 ? "var(--up)" : "inherit"};font-weight:${r.yield >= 4 ? 600 : 400}">${r.yield.toFixed(2)}%</span>`;
const fStars = r => r.ms ? `<span class="ms-stars" title="Morningstar Overall Rating: ${r.ms} of 5 stars">${"★".repeat(r.ms)}<i>${"★".repeat(5 - r.ms)}</i></span>`
  : `<span class="sub" title="${/^(ETF)$/.test(r.type || "") || !r.type ? "Not available for ETFs from our free data source" : "Not rated"}">–</span>`;
const fCols = [
  {t: "", f: r => spark(r.spark)},
  {k: "symbol", t: "Fund", f: r => `${sym(r.symbol)}<div class="nm" style="max-width:230px">${esc(r.name || "")}</div>` + (r.news
      ? `<a class="why" style="display:block;color:var(--accent);text-decoration:none" hre\u0066="#s/${encodeURIComponent(r.symbol)}">${esc(r.news.title)}</a>` : "")},
  {k: "category", t: "Type", f: r => `<span class="sub">${esc(r.fund_cat || r.category)}</span>`},
  {k: "price", t: "Price", r: 1, f: r => `<span data-lp="${esc(r.symbol)}" >${px2(r.price)}</span>`},
  {k: "d1", t: "1D", r: 1, f: r => `<span data-lc="${esc(r.symbol)}">${pct(r.d1)}</span>`},
  {k: "m1", t: "1M", r: 1, f: r => pct(r.m1)},
  {k: "m3", t: "3M", r: 1, f: r => pct(r.m3)},
  {k: "ytd", t: "YTD", r: 1, f: r => pct(r.ytd)},
  {k: "y1", t: "1Y", r: 1, f: r => pct(r.y1)},
  {k: "expense", t: "Expense ratio", r: 1, f: r => r.expense == null ? "–" : `<span style="color:${r.expense <= 0.1 ? "var(--up)" : r.expense >= 0.6 ? "var(--gold)" : "inherit"}">${(+r.expense).toFixed(2)}%</span>`},
  {k: "aum", t: "Size", r: 1, f: r => r.aum ? usd(r.aum) : "–"},
  {k: "yield", t: "Yield", r: 1, f: fYield},
  {k: "r5", t: "5Y ann.", r: 1, f: r => r.r5 == null ? "–" : pct(r.r5)},
  {k: "ms", t: "Morningstar", r: 1, f: fStars},
];
const fAll = FD.all || [], FF = { d: null };
// a filter looks through every fund, not only the tab's short list; a missing value never matches
function fDraw() {
  const v = i => $(i).value.trim(), q = v("ff-q").toLowerCase(), k = v("ff-k"), e = v("ff-e"), y = v("ff-y"), r5 = v("ff-r"), s = v("ff-s"), on = q || k || e || y || r5 || s;
  const base = (on && FF.d.top ? FF.d.sort([...fAll]) : FF.d.rows()) || [], L = base.filter(r => (!q || (r.symbol + " " + r.name).toLowerCase().includes(q)) && (!k || (r.type || "ETF") === k) && (!e || (r.expense != null && r.expense <= +e)) && (!y || r.yield >= +y) && (!r5 || r.r5 >= +r5) && (!s || r.aum >= +s));
  $("ff-n").textContent = on ? `${L.length} of ${base.length} funds` : ""; table($("ftable"), fCols, L, on ? "No fund matches these filters." : "Fund data not available this run.");
}
const fBy_ = (k, d = -1) => L => L.sort((a, b) => ((a[k] ?? (d < 0 ? -1e9 : 1e9)) - (b[k] ?? (d < 0 ? -1e9 : 1e9))) * d);
tabs($("ftabs"), [
  {label: "Best 1 Month", top: 1, sort: fBy_("m1"), rows: () => FD.best_1m}, {label: "Best 1 Year", top: 1, sort: fBy_("y1"), rows: () => FD.best_1y},
  {label: "Best YTD", top: 1, sort: fBy_("ytd"), rows: () => FD.best_ytd}, {label: "Lowest Cost", top: 1, sort: fBy_("expense", 1), rows: () => FD.lowest_cost},
  {label: "Highest Yield", top: 1, sort: fBy_("yield"), rows: () => FD.top_yield},
  ...(FD.categories || []).map(c => ({label: c, rows: () => fAll.filter(r => r.category === c)})),
], d => { FF.d = d; fDraw(); });
["ff-q", "ff-k", "ff-e", "ff-y", "ff-r", "ff-s"].forEach(i => $(i).addEventListener("input", fDraw));
$("fnews").innerHTML = fAll.filter(r => r.news).map(r =>
  `<li><a hre\u0066="#s/${encodeURIComponent(r.symbol)}"><b>${esc(r.symbol)}</b> ${pct(r.d1)} ${esc(r.news.title)}</a></li>`).join("") || `<li class="empty">No fund news today.</li>`;

const allCoinsEarly = {};
for (const c of ((D.crypto || {}).coins || [])) allCoinsEarly[c.symbol] ||= c;
// ---------- Capital Circuit charts (our own; data from /api/chart, a Cloudflare Pages Function) ----------
// iv = candle sizes offered on each range (first = label, second = Yahoo interval); def = the default. span = days shown
// (the extra history in r is there so moving averages start filled in).
const RANGES = {"1D": {r: "1d", def: "15m", iv: [["1m", "1m"], ["5m", "5m"], ["15m", "15m"], ["30m", "30m"], ["1h", "60m"]]},
                "5D": {r: "5d", def: "30m", iv: [["5m", "5m"], ["15m", "15m"], ["30m", "30m"], ["1h", "60m"]]},
                "1M": {r: "3mo", span: 31, def: "1d", iv: [["1h", "60m"], ["Day", "1d"]]},
                "6M": {r: "1y", span: 183, def: "1d", iv: [["Day", "1d"], ["Week", "1wk"]]},
                "1Y": {r: "2y", span: 366, def: "1d", iv: [["Day", "1d"], ["Week", "1wk"]]},
                "5Y": {r: "5y", def: "1wk", iv: [["Week", "1wk"], ["Month", "1mo"]]}};
const IVL = {"1m": "1-min", "2m": "2-min", "5m": "5-min", "15m": "15-min", "30m": "30-min", "60m": "1-hour", "1d": "daily", "1wk": "weekly", "1mo": "monthly"};
// first bar inside the range's window (by time, so it works for any candle size)
const startIdx = d => { const sp = RANGES[CH.range].span, N = d.t.length; if (!sp || N < 2) return 0;
  const cut = d.t[N - 1] - sp * 86400; let i = 0; while (i < N - 2 && d.t[i] < cut) i++; return i; };
const chartCache = {};
const LIVE = {"1d": 60e3, "5d": 60e3};   // intraday data re-fetched this often while visible
// coins: two years of daily prices come from Hyperliquid (Gate.io for coins it doesn't list), like the chart; Yahoo when it has under a year of history or neither lists the coin
const coinHist = async s => { const b = s.replace(/-USD$/, ""), c = allCoins[b] || (PERP[b] && { name: PERP[b].n, price: PERP[b].p }); if (b === s || !c) return null;
  try { await ccLoad(); const d = await CCX.hist(b, c.price, 730); return d && d.t.length >= 20 ? { ...d, short: d.t.length < 366 && d.meta.exchange !== "Gate.io", meta: { ...d.meta, name: c.name } } : null; } catch (e) { return null; } };
const getChart = (s, r, fresh, iv) => { if (r === "2y" && !iv && !fresh && s.endsWith("-USD")) return chartCache[s + "|hl"] ||= coinHist(s).then(d => !d ? getYahoo(s, r, fresh, iv) : !d.short ? d : getYahoo(s, r, fresh, iv).catch(() => d)).catch(e => { chartCache[s + "|hl"] = null; throw e; });
  return getYahoo(s, r, fresh, iv); };
const getYahoo = (s, r, fresh, iv) => { const k = s + "|" + r + "|" + (iv || "");
  return (fresh ? chartCache[k] = null : 0, chartCache[k] ||= fetch(`/api/chart?s=${encodeURIComponent(s)}&r=${r}${iv ? "&i=" + iv : ""}`)
  .then(x => x.ok ? x.json() : Promise.reject(new Error(String(x.status)))).catch(e => { chartCache[k] = null; throw e; })); };
const sma = (a, n) => { const o = Array(a.length).fill(null); let s = 0;
  for (let i = 0; i < a.length; i++) { s += a[i]; if (i >= n) s -= a[i - n]; if (i >= n - 1) o[i] = s / n; } return o; };
const ema = (a, n) => { const k = 2 / (n + 1); let e = null; return a.map(v => e = e == null ? v : v * k + e * (1 - k)); };
function rsi(c, n = 14) {
  const o = Array(c.length).fill(null); let g = 0, l = 0;
  for (let i = 1; i < c.length; i++) {
    const d = c[i] - c[i - 1], up = Math.max(d, 0), dn = Math.max(-d, 0);
    if (i <= n) { g += up; l += dn; if (i === n) { g /= n; l /= n; o[i] = l === 0 ? 100 : 100 - 100 / (1 + g / l); } }
    else { g = (g * (n - 1) + up) / n; l = (l * (n - 1) + dn) / n; o[i] = l === 0 ? 100 : 100 - 100 / (1 + g / l); }
  }
  return o;
}
const fmtP = v => v == null ? "–" : v >= 1000 ? (+v).toLocaleString(undefined, {maximumFractionDigits: 2})
  : v >= 1 ? (+v).toFixed(2) : (+v).toPrecision(4);
const fmtV = v => !v ? "–" : v >= 1e9 ? (v / 1e9).toFixed(2) + "B" : v >= 1e6 ? (v / 1e6).toFixed(2) + "M" : v >= 1e3 ? (v / 1e3).toFixed(1) + "K" : v;
function fmtT(t, intra, wk) {
  const d = new Date(t * 1000);
  if (intra) return d.toLocaleString("en-US", {month: "short", day: "numeric", hour: "numeric", minute: "2-digit", timeZone: "America/New_York"});
  return d.toLocaleDateString("en-US", wk ? {month: "short", year: "2-digit"} : {month: "short", day: "numeric", year: "2-digit"});
}

const CH = {sym: null, label: null, range: "1D", type: "candle",
  ind: {sma20: false, sma50: true, sma200: true, ema9: false, ema21: false, ema50: false, vwap: true, vol: true, rsi: false, bb: false, macd: false}, tool: null, p0: null};
try { Object.assign(CH.ind, JSON.parse(localStorage.getItem("cc-chart-ind-v1") || "{}")); } catch (e) {}
// chosen candle size per range, remembered in the browser
CH.iv = {}; try { CH.iv = JSON.parse(localStorage.getItem("cc-chart-iv-v1") || "{}") || {}; } catch (e) {}
const curIv = () => { const R = RANGES[CH.range], v = CH.iv[CH.range]; return R.iv.some(x => x[1] === v) ? v : R.def; };
// overlay lines: label, color, dash, explanation (shown as the button tooltip)
const LINES = {
  sma20: ["MA20", "#f5b942", "", "Simple 20-period moving average"],
  sma50: ["MA50", "#60a5fa", "", "Simple 50-period moving average"],
  sma200: ["MA200", "#c084fc", "", "Simple 200-period moving average"],
  ema9: ["EMA9", "#06b6d4", "", "Exponential 9-period moving average: reacts fastest, used for short-term trend"],
  ema21: ["EMA21", "#f97316", "", "Exponential 21-period moving average: common pullback level for swing traders"],
  ema50: ["EMA50", "#ec4899", "", "Exponential 50-period moving average"],
  vwap: ["VWAP", "#d4a017", "6 4", "Volume-weighted average price for each regular session (9:30-4:00 ET), reset every day. Intraday charts only (1D, 5D)"],
};
const emaLine = (a, n) => { const e = ema(a, n); return e.map((v, i) => i < n - 1 ? null : v); };
// VWAP per regular session: running sum of typical price x volume / running volume; null outside regular hours
function vwapLine(d) {
  const o = Array(d.c.length).fill(null); if (!d.reg || !d.reg.length) return o;
  for (const [a, b] of d.reg) { let pv = 0, vv = 0;
    for (let i = 0; i < d.c.length; i++) { if (d.t[i] < a || d.t[i] >= b) continue;
      const v = d.v[i] || 0, tp = ((d.h[i] ?? d.c[i]) + (d.l[i] ?? d.c[i]) + d.c[i]) / 3;
      pv += tp * v; vv += v; o[i] = vv > 0 ? pv / vv : tp; } }
  return o;
}

function chartToolbar() {
  const b = (grp, k, lab, on) => `<button data-g="${grp}" data-k="${k}" class="${on ? "on" : ""}">${lab}</button>`;
  return `<div class="ctb">
    <div class="tabs" style="margin:0">${Object.keys(RANGES).map(k => b("r", k, k, CH.range === k)).join("")}</div>
    <div class="tabs" style="margin:0" title="Candle size"><span class="sub" style="align-self:center;margin-right:2px">Candle</span>${RANGES[CH.range].iv.map(([lab, v]) => b("v", v, lab, curIv() === v)).join("")}</div>
    <div class="tabs" style="margin:0">${b("t", "candle", "Candles", CH.type === "candle")}${b("t", "line", "Line", CH.type === "line")}</div>
    <div class="tabs" style="margin:0">${Object.entries(LINES).filter(([k]) => k !== "vwap" || RANGES[CH.range].r === "1d" || RANGES[CH.range].r === "5d")
      .map(([k, [lab, col, , tip]]) => `<button data-g="i" data-k="${k}" class="${CH.ind[k] ? "on" : ""}" title="${esc(tip)}"><i class="lsw" style="background:${col}"></i>${lab}</button>`).join("")}${b("i", "vol", "Volume", CH.ind.vol)}${b("i", "rsi", "RSI", CH.ind.rsi)}<button data-g="i" data-k="macd" class="${CH.ind.macd ? "on" : ""}" title="MACD (12, 26, 9): the gap between two averages, with its signal line">MACD</button><button data-g="i" data-k="bb" class="${CH.ind.bb ? "on" : ""}" title="Bollinger Bands: 20-period average plus and minus two standard deviations">Bollinger</button></div>
    <div class="tabs" style="margin:0"><span class="sub" style="align-self:center;margin-right:2px">Draw</span><button data-g="d" data-k="l" class="${CH.tool === "l" ? "on" : ""}" title="Click two points">Trend line</button><button data-g="d" data-k="h" class="${CH.tool === "h" ? "on" : ""}" title="Click a price">Price level</button><button data-g="d" data-k="x" class="${CH.tool === "x" ? "on" : ""}" title="Click a drawing to remove it">Erase</button></div>
  </div>`;
}

// Between data refreshes the newest candle follows the live quote; daily candles take the exchange's open, high, low and volume.
function liveBar(d) {
  const q = LQ.data[CH.sym]; if (!d || !q?.time || PG_KIND === "c" || q.tz !== "America/New_York" || /=/.test(CH.sym)) return false;
  const L = d.t.length - 1, intra = /m$/.test(d.i); if (L < 1) return false;
  const put = p => { const was = d.c[L] + "|" + d.h[L] + "|" + d.l[L]; d.c[L] = p; d.h[L] = Math.max(d.h[L] ?? p, p); d.l[L] = Math.min(d.l[L] ?? p, p); return was !== d.c[L] + "|" + d.h[L] + "|" + d.l[L]; };
  if (intra) {
    const x = extQ(q), p = x ? x.price : q.price, t = x ? x.time : q.time, sec = parseInt(d.i) * 60;
    if (p == null || (!x && q.state !== "REGULAR") || t < d.t[L]) return false;
    const st = d.t[L] % 60 ? d.t[L - 1] + sec * Math.floor((d.t[L] - d.t[L - 1]) / sec) : d.t[L];   // the newest bar is sometimes stamped with the last trade's time
    if (t < st + sec) return put(p);
    if (t - st > 4 * 3600) return false;
    d.t.push(st + sec * Math.floor((t - st) / sec)); for (const k of "ohlc") d[k].push(p); d.v.push(0); return true;
  }
  if (q.price == null) return false;
  if (d.i !== "1d") return q.time >= d.t[L] && q.time - d.t[L] < (d.i === "1wk" ? 7 : 28) * 86400 ? put(q.price) : false;
  const day = t => new Date(t * 1000).toLocaleDateString("en-CA", { timeZone: "America/New_York" }), a = day(d.t[L]), b = day(q.time);
  if (b < a || q.open == null || q.high == null || q.low == null) return false;
  if (b > a) { d.t.push(q.time); for (const k of "ohlcv") d[k].push(null); }
  const n = d.t.length - 1, was = d.c[n]; d.o[n] = q.open; d.h[n] = Math.max(q.high, q.price); d.l[n] = Math.min(q.low, q.price); d.c[n] = q.price; d.v[n] = q.vol ?? d.v[n]; return was !== q.price;
}
// every new quote: the header, and the chart unless the pointer is reading it
function liveDraw() { const box = $("ch-box"); if (box && CH.d && liveBar(CH.d) && !box.matches(":hover")) drawChart(box, CH.d); else drawHead(); }
let liveTimer = null;
function scheduleLive() {
  clearTimeout(liveTimer);
  const r = RANGES[CH.range].r;
  if (!LIVE[r] || !CH.sym) return;
  liveTimer = setTimeout(async () => {
    const sym = CH.sym;
    if (document.hidden) return scheduleLive();
    const iv = curIv();
    try { const d = await getChart(sym, r, true, iv); if (sym === CH.sym && RANGES[CH.range].r === r && curIv() === iv && $("ch-box")) { liveBar(d); drawChart($("ch-box"), d); } } catch (e) {}
    scheduleLive();
  }, LIVE[r]);
}
async function loadChart() {
  const host = $("pg-chart");
  host.innerHTML = `<div class="chd" id="ch-head"></div>${chartToolbar()}<div class="chbox" id="ch-box"><div class="empty">Loading chart…</div></div>`;
  host.querySelectorAll(".ctb button").forEach(btn => btn.onclick = () => {
    const g = btn.dataset.g, k = btn.dataset.k;
    if (g === "r") CH.range = k; else if (g === "t") CH.type = k;
    else if (g === "v") { CH.iv[CH.range] = k; try { localStorage.setItem("cc-chart-iv-v1", JSON.stringify(CH.iv)); } catch (e) {} }
    else if (g === "d") { CH.tool = CH.tool === k ? null : k; CH.p0 = null; host.querySelectorAll('[data-g="d"]').forEach(x => x.classList.toggle("on", x.dataset.k === CH.tool)); if (CH.d) drawChart($("ch-box"), CH.d); return; }
    else { CH.ind[k] = !CH.ind[k]; try { localStorage.setItem("cc-chart-ind-v1", JSON.stringify(CH.ind)); } catch (e) {} }
    loadChart();
  });
  const sym = CH.sym;
  try {
    const d = await getChart(sym, RANGES[CH.range].r, false, curIv());
    if (sym !== CH.sym) return;
    liveBar(d); drawChart($("ch-box"), d);
    scheduleLive();
  } catch (e) {
    const fb = (allStocks[CH.label] || allCoins[CH.label] || {}).spark;
    $("ch-box").innerHTML = `<div class="empty">Live chart unavailable here${location.hostname.endsWith("github.io") ? "" : " right now"}.
      ${fb ? "Showing the last 30 days:" : ""}</div>` + (fb ? `<div style="padding:0 12px 12px">${spark(fb).replace('width="90" height="26"', 'width="100%" height="160" viewBox="0 0 90 26" preserveAspectRatio="none"')}</div>` : "");
  }
}

// how old a quote can be, in the feed's own words: "Nasdaq Real Time Price", "Delayed Quote" + minutes
const qDelay = q => !q || PG_KIND === "c" ? "" : q.dly > 0 ? `, delayed ${q.dly} min` : /real.?time/i.test(q.src || "") ? ", real-time quote" : q.src ? ", may be delayed up to 15 min" : "";
// header: live price (quote feed), change, market state and pre-market / after-hours price
function drawHead() {
  const d = CH.d, el = $("ch-head"); if (!d || !el) return;
  const N = d.c.length, n0 = startIdx(d);
  const q = LQ.data[CH.sym], reg = d.reg && d.reg.length;
  const lastReg = reg ? (() => { for (let i = N - 1; i >= 0; i--) if (d.reg.some(([a, b]) => d.t[i] >= a && d.t[i] < b)) return d.c[i]; return d.c[N - 1]; })() : d.c[N - 1];
  const px = q?.price ?? d.meta?.price ?? lastReg;
  const chg = CH.range === "1D" ? (q?.pct ?? (d.meta?.prevClose ? (px / d.meta.prevClose - 1) * 100 : null)) : (px / d.c[n0] - 1) * 100;
  const x = extQ(q), st = stateLabel(q);
  el.innerHTML = `<span class="big">${fmtP(px)}</span> <span class="sub">${esc(d.meta?.currency || "")}</span>
    ${pct(chg)} <span class="sub">${CH.range === "1D" ? "today" : "over " + CH.range}</span>
    ${st ? `<span class="mstate ${st.c}">${st.t}</span>` : ""}
    <span class="sub" style="margin-left:auto">${IVL[d.i] || esc(d.i)} candles · price ${q?.state === "REGULAR" ? "at" : "from"} ${etTime(q?.time || d.meta?.time) || "–"}${qDelay(q)}</span>
    ${x ? `<div class="exth"><span class="ext-l">${x.label}</span> <b>${fmtP(x.price)}</b> <span class="${x.pct >= 0 ? "up" : "down"}">${x.chg != null ? (x.chg >= 0 ? "+" : "−") + Math.abs(x.chg).toFixed(2) + " " : ""}(${sgn(x.pct)})</span> <span class="sub">· ${etTime(x.time)}</span></div>` : ""}`;
}

// the visitor's own lines, per ticker, kept in this browser: {k:"h",p} = price level, {k:"l",a:[time,price],b:[time,price]} = trend line
const DRAW_KEY = "cc-draw-v1", draws = () => { try { return JSON.parse(localStorage.getItem(DRAW_KEY)) || {}; } catch (e) { return {}; } };
function drawSave(L) { const A = draws(); if (L.length) A[CH.sym] = L.slice(-40); else delete A[CH.sym]; try { localStorage.setItem(DRAW_KEY, JSON.stringify(A)); } catch (e) {} }
function boll(c, n = 20, k = 2) { const m = sma(c, n); return m.map((a, i) => { if (a == null) return null; let v = 0; for (let j = i - n + 1; j <= i; j++) v += (c[j] - a) ** 2; const sd = Math.sqrt(v / n); return [a - k * sd, a, a + k * sd]; }); }
function drawChart(box, d) {
  const N = d.c.length;
  if (N < 2) { box.innerHTML = `<div class="empty">Not enough data.</div>`; return; }
  const n0 = startIdx(d), n = N - n0;
  const intra = d.i.endsWith("m"), wk = d.i === "1wk" || d.i === "1mo";
  const S = {sma20: sma(d.c, 20), sma50: sma(d.c, 50), sma200: sma(d.c, 200), ema9: emaLine(d.c, 9), ema21: emaLine(d.c, 21), ema50: emaLine(d.c, 50),
    vwap: intra && /^(1d|5d)$/.test(RANGES[CH.range].r) ? vwapLine(d) : null}, R = rsi(d.c);
  const ON = Object.keys(LINES).filter(k => CH.ind[k] && S[k]);
  const W = Math.max(320, box.clientWidth || 800), PR = 64, PH = 330, RSIH = CH.ind.rsi ? 110 : 0, MH = CH.ind.macd ? 110 : 0, XH = 22, MT = PH + (RSIH ? RSIH + 12 : 0) + 12;
  const H = PH + (RSIH ? RSIH + 12 : 0) + (MH ? MH + 12 : 0) + XH, BB = CH.ind.bb ? boll(d.c) : null;
  const e12 = ema(d.c, 12), e26 = ema(d.c, 26), MC = e12.map((v, i) => v - e26[i]), MS = ema(MC, 9);
  let lo = Infinity, hi = -Infinity;
  for (let i = n0; i < N; i++) {
    lo = Math.min(lo, CH.type === "candle" ? d.l[i] ?? d.c[i] : d.c[i]); hi = Math.max(hi, CH.type === "candle" ? d.h[i] ?? d.c[i] : d.c[i]);
    for (const k of ON) if (S[k][i] != null) { lo = Math.min(lo, S[k][i]); hi = Math.max(hi, S[k][i]); }
    if (BB && BB[i]) { lo = Math.min(lo, BB[i][0]); hi = Math.max(hi, BB[i][2]); }
  }
  const pad = (hi - lo) * 0.06 || hi * 0.01; lo -= pad; hi += pad;
  const cw = (W - PR) / n, X = i => (i - n0 + 0.5) * cw, Y = v => 8 + (hi - v) / (hi - lo) * (PH - 16);
  const up = d.c[N - 1] >= (intra && CH.range === "1D" && d.meta?.prevClose ? d.meta.prevClose : d.c[n0]);
  const col = up ? "var(--up)" : "var(--down)";
  let g = "";
  // grid + price labels
  const gr = (hi - lo) / 5, ge = 10 ** Math.floor(Math.log10(gr)), gs = [1, 2, 2.5, 5, 10].map(m => m * ge).find(m => m >= gr), gd = Math.max(0, Math.min(10, -Math.floor(Math.log10(gs) + 1e-9) + (Math.abs(gs / ge - 2.5) < .01 ? 1 : 0)));
  for (let v = Math.ceil(lo / gs) * gs; v < hi; v += gs) {
    const y = Y(v);
    g += `<line x1="0" x2="${W - PR}" y1="${y}" y2="${y}" style="stroke:var(--line)"/>` + (Math.abs(y - Y(d.c[N - 1])) < 14 ? "" : `<text x="${W - PR + 6}" y="${y + 4}" class="axl">${v.toLocaleString("en-US", { minimumFractionDigits: gd, maximumFractionDigits: gd })}</text>`);
  }
  // time labels
  const step = Math.max(1, Math.round(n / 6));
  for (let i = n0; i < N; i += step * (W < 520 && intra ? 2 : 1)) if (X(i) > 46 && X(i) < W - PR - 30) g += `<text x="${X(i)}" y="${H - 6}" class="axl" text-anchor="middle">${fmtT(d.t[i], intra, wk)}</text>`;
  // pre-market / after-hours bars sit on a shaded background
  const inReg = i => d.reg.some(([a, b]) => d.t[i] >= a && d.t[i] < b);
  const hasExt = intra && d.reg && d.reg.length && d.t.filter((t, i) => i >= n0 && !inReg(i)).length > 2;
  if (hasExt) for (let i = n0; i < N;) { if (inReg(i)) { i++; continue; } let j = i; while (j < N && !inReg(j)) j++;
    g += `<rect x="${X(i) - cw / 2}" y="0" width="${(j - i) * cw}" height="${PH}" fill="rgba(140,160,200,.07)"/>`; i = j; }
  // volume
  if (CH.ind.vol) {
    let mv = 0; for (let i = n0; i < N; i++) mv = Math.max(mv, d.v[i] || 0);
    if (mv > 0) for (let i = n0; i < N; i++) {
      const h = (d.v[i] || 0) / mv * 60;
      g += `<rect x="${X(i) - cw * 0.4}" y="${PH - h}" width="${Math.max(1, cw * 0.8)}" height="${h}" fill="${d.c[i] >= d.o[i] ? "var(--up)" : "var(--down)"}" opacity=".22"/>`;
    }
  }
  // price
  if (CH.type === "candle") {
    for (let i = n0; i < N; i++) {
      const o = d.o[i] ?? d.c[i], c = d.c[i], h = d.h[i] ?? c, l = d.l[i] ?? c, cc = c >= o ? "var(--up)" : "var(--down)";
      const bw = Math.max(1, cw * 0.62), top = Y(Math.max(o, c)), bh = Math.max(1, Math.abs(Y(o) - Y(c)));
      g += `<line x1="${X(i)}" x2="${X(i)}" y1="${Y(h)}" y2="${Y(l)}" stroke="${cc}" stroke-width="1"/>
            <rect x="${X(i) - bw / 2}" y="${top}" width="${bw}" height="${bh}" fill="${cc}"/>`;
    }
  } else {
    let p = ""; for (let i = n0; i < N; i++) p += `${i === n0 ? "M" : "L"}${X(i).toFixed(1)},${Y(d.c[i]).toFixed(1)}`;
    g += `<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${col}" stop-opacity=".28"/><stop offset="1" stop-color="${col}" stop-opacity="0"/></linearGradient></defs>
          <path d="${p}L${X(N - 1)},${PH}L${X(n0)},${PH}Z" fill="url(#ar)"/><path d="${p}" fill="none" stroke="${col}" stroke-width="2"/>`;
  }
  if (BB) { const L = j => { let p = ""; for (let i = n0; i < N; i++) if (BB[i]) p += `${p ? "L" : "M"}${X(i).toFixed(1)},${Y(BB[i][j]).toFixed(1)}`; return p; }, up = L(2), dn = L(0);
    if (up) { const back = dn.slice(1).split("L").reverse().join("L"); g += `<path d="${up}L${back}Z" fill="#8fa3bf" opacity=".07"/>` + [up, dn].map(p => `<path d="${p}" fill="none" stroke="#8fa3bf" stroke-width="1.1"/>`).join("") + `<path d="${L(1)}" fill="none" stroke="#8fa3bf" stroke-width="1" stroke-dasharray="3 3" opacity=".7"/>`; } }
  // moving averages
  for (const k of ON) {
    let p = "", pen = false;
    for (let i = n0; i < N; i++) { const v = S[k][i]; if (v == null) { pen = false; continue; } p += `${pen ? "L" : "M"}${X(i).toFixed(1)},${Y(v).toFixed(1)}`; pen = true; }
    const [, col, dash] = LINES[k];
    if (p) g += `<path d="${p}" fill="none" stroke="${col}" stroke-width="${k === "vwap" ? 1.8 : 1.4}"${dash ? ` stroke-dasharray="${dash}"` : ""} opacity=".95"/>`;
  }
  // RSI pane
  if (RSIH) {
    const top = PH + 12, YR = v => top + (100 - v) / 100 * RSIH;
    g += `<rect x="0" y="${YR(70)}" width="${W - PR}" height="${YR(30) - YR(70)}" fill="rgba(96,165,250,.06)"/>
          <line x1="0" x2="${W - PR}" y1="${YR(70)}" y2="${YR(70)}" stroke="rgba(239,68,68,.35)" stroke-dasharray="3 3"/>
          <line x1="0" x2="${W - PR}" y1="${YR(30)}" y2="${YR(30)}" stroke="rgba(34,197,94,.35)" stroke-dasharray="3 3"/>
          <text x="${W - PR + 6}" y="${YR(70) + 4}" class="axl">70</text><text x="${W - PR + 6}" y="${YR(30) + 4}" class="axl">30</text>
          <text x="4" y="${top + 12}" class="axl">RSI 14</text>`;
    let p = "", pen = false;
    for (let i = n0; i < N; i++) { if (R[i] == null) continue; p += `${pen ? "L" : "M"}${X(i).toFixed(1)},${YR(R[i]).toFixed(1)}`; pen = true; }
    g += `<path d="${p}" fill="none" stroke="#c084fc" stroke-width="1.4"/>`;
  }
  if (MH) { let mx = 0; for (let i = n0; i < N; i++) if (i >= 33) mx = Math.max(mx, Math.abs(MC[i]), Math.abs(MS[i]), Math.abs(MC[i] - MS[i])); mx = mx || 1;
    const YM = v => MT + MH / 2 - v / mx * (MH / 2 - 4), ln = (a, c) => { let p = ""; for (let i = n0; i < N; i++) if (i >= 33) p += `${p ? "L" : "M"}${X(i).toFixed(1)},${YM(a[i]).toFixed(1)}`; return p && `<path d="${p}" fill="none" stroke="${c}" stroke-width="1.4"/>`; };
    for (let i = n0; i < N; i++) if (i >= 33) { const v = MC[i] - MS[i], y = YM(Math.max(v, 0)); g += `<rect x="${X(i) - cw * .35}" y="${y}" width="${Math.max(1, cw * .7)}" height="${Math.max(.5, Math.abs(YM(v) - YM(0)))}" fill="${v >= 0 ? "var(--up)" : "var(--down)"}" opacity=".35"/>`; }
    g += `<line x1="0" x2="${W - PR}" y1="${YM(0)}" y2="${YM(0)}" style="stroke:var(--line)"/><text x="4" y="${MT + 12}" class="axl">MACD 12, 26, 9</text><text x="${W - PR + 6}" y="${YM(0) + 4}" class="axl">0</text>` + ln(MC, "#60a5fa") + ln(MS, "#f5b942"); }
  // the visitor's drawings; a time between or beyond the candles is placed by the candle spacing
  const DR = draws()[CH.sym] || [], gap = (d.t[N - 1] - d.t[n0]) / Math.max(1, N - 1 - n0) || 1;
  const XT = t => { if (t >= d.t[N - 1]) return X(N - 1 + (t - d.t[N - 1]) / gap); if (t <= d.t[0]) return X((t - d.t[0]) / gap); let a = 0, b = N - 1; while (b - a > 1) { const m = (a + b) >> 1; d.t[m] <= t ? a = m : b = m; } return X(a + (t - d.t[a]) / (d.t[b] - d.t[a])); };
  g += `<clipPath id="ch-clip"><rect x="0" y="0" width="${W - PR}" height="${PH}"/></clipPath><g clip-path="url(#ch-clip)" id="ch-draw">` + DR.map(o => o.k === "h" ? `<line x1="0" x2="${W - PR}" y1="${Y(o.p)}" y2="${Y(o.p)}" style="stroke:var(--strong)" stroke-width="1.2"/><text x="6" y="${Y(o.p) - 5}" class="axl">${fmtP(o.p)}</text>`
    : `<line x1="${XT(o.a[0])}" y1="${Y(o.a[1])}" x2="${XT(o.b[0])}" y2="${Y(o.b[1])}" style="stroke:var(--strong)" stroke-width="1.4"/>`).join("") + `<line id="ch-new" style="stroke:var(--strong);display:none" stroke-width="1.4" stroke-dasharray="4 3"/></g>`;
  // last price tag
  const ly = Y(d.c[N - 1]);
  g += `<line x1="0" x2="${W - PR}" y1="${ly}" y2="${ly}" stroke="${col}" stroke-dasharray="2 3" opacity=".6"/>
        <rect x="${W - PR + 2}" y="${ly - 9}" width="${PR - 4}" height="18" rx="4" fill="${col}"/><text x="${W - PR + 6}" y="${ly + 4}" class="axl" fill="#fff" style="fill:#fff;font-weight:700">${fmtP(d.c[N - 1])}</text>`;
  // crosshair
  g += `<g id="cx" style="display:none"><line id="cxv" y1="0" y2="${H - XH}" style="stroke:var(--muted)" stroke-dasharray="3 3"/>
        <line id="cxh" x1="0" x2="${W - PR}" style="stroke:var(--muted)" stroke-dasharray="3 3"/></g>
        <rect id="cxa" x="0" y="0" width="${W - PR}" height="${H - XH}" fill="transparent" style="touch-action:pan-y"/>`;
  box.innerHTML = `<div style="position:relative"><svg width="${W}" height="${H}" style="display:block">${g}</svg><div class="tip" id="cxt"></div></div>
    <div class="sub" style="padding:4px 10px 10px">${ON.map(k => { const last = [...S[k]].reverse().find(v => v != null); return `<span style="color:${LINES[k][1]}">━ ${LINES[k][0]}</span>${last != null ? ` <b class="lv">${fmtP(last)}</b>` : ""}`; }).join(" · ")}${hasExt && d.t.some((t, i) => i >= n0 && !inReg(i)) ? `${ON.length ? " · " : ""}<span><i class="extsw"></i>Shaded: pre-market &amp; after hours</span>` : ""}</div>`;

  CH.d = d; drawHead();

  const area = box.querySelector("#cxa"), cx = box.querySelector("#cx"), tip = box.querySelector("#cxt");
  const move = ev => {
    const r = area.getBoundingClientRect(), x = ev.clientX - r.left;
    const i = Math.min(N - 1, Math.max(n0, Math.floor(x / cw) + n0));
    cx.style.display = ""; box.querySelector("#cxv").setAttribute("x1", X(i)); box.querySelector("#cxv").setAttribute("x2", X(i));
    const yy = Y(d.c[i]); box.querySelector("#cxh").setAttribute("y1", yy); box.querySelector("#cxh").setAttribute("y2", yy);
    const ch = i > 0 ? (d.c[i] / d.c[i - 1] - 1) * 100 : 0;
    tip.innerHTML = `<b>${fmtT(d.t[i], intra, wk)}</b><br>O ${fmtP(d.o[i])} H ${fmtP(d.h[i])}<br>L ${fmtP(d.l[i])} C <b>${fmtP(d.c[i])}</b> ${pct(ch)}<br>Vol ${fmtV(d.v[i])}${R[i] != null && CH.ind.rsi ? ` · RSI ${R[i].toFixed(0)}` : ""}${MH && i >= 33 ? `<br>MACD ${MC[i].toFixed(2)}, signal ${MS[i].toFixed(2)}` : ""}${BB && BB[i] ? `<br>Bands ${fmtP(BB[i][0])} – ${fmtP(BB[i][2])}` : ""}${ON.filter(k => S[k][i] != null).map(k => `<br><span style="color:${LINES[k][1]}">${LINES[k][0]}</span> ${fmtP(S[k][i])}`).join("")}`;
    tip.style.display = "block"; tip.style.left = (X(i) > (W - PR) / 2 ? X(i) - 190 : X(i) + 12) + "px"; tip.style.top = "8px";
  };
  const at = ev => { const r = area.getBoundingClientRect(), x = ev.clientX - r.left, y = ev.clientY - r.top, f = x / cw - .5 + n0, a = Math.max(0, Math.min(N - 1, Math.floor(f))), b = Math.min(N - 1, a + 1);
    return { x, y, t: f >= N - 1 ? d.t[N - 1] + (f - N + 1) * gap : d.t[a] + (f - a) * (d.t[b] - d.t[a] || gap), p: hi - (y - 8) / (PH - 16) * (hi - lo) }; };
  if (CH.tool) { area.style.cursor = "crosshair"; area.style.touchAction = "none"; }
  const tool = ev => { const q = at(ev); if (q.y > PH) return; const L = draws()[CH.sym] || [];
    if (CH.tool === "h") L.push({ k: "h", p: +q.p.toPrecision(6) });
    else if (CH.tool === "l") { if (!CH.p0) { CH.p0 = [Math.round(q.t), +q.p.toPrecision(6)]; return; } L.push({ k: "l", a: CH.p0, b: [Math.round(q.t), +q.p.toPrecision(6)] }); CH.p0 = null; }
    else { const dist = o => { if (o.k === "h") return Math.abs(Y(o.p) - q.y); const x1 = XT(o.a[0]), y1 = Y(o.a[1]), x2 = XT(o.b[0]), y2 = Y(o.b[1]), u = Math.max(0, Math.min(1, ((q.x - x1) * (x2 - x1) + (q.y - y1) * (y2 - y1)) / ((x2 - x1) ** 2 + (y2 - y1) ** 2 || 1))); return Math.hypot(q.x - x1 - u * (x2 - x1), q.y - y1 - u * (y2 - y1)); };
      const i = L.map(dist).reduce((b, v, i, a) => v < (a[b] ?? Infinity) ? i : b, -1); if (i < 0 || dist(L[i]) > 14) return; L.splice(i, 1); }
    drawSave(L); drawChart(box, d); };
  area.addEventListener("pointermove", ev => { move(ev); if (CH.tool === "l" && CH.p0) { const q = at(ev), l = box.querySelector("#ch-new"); l.style.display = ""; l.setAttribute("x1", XT(CH.p0[0])); l.setAttribute("y1", Y(CH.p0[1])); l.setAttribute("x2", q.x); l.setAttribute("y2", q.y); } });
  area.addEventListener("pointerdown", ev => { move(ev); if (CH.tool) tool(ev); });
  area.addEventListener("pointerleave", () => { cx.style.display = "none"; tip.style.display = "none"; });
}

// key stats + our own technical snapshot (from 2 years of daily data)
async function loadStats() {
  const sym = CH.sym;
  $("pg-stats").innerHTML = `<div class="empty">Loading…</div>`; $("pg-tech").innerHTML = `<div class="empty">Loading…</div>`;
  let d;
  try { d = await getChart(sym, "2y"); } catch (e) {
    if (sym !== CH.sym) return;
    const b = sym.replace(/-USD$/, ""), pp = PERP[b], cc = allCoins[b], fr = (D.fscreen || []).find(x => x.s === sym), px = cc?.price ?? pp?.p ?? fr?.p, kv = [["Price", px != null ? fmtP(px) : null], ["Change today", (cc?.d1 ?? fr?.d1) != null ? pct(cc?.d1 ?? fr.d1) : null], ["Volume (24h)", cc?.volume ? fmtV(cc.volume) : null], ["Market value", cc?.mcap ? fmtV(cc.mcap) : null]].filter(x => x[1]);
    $("pg-stats").innerHTML = kv.length ? `<div class="kv">${kv.map(([k, v]) => `<b>${k}</b><span>${v}</span>`).join("")}</div>` : `<div class="empty">Price history didn't load. <a href="#" onclick="loadStats();return false">Try again</a></div>`;
    $("pg-tech").innerHTML = `<div class="empty">Needs daily price history, which isn't available for this symbol right now. <a href="#" onclick="loadStats();return false">Try again</a></div>`; return;
  }
  if (sym !== CH.sym) return;
  const m = d.meta || {}, c = d.c, N = c.length, last = c[N - 1];
  const lo52 = m.low52 ?? Math.min(...c.slice(-252)), hi52 = m.high52 ?? Math.max(...c.slice(-252));
  const pos = hi52 > lo52 ? (last - lo52) / (hi52 - lo52) * 100 : 50;
  $("pg-stats").innerHTML = `<div class="kv">
    <b>Price</b><span><span${PG_KIND === "c" ? ` data-lp="${esc(sym)}"` : ""}>${fmtP(m.price ?? last)}</span> ${esc(m.currency || "")}</span>
    <b>Previous close</b><span>${fmtP(m.prevClose)}</span>
    <b>Day range</b><span>${fmtP(m.dayLow)} – ${fmtP(m.dayHigh)}</span>
    <b>Volume</b><span>${fmtV(m.volume)}</span>
    ${PG_KIND === "c" ? "" : `<b>Exchange</b><span>${esc(m.exchange || "–")}</span>`}</div>
    <div style="margin-top:12px" class="sub">${N < 250 ? `Range since ${new Date(d.t[0] * 1000).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" })} (${N} days of history)` : "52-week range"}</div>
    <div class="rng"><div style="left:${Math.min(100, Math.max(0, pos)).toFixed(1)}%"></div></div>
    <div class="sub" style="display:flex;justify-content:space-between"><span>${fmtP(lo52)}</span><span>${pos.toFixed(0)}% of range</span><span>${fmtP(hi52)}</span></div>`;

  const s50 = sma(c, 50)[N - 1], s200 = sma(c, 200)[N - 1], r = rsi(c)[N - 1];
  const macd = ema(c, 12).map((v, i) => v - ema(c, 26)[i]), sig = ema(macd, 9), hist = macd[N - 1] - sig[N - 1];
  const m3 = N > 63 ? (last / c[N - 64] - 1) * 100 : null;
  const checks = [
    [s50 != null && last > s50, `Price ${last > s50 ? "above" : "below"} 50-day average`, s50 != null],
    [s200 != null && last > s200, `Price ${last > s200 ? "above" : "below"} 200-day average`, s200 != null],
    [s50 != null && s200 != null && s50 > s200, s50 > s200 ? "50-day above 200-day average" : "50-day below 200-day average", s50 != null && s200 != null],
    [hist > 0, `MACD momentum ${hist > 0 ? "rising" : "falling"}`, true],
    [m3 != null && m3 > 0, `3-month return ${m3 == null ? "–" : (m3 >= 0 ? "+" : "") + m3.toFixed(1) + "%"}`, m3 != null],
  ].filter(x => x[2]);
  const score = checks.filter(x => x[0]).length, tot = checks.length;
  const rsiNote = r == null ? "" : r >= 70 ? "overbought (stretched)" : r <= 30 ? "oversold (washed out)" : "neutral";
  $("pg-tech").innerHTML = `<div class="fng">${score} of ${tot} checks positive</div>
    <ul class="facts" style="list-style:none;padding:0;margin-top:10px">${checks.map(x => `<li><span class="ck ${x[0] ? "up" : "down"}">${x[0] ? "&#10003;" : "&#10007;"}</span> ${x[1]}</li>`).join("")}
    ${r != null ? `<li>RSI ${r.toFixed(0)}: ${rsiNote}</li>` : ""}</ul>
    <div class="sub" style="margin-top:8px">Computed from daily prices. A trend description, not a recommendation.</div>`;
}

// ---------- own ticker tape ----------
(function tape() {
  const items = (D.indices || []).map(r => ({s: r.symbol, n: r.name, p: r.last, c: r.d1}))
    .concat(["BTC", "ETH", "SOL"].map(s => allCoinsEarly[s]).filter(Boolean).map(c => ({s: c.symbol + "-USD", n: c.symbol, p: c.price, c: c.d1, coin: c.symbol})));
  if (!items.length) { $("tape").style.display = "none"; return; }
  const one = items.map(x => `<a hre\u0066="#${x.coin ? "c/" + x.coin : "s/" + encodeURIComponent(x.s)}" class="ti"><b>${esc(x.n)}</b> <span data-lp="${esc(x.s)}">${fmtP(x.p)}</span> <span data-lc="${esc(x.s)}" data-f="arrow"><span class="${(x.c ?? 0) >= 0 ? "up" : "down"}">${x.c == null ? "" : (x.c >= 0 ? "▲ " : "▼ ") + Math.abs(x.c).toFixed(2) + "%"}</span></span></a>`).join("");
  $("tape").innerHTML = `<div class="track">${one}${one}</div>`;  // prices refresh through the live quote feed
})();

// ---------- Live quotes: one batched feed (/api/quote) updates every price on screen ----------
// Elements opt in with data-lp="SYM" (price; data-f = num|money), data-lc="SYM" (change; data-f = plain|arrow|pill)
// and data-lx="SYM" (pre-market / after-hours line). Polls every 15 s from 4 AM to 8 PM ET on weekdays, else every 60 s.
const LQ = { data: {}, live: {}, asked: {}, tried: 0, subs: new Map(), timer: null, last: 0, busy: false };
const etParts = () => Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", weekday: "short", hour: "numeric", hour12: false }).formatToParts(new Date()).map(x => [x.type, x.value]));
const busyHours = () => { const p = etParts(); return !["Sat", "Sun"].includes(p.weekday) && +p.hour >= 4 && +p.hour < 20; };
function extQ(q) {
  if (!q || !q.time) return null;
  if (/^PRE/.test(q.state || "") && q.pre && q.pre.time > q.time) return { ...q.pre, label: "Pre-market" };
  if (q.post && q.post.time > q.time && q.post.pct != null) return { ...q.post, label: "After hours" };
  return null;
}
function stateLabel(q) {
  const s = q?.state || "";
  return s === "24H" ? { t: "24/7 market", c: "open" } : s === "REGULAR" ? { t: "Market open", c: "open" } : s === "PRE" ? { t: "Pre-market", c: "ext" }
    : s === "POST" ? { t: "After hours", c: "ext" } : s ? { t: "Market closed", c: "closed" } : null;
}
const etTime = t => t ? new Date(t * 1000).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", timeZone: "America/New_York" }) + " ET" : "";
const lqSet = (el, html) => { if (el.dataset.h !== html) { el.dataset.h = html; el.innerHTML = html; } };
function lqApply() {
  document.querySelectorAll("[data-lp]").forEach(el => { const q = LQ.data[el.dataset.lp]; if (q?.price == null) return;
    const old = parseFloat(el.dataset.v);
    lqSet(el, q.tx ? (el.dataset.f === "money" ? "$" : "") + q.tx : el.dataset.f === "money" ? money(q.price) : el.dataset.f === "num" ? num(q.price) : el.dataset.f === "px2" ? px2(q.price) : fmtP(q.price));
    if (!isNaN(old) && old !== q.price) { el.classList.remove("fl-up", "fl-dn"); void el.offsetWidth; el.classList.add(q.price > old ? "fl-up" : "fl-dn"); }
    el.dataset.v = q.price; });
  document.querySelectorAll("[data-lc]").forEach(el => { const q = LQ.data[el.dataset.lc]; if (q?.pct == null) return;
    const v = q.pct, f = el.dataset.f;
    lqSet(el, f === "z" ? zTxt(v, +el.dataset.sd) : f === "bp" ? bpTxt(q.price, v) : f === "plain" ? `<span class="${v >= 0 ? "up" : "down"}">${sgn(v)}</span>` : f === "arrow" ? `<span class="${v >= 0 ? "up" : "down"}">${v >= 0 ? "▲ " : "▼ "}${Math.abs(v).toFixed(2)}%</span>` : pct(v)); });
  document.querySelectorAll("[data-lx]").forEach(el => { const x = extQ(LQ.data[el.dataset.lx]);
    lqSet(el, x ? `<span class="ext-l">${x.label}</span> ${fmtP(x.price)} <span class="${x.pct >= 0 ? "up" : "down"}">${sgn(x.pct)}</span>` : ""); });
  const m = LQ.data["^GSPC"], st = stateLabel(m), b = $("livebadge");
  if (b && LQ.last) { const ms = m?.time ? m.time * 1000 : LQ.last, z = { timeZone: "America/New_York" }, open = st?.c === "open" || /open/i.test(st?.t || "");
    const at = new Date(ms).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", ...z }), dd = new Date(ms).toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric", ...z });
    b.innerHTML = `<span class="lb ${st?.c || "open"}">${st ? st.t : "Live"}</span><span class="sub" title="Stock prices come from Yahoo Finance and can be up to 15 minutes behind the exchange. Crypto is live from Hyperliquid.">${open ? `Stocks as of ${at} ET, up to 15 min delayed` : `Stocks: close of ${dd}`} · crypto live</span>`; }
}
function lqSymbols() {
  const set = new Set(["^GSPC"]);
  document.querySelectorAll("[data-lp],[data-lc],[data-lx]").forEach(el => { if (set.size < 180 && el.offsetParent !== null) set.add(el.dataset.lp || el.dataset.lc || el.dataset.lx); });
  LQ.subs.forEach(v => v.syms.forEach(x => x && set.add(x)));
  return [...set];
}
// Coins anywhere on the site: live from Hyperliquid, straight to the browser; /api/quote only when that fails or the coin isn't listed there
function coinSync() {
  if (document.hidden || !location.protocol.startsWith("http")) return;
  const L = lqSymbols().filter(s => s.endsWith("-USD") && isCoinSym(s.slice(0, -4)) && !(PG_KIND === "c" && s === CH.sym)).map(s => { const b = s.slice(0, -4); return { s: b, p: allCoins[b]?.price ?? PERP[b].p }; });
  if (!L.length && !window.CCX) return;
  ccLoad().then(() => CCX.live.set(L, o => { const now = Math.floor(Date.now() / 1000);
    for (const s in o) { const k = s + "-USD"; if (PG_KIND === "c" && k === CH.sym) continue; LQ.live[k] = LQ.data[k] = { price: o[s].p, tx: o[s].tx, pct: o[s].d1, time: now, state: "24H", type: "CRYPTOCURRENCY" }; }
    lqApply(); }), () => {});
}
async function lqPoll() {
  clearTimeout(LQ.timer); coinSync();
  if (!document.hidden && location.protocol.startsWith("http") && !LQ.busy) {
    LQ.busy = true;
    const fresh = Date.now() / 1000 - 30, syms = lqSymbols().filter(s => !(LQ.live[s]?.time > fresh)), chunks = []; LQ.tried = Date.now(); for (const x of syms) LQ.asked[x] = LQ.tried;
    for (let i = 0; i < syms.length; i += 50) chunks.push(syms.slice(i, i + 50));
    const res = await Promise.all(chunks.map(c => fetch(`/api/quote?s=${encodeURIComponent(c.join(","))}`).then(r => r.ok ? r.json() : null).catch(() => null)));
    let got = false; for (const r of res) if (r?.q) { Object.assign(LQ.data, r.q, LQ.live); got = true; }
    LQ.busy = false;
    if (got) { LQ.last = Date.now(); lqApply(); LQ.subs.forEach(v => { try { v.fn(); } catch (e) {} }); }
  }
  LQ.timer = setTimeout(lqPoll, busyHours() ? 15e3 : 60e3);
}
// the one stock page a visitor has open: its price every 5 s from 4 AM to 8 PM ET on weekdays (the other quotes stay at 15 s)
setInterval(async () => {
  if (PG_KIND !== "s" || !CH.sym || /=/.test(CH.sym) || document.hidden || !busyHours() || !$("page").classList.contains("on") || !location.protocol.startsWith("http")) return;
  const s = CH.sym, r = await fetch(`/api/quote?s=${encodeURIComponent(s)}&f=1`).then(r => r.ok ? r.json() : null).catch(() => null);
  if (!r?.q?.[s] || s !== CH.sym) return; Object.assign(LQ.data, r.q, LQ.live); LQ.last = Date.now(); lqApply(); const v = LQ.subs.get("page"); if (v) try { v.fn(); } catch (e) {}
}, 5e3);
// long notes under tables show one line; a click opens the rest
function noteClip(root) { (root || document).querySelectorAll(".note:not(.nclip):not(.nopen)").forEach(n => { if (n.offsetParent && n.scrollHeight > 26) { n.classList.add("nclip"); n.title = "Click to read the rest"; } }); }
document.addEventListener("click", e => { const n = e.target.closest(".note.nclip"); if (!n || e.target.closest("a")) return; n.classList.remove("nclip"); n.classList.add("nopen"); n.title = ""; });
new MutationObserver(() => { clearTimeout(noteClip.t); noteClip.t = setTimeout(noteClip, 150); }).observe(document.body, { childList: true, subtree: true });
LQ.sub = (key, syms, fn) => { LQ.subs.set(key, { syms, fn }); if (syms.some(x => !LQ.data[x])) LQ.kick(); else fn(); };
LQ.unsub = key => LQ.subs.delete(key);
LQ.kick = () => { if (Date.now() - Math.max(LQ.last, LQ.tried) > 2500) { clearTimeout(LQ.timer); LQ.timer = setTimeout(lqPoll, 120); } };
document.addEventListener("visibilitychange", () => { if (!document.hidden) LQ.kick(); });
// new prices appear when tables redraw or views change: fill them from what we have, fetch the rest
let lqMo = null;
// (a symbol that just failed or doesn't exist is asked again at most once a minute; the live crypto chart's own updates are ignored)
new MutationObserver(ms => { if (ms.every(m => m.target.closest?.(".lc"))) return;
  clearTimeout(lqMo); lqMo = setTimeout(() => { lqApply(); coinSync(); if (lqSymbols().some(x => !LQ.data[x] && Date.now() - (LQ.asked[x] || 0) > 60e3)) LQ.kick(); }, 80); })
  .observe(document.body, { childList: true, subtree: true });
window.addEventListener("hashchange", () => setTimeout(LQ.kick, 150));
setTimeout(lqPoll, 300);

// ---------- shared helpers for the data pages below ----------
const JS = {};
const getJSON = u => JS[u] ||= fetch(u).then(r => r.ok ? r.json() : null).catch(() => null).then(j => { if (!j) delete JS[u]; return j; });
const TODAY = {}, PRICE = {}, NAME = {}, ROW = {};
for (const r of D.fscreen || []) { TODAY[r.s] = r.d1; PRICE[r.s] = r.p; NAME[r.s] = r.n; ROW[r.s] = r; }
for (const r of ((D.funds || {}).all || [])) { TODAY[r.symbol] ??= r.d1; PRICE[r.symbol] ??= r.price; NAME[r.symbol] ??= r.name; }
const mvNow = t => LQ.data[t]?.pct ?? TODAY[t] ?? null;
const pxNow = t => LQ.data[t]?.price ?? PRICE[t] ?? null;
const shNum = v => v == null ? "–" : Math.abs(v) >= 1e9 ? (v / 1e9).toFixed(2) + "B" : Math.abs(v) >= 1e6 ? (v / 1e6).toFixed(2) + "M" : Math.abs(v) >= 1e3 ? (v / 1e3).toFixed(1) + "K" : Math.round(v).toLocaleString("en-US");
const sUsd = v => v == null ? "–" : (v < 0 ? "−" : "") + bigUsd(Math.abs(v));
const pnl = v => v == null ? '<span class="sub">–</span>' : `<span class="${v >= 0 ? "up" : "down"}">${v >= 0 ? "+" : "−"}${bigUsd(Math.abs(v))}</span>`;
const isoDay = d => d ? new Date(d + "T12:00:00Z").toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" }) : "–";
const tkOrName = (t, n) => t ? `${sym(t)}<div class="nm">${esc(n || NAME[t] || "")}</div>` : `<b class="nolink">${esc(n || "")}</b><div class="nm">not in our coverage</div>`;
// ---------- treemap heatmaps: tile area = weight (market cap), color = move; redrawn on resize ----------
function squarify(items, x, y, w, h) {  // items sorted by .v (desc, > 0) -> [{it, x, y, w, h}]
  const total = items.reduce((a, b) => a + b.v, 0), out = [];
  if (!total || w <= 0 || h <= 0) return out;
  const k = w * h / total, rest = items.map(it => ({ it, a: it.v * k }));
  let X = x, Y = y, W = w, H = h, i = 0;
  while (i < rest.length) {
    const side = Math.min(W, H); let n = 0, sum = 0, best = Infinity;
    while (i + n < rest.length) {
      const a = rest[i + n].a, s2 = sum + a, mx = rest[i].a,  // sorted desc: max = first, min = last
        worst = Math.max(side * side * mx / (s2 * s2), s2 * s2 / (side * side * a));
      if (worst > best) break;
      best = worst; sum = s2; n++;
    }
    const thick = sum / side; let off = 0;
    for (const r of rest.slice(i, i + n)) { const len = r.a / thick;
      out.push(W >= H ? { it: r.it, x: X, y: Y + off, w: thick, h: len } : { it: r.it, x: X + off, y: Y, w: len, h: thick }); off += len; }
    if (W >= H) { X += thick; W -= thick; } else { Y += thick; H -= thick; }
    i += n;
  }
  return out;
}
const pct2 = v => v == null ? "" : flat(v) ? "0.00%" : (v >= 0 ? "+" : "") + v.toFixed(2) + "%";
function tmTile(r, t, v, href, title) {
  const fs = Math.min(26, r.w * 0.8 / (t.length * 0.62 + 0.4), r.h * 0.36);
  const lbl = fs >= 8 ? `<b style="font-size:${fs.toFixed(1)}px">${esc(t)}</b>` : "";
  const ps = Math.min(Math.max(8, fs * 0.6), (r.w - 6) / (pct2(v).length * 0.62));   // the percentage has to fit inside the tile
  const pc = lbl && v != null && r.h >= fs * 2.3 && ps >= 7.5 ? `<span style="font-size:${ps.toFixed(1)}px">${pct2(v)}</span>` : "";
  return `<a class="tm" hre\u0066="${href}" style="left:${r.x.toFixed(1)}px;top:${r.y.toFixed(1)}px;width:${r.w.toFixed(1)}px;height:${r.h.toFixed(1)}px;background:${heatColor(v)}" title="${esc(title)}">${lbl}${pc}</a>`;
}
const tmRO = typeof ResizeObserver === "function" ? new ResizeObserver(es => es.forEach(e => { if (e.target.clientWidth !== e.target._w) tmDraw(e.target); })) : null;
function tmDraw(el) {
  const w = el.clientWidth; if (!w || !el._tm) return;
  const h = Math.round(el._tm.aspect(w)); el._w = w; el.style.height = h + "px"; el.innerHTML = el._tm.build(w, h);
}
function tmInto(host, build, aspect) {  // draws into host; keeps the same box across live updates (no flicker)
  if (!host) return;
  let el = host.firstElementChild;
  if (!el || !el.classList.contains("tmap")) { host.innerHTML = `<div class="tmap"></div>`; el = host.firstElementChild; tmRO?.observe(el); }
  el._tm = { build, aspect }; tmDraw(el);
}
if (!tmRO) addEventListener("resize", () => document.querySelectorAll(".tmap").forEach(tmDraw));
// simple heatmap (sector, institution, Congress pages): items {t, w}, colored by today's live move
function heatInto(host, items, label) {
  const list = items.filter(x => x.w > 0).sort((a, b) => b.w - a.w).map(x => ({ ...x, v: x.w }));
  if (!list.length) { if (host) host.innerHTML = `<div class="empty">No heatmap data.</div>`; return; }
  tmInto(host, (W, H) => squarify(list, 0, 0, W, H).map(r => { const x = r.it, v = mvNow(x.t);
    return tmTile(r, x.t, v, `#s/${encodeURIComponent(x.t)}`, `${x.t}${NAME[x.t] ? " · " + NAME[x.t] : ""} ${pct2(v)}${label ? " · " + label(x) : ""}`); }).join(""),
    w => Math.min(Math.max(w * 0.7, 260), 560));
}
const pageHead = (kicker, title, sub, back) => `<div class="ent-head"><a class="back" hre\u0066="${back[0]}">← ${esc(back[1])}</a><div class="kicker">${esc(kicker)}</div><h1>${esc(title)}</h1>${sub ? `<div class="sub">${sub}</div>` : ""}</div>`;
const statRow = items => `<div class="statrow wide">${items.filter(Boolean).map(([k, v, cls]) => `<div><span>${k}</span><b class="${cls || ""}">${v}</b></div>`).join("")}</div>`;

// ---------- Institutions (SEC 13F) ----------
const instIdx = () => getJSON("/inst/_index.json");
const normMgr = s => String(s || "").toUpperCase().replace(/&/g, " AND ").replace(/[^A-Z0-9 ]/g, " ").split(/\s+/).filter(Boolean).join(" ");
async function instSlug(name) { const ix = await instIdx(); if (!ix) return null;
  const sl = ix.names?.[name]; if (sl && ix.inst[sl]?.acc) return sl;
  const n = normMgr(name), hit = Object.entries(ix.names || {}).find(([k, v]) => v && normMgr(k) === n); return hit ? hit[1] : null; }
async function instShow(sl) {
  const el = $("inst-body"); LQ.unsub("inst");
  if (!sl) return instList(el);
  el.innerHTML = `<div class="card"><div class="skel" style="height:240px"></div></div>`;
  const d = await getJSON(`/inst/${encodeURIComponent(sl)}.json`);
  if (!d) { el.innerHTML = `<div class="card empty">This institution's filing isn't available yet.</div>`; return; }
  setTitle(`${d.name} holdings (13F) · Capital Circuit`);
  const mapped = d.h.filter(h => h.t), heatItems = mapped.slice(0, 150).map(h => ({ t: h.t, w: h.v, wt: h.w }));
  const draw = () => {
    let p = 0, cov = 0;
    for (const h of mapped) { const v = mvNow(h.t), px = pxNow(h.t); if (v == null || !px) continue; p += h.sh * px * v / (100 + v); cov += h.v; }
    $("inst-pnl").innerHTML = pnl(p); $("inst-pnl-n").textContent = `covers ${(cov / d.value * 100).toFixed(0)}% of reported value`;
    heatInto($("inst-heat"), heatItems, x => `${x.wt.toFixed(2)}% of portfolio`);
  };
  el.innerHTML = pageHead("Institution · Form 13F", d.name, `SEC filer: ${esc(d.sec_name)} · CIK ${d.cik} · quarter ended ${isoDay(d.period)}, filed ${isoDay(d.filed)}`, ["#inst", "All institutions"])
    + `<div class="card">${statRow([["Reported value", bigUsd(d.value)], ["Positions", d.count.toLocaleString("en-US")], ["Est. P&L today", '<span id="inst-pnl">–</span>'],
      ["New positions", d.prev_period ? d.new : "–"], ["Sold out", d.prev_period ? d.exits : "–"]])}<div class="sub" id="inst-pnl-n" style="margin-top:6px"></div></div>
    <div class="card"><h2>Portfolio profit &amp; loss <span class="tag">reported positions at market prices · vs the same money in the S&amp;P 500</span></h2><div id="inst-chart"></div></div>
    <div class="card"><h2>Top holdings today <span class="tag">size = position value · color = today's move · live</span></h2><div id="inst-heat"></div></div>
    <div class="card"><div class="seg" id="inst-tabs"><button class="on" data-k="h">Holdings</button><button data-k="buys">Recent purchases</button><button data-k="sells">Recent sales</button></div>
      <div class="scroll" style="max-height:70vh"><table id="inst-table"></table></div>
      <div class="note">From SEC Form 13F for the quarter ended ${isoDay(d.period)}${d.prev_period ? `, compared with ${isoDay(d.prev_period)}` : ""}. 13F lists long positions in U.S.-listed stocks and ETFs only:
        no short positions, options are excluded here, and it can be up to 45 days old when filed. Today's P&amp;L is an estimate that assumes the positions haven't changed since.
        ${d.matched_pct < 100 ? `${(100 - d.matched_pct).toFixed(0)}% of the value is in securities outside our coverage (shown without a link).` : ""}</div></div>`;
  const tab = k => {
    if (k === "h") table($("inst-table"), [
      {k: "t", t: "Holding", f: h => tkOrName(h.t, h.n)},
      {k: "w", t: "% of portfolio", r: 1, f: h => `${h.w.toFixed(2)}%<div class="wbar"><i style="width:${Math.min(100, h.w / d.h[0].w * 100)}%"></i></div>`},
      {k: "sh", t: "Shares", r: 1, f: h => shNum(h.sh)},
      {k: "v", t: "Value (reported)", r: 1, f: h => bigUsd(h.v)},
      {k: "chg", t: "Shares vs last qtr", r: 1, f: h => !d.prev_period ? "–" : !h.psh ? '<span class="badge up">New</span>' : sg((h.sh / h.psh - 1) * 100)},
      {k: "mv", t: "Today", r: 1, f: h => h.t ? `<span data-lc="${esc(h.t)}" data-f="plain">${sg(mvNow(h.t), 2)}</span>` : '<span class="sub">–</span>'},
    ], d.h.map(h => ({ ...h, chg: h.psh ? h.sh / h.psh - 1 : 9, mv: h.t ? mvNow(h.t) : null })));
    else table($("inst-table"), [
      {k: "t", t: "Company", f: h => tkOrName(h.t, h.n)},
      {k: "kind", t: "Action", f: h => `<span class="badge ${h.dv > 0 ? "up" : "down"}">${({ new: "New position", add: "Added", cut: "Reduced", exit: "Sold out" })[h.kind]}</span>`},
      {k: "ds", t: "Shares", r: 1, f: h => (h.ds > 0 ? "+" : "−") + shNum(Math.abs(h.ds))},
      {k: "pc", t: "Change", r: 1, f: h => h.kind === "new" ? '<span class="sub">new</span>' : h.kind === "exit" ? '<span class="sub">all</span>' : sg(h.pc)},
      {k: "dv", t: "Est. value", r: 1, f: h => pnl(h.dv)},
      {k: "mv", t: "Today", r: 1, f: h => h.t ? sg(mvNow(h.t), 2) : '<span class="sub">–</span>'},
    ], (d[k] || []).map(h => ({ ...h, ds: h.sh - h.psh, pc: h.psh ? (h.sh / h.psh - 1) * 100 : null, mv: h.t ? mvNow(h.t) : null })),
      d.prev_period ? "No changes." : "Only one filing so far, so there's nothing to compare yet.");
  };
  $("inst-tabs").querySelectorAll("button").forEach(b => b.onclick = () => { $("inst-tabs").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); tab(b.dataset.k); });
  tab("h"); draw(); instChart(d, $("inst-chart"));
  LQ.sub("inst", heatItems.map(x => x.t).slice(0, 120), draw);
}

// ---------- institution P&L chart: the 13F positions (shares held as reported) valued over time, like a stock chart ----------
const IC_MAX = 60;  // price histories fetched per view: the biggest positions (edge-cached, so repeat views are instant)
let icRange = "Q", icTok = 0;
async function instChart(d, box) {
  if (!box) return;
  const qd = new Date(d.period + "T12:00:00Z"), qLab = `Since ${qd.toLocaleDateString("en-US", { month: "short", day: "numeric", timeZone: "UTC" })}`;
  const R = { "1D": ["1d", "5m"], "5D": ["5d", "30m"], "1M": ["3mo", "1d", 31], Q: ["1y", "1d", 0, qLab], "6M": ["1y", "1d", 183], "1Y": ["2y", "1d", 366] };
  if (!R[icRange]) icRange = "Q";
  const [r, iv, span] = R[icRange], intra = iv.endsWith("m"), tok = ++icTok;
  box.innerHTML = `<div class="tabs" id="ic-r">${Object.entries(R).map(([k, x]) => `<button data-k="${k}" class="${k === icRange ? "on" : ""}">${x[3] || k}</button>`).join("")}</div>
    <div class="ic-head" id="ic-head"><span class="sub">Loading prices for the top holdings…</span></div><div class="ic-box" id="ic-box"><div class="skel" style="height:300px"></div></div>
    <div class="ic-key" id="ic-key"></div><div class="note" id="ic-note"></div>`;
  box.querySelectorAll("#ic-r button").forEach(b => b.onclick = () => { icRange = b.dataset.k; instChart(d, box); });
  const pos = d.h.filter(h => h.t && h.sh > 0).sort((a, b) => b.v - a.v).slice(0, IC_MAX);
  const syms = [...pos.map(h => h.t), "^GSPC"], got = new Array(syms.length).fill(null);
  let next = 0;  // fetch 8 at a time
  await Promise.all(Array.from({ length: 8 }, async () => { while (next < syms.length) { const i = next++;
    try { got[i] = await getChart(syms[i], r, false, iv); } catch (e) {} } }));
  if (tok !== icTok || !box.isConnected) return;
  const spx = got.pop(), ok = pos.map((h, i) => [h, got[i]]).filter(([, c]) => c && c.c && c.c.length);
  if (!ok.length) { $("ic-box").innerHTML = `<div class="empty">Price history isn't available right now.</div>`; $("ic-head").innerHTML = ""; return; }
  // time grid: the S&P 500's bars (regular hours), else the biggest holding's
  const key = t => intra ? Math.round(t / 60) : new Date(t * 1000).toLocaleDateString("en-CA", { timeZone: "America/New_York" });
  const grid = (spx && spx.t.length > 1 ? spx : ok[0][1]).t;
  let cut = 0;
  if (span) { const c0 = grid[grid.length - 1] - span * 86400; while (cut < grid.length - 2 && grid[cut] < c0) cut++; }
  else if (icRange === "Q") { while (cut < grid.length - 2 && key(grid[cut]) < d.period) cut++; }  // start at the quarter-end close (the 13F's valuation date)
  const T = grid.slice(cut);
  if (T.length < 2) { $("ic-box").innerHTML = `<div class="empty">Not enough price history for this range yet.</div>`; return; }
  const fill = c => { const m = new Map(); c.t.forEach((t, i) => m.set(key(t), c.c[i])); let last = c.c[0];
    // carry the last price forward; before a stock's first bar use its first price
    const pre = grid.slice(0, cut + 1).map(t => m.get(key(t))).filter(v => v != null); if (pre.length) last = pre[pre.length - 1];
    return T.map(t => { const v = m.get(key(t)); if (v != null) last = v; return last; }); };
  const series = ok.map(([h, c]) => ({ h, px: fill(c), base: icRange === "1D" && c.meta?.prevClose ? c.meta.prevClose : null }));
  const V = T.map((_, i) => series.reduce((a, x) => a + x.h.sh * x.px[i], 0));
  const V0 = icRange === "1D" ? series.reduce((a, x) => a + x.h.sh * (x.base ?? x.px[0]), 0) : V[0];
  const P = V.map(v => v - V0);
  const sp = spx && spx.t.length > 1 ? fill(spx) : null, s0 = sp && (icRange === "1D" && spx.meta?.prevClose ? spx.meta.prevClose : sp[0]);
  const B = sp ? sp.map(v => V0 * (v / s0 - 1)) : null;
  const cov = ok.reduce((a, [h]) => a + h.v, 0) / d.value * 100, pN = P[P.length - 1], rN = pN / V0 * 100;
  const sign = v => (v >= 0 ? "+" : "−"), up = pN >= 0;
  $("ic-head").innerHTML = `<span class="big ${up ? "up" : "down"}">${sign(pN)}${bigUsd(Math.abs(pN))}</span><span class="${up ? "up" : "down"}" style="font-weight:600">${sgn(rN)}</span>
    <span class="sub">${icRange === "1D" ? "today" : icRange === "Q" ? "since " + qLab.slice(6) : "over " + icRange}</span>
    ${B ? `<span class="vs">S&amp;P 500, same money: <b class="${B[B.length - 1] >= 0 ? "up" : "down"}">${sign(B[B.length - 1])}${bigUsd(Math.abs(B[B.length - 1]))}</b> · ${pN >= B[B.length - 1] ? "ahead by" : "behind by"} ${bigUsd(Math.abs(pN - B[B.length - 1]))}</span>` : ""}`;
  $("ic-key").innerHTML = `<span><i style="background:${up ? "var(--up)" : "var(--down)"}"></i>This portfolio</span>${B ? `<span><i style="background:#f5b942"></i>Same money in the S&amp;P 500</span>` : ""}`;
  $("ic-note").innerHTML = `Top ${ok.length} positions by value (${cov.toFixed(0)}% of the reported ${bigUsd(d.value)}), with share counts held as reported for the quarter ended ${isoDay(d.period)}.
    ${!intra && key(T[0]) < d.period ? "Before that date the line shows how those positions would have done, not the fund's actual history. " : ""}It's an estimate: 13F shows only long U.S. stock and ETF positions, and the fund may have traded since.`;
  const tf = t => intra ? (icRange === "1D" ? new Date(t * 1000).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", timeZone: "America/New_York" })
      : new Date(t * 1000).toLocaleString("en-US", { weekday: "short", hour: "numeric", minute: "2-digit", timeZone: "America/New_York" }))
    : new Date(t * 1000).toLocaleDateString("en-US", { month: "short", day: "numeric", ...(icRange === "1Y" ? { year: "2-digit" } : {}), timeZone: "America/New_York" });
  const el = $("ic-box");
  const draw = () => {
    const W = Math.max(300, el.clientWidth || 700), H = 300, PR = 74, PT = 10, PB = 24, w = W - PR, h = H - PT - PB, N = T.length;
    const all = [...P, ...(B || []), 0], lo0 = Math.min(...all), hi0 = Math.max(...all), pad = (hi0 - lo0 || Math.abs(V0) * .01 || 1) * .08;
    const lo = lo0 - pad, hi = hi0 + pad, X = i => i / (N - 1) * w, Y = v => PT + (hi - v) / (hi - lo) * h;
    const path = a => a.map((v, i) => `${i ? "L" : "M"}${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join("");
    const col = up ? "var(--up)" : "var(--down)", z = Y(0).toFixed(1);
    const step = (() => { const raw = (hi - lo) / Math.max(3, Math.round(h / 55)), m = 10 ** Math.floor(Math.log10(raw)); return [1, 2, 2.5, 5, 10].map(k => k * m).find(k => k >= raw); })();
    let yt = ""; for (let v = Math.ceil(lo / step) * step; v <= hi; v += step)
      yt += `<line x1="0" x2="${w}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" stroke="var(--line)" stroke-width="1"/><text x="${w + 8}" y="${(Y(v) + 4).toFixed(1)}">${Math.abs(v) < step / 2 ? "$0" : sign(v) + bigUsd(Math.abs(v))}</text>`;
    let xt = ""; const nx = Math.max(2, Math.min(6, Math.floor(w / 120)));
    for (let k = 0; k < nx; k++) { const i = Math.round(k / (nx - 1) * (N - 1)); xt += `<text x="${X(i).toFixed(1)}" y="${H - 6}" text-anchor="${k === 0 ? "start" : k === nx - 1 ? "end" : "middle"}">${tf(T[i])}</text>`; }
    el.innerHTML = `<svg width="${W}" height="${H}" role="img" aria-label="${esc(d.name)} portfolio profit and loss">
      <defs><clipPath id="ic-ca"><rect x="0" y="0" width="${w}" height="${z}"/></clipPath><clipPath id="ic-cb"><rect x="0" y="${z}" width="${w}" height="${H}"/></clipPath></defs>
      ${yt}<line x1="0" x2="${w}" y1="${z}" y2="${z}" stroke="var(--muted)" stroke-dasharray="3 4" stroke-width="1"/>
      <path d="${path(P)}L${X(N - 1).toFixed(1)},${z}L0,${z}Z" fill="var(--up)" opacity=".16" clip-path="url(#ic-ca)"/>
      <path d="${path(P)}L${X(N - 1).toFixed(1)},${z}L0,${z}Z" fill="var(--down)" opacity=".16" clip-path="url(#ic-cb)"/>
      ${B ? `<path d="${path(B)}" fill="none" stroke="var(--muted)" stroke-width="1.5" stroke-dasharray="5 4"/>` : ""}
      <path d="${path(P)}" fill="none" stroke="${col}" stroke-width="2"/>${xt}
      <g id="ic-x" visibility="hidden"><line id="ic-xl" y1="${PT}" y2="${PT + h}" stroke="var(--muted)" stroke-width="1"/><circle id="ic-xd" r="4" fill="${col}" stroke="var(--panel)" stroke-width="2"/></g>
      <rect id="ic-hit" x="0" y="0" width="${w}" height="${H - PB}" fill="transparent"/></svg><div class="ic-tip" id="ic-tip" hidden></div>`;
    const hit = $("ic-hit"), tip = $("ic-tip"), g = $("ic-x");
    const move = ev => { const bx = hit.getBoundingClientRect(), i = Math.max(0, Math.min(N - 1, Math.round((ev.clientX - bx.left) / bx.width * (N - 1)))), x = X(i);
      g.setAttribute("visibility", "visible"); $("ic-xl").setAttribute("x1", x); $("ic-xl").setAttribute("x2", x); $("ic-xd").setAttribute("cx", x); $("ic-xd").setAttribute("cy", Y(P[i]));
      tip.hidden = false;
      tip.innerHTML = `<div class="sub">${tf(T[i])}${intra ? "" : ", " + new Date(T[i] * 1000).getFullYear()}</div><div>Portfolio: <b class="${P[i] >= 0 ? "up" : "down"}">${sign(P[i])}${bigUsd(Math.abs(P[i]))} (${sgn(P[i] / V0 * 100)})</b></div>
        ${B ? `<div>S&amp;P 500: <b class="${B[i] >= 0 ? "up" : "down"}">${sign(B[i])}${bigUsd(Math.abs(B[i]))}</b></div>` : ""}<div class="sub">Value ${bigUsd(V[i])}</div>`;
      tip.style.left = Math.min(Math.max(0, x + 12), W - tip.offsetWidth - 4) + "px"; };
    hit.addEventListener("pointermove", move); hit.addEventListener("pointerdown", move);
    hit.addEventListener("pointerleave", () => { g.setAttribute("visibility", "hidden"); tip.hidden = true; });
  };
  draw();
  if (typeof ResizeObserver === "function") { let lw = el.clientWidth; new ResizeObserver(() => { if (el.isConnected && el.clientWidth !== lw) { lw = el.clientWidth; draw(); } }).observe(el); }
}
async function instList(el) {
  setTitle("Institutional investors (13F) · Capital Circuit");
  el.innerHTML = `<div class="card"><div class="skel" style="height:200px"></div></div>`;
  const ix = await instIdx();
  if (!ix) { el.innerHTML = `<div class="card empty">Institution data arrives with the next update.</div>`; return; }
  const rows = Object.entries(ix.inst).filter(([, m]) => m.acc && m.value).map(([sl, m]) => ({ sl, ...m, cites: Object.entries(ix.counts || {}).reduce((a, [n, c]) => a + (ix.names[n] === sl ? c : 0), 0) }))
    .sort((a, b) => b.value - a.value);
  el.innerHTML = pageHead("Smart money", "Institutional investors", `${rows.length} asset managers that are top-10 holders of S&amp;P 500 stocks, from their latest SEC Form 13F`, ["#", "Overview"])
    + `<div class="card" id="im-card" hidden><h2>13F changes, last quarter <span class="tag" id="im-d"></span></h2><div class="seg seg-wrap" id="im-k"><button class="on" data-k="up">Bought most</button><button data-k="dn">Sold most</button><button data-k="nu">Most managers adding</button><button data-k="nd">Most managers cutting</button></div><div class="scroll"><table id="im-t"></table></div>
      <div class="note">Share changes between the last two 13F filings, valued at the quarter-end price. Stock splits are adjusted for. Changes of 2% or less are ignored. Filings arrive up to 45 days after the quarter, so this is history, not current trading.</div></div>
      <div class="card"><h2>Managers</h2><div class="pf-bar"><input class="eq-sel" id="inst-q" placeholder="Filter by name…" style="min-width:220px"></div><div class="scroll" style="max-height:75vh"><table id="inst-list"></table></div>
      <div class="note">13F reports are filed quarterly, up to 45 days after the quarter ends, and list long U.S. stock positions only.</div></div>`;
  const draw = () => { const q = ($("inst-q").value || "").toLowerCase();
    table($("inst-list"), [
      {k: "name", t: "Institution", f: m => `<a class="sym" hre\u0066="#inst/${encodeURIComponent(m.sl)}">${esc(m.name)}</a><div class="nm">${esc(m.sec_name || "")}</div>`},
      {k: "value", t: "Reported value", r: 1, f: m => bigUsd(m.value)},
      {k: "count", t: "Positions", r: 1, f: m => (m.count || 0).toLocaleString("en-US")},
      {k: "cites", t: "Top-10 holder in", r: 1, f: m => `${m.cites} stocks`},
      {t: "Largest holdings", f: m => (m.top || []).map(t => /^[A-Z.\-]{1,6}$/.test(t) ? sym(t) : `<span class="sub">${esc(t)}</span>`).join(" ")},
      {k: "period", t: "Quarter", r: 1, f: m => `<span class="sub">${isoDay(m.period)}</span>`},
    ], rows.filter(m => !q || (m.name + " " + (m.sec_name || "")).toLowerCase().includes(q)));
  };
  $("inst-q").oninput = draw; draw();
  const M = await getJSON("/inst/_moves.json"); if (!M || !M.m || !$("im-card")) return;
  const V = Object.values(M.m).filter(m => m.up + m.dn >= 5); $("im-card").hidden = false; $("im-d").textContent = `${M.managers} managers · quarter ended ${isoDay(M.period)}`;
  const im = k => table($("im-t"), [{k: "t", t: "Stock", f: m => `${sym(m.t)}<div class="nm">${esc(NAME[m.t] || m.n || "")}</div>`}, {k: "dv", t: "Net change", r: 1, f: m => `<span class="${m.dv >= 0 ? "up" : "down"}">${m.dv >= 0 ? "+" : "−"}${bigUsd(Math.abs(m.dv))}</span>`}, {k: "up", t: "Added", r: 1, f: m => m.up}, {k: "dn", t: "Cut", r: 1, f: m => m.dn},
    {k: "new", t: "New positions", r: 1, f: m => m.new || "–"}, {t: "Largest change", f: m => { const [s, n, d] = m.top[0]; return `<a hre\u0066="#inst/${encodeURIComponent(s)}">${esc(n)}</a> <span class="sub">${d > 0 ? "+" : "−"}${bigUsd(Math.abs(d))}</span>`; }}],
    [...V].sort(k === "up" ? (a, b) => b.dv - a.dv : k === "dn" ? (a, b) => a.dv - b.dv : k === "nu" ? (a, b) => (b.up - b.dn) - (a.up - a.dn) : (a, b) => (b.dn - b.up) - (a.dn - a.up)).slice(0, 25));
  $("im-k").querySelectorAll("button").forEach(b => b.onclick = () => { $("im-k").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); im(b.dataset.k); }); im("up");
}
// stock page: holder names link to the institution's page
function linkHolders() {
  document.querySelectorAll("#pg-own td.own-n[data-n]").forEach(async td => {
    const sl = await instSlug(td.dataset.n); td.removeAttribute("data-n");
    if (sl) td.innerHTML = `<a class="own-link" hre\u0066="#inst/${encodeURIComponent(sl)}">${td.innerHTML}</a>`;
  });
}

// ---------- insider trades (docs/insiders.json: one year of Form 4 purchases of $25K+ and sales of $2M+) ----------
const SEC_URL = a => { const [c, acc] = String(a).split("/"); return acc ? `https://www.sec.gov/Archives/edgar/data/${c}/${acc.replace(/-/g, "")}/${acc}-index.htm` : ""; };
const CLERK_URL = u => /^ptr\//.test(u) ? `https://efdsearch.senate.gov/search/view/${u}/` : `https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/${u}.pdf`;   // Senate : House
const filing = (u, t = "Filing") => u ? `<a class="src" hre\u0066="${u}" target="_blank" rel="noopener" title="Open the official filing">${t}</a>` : "";
const isOfficer = r => (r || "").split(",").some(x => !["10% Owner", "Insider", "Other", ""].includes(x.trim())), isTop = r => /chief exec|\bceo\b|chief fin|\bcfo\b|president/i.test((r || "").replace(/vice president/gi, ""));
function parties(L) { let G = []; for (const o of new Set(L)) { const N = new Set(o.split(" & ").map(x => x.trim().toLowerCase()).filter(x => x.length > 3)), hit = G.filter(g => [...N].some(n => g.has(n)));   // funds that file together in different combinations are one buyer
  G = G.filter(g => !hit.includes(g)); hit.forEach(g => g.forEach(n => N.add(n))); G.push(N); } return G.length; }
function ownTxt(o) { const P = String(o || "").split(" & "); return esc(personName(P[0])) + (P.length > 1 ? ` <span class="sub" title="${esc(personName(o))}">and ${P.length - 1} related</span>` : ""); }
const csvSave = (name, head, rows) => { const q = v => `"${String(v ?? "").replace(/"/g, '""')}"`, a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([[head, ...rows].map(r => r.map(q).join(",")).join("\n")], { type: "text/csv" })); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5e3); };
const saveFile = (name, type, txt) => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([txt], { type })); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5e3); };
const jsonSave = (name, head, rows) => saveFile(name, "application/json", JSON.stringify({ source: "https://capitalcircuit.org", exported: new Date().toISOString(), rows: rows.map(r => Object.fromEntries(head.map((h, i) => [h, r[i] ?? null]))) }, null, 1));
// the address always describes the filters on screen, so a link, a bookmark and "Save" all open the same view
const keepLink = (v, q) => { if (lastRoute.split("/")[0] !== v) return; lastRoute = v + (q ? "/" + q : ""); history.replaceState(null, "", location.pathname + "#" + lastRoute); };
const fltQ = o => Object.entries(o).filter(([, v]) => v !== "" && v != null).map(([k, v]) => `${k}=${String(v).replace(/[&%#]/g, " ")}`).join("&"), fltP = q => Object.fromEntries(String(q || "").split("&").filter(x => x.includes("=")).map(x => [x.slice(0, x.indexOf("=")), x.slice(x.indexOf("=") + 1)]));
const pickSel = (e, v, lab) => { if (v == null) return; if (![...e.options].some(o => o.value === String(v))) e.add(new Option(lab || v, v)); e.value = String(v); };
const FL_KEY = "cc-filters-v1", flSaved = () => { try { const v = JSON.parse(localStorage.getItem(FL_KEY)); return Array.isArray(v) ? v.filter(x => x && typeof x.n === "string" && /^(insiders|politicians|together)(\/|$)/.test(x.h)) : []; } catch (e) { return []; } };
function xbar(el, file, rows, save) {   // Download CSV / JSON, copy link, save these filters
  el.innerHTML = `<button class="pf-btn" data-a="csv">CSV</button><button class="pf-btn" data-a="json">JSON</button><button class="pf-btn" data-a="link">Copy link</button>${save ? '<button class="pf-btn" data-a="save">Save filters</button>' : ""}`;
  const say = (b, t) => { const o = b.dataset.t ||= b.textContent; b.textContent = t; clearTimeout(b._t); b._t = setTimeout(() => { b.textContent = o; }, 1800); };
  el.onclick = async e => { const b = e.target.closest("button"); if (!b) return; const a = b.dataset.a, url = location.origin + routePath(lastRoute) + "#" + lastRoute;
    if (a === "csv") csvSave(file + ".csv", ...rows()); else if (a === "json") jsonSave(file + ".json", ...rows());
    else if (a === "link") { try { await navigator.clipboard.writeText(encodeURI(url)); say(b, "Copied"); } catch (x) { prompt("Copy this link:", encodeURI(url)); } }
    else { const n = (prompt("Name for these filters:", "") || "").trim().slice(0, 40); if (n) { try { localStorage.setItem(FL_KEY, JSON.stringify([...flSaved().filter(x => x.n !== n), { n, h: lastRoute }].slice(-30))); } catch (x) {} save(); } } };
  if (save) save();
}
function flChips(el, v) { const L = flSaved().filter(x => x.h.split("/")[0] === v); el.hidden = !L.length;   // the saved filters of this page
  el.innerHTML = L.length ? `<span class="sub">Saved:</span> ${L.map(x => `<span class="fchip"><a hre\u0066="#${esc(x.h)}">${esc(x.n)}</a><button title="Delete" aria-label="Delete ${esc(x.n)}" data-n="${esc(x.n)}">✕</button></span>`).join("")}` : "";
  el.querySelectorAll("button").forEach(b => b.onclick = () => { try { localStorage.setItem(FL_KEY, JSON.stringify(flSaved().filter(x => x.n !== b.dataset.n))); } catch (e) {} flChips(el, v); }); }
// groups of companies that aren't a sector: by industry, or for AI a list we keep by hand
const THEMES = { ai: ["AI companies", "NVDA AMD AVGO MSFT GOOGL GOOG META AMZN TSM PLTR ORCL SMCI ARM MU MRVL ASML ANET VRT DELL CRWV SNOW AI SOUN IBM NOW CRM ADBE INTC QCOM BBAI PATH TEM NBIS APP".split(" ")], chips: ["Chip makers", /^Semiconductor/], software: ["Software", /^Software/], defense: ["Defense and aerospace", /^Aerospace/], banks: ["Banks", /^Banks/], insurance: ["Insurers", /^Insurance/], oil: ["Oil and gas", /^Oil & Gas/], drugs: ["Drugs and biotech", /^(Drug Man|Biotech)/], gold: ["Gold and silver miners", /^(Gold|Silver|Other Precious)/],
  crypto: ["Crypto companies", "COIN MSTR MARA RIOT CLSK HUT CIFR IREN WULF BITF CORZ GLXY CRCL BMNR HOOD BLSH BTBT SBET".split(" ")], autos: ["Car makers and parts", /^Auto (Man|Parts)/], airlines: ["Airlines", /^Airlines/], solar: ["Solar", /^Solar/], homes: ["Homebuilders", /^Residential Con/], retail: ["Retailers", /Retail$|Stores$|^Home Improv/] };
const inSec = (s, t, sec, ind) => !s || (s[0] === "@" ? (([, r]) => Array.isArray(r) ? r.includes(t) : r.test(ind || ""))(THEMES[s.slice(1)] || ["", []]) : sec === s);
const secOpts = L => `<option value="">All sectors</option><optgroup label="Sectors">${[...new Set(L.filter(Boolean))].sort().map(x => `<option>${esc(x)}</option>`).join("")}</optgroup><optgroup label="Groups">${Object.entries(THEMES).map(([k, [n]]) => `<option value="@${k}">${n}</option>`).join("")}</optgroup>`;
const hm = t => { if (!t) return ""; const [h, m] = t.split(":").map(Number); return `${h % 12 || 12}:${String(m).padStart(2, "0")} ${h < 12 ? "AM" : "PM"} ET`; }, fixedTag = (on, who) => on ? ` <span class="badge fixed" title="${who} filed a correction. The corrected figures are shown.">amended</span>` : "";
let insSet = null;
async function insShow(arg) {
  const el = $("ins-body"); if (el.dataset.ok) { if (insSet) insSet(arg); return; }
  el.innerHTML = `<div class="card"><div class="skel" style="height:300px"></div></div>`;
  const J = await getJSON("/insiders.json");
  if (!J || !J.rows) { el.innerHTML = `<div class="card empty">Insider data arrives with the next update.</div>`; return; }
  el.dataset.ok = 1;
  const A = J.rows.map(r => { const o = {}; J.cols.forEach((c, i) => { o[c] = r[i]; }); const k = (J.tk || {})[o.t] || []; o.n = k[0] || niceName(o.n); o.sec = k[1] || ""; o.cap = k[2] || null; o.ind = k[3] || ""; o.lag = o.f ? lagDays(o.d, o.f) : null; return o; });
  const opt = (id, lab, L) => `<label>${lab}<select class="eq-sel" id="${id}">${L.map(([v, t]) => `<option value="${esc(v)}">${esc(t)}</option>`).join("")}</select></label>`;
  el.innerHTML = `<div class="card"><div class="seg seg-wrap" id="in-k">${[["cl", "Cluster buys"], ["big", "Largest buys"], ["new", "Latest buys"], ["s", "Sales"]].map(([k, t], i) => `<button class="${i ? "" : "on"}" data-k="${k}">${t}</button>`).join("")}</div>
      <div class="flt">${opt("in-p", "Period", [[14, "14 days"], [30, "30 days"], [90, "3 months"], [366, "1 year"]])}
        ${opt("in-w", "Who", [["o", "Officers and directors"], ["t", "CEO, CFO, president"], ["", "Everyone, incl. large owners"]])}
        ${opt("in-v", "At least", [[0, "Any size"], [1e5, "$100K"], [5e5, "$500K"], [1e6, "$1M"], [5e6, "$5M"]])}
        <label>Sector or group<select class="eq-sel" id="in-s">${secOpts(A.map(x => x.sec))}</select></label>
        ${opt("in-c", "Company size", [["", "Any size"], ["2e9:", "$2B or more"], ["1e10:", "$10B or more"], [":2e9", "Under $2B"], [":3e8", "Under $300M"]])}
        <label>Company or person<input class="eq-sel" id="in-q" placeholder="CLF, Goncalves…" autocomplete="off"></label></div>
      <div class="flt-n"><span class="sub" id="in-n"></span><span class="xbar" id="in-x"></span></div><div class="fchips" id="in-sv" hidden></div>
      <div class="scroll" style="max-height:75vh"><table id="in-t"></table></div>
      <div class="note">Insiders must report trades within two business days. This list has open-market purchases of $25,000 or more and sales of $2 million or more from the last year. Sales are often planned months ahead or done for taxes, so they say less than purchases. "Amended" means the person filed a corrected report (Form 4/A) and these are the corrected figures.</div></div>`;
  let k = "cl", shown = [];
  const draw = () => {
    const p = +$("in-p").value, cut = new Date(Date.now() - p * 864e5).toISOString().slice(0, 10), w = $("in-w").value, v = +$("in-v").value, se = $("in-s").value, [lo, hi] = ($("in-c").value || ":").split(":"), q = $("in-q").value.trim().toLowerCase();
    let R = A.filter(x => x.ty === (k === "s" ? "S" : "B") && x.d >= cut && (!w || (w === "o" ? isOfficer(x.r) : isTop(x.r))) && inSec(se, x.t, x.sec, x.ind) && (!lo || x.cap >= +lo) && (!hi || (x.cap && x.cap < +hi)) && (!q || x.t.toLowerCase() === q || (x.n + " " + x.o + " " + personName(x.o)).toLowerCase().includes(q)));
    const name = x => `${sym(x.t)}<div class="nm">${esc(x.n)}</div>`, size = {k: "cap", t: "Market cap", r: 1, f: x => x.cap ? bigUsd(x.cap) : "–"};
    if (k === "cl") {   // two or more people buying the same stock within 14 days of each other
      const by = {}; for (const x of R) (by[x.t] ||= []).push(x); const C = [];
      for (const [t, L] of Object.entries(by)) { let best = null; L.sort((a, b) => a.d < b.d ? -1 : 1);
        for (let i = 0; i < L.length; i++) { const W = L.filter((x, j) => j >= i && lagDays(L[i].d, x.d) <= 14), nw = parties(W.map(x => x.o)); if (nw >= 2 && (!best || nw >= best.nw)) best = { nw, W }; }
        if (best) { const by2 = {}; best.W.forEach(x => { by2[x.o] = (by2[x.o] || 0) + x.v; }); const tot = best.W.reduce((a, x) => a + x.v, 0); if (tot >= v) C.push({ ...best.W[0], nw: best.nw, v: tot, last: best.W.at(-1).d, who: Object.entries(by2).sort((a, b) => b[1] - a[1]) }); } }
      shown = C.sort((a, b) => b.last < a.last ? -1 : b.last > a.last ? 1 : b.nw - a.nw || b.v - a.v);
      if (p <= 30) shown.sort((a, b) => b.nw - a.nw || b.v - a.v);
      table($("in-t"), [{k: "t", t: "Company", f: name}, {k: "nw", t: "Insiders", r: 1, f: x => `<b>${x.nw}</b>`}, {k: "v", t: "Total bought", r: 1, f: x => `<b class="up">${usd(x.v)}</b>`},
        {t: "Who", f: x => `<span class="gov-w">${x.who.slice(0, 4).map(([o, u]) => `${ownTxt(o)} <span class="sub">${usd(u)}</span>`).join(", ")}${x.who.length > 4 ? ` and ${x.who.length - 4} more` : ""}</span>`},
        {k: "last", t: "Latest buy", r: 1, f: x => `<span class="sub nowrap">${isoDay(x.last)}</span>`}, size, {k: "sec", t: "Sector", f: x => `<span class="sub">${esc(x.sec || "–")}</span>`}], shown, "No cluster buys match these filters.");
    } else {
      shown = R.filter(x => x.v >= v).sort((a, b) => k === "big" || k === "s" ? b.v - a.v : (b.f || b.d) < (a.f || a.d) ? -1 : (b.f || b.d) > (a.f || a.d) ? 1 : b.v - a.v).slice(0, 400);
      table($("in-t"), [{k: "t", t: "Company", f: name}, {k: "o", t: "Insider", f: x => `${ownTxt(x.o)}${x.pl ? ' <span class="badge plan" title="Planned in advance under rule 10b5-1">planned</span>' : ""}${fixedTag(x.am, "The insider")}<div class="nm">${esc(roleText(x.r))}</div>`},
        {k: "v", t: k === "s" ? "Sold" : "Bought", r: 1, f: x => `<b class="${k === "s" ? "down" : "up"}">${usd(x.v)}</b><div class="nm">at $${x.px.toLocaleString("en-US")}</div>`}, {k: "st", t: "Change in stake", r: 1, f: x => x.st == null ? "–" : x.st > 999 ? "10x+" : (k === "s" ? "−" : "+") + x.st + "%"},
        {k: "d", t: "Traded", r: 1, f: x => `<span class="sub nowrap">${isoDay(x.d)}</span>`}, {k: "lag", t: "Disclosure lag", r: 1, f: x => x.lag == null ? "–" : `<span class="sub nowrap">${x.lag} day${x.lag === 1 ? "" : "s"}</span><div class="nm nowrap" title="When the SEC accepted the report">${isoDay(x.f).replace(/, \d{4}$/, "")}${x.ts ? ", " + hm(x.ts) : ""}</div>`}, size, {k: "sec", t: "Sector", f: x => `<span class="sub">${esc(x.sec || "–")}</span>`}, {t: "Source", f: x => filing(SEC_URL(x.a))}], shown, "No trades match these filters.");
    }
    keepLink("insiders", fltQ({ k: k === "cl" ? "" : k, p: p === (k === "cl" ? 14 : 30) ? "" : p, w: w === "o" ? "" : w || "all", v: v || "", s: se, c: $("in-c").value, q: $("in-q").value.trim() }));
    $("in-n").textContent = `${shown.length}${k !== "cl" && shown.length === 400 ? "+" : ""} ${k === "cl" ? "companies" : "trades"}`;
  };
  $("in-k").querySelectorAll("button").forEach(b => b.onclick = () => { $("in-k").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); k = b.dataset.k; $("in-p").value = k === "cl" ? 14 : 30; draw(); });
  ["in-p", "in-w", "in-v", "in-s", "in-c"].forEach(i => { $(i).onchange = draw; }); $("in-q").oninput = draw;
  xbar($("in-x"), "insider-trades", () => k === "cl" ? [["ticker", "company", "insiders", "total_usd", "latest", "who"], shown.map(x => [x.t, x.n, x.nw, x.v, x.last, x.who.map(([o]) => personName(o)).join("; ")])]
    : [["type", "ticker", "company", "insider", "role", "value_usd", "price", "shares", "traded", "reported", "accepted_et", "amended", "filing"], shown.map(x => [x.ty === "S" ? "sale" : "purchase", x.t, x.n, personName(x.o), x.r, x.v, x.px, x.sh, x.d, x.f, x.ts || "", x.am ? "yes" : "", SEC_URL(x.a)])], () => flChips($("in-sv"), "insiders"));
  insSet = q => { const f = fltP(q); k = ["cl", "big", "new", "s"].includes(f.k) ? f.k : "cl"; $("in-k").querySelectorAll("button").forEach(x => x.classList.toggle("on", x.dataset.k === k));
    pickSel($("in-p"), +f.p || (k === "cl" ? 14 : 30), `${+f.p} days`); $("in-w").value = f.w === "all" ? "" : f.w === "t" ? "t" : "o"; pickSel($("in-v"), +f.v || 0, usd(+f.v)); $("in-s").value = f.s || ""; if ($("in-s").selectedIndex < 0) $("in-s").value = ""; $("in-c").value = f.c || ""; if ($("in-c").selectedIndex < 0) $("in-c").value = ""; $("in-q").value = f.q || ""; draw(); };
  insSet(arg);
}
// One line on which way the public records lean. Each source counts once: insiders (90 days, planned sales left out), Congress (180 days), large managers (last quarter).
function flowLine(x) {
  const ago = n => new Date(Date.now() - n * 864e5).toISOString().slice(0, 10), I = (x.i || []).filter(r => (r[9] || r[8]) >= ago(90)), b = I.filter(r => r[0] === "B" && r[2].replace("10% Owner", "").replace(/[ ,]/g, "")), sl = I.filter(r => r[0] === "S" && !r[7]), np = L => new Set(L.map(r => r[1])).size, bv = b.reduce((a, r) => a + r[3], 0), sv = sl.reduce((a, r) => a + r[3], 0);
  const C = (x.c || []).filter(r => r[4] >= ago(180)), who = k => new Set(C.filter(r => r[0] === k).map(r => r[1])).size, cb = who("BUY"), cs = who("SELL"), q = x.q, qs = q && q.up + q.dn >= 10 ? q.up / (q.up + q.dn) : null;
  const S = [["insiders", bv >= 1e5 && bv > sv && np(b) >= np(sl) ? 1 : sv >= 2e6 && sv > bv && np(sl) >= np(b) ? -1 : 0, bv >= 1e5 && sv >= 2e6], ["Congress", cb - cs >= 2 ? 1 : cs - cb >= 2 ? -1 : 0, cb >= 2 && cs >= 2], ["large managers", qs == null ? 0 : qs >= .55 ? 1 : qs <= .45 ? -1 : 0, qs != null]], split = S.filter(s => !s[1] && s[2]).map(s => s[0]);
  const up = S.filter(s => s[1] > 0).map(s => s[0]), dn = S.filter(s => s[1] < 0).map(s => s[0]), j = L => L.length < 2 ? L.join("") : L.slice(0, -1).join(", ") + " and " + L[L.length - 1], cap = s => s[0].toUpperCase() + s.slice(1);
  const h = up.length && dn.length ? "Conflicting" : up.length ? "Leaning to buying" : dn.length ? "Leaning to selling" : "Neutral", d = up.length && dn.length ? `${cap(j(up))} bought more than they sold; ${j(dn)} did the opposite.` : up.length ? `${cap(j(up))} bought more than they sold.` : dn.length ? `${cap(j(dn))} sold more than they bought.` : "No clear direction from insiders, Congress or large managers.", sp = (up.length || dn.length) && split.length ? ` ${cap(j(split))} ${split.length === 1 && split[0] === "Congress" ? "was" : "were"} split.` : "";
  return `<p class="flw"><b>${h}.</b> ${d}${sp}</p>`;
}
function pgReact(x) {   // how this stock moved after its own reports (bot/reactions.py)
  const R = x.r, c = $("pg-react-card"); c.hidden = !R || R.length < 4; if (c.hidden) return;
  const av = L => L.reduce((a, b) => a + b, 0) / L.length, typ = av(R.map(r => Math.abs(r[4]))), beat = R.filter(r => r[2] > r[1]), up = L => L.filter(r => r[4] > 0).length, p = x.rp && x.rp[0] >= new Date().toISOString().slice(0, 10) ? x.rp : null, p1 = v => v == null ? '<span class="sub">–</span>' : `<span class="${v >= 0 ? "up" : "down"}">${v >= 0 ? "+" : "−"}${Math.abs(v).toFixed(1)}%</span>`, past = R.filter(r => r[7]);
  $("pg-react-d").textContent = `last ${R.length} reports`;
  $("pg-react").innerHTML = `<p class="flw"><b>Typical move on the day: ±${typ.toFixed(1)}%.</b> It rose after ${up(R)} of ${R.length} reports${beat.length && beat.length < R.length ? `, and after ${up(beat)} of the ${beat.length} that beat estimates` : ""}.${p ? ` Options now price in ±${p[2].toFixed(1)}% for the next one.` : ""}${past.length ? ` Where we recorded it, options priced in ±${av(past.map(r => r[7])).toFixed(1)}% and the stock moved ±${av(past.map(r => Math.abs(r[4]))).toFixed(1)}%.` : ""}</p>
    <div class="scroll"><table class="mini"><thead><tr><th>Reacted</th><th class="r">EPS vs est.</th><th class="r">That day</th><th class="r" title="Next 21 trading days minus the S&amp;P 500">Next month</th></tr></thead><tbody>${R.slice(0, 8).map(r => `<tr><td class="nowrap">${isoDay(r[0])}</td><td class="r">${r[2].toFixed(2)} / ${r[1].toFixed(2)}</td><td class="r">${p1(r[4])}</td><td class="r">${p1(r[5])}</td></tr>`).join("")}</tbody></table></div><div class="note">Next month: minus the S&amp;P 500. <a href="#react">All companies</a></div>`;
}
// ---------- stock pages: everything public records say about one company (docs/smart/<letter>.json) ----------
async function pgSmart(t) {
  const c = $("pg-smart-card"); c.hidden = $("pg-react-card").hidden = true; if (!t || !/^[A-Z]/.test(t)) return;
  const J = await getJSON(`/smart/${t[0]}.json`), x = J?.s?.[t]; if (!x || CH.sym !== t) return;
  const B = (x.i || []).filter(r => r[0] === "B"), Sl = (x.i || []).filter(r => r[0] === "S"), sec = (id, h, more, body) => `<section id="${id}"><h3>${h}${more ? ` <a class="ev-l" hre\u0066="${more[0]}">${more[1]}</a>` : ""}</h3>${body}</section>`;
  const nb = new Set(B.map(r => r[1])).size, cg = x.c || [], q = x.q, H = [];
  pgReact(x); H.push(flowLine(x));
  H.push(`<dl class="pub-s">${[["Insider buys, 1 year", B.length ? `${B.length} by ${nb} ${nb === 1 ? "person" : "people"}` : "none"], ["Insider sales of $2M+, 1 year", Sl.length || "none"], ["Congress trades, 2 years", cg.length ? `${cg.filter(r => r[0] === "BUY").length} buys, ${cg.filter(r => r[0] === "SELL").length} sells` : "none"],
    ["Large managers last quarter", q ? `${q.up} added, ${q.dn} cut` : "no data"], x.g ? ["Government contracts", `${bigUsd(x.g.c)} in 12 months`] : null].filter(Boolean).map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join("")}</dl>`);
  const T = (head, rows) => `<div class="scroll"><table class="mini"><thead><tr>${head.map(h => `<th class="${h[1] ? "r" : ""}">${h[0]}</th>`).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((v, i) => `<td class="${head[i][1] ? "r" : ""}">${v}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  if (x.i) H.push(sec("pub-ins", "Insider trades", ["#insiders", "All companies"], T([["Traded"], ["Insider"], ["Type"], ["Value", 1], ["Price", 1], ["Source"]], x.i.slice(0, 12).map(r => [isoDay(r[8]), `${ownTxt(r[1])}<div class="nm">${esc(roleText(r[2]))}</div>`, r[0] === "B" ? '<span class="up">Buy</span>' : `<span class="down">Sell</span>${r[7] ? ' <span class="sub">planned</span>' : ""}`, usd(r[3]), "$" + r[4].toLocaleString("en-US"), filing(SEC_URL(r[10]))]))));
  if (cg.length) H.push(sec("pub-cg", "Congress members' trades", ["#politicians", "All members"], T([["Traded"], ["Member"], ["Type"], ["Amount", 1], ["Reported after", 1], ["Source"]], cg.slice(0, 12).map(r => [isoDay(r[3]), esc(cleanMember(r[1])), r[0] === "BUY" ? '<span class="up">Buy</span>' : r[0] === "SELL" ? '<span class="down">Sell</span>' : esc(r[0]), esc(r[2]), lagTxt(lagDays(r[3], r[4])), filing(r[5] ? CLERK_URL(r[5]) : "")]))));
  if (q && q.top.length) H.push(sec("pub-13f", "Biggest changes by large managers", ["#inst", "All managers"], T([["Manager"], ["Est. change", 1]], q.top.map(([s, n, d]) => [`<a hre\u0066="#inst/${encodeURIComponent(s)}">${esc(n)}</a>`, `<span class="${d > 0 ? "up" : "down"}">${d > 0 ? "+" : "−"}${bigUsd(Math.abs(d))}</span>`])) + `<div class="note">From 13F filings for the quarter ended ${isoDay(J.period)}, ${J.managers} managers. Stock splits are adjusted for.</div>`));
  if (x.e || x.w) H.push(`<section id="pub-sec"><h3>SEC filings <a class="ev-l" href="#filings">All companies</a></h3>` + (x.w ? T([["Filed"], ["Holder"], ["Form"], ["Stake", 1], ["Source"]], x.w.slice(0, 8).map(r => [isoDay(r[0]), esc(r[1]), (r[2] === "D" ? "13D" : "13G") + (r[3] ? ", update" : ""), r[4] + "%", filing(SEC_URL(r[6]))])) : "")
    + (x.e ? T([["Filed"], ["Company news (8-K)"], ["Source"]], x.e.slice(0, 8).map(r => [isoDay(r[0]), esc(k8Txt(r[1])), filing(SEC_URL(r[2]))])) : "") + "</section>");
  $("pg-smart").innerHTML = H.join(""); c.hidden = false;
}

// ---------- stock pages: summary, signal-to-noise, trend, strength against the S&P 500, options note (docs/stockread.js) ----------
let rdLoading = null;
const rdLoad = () => window.SRD ? Promise.resolve() : rdLoading ||= new Promise((ok, no) => { const x = document.createElement("script"); x.src = "/stockread.js?v=1"; x.onload = ok; x.onerror = () => { rdLoading = null; no(new Error("load")); }; document.head.appendChild(x); });
async function pgRead(t) {
  const rc = $("pg-read-card"), sc = $("pg-sig-card"); rc.hidden = sc.hidden = true; if (!t || /=/.test(t)) return;
  rc.hidden = sc.hidden = false; $("pg-read").innerHTML = '<span class="skel" style="display:block;height:42px"></span>'; $("pg-sig").innerHTML = '<div class="skel" style="height:260px"></div>'; $("pg-read-d").textContent = $("pg-sig-d").textContent = "";
  const bench = !/^(SPY|\^GSPC)$/.test(t), [d, b] = await Promise.all([getChart(t, "2y").catch(() => null), bench ? getChart("SPY", "2y").catch(() => null) : null, rdLoad().catch(() => {})]); if (CH.sym !== t) return;
  const c = d && (d.a || d.c); if (!window.SRD || !c || c.length < 22) { rc.hidden = sc.hidden = true; return; }
  const still = SRD.still(c), S = SRD.sn(c), tr = still ? null : SRD.trend(c), R = still || !b ? null : SRD.rs(d.t, c, b.t, b.a || b.c), L = still ? ["This fund barely moves in price, so trend and signal-to-noise say little about it."] : SRD.read(esc(t[0] === "^" ? allStocks[t]?.name || "This index" : t), S, tr, R);
  rc.hidden = true; $("pg-read").innerHTML = L.join(" "); $("pg-read-d").textContent = ""; $("pg-sig-d").textContent = "daily closes, dividends included";
  const term = s => `<a href="#" class="term" data-t="1">${s}</a>`, num = v => `<span class="${v >= 0 ? "up" : "down"}">${SRD.p1(v)}</span>`, how = s => Math.abs(s) < 1 ? "noise" : Math.abs(s) < 2 ? "notable" : "strong";
  const line = (k, v, id) => `<div${id ? ` id="${id}"` : ""}><dt>${k}</dt><dd>${v}</dd></div>`;
  $("pg-sig").innerHTML = `<dl class="rd">${tr ? line(term("Trend"), `${SRD.DIR[tr.dir]} · ${SRD.turn(tr)}${tr.way ? ` <span class="sub">(${SRD.wk(tr.weeks)}, ${tr.size})</span>` : ""}`) : ""}${R ? line(term("Against the S&amp;P 500"), `${R.label} <span class="sub">(${SRD.p1(R.m6).replace("%", "")} points over 6 months, ${SRD.p1(R.m1).replace("%", "")} over 1 month)</span>`) : ""}</dl>
    <table class="mini"><thead><tr><th>Horizon</th><th class="r">Return</th><th class="r">Volatility</th><th class="r" style="padding-right:64px">${term("S/N")}</th></tr></thead><tbody>${S.map(x => `<tr><td>${x.name}</td>${x.r == null ? '<td class="r">–</td><td class="r">–</td><td class="r">–</td>' : `<td class="r">${num(x.r)}</td><td class="r">±${x.v.toFixed(1)}%</td><td class="r">${x.s == null || still ? "–" : `<b>${x.s < 0 ? "−" : ""}${Math.abs(x.s).toFixed(1)}</b> <span class="sub rd-h">${how(x.s)}</span>`}</td>`}</tr>`).join("")}</tbody></table>
    <details id="rd-def"><summary>What these mean</summary><ul><li><b>S/N (signal-to-noise)</b> is the return divided by the volatility: the usual size of a move over that many days. Below 1 is ordinary noise. If prices moved at random, about 1 in 3 readings would be past 1 and 1 in 20 past 2.</li>
      <li><b>Trend</b> is the slope of the last 13 weeks of prices. It counts as up or down only when it is steeper than random moves would usually give.</li><li><b>Accelerating, slowing, easing, recovering and losing momentum</b> say how that slope is changing (its second derivative), for how many weeks, and whether the change is faint, moderate or strong.</li>
      <li><b>Against the S&amp;P 500</b> is the return minus SPY's. Improving: behind or level over six months, ahead over the last month. Weakening is the reverse. Leading and lagging mean the same side on both.</li>
      <li><b>Options, when shown,</b> compare what options expiring in about a month are priced for with how much the stock moved in the last three months. Puts cost more than calls on most stocks. Upcoming earnings make options look expensive.</li></ul></details>`;
  $("pg-sig").querySelectorAll(".term").forEach(a => a.onclick = e => { e.preventDefault(); e.stopPropagation(); $("rd-def").open = true; $("rd-def").scrollIntoView({ behavior: "smooth", block: "nearest" }); });
  if (still || /^\^|\./.test(t)) return;
  const J = await getJSON(`/api/options?s=${encodeURIComponent(t)}&n=1`), o = SRD.opt(J?.n, SRD.vol63(c)); if (CH.sym !== t || !o) return;
  $("pg-sig").querySelector(".rd").insertAdjacentHTML("beforeend", line(term("Options"), `${o.price}${o.skew ? ` · ${o.skew}` : ""} <span class="sub">(priced for ${J.n.iv.toFixed(0)}% a year to ${optDay(J.n.d)}, stock moved ${o.rv.toFixed(0)}%)</span>`));
}

// ---------- options (functions/api/options.js, about 15 minutes delayed) ----------
const optDay = t => new Date(typeof t === "number" ? t * 1000 : t + "T12:00:00Z").toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" }), cnt = v => (v || 0).toLocaleString("en-US"), pcRatio = (a, b) => b ? (a / b).toFixed(2) : "–";
let optWatch = null;
function pgOpt(t) {
  const c = $("pg-opt-card"); optWatch?.disconnect(); c.hidden = true; if (!t || /[\^=]/.test(t)) return;
  c.hidden = false; $("pg-opt-d").textContent = ""; $("pg-opt").innerHTML = '<div class="skel" style="height:180px"></div>';
  optWatch = new IntersectionObserver(E => { if (E.some(e => e.isIntersecting)) { optWatch.disconnect(); optLoad(t); } }, { rootMargin: "300px" }); optWatch.observe(c);   // only when someone scrolls near it
}
async function optLoad(t) {
  const J = await getJSON(`/api/options?s=${encodeURIComponent(t)}`), el = $("pg-opt"); if (CH.sym !== t) return;
  if (!J || J.none) { el.innerHTML = `<div class="sub">${J ? `No options trade on ${esc(t)}.` : "Options data isn't available right now."}</div>`; return; }
  const sum = k => J.st.reduce((a, x) => a + x[k], 0), near = J.st.find(x => x.d * 1000 - Date.now() > 5 * 864e5 && x.mv) || J.st.find(x => x.mv);
  $("pg-opt-d").textContent = `${J.n} nearest expiries · about 15 min delayed`;
  el.innerHTML = `<dl class="pub-s">${[["Put/call ratio, volume", pcRatio(sum("pv"), sum("cv"))], ["Put/call ratio, open interest", pcRatio(sum("po"), sum("co"))], near && [`Expected move by ${optDay(near.d)}`, `±${near.mv.toFixed(1)}%`], near?.iv && ["Implied volatility", `${near.iv.toFixed(0)}% a year`]].filter(Boolean).map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join("")}</dl>
    <div class="note">Expected move: what the nearest-the-money call and put cost together, as a share of the price. It is what options are priced for, not a forecast of direction.</div>
    ${J.u.length ? `<h3>Volume above open interest</h3><div class="scroll"><table class="mini"><thead><tr><th>Contract</th><th class="r">Price</th><th class="r">Volume</th><th class="r">Open interest</th><th class="r">Est. value</th></tr></thead><tbody>${J.u.slice(0, 8).map(u => `<tr><td>${optDay(u[1])} $${u[2]} ${u[0] === "C" ? "call" : "put"}</td><td class="r">$${u[3].toFixed(2)}</td><td class="r">${cnt(u[4])}</td><td class="r">${cnt(u[5])}</td><td class="r">${bigUsd(u[7])}</td></tr>`).join("")}</tbody></table></div><div class="note">More contracts traded than were open that morning, so some are new positions. The data doesn't show whether they were bought or sold.</div>` : ""}
    <h3>Option chain</h3><div class="pf-bar"><select class="eq-sel" id="opt-e" aria-label="Expiry">${J.x.map(x => `<option value="${x}">${optDay(x)}</option>`).join("")}</select></div><div id="opt-c"></div>`;
  const px = J.px, draw = e => { const K = [...new Set([...e.c, ...e.p].map(x => x[0]))].sort((a, b) => a - b), at = K.reduce((b, k, i) => Math.abs(k - px) < Math.abs(K[b] - px) ? i : b, 0), C = Object.fromEntries(e.c.map(x => [x[0], x])), P = Object.fromEntries(e.p.map(x => [x[0], x]));
    const all = $("opt-c").dataset.all === "1", L = all ? K : K.slice(Math.max(0, at - 8), at + 9), f = x => x ? `<td class="r">${x[2] || x[3] ? `${(x[2] ?? 0).toFixed(2)} / ${(x[3] ?? 0).toFixed(2)}` : "–"}</td><td class="r o">${cnt(x[4])}</td><td class="r o">${cnt(x[5])}</td><td class="r">${x[6] ? x[6].toFixed(0) + "%" : "–"}</td>` : '<td class="r">–</td><td class="r o">–</td><td class="r o">–</td><td class="r">–</td>';
    $("opt-c").innerHTML = `<div class="scroll" style="max-height:${all ? "70vh" : "none"}"><table class="mini optc" data-noclip="1"><thead><tr><th colspan="4" class="cs o">Calls</th><th colspan="2" class="cs om">Calls</th><th></th><th colspan="4" class="cs o">Puts</th><th colspan="2" class="cs om">Puts</th></tr><tr>${'<th class="r">Bid / ask</th><th class="r o">Volume</th><th class="r o">Open int.</th><th class="r">IV</th><th class="r k">Strike</th>'}<th class="r">Bid / ask</th><th class="r o">Volume</th><th class="r o">Open int.</th><th class="r">IV</th></tr></thead><tbody>${L.map(k => `<tr class="${k === K[at] ? "atm" : ""}">${f(C[k])}<td class="r k"><b>${k}</b></td>${f(P[k])}</tr>`).join("")}</tbody></table></div>${K.length > 17 ? `<button class="more-rows" type="button">${all ? "Show strikes near the price" : `Show all ${K.length} strikes`}</button>` : ""}`;
    const b = $("opt-c").querySelector(".more-rows"); if (b) b.onclick = () => { $("opt-c").dataset.all = all ? "" : "1"; draw(e); }; };
  draw(J.e); $("opt-e").onchange = async () => { const d = +$("opt-e").value; if (d === J.e.d) return draw(J.e); $("opt-c").innerHTML = '<div class="skel" style="height:200px"></div>'; const X = await getJSON(`/api/options?s=${encodeURIComponent(t)}&d=${d}`); if (CH.sym !== t || +$("opt-e")?.value !== d) return; if (X?.e) draw(X.e); else $("opt-c").innerHTML = '<div class="sub">This expiry isn\'t available right now.</div>'; };
}
async function optShow() {   // #options: the day's activity across the most traded names (docs/options.json)
  const el = $("opt-body"); if (el.dataset.ok) return; el.innerHTML = '<div class="card"><div class="skel" style="height:300px"></div></div>';
  const J = await getJSON("/options.json"); if (!J || !J.rows) { el.innerHTML = '<div class="card empty">Options activity arrives with the next update.</div>'; return; } el.dataset.ok = 1;
  const Rw = J.rows.map(r => ({ ...r, v: r.cv + r.pv, pc: r.cv ? r.pv / r.cv : null, po_: r.co ? r.po / r.co : null }));
  el.innerHTML = `<div class="card"><h2>Volume above open interest <span class="tag">${isoDay(J.traded || J.day)}</span></h2><div class="seg seg-wrap" id="ou-k"><button class="on" data-k="">All</button><button data-k="C">Calls</button><button data-k="P">Puts</button></div><div class="scroll"><table id="ou-t"></table></div>
      <div class="note">More contracts traded that day than were open in the morning, so many are new positions. The data doesn't show who bought and who sold, so a busy call isn't proof that someone is betting on a rise. Contracts of at least 1,000 trades and twice the open interest, largest first. Contracts more than 5% in the money are left out, because those are mostly exercise and arbitrage trades.</div></div>
    <div class="card"><h2>Options by stock <span class="tag">${Rw.length} most traded stocks and ETFs · put/call ${J.pcv} by volume</span></h2><div class="pf-bar"><input class="eq-sel" id="ou-q" placeholder="Ticker or company…"></div><div class="scroll"><table id="os-t"></table></div>
      <div class="note">First ${J.exp} expiries of each. Expected move: the price of the nearest-the-money call plus put, as a share of the stock price. Updated once a day after the close. Open a stock for its full option chain.</div></div>`;
  const ut = k => table($("ou-t"), [{ t: "Stock", k: "0", f: r => `${sym(r[0])}<div class="nm">${esc(NAME[r[0]] || "")}</div>` }, { t: "Contract", k: "2", f: r => `<span class="nowrap">${isoDay(r[2])} $${r[3]} ${r[1] === "C" ? "call" : "put"}</span>` }, { t: "Volume", k: "5", r: 1, f: r => cnt(r[5]) }, { t: "Open interest", k: "6", r: 1, f: r => cnt(r[6]) }, { t: "Price", k: "4", r: 1, f: r => "$" + r[4].toFixed(2) }, { t: "IV", k: "7", r: 1, f: r => r[7] ? r[7].toFixed(0) + "%" : "–" }, { t: "Est. value", k: "8", r: 1, f: r => bigUsd(r[8]) }], J.u.filter(r => !k || r[1] === k), "No contracts.");
  $("ou-k").querySelectorAll("button").forEach(b => b.onclick = () => { $("ou-k").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); ut(b.dataset.k); }); ut("");
  const st = () => { const q = $("ou-q").value.trim().toLowerCase(); table($("os-t"), [{ t: "Stock", k: "s", f: r => `<a class="sym" hre\u0066="#s/${encodeURIComponent(r.s)}/opt">${esc(r.s)}</a><div class="nm">${esc(NAME[r.s] || "")}</div>` }, { t: "Contracts traded", k: "v", r: 1, f: r => cnt(r.v) }, { t: "Put/call, volume", k: "pc", r: 1, f: r => r.pc == null ? "–" : r.pc.toFixed(2) }, { t: "Put/call, open int.", k: "po_", r: 1, f: r => r.po_ == null ? "–" : r.po_.toFixed(2) }, { t: "Implied volatility", k: "iv", r: 1, f: r => r.iv ? r.iv.toFixed(0) + "%" : "–" }, { t: "Expected move", k: "mv", r: 1, f: r => r.mv ? `±${r.mv.toFixed(1)}%<div class="nm">by ${isoDay(r.md)}</div>` : "–" }], Rw.filter(r => !q || r.s.toLowerCase().startsWith(q) || (NAME[r.s] || "").toLowerCase().includes(q)).sort((a, b) => b.v - a.v), "No match."); };
  $("ou-q").oninput = st; st();
}
// ---------- SEC filings: 8-K news, stakes over 5%, IPOs (docs/filings.json) ----------
const K8 = { "1.01": "Signed a major agreement", "1.02": "Ended a major agreement", "1.03": "Bankruptcy", "1.05": "Cybersecurity incident", "2.01": "Completed a purchase or sale", "2.02": "Earnings results", "2.03": "Took on new debt", "2.04": "Debt called early", "2.05": "Restructuring or layoffs", "2.06": "Asset write-down", "3.01": "Delisting notice", "3.02": "Sold unregistered shares", "3.03": "Changed shareholder rights",
  "4.01": "Changed auditor", "4.02": "Past financials can't be relied on", "5.01": "Change of control", "5.02": "Executive or director change", "5.03": "Changed bylaws", "5.07": "Shareholder vote results", "5.08": "Shareholder nominations", "7.01": "Investor update", "8.01": "Other news" };
// Ranking of 8-Ks (rules, shown to the reader): watchlist > rare/serious item > other major event > routine; S&P 500 breaks ties.
const K8_TIER = { "1.03": 4, "4.02": 4, "1.05": 4, "3.01": 4, "5.01": 4, "4.01": 3, "2.06": 3, "2.04": 3, "1.02": 3, "2.05": 3, "1.01": 2, "2.01": 2, "2.03": 2, "3.02": 2, "3.03": 2 };
const k8Rank = (r, wl, sp, n) => { const t = Math.max(0, ...r[3].map(x => K8_TIER[x] || (K8[x] ? 1 : 0))), top = r[3].filter(x => (K8_TIER[x] || (K8[x] ? 1 : 0)) === t && K8[x])[0], w = [];
  if (wl.has(r[1])) w.push("On your watchlist");
  w.push(t === 4 ? "Serious event" : t === 3 ? "Notable event" : t === 2 ? "Major event" : t ? "Routine" : "Exhibits only");
  if (t >= 2 && top) w.push(`${cnt(n[top] || 1)} "${K8[top].toLowerCase()}" filing${n[top] > 1 ? "s" : ""} in 30 days`);
  if (sp.has(r[1])) w.push("S&P 500");
  return { s: (wl.has(r[1]) ? 100 : 0) + t * 10 + (sp.has(r[1]) ? 3 : 0) + 1 - Math.min(n[top] || 1, 999) / 1000, w: w.join(" · ") }; };
const K8_BIG = /^(1\.0[1235]|2\.0[1456]|3\.01|4\.0[12]|5\.01)$/, k8Txt = L => { const T = L.filter(x => K8[x]).map(x => K8[x]); return T.length ? T.join("; ") : "Exhibits only"; };
async function filShow(arg) {
  const el = $("fil-body"); if (!el.dataset.ok) {
    el.innerHTML = '<div class="card"><div class="skel" style="height:300px"></div></div>'; const J = await getJSON("/filings.json"); if (!J || !J.ev) { el.innerHTML = '<div class="card empty">Filings arrive with the next update.</div>'; return; }
    el.dataset.ok = 1; FIL.J = J; const ipoOld = J.ipo_at && Date.now() / 1000 - J.ipo_at > 2 * 86400 ? `not updated since ${new Date(J.ipo_at * 1000).toLocaleDateString("en-US", { month: "short", day: "numeric", timeZone: "America/New_York" })}: the source is not answering` : ""; const all = [...new Set(J.ev.flatMap(r => r[3]))].filter(k => K8[k]).sort();
    el.innerHTML = `<div class="seg seg-wrap" id="fil-k"><button data-k="own">Stakes over 5%</button><button data-k="ev">Company news (8-K)</button><button data-k="ipo">IPO calendar</button></div>
      <div class="card" data-p="own"><h2>13D/13G: new and amended 5%+ stakes <span class="tag">13D and 13G filings</span></h2><div class="flt"><label>Form<select class="eq-sel" id="fo-k"><option value="D">13D: may push for change</option><option value="G">13G: passive</option><option value="">Both</option></select></label><label>Filing<select class="eq-sel" id="fo-a"><option value="">New and updated</option><option value="0">New stakes</option><option value="1">Updates</option></select></label><label>Company or holder<input class="eq-sel" id="fo-q" placeholder="Icahn, AAPL…"></label></div><div class="sub" id="fo-n"></div><div class="scroll" style="max-height:65vh"><table id="fo-t"></table></div>
        <div class="note">Anyone who passes 5% of a company's shares must tell the SEC. A 13D is for holders who may try to influence the company, so it is the form activists use; a 13G is for passive holders. A stake of 0% means the holder sold out. The last 6 months.</div></div>
      <div class="card" data-p="ev"><h2>8-K filings <span class="tag">8-K filings, 30 days</span></h2><div class="flt"><label>Type of news<select class="eq-sel" id="fe-k"><option value="big">Major events</option><option value="">Everything</option>${all.map(k => `<option value="${k}">${K8[k]}</option>`).join("")}</select></label><label>Companies<select class="eq-sel" id="fe-s"><option value="">All</option><option value="sp">S&amp;P 500</option><option value="wl">My watchlist</option></select></label><label>Company<input class="eq-sel" id="fe-q" placeholder="Ticker or name…"></label><label>Order<select class="eq-sel" id="fe-o"><option value="day">Each day, most important first</option><option value="rank">Most important, 30 days</option><option value="new">Newest first</option></select></label></div><div class="sub" id="fe-n"></div><div class="scroll" style="max-height:65vh"><table id="fe-t"></table></div>
        <div class="note">Companies must report important events within four business days. "Major events" are agreements, deals, bankruptcies, layoffs, write-downs, cyber incidents, delisting notices, auditor changes and changes of control. Order: your watchlist first, then rare serious events (bankruptcy, financials that can't be relied on, cyber incidents, delisting notices, changes of control), then auditor changes, write-downs, debt called early, ended agreements and layoffs, then other deals, then routine news. Within a level, S&amp;P 500 companies come first, then the rarer kind of filing. "Why" says which rule placed each filing.</div></div>
      <div data-p="ipo"><div class="card"><h2>Expected IPOs <span class="tag" id="fi-n"></span></h2><div class="flt"><label>Show<select class="eq-sel" id="fi-k"><option value="near">Date, price range or exchange registration</option><option value="">Everyone waiting</option></select></label><label>Type<select class="eq-sel" id="fi-s"><option value="0">Companies</option><option value="1">SPACs</option><option value="">Both</option></select></label><label>Search<input class="eq-sel" id="fi-q" placeholder="Company or ticker"></label></div><div class="scroll"><table id="fi-u"></table></div>
        <div class="note">From each company's own SEC filings and the NYSE and Nasdaq calendars. Most IPOs get an exact date only a few days ahead, and many are delayed or never happen. Raising = shares offered at the middle of the price range. Companies drop off when they start trading, withdraw, or file nothing for 100 days.</div></div><div class="card"><h2>Recently priced <span class="tag">${ipoOld}</span></h2><div class="scroll"><table id="fi-p"></table></div></div><div class="card"><h2>IPO pipeline (S-1/F-1) <span class="tag">${ipoOld}</span></h2><div class="scroll"><table id="fi-f"></table></div><div class="note">SPACs are shell companies that raise money first and look for a business to buy later. Source: Nasdaq.</div></div></div>`;
    $("fil-k").querySelectorAll("button").forEach(b => b.onclick = () => { location.hash = "filings/" + b.dataset.k; });
    const SP = new Set((D.fscreen || []).map(r => r.s)), nm = (t, n) => `${sym(t)}<div class="nm">${esc(NAME[t] || niceName(n))}</div>`, src = { t: "Source", f: r => filing(SEC_URL(r[r.length - 1])) };
    const own = () => { const k = $("fo-k").value, a = $("fo-a").value, q = $("fo-q").value.trim().toLowerCase(), L = J.own.filter(r => (!k || r[4] === k) && (a === "" || r[5] === +a) && (!q || r[1].toLowerCase() === q || (r[2] + " " + r[3]).toLowerCase().includes(q)));
      $("fo-n").textContent = `${cnt(L.length)} filings${L.length > 300 ? ", newest 300 shown" : ""}`; table($("fo-t"), [{ t: "Company", k: "1", f: r => nm(r[1], r[2]) }, { t: "Holder", k: "3", f: r => esc(/[a-z]/.test(r[3]) ? r[3] : niceName(r[3])) }, { t: "Stake", k: "6", r: 1, f: r => r[6] + "%" }, { t: "Shares", k: "7", r: 1, f: r => fmtV(r[7]) }, { t: "Form", k: "4", f: r => `13${r[4]}${r[5] ? ", update" : ", new"}` }, { t: "Filed", k: "0", r: 1, f: r => `<span class="sub nowrap">${isoDay(r[0])}</span>` }, src], L.slice(0, 300), "No filings match."); };
    const K8N = {}; J.ev.forEach(r => new Set(r[3]).forEach(x => K8N[x] = (K8N[x] || 0) + 1));
    const ev = () => { const k = $("fe-k").value, c = $("fe-s").value, o = $("fe-o").value, q = $("fe-q").value.trim().toLowerCase(), wl = new Set(WL), L = J.ev.filter(r => (!k || (k === "big" ? r[3].some(x => K8_BIG.test(x)) : r[3].includes(k))) && (!c || (c === "sp" ? SP.has(r[1]) : wl.has(r[1]))) && (!q || r[1].toLowerCase() === q || r[2].toLowerCase().includes(q)));
      const R = new Map(L.map(r => [r, k8Rank(r, wl, SP, K8N)])); if (o !== "new") L.sort((x, y) => (o === "day" && x[0] !== y[0] ? (x[0] < y[0] ? 1 : -1) : 0) || R.get(y).s - R.get(x).s || (x[0] < y[0] ? 1 : x[0] > y[0] ? -1 : 0));
      $("fe-n").textContent = `${cnt(L.length)} filings${L.length > 300 ? `, ${o === "rank" ? "top" : "newest"} 300 shown` : ""}`; table($("fe-t"), [{ t: "Company", k: "1", f: r => nm(r[1], r[2]) }, { t: "What happened", f: r => esc(k8Txt(r[3])) }, { t: "Why here", f: r => `<span class="sub">${esc(R.get(r).w)}</span>` }, { t: "Filed", k: "0", r: 1, f: r => `<span class="sub nowrap">${isoDay(r[0])}</span>` }, src], L.slice(0, 300), "No filings match."); };
    ["fo-k", "fo-a", "fo-q"].forEach(i => $(i).oninput = own); ["fe-k", "fe-s", "fe-q", "fe-o"].forEach(i => $(i).oninput = ev); own(); ev();
    const I = J.ipo || {}, spac = n => /acquisition|spac\b|blank check/i.test(n) ? ' <span class="sub">SPAC</span>' : "", c = [{ t: "Company", k: "n", f: r => `<b>${esc(r.n)}</b>${spac(r.n)}<div class="nm">${esc(r.s)}${r.x ? " · " + esc(r.x) : ""}</div>` }], pr = { t: "Price", f: r => r.p ? "$" + esc(r.p) : "–", r: 1 }, am = { t: "Raising", k: "v", r: 1, f: r => r.v ? bigUsd(r.v) : "–" }, dt = t => ({ t, k: "d", r: 1, f: r => isoDay(r.d) });
    const PD = [...(I.upcoming || []).filter(u => !(I.pend || []).some(r => r.s && r.s === u.s)).map(u => ({ ...u, w: u.d, pv: u.p, d: null })), ...(I.pend || [])], rg = r => r.lo && r.hi !== r.lo, td = new Date().toISOString().slice(0, 10), p2 = v => "$" + (v % 1 ? v.toFixed(2) : v);
    const late = r => r.w && (r.wk ? new Date(Date.parse(r.w) + 5 * 864e5).toISOString().slice(0, 10) : r.w) < td, md = d => isoDay(d).replace(/, \d{4}$/, "");
    const st = r => r.w ? (late(r) ? `<span class="sub">Was due ${r.wk ? "week of " : ""}${md(r.w)}</span>` : `<b>${r.wk ? "Week of " : ""}${md(r.w)}</b>`) : r.a ? `Registered with exchange ${md(r.a)}` : rg(r) ? "Price range set" : '<span class="sub">No date or price range yet</span>';
    const up = () => { const k = $("fi-k").value, y = $("fi-s").value, q = $("fi-q").value.trim().toLowerCase(), L = PD.filter(r => (q || !k || r.w || r.a || rg(r)) && (q || y === "" || +!!r.sp === +y) && (!q || r.n.toLowerCase().includes(q) || (r.s || "").toLowerCase() === q)); $("fi-n").textContent = `${L.length} of ${PD.length} waiting`;
      table($("fi-u"), [{ t: "Company", k: "n", f: r => `<b>${esc(/[a-z]/.test(r.n) ? r.n : niceName(r.n))}</b>${r.sp ? ' <span class="sub">SPAC</span>' : ""}<div class="nm">${esc([r.s, r.x].filter(Boolean).join(" · "))}</div>` }, { t: "Status", f: st }, { t: "Price", k: "lo", r: 1, f: r => r.pv ? "$" + esc(r.pv) : r.lo ? `<span class="nowrap">${rg(r) ? p2(r.lo) + "–" + p2(r.hi).slice(1) : p2(r.lo)}</span>` : "–" }, am, { t: "Latest filing", k: "d", r: 1, f: r => `<span class="sub nowrap">${isoDay(r.d)}</span>` }, { t: "Source", f: r => r.ref ? filing(SEC_URL(r.ref)) : "" }], L, "No companies match."); };
    ["fi-k", "fi-s", "fi-q"].forEach(i => $(i).oninput = up); up(); table($("fi-p"), [...c, pr, am, dt("Priced")], (I.priced || []).slice(0, 40), "None in the last two months."); table($("fi-f"), [...c, am, dt("Filed")], (I.filed || []).slice(0, 40), "None in the last two months.");
  }
  const k = /^(ev|ipo)$/.test(arg) ? arg : "own"; $("fil-k")?.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.k === k)); el.querySelectorAll("[data-p]").forEach(x => x.hidden = x.dataset.p !== k);
}
const FIL = {};
// ---------- rule tester (docs/tester.js) ----------
let rtP = null; const rtLoad = () => rtP ||= new Promise((ok, no) => { const s = document.createElement("script"); s.src = "/tester.js?v=1"; s.onload = ok; s.onerror = () => { rtP = null; no(); }; document.head.append(s); });
let flP = null; const flLoad = () => flP ||= new Promise((ok, no) => { const s = document.createElement("script"); s.src = "/flow.js?v=1"; s.onload = ok; s.onerror = () => { flP = null; no(); }; document.head.append(s); });
async function flShow(k, arg) {   // signals now, earnings reactions, public flow (docs/flow.js + flow.json)
  const el = $(`fl-${k}-body`); if (!el.innerHTML) el.innerHTML = '<div class="card"><div class="skel" style="height:300px"></div></div>';
  const [J] = await Promise.all([getJSON("/flow.json"), flLoad().catch(() => {})]);
  if (!J || !window.FLW) { el.innerHTML = '<div class="card empty">This page arrives with the next update.</div>'; return; }
  FLW[k](el, J, arg);
}
let tgP = null; const tgLoad = () => tgP ||= new Promise((ok, no) => { const s = document.createElement("script"); s.src = "/together.js?v=1"; s.onload = ok; s.onerror = () => { tgP = null; no(); }; document.head.append(s); });
async function tgShow(k, arg) {   // moving together, data check (docs/together.js + together.json, check.json)
  const el = $(`tg-${k}-body`); if (!el.innerHTML) el.innerHTML = '<div class="card"><div class="skel" style="height:300px"></div></div>';
  const [J] = await Promise.all([getJSON(`/${k}.json`), tgLoad().catch(() => {})]);
  if (!J || !window.TGT) { el.innerHTML = '<div class="card empty">This page arrives with the next update.</div>'; return; }
  TGT[k](el, J, arg);
}
async function rtShow(arg) {
  const el = $("rt-body"); if (el.dataset.arg === arg && el.childElementCount) return; el.dataset.arg = arg;
  try { await rtLoad(); } catch (e) { el.innerHTML = '<div class="card empty">The tester didn\'t load. Reload the page to try again.</div>'; return; }
  RT.mount(el, arg, { prices: s => getJSON(`/api/chart?s=${encodeURIComponent(allCoins[s] && !allStocks[s] ? s + "-USD" : s)}&r=all`), state: q => { el.dataset.arg = q; lastRoute = "tester/" + q; history.replaceState(null, "", location.pathname + "#tester/" + q); } });
}

// ---------- government contractors (docs/gov.json, from USAspending.gov) ----------
async function govShow() {
  const el = $("gov-body"); if (el.dataset.ok) return;
  el.innerHTML = `<div class="card"><div class="skel" style="height:240px"></div></div>`;
  const G = await getJSON("/gov.json");
  if (!G) { el.innerHTML = `<div class="card empty">Contract data arrives with the next update.</div>`; return; }
  el.dataset.ok = 1;
  const nm = Object.fromEntries(G.co.map(x => [x.t, x.n])), live = t => `<span data-lc="${esc(t)}">${pct(TODAY[t] ?? null)}</span>`;
  const mon = d => new Date(d + "T12:00:00Z").toLocaleDateString("en-US", { month: "short", year: "numeric", timeZone: "UTC" }), co = G.co.map(x => ({ ...x, g: x.p && x.p >= 1e8 ? (x.c / x.p - 1) * 100 : null }));
  const F = ((D.funds || {}).all || []).filter(f => f.category === "Defense");
  el.innerHTML = `<div class="card"><h2>Largest listed contractors <span class="tag">${co.length} companies · ${mon(G.from)} – ${mon(G.to)}</span></h2>
      <div class="pf-bar"><input class="eq-sel" id="gov-q" placeholder="Filter by company or ticker…" style="min-width:220px"></div><div class="scroll"><table id="gov-t"></table></div>
      <div class="note">Contract dollars the government committed in those 12 months, less cancellations, compared with the 12 months before. Grants and benefit payments aren't included. Contracts often pay out over several years, so the share of sales is a rough guide to how much a company depends on the government. The period ends where defense contracts, published about 90 days late, are complete.</div></div>
    <div class="card"><h2>Latest contracts of $25M+</h2><div class="seg seg-wrap" id="gov-f"><button class="on" data-k="">All</button><button data-k="new">New contracts</button><button data-k="dod">Defense</button><button data-k="civ">Other agencies</button></div>
      <div class="scroll"><table id="gov-a"></table></div>
      <div class="note">"Change" means money added to an existing contract. Defense contracts are published about 90 days after signing${G.dod_to ? ` (latest here: ${isoDay(G.dod_to)})` : ""}; other agencies take a few days.</div></div>
    ${F.length ? `<div class="card"><h2>Defense ETFs</h2><div class="scroll"><table id="gov-e"></table></div><div class="note">Funds that hold many defense companies at once. They move with government budgets, and they can fall further than the market: in early 2020 ITA dropped 51%, the S&amp;P 500 34%.</div></div>` : ""}`;
  const draw = () => { const q = $("gov-q").value.trim().toLowerCase();
    table($("gov-t"), [
      {k: "t", t: "Company", f: x => `${sym(x.t)}<div class="nm">${esc(x.n)}</div>`},
      {k: "c", t: "Contracts, 12 months", r: 1, f: x => bigUsd(x.c)}, {k: "p", t: "Prior 12 mo.", r: 1, f: x => x.p ? bigUsd(x.p) : "–"}, {k: "g", t: "Change", r: 1, f: x => x.g == null ? "–" : x.g > 400 ? "5x+" : pct(x.g)},
      {k: "sh", t: "% of revenue", r: 1, f: x => x.sh == null ? "–" : x.sh < 1 ? "<1%" : x.sh.toFixed(0) + "%"}, {k: "cap", t: "Market cap", r: 1, f: x => bigUsd(x.cap)}, {t: "Today", r: 1, f: x => live(x.t)},
    ], co.filter(x => !q || (x.t + " " + x.n).toLowerCase().includes(q)), "No match."); };
  $("gov-q").oninput = draw; draw();
  const aw = k => table($("gov-a"), [
    {k: "d", t: "Signed", f: x => `<span class="sub">${isoDay(x.d)}</span>`}, {k: "t", t: "Company", f: x => `${sym(x.t)}<div class="nm">${esc(nm[x.t] || "")}</div>`}, {k: "a", t: "Amount", r: 1, f: x => bigUsd(x.a)},
    {t: "Type", f: x => x.new ? "New" : "Change"}, {k: "ag", t: "Agency", f: x => esc(x.ag)}, {t: "For", f: x => `<span class="sub gov-w">${esc(x.w)}</span>`},
  ], G.aw.filter(x => !k || (k === "new" ? x.new : k === "dod" ? x.dod : !x.dod)));
  $("gov-f").querySelectorAll("button").forEach(b => b.onclick = () => { $("gov-f").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); aw(b.dataset.k); }); aw("");
  if (F.length) table($("gov-e"), [
    {k: "symbol", t: "Fund", f: f => `${sym(f.symbol)}<div class="nm">${esc(f.name || "")}</div>`}, {k: "expense", t: "Yearly fee", r: 1, f: f => f.expense == null ? "–" : f.expense.toFixed(2) + "%"}, {k: "aum", t: "Size", r: 1, f: f => bigUsd(f.aum)},
    {k: "ytd", t: "YTD", r: 1, f: f => pct(f.ytd)}, {k: "y1", t: "1 year", r: 1, f: f => pct(f.y1)}, {k: "r5", t: "5 years, a year", r: 1, f: f => pct(f.r5)}, {k: "d1", t: "Today", r: 1, f: f => `<span data-lc="${esc(f.symbol)}">${pct(f.d1)}</span>`},
  ], F);
}

// ---------- Congress portfolios ----------
async function polShow(sl) {
  const el = $("pol-body"), F = fltP(sl); LQ.unsub("pol"); if (/=/.test(sl || "")) sl = "";   // "h=Senate&y=BUY": the list with filters
  el.innerHTML = `<div class="card"><div class="skel" style="height:240px"></div></div>`;
  const C = await getJSON("/congress.json");
  if (!C) { el.innerHTML = `<div class="card empty">Congress portfolio data arrives with the next update.</div>`; return; }
  const note = `<div class="note">From STOCK Act periodic transaction reports filed with the Clerk of the House and the Senate (last 2 years). Members report trades in dollar ranges, up to 45 days late;
    amounts here use the middle of each range. "Estimated position" = disclosed buys minus sells, so stock owned before the window, in funds, or never traded isn't included. It is not their full portfolio.</div>`;
  if (!sl) {
    setTitle("Congress stock portfolios · Capital Circuit");
    const tick = {};
    for (const p of C.people) for (const q of p.pos) { const x = tick[q.t] ||= { t: q.t, net: 0, who: 0 }; x.net += q.net; if (q.net > 0) x.who++; }
    const most = Object.values(tick).filter(x => x.net > 0).sort((a, b) => b.who - a.who || b.net - a.net).slice(0, 40);
    el.innerHTML = pageHead("Smart money", "Congress portfolios", `${C.people.filter(p => p.chamber !== "Senate").length} House members and ${C.people.filter(p => p.chamber === "Senate").length} senators · ${C.trades.length.toLocaleString("en-US")} disclosed trades`, ["#", "Overview"])
      + `<div class="card"><h2>Largest congressional holdings <span class="tag">size = estimated net buying · color = today's move</span></h2><div id="pol-heat"></div></div>
      <div class="card"><h2>Latest trades <span class="tag">two years of reports</span></h2><div class="flt"><label>Chamber<select class="eq-sel" id="ct-h"><option value="">House and Senate</option><option>House</option><option>Senate</option></select></label><label>Type<select class="eq-sel" id="ct-y"><option value="">Buys and sells</option><option value="BUY">Buys</option><option value="SELL">Sells</option></select></label>
        <label>At least<select class="eq-sel" id="ct-v"><option value="0">Any size</option><option value="15001">$15K</option><option value="50001">$50K</option><option value="100001">$100K</option><option value="250001">$250K</option><option value="1000001">$1M</option></select></label>
        <label>Reported in<select class="eq-sel" id="ct-p"><option value="">2 years</option><option value="7">7 days</option><option value="30">30 days</option><option value="90">3 months</option><option value="180">6 months</option><option value="365">1 year</option></select></label><label>Sector or group<select class="eq-sel" id="ct-s">${secOpts(Object.values(C.tk || {}).map(x => x[1]))}</select></label>
        <label>Member or ticker<input class="eq-sel" id="ct-q" placeholder="Pelosi, NVDA…" autocomplete="off"></label></div><div class="flt-n"><span class="sub" id="ct-n"></span><span class="xbar" id="ct-x"></span></div><div class="fchips" id="ct-sv" hidden></div>
        <div class="scroll" style="max-height:60vh"><table id="ct-t"></table></div><div class="note">"Reported after" is the time between the trade and the public report. The usual limit is 45 days; longer gaps are marked red, though some filers get extensions. "Amended" means the member filed a correction; the corrected trade is shown. Senate reports open on the Senate's site, which asks you to accept its terms first. Senators' reports filed on paper are scans we can't read, so those trades are missing.</div></div>
      <div class="card"><h2>Members</h2><div class="pf-bar"><input class="eq-sel" id="pol-q" placeholder="Filter by name or state…" style="min-width:220px"></div><div class="scroll" style="max-height:75vh"><table id="pol-list"></table></div>${note}</div>`;
    const drawHeat = () => heatInto($("pol-heat"), most.filter(x => PRICE[x.t] || LQ.data[x.t]).map(x => ({ t: x.t, w: x.net, who: x.who })), x => `${x.who} members, ~${bigUsd(x.w)} net`);
    drawHeat(); LQ.sub("pol", most.map(x => x.t), drawHeat);
    const draw = () => { const q = ($("pol-q").value || "").toLowerCase();
      table($("pol-list"), [
        {k: "name", t: "Member", f: p => `<a class="sym" hre\u0066="#politicians/${encodeURIComponent(p.slug)}">${esc(cleanMember(p.name))}</a><div class="nm">${esc(p.chamber)} · ${esc(p.district)}</div>`},
        {k: "trades", t: "Trades", r: 1, f: p => p.trades},
        {k: "buys", t: "Buys / sells", r: 1, f: p => `<span class="up">${p.buys}</span> / <span class="down">${p.sells}</span>`},
        {k: "vol", t: "Disclosed volume", r: 1, f: p => "~" + bigUsd(p.vol)},
        {k: "est", t: "Est. holdings", r: 1, f: p => p.est ? "~" + bigUsd(p.est) : "–"},
        {t: "Top positions", f: p => p.pos.filter(q => q.net > 0).slice(0, 4).map(q => sym(q.t)).join(" ")},
        {k: "last", t: "Last filing", r: 1, f: p => `<span class="sub">${isoDay(p.last)}</span>`},
      ], C.people.filter(p => !q || (p.name + " " + p.district + " " + p.chamber).toLowerCase().includes(q)));
    };
    $("pol-q").oninput = draw; draw();
    const CH_OF = Object.fromEntries(C.people.map(p => [p.name, p.chamber])), SL = Object.fromEntries(C.people.map(p => [p.name, p.slug])), low = a => +((a || "").match(/[\d,]+/) || ["0"])[0].replace(/,/g, ""), seenT = new Set();
    const CT = C.trades.filter(t => { const k = [t.p, t.t, t.ty, t.d, t.amt, t.o].join("|"); return !seenT.has(k) && seenT.add(k); }).map(t => ({ ...t, lo: low(t.amt), lag: lagDays(t.d, t.f) })).sort((a, b) => (b.f + b.d).localeCompare(a.f + a.d));
    let cur = [];
    const ct = () => { const y = $("ct-y").value, v = +$("ct-v").value, q = $("ct-q").value.trim().toLowerCase();
      const h = $("ct-h").value, pd = +$("ct-p").value, se = $("ct-s").value, from = pd ? new Date(Date.now() - pd * 864e5).toISOString().slice(0, 10) : ""; keepLink("politicians", fltQ({ h, y, v: v || "", p: pd || "", s: se, q: $("ct-q").value.trim() }));
      cur = CT.filter(t => (!h || CH_OF[t.p] === h) && (!y || t.ty === y) && t.f >= from && (!se || inSec(se, t.t, ((C.tk || {})[t.t] || [])[1], ((C.tk || {})[t.t] || [])[2])) && t.lo >= v && (!q || (t.t || "").toLowerCase() === q || (t.p + " " + cleanMember(t.p)).toLowerCase().includes(q)));
      $("ct-n").textContent = `${cur.length.toLocaleString("en-US")} trades${cur.length > 300 ? ", newest 300 shown" : ""}`;
      table($("ct-t"), [{k: "p", t: "Member", f: t => `<a class="sym" hre\u0066="#politicians/${encodeURIComponent(SL[t.p] || "")}">${esc(cleanMember(t.p))}</a><div class="nm">${esc(CH_OF[t.p] || "")}${t.o && t.o !== "Self" ? " · " + esc(t.o) : ""}</div>`}, {k: "t", t: "Stock", f: t => `${sym(t.t)}<div class="nm">${esc(NAME[t.t] || t.a || "")}</div>`},
        {k: "ty", t: "Type", f: t => `<span class="${t.ty === "BUY" ? "up" : t.ty === "SELL" ? "down" : ""}">${t.ty === "BUY" ? "Buy" : t.ty === "SELL" ? "Sell" : esc(t.ty)}</span>${fixedTag(t.am, "The member")}`}, {k: "lo", t: "Amount", r: 1, f: t => `<span class="nowrap">${esc(String(t.amt).replace(/\$([\d,]+)/g, (m, n) => "$" + shortAmt(+n.replace(/,/g, ""))).replace(/\s*-\s*/, "–"))}</span>`},
        {k: "d", t: "Traded", r: 1, f: t => `<span class="sub nowrap">${isoDay(t.d)}</span>`}, {k: "f", t: "Reported", r: 1, f: t => `<span class="sub nowrap">${isoDay(t.f)}</span>`}, {k: "lag", t: "Disclosure lag", r: 1, f: t => lagTxt(t.lag)}, {k: "r", t: "Return since buy", r: 1, f: t => sg(t.r)}, {t: "Source", f: t => filing(t.u && CLERK_URL(t.u))}], cur.slice(0, 300), "No trades match."); };
    for (const [id, v] of [["ct-h", F.h], ["ct-y", F.y], ["ct-s", F.s]]) { $(id).value = v || ""; if ($(id).selectedIndex < 0) $(id).value = ""; }
    pickSel($("ct-v"), +F.v || 0, usd(+F.v)); pickSel($("ct-p"), +F.p || "", `${+F.p} days`); $("ct-q").value = F.q || "";
    $("ct-h").onchange = $("ct-y").onchange = $("ct-v").onchange = $("ct-p").onchange = $("ct-s").onchange = $("ct-q").oninput = ct; ct();
    if (Object.keys(F).length) setTimeout(() => $("ct-t").closest(".card").scrollIntoView({ block: "start" }), 60);
    xbar($("ct-x"), "congress-trades", () => [["member", "chamber", "owner", "ticker", "asset", "type", "amount", "traded", "reported", "amended", "filing"], cur.map(t => [cleanMember(t.p), CH_OF[t.p], t.o, t.t, t.a, t.ty, t.amt, t.d, t.f, t.am ? "yes" : "", t.u ? CLERK_URL(t.u) : ""])], () => flChips($("ct-sv"), "politicians"));
    return;
  }
  const p = C.people.find(x => x.slug === sl);
  if (!p) { el.innerHTML = `<div class="card empty">No disclosed trades for this member.</div>`; return; }
  setTitle(`${p.name} stock trades & portfolio · Capital Circuit`);
  const held = p.pos.filter(q => q.net > 0), tr = C.trades.filter(t => t.p === p.name);
  const buysR = tr.filter(t => t.r != null), avg = buysR.length ? buysR.reduce((a, t) => a + t.r, 0) / buysR.length : null;
  el.innerHTML = pageHead("Congress · " + p.chamber, cleanMember(p.name), esc(p.district), ["#politicians", "All members"])
    + `<div class="card">${statRow([["Disclosed trades", p.trades], ["Buys / sells", `<span class="up">${p.buys}</span> / <span class="down">${p.sells}</span>`],
      ["Disclosed volume", "~" + bigUsd(p.vol)], ["Est. holdings", p.est ? "~" + bigUsd(p.est) : "–"],
      ["Avg. move since buys", avg == null ? "–" : sg(avg)], ["Last filing", isoDay(p.last)]])}</div>
    ${held.length ? `<div class="card"><h2>Estimated positions <span class="tag">size = net disclosed buying · color = today's move · live</span></h2><div id="pol-heat"></div></div>` : ""}
    <div class="card"><div class="seg" id="pol-tabs"><button class="on" data-k="pos">Positions</button><button data-k="tr">All trades</button></div>
      <div class="scroll" style="max-height:70vh"><table id="pol-table"></table></div>${note}</div>`;
  const drawHeat = () => { if ($("pol-heat")) heatInto($("pol-heat"), held.map(q => ({ t: q.t, w: q.net })), x => `~${bigUsd(x.w)} net bought`); };
  drawHeat(); LQ.sub("pol", held.map(q => q.t).slice(0, 80), drawHeat);
  const tab = k => k === "pos" ? table($("pol-table"), [
      {k: "t", t: "Stock", f: q => `${sym(q.t)}<div class="nm">${esc(q.a || NAME[q.t] || "")}</div>`},
      {k: "net", t: "Est. net bought", r: 1, f: q => q.net > 0 ? `<span class="up">~${bigUsd(q.net)}</span>` : q.net < 0 ? `<span class="down">~−${bigUsd(-q.net)}</span>` : "–"},
      {k: "b", t: "Buys / sells", r: 1, f: q => `${q.b} / ${q.s}`},
      {k: "first", t: "First trade", r: 1, f: q => `<span class="sub">${isoDay(q.first)}</span>`},
      {k: "last", t: "Last trade", r: 1, f: q => `<span class="sub">${isoDay(q.last)}</span>`},
      {k: "chg", t: "Since first trade", r: 1, f: q => sg(q.chg)},
      {k: "mv", t: "Today", r: 1, f: q => sg(mvNow(q.t), 2)},
    ], p.pos.map(q => ({ ...q, mv: mvNow(q.t) })))
    : table($("pol-table"), [
      {k: "d", t: "Traded", f: t => `${isoDay(t.d)}<div class="nm">reported after ${lagDays(t.d, t.f)} days ${filing(t.u && CLERK_URL(t.u))}</div>`},
      {k: "t", t: "Stock", f: t => `${sym(t.t)}<div class="nm">${esc(t.a)}</div>`},
      {k: "ty", t: "Type", f: t => `<span class="badge ${t.ty === "BUY" ? "up" : t.ty === "SELL" ? "down" : ""}">${esc(t.ty)}</span>`},
      {k: "amt", t: "Amount", f: t => `<span class="sub">${esc(t.amt)}</span>`},
      {k: "o", t: "Owner", f: t => `<span class="sub">${esc(t.o || "Self")}</span>`},
      {k: "r", t: "Return since buy", r: 1, f: t => t.r == null ? '<span class="sub">–</span>' : sg(t.r)},
    ], tr);
  $("pol-tabs").querySelectorAll("button").forEach(b => b.onclick = () => { $("pol-tabs").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); tab(b.dataset.k); });
  tab("pos");
}

// ---------- Sector pages ----------
const SECTOR_ETF = { "Information Technology": "XLK", "Health Care": "XLV", "Financials": "XLF", "Consumer Discretionary": "XLY", "Communication Services": "XLC",
  "Industrials": "XLI", "Consumer Staples": "XLP", "Energy": "XLE", "Utilities": "XLU", "Real Estate": "XLRE", "Materials": "XLB" };
const secHref = n => "#sector/" + encodeURIComponent(n);
function secShow(name) {
  const el = $("sec-body"); LQ.unsub("sec");
  const secs = (D.screener || {}).sectors || [];
  if (!name || !secs.some(s => s.sector === name)) {
    el.innerHTML = pageHead("Markets", "Sectors", "S&amp;P 500 sectors, today", ["#", "Overview"]) + `<div class="card"><div class="sec-grid">${secs.map(s =>
      `<a class="sec-tile" hre\u0066="${secHref(s.sector)}" style="background:${heatColor(s.d1)}"><b>${esc(s.sector)}</b><span>${sgn(s.d1)}</span><small>5D ${sgn(s.d5)} · ${s.count} stocks</small></a>`).join("")}</div></div>`;
    setTitle("S&P 500 sectors · Capital Circuit"); return;
  }
  setTitle(`${name} sector stocks today · Capital Circuit`);
  const s = secs.find(x => x.sector === name), rows = (D.fscreen || []).filter(r => r.sec === name), etf = SECTOR_ETF[name];
  const cap = rows.reduce((a, r) => a + (r.cap || 0), 0), up = rows.filter(r => (r.d1 || 0) > 0).length;
  el.innerHTML = pageHead("Sector", name, `${rows.length} S&amp;P 500 companies${etf ? ` · sector ETF ${sym(etf)}` : ""}`, ["#sector", "All sectors"])
    + `<div class="card">${statRow([["Avg. move today", sgn(s.d1), s.d1 >= 0 ? "up" : "down"], ["5 days", sgn(s.d5), s.d5 >= 0 ? "up" : "down"], ["Up / down", `<span class="up">${up}</span> / <span class="down">${rows.length - up}</span>`],
      ["Combined market cap", cap ? bigUsd(cap) : "–"], etf ? ["Sector ETF", `<span data-lp="${etf}" data-f="money">${money(PRICE[etf])}</span> <span data-lc="${etf}" data-f="plain"></span>`] : null])}</div>
    <div class="grid g2b"><div class="card"><h2>Heatmap <span class="tag">size = market cap · color = today's move · live</span></h2><div id="sec-heat"></div></div>
      <div class="card"><h2>Sector news</h2><div id="sec-news"><div class="skel" style="height:160px"></div></div></div></div>
    <div class="card"><div class="seg seg-wrap" id="sec-tabs">${[["cap", "Biggest"], ["up", "Top gainers"], ["down", "Top losers"], ["dv", "Highest volume"], ["rv", "Unusual volume"], ["m3", "Best 3 months"], ["dy", "Highest dividend"]]
      .map(([k, t], i) => `<button class="${i ? "" : "on"}" data-k="${k}">${t}</button>`).join("")}</div><div class="scroll" style="max-height:70vh"><table id="sec-table"></table></div>
      <div class="note">Volume = today's dollar volume (shares × price). Unusual volume = today's shares vs the 20-day average.</div></div>`;
  const heat = () => heatInto($("sec-heat"), rows.filter(r => r.cap).map(r => ({ t: r.s, w: r.cap })), x => bigUsd(x.w));
  heat(); LQ.sub("sec", rows.map(r => r.s), heat);
  const sorters = { cap: (a, b) => (b.cap || 0) - (a.cap || 0), up: (a, b) => (b.d1 ?? -1e9) - (a.d1 ?? -1e9), down: (a, b) => (a.d1 ?? 1e9) - (b.d1 ?? 1e9),
    dv: (a, b) => (b.dv || 0) - (a.dv || 0), rv: (a, b) => (b.rv || 0) - (a.rv || 0), m3: (a, b) => (b.m3 ?? -1e9) - (a.m3 ?? -1e9), dy: (a, b) => (b.dy ?? -1) - (a.dy ?? -1) };
  const tab = k => table($("sec-table"), [
    {k: "rk", t: "#", r: 1, f: r => `<span class="sub">${r.rk}</span>`},
    {k: "s", t: "Company", f: r => `${sym(r.s)}<div class="nm">${esc(r.n || "")}</div>`},
    {k: "p", t: "Price", r: 1, f: r => `<span data-lp="${esc(r.s)}" data-f="money">${money(r.p)}</span>`},
    {k: "d1", t: "Today", r: 1, f: r => `<span data-lc="${esc(r.s)}" data-f="plain">${sg(r.d1, 2)}</span>`},
    {k: "cap", t: "Mkt cap", r: 1, f: r => r.cap ? bigUsd(r.cap) : "–"},
    {k: "dv", t: "$ volume", r: 1, f: r => r.dv ? bigUsd(r.dv) : "–"},
    {k: "rv", t: "Rel. vol", r: 1, f: r => r.rv == null ? "–" : `<span class="${r.rv >= 2 ? "hl" : ""}">${r.rv.toFixed(2)}×</span>`},
    {k: "pe", t: "P/E", r: 1, f: r => f1(r.pe)},
    {k: "dy", t: "Div yield", r: 1, f: r => f1(r.dy, 2, "%")},
    {k: "m3", t: "3M", r: 1, f: r => sg(r.m3)},
  ], rows.slice().sort(sorters[k]).map((r, i) => ({ ...r, rk: i + 1 })));
  $("sec-tabs").querySelectorAll("button").forEach(b => b.onclick = () => { $("sec-tabs").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); tab(b.dataset.k); });
  tab("cap");
  // news: the sector ETF's headlines + headlines on today's biggest movers in the sector
  const movers = ((D.screener || {}).all || []).filter(r => r.sector === name && r.news).map(r => ({ title: r.news.title, publisher: r.symbol, sym: r.symbol }));
  const show = list => { $("sec-news").innerHTML = list.length ? `<ul class="newsl">${list.slice(0, 10).map(n => `<li>${n.sym ? `<a class="chip" hre\u0066="#s/${encodeURIComponent(n.sym)}">${esc(n.sym)}</a> ` : ""}${esc(n.title)}${n.publisher && !n.sym ? ` <span class="sub">· ${esc(n.publisher)}</span>` : ""}</li>`).join("")}</ul>` : `<div class="sub">No sector headlines right now.</div>`; };
  show(movers);
  if (etf && location.protocol.startsWith("http")) getJSON(`/api/info?s=${etf}`).then(j => { if (j && $("sec-news")) show([...movers, ...(j.news || []).map(n => ({ title: n.title, publisher: n.publisher }))]); });
}

// ---------- Leaderboards (SEC financials) ----------
const LB = [
  ["bs", "Strongest balance sheet", "Score 0-100: liquidity, low debt, net cash vs size and free cash flow", -1, v => v == null ? "–" : `<b>${v}</b><span class="sub">/100</span>`],
  ["fcf", "Most free cash flow", "Operating cash flow minus capital spending, last 12 months", -1, v => sUsd(v)],
  ["fcf_y", "Highest FCF yield", "Free cash flow ÷ market cap", -1, v => f1(v, 1, "%")],
  ["net_cash", "Most net cash", "Cash minus long-term debt", -1, v => sUsd(v)],
  ["cash", "Biggest cash pile", "Cash and equivalents, latest quarter", -1, v => sUsd(v)],
  ["cr", "Best liquidity", "Current assets ÷ current liabilities", -1, v => f1(v, 2, "×")],
  ["de", "Lowest debt", "Long-term debt ÷ equity (companies with positive equity)", 1, v => f1(v, 2, "×")],
  ["ni", "Most profitable", "Net income, last 12 months", -1, v => sUsd(v)],
  ["roe", "Highest return on equity", "Net income ÷ shareholders' equity", -1, v => f1(v, 1, "%")],
  ["roa", "Highest return on assets", "Net income ÷ total assets", -1, v => f1(v, 1, "%")],
  ["om", "Highest operating margin", "Operating income ÷ revenue", -1, v => f1(v, 1, "%")],
  ["fcf_m", "Highest FCF margin", "Free cash flow ÷ revenue", -1, v => f1(v, 1, "%")],
  ["rev_g", "Fastest revenue growth", "Last 12 months vs the 12 months before", -1, v => sg(v)],
  ["bb", "Biggest buybacks", "Cash spent repurchasing stock, last 12 months", -1, v => sUsd(v)],
  ["sh_y", "Highest shareholder yield", "(Dividends + buybacks) ÷ market cap", -1, v => f1(v, 1, "%")],
  ["dy", "Highest dividend yield", "Dividends paid ÷ market cap", -1, v => f1(v, 2, "%")],
  ["pe", "Lowest P/E", "Price ÷ earnings per share (profitable companies)", 1, v => f1(v, 1)],
];
let LBS = (() => { try { return { b: "bs", sec: "", cap: 0, n: 25, ...JSON.parse(localStorage.getItem("cc-leaders-v1") || "{}") }; } catch (e) { return { b: "bs", sec: "", cap: 0, n: 25 }; } })();
function ldShow(b) {
  if (b && LB.some(x => x[0] === b)) LBS.b = b;
  try { localStorage.setItem("cc-leaders-v1", JSON.stringify(LBS)); } catch (e) {}
  setTitle("Stock leaderboards: balance sheet, cash flow, margins · Capital Circuit");
  const el = $("ld-body"), def = LB.find(x => x[0] === LBS.b);
  const secs = [...new Set((D.fscreen || []).map(r => r.sec).filter(s => s && s !== "Watchlist"))].sort();
  if (!$("ld-table")) el.innerHTML = pageHead("Fundamentals", "Leaderboards", "The S&amp;P 500 ranked by financial strength, from SEC filings", ["#screener", "Stock screener"])
    + `<div class="card"><div class="seg seg-wrap" id="ld-boards"></div>
      <div class="pf-bar"><select class="eq-sel" id="ld-sec"><option value="">All sectors</option>${secs.map(s => `<option>${esc(s)}</option>`).join("")}</select>
        <select class="eq-sel" id="ld-cap"><option value="0">Any size</option><option value="10">$10B+</option><option value="50">$50B+</option><option value="200">$200B+</option></select>
        <select class="eq-sel" id="ld-n"><option>25</option><option>50</option><option>100</option><option value="999">All</option></select></div>
      <h2 id="ld-title" style="margin-top:12px"></h2><div class="scroll" style="max-height:75vh"><table id="ld-table"></table></div>
      <div class="note">From SEC 10-K / 10-Q filings (trailing 12 months, balance sheet = latest quarter), refreshed daily. Banks and insurers don't report current
        assets and liabilities, so they get no liquidity ratio or balance-sheet score. Click a column header to re-sort.</div></div>`;
  $("ld-boards").innerHTML = LB.map(x => `<button class="${x[0] === LBS.b ? "on" : ""}" data-b="${x[0]}">${esc(x[1])}</button>`).join("");
  $("ld-boards").querySelectorAll("button").forEach(btn => btn.onclick = () => { location.hash = "leaders/" + btn.dataset.b; });
  $("ld-sec").value = LBS.sec; $("ld-cap").value = String(LBS.cap); $("ld-n").value = String(LBS.n);
  $("ld-sec").onchange = e => { LBS.sec = e.target.value; ldShow(); }; $("ld-cap").onchange = e => { LBS.cap = +e.target.value; ldShow(); }; $("ld-n").onchange = e => { LBS.n = +e.target.value; ldShow(); };
  const [k, title, desc, dir, fmt] = def;
  $("ld-title").innerHTML = `${esc(title)} <span class="tag">${esc(desc)}</span>`;
  const rows = (D.fscreen || []).filter(r => r[k] != null && (!LBS.sec || r.sec === LBS.sec) && (r.cap || 0) / 1e9 >= LBS.cap && (k !== "pe" || r[k] > 0))
    .sort((a, b) => (a[k] - b[k]) * dir).slice(0, LBS.n).map((r, i) => ({ ...r, rk: i + 1 }));
  const col = (kk, t, f) => ({ k: kk, t: kk === k ? `<span class="hl">${t}</span>` : t, r: 1, f });
  table($("ld-table"), [
    {k: "rk", t: "#", r: 1, f: r => `<span class="sub">${r.rk}</span>`},
    {k: "s", t: "Company", f: r => `${sym(r.s)}<div class="nm">${esc(r.n || "")} · ${esc(r.sec || "")}</div>`},
    {k, t: `<span class="hl">${esc(title.replace(/^(Most|Highest|Biggest|Best|Lowest|Fastest|Strongest) /, ""))}</span>`, r: 1, f: r => `<span class="lbv">${fmt(r[k])}</span>`},
    ...[["cap", "Mkt cap", r => r.cap ? bigUsd(r.cap) : "–"], ["fcf", "FCF", r => sUsd(r.fcf)], ["net_cash", "Net cash", r => sUsd(r.net_cash)], ["cr", "Current ratio", r => f1(r.cr, 2, "×")],
      ["de", "Debt/Eq", r => f1(r.de, 2, "×")], ["roe", "ROE", r => f1(r.roe, 1, "%")], ["om", "Op margin", r => f1(r.om, 1, "%")], ["rev_g", "Rev growth", r => sg(r.rev_g)],
      ["d1", "Today", r => `<span data-lc="${esc(r.s)}" data-f="plain">${sg(r.d1, 2)}</span>`]].filter(([kk]) => kk !== k).map(([kk, t, f]) => col(kk, t, f)),
  ], rows, (D.fscreen || []).some(r => r[k] != null) ? "No companies match these filters." : "This leaderboard fills in with the next daily financials update.");
}

// ---------- short interest + short volume (stock page) ----------
async function drawShort(sym0, S0) {
  const card = $("pg-short-card"), el = $("pg-short");
  const sv = await getJSON("/short.json"), v = sv?.s?.[sym0];
  if (CH.sym !== sym0) return;
  const has = S0 && (S0.shares || S0.pctFloat != null);
  if (!has && !v) { card.hidden = true; return; }
  card.hidden = false;
  let html = "";
  if (has) {
    const ch = S0.prior ? (S0.shares / S0.prior - 1) * 100 : null;
    html += statRow([["Short % of float", S0.pctFloat != null ? (S0.pctFloat * 100).toFixed(2) + "%" : "–", S0.pctFloat >= 0.1 ? "down" : ""],
      ["Shares short", shNum(S0.shares)], ["Days to cover", S0.days != null ? S0.days.toFixed(1) : "–"],
      ["vs prior month", ch == null ? "–" : sg(ch)]]);
    html += `<div class="sub" style="margin:6px 0 4px">Short interest as of ${S0.date ? fDate(S0.date) : "–"}${S0.priorDate ? ` (prior: ${fDate(S0.priorDate)})` : ""}. Exchanges publish it twice a month.</div>`;
  }
  if (v) {
    const days = sv.dates.map((d, i) => ({ d, x: v[i] })).filter(o => o.x && o.x[1] > 0), pcts = days.map(o => o.x[0] / o.x[1] * 100);
    const avg = pcts.reduce((a, b) => a + b, 0) / (pcts.length || 1), W = 600, H = 120, bw = W / Math.max(days.length, 1);
    html += `<h3 class="h3s">Daily short-sale volume <span class="sub">share of each day's volume sold short · ${days.length}-day avg ${avg.toFixed(1)}%</span></h3>
      <svg viewBox="0 0 ${W} ${H + 18}" class="svbars" preserveAspectRatio="none">${pcts.map((p, i) => { const h = p / 100 * H;
        return `<rect x="${i * bw + 2}" y="${H - h}" width="${bw - 4}" height="${h}" rx="2" fill="${p > avg ? "var(--down)" : "var(--accent)"}" opacity=".85"><title>${days[i].d}: ${p.toFixed(1)}% short (${shNum(days[i].x[0])} of ${shNum(days[i].x[1])})</title></rect>`; }).join("")}
        <line x1="0" x2="${W}" y1="${H - avg / 100 * H}" y2="${H - avg / 100 * H}" stroke="var(--muted)" stroke-dasharray="4 4"/>
        <text x="2" y="${H + 14}" fill="var(--muted)" font-size="11">${isoDay(days[0]?.d)}</text><text x="${W - 2}" y="${H + 14}" fill="var(--muted)" font-size="11" text-anchor="end">${isoDay(days.at(-1)?.d)}</text></svg>
      <div class="note">FINRA Reg SHO daily short-sale volume (FINRA-reported venues). It counts trades marked short that day, including market makers' hedging, so ~40-50% is normal; it is not the same as short interest.</div>`;
  }
  el.innerHTML = html;
}

// ---------- light / dark theme ----------
(function () {
  const btn = $("theme-btn"); if (!btn) return;
  const cur = () => document.documentElement.dataset.theme || (window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  btn.onclick = () => { const t = cur() === "dark" ? "light" : "dark"; document.documentElement.dataset.theme = t;
    try { localStorage.setItem("cc-theme", t); } catch (e) {} };
})();

// ---------- own heatmaps (Markets tab) ----------
let marketsLoaded = false;
function heatColor(v) {  // Finviz-style solid scale: neutral grey -> green / red, readable with white text on any theme
  if (v == null) return "rgb(60,63,69)";
  const a = Math.pow(Math.min(Math.abs(v) / 3, 1), 0.75), base = [52, 55, 61], to = v >= 0 ? [32, 122, 78] : [168, 52, 58];
  return `rgb(${base.map((b, i) => Math.round(b + (to[i] - b) * a)).join(",")})`;
}
// S&P 500 heatmap: sectors sized by total market cap, stocks by market cap; today's move from the live feed, else the last run
function drawHeat() { heatSP($("heat-sp"), w => w < 640 ? w * 1.5 : Math.min(Math.max(w * 0.6, 460), 820)); }
function heatSP(host, hf) {
  const cap = {}; for (const r of (D.fscreen || [])) if (r.cap > 0) cap[r.s] = r.cap;
  const minCap = Math.min(...Object.values(cap), 1e9), bySec = {};
  for (const [s, sec, d1] of (D.heat || [])) { const q = LQ.data[s]; (bySec[sec] ||= []).push({ s, d: q?.pct ?? d1, v: cap[s] || minCap }); }
  const secs = Object.entries(bySec).map(([k, st]) => { st.sort((a, b) => b.v - a.v); const m = st.filter(x => x.d != null);
    return { k, st, v: st.reduce((a, x) => a + x.v, 0), avg: m.length ? m.reduce((a, x) => a + x.d, 0) / m.length : null }; }).sort((a, b) => b.v - a.v);
  if (!secs.length) { host.innerHTML = `<div class="empty">No heatmap data this run.</div>`; return; }
  tmInto(host, (W, H) => squarify(secs, 0, 0, W + 3, H + 3).map(r => {
    const g = r.it, hd = r.h > 56 && r.w > 64 ? 18 : 0, iw = r.w - 3, ih = r.h - 3 - hd;  // 3px gutter between sectors
    const head = hd ? `<a class="tm-h" hre\u0066="#sector/${encodeURIComponent(g.k)}" style="left:${r.x.toFixed(1)}px;top:${r.y.toFixed(1)}px;width:${iw.toFixed(1)}px;height:${hd}px" title="${esc(g.k)}: average move ${pct2(g.avg)}"><span>${esc(g.k)}</span><i class="${(g.avg || 0) >= 0 ? "up" : "down"}">${pct2(g.avg)}</i></a>` : "";
    return head + squarify(g.st, r.x, r.y + hd, iw, ih).map(q => tmTile(q, q.it.s, q.it.d, `#s/${encodeURIComponent(q.it.s)}`,
      `${q.it.s}${NAME[q.it.s] ? " · " + NAME[q.it.s] : ""} · ${g.k} · ${pct2(q.it.d)} · ${bigUsd(q.it.v)}`)).join("");
  }).join(""), hf);
}
function loadMarkets() {
  if (marketsLoaded) return; marketsLoaded = true;
  drawHeat();
  $("heat-legend").innerHTML = `<em>Today's move</em>` + [-3, -2, -1, 0, 1, 2, 3].map(v => `<span style="background:${heatColor(v)}">${v > 0 ? "+" : ""}${v}%</span>`).join("");
  heatCX($("heat-cx"), w => w < 640 ? w * 1.1 : Math.min(Math.max(w * 0.45, 360), 600));
}
function heatCX(host, hf) {
  const stable = c => /USD|^DAI$|^USYC$|^EURC$|_/i.test(c.symbol || "") || /\bdollar\b|usd/i.test(c.name || "");  // pegged coins hide the moves
  const coins = (C.coins || []).filter(c => c.mcap > 0 && !stable(c)).slice(0, 60).sort((a, b) => b.mcap - a.mcap).map(c => ({ c, v: c.mcap }));
  if (!coins.length) { host.innerHTML = `<div class="empty">No coin data this run.</div>`; return; }
  tmInto(host, (W, H) => squarify(coins, 0, 0, W, H).map(r => { const c = r.it.c, d = LQ.data[c.symbol + "-USD"]?.pct ?? c.d1;
    return tmTile(r, c.symbol, d, `#c/${encodeURIComponent(c.symbol)}`, `${c.symbol}${c.name ? " · " + c.name : ""} · 24h ${pct2(d)} · ${bigUsd(c.mcap)}`); }).join(""), hf);
}
// scoreboard: one line per group, green up, red down; prices go live through the data-lp / data-lc attributes
(function board() {
  const B = D.board || {}, I = Object.fromEntries((D.indices || []).map(r => [r.symbol, r])), ix = ["^GSPC", "^IXIC", "^DJI", "^RUT", "^VIX", "^TNX", "DX-Y.NYB"].map(s => I[s]).filter(Boolean).map(r => [r.symbol, r.name, r.last, r.d1]);
  const coins = (C.coins || []).filter(c => c.mcap > 0 && !/USD|^DAI$|_/i.test(c.symbol) && !isStable({ s: c.symbol, n: c.name, d7: c.d7, d1: c.d1 })).slice(0, 16).map(c => [c.symbol + "-USD", c.symbol, c.price, c.d1]);
  const sg = v => v == null ? "" : v > 0 ? "u" : v < 0 ? "d" : "", tile = ([s, n, v, d, fix]) => fix ? `<a class="st ${sg(d)}" hre\u0066="#s/${encodeURIComponent(s)}"><b>${esc(n)}</b><span>${fmtP(v)}</span><i>${sgn(d)}</i></a>` : `<a class="st ${sg(d)}" hre\u0066="${s.endsWith("-USD") ? "#c/" + encodeURIComponent(s.slice(0, -4)) : "#s/" + encodeURIComponent(s)}" data-st="${esc(s)}"><b>${esc(n)}</b><span data-lp="${esc(s)}">${fmtP(v)}</span><i data-lc="${esc(s)}" data-f="${s === "^TNX" ? "bp" : "plain"}">${s === "^TNX" ? bpTxt(v, d) : sgn(d)}</i></a>`;
  const G = [["Indexes", [...ix, ...(B.fut || [])].map(tile)], ["Big stocks", (B.big || []).map(tile)], ["Crypto", coins.map(tile)],
    ["Sectors", (S.sectors || []).slice().sort((a, b) => b.d1 - a.d1).map(x => `<a class="st sc ${sg(x.d1)}" hre\u0066="#sector/${encodeURIComponent(x.sector)}"><b>${esc(x.sector.replace("Information Technology", "Technology").replace("Communication Services", "Comm. svcs").replace("Consumer Discretionary", "Cons. discr.").replace("Consumer Staples", "Cons. staples"))}</b><i>${sgn(x.d1)}</i></a>`)],
    ["Energy, metals", (B.raw || []).map(tile)], ["Farm futures", (B.farm || []).map(tile)],
    ["Groceries", (B.shop || []).map(([n, v, m, y, d]) => `<a class="st ${sg(m)}" href="/world-markets" title="U.S. average price in ${new Date(d + "-15T12:00:00Z").toLocaleDateString("en-US", { month: "long", year: "numeric", timeZone: "UTC" })}, change from the month before${y == null ? "" : `; ${sgn(y)} from a year earlier`}. Source: Bureau of Labor Statistics"><b>${esc(n)}</b><span>$${v.toFixed(2)}</span><i>${m >= 0 ? "+" : "−"}${Math.abs(m).toFixed(1)}%</i></a>`), "monthly"]];
  $("board").innerHTML = G.filter(g => g[1].length).map(([h, L, s]) => `<div class="sb-r"><h2>${h}${s ? `<small>${s}</small>` : ""}</h2><div class="sb-l">${L.join("")}</div><button type="button" class="sb-n" aria-label="More ${esc(h.toLowerCase())}">›</button></div>`).join("");
  $("board").querySelectorAll(".sb-n").forEach(b => { const l = b.previousElementSibling; b.onclick = () => l.scrollBy({ left: l.scrollLeft + l.clientWidth >= l.scrollWidth - 4 ? -l.scrollWidth : l.clientWidth * .8, behavior: "smooth" });
    const set = () => { b.hidden = l.scrollWidth <= l.clientWidth + 4; b.textContent = l.scrollLeft + l.clientWidth >= l.scrollWidth - 4 ? "‹" : "›"; }; l.onscroll = set; new ResizeObserver(set).observe(l); });
})();
const boardTint = () => document.querySelectorAll("#board [data-st]").forEach(a => { const v = LQ.data[a.dataset.st]?.pct; if (v == null) return; a.classList.toggle("u", v > 0); a.classList.toggle("d", v < 0); });
// home page: both maps side by side. Live quotes only for the 60 largest stocks and the coins Hyperliquid streams (each quote request counts against the free limit); the rest come from the last update
function homeHeat() {
  const h = w => innerWidth < 760 ? w * 1.15 : Math.min(Math.max(innerHeight * .68, 460), 700), q = LQ.data["^GSPC"], d = q?.time ? new Date(q.time * 1000) : null, z = { timeZone: "America/New_York" };
  boardTint(); heatSP($("home-heat-sp"), h); heatCX($("home-heat-cx"), h);
  if (d) $("hm-sp-t").textContent = d.toLocaleDateString("en-US", z) === new Date().toLocaleDateString("en-US", z) ? "today" : d.toLocaleDateString("en-US", { weekday: "long", month: "short", day: "numeric", ...z });
}

// ---------- stock / coin page ----------
const allStocks = {};
for (const k of ["gainers", "losers", "week_winners", "month_momentum", "near_highs", "unusual_volume", "watchlist"])
  for (const r of (S[k] || [])) allStocks[r.symbol] ||= r;
for (const r of (D.indices || [])) allStocks[r.symbol] ||= {...r, name: r.name};
for (const r of fAll) allStocks[r.symbol] ||= {...r, sector: r.fund_cat || r.category, off_high: null, rel_vol: null};
const allCoins = {};
for (const k of ["coins", "trending"]) for (const c of (C[k] || [])) allCoins[c.symbol] ||= c;
// every perpetual future on Hyperliquid, also the small coins outside the top 100
const PERP = Object.fromEntries((D.perps || []).map(([s, n, p, d1, v, f, oi, lev, hc, mo]) => [s, { s, n: n || s, p, d1, v, f, oi, lev, hc, mo }]));
CX.perp = Object.values(PERP).map(x => ({ ...x }));
// the 1,000 largest coins (docs/coins.json, every data run), loaded when the Crypto page, the search box or a smaller coin's page needs them
let mcP = null, mcDone = false;
const moreCoins = () => mcP ||= getJSON("/coins.json").then(J => { mcDone = true; if (!J?.c) { mcP = null; return; }
  const pre = "https://coin-images.coingecko.com/coins/images/", have = new Set(CX.rows.map(c => c.s));
  for (const [symbol, name, id, im, rank, price, h1, d1, d7, m1, ath_off, mcap, volume] of J.c) { const image = im ? (/^http/.test(im) ? im : pre + im) : "";
    if (!Object.hasOwn(allCoins, symbol)) { allCoins[symbol] = { symbol, name, id, image, rank, price, h1, d1, d7, m1, ath_off, mcap, volume }; sxAdd("c:" + symbol, name, PERP[symbol] ? "Crypto, perp" : "Crypto", d1); }
    if (!have.has(symbol)) { have.add(symbol); CX.rest.push({ s: symbol, n: name, id, img: image, r: rank, p: price, h1, d1, d7, mc: mcap, v: volume, hi: null, lo: null, ath: ath_off, spark: [], x: 1 }); } } }).catch(() => { mcDone = true; mcP = null; });
const isCoinSym = s => Object.hasOwn(allCoins, s) || Object.hasOwn(PERP, s);

// ---------- Signal check: today's oversold readings + what that setup did next, from a 10-year backtest ----------
const FSMAP = Object.fromEntries((D.fscreen || []).map(r => [r.s, r]));
const SIG_LABEL = { "5-10% below 30-day avg": "5–10% below its 30-day average", "10-15% below 30-day avg": "10–15% below its 30-day average",
  "15-20% below 30-day avg": "15–20% below its 30-day average", "20%+ below 30-day avg": "20% or more below its 30-day average",
  "RSI(14) < 30": "RSI under 30", "RSI(14) < 20": "RSI under 20", "down 15%+ in 30 days": "Down 15% or more in 30 days", "down 25%+ in 30 days": "Down 25% or more in 30 days" };
function sigCheck(t) {
  const f = FSMAP[t], st = D.sigstats; if (!f || !st || f.b30 == null || !st.baseline || !st.baseline["21"]) return "";
  const act = [], b = f.b30, B = st.baseline, HZ = ["5", "10", "21"], p2 = v => (v >= 0 ? "+" : "") + v.toFixed(2) + "%";
  if (b <= -20) act.push("20%+ below 30-day avg"); else if (b <= -15) act.push("15-20% below 30-day avg");
  else if (b <= -10) act.push("10-15% below 30-day avg"); else if (b <= -5) act.push("5-10% below 30-day avg");
  if (f.m1 != null) { if (f.m1 <= -25) act.push("down 25%+ in 30 days"); else if (f.m1 <= -15) act.push("down 15%+ in 30 days"); }
  if (f.rsi != null) { if (f.rsi < 20) act.push("RSI(14) < 20"); else if (f.rsi < 30) act.push("RSI(14) < 30"); }
  const rd = `<div class="kv"><b>vs 30-day average</b><span>${sg(f.b30)}</span><b>RSI (14)</b><span>${f.rsi == null ? "–" : f.rsi.toFixed(0) + (f.rsi < 30 ? " · oversold" : f.rsi > 70 ? " · overbought" : "")}</span>
    <b>Last 30 days</b><span>${sg(f.m1)}</span><b>vs 200-day average</b><span>${sg(f.t200)}${f.t200 == null ? "" : f.t200 >= 0 ? " · uptrend" : " · downtrend"}</span></div>`;
  const cell = v => `<b class="${v >= 0 ? "up" : "down"}">${p2(v)}</b>`;
  const rows = act.map(k => { const R = st.rules[k]; if (!R || !R["21"]) return ""; const s = R["21"];
    const edge = s.t >= 2.5 && s.vs_avg > 0.2; if (!edge) return "";   // verified setups only
    return `<div class="sigx"><div><b>${esc(SIG_LABEL[k] || k)}</b> <a hre\u0066="#evidence/${/^RSI/.test(k) ? "rsi" : "oversold"}" class="badge" title="${edge ? `Over 30 days, beat the average stock by ${p2(s.vs_avg)}, but mostly before mid-2021; as a strategy it has trailed holding the same stocks since` : `Over 30 days, not reliably better than the average stock (t = ${s.t})`}">${edge ? "Mixed record" : "No proven edge"}</a></div>
      <table class="sigt"><thead><tr><th>What happened next</th>${HZ.map(h => `<th class="r">${esc(st.horizons[h])}</th>`).join("")}</tr></thead><tbody>
        <tr><td>Average return</td>${HZ.map(h => `<td class="r">${cell(R[h].avg)}</td>`).join("")}</tr>
        <tr><td>Median return</td>${HZ.map(h => `<td class="r">${cell(R[h].med)}</td>`).join("")}</tr>
        <tr><td>Went up</td>${HZ.map(h => `<td class="r">${R[h].up.toFixed(0)}%</td>`).join("")}</tr>
        <tr><td>Beat the S&amp;P 500</td>${HZ.map(h => `<td class="r">${R[h].beat_spy.toFixed(0)}%</td>`).join("")}</tr>
        <tr><td>Worst 10% of cases lost at least</td>${HZ.map(h => `<td class="r"><b class="down">${p2(R[h].p10)}</b></td>`).join("")}</tr>
        <tr class="sub"><td>Typical S&amp;P 500 stock, average</td>${HZ.map(h => `<td class="r">${p2(B[h].avg)}</td>`).join("")}</tr>
      </tbody></table><div class="sub">${s.n.toLocaleString("en-US")} past cases.</div></div>`; }).join("");
  return `<div class="sub" style="margin:-2px 0 8px">Oversold check: today's readings, and what stocks in the same setup did next over the last 10 years</div>${rd}
    ${rows || `<p class="sub" style="margin:10px 0 0">No verified oversold setup for ${esc(t)} today (it would need to be 5%+ below its 30-day average, down 15%+ in 30 days, or RSI under 30).
      A typical S&amp;P 500 stock averaged ${p2(B["5"].avg)} over 1 week, ${p2(B["10"].avg)} over 2 weeks and ${p2(B["21"].avg)} over 30 days.</p>`}
    <p class="sub" style="margin:10px 0 0">Bought at the close the day after the signal; 1 week = 5 trading days, 2 weeks = 10, 30 days = 21. Returns include dividends.
      Tested ${esc(st.period)} on today's S&amp;P 500 members, so stocks that dropped out of the index are missing and results are likely a little too good.</p><div style="margin:14px 0 12px;border-top:1px solid var(--line)"></div>`;
}
function ourStock(t) {
  const r = allStocks[t] || {}, L = [];
  const sc = sigCheck(t); if (sc) L.push(sc);
  if (r.price != null) L.push(`<div class="kv"><b>Price</b><span>${num(r.price)}</span><b>1D / 5D / 1M / 3M</b><span>${pct(r.d1)} ${pct(r.d5)} ${pct(r.m1)} ${pct(r.m3)}</span>
    <b>vs 52-week high</b><span>${pct(r.off_high)}</span><b>Relative volume</b><span>${r.rel_vol ?? "–"}×</span><b>Sector</b><span>${esc(r.sector || "–")}</span></div>`);
  if (r.news) L.push(`<p style="margin:12px 0 0"><b>${esc(r.news.title)}</b><br><span class="sub">${esc(r.news.summary || "")}</span>
    ${r.news.source ? `<br><span class="sub">via ${esc(r.news.source)}</span>` : ""}</p>`);
  return L.join("") || `<div class="empty">No signals for ${esc(t)} right now.</div>`;
}
function ourCoin(c) {
  if (!c) return `<div class="empty">Not among the 1,000 largest coins.</div>`;
  return `<div class="kv"><b>1h / 24h / 7d / 30d</b><span>${pct(c.h1)} ${pct(c.d1)} ${pct(c.d7)} ${pct(c.m1)}</span>
    <b>Market cap</b><span>${usd(c.mcap)}${c.rank ? " · #" + c.rank : ""}</span><b>24h volume</b><span>${usd(c.volume)}</span><b>vs all-time high</b><span>${pct(c.ath_off)}</span></div>`;
}

// Tab titles. The address this page was opened on keeps the title the server gave it (that's the one search engines index).
const PAGE_TITLE = document.title, curRoute = () => decodeURIComponent(location.hash.slice(1));
let firstRoute = null, lastRoute = null;
function setTitle(t) { document.title = curRoute() === firstRoute ? PAGE_TITLE : t || "Capital Circuit: Live Markets, Insider & Congress Trades"; }
let lastView = "stocks";
// Stock pages use a terminal look; the crypto tab and coin pages use an exchange look. Everything else follows the site theme.
let PG_KIND = null;
// codes (GP, DES...) still work in the search box; the links show plain names
const FKEYS = [["GP", "", "Chart"], ["DES", "about", "Profile"], ["FA", "fin", "Financials"], ["ERN", "ern", "Earnings"], ["DVD", "dvd", "Dividends"],
  ["ANR", "val", "Analysts"], ["INS", "ins", "Insiders"], ["CG", "cg", "Congress"], ["HDS", "own", "Holders"], ["SI", "short", "Short int."], ["OMON", "opt", "Options"], ["SEC", "sec", "Filings"], ["CN", "news", "News"], ["COMP", "comp", "Compare"]];
const VHEAD = {
  stocks: ["Markets today", () => { const d = new Date().toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric", timeZone: "America/New_York" });
    return d + (/^S(at|un)/.test(d) ? ". U.S. stocks are closed; moves are from the last session." : ""); }],
  markets: ["World markets", "Stock indexes, currencies, commodities and U.S. Treasury yields, from one day to five years."],
  calendar: ["Calendar", "What markets expect, then earnings, ex-dividend dates and economic releases for the week ahead."],
  screener: ["Stock screener", "About 3,300 U.S. stocks, 114 measures."],
  funds: ["Funds & ETFs", "Returns, costs and yields for widely held ETFs and mutual funds."],
  index: ["Index funds", "Funds that track the same index, compared on cost."],
  crypto: ["Crypto", "The 100 largest coins by market value, priced live."],
  wallet: ["Hyperliquid wallet tracker", "Positions, profit and loss, win rate and every completed trade for any Hyperliquid address, plus the top traders."],
  outcomes: ["Hyperliquid outcome markets", "Current odds for games, season winners, the Fed decision and crypto prices, from Hyperliquid's outcome markets."],
  about: ["About this site", "Where the numbers come from, how the brief is written, and what we store."],
  insiders: ["Insider trades", "Stock bought and sold by company officers, directors and large owners, from SEC Form 4 filings. One year of history."],
  options: ["Options activity", "Put/call ratios, implied volatility and unusually busy contracts in the most traded names."],
  filings: ["SEC filings", "Stakes over 5%, company news and IPOs, from the original filings."],
  tester: ["Rule tester", "Test a simple trading rule on any stock, ETF or coin, against just holding it."],
  gov: ["Government contractors", "Listed companies ranked by U.S. government contract dollars, with their latest large awards."],
  evidence: ["Verified signals", "Trading signals that held up in tests on real prices."],
  now: ["Signals now", "Which of the signals we tested are firing today, how they did lately, and how they did over years."],
  react: ["Earnings reactions", "How S&P 500 stocks moved after their reports, on the day and in the months after."],
  together: ["Moving together", "Stocks on which company insiders, members of Congress and large fund managers are on the same side, or on opposite sides."],
  check: ["Data check", "Our numbers against the official filings, sampled every day. Differences are listed, not hidden."],
  flow: ["Public flow", "Insider, Congress and fund activity compared across companies, and how late the reports arrive."],
  portfolio: ["Portfolio", "Track holdings and a watchlist. Saved in this browser only."],
};
// where each page's data comes from and how late it arrives (shown under the page heading)
const LAG = {
  politicians: "House Clerk and Senate filings · reported up to 45 days after the trade",
  insiders: "SEC Form 4 · filed within 2 business days",
  inst: "SEC 13F · filed up to 45 days after quarter end",
  gov: "USAspending.gov · defense awards appear about 90 days late",
  together: "SEC Form 4, 13F, House and Senate filings",
  flow: "SEC Form 4, 13F, House and Senate filings",
  now: "SEC Form 4, House and Senate filings, Yahoo Finance prices",
  filings: "SEC EDGAR, Nasdaq and NYSE IPO calendars",
  options: "Yahoo Finance · once a day after the close",
  screener: "Yahoo Finance prices, SEC filings",
  react: "Nasdaq earnings dates, Yahoo Finance prices",
  crypto: "Hyperliquid (live), CoinGecko",
  outcomes: "Hyperliquid outcome markets (live every 30 s) · fed funds futures",
  wallet: "Hyperliquid public API (live) · leaderboard hourly · whale positions every ~15 min",
};
function viewHead(v) { document.documentElement.dataset.view = v; const lg = LAG[v]; $("vlag").hidden = !lg;
  if (lg) $("vlag").textContent = "Source: " + lg;  // views with their own page heading (institutions, Congress, sectors, leaderboards) hide this one
  const h = VHEAD[v]; $("vh").hidden = !h; if (!h) return;
  $("vh-t").textContent = h[0]; $("vh-d").textContent = typeof h[1] === "function" ? h[1]() : ""; $("vh-d").hidden = typeof h[1] !== "function";
}
function setSkin() {
  const sk = PG_KIND === "s" ? "term" : PG_KIND === "c" ? "hl" : "";
  if (sk) document.documentElement.dataset.skin = sk; else delete document.documentElement.dataset.skin;
}
function openPage(kind, t) {
  CH.tool = CH.p0 = null;
  const isCoin = kind === "c";
  const r = isCoin ? allCoins[t] : allStocks[t];
  $("pg-logo").innerHTML = isCoin && r && r.image ? `<img sr\u0063="${esc(r.image)}" width="40" height="40" style="border-radius:50%">` : "";
  $("pg-title").textContent = t.replace(/^\^/, "");
  $("pg-sub").textContent = (r && r.name) || (isCoin ? (PERP[t] ? (PERP[t].n !== t ? PERP[t].n + ", " : "") + t + "-USDC perpetual" : "Crypto") : "");
  ["pg-val-card", "pg-earn-card", "pg-div-card", "pg-own-card", "pg-fin-card", "pg-about-card"].forEach(id => { if ($(id)) $(id).style.display = isCoin ? "none" : ""; });
  $("pg-ours").innerHTML = `<h2>Signals</h2>` + (isCoin ? ourCoin(r) : ourStock(t));
  $("pg-ours").hidden = !isCoin && !!$("pg-ours").querySelector(":scope > .empty");
  PG_KIND = isCoin ? "c" : "s"; setSkin();
  $("pg-title").dataset.kind = "";
  $("pg-fkeys").innerHTML = isCoin ? "" : FKEYS.filter(f => !t.startsWith("^") || ["GP", "CN", "COMP"].includes(f[0])).map(([k, sec, lbl]) => `<a hre\u0066="#s/${encodeURIComponent(t)}${sec ? "/" + sec : ""}" data-sec="${sec}"><b>${k}</b>${lbl}</a>`).join("");
  $("pg-mbar").innerHTML = isCoin && r ? [["Price", `$<span data-lp="${esc(t)}-USD">${fmtP(r.price)}</span>`], ["24h change", `<span data-lc="${esc(t)}-USD">${pct(r.d1)}</span>`], ["7d change", pct(r.d7)], ["30d change", pct(r.m1)],
    ["24h volume", usd(r.volume)], ["Market cap", usd(r.mcap)], ["Rank", "#" + (r.rank ?? "–")], ["From all-time high", pct(r.ath_off)]]
    .map(([a, b]) => `<div><span>${a}</span><b>${b}</b></div>`).join("") : "";
  CH.sym = isCoin ? t + "-USD" : t; CH.label = t;
  $("page").classList.add("on"); $("page").scrollTop = 0; document.body.style.overflow = "hidden";
  setTitle(`${t} · Capital Circuit`);
  CMP.syms = []; $("cmp-in").value = ""; pgStar(); loadCompare();
  CH.d = null; LQ.sub("page", [CH.sym], liveDraw);
  loadFin(isCoin ? null : t);
  cxStop(); LQ.live = {};
  if (isCoin) coinChart(t, r); else loadChart();
  if (!isCoin && !t.startsWith("^")) try { localStorage.setItem(RC_KEY, JSON.stringify([t, ...recents().filter(x => x !== t)].slice(0, 8))); } catch (e) {}
  pgRead(isCoin ? null : t); scanCard(isCoin ? null : t); pgSmart(isCoin ? null : t); pgOpt(isCoin ? null : t); pgWhale(isCoin ? t : null); loadStats(); loadInfo(isCoin ? t + "-USD" : t, isCoin, r && r.name);
  getChart(CH.sym, "2y").then(d => { if (!$("pg-sub").textContent && d.meta?.name) $("pg-sub").textContent = d.meta.name; }).catch(() => {});
}
// coin pages: live exchange chart; coins that trade on neither exchange keep the ordinary chart
function coinChart(t, r) {
  const ok = () => PG_KIND === "c" && CH.label === t, plain = () => { if (ok()) loadChart(); };
  $("pg-chart").innerHTML = '<div class="empty">Loading chart…</div>';
  ccLoad().then(() => { if (!ok()) return; let at = 0;
    CCX.mount($("pg-chart"), t, { name: r?.name || PERP[t]?.n || t, img: r?.image, ref: r?.price, id: r?.id, swap: true, fallback: plain, onPrice: q => {   // the same live price everywhere on the page
      LQ.live[t + "-USD"] = LQ.data[t + "-USD"] = { price: q.p, tx: q.tx, pct: q.d1, time: Math.floor(Date.now() / 1000), state: "24H", type: "CRYPTOCURRENCY" };
      if (Date.now() - at > 900) { at = Date.now(); lqApply(); } } });
  }, plain);
}
function closePage() {
  if (PG_KIND === "c" && window.CCX) CCX.unmount(); LQ.live = {};
  PG_KIND = null; $("page").classList.remove("on"); setSkin(); document.body.style.overflow = "";
  CH.sym = null; CH.d = null; LQ.unsub("page"); clearTimeout(liveTimer); ["pg-chart", "pg-stats", "pg-tech"].forEach(id => $(id).innerHTML = "");
  setTitle(null);
}
$("pg-close").onclick = () => { location.hash = lastView === "stocks" ? "" : lastView; };
document.addEventListener("keydown", e => { if (e.key === "Escape" && $("page").classList.contains("on")) $("pg-close").click(); });

// ---------- index funds tab ----------
const IXG = FD.index_groups || {};
const fBy = {}; for (const r of fAll) fBy[r.symbol] = r;
let ixRows = [];
const ixCols = [
  {t: "", f: r => spark(r.spark)},
  {k: "symbol", t: "Fund", f: r => `${sym(r.symbol)}<div class="nm" style="max-width:250px">${esc(r.name || "")}</div>`},
  {k: "type", t: "Kind", f: r => `<span class="sub">${r.type === "MUTUALFUND" ? "Mutual fund" : r.type === "ETF" ? "ETF" : esc(r.type || "–")}</span>`},
  {k: "expense", t: "Expense ratio", r: 1, f: r => r.expense == null ? "–"
    : `<span style="color:${r.cheapest ? "var(--up)" : "inherit"};font-weight:${r.cheapest ? 700 : 400}">${(+r.expense).toFixed(3).replace(/0$/, "")}%${r.cheapest ? " ★" : ""}</span>`},
  {k: "aum", t: "Size", r: 1, f: r => r.aum ? usd(r.aum) : "–"},
  {k: "price", t: "Price", r: 1, f: r => `<span data-lp="${esc(r.symbol)}" >${px2(r.price)}</span>`},
  {k: "d1", t: "1D", r: 1, f: r => `<span data-lc="${esc(r.symbol)}">${pct(r.d1)}</span>`},
  {k: "m1", t: "1M", r: 1, f: r => pct(r.m1)},
  {k: "ytd", t: "YTD", r: 1, f: r => pct(r.ytd)},
  {k: "y1", t: "1Y", r: 1, f: r => pct(r.y1)},
  {k: "r5", t: "5Y ann.", r: 1, f: r => r.r5 == null ? "–" : pct(r.r5)},
  {k: "yield", t: "Yield", r: 1, f: fYield},
  {k: "ms", t: "Morningstar", r: 1, f: fStars},
];
function ixCalc() {
  const n = id => Math.max(0, parseFloat($(id).value) || 0);
  const P = n("ix-amt"), M = n("ix-mo"), Y = Math.min(60, Math.round(n("ix-yrs")) || 1), R = n("ix-ret") / 100;
  const fv = fee => { let v = P; const g = (1 + R) * (1 - fee / 100); for (let y = 0; y < Y; y++) v = v * g + 12 * M * Math.sqrt(g); return v; };
  const noFee = fv(0);
  const rows = ixRows.filter(r => r.expense != null).map(r => ({...r, end: fv(r.expense), lost: noFee - fv(r.expense)}))
    .sort((a, b) => b.end - a.end);
  const money = v => "$" + Math.round(v).toLocaleString();
  $("ix-out").innerHTML = rows.length ? "<thead><tr><th>Fund</th><th class='r'>Fee</th><th class='r'>Ending value</th><th class='r'>Lost to fees</th></tr></thead><tbody>" +
    rows.map(r => `<tr><td><a hre\u0066="#s/${encodeURIComponent(r.symbol)}" style="color:inherit"><b>${esc(r.symbol)}</b></a></td><td class="r">${(+r.expense).toFixed(3).replace(/0$/, "")}%</td>
      <td class="r">${money(r.end)}</td><td class="r" style="color:${r.lost > 1 ? "var(--gold)" : "var(--up)"}">${money(r.lost)}</td></tr>`).join("") + "</tbody>"
    : `<tr><td class="empty">No fee data for this group.</td></tr>`;
}
["ix-amt", "ix-mo", "ix-yrs", "ix-ret"].forEach(id => $(id).addEventListener("input", ixCalc));
tabs($("itabs"), Object.entries(IXG).map(([g, syms]) => ({label: g, syms})), d => {
  const rows = d.syms.map(s => fBy[s]).filter(Boolean);
  const fees = rows.map(r => r.expense).filter(v => v != null), low = fees.length ? Math.min(...fees) : null;
  ixRows = rows.map(r => ({...r, cheapest: rows.length > 1 && low != null && r.expense === low}))
    .sort((a, b) => (a.expense ?? 9) - (b.expense ?? 9));
  table($("itable"), ixCols, ixRows, "Index fund data not available this run.");
  ixCalc();
});

// ---------- stock page: news, dividends, earnings, valuation, analysts, profile (from /api/info) ----------
const fDate = t => t ? new Date(t * 1000).toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric", year: "numeric", timeZone: "UTC" }) : "–";
const daysTo = t => Math.round((t * 1000 - Date.now()) / 864e5);
const rel = t => { const d = daysTo(t); return d === 0 ? "today" : d === 1 ? "tomorrow" : d === -1 ? "yesterday" : d > 0 ? `in ${d} days` : `${-d} days ago`; };
const ago = t => { const m = Math.round((Date.now() / 1000 - t) / 60); return m < 60 ? `${Math.max(1, m)} min ago` : m < 1440 ? `${Math.round(m / 60)} h ago` : `${Math.round(m / 1440)} d ago`; };
const pctv = (v, d = 2) => v == null ? "–" : (v * 100).toFixed(d) + "%";
const money = (v, d = 2) => v == null ? "–" : (+v < 0 ? "−" : "") + "$" + Math.abs(+v).toLocaleString(undefined, { minimumFractionDigits: d, maximumFractionDigits: d });
const kv = rows => `<div class="kv">${rows.filter(r => r && r[1] != null && r[1] !== "–").map(([k, v]) => `<b>${k}</b><span>${v}</span>`).join("")}</div>`;
async function loadInfo(sym, isCoin, name) {
  ["pg-news", "pg-div", "pg-earn", "pg-val", "pg-about", "pg-own"].forEach(id => $(id).innerHTML = `<div class="empty">Loading…</div>`);
  ["pg-div-card", "pg-earn-card", "pg-val-card", "pg-about-card", "pg-own-card"].forEach(id => $(id).hidden = false);
  $("pg-news-tag").textContent = "";
  let j;
  try { const r = await fetch(`/api/info?s=${encodeURIComponent(sym)}${name ? "&n=" + encodeURIComponent(name) : ""}`); if (!r.ok) throw 0; j = await r.json(); }
  catch (e) { ["pg-news", "pg-div", "pg-earn", "pg-val", "pg-about", "pg-own"].forEach(id => $(id).innerHTML = `<div class="empty">Not available right now.</div>`); return; }
  if (CH.sym !== sym) return;  // user already opened another page
  const fund = /ETF|MUTUALFUND/.test(j.type || ""), stock = j.type === "EQUITY";

  // News (plain text: the site doesn't send visitors away)
  $("pg-news").innerHTML = (j.news || []).map(n => `<li><div class="t">${esc(n.title)}</div>
    <span class="sub">${esc(n.source || "")} · ${n.time ? ago(n.time) : ""}</span>
    <div>${(n.tickers || []).filter(t => t !== sym && !t.startsWith("^")).slice(0, 4).map(t => `<a class="chip" hre\u0066="#s/${encodeURIComponent(t)}">${esc(t)}</a>`).join("")}</div></li>`).join("")
    || `<li class="empty">No recent news${fund ? " for this fund (funds rarely make headlines)" : ""}.</li>`;
  $("pg-news-tag").textContent = j.news?.length ? `${j.news.length} latest headlines` : "";

  // Dividends
  const dv = j.dividend || {}, pays = dv.yield || dv.rate || (dv.history || []).length;
  if (isCoin) $("pg-div-card").hidden = true;
  else if (!pays) $("pg-div").innerHTML = `<div class="sub">${esc(j.name || sym)} doesn't pay a dividend.</div>`;
  else {
    const now = Date.now() / 1000, exAhead = dv.exDate && dv.exDate > now, payAhead = dv.payDate && dv.payDate > now;
    $("pg-div").innerHTML = `<div class="big2">${dv.yield != null ? pctv(dv.yield) : "–"} <span class="sub" style="font-size:13px;font-weight:400">yield${dv.rate ? ` · ${money(dv.rate)} a year per share` : ""}</span></div>` + kv([
      ["How often", dv.frequency],
      ["Last payment", dv.lastAmount != null ? `${money(dv.lastAmount, 4).replace(/0{1,2}$/, "")} per share` : null],
      ["Ex-dividend date", dv.exDate ? `${fDate(dv.exDate)} <span class="${exAhead ? "soon" : "sub"}">(${rel(dv.exDate)})</span>` : null],
      ["Payment date", dv.payDate ? `${fDate(dv.payDate)} <span class="${payAhead ? "soon" : "sub"}">(${payAhead ? rel(dv.payDate) : "paid"})</span>` : null],
      ["Next ex-dividend", dv.nextEx && !exAhead ? `~${fDate(dv.nextEx.date)} <span class="sub">(${dv.nextEx.estimated ? "estimate, not announced yet" : rel(dv.nextEx.date)})</span>` : null],
      ["Payout ratio", stock && dv.payout != null ? `${pctv(dv.payout, 0)} of earnings` : null],
      ["5-year avg yield", dv.avg5y != null ? dv.avg5y.toFixed(2) + "%" : null],
    ]) + `<div class="note">To get a dividend you must own the shares <b>before</b> the ex-dividend date. The payment date is when the cash arrives.</div>`
      + ((dv.history || []).length ? `<table class="mini"><tbody>${dv.history.slice(0, 8).map(h => `<tr><td>${fDate(h.date)}</td><td class="r">${money(h.amount, 4).replace(/0{1,2}$/, "")}</td></tr>`).join("")}</tbody></table>` : "");
  }

  // Ownership (13F)
  const O = j.ownership || {};
  if (!stock || (!(O.top || []).length && O.institutions == null)) $("pg-own-card").hidden = true;
  else {
    const cl = v => Math.max(0, Math.min(100, (v || 0) * 100));
    $("pg-own").innerHTML = `<div class="statrow"><div><span>Institutions</span><b>${pctv(O.institutions, 1)}</b></div><div><span>Insiders</span><b>${pctv(O.insiders, 1)}</b></div>
        <div><span>Holders</span><b>${O.count ? Math.round(O.count).toLocaleString("en-US") : "–"}</b></div></div>
      <div class="own-bar"><i style="width:${cl(O.institutions)}%;background:var(--accent)"></i><i style="width:${Math.min(cl(O.insiders), 100 - cl(O.institutions))}%;background:var(--gold)"></i></div>
      ${(O.top || []).length ? `<table class="mini own"><thead><tr><th>Top institutional holders</th><th class="r">% held</th><th class="r">Value</th><th class="r">Chg</th></tr></thead><tbody>${O.top.map(h =>
        `<tr><td class="own-n" data-n="${esc(h.name)}">${esc(h.name)}</td><td class="r">${pctv(h.pct, 2)}</td><td class="r">${h.value ? bigUsd(h.value) : "–"}</td>
        <td class="r ${h.change > 0 ? "up" : h.change < 0 ? "down" : "sub"}">${h.change == null ? "–" : (h.change > 0 ? "+" : "") + (h.change * 100).toFixed(1) + "%"}</td></tr>`).join("")}</tbody></table>` : ""}
      <div class="note">From 13F filings${O.top?.[0]?.date ? `, as of ${fDate(O.top[0].date)}` : ""}. Managers report quarterly, up to 45 days after the quarter ends. Chg = change in shares held since their previous filing. Click a holder to see everything it owns.</div>`;
    linkHolders();
  }
  if (stock) drawShort(CH.sym, j.short); else $("pg-short-card").hidden = true;

  // Earnings
  const E = j.earnings || {};
  if (!stock) $("pg-earn-card").hidden = true;
  else {
    const nx = (E.next || []).find(t => t > Date.now() / 1000 - 86400);
    $("pg-earn").innerHTML = (nx ? `<div class="big2">${fDate(nx)}</div><div class="${daysTo(nx) <= 14 ? "soon" : "sub"}">${rel(nx)}${E.estimated ? " · date estimated, not confirmed" : " · confirmed"}</div>` : `<div class="sub">No upcoming date announced.</div>`)
      + kv([
        [`EPS estimate${E.quarter ? `, ${E.quarter}` : ""}`, E.eps?.avg != null ? `${money(E.eps.avg)} <span class="sub">(range ${money(E.eps.low)} – ${money(E.eps.high)})</span>` : null],
        ["Revenue estimate", E.revenue?.avg != null ? `${usd(E.revenue.avg)} <span class="sub">(${usd(E.revenue.low)} – ${usd(E.revenue.high)})</span>` : null],
      ])
      + ((E.history || []).length ? `<table class="mini"><tbody><tr class="sub"><td>Quarter</td><td class="r">Actual EPS</td><td class="r">Estimate</td><td class="r">Result</td></tr>${E.history.slice().reverse().map(h =>
        `<tr><td>${esc(h.q)}</td><td class="r">${money(h.actual)}</td><td class="r">${money(h.estimate)}</td><td class="r">${h.surprise == null ? "–" : `<span class="pill ${h.surprise >= 0 ? "up" : "down"}">${h.surprise >= 0 ? "Beat" : "Miss"} ${Math.abs(h.surprise).toFixed(1)}%</span>`}</td></tr>`).join("")}</tbody></table>` : "");
  }

  // Valuation & analysts
  const V = j.valuation || {}, A = j.analysts || {};
  const up = A.target && A.price ? (A.target / A.price - 1) * 100 : null;
  const rating = { strong_buy: "Strong buy", buy: "Buy", hold: "Hold", underperform: "Underperform", sell: "Sell" }[A.rating] || A.rating;
  const vRows = fund ? [
    ["Expense ratio", V.expense != null ? (V.expense * 100).toFixed(3).replace(/0$/, "") + "%" : null],
    ["Fund size", V.totalAssets ? usd(V.totalAssets) : null],
    ["P/E of holdings", V.pe != null ? V.pe.toFixed(1) : null],
    ["Beta (vs market)", V.beta != null ? V.beta.toFixed(2) : null],
  ] : [
    ["Market cap", V.marketCap ? bigUsd(V.marketCap) : null],
    ["P/E (last 12 mo)", V.pe != null ? V.pe.toFixed(1) : null],
    ["Forward P/E", V.forwardPe != null ? V.forwardPe.toFixed(1) : null],
    ["EPS (last 12 mo)", V.eps != null ? money(V.eps) : null],
    ["Profit margin", V.profitMargin != null ? pctv(V.profitMargin, 1) : null],
    ["Revenue growth", V.revenueGrowth != null ? pctv(V.revenueGrowth, 1) + " <span class='sub'>(year over year)</span>" : null],
    ["Beta (vs market)", V.beta != null ? V.beta.toFixed(2) : null],
  ];
  const aBlock = A.target ? `<div style="margin-top:12px" class="sub">Analysts${A.count ? ` (${A.count})` : ""}</div>` + kv([
    ["Consensus", rating ? `<b style="color:var(--text)">${esc(rating)}</b>` : null],
    ["Avg price target", `${money(A.target)} ${up != null ? pct(up) : ""}`],
    ["Target range", A.targetLow ? `${money(A.targetLow)} – ${money(A.targetHigh)}` : null],
  ]) + `` : "";
  const vHtml = kv(vRows) + aBlock;
  if (isCoin || !/<span>/.test(vHtml)) $("pg-val-card").hidden = true; else $("pg-val").innerHTML = vHtml;

  // About
  const P = j.profile || {};
  if (!P.about && !P.sector) $("pg-about-card").hidden = true;
  else $("pg-about").innerHTML = kv([["Sector", esc(P.sector)], ["Industry", esc(P.industry)], ["Employees", P.employees ? (+P.employees).toLocaleString() : null],
    ["Headquarters", esc(P.city)], ["Fund family", esc(P.family)]].map(r => r[1] === "" ? [r[0], null] : r))
    + (P.about ? `<p class="sub" style="margin:10px 0 0;line-height:1.5">${esc(P.about)}${P.about.length >= 700 ? "…" : ""}</p>` : "");
  if (!j.detailed) $("pg-val").insertAdjacentHTML("beforeend", `<div class="note">Some details are temporarily unavailable.</div>`);
}

// ---------- simulated portfolio (saved in this browser only) ----------
const PF_KEY = "cc-portfolios-v1";
const pfLoad = () => { try { const v = JSON.parse(localStorage.getItem(PF_KEY)); if (v && Array.isArray(v.list) && v.list.length) return v; } catch (e) {} return null; };
let PF = pfLoad() || { v: 1, active: "p1", list: [{ id: "p1", name: "My Portfolio", tx: [] }] };
const pfSave = () => { try { localStorage.setItem(PF_KEY, JSON.stringify(PF)); } catch (e) { $("pf-msg").textContent = "Couldn't save in this browser (private mode?). Use Export to keep it."; } };
const pfCur = () => PF.list.find(p => p.id === PF.active) || PF.list[0];
const pfId = () => Math.random().toString(36).slice(2, 9);
const today = () => new Date().toLocaleDateString("en-CA", { timeZone: "America/New_York" });
const QUOTES = {};  // sym -> {price, prev, name, t}
async function pfQuote(s, fresh) {
  if (!fresh && QUOTES[s] && Date.now() - QUOTES[s].t < 55e3) return QUOTES[s];
  const lv = LQ.live[s]; if (lv && Date.now() / 1000 - lv.time < 30) return QUOTES[s] = { price: lv.price, prev: lv.pct != null ? lv.price / (1 + lv.pct / 100) : null, name: (allCoins[s.replace(/-USD$/, "")] || {}).name || PERP[s.replace(/-USD$/, "")]?.n, t: Date.now() };
  const d = await getChart(s, "1d", true), m = d.meta || {};
  return QUOTES[s] = { price: m.price ?? d.c[d.c.length - 1], prev: m.prevClose, name: m.name, t: Date.now() };
}
function pfPositions(tx) {
  const pos = {}; let realized = 0;
  for (const t of [...tx].sort((a, b) => a.date.localeCompare(b.date) || a.n - b.n)) {
    const p = pos[t.sym] ||= { sym: t.sym, qty: 0, cost: 0, realized: 0 };
    if (t.side === "buy") { p.qty += t.qty; p.cost += t.qty * t.price; }
    else { const avg = p.qty ? p.cost / p.qty : 0, q = Math.min(t.qty, p.qty); const g = q * (t.price - avg);
      p.realized += g; realized += g; p.cost -= q * avg; p.qty -= q; if (p.qty < 1e-9) { p.qty = 0; p.cost = 0; } }
  }
  return { pos: Object.values(pos), realized };
}
const PAL = ["#60a5fa", "#22c55e", "#f5b942", "#a78bfa", "#f472b6", "#2dd4bf", "#fb923c", "#94a3b8", "#e879f9", "#4ade80"];
async function pfRender(freshQuotes) {
  const P = pfCur();
  $("pf-sel").innerHTML = PF.list.map(p => `<option value="${p.id}"${p.id === P.id ? " selected" : ""}>${esc(p.name)}</option>`).join("");
  const { pos, realized } = pfPositions(P.tx), open = pos.filter(p => p.qty > 0);
  await Promise.all(open.map(p => pfQuote(p.sym, freshQuotes).catch(() => null)));
  let value = 0, cost = 0, day = 0;
  for (const p of open) { const q = QUOTES[p.sym]; p.price = q?.price; p.prev = q?.prev; p.name = q?.name;
    p.value = p.price != null ? p.qty * p.price : null; p.avg = p.cost / p.qty;
    p.gain = p.value != null ? p.value - p.cost : null; p.gainPct = p.gain != null && p.cost ? p.gain / p.cost * 100 : null;
    p.dayChg = p.price != null && p.prev ? p.qty * (p.price - p.prev) : null; p.dayPct = p.prev ? (p.price / p.prev - 1) * 100 : null;
    value += p.value || 0; cost += p.cost; day += p.dayChg || 0; }
  open.forEach(p => p.weight = value ? (p.value || 0) / value * 100 : 0);
  const sgn = v => (v >= 0 ? "+" : "−") + "$" + Math.abs(v).toLocaleString(undefined, { maximumFractionDigits: 2, minimumFractionDigits: 2 });
  const tile = (n, v, sub) => `<div class="tick"><div class="n">${n}</div><div class="v">${v}</div>${sub || ""}</div>`;
  $("pf-strip").innerHTML = tile("Value", money(value)) + tile("Today", `<span class="${day >= 0 ? "up" : "down"}">${sgn(day)}</span>`, value - day ? pct(day / (value - day) * 100) : "")
    + tile("Total gain", `<span class="${value - cost >= 0 ? "up" : "down"}">${sgn(value - cost)}</span>`, cost ? pct((value - cost) / cost * 100) : "")
    + tile("Cost basis", money(cost)) + tile("Realized gains", `<span class="${realized >= 0 ? "up" : "down"}">${sgn(realized)}</span>`, `<span class="sub">from sales</span>`);
  table($("pf-table"), [
    {k: "sym", t: "Symbol", f: p => `${sym(p.sym)}<div class="nm" style="max-width:200px">${esc(p.name || "")}</div>`},
    {k: "qty", t: "Shares", r: 1, f: p => (+p.qty.toFixed(6)).toLocaleString()},
    {k: "avg", t: "Avg cost", r: 1, f: p => money(p.avg)},
    {k: "price", t: "Price", r: 1, f: p => money(p.price)},
    {k: "dayChg", t: "Today", r: 1, f: p => p.dayChg == null ? "–" : `<span class="${p.dayChg >= 0 ? "up" : "down"}">${sgn(p.dayChg)}</span> ${pct(p.dayPct)}`},
    {k: "value", t: "Value", r: 1, f: p => money(p.value)},
    {k: "gain", t: "Total P&L", r: 1, f: p => p.gain == null ? "–" : `<span class="${p.gain >= 0 ? "up" : "down"}">${sgn(p.gain)}</span> ${pct(p.gainPct)}`},
    {k: "weight", t: "Weight", r: 1, f: p => p.weight.toFixed(1) + "%"},
  ], open.sort((a, b) => (b.value || 0) - (a.value || 0)), "No holdings yet. Add a trade above, for example 10 shares of VOO.");
  $("pf-alloc").innerHTML = open.map((p, i) => `<div title="${esc(p.sym)} ${p.weight.toFixed(1)}%" style="width:${p.weight}%;background:${PAL[i % PAL.length]}"></div>`).join("");
  $("pf-alloc").hidden = !open.length;
  const txs = [...P.tx].sort((a, b) => b.date.localeCompare(a.date) || b.n - a.n);
  $("pf-tx").innerHTML = txs.length ? "<thead><tr><th>Date</th><th>Trade</th><th class='r'>Shares</th><th class='r'>Price</th><th class='r'>Amount</th><th></th></tr></thead><tbody>" +
    txs.map(t => `<tr><td>${esc(t.date)}</td><td><span class="pill ${t.side === "buy" ? "up" : "down"}">${t.side === "buy" ? "Buy" : "Sell"}</span> ${sym(t.sym)}</td>
      <td class="r">${(+t.qty).toLocaleString()}</td><td class="r">${money(t.price)}</td><td class="r">${money(t.qty * t.price)}</td>
      <td class="r"><button class="pf-x" data-id="${t.id}" title="Delete this trade">✕</button></td></tr>`).join("") + "</tbody>"
    : `<tr><td class="empty">No trades yet.</td></tr>`;
  $("pf-tx").querySelectorAll(".pf-x").forEach(b => b.onclick = () => { if (!confirm("Delete this trade?")) return;
    P.tx = P.tx.filter(t => t.id !== b.dataset.id); pfSave(); pfRender(); });
  pfChart(P);
}
async function pfChart(P) {
  const box = $("pf-chart");
  if (!P.tx.length) { box.innerHTML = `<div class="empty">Add a trade to see your performance.</div>`; return; }
  const syms = [...new Set(P.tx.map(t => t.sym))], start = P.tx.map(t => t.date).sort()[0];
  let H;
  try { H = await Promise.all([...syms, "^GSPC"].map(s => getChart(s, "2y"))); } catch (e) { box.innerHTML = `<div class="empty">Chart unavailable right now.</div>`; return; }
  if (pfCur() !== P) return;
  const day = t => new Date(t * 1000).toLocaleDateString("en-CA", { timeZone: "America/New_York" });
  const series = H.map(h => { const m = new Map(); h.t.forEach((t, i) => m.set(day(t), h.c[i])); return m; });
  const spx = series[series.length - 1], dates = [...spx.keys()].filter(d => d >= start);
  if (dates.length < 2) { box.innerHTML = `<div class="empty">The chart starts after your first full trading day.</div>`; return; }
  const last = series.map(() => null), qty = {}, txs = [...P.tx].sort((a, b) => a.date.localeCompare(b.date) || a.n - b.n);
  let k = 0, spxUnits = 0, invested = 0; const V = [], S = [], I = [];
  for (const d of dates) {
    series.forEach((m, i) => { if (m.has(d)) last[i] = m.get(d); });
    while (k < txs.length && txs[k].date <= d) {
      const t = txs[k++], amt = t.qty * t.price, px = last[series.length - 1];
      if (t.side === "buy") { qty[t.sym] = (qty[t.sym] || 0) + t.qty; invested += amt; if (px) spxUnits += amt / px; }
      else { const q = Math.min(t.qty, qty[t.sym] || 0); qty[t.sym] = (qty[t.sym] || 0) - q; invested -= q * t.price; if (px) spxUnits = Math.max(0, spxUnits - q * t.price / px); }
    }
    let v = 0; syms.forEach((s, i) => { v += (qty[s] || 0) * (last[i] ?? 0); });
    V.push(v); S.push(spxUnits * (last[series.length - 1] || 0)); I.push(invested);
  }
  const W = 640, Ht = 220, all = [...V, ...S, ...I].filter(x => x > 0), lo = Math.min(...all) * .97, hi = Math.max(...all) * 1.03;
  const X = i => (i / (dates.length - 1) * W).toFixed(1), Y = v => (Ht - (v - lo) / ((hi - lo) || 1) * Ht).toFixed(1);
  const line = (a, c, dash) => `<polyline fill="none" stroke="${c}" stroke-width="2" ${dash ? 'stroke-dasharray="4 4"' : ""} points="${a.map((v, i) => X(i) + "," + Y(v)).join(" ")}"/>`;
  const vN = V[V.length - 1], sN = S[S.length - 1];
  box.innerHTML = `<svg viewBox="0 0 ${W} ${Ht}" width="100%" height="${Ht}" preserveAspectRatio="none" role="img" aria-label="Portfolio value over time">
      ${line(I, "var(--muted)", 1)}${line(S, "#f5b942")}${line(V, vN >= sN ? "var(--up)" : "var(--accent)")}</svg>
    <div class="sub" style="display:flex;gap:14px;flex-wrap:wrap;margin-top:6px">
      <span><b style="color:${vN >= sN ? "var(--up)" : "var(--accent)"}">━</b> Your portfolio ${money(vN, 0)}</span>
      <span><b style="color:#f5b942">━</b> Same money in the S&amp;P 500 ${money(sN, 0)}</span>
      <span><b>┅</b> Net money put in (buys minus sales) ${money(I[I.length - 1], 0)}</span></div>
    <div class="note">${vN >= sN ? "You're ahead of" : "You're behind"} the S&amp;P 500 by ${money(Math.abs(vN - sN), 0)} since ${esc(start)}. Daily closes; today's live prices are in the table.</div>`;
}
$("pf-date").value = today(); $("pf-date").max = today();
$("pf-sym").addEventListener("input", () => {
  const q = $("pf-sym").value.trim();
  $("pf-syms").innerHTML = q ? qLocal(q).map(r => `<option value="${esc(r.s.startsWith("c:") ? r.s.slice(2) + "-USD" : r.s)}">${esc(r.n)}</option>`).join("") : "";
});
$("pf-sym").addEventListener("change", async () => {
  const s = $("pf-sym").value.trim().toUpperCase(); if (!s) return;
  $("pf-sym").value = s; $("pf-msg").textContent = "Getting live price…";
  try { const q = await pfQuote(s, true); $("pf-px").value = (+q.price).toFixed(q.price < 2 ? 4 : 2); $("pf-msg").textContent = `${q.name || s}: live price filled in.`; }
  catch (e) { $("pf-msg").textContent = `Couldn't find "${s}". Check the ticker (crypto looks like BTC-USD).`; }
});
$("pf-date").addEventListener("change", async () => {  // past date: fill that day's closing price
  const s = $("pf-sym").value.trim().toUpperCase(), d = $("pf-date").value; if (!s || !d || d >= today()) return;
  try { const h = await getChart(s, "2y"); let px = null;
    h.t.forEach((t, i) => { if (new Date(t * 1000).toLocaleDateString("en-CA", { timeZone: "America/New_York" }) <= d) px = h.c[i]; });
    if (px != null) { $("pf-px").value = (+px).toFixed(px < 2 ? 4 : 2); $("pf-msg").textContent = `Closing price on ${d} filled in.`; } } catch (e) {}
});
$("pf-add").onclick = async () => {
  const P = pfCur(), s = $("pf-sym").value.trim().toUpperCase(), side = $("pf-side").value, qty = parseFloat($("pf-qty").value), date = $("pf-date").value || today();
  let price = parseFloat($("pf-px").value);
  if (!/^[A-Z0-9.\-^=]{1,20}$/.test(s)) return $("pf-msg").textContent = "Enter a ticker, e.g. AAPL, VOO or BTC-USD.";
  if (!(qty > 0)) return $("pf-msg").textContent = "Enter how many shares.";
  if (date > today()) return $("pf-msg").textContent = "The date can't be in the future.";
  if (!(price > 0)) { try { price = (await pfQuote(s, true)).price; } catch (e) { return $("pf-msg").textContent = `Couldn't find "${s}".`; } }
  if (side === "sell") { const held = (pfPositions(P.tx.filter(t => t.date <= date)).pos.find(p => p.sym === s) || {}).qty || 0;
    if (qty > held + 1e-9) return $("pf-msg").textContent = `You only held ${(+held.toFixed(6))} ${s} on ${date}.`; }
  P.tx.push({ id: pfId(), n: Date.now(), sym: s, side, qty, price: +price, date });
  pfSave(); $("pf-msg").textContent = `${side === "buy" ? "Bought" : "Sold"} ${qty} ${s} at ${money(price)}.`;
  $("pf-sym").value = ""; $("pf-px").value = ""; pfRender();
};
$("pf-sel").onchange = () => { PF.active = $("pf-sel").value; pfSave(); pfRender(); };
$("pf-new").onclick = () => { const n = (prompt("Name for the new portfolio:", `Portfolio ${PF.list.length + 1}`) || "").trim().slice(0, 40); if (!n) return;
  const p = { id: pfId(), name: n, tx: [] }; PF.list.push(p); PF.active = p.id; pfSave(); pfRender(); };
$("pf-ren").onclick = () => { const P = pfCur(), n = (prompt("Rename portfolio:", P.name) || "").trim().slice(0, 40); if (n) { P.name = n; pfSave(); pfRender(); } };
$("pf-del").onclick = () => { const P = pfCur(); if (!confirm(`Delete "${P.name}" and all its trades? This can't be undone.`)) return;
  PF.list = PF.list.filter(p => p !== P); if (!PF.list.length) PF.list.push({ id: pfId(), name: "My Portfolio", tx: [] });
  PF.active = PF.list[0].id; pfSave(); pfRender(); };
$("pf-exp").onclick = () => { const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(PF, null, 1)], { type: "application/json" }));
  a.download = `capital-circuit-portfolios-${today()}.json`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); };
$("pf-imp").onchange = async () => {
  const f = $("pf-imp").files[0]; if (!f) return;
  try { const v = JSON.parse(await f.text());
    const ok = v && Array.isArray(v.list) && v.list.every(p => p && typeof p.name === "string" && Array.isArray(p.tx) && p.tx.every(t =>
      /^[A-Z0-9.\-^=]{1,20}$/.test(t.sym) && (t.side === "buy" || t.side === "sell") && t.qty > 0 && t.price > 0 && /^\d{4}-\d{2}-\d{2}$/.test(t.date)));
    if (!ok) throw 0;
    v.list.forEach(p => { p.id = pfId(); p.name = p.name.slice(0, 40); p.tx.forEach((t, i) => { t.id = pfId(); t.n = t.n || i; }); PF.list.push(p); });
    PF.active = v.list[0].id; pfSave(); pfRender(); $("pf-msg").textContent = `Imported ${v.list.length} portfolio(s).`;
  } catch (e) { alert("That file isn't a Capital Circuit portfolio export."); }
  $("pf-imp").value = "";
};
let pfTimer = null;
// one file with everything this site keeps in the browser
const BK = /^cc-(portfolios|watchlist|screens|filters|home|scan|scan-cols|screener|chart-ind|chart-iv|draw|lc|theme)(-v\d+)?$/;
$("bk-exp").onclick = () => { const v = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (BK.test(k)) v[k] = localStorage.getItem(k); }
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify({ site: "capitalcircuit.org", saved: new Date().toISOString(), data: v })], { type: "application/json" })); a.download = "capital-circuit-backup.json"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5e3); };
$("bk-imp").onchange = async () => { const f = $("bk-imp").files[0]; if (!f) return;
  try { const j = JSON.parse(await f.text()), E = Object.entries(j.data || {}).filter(([k, v]) => BK.test(k) && typeof v === "string"); if (j.site !== "capitalcircuit.org" || !E.length) throw 0;
    E.forEach(([k, v]) => { if (k !== "cc-theme") JSON.parse(v); }); if (!confirm("Replace what is saved in this browser with the backup?")) return;
    E.forEach(([k, v]) => localStorage.setItem(k, v)); location.reload(); } catch (e) { $("bk-msg").textContent = "That file isn't a Capital Circuit backup."; } finally { $("bk-imp").value = ""; } };

// ---------- World markets: docs/world.js + world.json ----------
let wmP = null; const wmLoad = () => wmP ||= new Promise((ok, no) => { const s = document.createElement("script"); s.src = "/world.js?v=2"; s.onload = ok; s.onerror = () => { wmP = null; no(); }; document.head.append(s); });
async function loadWEI() {
  const el = $("markets-wei"); if (!el.innerHTML) el.innerHTML = '<div class="card"><h2>World markets</h2><div class="skel" style="height:420px"></div></div>';
  const [J] = await Promise.all([getJSON("/world.json"), wmLoad().catch(() => {})]);
  if (!J || !window.WLD) { el.innerHTML = '<div class="card"><h2>World markets</h2><div class="empty">The market list didn\'t load. Reload the page to try again.</div></div>'; return; }
  WLD.show(el, J);
}

// ---------- GC: Treasury yield curve ----------
function drawCurve() {
  const C = D.curve || {}, cs = C.curves || [];
  if (!cs.length) { $("gc").innerHTML = `<div class="empty">Yield curve data unavailable this run.</div>`; return; }
  const T = C.tenors, W = 640, H = 230, pad = 34, vals = cs.flatMap(c => c.y).filter(v => v != null);
  const lo = Math.floor((Math.min(...vals) - .15) * 4) / 4, hi = Math.ceil((Math.max(...vals) + .15) * 4) / 4;
  const X = i => pad + i * (W - pad - 10) / (T.length - 1), Y = v => 10 + (hi - v) / (hi - lo) * (H - 40);
  const col = ["var(--accent)", "var(--muted)", "#6f93b8"], dash = ["", "4 4", "2 5"];
  const grid = []; for (let v = lo; v <= hi + 1e-9; v += .25) grid.push(`<line x1="${pad}" x2="${W - 10}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${pad - 6}" y="${Y(v) + 4}" text-anchor="end" font-size="10" fill="var(--muted)">${v.toFixed(2)}</text>`);
  const lines = cs.map((c, k) => `<polyline fill="none" stroke="${col[k]}" stroke-width="${k ? 1.6 : 2.6}" stroke-dasharray="${dash[k]}" points="${c.y.map((v, i) => v == null ? "" : X(i) + "," + Y(v)).join(" ")}"/>`).join("");
  const dots = cs[0].y.map((v, i) => v == null ? "" : `<circle cx="${X(i)}" cy="${Y(v)}" r="3.2" fill="var(--accent)"/>`).join("");
  const xl = T.map((t, i) => `<text x="${X(i)}" y="${H - 8}" text-anchor="middle" font-size="10" fill="var(--muted)">${t.replace(" Mo", "M").replace(" Yr", "Y")}</text>`).join("");
  const y = cs[0].y;
  const dl = d => new Date(d + "T12:00:00Z").toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" }), X2 = C.back || [], bp = (v, o) => v == null || o == null ? '<span class="sub">–</span>' : (d => d ? (d > 0 ? "+" : "−") + Math.abs(d) : "0")(Math.round((v - o) * 100));
  $("gc-d").textContent = `close of ${dl(cs[0].date)}`;
  $("gc").innerHTML = `<div class="gcx"><div><svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Treasury yield curve">${grid.join("")}${lines}${dots}${xl}</svg>
    <div class="sub" style="display:flex;gap:4px 16px;flex-wrap:wrap;margin:6px 0">${cs.map((c, k) => `<span><b style="color:${col[k]}">━</b> ${k ? esc(c.label) + ", " : ""}${dl(c.date)}</span>`).join("")}</div></div>
    ${X2.length ? `<div class="wscroll"><table class="wmt"><thead><tr><th>Maturity</th><th class="r">Yield</th>${X2.map(c => `<th class="r">${esc(c.label)}<small>since ${dl(c.date).replace(/, \d+/, "")}</small></th>`).join("")}</tr></thead><tbody>${T.map((n, i) => `<tr><td>${n.replace(" Mo", n === "1 Mo" ? " month" : " months").replace(" Yr", n === "1 Yr" ? " year" : " years")}</td><td class="r"><b>${y[i] == null ? "–" : y[i].toFixed(2) + "%"}</b></td>${X2.map(c => `<td class="r">${bp(y[i], c.y[i])}</td>`).join("")}</tr>`).join("")}
      ${[["10 years minus 2 years", "10 Yr", "2 Yr"], ["10 years minus 3 months", "10 Yr", "3 Mo"]].map(([n, a, b]) => { const s = L => { const p = L[T.indexOf(a)], q = L[T.indexOf(b)]; return p == null || q == null ? null : p - q; }, v = s(y); return v == null ? "" : `<tr class="wsp2"><td>${n}${v < 0 ? " (inverted)" : ""}</td><td class="r"><b>${(v < 0 ? "−" : "+") + Math.abs(v).toFixed(2)}</b></td>${X2.map(c => `<td class="r">${bp(v, s(c.y))}</td>`).join("")}</tr>`; }).join("")}</tbody></table></div>` : ""}</div>
    <div class="note">Changes in basis points: 100 = one percentage point. Source: U.S. Treasury. When short-term yields are above long-term ones the curve is "inverted", which has often come before recessions, but not always and not on a schedule.</div>`;
}

// ---------- Calendar: earnings, ex-dividends, economy ----------
// what markets expect: Fed odds (fed funds futures) and price ranges (options), worked out by bot/expect.py
(function expectations() {
  const X = D.expect || {}, F = X.fed, Q = X.opt, box = $("calendar-expect"); if (!F?.rows?.length && !Q?.rows?.length) { box.hidden = true; return; }
  const when = t => new Date(t * 1000).toLocaleString("en-US", { timeZone: "America/New_York", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" }) + " ET";
  const dl = d => new Date(d + "T12:00:00Z").toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" }), pc = v => v < 1 ? "<1%" : v > 99 ? ">99%" : v + "%", rg = (a, b) => `${a.toFixed(2)}–${b.toFixed(2)}%`;
  if (F?.rows?.length) { const n = F.rows[0], names = ["Cut", "No change", "Hike"];
    $("xp-fed").innerHTML = `<h3>Fed decision on ${dl(n.d)}</h3><div class="xp-b">${names.map((x, i) => `<div><span>${x}</span><i><em style="width:${n.step[i]}%"></em></i><b>${pc(n.step[i])}</b></div>`).join("")}</div>
      <p class="sub">The Fed's target range is now ${rg(F.lo, F.hi)}. The later columns compare with today's range.</p><div class="scroll"><table id="xp-f"></table></div><p class="sub">Worked out from 30-day fed funds futures, prices of ${when(F.ts)}.</p>`;
    table($("xp-f"), [{ k: "d", t: "Meeting", f: r => `<span class="nowrap">${dl(r.d)}</span>` }, { k: "r", t: "Expected rate after", r: 1, f: r => r.r.toFixed(2) + "%" }, { k: "best", t: "Most likely range", r: 1, f: r => `${rg(r.best[0], r.best[1])} <span class="sub">${r.best[2]}%</span>` },
      ...["Lower than now", "Same as now", "Higher than now"].map((t, i) => ({ k: "v" + i, t, r: 1, f: r => pc(r.vs[i]) }))], F.rows, "");
  } else $("xp-fed").hidden = true;
  if (Q?.rows?.length) { const L = [["w", "This week"], ["m", "1 month"], ["q", "3 months"]].filter(([k]) => Q.rows.some(r => r.e[k]));
    const lv = (r, v) => { if (!r.lv) return ""; const x = r.lv * (1 + v / 100); return x.toLocaleString("en-US", { maximumFractionDigits: x >= 1000 ? 0 : 2, minimumFractionDigits: x >= 1000 ? 0 : 2 }); }, sv = v => (v < 0 ? "−" : "+") + Math.abs(v).toFixed(1) + "%";
    tabs($("xp-tabs"), L.map(([k, t]) => ({ label: `${t} <span class="sub">· to ${dl(Q.ex[k] || Q.rows.find(r => r.e[k]).e[k].d).replace(/, \d{4}$/, "")}</span>`, k })), ({ k }) => table($("xp-t"), [
      { k: "n", t: "Market", f: r => `<a class="sym" hre\u0066="#s/${r.s}">${esc(r.n)}</a>` }, { k: "lv", t: "Price then", r: 1, f: r => lv(r, 0) || "–" },
      { k: "lo", t: "Likely range", r: 1, f: r => `<span class="nowrap">${lv(r, r.e[k].lo)} – ${lv(r, r.e[k].hi)}</span><div class="sub nowrap">${sv(r.e[k].lo)} to ${sv(r.e[k].hi)}</div>` },
      ...["Down 10%+", "Down 5%+", "Up 5%+", "Up 10%+"].map((t, i) => ({ k: "p" + i, t, r: 1, f: r => pc(r.e[k].p[i]) }))], Q.rows.filter(r => r.e[k]), ""));
    $("xp-n").innerHTML = `"Likely range": option prices put about a 2 in 3 chance on finishing inside it. The other columns are the chance of finishing that far from the price at the time, ${when(Math.max(...Q.rows.map(r => r.ts)))}. Bitcoin and Ether come from options on their funds (IBIT, ETHA).
      These are prices people pay, not forecasts. Options usually overstate moves: since 1993 the S&P 500 stayed inside the one-month range implied by the VIX 84% of the time, where 68% would be expected.`;
  } else $("xp-opt").hidden = true;
  const ts = Math.max(F?.ts || 0, ...(Q?.rows || []).map(r => r.ts)); $("xp-as").textContent = ts ? "as of " + when(ts) : "";
})();
const CAL = D.calendar || {};
const FLAG = { "United States": "US", "Euro Zone": "EU", "China": "CN", "Japan": "JP", "United Kingdom": "GB", "Germany": "DE", "Canada": "CA" };
function calDay(day) {
  const ern = (CAL.earnings || []).filter(e => e.date === day), dvd = (CAL.dividends || []).filter(e => e.date === day), eco = (CAL.economy || []).filter(e => e.date === day);
  table($("cal-ern"), [
    {k: "symbol", t: "Company", f: e => `${sym(e.symbol)}<div class="nm" style="max-width:230px">${esc(e.name)}</div>`},
    {k: "time", t: "When", f: e => `<span class="${e.time === "Before open" ? "soon" : "sub"}">${esc(e.time)}</span>`},
    {k: "eps_est", t: "EPS estimate", r: 1, f: e => e.eps_est == null ? "–" : money(e.eps_est)},
    {k: "eps_last_year", t: "Same qtr last year", r: 1, f: e => e.eps_last_year == null ? "–" : money(e.eps_last_year)},
    {k: "cap", t: "Market cap", r: 1, f: e => e.cap ? usd(e.cap) : "–"},
    {k: "quarter", t: "Quarter", r: 1, f: e => `<span class="sub">${esc(e.quarter || "")}</span>`},
  ], ern, "No earnings from tracked or $2B+ companies on this day.");
  table($("cal-dvd"), [
    {k: "symbol", t: "Company", f: e => `${sym(e.symbol)}<div class="nm" style="max-width:200px">${esc(e.name)}</div>`},
    ...(dvd.some(e => e.amount != null) ? [{k: "amount", t: "Amount", r: 1, f: e => e.amount == null ? "–" : "$" + (+e.amount).toFixed(4).replace(/0{1,2}$/, "")}] : []),
    {k: "annual", t: "Per year", r: 1, f: e => e.annual == null ? "–" : "$" + (+e.annual).toFixed(2)},
    {k: "pay", t: "Paid on", r: 1, f: e => `<span class="sub">${esc(e.pay || "–")}</span>`},
  ], dvd, "No ex-dividend dates on this day.");
  // Only show an "actual" once the release time has passed (the source sometimes fills it early)
  const nowET = new Date().toLocaleString("sv-SE", { timeZone: "America/New_York" }).slice(0, 16);
  const released = e => `${e.date} ${/^\d{1,2}:\d{2}$/.test(e.et || "") ? e.et.padStart(5, "0") : "23:59"}` <= nowET;
  const et = g => { const m = /^(\d{1,2}):(\d{2})$/.exec(g || ""); if (!m) return g || "–"; const h = +m[1]; return `${h % 12 || 12}:${m[2]} ${h < 12 ? "AM" : "PM"}`; };
  table($("cal-eco"), [
    {k: "et", t: "Time", f: e => `<span class="sub nowrap">${esc(et(e.et))}</span>`},
    {k: "event", t: "Event", f: e => `<span class="cc">${FLAG[e.country] || ""}</span>${esc(e.event)}`},
    {k: "actual", t: "Actual", r: 1, f: e => e.actual && released(e) ? `<b>${esc(e.actual)}</b>` : `<span class="sub">${released(e) ? "–" : "pending"}</span>`},
    ...(eco.some(e => e.consensus) ? [{k: "consensus", t: "Expected", r: 1, f: e => esc(e.consensus || "–")}] : []),
    {k: "previous", t: "Previous", r: 1, f: e => `<span class="sub">${esc(e.previous || "–")}</span>`},
  ], eco, "No major economic releases on this day.");
}
{
  const days = CAL.days || [], tdy = new Date().toLocaleDateString("en-CA", { timeZone: "America/New_York" });
  const lab = d => d === tdy ? "Today" : new Date(d + "T12:00:00Z").toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric", timeZone: "UTC" });
  if (days.length) tabs($("cal-days"), days.map(d => ({ label: `${lab(d)} <span class="sub">· ${(CAL.earnings || []).filter(e => e.date === d).length} earnings</span>`, d })), x => calDay(x.d));
  else $("cal-days").innerHTML = `<div class="empty">Calendar data unavailable this run.</div>`;
}

// ---------- Financial statements (SEC XBRL, built daily by the bot: /fin/TICKER.json) ----------
const bigUsd = v => v == null ? "–" : Math.abs(v) >= 1e12 ? "$" + (v / 1e12).toFixed(2) + "T" : usd(v);
const ratio = (a, b) => a != null && b ? a / b : null;
const FIN_DEF = {
  is: { t: "Income", rows: [["revenue", "Revenue", "b"], ["cogs", "Cost of revenue"], ["gross", "Gross profit", "b"], ["rnd", "Research & development"],
    ["sga", "Selling, general & admin"], ["opinc", "Operating income", "b"], ["pretax", "Pre-tax income"], ["tax", "Income tax"], ["netinc", "Net income", "b"],
    ["eps", "EPS (diluted)", "ps"], ["shares", "Diluted shares", "sh"],
    [c => ratio(c.gross, c.revenue), "Gross margin", "pct"], [c => ratio(c.opinc, c.revenue), "Operating margin", "pct"], [c => ratio(c.netinc, c.revenue), "Net margin", "pct"]],
    chart: [["revenue", "Revenue"], ["netinc", "Net income"]] },
  bs: { t: "Balance sheet", rows: [["cash", "Cash & equivalents"], ["cur_assets", "Current assets"], ["assets", "Total assets", "b"], ["cur_liab", "Current liabilities"],
    ["liab", "Total liabilities", "b"], ["ltdebt", "Long-term debt"], ["equity", "Shareholders' equity", "b"],
    [c => ratio(c.cur_assets, c.cur_liab), "Current ratio", "x"], [c => ratio(c.ltdebt, c.equity), "Debt / equity", "x"]],
    chart: [["assets", "Total assets"], ["liab", "Total liabilities"]] },
  cf: { t: "Cash flow", rows: [["ocf", "Operating cash flow", "b"], ["capex", "Capital expenditures", "neg"], ["fcf", "Free cash flow", "b"],
    ["buyback", "Share buybacks", "neg"], ["divpaid", "Dividends paid", "neg"], ["dps", "Dividends per share", "ps"]],
    chart: [["ocf", "Operating cash flow"], ["fcf", "Free cash flow"]] },
};
const FIN = { st: "is", per: "annual", data: null, sym: null };
async function loadFin(sym) {
  FIN.sym = sym; FIN.data = null;
  if (!sym || sym.startsWith("^") || /-USD$/.test(sym)) { $("pg-fin-card").hidden = true; return; }
  $("pg-fin-card").hidden = false; $("fin-table").innerHTML = ""; $("fin-chart").innerHTML = `<div class="skel" style="height:150px"></div>`; $("fin-note").textContent = "";
  let d = null;
  try { const r = await fetch(`/fin/${encodeURIComponent(sym)}.json`); if (r.ok) d = await r.json(); } catch (e) {}
  if (FIN.sym !== sym) return;
  if (!d) { $("pg-fin-card").hidden = true; return; }
  FIN.data = d; finDraw();
}
function finDraw() {
  const d = FIN.data, P = d[FIN.per], def = FIN_DEF[FIN.st];
  const seg = (el, items, cur, set) => { el.innerHTML = items.map(([k, t]) => `<button class="${k === cur ? "on" : ""}" data-k="${k}">${t}</button>`).join("");
    el.querySelectorAll("button").forEach(b => b.onclick = () => { set(b.dataset.k); finDraw(); }); };
  seg($("fin-st"), Object.entries(FIN_DEF).map(([k, v]) => [k, v.t]), FIN.st, k => FIN.st = k);
  seg($("fin-per"), [["annual", "Annual"], ["quarterly", "Quarterly"]], FIN.per, k => FIN.per = k);
  const n = P.ends.length, cols = [...Array(n).keys()].map(i => Object.fromEntries(Object.entries(P.rows).map(([k, v]) => [k, v[i]])));
  const rows = def.rows.filter(([k]) => typeof k === "function" ? cols.some(c => k(c) != null) : (P.rows[k] || []).some(v => v != null));
  const money = rows.filter(r => !r[2] || r[2] === "b" || r[2] === "neg").flatMap(([k]) => (P.rows[k] || []).filter(v => v != null).map(Math.abs));
  const sc = Math.max(0, ...money) >= 1e10 ? 1e9 : 1e6, unit = sc === 1e9 ? "billions" : "millions", dp = sc === 1e9 ? 2 : 0;
  const acct = v => { const x = Math.abs(v / sc).toLocaleString("en-US", { minimumFractionDigits: dp, maximumFractionDigits: dp }); return v < 0 ? `<span class="neg">(${x})</span>` : x; };
  const fmt = (v, kind) => v == null ? '<span class="sub">—</span>' : kind === "ps" ? (v < 0 ? `<span class="neg">(${Math.abs(v).toFixed(2)})</span>` : v.toFixed(2))
    : kind === "sh" ? (v / 1e6).toLocaleString("en-US", { maximumFractionDigits: 0 }) : kind === "pct" ? (v * 100).toFixed(1) + "%" : kind === "x" ? v.toFixed(2) + "×"
    : acct(kind === "neg" ? -v : v);
  const back = FIN.per === "annual" ? 1 : (n >= 5 ? 4 : 1);
  const grow = (a, b) => a == null || b == null || !b ? '<span class="sub">—</span>' : (() => { const g = (a - b) / Math.abs(b) * 100; return `<span class="${g >= 0 ? "up" : "down"}">${g >= 0 ? "+" : ""}${g.toFixed(1)}%</span>`; })();
  $("fin-table").innerHTML = `<thead><tr><th>USD ${sc === 1e9 ? "bn" : "mn"}</th>${P.labels.map(l => `<th class="r">${esc(l)}</th>`).join("")}<th class="r">${back === 4 ? "YoY" : "Chg"}</th></tr></thead><tbody>` +
    rows.map(([k, label, kind]) => { const vals = cols.map(c => typeof k === "function" ? k(c) : c[k]);
      const g = typeof k === "function" || kind === "pct" || kind === "x" ? '<span class="sub">—</span>' : grow(vals[n - 1], vals[n - 1 - back]);
      return `<tr class="${kind === "b" ? "em" : ""}${typeof k === "function" ? " fcalc" : ""}"><td>${esc(label)}</td>${vals.map(v => `<td class="r">${fmt(v, kind)}</td>`).join("")}<td class="r">${g}</td></tr>`; }).join("") + "</tbody>";
  // chart: two series as grouped bars
  const S = def.chart.map(([k, t]) => [t, (P.rows[k] || []).map(v => v == null ? null : v)]).filter(([, v]) => v.some(x => x != null));
  const all = S.flatMap(([, v]) => v).filter(v => v != null), hi = Math.max(0, ...all), lo = Math.min(0, ...all);
  const W = Math.max(320, $("fin-chart").clientWidth || 640), H = 190, L = 58, top = 8, bot = 22, Y = v => top + (hi - v) / ((hi - lo) || 1) * (H - top - bot), bw = (W - L) / n, cw = Math.min(30, (bw - 10) / Math.max(1, S.length));
  const colr = ["var(--accent)", "var(--teal)"];
  const bars = S.map(([t, v], si) => v.map((x, i) => { if (x == null) return ""; const y0 = Y(0), y = Y(x), cx = L + i * bw + bw / 2 - (S.length * cw) / 2 + si * cw;
    return `<rect x="${cx.toFixed(1)}" y="${Math.min(y, y0).toFixed(1)}" width="${(cw - 3).toFixed(1)}" height="${Math.max(1, Math.abs(y0 - y)).toFixed(1)}" rx="2" fill="${x < 0 ? "var(--down)" : colr[si]}"><title>${esc(t)} ${esc(P.labels[i])}: ${sUsd(x)}</title></rect>`; }).join("")).join("");
  const gl = [hi, (hi + lo) / 2, lo].filter((v, i, a) => a.indexOf(v) === i).map(v => `<line x1="${L}" x2="${W}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${L - 8}" y="${Y(v) + 3}" text-anchor="end" class="axl">${sUsd(v).replace(".00", "")}</text>`).join("");
  const xl = P.labels.map((l, i) => `<text x="${L + i * bw + bw / 2}" y="${H - 6}" text-anchor="middle" class="axl">${esc(l)}</text>`).join("");
  $("fin-chart").innerHTML = S.length ? `<div class="legend">${S.map(([t], i) => `<span><i style="background:${colr[i]}"></i>${esc(t)}</span>`).join("")}</div>
    <svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="${esc(def.t)} chart">${gl}<line x1="${L}" x2="${W}" y1="${Y(0)}" y2="${Y(0)}" stroke="var(--muted)" stroke-opacity=".4"/>${bars}${xl}</svg>` : "";
  $("fin-note").innerHTML = `As reported to the SEC by ${esc(d.name || FIN.sym)}. ${FIN.per === "quarterly" ? "Fourth quarters are derived as full year minus the first three quarters. " : ""}Amounts in USD ${unit}; per-share values in dollars; diluted shares in millions. Fiscal years are labeled by the year they end. Negative values in parentheses.`;
}

// ---------- Stock screener: docs/screener.js, loaded when the page is first opened (bump ?v= when it changes) ----------
const f1 = (v, d = 1, sfx = "") => v == null ? '<span class="sub">–</span>' : v.toFixed(d) + sfx;
const sg = (v, d = 1) => v == null ? '<span class="sub">–</span>' : `<span class="${v >= 0 ? "up" : "down"}">${v >= 0 ? "+" : ""}${v.toFixed(d)}%</span>`;
let scLoading = null;
const scLoad = () => window.SCN ? Promise.resolve() : scLoading ||= new Promise((ok, no) => { const x = document.createElement("script"); x.src = "/screener.js?v=8"; x.onload = ok; x.onerror = () => { scLoading = null; no(new Error("load")); }; document.head.appendChild(x); });
async function scanCard(t) {   // stock pages: statistics grid + similar companies, from the market scanner
  const c = $("pg-scan-card"), pc = $("pg-peer-card"); c.hidden = pc.hidden = true; if (!t || !/^[A-Z]/.test(t)) return;
  const j = await getJSON(`/scan/${t[0]}.json`), r = j?.r?.[t]; if (!r || CH.sym !== t) return;
  await scLoad().catch(() => {}); if (!window.SCN || CH.sym !== t) return;
  $("pg-scan").innerHTML = SCN.snap(r); $("pg-scan-d").innerHTML = `as of ${isoDay(j.sess)}<span class="ht-tip"> · hover a label for its definition</span>`; c.hidden = false;
  if (!r.pr?.length) return;
  const row = x => ({ s: x[0], n: x[1], cap: x[2], pe: x[3], fpe: x[4], rg: x[5], om: x[6], y1: x[7], rs: x[8] }), me = row([t, r.n || $("pg-sub").textContent || t, r.cap, r.pe, r.fpe, r.rg, r.om, r.y1, r.rs]);
  const n1 = v => v == null ? "–" : v.toFixed(1), sp = v => v == null ? "–" : `<span class="${v >= 0 ? "up" : "down"}">${sgn(v).replace(/(\.\d)\d%/, "$1%")}</span>`;
  table($("pg-peers"), [
    {k: "s", t: "Company", f: x => `${x.s === t ? `<b>${esc(x.s)}</b>` : sym(x.s)}<div class="nm">${esc(x.n)}</div>`}, {k: "cap", t: "Mkt cap", r: 1, f: x => usd(x.cap)}, {k: "pe", t: "P/E", r: 1, f: x => n1(x.pe)},
    {k: "fpe", t: "Fwd P/E", r: 1, f: x => n1(x.fpe)}, {k: "rg", t: "Sales growth", r: 1, f: x => sp(x.rg)}, {k: "om", t: "Op. margin", r: 1, f: x => x.om == null ? "–" : x.om.toFixed(1) + "%"},
    {k: "y1", t: "1 year", r: 1, f: x => sp(x.y1)}, {k: "rs", t: "RS rank", r: 1, f: x => x.rs ?? "–"}], [me, ...r.pr.map(row)]);
  $("pg-peer-d").innerHTML = `closest in size, same industry or sector · <a hre\u0066="#s/${encodeURIComponent(t)}/comp/${r.pr.slice(0, 3).map(x => x[0]).join(",")}">compare on a chart</a>`; pc.hidden = false;
}
function scrShow(q) {   // #screener/f=gap~>~4&... opens a shared screen
  const r = (D.sigstats?.rules || {})["down 15%+ in 30 days"]?.["21"], b = D.sigstats?.baseline?.["21"], L = $("sc-lead"); L.hidden = q !== "oversold" || !r;
  if (!L.hidden) L.innerHTML = `<b>Verified signal, record: ${EV_V[(D.evidence?.items || []).find(x => x.id === "oversold")?.v || "mixed"][0].toLowerCase()}. Buying these stocks has trailed simply holding the same stocks since mid-2021.</b> <a href="#evidence/oversold">See the full test</a><br>
    The list shows S&amp;P 500 stocks down 15% or more in 30 days. About 4 in 10 kept falling over the next 30 days, and the worst tenth lost more than ${Math.abs(r.p10).toFixed(0)}%. The average was a gain of ${r.avg}%, against ${b.avg}% for any stock, but most of that edge came before mid-2021.`;
  const el = $("sc-root"); if (!window.SCN) el.innerHTML = `<div class="skel" style="height:420px"></div>`;
  scLoad().then(() => { SCN.watch = { list: () => WL, toggle: s => { WL = WL.includes(s) ? WL.filter(x => x !== s) : [...WL, s].slice(-100); wlSave(); } };
    SCN.mount(el, q); if (q && q !== "oversold") history.replaceState(null, "", location.pathname + "#screener"); },
    () => { el.innerHTML = `<div class="card empty">The screener didn't load. <a href="/stock-screener">Reload the page</a> to try again.</div>`; });
}

// ---------- COMP: compare chart on stock pages ----------
const CMP = { syms: [], range: "1Y" };
const CMP_R = { "1M": ["3mo", 22], "6M": ["1y", 126], "1Y": ["2y", 252], "5Y": ["5y", 260] };
async function loadCompare() {
  const base = CH.sym; if (!base) return;
  $("cmp-r").innerHTML = Object.keys(CMP_R).map(k => `<button class="${k === CMP.range ? "on" : ""}" data-k="${k}">${k}</button>`).join("");
  $("cmp-r").querySelectorAll("button").forEach(b => b.onclick = () => { CMP.range = b.dataset.k; loadCompare(); });
  const list = [base, ...CMP.syms.filter(s => s !== base)].slice(0, 4);
  if (!list.includes("^GSPC")) list.push("^GSPC");
  const [r, n] = CMP_R[CMP.range];
  $("cmp-chart").innerHTML = `<div class="empty">Loading…</div>`;
  const hs = await Promise.all(list.map(s => getChart(s, r).catch(() => null)));
  if (CH.sym !== base) return;
  if (!hs[0]) { $("cmp-chart").innerHTML = `<div class="empty">Comparison unavailable right now.</div>`; return; }
  const key = t => new Date(t * 1000).toISOString().slice(0, 10), dates = hs[0].t.slice(-n).map(key);
  const ser = hs.map(h => { if (!h) return null; const ks = h.t.map(key); let j = 0, last = null;
    return dates.map(d => { while (j < ks.length && ks[j] <= d) last = h.c[j++]; return last; }); });
  const norm = ser.map(a => { if (!a) return null; const f = a.find(v => v != null); return a.map(v => v == null || !f ? null : (v / f - 1) * 100); });
  const vals = norm.flat().filter(v => v != null), lo = Math.min(0, ...vals), hi = Math.max(0, ...vals);
  const W = 640, H = 220, X = i => (i / (dates.length - 1) * W).toFixed(1), Y = v => (8 + (hi - v) / ((hi - lo) || 1) * (H - 16)).toFixed(1);
  const col = ["var(--accent)", "#22c55e", "#f472b6", "#a78bfa", "#f5b942"];
  const lines = norm.map((a, k) => a ? `<polyline fill="none" stroke="${list[k] === "^GSPC" ? "var(--muted)" : col[k]}" stroke-width="${k ? 1.7 : 2.6}" ${list[k] === "^GSPC" ? 'stroke-dasharray="5 4"' : ""}
    points="${a.map((v, i) => v == null ? "" : X(i) + "," + Y(v)).join(" ")}"/>` : "").join("");
  $("cmp-chart").innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" preserveAspectRatio="none"><line x1="0" x2="${W}" y1="${Y(0)}" y2="${Y(0)}" stroke="var(--line)"/>${lines}</svg>
    <div class="sub" style="display:flex;gap:12px;flex-wrap:wrap;margin-top:6px">${list.map((s, k) => { const a = norm[k], e = a ? a.filter(v => v != null).pop() : null;
      return `<span><b style="color:${s === "^GSPC" ? "var(--muted)" : col[k]}">━</b> ${esc(s === "^GSPC" ? "S&P 500" : s.replace(/^\^/, ""))} ${e == null ? "<span class='sub'>n/a</span>" : pct(e)}</span>`; }).join("")}</div>
    <div class="note">Price change only (dividends not included), from ${esc(dates[0])}.</div>`;
}
$("cmp-in").addEventListener("change", () => {
  CMP.syms = $("cmp-in").value.toUpperCase().split(/[\s,]+/).filter(s => /^[A-Z0-9.\-^=]{1,20}$/.test(s)).slice(0, 3);
  loadCompare();
});

// ---------- Watchlist (saved in this browser) ----------
const WL_KEY = "cc-watchlist-v1";
let WL = (() => { try { const v = JSON.parse(localStorage.getItem(WL_KEY)); return Array.isArray(v) ? v.filter(s => /^[A-Z0-9.\-^=]{1,20}$/.test(s)).slice(0, 100) : []; } catch (e) { return []; } })();
const wlSave = () => { try { localStorage.setItem(WL_KEY, JSON.stringify(WL)); } catch (e) {} };
const INFO = {};
const getInfo = s => (INFO[s] && Date.now() - INFO[s].t < 9e5) ? INFO[s].p : (INFO[s] = { t: Date.now(), p: fetch(`/api/info?s=${encodeURIComponent(s)}`).then(r => r.ok ? r.json() : null).catch(() => null) }).p;
function pgStar() { const on = WL.includes(CH.sym); $("pg-star").classList.toggle("on", on); $("pg-star").textContent = on ? "★ Watching" : "☆ Watch"; }
$("pg-star").onclick = () => { const s = CH.sym; if (!s) return; WL = WL.includes(s) ? WL.filter(x => x !== s) : [...WL, s].slice(-100); wlSave(); pgStar(); };
const wlLink = s => { const b = s.replace(/-USD$/, ""); return s.endsWith("-USD") && isCoinSym(b) ? "#c/" + b : "#s/" + encodeURIComponent(s); };
// What happened on the stocks you follow, from public filings and today's prices; "new" = not shown on this device before
const WLN_KEY = "cc-wl-seen-v1";
const wlSeen = () => { try { const v = JSON.parse(localStorage.getItem(WLN_KEY)); return new Set(Array.isArray(v) ? v : []); } catch (e) { return new Set(); } };
function wlEvents() {
  const E = [], W = new Set(WL), ago = n => new Date(Date.now() - n * 864e5).toISOString().slice(0, 10), td = new Date().toLocaleDateString("en-CA", { timeZone: "America/New_York" });
  const sd = new Date(td + "T12:00:00Z"); while ([0, 6].includes(sd.getUTCDay())) sd.setUTCDate(sd.getUTCDate() - 1);
  const ses = sd.toISOString().slice(0, 10);                      // latest trading day (weekends count as Friday)
  const add = (s, d, kind, txt, ev, id) => E.push({ s, d, kind, txt, ev, id: id || `${kind}|${s}|${d}|${txt}` });
  for (const x of D.huge_buys || []) if (W.has(x.ticker) && x.date >= ago(30)) add(x.ticker, x.date, "Insider buy", `${esc(niceName(x.owner))} bought ${usd(x.value)}`, "insider");
  const cg = new Set();
  for (const x of D.congress || []) if (W.has(x.ticker) && x.filed >= ago(45)) { const k = [x.ticker, x.politician, x.type, x.filed].join("|"); if (cg.has(k)) continue; cg.add(k);
    add(x.ticker, x.filed, "Congress", `${esc(cleanMember(x.politician))} disclosed a ${x.type === "BUY" ? "purchase" : "sale"} (${esc(x.amount)})`, "congress"); }
  for (const x of (D.calendar || {}).earnings || []) if (W.has(x.symbol) && x.date >= td) add(x.symbol, x.date, "Earnings", `Reports ${x.date === td ? "today" : "on " + fDay(x.date)}${x.time ? ", " + esc(x.time.toLowerCase()) : ""}`, "");
  for (const x of (D.calendar || {}).dividends || []) if (W.has(x.symbol) && x.date >= td) add(x.symbol, x.date, "Dividend", `Ex-dividend ${x.date === td ? "today" : "on " + fDay(x.date)}`, "");
  for (const s of WL) { const f = FSMAP[s]; if (!f) continue;
    if (f.d1 != null && Math.abs(f.d1) >= 4) add(s, ses, "Big move", `${f.d1 > 0 ? "Up" : "Down"} ${Math.abs(f.d1).toFixed(1)}% in the latest session`, "", `move|${s}|${ses}|${f.d1 > 0}`);
    if (f.m1 != null && f.m1 <= -15) add(s, ses, "Oversold", `Down ${Math.abs(f.m1).toFixed(0)}% in 30 days`, "oversold", `os|${s}|${td.slice(0, 7)}`);
    if (f.hi != null && f.hi > -1) add(s, ses, "Near high", "Within 1% of its 52-week high", "", `hi|${s}|${td.slice(0, 7)}`); }
  return E.sort((a, b) => b.d.localeCompare(a.d));
}
const fDay = d => new Date(d + "T12:00:00").toLocaleDateString("en-US", { month: "short", day: "numeric" });
function wlChip() { const el = $("wl-chip"), seen = wlSeen(), n = WL.length ? wlEvents().filter(e => !seen.has(e.id)).length : 0;
  el.hidden = !n; el.textContent = `${n} new on your watchlist`; }
let wlFresh = new Set();
function wlNews() {
  const el = $("wl-news"); if (!WL.length) { el.innerHTML = ""; return; }
  const E = wlEvents(), seen = wlSeen(); E.forEach(e => { if (!seen.has(e.id)) wlFresh.add(e.id); });
  try { localStorage.setItem(WLN_KEY, JSON.stringify([...new Set([...E.map(e => e.id), ...seen])].slice(0, 600))); } catch (e) {}
  E.sort((a, b) => wlFresh.has(b.id) - wlFresh.has(a.id) || b.d.localeCompare(a.d));
  el.innerHTML = `<div class="wln"><div class="wln-h">What's new on your stocks</div>${E.length ? E.slice(0, 25).map(e => `<div class="wln-r"><a class="sym" hre\u0066="${wlLink(e.s)}">${esc(e.s)}</a><span class="wln-k">${e.kind}</span>
    <span class="wln-t">${e.txt}${wlFresh.has(e.id) ? ' <span class="badge">New</span>' : ""}</span>${e.ev && (D.evidence?.items || []).some(x => x.id === e.ev) ? `<a class="ev-l" hre\u0066="#evidence/${e.ev}">Tested record</a>` : "<span></span>"}<span class="sub">${fDay(e.d)}</span></div>`).join("")
    : `<div class="sub">Nothing to report. Insider buys, Congress trades, earnings, ex-dividend dates and big moves on S&amp;P 500 stocks you follow show up here.</div>`}</div>`;
}
// Optional browser notifications (off until you turn them on). docs/alerts.json has everyone's newest filings; the match with your list happens here, so the list never leaves the browser.
const AL_KEY = "cc-alerts-v1", AL_T = { ins: "Insider trades", con: "Congress trades", "8k": "Company news (8-K)" }, AL_OK = "Notification" in window && "serviceWorker" in navigator;
const alGet = () => { try { const v = JSON.parse(localStorage.getItem(AL_KEY)); if (v && typeof v === "object") return { on: !!v.on, k: Array.isArray(v.k) ? v.k : ["ins", "con"], seen: Array.isArray(v.seen) ? v.seen : [] }; } catch (e) {} return { on: false, k: ["ins", "con"], seen: [] }; }, alPut = a => { try { localStorage.setItem(AL_KEY, JSON.stringify(a)); } catch (e) {} };
const alText = ([, , k, ty, who, v, , u]) => k === "8k" ? `Filed company news with the SEC: ${(Array.isArray(who) ? who : [who]).map(c => K8[c] || "item " + c).join(", ")}` : k === "ins" ? `${personName(who)} ${ty === "B" ? "bought" : "sold"} ${usd(v)}` : `${cleanMember(who)} reported ${ty === "B" ? "buying" : "selling"} (${v})`;
async function alCheck(first) {
  const a = alGet(); if (!a.on || !WL.length || !AL_OK || Notification.permission !== "granted") return;
  const J = await getLive("alerts.json"); if (!J?.a) return; const W = new Set(WL), now = alGet(), seen = new Set(now.seen), N = J.a.filter(x => W.has(x[1]) && !seen.has(x[0])); if (!N.length) return;
  alPut({ ...now, seen: [...N.map(x => x[0]), ...now.seen].slice(0, 800) }); if (first) return;   // what was already public when you turned it on isn't news
  const show = N.filter(x => now.k.includes(x[2])), sw = await navigator.serviceWorker.ready, send = (t, b, go, tag) => sw.showNotification(t, { body: b, tag, icon: "/icon-192.png", data: { go } });
  for (const x of show.slice(0, 4)) send(x[1], alText(x), "/stock/" + encodeURIComponent(x[1]), x[0]);
  if (show.length > 4) send("Your watchlist", `${show.length - 4} more new filings on your stocks`, "/watchlist", "more");
}
function alRender(msg) {
  const el = $("wl-al"), a = alGet(), on = a.on && AL_OK && Notification.permission === "granted";
  if (!AL_OK) { el.innerHTML = '<div class="alr sub">This browser can\'t show alerts. On an iPhone, add Capital Circuit to your Home Screen first and open it from there.</div>'; return; }
  el.innerHTML = `<div class="alr"><button class="pf-btn" id="al-b" aria-pressed="${on}">${on ? "Turn alerts off" : "Turn on alerts"}</button>${on ? Object.entries(AL_T).map(([k, t]) => `<label><input type="checkbox" data-k="${k}" ${a.k.includes(k) ? "checked" : ""}> ${t}</label>`).join("") : ""}
    <span class="sub" role="status">${msg || (on ? "Checked every 10 minutes while Capital Circuit is open in a tab. Close the tab and alerts stop." : "Get a notification when a stock on this list has a new filing. No account; your list stays in this browser. Works while the site is open in a tab.")}</span></div>`;
  $("al-b").onclick = async () => { if (on) { alPut({ ...alGet(), on: false }); return alRender(); }
    const p = await Notification.requestPermission(); if (p !== "granted") return alRender("Your browser is blocking notifications from this site. Allow them in the site settings, then try again.");
    alPut({ ...alGet(), on: true }); alRender(); alCheck(true); };
  el.querySelectorAll("input").forEach(i => i.onchange = () => alPut({ ...alGet(), k: [...el.querySelectorAll("input:checked")].map(x => x.dataset.k) }));
}
setTimeout(() => { alCheck(); setInterval(() => alCheck(), 10 * 60e3); }, 15e3);
async function wlRender() {
  wlNews(); alRender();
  if (!WL.length) { $("wl-table").innerHTML = `<tr><td class="empty">Your watchlist is empty. Add a ticker above or tap ☆ Watch on any stock page.</td></tr>`; return; }
  const rows = await Promise.all(WL.map(async s => { const [q, i] = await Promise.all([pfQuote(s).catch(() => null), getInfo(s)]); const now = Date.now() / 1000;
    const nx = (i?.earnings?.next || []).find(t => t > now - 86400), dv = i?.dividend || {};
    const ex = dv.exDate && dv.exDate > now ? { date: dv.exDate, est: false } : dv.nextEx ? { date: dv.nextEx.date, est: dv.nextEx.estimated } : null;
    return { s, name: q?.name || i?.name || "", price: q?.price, d1: q?.prev ? (q.price / q.prev - 1) * 100 : null, nx, ex, yld: dv.yield }; }));
  table($("wl-table"), [
    {k: "s", t: "Symbol", f: r => `<a class="sym" hre\u0066="${wlLink(r.s)}">${esc(r.s)}</a><div class="nm" style="max-width:200px">${esc(r.name)}</div>`},
    {k: "price", t: "Price", r: 1, f: r => `<span data-lp="${esc(r.s)}" data-f="money">${money(r.price)}</span>`},
    {k: "d1", t: "Today", r: 1, f: r => `<span data-lc="${esc(r.s)}">${pct(r.d1)}</span><div class="ext" data-lx="${esc(r.s)}"></div>`},
    {k: "nx", t: "Next earnings", r: 1, f: r => r.nx ? `${fDate(r.nx)}<div class="sub">${rel(r.nx)}</div>` : "–"},
    {k: "ex", t: "Next ex-dividend", r: 1, f: r => r.ex ? `${r.ex.est ? "~" : ""}${fDate(r.ex.date)}<div class="sub">${r.ex.est ? "estimate" : rel(r.ex.date)}</div>` : "–"},
    {k: "yld", t: "Yield", r: 1, f: r => r.yld ? pctv(r.yld) : "–"},
    {t: "", f: r => `<button class="pf-x" data-s="${esc(r.s)}" title="Remove">✕</button>`},
  ], rows, "");
  $("wl-table").querySelectorAll(".pf-x").forEach(b => b.onclick = () => { WL = WL.filter(x => x !== b.dataset.s); wlSave(); wlRender(); });
}
// Tickers from pasted text or a CSV exported from another site: uses the Symbol/Ticker column when there is one
function wlParse(txt) {
  const L = String(txt).replace(/^\uFEFF/, "").split(/\r?\n/).filter(l => l.trim()), cut = l => l.split(/[,;\t]/).map(x => x.trim().replace(/^"|"$/g, ""));
  const hi = L.findIndex(l => cut(l).some(x => /^(symbol|ticker)s?$/i.test(x))), c = hi >= 0 ? cut(L[hi]).findIndex(x => /^(symbol|ticker)s?$/i.test(x)) : -1;
  const raw = c >= 0 && L.length > hi + 1 ? L.slice(hi + 1).map(l => cut(l)[c] || "") : L.join(" ").split(/[\s,;]+/);
  return [...new Set(raw.map(x => x.replace(/^\$/, "").toUpperCase().replace(/^(BRK|BF)[.\/ ]([AB])$/, "$1-$2")).filter(x => /^[A-Z0-9^][A-Z0-9.\-^=]{0,19}$/.test(x) && /[A-Z]/.test(x)))];
}
async function wlBulk(txt, msg) {
  const all = wlParse(txt), T = all.filter(s => !WL.includes(s)).slice(0, Math.max(0, 100 - WL.length));
  if (!all.length) return msg("No tickers found. Try: AAPL, MSFT, VOO"), 0;
  if (!T.length) return msg(WL.length >= 100 ? "Your watchlist is full (100)." : "Already on your watchlist."), 0;
  msg("Checking…"); const ok = [], kept = {};
  for (let i = 0; i < T.length; i += 50) {
    const j = await fetch("/api/quote?s=" + encodeURIComponent(T.slice(i, i + 50).join(","))).then(r => r.ok ? r.json() : null).catch(() => null), q = j?.q || j?.quotes || j;
    if (!q || q.error) return msg("Prices are unavailable right now. Please try again in a minute."), 0;
    for (const s of T.slice(i, i + 50)) if (q[s]?.price != null) { ok.push(s); kept[s] = q[s]; }
  }
  const bad = T.filter(s => !ok.includes(s)); WL = [...WL, ...ok]; Object.assign(LQ.data, kept); wlSave(); homeWL(); wlChip();
  msg(`${ok.length ? `Added ${ok.length === 1 ? ok[0] : ok.length + " symbols"}.` : ""}${bad.length ? ` Not found: ${bad.slice(0, 6).join(", ")}${bad.length > 6 ? "…" : ""}.` : ""}`.trim()); return ok.length;
}
const wlAdd = async () => { if (await wlBulk($("wl-add").value, t => $("wl-msg").textContent = t)) { $("wl-add").value = ""; wlRender(); } };
$("wl-file").onchange = async e => { const f = e.target.files[0]; e.target.value = ""; if (!f) return; if (f.size > 2e6) return $("wl-msg").textContent = "That file is too large."; if (await wlBulk(await f.text(), t => $("wl-msg").textContent = t)) wlRender(); };
// home page: your list first
function homeWL() {
  const el = $("home-wl"); if (!el) return;
  const form = `<form class="hw-f"><input aria-label="Add tickers" placeholder="${WL.length ? "Add tickers" : "AAPL, MSFT, VOO"}" autocomplete="off" spellcheck="false"><button>Add</button></form><div class="sub hw-m" role="status"></div>`;
  const E = WL.length ? wlEvents().slice(0, 4) : [];
  el.innerHTML = WL.length ? `<table class="mini">${WL.slice(0, 12).map(s => `<tr><td><a class="sym" hre\u0066="${wlLink(s)}">${esc(s)}</a></td><td class="r"><span data-lp="${esc(s)}">–</span></td><td class="r"><span data-lc="${esc(s)}">–</span></td></tr>`).join("")}</table>
      ${E.length ? `<div class="sh">News on your stocks</div>${E.map(e => `<div class="hw-e"><a class="sym" hre\u0066="${wlLink(e.s)}">${esc(e.s)}</a> ${e.txt} <span class="sub">${fDay(e.d)}</span></div>`).join("")}` : ""}${form}`
    : `<p class="sub">Paste your tickers to follow them here. No account needed; the list stays in this browser.</p>${form}<p class="sub">Have a list elsewhere? <a href="/watchlist">Import a CSV file</a>.</p>`;
  const f = el.querySelector("form"), i = f.querySelector("input"); f.onsubmit = e => { e.preventDefault(); wlBulk(i.value, t => { const m = el.querySelector(".hw-m"); if (m) m.textContent = t; }); };
  if (typeof lqApply === "function") lqApply();
}
// home page: hide or reorder sections, remembered in this browser
const HM_KEY = "cc-home-v1", HM_T = { board: "Scoreboard", recap: "Market brief", hm2: "Heatmaps", strip: "Prices table", sc: "Verified signals", movers: "Movers", ins: "Insider trades", con: "Congress trades", wl: "Your watchlist", cond: "S&P 500 conditions", news: "Headlines" };
const HM_Z = { Top: ["board", "recap", "hm2"], Main: ["strip", "sc", "movers", "ins", "con"], Side: ["wl", "cond", "news"] }, hmE = k => document.querySelector(`#view-stocks [data-m="${k}"]`);
const hmGet = () => { let v = {}; try { v = JSON.parse(localStorage.getItem(HM_KEY)) || {}; } catch (e) {} const off = Array.isArray(v.off) ? v.off : [], ord = {};
  for (const [z, L] of Object.entries(HM_Z)) { const o = (Array.isArray(v.ord?.[z]) ? v.ord[z] : []).filter(k => L.includes(k)); ord[z] = [...new Set([...o, ...L])]; } return { off, ord }; };
function hmApply() { const h = hmGet();
  for (const [z, L] of Object.entries(h.ord)) { const E = L.map(hmE).filter(Boolean); if (!E.length) continue; if (E.some((e, i) => i && !(E[i - 1].compareDocumentPosition(e) & 4))) { const at = document.createComment(""); (HM_Z[z].map(hmE).filter(Boolean).reduce((a, b) => a.compareDocumentPosition(b) & 4 ? a : b)).before(at); E.forEach(e => at.before(e)); at.remove(); } }
  for (const k of Object.keys(HM_T)) hmE(k)?.classList.toggle("hm-off", h.off.includes(k)); }
function hmPanel() { const h = hmGet(), save = () => { try { localStorage.setItem(HM_KEY, JSON.stringify(h)); } catch (e) {} hmApply(); hmPanel(); };
  $("hcz-p").innerHTML = `<h2>Customize this page <span class="tag">saved in this browser</span></h2><div class="hcz-g">${Object.entries(h.ord).map(([z, L]) => `<div><b>${z}</b>${L.map((k, i) => `<div class="hcz-r"><label><input type="checkbox" data-k="${k}" ${h.off.includes(k) ? "" : "checked"}> ${esc(HM_T[k])}</label><button data-z="${z}" data-i="${i}" data-d="-1" aria-label="Move ${esc(HM_T[k])} up" ${i ? "" : "disabled"}>↑</button><button data-z="${z}" data-i="${i}" data-d="1" aria-label="Move ${esc(HM_T[k])} down" ${i < L.length - 1 ? "" : "disabled"}>↓</button></div>`).join("")}</div>`).join("")}</div><button class="pf-btn" id="hcz-x">Back to the original layout</button>`;
  $("hcz-p").querySelectorAll("input").forEach(i => i.onchange = () => { h.off = i.checked ? h.off.filter(k => k !== i.dataset.k) : [...h.off, i.dataset.k]; save(); });
  $("hcz-p").querySelectorAll("button[data-z]").forEach(b => b.onclick = () => { const L = h.ord[b.dataset.z], i = +b.dataset.i, j = i + +b.dataset.d; [L[i], L[j]] = [L[j], L[i]]; save(); });
  $("hcz-x").onclick = () => { try { localStorage.removeItem(HM_KEY); } catch (e) {} hmApply(); hmPanel(); }; }
$("hcz-b").onclick = () => { const o = $("hcz-p").hidden; $("hcz-p").hidden = !o; $("hcz-b").setAttribute("aria-expanded", String(o)); if (o) { hmPanel(); $("hcz-p").scrollIntoView({ block: "nearest" }); } };
try { if (localStorage.getItem(HM_KEY)) hmApply(); } catch (e) {}
homeWL(); window.addEventListener("hashchange", homeWL); window.addEventListener("storage", e => { if (e.key === WL_KEY) { try { WL = JSON.parse(e.newValue) || []; } catch (x) {} homeWL(); } });
$("wl-add-btn").onclick = wlAdd; $("wl-add").addEventListener("keydown", e => { if (e.key === "Enter") wlAdd(); });
$("wl-add").addEventListener("input", () => { const q = $("wl-add").value.trim();
  $("pf-syms").innerHTML = q ? qLocal(q).map(r => `<option value="${esc(r.s.startsWith("c:") ? r.s.slice(2) + "-USD" : r.s)}">${esc(r.n)}</option>`).join("") : ""; });

// ---------- Hyperliquid wallet tracker (#wallet, /hyperliquid-wallet-tracker): any address, read by the visitor's browser from Hyperliquid's public API ----------
// Leaderboard = D.hlb (bot: crypto.hl_leaders, hourly). Recent addresses: localStorage "cc-hlw-v1" (this browser only).
const HW = { a: null, r: "month", m: "pnl", d: null, tok: 0, timer: 0, lw: "month" };
const hwOk = a => /^0x[0-9a-f]{40}$/i.test(a || "");
const hwShort = a => a.slice(0, 6) + "…" + a.slice(-4);
const hwPx = v => v == null || !isFinite(v) ? "–" : (+v).toLocaleString("en-US", { maximumSignificantDigits: Math.abs(v) >= 1000 ? 7 : 5 });
const hwUsd = v => v == null || !isFinite(v) ? "–" : (v < 0 ? "−" : "") + (Math.abs(v) >= 1e5 ? usd(Math.abs(v)) : "$" + Math.abs(v).toLocaleString("en-US", { maximumFractionDigits: Math.abs(v) >= 100 ? 0 : 2 }));
const hwPnl = v => v == null || !isFinite(v) ? "–" : `<span class="${v >= 0 ? "up" : "down"}">${v >= 0 ? "+" : ""}${hwUsd(v)}</span>`;
const hwDur = m => m == null ? "–" : m < 1 ? "under 1 min" : m < 60 ? Math.round(m) + " min" : m < 2880 ? (m / 60).toFixed(m < 600 ? 1 : 0) + " h" : Math.round(m / 1440) + " d";
const hwWhen = t => new Date(t).toLocaleString("en-US", { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
const hwRec = () => { try { return JSON.parse(localStorage.getItem("cc-hlw-v1")) || []; } catch (e) { return []; } };
function hwRecDraw() {
  const R = hwRec();
  $("hw-rec").innerHTML = R.length ? "Recent: " + R.map(a => `<span><a class="hw-a" hre\u0066="#wallet/${a}">${hwShort(a)}</a><button type="button" data-x="${a}" title="Remove" aria-label="Remove ${a}">×</button></span>`).join("") : "Addresses you look up are kept in this browser only.";
  $("hw-rec").querySelectorAll("button").forEach(b => b.onclick = () => { localStorage.setItem("cc-hlw-v1", JSON.stringify(hwRec().filter(x => x !== b.dataset.x))); hwRecDraw(); });
}
// completed perp trades from fills: a trade runs from a flat position back to flat (a flip closes one and opens the next)
function hwTrades(fills) {
  const F = fills.filter(f => f.coin && !f.coin.startsWith("@") && !f.coin.includes("/") && f.dir && !/^(Buy|Sell|Spot)/.test(f.dir)).sort((a, b) => a.time - b.time || a.tid - b.tid);
  const cur = {}, out = [], skip = {};
  for (const f of F) {
    const q = +f.sz, sz = q * (f.side === "B" ? 1 : -1), st = +f.startPosition, en = st + sz, px = +f.px, fee = +f.fee, eps = 1e-9 * Math.max(1, Math.abs(st), Math.abs(en));
    if (!(f.coin in skip)) skip[f.coin] = Math.abs(st) > eps;   // a position opened before the fills start: left out
    const cq = Math.abs(st) > eps && Math.sign(sz) !== Math.sign(st) ? Math.min(q, Math.abs(st)) : 0, oq = q - cq, fc = q ? fee * cq / q : 0;
    const flat = Math.abs(en) <= eps, mk = f.crossed ? 0 : 1;
    let t = cur[f.coin];
    if (cq && t) { t.out += cq * px; t.qo += cq; t.pnl += +f.closedPnl; t.fee += fc; t.n++; t.mk += mk; if (/Liquidat/.test(f.dir)) t.liq = true; }
    if (cq && (flat || oq > eps)) {
      if (t) { t.t1 = f.time; t.e = t.in / t.q; t.x = t.out / t.qo; t.net = t.pnl - t.fee; out.push(t); }
      delete cur[f.coin]; t = null; skip[f.coin] = false;
    }
    if (oq > eps && !skip[f.coin]) {
      if (!t) t = cur[f.coin] = { c: f.coin, s: Math.sign(en), t0: f.time, in: 0, q: 0, out: 0, qo: 0, pnl: 0, fee: 0, mk: 0, n: 0 };
      t.in += oq * px; t.q += oq; t.fee += fee - fc; if (!cq) { t.n++; t.mk += mk; }
    }
  }
  return { done: out.reverse(), open: Object.values(cur) };
}
function hwStats(T) {
  if (!T.length) return null;
  const W = T.filter(t => t.net > 0), L = T.filter(t => t.net <= 0), sum = a => a.reduce((s, t) => s + t.net, 0);
  const aw = W.length ? sum(W) / W.length : 0, al = L.length ? -sum(L) / L.length : 0, hold = T.map(t => (t.t1 - t.t0) / 6e4).sort((a, b) => a - b);
  return { n: T.length, win: W.length / T.length * 100, aw, al, be: aw + al ? al / (aw + al) * 100 : null, pf: al && L.length ? sum(W) / -sum(L) : null, net: sum(T),
    best: Math.max(...T.map(t => t.net)), worst: Math.min(...T.map(t => t.net)), hold: hold[hold.length >> 1], short: T.filter(t => t.s < 0).length / T.length * 100,
    fee: T.reduce((s, t) => s + t.fee, 0), maker: T.reduce((s, t) => s + t.mk, 0) / T.reduce((s, t) => s + t.n, 0) * 100, liq: T.filter(t => t.liq).length };
}
// Time-weighted return: each step's PnL change divided by the account value at the start of that step,
// compounded, so deposits and withdrawals don't count as gains or losses.
function hwRetS(w) {
  const A = new Map((w?.accountValueHistory || []).map(([t, v]) => [t, +v])), P = (w?.pnlHistory || []).map(([t, v]) => [t, +v]).filter(x => isFinite(x[1]));
  if (P.length < 2) return [];
  let g = 1; const out = [[P[0][0], 0]];
  for (let i = 1; i < P.length; i++) { const a = A.get(P[i - 1][0]), d = P[i][1] - P[i - 1][1]; if (a > 0 && isFinite(d)) { if (d <= -a) return []; g *= 1 + d / a; }   // lost more than the balance it started with = money arrived in between: no honest percent (0x8af7… showed −100% beside +$75M)
     out.push([P[i][0], (g - 1) * 100]); }
  return out;
}
const hwRet = w => { const S = hwRetS(w); return S.length ? S[S.length - 1][1] : null; };
function hwChart() {
  const el = $("hw-chart"), P = HW.d?.pf; if (!el || !P) return;
  for (const k of ["hw-m", "hw-r"]) $(k).style.display = HW.nt ? "none" : ""; if (HW.nt) { el.innerHTML = `<div class="empty">No trading history to draw.</div>`; $("hw-cn").textContent = ""; return; }
  const w = P[HW.r] || {}, src = HW.m === "pnl" ? w.pnlHistory : w.accountValueHistory, S = HW.m === "roi" ? hwRetS(w) : (src || []).map(([t, v]) => [t, +v]).filter(x => isFinite(x[1])), R = HW.m === "roi", Z = HW.m !== "av", fy = v => R ? (v > 0 ? "+" : "") + (Math.abs(v) >= 10 ? v.toFixed(0) : v.toFixed(1)) + "%" : hwUsd(v);
  if (S.length < 2) { el.innerHTML = `<div class="empty">${R && (w.pnlHistory || []).length > 1 ? "No reliable percent for this period: money moved in or out between Hyperliquid's readings. See PnL instead." : "No history for this period yet."}</div>`; $("hw-cn").textContent = ""; return; }
  const base = HW.m === "pnl" ? S[0][1] : 0, V = S.map(x => x[1] - base), last = V[V.length - 1], up = Z ? last >= 0 : last >= V[0];
  const draw = () => {
    const Wd = Math.max(300, el.clientWidth || 700), H = 240, PR = 70, PT = 8, PB = 22, w = Wd - PR, h = H - PT - PB, N = V.length;
    const lo0 = Math.min(...V, Z ? 0 : Infinity), hi0 = Math.max(...V, Z ? 0 : -Infinity), pad = (hi0 - lo0 || Math.abs(hi0) || 1) * .08, lo = lo0 - pad, hi = hi0 + pad;
    const t0 = S[0][0], t1 = S[N - 1][0], X = i => (S[i][0] - t0) / (t1 - t0 || 1) * w, Y = v => PT + (hi - v) / (hi - lo) * h;
    const path = V.map((v, i) => `${i ? "L" : "M"}${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(""), col = up ? "var(--up)" : "var(--down)";
    const step = (() => { const raw = (hi - lo) / Math.max(3, Math.round(h / 50)), m = 10 ** Math.floor(Math.log10(raw)); return [1, 2, 2.5, 5, 10].map(k => k * m).find(k => k >= raw); })();
    let yt = ""; for (let v = Math.ceil(lo / step) * step; v <= hi; v += step) yt += `<line x1="0" x2="${w}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" stroke="var(--line)"/><text x="${w + 8}" y="${(Y(v) + 4).toFixed(1)}">${fy(Math.abs(v) < step / 2 ? 0 : v)}</text>`;
    const tf = t => HW.r === "day" ? new Date(t).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" }) : new Date(t).toLocaleDateString("en-US", { month: "short", day: "numeric", ...(HW.r === "allTime" ? { year: "2-digit" } : {}) });
    let xt = ""; const nx = Math.max(2, Math.min(6, Math.floor(w / 120)));
    for (let k = 0; k < nx; k++) { const tt = t0 + k / (nx - 1) * (t1 - t0), x = k / (nx - 1) * w; xt += `<text x="${x.toFixed(1)}" y="${H - 5}" text-anchor="${k === 0 ? "start" : k === nx - 1 ? "end" : "middle"}">${tf(tt)}</text>`; }
    const z = Z ? `<line x1="0" x2="${w}" y1="${Y(0).toFixed(1)}" y2="${Y(0).toFixed(1)}" stroke="var(--muted)" stroke-dasharray="3 4"/>` : "";
    el.innerHTML = `<svg width="${Wd}" height="${H}" role="img" aria-label="Wallet ${{ pnl: "profit and loss", roi: "percent return", av: "account value" }[HW.m]}">${yt}${z}<path d="${path}" fill="none" stroke="${col}" stroke-width="2"/>${xt}
      <g id="hw-x" visibility="hidden"><line id="hw-xl" y1="${PT}" y2="${PT + h}" stroke="var(--muted)"/><circle id="hw-xd" r="4" fill="${col}" stroke="var(--panel)" stroke-width="2"/></g>
      <rect id="hw-hit" x="0" y="0" width="${w}" height="${H - PB}" fill="transparent"/></svg><div class="ic-tip" id="hw-tip" hidden></div>`;
    const hit = $("hw-hit"), tip = $("hw-tip"), g = $("hw-x");
    const move = ev => { const bx = hit.getBoundingClientRect(), tt = t0 + (ev.clientX - bx.left) / bx.width * (t1 - t0);
      let i = 0; while (i < N - 1 && S[i + 1][0] <= tt) i++; const x = X(i);
      g.setAttribute("visibility", "visible"); $("hw-xl").setAttribute("x1", x); $("hw-xl").setAttribute("x2", x); $("hw-xd").setAttribute("cx", x); $("hw-xd").setAttribute("cy", Y(V[i]));
      tip.hidden = false; tip.innerHTML = `<div class="sub">${hwWhen(S[i][0])}</div><div>${R ? `Return <b class="${V[i] >= 0 ? "up" : "down"}">${sgn(V[i])}</b>` : HW.m === "pnl" ? "PnL " + hwPnl(V[i]) : "Account value <b>" + hwUsd(V[i]) + "</b>"}</div>`;
      tip.style.left = Math.min(Math.max(0, x + 12), Wd - tip.offsetWidth - 4) + "px"; };
    hit.addEventListener("pointermove", move); hit.addEventListener("pointerdown", move); hit.addEventListener("pointerleave", () => { g.setAttribute("visibility", "hidden"); tip.hidden = true; });
  };
  draw(); el._ro?.disconnect(); if (typeof ResizeObserver === "function") { let lw = el.clientWidth; el._ro = new ResizeObserver(() => { if (el.isConnected && el.clientWidth !== lw) { lw = el.clientWidth; draw(); } }); el._ro.observe(el); }
  $("hw-cn").textContent = `${{ pnl: "Profit and loss", roi: "Percent return (time-weighted: each stretch's PnL over the account value at its start, compounded, so deposits and withdrawals don't count)", av: "Account value" }[HW.m]}, ${{ day: "last 24 hours", week: "last 7 days", month: "last 30 days", allTime: "since the account started" }[HW.r]}. From Hyperliquid's own account history; includes spot and perps.`;
}
function hwDraw() {
  const d = HW.d; if (!d) return;
  const cs = d.cs || {}, m = cs.marginSummary || {}, pf = d.pf || {}, pw = k => { const h = pf[k]?.pnlHistory; return h && h.length ? +h[h.length - 1][1] - +h[0][1] : null; };
  const av = pf.day?.accountValueHistory, total = av && av.length ? +av[av.length - 1][1] : +m.accountValue || 0;
  const P = (cs.assetPositions || []).map(x => x.position).filter(p => +p.szi), upnl = P.reduce((s, p) => s + +p.unrealizedPnl, 0), ntl = +m.totalNtlPos || 0, eq = +m.accountValue || 0;
  const spot = (d.sp?.balances || []).filter(b => +b.total && b.coin !== "USDC").length;
  $("hw-h").innerHTML = `Wallet <span class="hw-addr">${esc(HW.a)}</span>`;
  const st = (l, v, cls = "") => `<div><span>${l}</span><b class="${cls}">${v}</b></div>`, pc = v => v == null ? "" : v >= 0 ? "up" : "down";
  // never traded = a token vault or a plain holder: its "PnL" is only the token price moving (0xa822…, a bridge reserve, showed −$8.7B)
  const nt = !!pf.allTime && +pf.allTime.vlm === 0 && !P.length && !(d.fills || []).length, pp = pf.perpAllTime?.pnlHistory; HW.nt = nt;
  $("hw-nt").hidden = !nt; $("hw-nt").textContent = nt ? `Not a trader: this wallet has never traded on Hyperliquid. It only holds tokens, so Hyperliquid's profit figure for it is just those tokens' price moving, and we don't show it.${total > 1e8 ? " Balances this large are usually a reserve, such as the undistributed supply of a bridged token, so the account value is on paper only." : ""}` : "";
  $("hw-stats").innerHTML = st(nt ? "Tokens at market price" : "Account value", hwUsd(total)) + st("Perp equity", hwUsd(eq)) + (nt ? "" : ["day", "week", "month", "allTime"].map(k => { const v = pw(k), r = hwRet(pf[k]); return st(`PnL ${{ day: "24h", week: "7 days", month: "30 days", allTime: "all time" }[k]}`,
      hwPnl(v).replace(/<[^>]+>/g, "") + (r == null || v == null ? "" : ` <small class="${pc(r)}">${sgn(r)}</small>`), pc(v)); }).join("")) + (!nt && pp?.length ? st("Perp PnL all time", hwPnl(+pp[pp.length - 1][1]).replace(/<[^>]+>/g, ""), pc(+pp[pp.length - 1][1])) : "") + st("Volume 30 days", usd(+pf.month?.vlm || 0))
    + st("Open positions", P.length + (P.length ? ` · ${hwUsd(ntl)}` : "")) + st("Unrealized PnL", P.length ? hwPnl(upnl).replace(/<[^>]+>/g, "") : "–", P.length ? pc(upnl) : "")
    + st("Leverage (notional ÷ equity)", eq > 0 && ntl ? (ntl / eq).toFixed(2) + "x" : "–") + (spot ? st("Spot tokens held", spot) : "");
  // positions; "open for" = since the fill that opened it (hwTrades keeps the unfinished ones)
  const OP = Object.fromEntries(hwTrades(d.fills || []).open.map(t => [t.c, t.t0]));
  $("hw-pt").textContent = P.length ? `${P.length} · updated ${new Date(d.at).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", second: "2-digit" })}` : "";
  table($("hw-pos"), [
    { k: "coin", t: "Coin", f: p => `<a hre\u0066="#c/${encodeURIComponent(p.coin.replace(/^k(?=[A-Z])/, ""))}">${esc(p.coin)}</a>` },
    { k: "side", t: "Side", f: p => `<span class="${+p.szi > 0 ? "up" : "down"}">${+p.szi > 0 ? "Long" : "Short"}</span>` },
    { k: "val", t: "Size", r: 1, f: p => hwUsd(+p.positionValue) }, { k: "lev", t: "Leverage", r: 1, f: p => p.leverage ? `${p.leverage.value}x ${p.leverage.type === "isolated" ? "iso" : "cross"}` : "–" },
    { k: "entryPx", t: "Entry", r: 1, f: p => hwPx(+p.entryPx) }, { k: "mark", t: "Mark", r: 1, f: p => hwPx(+p.positionValue / Math.abs(+p.szi)) },
    { k: "liq", t: "Liquidation", r: 1, f: p => p.liquidationPx ? hwPx(+p.liquidationPx) : "–" },
    { k: "up", t: "Unrealized PnL", r: 1, f: p => hwPnl(+p.unrealizedPnl) }, { k: "roe", t: "PnL % of margin", r: 1, f: p => `<span class="${+p.returnOnEquity >= 0 ? "up" : "down"}">${sgn(+p.returnOnEquity * 100)}</span>` },
    { k: "fund", t: "Funding since open", r: 1, f: p => p.cumFunding ? hwPnl(-p.cumFunding.sinceOpen) : "–" },
    { k: "age", t: "Open for", r: 1, f: p => p.age == null ? '<span class="sub">before history</span>' : hwDur(p.age) },
  ], P.map(p => ({ ...p, age: OP[p.coin] ? (Date.now() - OP[p.coin]) / 6e4 : null, side: +p.szi, val: +p.positionValue, lev: p.leverage?.value, entryPx: +p.entryPx, mark: +p.positionValue / Math.abs(+p.szi), liq: +p.liquidationPx || null, up: +p.unrealizedPnl, roe: +p.returnOnEquity, fund: -(p.cumFunding?.sinceOpen || 0) })), "No open perp positions on Hyperliquid's main exchange.");
  // record from fills
  const { done } = hwTrades(d.fills || []), S = hwStats(done), F = d.fills || [];
  $("hw-rt").textContent = done.length ? `last ${done.length} completed trades` : "";
  $("hw-rec2").innerHTML = S ? st("Win rate", S.win.toFixed(0) + "%") + st("Average win", hwUsd(S.aw), "up") + st("Average loss", "−" + hwUsd(S.al), "down")
    + st("Break-even win rate", S.be == null ? "–" : S.be.toFixed(0) + "%") + st("Profit factor", S.pf == null ? "–" : S.pf.toFixed(2)) + st("Net after fees", hwPnl(S.net).replace(/<[^>]+>/g, ""), pc(S.net))
    + st("Best trade", hwUsd(S.best), "up") + st("Worst trade", hwUsd(S.worst), S.worst < 0 ? "down" : "") + st("Typical hold", hwDur(S.hold))
    + ["Longs", "Shorts"].map((n, i) => { const X = done.filter(t => i ? t.s < 0 : t.s > 0), w = X.filter(t => t.net > 0).length, net = X.reduce((a, t) => a + t.net, 0);
      return st(n, X.length ? `${X.length} · ${(w / X.length * 100).toFixed(0)}% won · <span class="${net >= 0 ? "up" : "down"}">${hwPnl(net).replace(/<[^>]+>/g, "")}</span>` : "none"); }).join("") + st("Maker fills", S.maker.toFixed(0) + "%") + st("Fees paid", hwUsd(S.fee)) + (S.liq ? st("Liquidations", S.liq, "down") : "")
    : `<p class="sub">No completed perp trades in the fills Hyperliquid returns for this address.</p>`;
  $("hw-rn").textContent = F.length ? `Built from the latest ${F.length.toLocaleString()} fills Hyperliquid returns (from ${hwWhen(Math.min(...F.map(f => f.time)))}). A trade runs from a flat position back to flat; positions opened before that are left out. Break-even win rate = the win rate at which these average wins and losses would net zero.` : "";
  const C = {}; for (const t of done) { const c = C[t.c] ||= { c: t.c, n: 0, w: 0, net: 0, vol: 0 }; c.n++; c.w += t.net > 0; c.net += t.net; c.vol += t.in; }
  table($("hw-coins"), [{ k: "c", t: "Coin", f: c => esc(c.c) }, { k: "n", t: "Trades", r: 1, f: c => c.n }, { k: "wr", t: "Win rate", r: 1, f: c => (c.wr).toFixed(0) + "%" }, { k: "net", t: "Net PnL", r: 1, f: c => hwPnl(c.net) }, { k: "pc", t: "% of size traded", r: 1, f: c => `<span class="${c.pc >= 0 ? "up" : "down"}">${sgn(c.pc)}</span>` }],
    Object.values(C).map(c => ({ ...c, wr: c.w / c.n * 100, pc: c.vol ? c.net / c.vol * 100 : 0 })).sort((a, b) => b.net - a.net), "No completed trades.");
  table($("hw-trades"), [
    { k: "t1", t: "Closed", f: t => `<span style="white-space:nowrap">${hwWhen(t.t1)}</span>` }, { k: "c", t: "Coin", f: t => esc(t.c) }, { k: "s", t: "Side", f: t => `<span class="${t.s > 0 ? "up" : "down"}">${t.s > 0 ? "Long" : "Short"}</span>${t.liq ? ' <span class="down">liquidated</span>' : ""}` },
    { k: "in", t: "Size", r: 1, f: t => hwUsd(t.in) }, { k: "e", t: "Avg entry", r: 1, f: t => hwPx(t.e) }, { k: "x", t: "Avg exit", r: 1, f: t => hwPx(t.x) },
    { k: "mv", t: "Price move", r: 1, f: t => sgn(t.mv) }, { k: "h", t: "Held", r: 1, f: t => hwDur(t.h) }, { k: "net", t: "PnL after fees", r: 1, f: t => hwPnl(t.net) },
    { k: "pc", t: "% of size", r: 1, f: t => `<span class="${t.pc >= 0 ? "up" : "down"}">${sgn(t.pc)}</span>` },
  ], done.slice(0, 300).map(t => ({ ...t, pc: t.in ? t.net / t.in * 100 : 0, mv: (t.x / t.e - 1) * 100, h: (t.t1 - t.t0) / 6e4 })), "No completed trades.");
  table($("hw-ord"), [{ k: "coin", t: "Coin", f: o => esc(o.coin) }, { k: "side", t: "Side", f: o => `<span class="${o.side === "B" ? "up" : "down"}">${o.side === "B" ? "Buy" : "Sell"}</span>` },
    { k: "orderType", t: "Type", f: o => esc(o.orderType || "Limit") + (o.reduceOnly ? " · reduce only" : "") }, { k: "px", t: "Price", r: 1, f: o => hwPx(+(o.isTrigger ? o.triggerPx : o.limitPx)) },
    { k: "val", t: "Size", r: 1, f: o => hwUsd(+o.sz * +(o.limitPx || o.triggerPx)) }, { k: "timestamp", t: "Placed", f: o => hwWhen(o.timestamp) }],
    (d.oo || []).map(o => ({ ...o, px: +(o.isTrigger ? o.triggerPx : o.limitPx), val: +o.sz * +(o.limitPx || o.triggerPx) })), "No open orders.");
  hwChart(); hwDays(); hwFlow(); hwHold(done);
}
function hwHold(done) {
  const H = done.map(t => ({ m: (t.t1 - t.t0) / 6e4, net: t.net, s: t.s })), st = (l, v, cls = "") => `<div><span>${l}</span><b class="${cls}">${v}</b></div>`;
  if (!H.length) { $("hw-hs").innerHTML = `<p class="sub">No completed trades to measure.</p>`; $("hw-hb").innerHTML = $("hw-hn").textContent = $("hw-ht").textContent = ""; return; }
  const med = a => { const x = a.slice().sort((p, q) => p - q); return x.length ? x[x.length >> 1] : null; }, avg = a => a.length ? a.reduce((s, v) => s + v, 0) / a.length : null, M = H.map(h => h.m);
  const W = H.filter(h => h.net > 0).map(h => h.m), L = H.filter(h => h.net <= 0).map(h => h.m), d = v => v == null ? "–" : hwDur(v);
  const side = k => H.filter(h => k > 0 ? h.s > 0 : h.s < 0).map(h => h.m);
  $("hw-ht").textContent = `${H.length} completed trades`;
  $("hw-hs").innerHTML = st("Average", d(avg(M))) + st("Median (typical)", d(med(M))) + st("Shortest", d(Math.min(...M))) + st("Longest", d(Math.max(...M)))
    + st("Winners, average", d(avg(W)), "up") + st("Winners, median", d(med(W)), "up") + st("Losers, average", d(avg(L)), L.length ? "down" : "") + st("Losers, median", d(med(L)), L.length ? "down" : "")
    + (side(1).length ? st("Longs, average", d(avg(side(1)))) : "") + (side(-1).length ? st("Shorts, average", d(avg(side(-1)))) : "");
  const B = [[0, 15, "Under 15 min"], [15, 60, "15 min to 1 h"], [60, 240, "1 to 4 h"], [240, 1440, "4 to 24 h"], [1440, 1e12, "Over 1 day"]].map(([lo, hi, n]) => {
    const X = H.filter(h => h.m >= lo && h.m < hi), net = X.reduce((s, h) => s + h.net, 0); return { n, k: lo, c: X.length, wr: X.length ? X.filter(h => h.net > 0).length / X.length * 100 : null, net, per: X.length ? net / X.length : null, sh: X.length / H.length * 100 };
  }).filter(b => b.c);
  table($("hw-hb"), [{ k: "k", t: "Held", f: b => b.n }, { k: "c", t: "Trades", r: 1, f: b => b.c }, { k: "sh", t: "Share", r: 1, f: b => b.sh.toFixed(0) + "%" }, { k: "wr", t: "Win rate", r: 1, f: b => b.wr.toFixed(0) + "%" },
    { k: "net", t: "Net PnL", r: 1, f: b => hwPnl(b.net) }, { k: "per", t: "Per trade", r: 1, f: b => hwPnl(b.per) }], B, "");
  $("hw-hn").textContent = "From the first fill that opens a position to the fill that brings it back to zero. Adding to or trimming a position along the way doesn't restart the clock.";
}
// funding payments and money in/out: oldest-first lists capped per request (500 / 2,000), so read forward a few pages
async function hwPages(type, a, start, cap, max) {
  let out = [], t = start;
  for (let i = 0; i < max; i++) { const r = await hlInfo({ type, user: a, startTime: t }); out = out.concat(r || []); if (!r || r.length < cap) return { rows: out, full: true }; t = r[r.length - 1].time + 1; }
  return { rows: out, full: false };
}
async function hwExtra(a, tok) {
  const now = Date.now();
  try {
    const [fu, le] = await Promise.all([hwPages("userFunding", a, now - 30 * 864e5, 500, 6), hwPages("userNonFundingLedgerUpdates", a, now - 90 * 864e5, 2000, 2)]);
    if (tok !== HW.tok) return; HW.x = { fu, le, at: now }; hwFlow();
  } catch (e) {}
}
const hwDay = t => new Date(t).toLocaleDateString("en-CA", { timeZone: "America/New_York" });
function hwDays() {
  const F = (HW.d?.fills || []).filter(f => f.coin && !f.coin.startsWith("@") && !f.coin.includes("/")), el = $("hw-days");
  const by = {}; for (const f of F) { const d = hwDay(f.time); by[d] = (by[d] || 0) + +f.closedPnl - +f.fee; }
  const days = Object.keys(by).sort().slice(-30), V = days.map(d => by[d]);
  if (!days.length) { el.innerHTML = `<div class="empty">No perp fills to count.</div>`; $("hw-ds").innerHTML = $("hw-dn").textContent = $("hw-dt").textContent = ""; return; }
  const st = (l, v, cls = "") => `<div><span>${l}</span><b class="${cls}">${v}</b></div>`, g = V.filter(v => v > 0).length, r = V.filter(v => v < 0).length;
  let run = 0; for (let i = V.length - 1; i >= 0 && Math.sign(V[i]) === Math.sign(V[V.length - 1]); i--) run++;
  const bi = V.indexOf(Math.max(...V)), wi = V.indexOf(Math.min(...V)), tot = V.reduce((a, v) => a + v, 0), fd = d => new Date(d + "T12:00").toLocaleDateString("en-US", { month: "short", day: "numeric" });
  $("hw-dt").textContent = `${days.length} trading days`;
  $("hw-ds").innerHTML = st("Green days", g, "up") + st("Red days", r, r ? "down" : "") + st("Best day", `${hwUsd(V[bi])} <small>${fd(days[bi])}</small>`, V[bi] > 0 ? "up" : "")
    + st("Worst day", `${hwUsd(V[wi])} <small>${fd(days[wi])}</small>`, V[wi] < 0 ? "down" : "") + st("Average day", hwUsd(tot / days.length), tot >= 0 ? "up" : "down")
    + st("Current streak", `${run} ${V[V.length - 1] >= 0 ? "green" : "red"} day${run === 1 ? "" : "s"}`);
  const draw = () => {
    const Wd = Math.max(300, el.clientWidth || 700), H = 150, PB = 18, PR = 60, w = Wd - PR, h = H - PB - 6, hi = Math.max(0, ...V), lo = Math.min(0, ...V), Y = v => 6 + (hi - v) / ((hi - lo) || 1) * h;
    const bw = w / days.length, bars = V.map((v, i) => `<rect x="${(i * bw + bw * .15).toFixed(1)}" width="${(bw * .7).toFixed(1)}" y="${Math.min(Y(v), Y(0)).toFixed(1)}" height="${Math.max(1, Math.abs(Y(v) - Y(0))).toFixed(1)}" fill="${v >= 0 ? "var(--up)" : "var(--down)"}"><title>${fd(days[i])}: ${v >= 0 ? "+" : ""}${hwUsd(v)}</title></rect>`).join("");
    const lab = [0, Math.floor(days.length / 2), days.length - 1].filter((x, i, a) => a.indexOf(x) === i).map((i, k, a) => `<text x="${(i * bw + bw / 2).toFixed(1)}" y="${H - 4}" text-anchor="${a.length > 1 && k === a.length - 1 ? "end" : k ? "middle" : "start"}">${fd(days[i])}</text>`).join("");
    el.innerHTML = `<svg width="${Wd}" height="${H}" role="img" aria-label="Daily profit and loss">${bars}<line x1="0" x2="${w}" y1="${Y(0)}" y2="${Y(0)}" stroke="var(--muted)"/>
      <text x="${w + 8}" y="${Y(hi) + 8}">${hwUsd(hi)}</text>${lo < 0 ? `<text x="${w + 8}" y="${Y(lo)}">${hwUsd(lo)}</text>` : ""}${lab}</svg>`;
  };
  draw(); el._ro?.disconnect(); if (typeof ResizeObserver === "function") { let lw = el.clientWidth; el._ro = new ResizeObserver(() => { if (el.isConnected && el.clientWidth !== lw) { lw = el.clientWidth; draw(); } }); el._ro.observe(el); }
  $("hw-dn").textContent = `Realized profit or loss after fees from closing fills, per New York calendar day, last ${days.length} days with perp trading in the latest ${F.length.toLocaleString()} fills. Open positions and funding are not included.`;
}
function hwFlow() {
  const X = HW.x, a = HW.a, st = (l, v, cls = "") => `<div><span>${l}</span><b class="${cls}">${v}</b></div>`;
  // spot balances come with the main load
  const B = (HW.d?.sp?.balances || []).filter(b => +b.total);
  $("hw-spc").hidden = !B.length;
  if (B.length) table($("hw-sp"), [{ k: "coin", t: "Token", f: b => esc(b.coin) }, { k: "tot", t: "Amount", r: 1, f: b => hwPx(b.tot) }, { k: "hold", t: "On hold (orders, margin)", r: 1, f: b => b.hold ? hwPx(b.hold) : "–" },
    { k: "cost", t: "Cost (entry value)", r: 1, f: b => b.coin === "USDC" ? hwUsd(b.tot) : b.cost ? hwUsd(b.cost) : "–" }],
    B.map(b => ({ ...b, tot: +b.total, hold: +b.hold, cost: +b.entryNtl })).sort((x, y) => (y.coin === "USDC" ? y.tot : y.cost) - (x.coin === "USDC" ? x.tot : x.cost)), "");
  if (!X) { $("hw-flow").innerHTML = `<div class="skel" style="height:60px;grid-column:1/-1"></div>`; return; }
  let dep = 0, wd = 0, tin = 0, tout = 0;
  for (const r of X.le.rows) { const d = r.delta || {}, v = +(d.usdcValue ?? d.usdc ?? 0) || 0;
    if (d.type === "deposit") dep += v; else if (d.type === "withdraw") wd += v + (+d.fee || 0);
    else if (["send", "spotTransfer", "internalTransfer", "subAccountTransfer"].includes(d.type)) { if ((d.destination || "").toLowerCase() === a && (d.user || "").toLowerCase() !== a) tin += v; else if ((d.user || "").toLowerCase() === a && (d.destination || "").toLowerCase() !== a) tout += v; } }
  const C = {}; let fin = 0, fout = 0;
  for (const r of X.fu.rows) { const d = r.delta || {}, v = +d.usdc || 0; (C[d.coin] ||= { c: d.coin, v: 0, n: 0 }).v += v; C[d.coin].n++; if (v >= 0) fin += v; else fout -= v; }
  const fees = (HW.d?.fills || []).reduce((s, f) => s + (+f.fee || 0), 0), net = dep + tin - wd - tout, fcov = X.fu.rows.length ? X.fu.rows[0].time : null;
  $("hw-ft").textContent = X.le.full ? "last 90 days" : `90 days from ${hwWhen(X.le.rows[0].time)} (first 4,000 entries)`;
  $("hw-flow").innerHTML = st("Deposited", hwUsd(dep)) + st("Withdrawn", hwUsd(wd)) + st("Received from other wallets", hwUsd(tin)) + st("Sent to other wallets", hwUsd(tout))
    + st("Net money added", (net >= 0 ? "+" : "−") + hwUsd(Math.abs(net)), net >= 0 ? "up" : "down")
    + st("Funding, 30 days", hwPnl(fin - fout).replace(/<[^>]+>/g, ""), fin - fout >= 0 ? "up" : "down") + st("Funding received", hwUsd(fin)) + st("Funding paid", hwUsd(fout))
    + st("Trading fees (latest fills)", hwUsd(fees));
  $("hw-fn").textContent = `Deposits and withdrawals are to and from Hyperliquid's bridge; transfers are sends between Hyperliquid accounts, valued in dollars when they were made. Moves between this account's own spot and perp balances, and vault deposits, are left out.${X.fu.full ? "" : ` Funding covers the first ${X.fu.rows.length.toLocaleString()} payments from ${hwWhen(fcov)} only.`}`;
  $("hw-fct").textContent = X.fu.full ? "last 30 days" : "partial";
  table($("hw-fc"), [{ k: "c", t: "Coin", f: c => esc(c.c) }, { k: "v", t: "Net funding", r: 1, f: c => hwPnl(c.v) }, { k: "n", t: "Hourly payments", r: 1, f: c => c.n.toLocaleString() }],
    Object.values(C).sort((x, y) => Math.abs(y.v) - Math.abs(x.v)), "No funding payments in the last 30 days.");
}
async function hwLoad(quiet) {
  const a = HW.a, tok = ++HW.tok; if (!a) return;
  if (!quiet) { $("hw-w").hidden = false; $("hw-stats").innerHTML = `<div class="skel" style="height:60px;grid-column:1/-1"></div>`; $("hw-chart").innerHTML = ""; }
  try {
    const [cs, sp, pf, fills, oo] = await Promise.all([hlInfo({ type: "clearinghouseState", user: a }), hlInfo({ type: "spotClearinghouseState", user: a }).catch(() => null),
      hlInfo({ type: "portfolio", user: a }).catch(() => []), hlInfo({ type: "userFills", user: a, aggregateByTime: true }).catch(() => []), hlInfo({ type: "frontendOpenOrders", user: a }).catch(() => [])]);
    if (tok !== HW.tok) return;
    HW.d = { cs, sp, pf: Object.fromEntries(pf || []), fills: fills || [], oo: oo || [], at: Date.now() };
    if (!quiet) { const R = [a, ...hwRec().filter(x => x !== a)].slice(0, 8); localStorage.setItem("cc-hlw-v1", JSON.stringify(R)); hwRecDraw(); }
    hwDraw();
    if (!quiet || Date.now() - (HW.x?.at || 0) > 6e5) hwExtra(a, tok);
  } catch (e) { if (tok === HW.tok && !quiet) $("hw-stats").innerHTML = `<p class="sub" style="grid-column:1/-1">Hyperliquid didn't answer (${esc(String(e))}). Try again in a minute.</p>`; }
}
function hwLb() {
  const L = D.hlb || {}, R = (L.w || {})[HW.lw] || [];
  $("hw-lbt").textContent = L.at ? `updated ${ago(L.at)}` : "";
  table($("hw-lbx"), [{ k: "i", t: "#", r: 1, f: r => r.i }, { k: "a", t: "Wallet", f: r => `<a class="hw-a" hre\u0066="#wallet/${r.a}">${esc(r.nm || hwShort(r.a))}</a>` },
    { k: "pnl", t: "PnL", r: 1, f: r => hwPnl(r.pnl) }, { k: "roi", t: "Return", r: 1, f: r => r.roi > 9999 ? "–" : sgn(r.roi) },
    { k: "av", t: "Account value", r: 1, f: r => hwUsd(r.av) }, { k: "v", t: "Volume", r: 1, f: r => usd(r.v) }],
    R.map((r, i) => ({ i: i + 1, a: r[0], nm: r[1], av: r[2], pnl: r[3], roi: r[4], v: r[5] })), "The leaderboard loads with the next data update.");
  $("hw-lbn").textContent = L.n ? `Hyperliquid's public leaderboard lists ${L.n.toLocaleString()} accounts above its size floor; ${L.up}% of them are up since they started. Only accounts that traded at least three times their PnL are ranked: the others are token vaults and holders whose number just follows a token's price. PnL includes spot holdings. Past results say nothing about future ones.` : "";
}
function hwShow(arg) {
  if (!$("hw-r").children.length) {
    tabs($("hw-r"), [["day", "24H"], ["week", "7D"], ["month", "30D"], ["allTime", "All"]].map(([k, label]) => ({ k, label })), d => { HW.r = d.k; hwChart(); });
    $("hw-r").querySelectorAll("button").forEach(b => b.classList.toggle("on", +b.dataset.i === 2)); HW.r = "month";
    tabs($("hw-m"), [{ k: "pnl", label: "PnL" }, { k: "roi", label: "Return %" }, { k: "av", label: "Account value" }], d => { HW.m = d.k; hwChart(); });
    tabs($("hw-lw"), [["month", "30 days"], ["week", "7 days"], ["day", "24 hours"], ["allTime", "All time"]].map(([k, label]) => ({ k, label })), d => { HW.lw = d.k; hwLb(); });
    $("hw-f").onsubmit = e => { e.preventDefault(); const v = $("hw-in").value.trim(); if (hwOk(v)) location.hash = "wallet/" + v.toLowerCase(); else $("hw-in").setCustomValidity("Enter a 0x address with 40 hex characters"), $("hw-in").reportValidity(); };
    $("hw-in").oninput = () => $("hw-in").setCustomValidity("");
  }
  const a = (arg || "").toLowerCase(), [sec, sub] = a.split("/"), k = HW_SEC[sec];
  if (k && k !== "top") { HW.wk = k; if (k === "lt") HW.lt = HW_LT[sub] ? sub : "new"; }
  if (!hwOk(a)) HW.from = k ? a : "";
  $("hw-go").querySelectorAll("a").forEach(x => x.classList.toggle("on", x.getAttribute("href") === "#wallet/" + (k ? sec : hwOk(a) ? "" : Object.keys(HW_SEC).find(n => HW_SEC[n] === (HW.wk || "ev")))));
  $("hw-back").hidden = !HW.from; if (HW.from) { $("hw-back").href = "#wallet/" + HW.from; $("hw-back").textContent = "← Back to " + HW_NAME[HW_SEC[HW.from.split("/")[0]]]; }
  hwRecDraw(); hwLb(); const drawn = hwWh();
  if (k && !HW.stay) drawn.then(() => { if (HW.a == null) $(k === "top" ? "hw-lb" : "hw-wh").scrollIntoView({ block: "start" }); });
  if (hwOk(a) && HW.a !== a) window.scrollTo({ top: 0 });
  HW.stay = 0;
  clearInterval(HW.timer);
  if (!hwOk(a)) { HW.a = null; HW.d = null; $("hw-w").hidden = true; setTitle("Hyperliquid Wallet Tracker · Capital Circuit"); return; }
  $("hw-in").value = a; setTitle(`Wallet ${hwShort(a)} · Hyperliquid Wallet Tracker`);
  if (HW.a !== a) { HW.a = a; HW.d = null; hwLoad(); } else hwDraw();
  HW.timer = setInterval(() => { if (!document.hidden && lastView === "wallet" && HW.a) hwLoad(true); }, 30e3);
}

// ---------- Whale positions (docs/smart/whales.json, bot/whales.py): the 500 largest active Hyperliquid accounts, each re-read about every 15 min ----------
const whGet = () => getJSON(`/smart/whales.json?t=${Math.floor(Date.now() / 3e5)}`);
const WH_ACT = { open: "Opened", add: "Added to", cut: "Cut", close: "Closed", flip: "Flipped to" };
const whAct = e => `<span class="${e[5] > 0 ? "up" : "down"}">${WH_ACT[e[4]] || e[4]} ${e[5] > 0 ? "long" : "short"}</span>`;
const whWho = (a, nm) => `<a class="hw-a" hre\u0066="#wallet/${a}">${esc(nm || hwShort(a))}</a>`;
const whNote = J => `Among the ${J.nw} largest active accounts on Hyperliquid's main exchange (account value ${usd(J.min)}+ and $1M+ traded in 30 days, from its public leaderboard), each re-read about every 15 minutes. Smaller accounts are not counted, so this is not the whole market. A move is a change of $500K+ in one account between two readings; the time is when we saw it. Wallets are public on-chain addresses; what large accounts hold says nothing reliable about where the price goes next.`;
const whKey = (J, t) => J.c[t] ? t : J.c["k" + t] ? "k" + t : null;
function whSplit(x) {
  const T = x.L + x.S || 1, lp = x.L / T * 100;
  const n = (k, pre) => x[k] == null ? "" : pre ? `${x[k]} account${x[k] === 1 ? "" : "s"} · ` : ` · ${x[k]} account${x[k] === 1 ? "" : "s"}`;
  return `<div class="wh-ls"><span><b class="up">Long ${lp.toFixed(0)}%</b> · ${hwUsd(x.L)}${n("nl")}</span><span>${n("ns", 1)}${hwUsd(x.S)} · <b class="down">Short ${(100 - lp).toFixed(0)}%</b></span></div>
    <div class="wh-bar" role="img" aria-label="Long ${lp.toFixed(0)} percent, short ${(100 - lp).toFixed(0)} percent"><i style="width:${lp}%;background:var(--up)"></i><i style="width:${100 - lp}%;background:var(--down)"></i></div>`;
}
async function pgWhale(t) {
  const c = $("pg-whale-card"); c.hidden = true; if (!t) return;
  const J = await whGet(); if (!J?.c || PG_KIND !== "c" || CH.label !== t) return;
  const k = whKey(J, t); if (!k) return;
  const x = J.c[k], ev = (J.ev || []).filter(e => e[3] === k).slice(0, 15), unit = k !== t ? " (per 1,000)" : "";
  c.hidden = false; $("pg-whale-d").textContent = `updated ${ago(J.at)}`;
  $("pg-whale").innerHTML = whSplit(x) + `<h3 style="margin:14px 0 6px">Biggest positions</h3><div class="scroll"><table id="pw-top"></table></div>
    <h3 style="margin:14px 0 6px">Recent whale moves <span class="sub">last 7 days</span></h3><div class="scroll"><table id="pw-ev"></table></div><p class="note">${esc(whNote(J))}</p>`;
  table($("pw-top"), [{ k: "a", t: "Account", f: r => whWho(r.a, r.nm) }, { k: "s", t: "Side", f: r => `<span class="${r.s > 0 ? "up" : "down"}">${r.s > 0 ? "Long" : "Short"}</span>` },
    { k: "v", t: "Size", r: 1, f: r => hwUsd(r.v) }, { k: "e", t: "Entry" + unit, r: 1, f: r => hwPx(r.e) }, { k: "u", t: "Unrealized PnL", r: 1, f: r => hwPnl(r.u) },
    { k: "lev", t: "Leverage", r: 1, f: r => r.lev ? r.lev + "x" : "–" }, { k: "liq", t: "Liquidation" + unit, r: 1, f: r => r.liq ? hwPx(r.liq) : "–" }],
    x.top.map(([a, nm, s, v, e, u, lev, liq]) => ({ a, nm, s, v, e, u, lev, liq })), "No large account holds this perp right now.");
  table($("pw-ev"), [{ k: "t", t: "Seen", f: r => `<span style="white-space:nowrap">${hwWhen(r.t * 1000)}</span>` }, { k: "a", t: "Account", f: r => whWho(r.a, r.nm) }, { k: "k", t: "Move", f: r => whAct(r.e) },
    { k: "d", t: "Change", r: 1, f: r => hwUsd(r.d) }, { k: "n", t: "Position after", r: 1, f: r => r.n ? hwUsd(r.n) : "–" }, { k: "px", t: "Price" + unit, r: 1, f: r => hwPx(r.px) }],
    ev.map(e => ({ e, t: e[0], a: e[1], nm: e[2], d: e[6], n: e[7], px: e[8] })), "No $500K+ moves by large accounts in this perp in the last 7 days.");
}
// every section of the tracker has its own address (#wallet/long-term/moves), so it can be shared, reloaded and reached with Back
const HW_SEC = { sharp: "sh", whales: "ev", coins: "ls", winners: "win", "long-term": "lt", top: "top" }, HW_LT = { new: "New positions", traders: "Traders", moves: "Recent moves", coins: "By coin", shorts: "Past shorts" };
const HW_NAME = { sh: "sharp whales", ev: "whale moves", ls: "long vs short", win: "winners", lt: "long-term traders", top: "top traders" };
const hwGo = (k, sub) => { const h = "wallet/" + Object.keys(HW_SEC).find(x => HW_SEC[x] === k) + (sub ? "/" + sub : ""); if (location.hash.slice(1) === h) hwShow(h.slice(7)); else location.hash = h; };
async function hwWh() {
  const J = await whGet(), box = $("hw-wh"); if (!J?.c) return;
  box.hidden = false; $("hw-wht").textContent = `updated ${ago(J.at)}`; $("hw-whn").textContent = whNote(J);
  { const E = Object.entries(J.c), L = E.reduce((s, [, x]) => s + x.L, 0), S = E.reduce((s, [, x]) => s + x.S, 0), net = E.map(([c, x]) => [c, x.L - x.S]).sort((a, b) => b[1] - a[1]);
    const cl = c => `<a hre\u0066="#c/${encodeURIComponent(c.replace(/^k(?=[A-Z])/, ""))}">${esc(c)}</a>`, day = (J.ev || []).filter(e => e[0] > J.at - 86400);
    const ad = s => day.filter(e => e[5] === s && ["open", "add", "flip"].includes(e[4])).reduce((t, e) => t + e[6], 0);
    $("hw-whs").innerHTML = `<div class="sub" style="margin-bottom:2px">All coins together</div>` + whSplit({ L, S })
      + `<div class="hw-stats" style="margin-top:12px"><div><span>Most net long</span><b style="font-size:13px">${net.slice(0, 4).filter(x => x[1] > 0).map(([c, v]) => `${cl(c)} <small class="up">${hwUsd(v)}</small>`).join(", ") || "–"}</b></div>
        <div><span>Most net short</span><b style="font-size:13px">${net.slice(-4).reverse().filter(x => x[1] < 0).map(([c, v]) => `${cl(c)} <small class="down">${hwUsd(-v)}</small>`).join(", ") || "–"}</b></div>
        <div><span>Moves, last 24 h</span><b>${day.length}</b></div><div><span>Added to longs, 24 h</span><b class="up">${hwUsd(ad(1))}</b></div><div><span>Added to shorts, 24 h</span><b class="down">${hwUsd(ad(-1))}</b></div></div>`; }
  const coin = c => `<a hre\u0066="#c/${encodeURIComponent(c.replace(/^k(?=[A-Z])/, ""))}">${esc(c)}</a>`;
  const own = ["win", "lt", "sh"].includes(HW.wk); $("hw-whh").textContent = HW.wk === "sh" ? "Latest sharp whale trades" : HW.wk === "win" ? "Wallets up $1M+" : HW.wk === "lt" ? "Long-term traders" : "Whale positions"; $("hw-whw").hidden = !own; $("hw-whs").hidden = own; if (HW.wk === "sh") return hwSharp(J, coin); if (own) return HW.wk === "win" ? hwWin(coin) : hwLong(coin);
  if ((HW.wk || "ev") === "ev") table($("hw-whx"), [{ k: "t", t: "Seen", f: r => `<span style="white-space:nowrap">${hwWhen(r.t * 1000)}</span>` }, { k: "c", t: "Coin", f: r => coin(r.c) }, { k: "a", t: "Account", f: r => whWho(r.a, r.nm) },
    { k: "k", t: "Move", f: r => whAct(r.e) }, { k: "d", t: "Change", r: 1, f: r => hwUsd(r.d) }, { k: "n", t: "Position after", r: 1, f: r => r.n ? hwUsd(r.n) : "–" }, { k: "px", t: "Price", r: 1, f: r => hwPx(r.px) }],
    (J.ev || []).slice(0, 150).map(e => ({ e, t: e[0], c: e[3], a: e[1], nm: e[2], d: e[6], n: e[7], px: e[8] })), "No $500K+ moves seen yet. Moves appear once each account has been read twice (about 15 minutes after the first update).");
  else table($("hw-whx"), [{ k: "c", t: "Coin", f: r => coin(r.c) }, { k: "T", t: "Held by large accounts", r: 1, f: r => hwUsd(r.T) }, { k: "lp", t: "Long", r: 1, f: r => `<span class="up">${r.lp.toFixed(0)}%</span>` },
    { k: "L", t: "Longs", r: 1, f: r => hwUsd(r.L) }, { k: "S", t: "Shorts", r: 1, f: r => hwUsd(r.S) }, { k: "nl", t: "Accounts long", r: 1, f: r => r.nl }, { k: "ns", t: "Accounts short", r: 1, f: r => r.ns },
    { k: "top", t: "Biggest", f: r => `<span class="${r.b[2] > 0 ? "up" : "down"}">${r.b[2] > 0 ? "Long" : "Short"}</span> ${hwUsd(r.b[3])}` }],
    Object.entries(J.c).map(([c, x]) => ({ c, ...x, T: x.L + x.S, lp: x.L / ((x.L + x.S) || 1) * 100, b: x.top[0] })).sort((a, b) => b.T - a.T), "No positions read yet.");
}
// Sharp whales (whales.json "sh", bot/whales.py `sharp`): $500K+ moves of the last 24 h by large accounts that are up $1M+ and up this month, netted per wallet and coin
function hwSharp(J, coin) {
  const R = (J.sh || []).map(([t, a, nm, c, net, pos, px, all, mo]) => ({ t, a, nm, c, net, pos, px, all, mo })), C = {};
  for (const r of R) { const x = C[r.c] ||= { c: r.c, b: 0, s: 0, net: 0 }; x[r.net > 0 ? "b" : "s"]++; x.net += r.net; }
  const G = Object.values(C).sort((x, y) => Math.abs(y.net) - Math.abs(x.net)).slice(0, 6);
  $("hw-whw").innerHTML = `<p class="sub" style="margin:0 0 10px">Trades of $500K+ in the last 24 hours by ${J.ns || "the"} large accounts that are up $1M+ all time and up over the last 30 days. In our tests, following profitable wallets did about as well as any other day, so read this as news, not a signal.</p>`
    + (G.length ? `<div class="hw-stats" style="margin:0 0 14px">${G.map(x => `<div><span>${coin(x.c)} · ${x.b} bought, ${x.s} sold</span><b class="${x.net > 0 ? "up" : "down"}">${x.net > 0 ? "Bought" : "Sold"} ${hwUsd(Math.abs(x.net))}</b></div>`).join("")}</div>` : "");
  const Q = J.st, HZ = [["1", "24 hours"], ["3", "3 days"], ["7", "7 days"], ["30", "30 days"]], day = t => new Date(t * 1000).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });
  if (Q?.r?.b && Q.r.s) {
    const cell = (x, k) => `<td class="r">${x ? sgn(x[k]) : "–"}</td>`, row = (t, f) => `<tr><td>${t}</td>${HZ.map(([h]) => f(h)).join("")}</tr>`;
    $("hw-whw").innerHTML += `<h3 style="margin:0 0 6px">What the price did after trades like these <span class="sub">average change</span></h3><div class="scroll"><table><thead><tr><th></th>${HZ.map(([, t]) => `<th class="r">${t} later</th>`).join("")}</tr></thead><tbody>${
      row("After they bought", h => cell(Q.r.b[h], "avg"))}${row('<span class="sub">Same coins, any day</span>', h => cell(Q.r.b[h], "any"))}${row("After they sold", h => cell(Q.r.s[h], "avg"))}${row('<span class="sub">Same coins, any day</span>', h => cell(Q.r.s[h], "any"))}</tbody></table></div>
      <p class="sub" style="margin:8px 0 14px">Past averages, not a forecast: ${Q.n.toLocaleString()} trades of $500K+ by ${Q.w} profitable wallets, ${day(Q.from)} to ${day(Q.to)}, before costs. Compare each row with "any day": crypto fell in this period, so prices dropped after buying and selling alike. Only the first day after selling stood out a little, and prices also dipped after buying. The 30-day figures rest on only about four separate months.</p><h3 style="margin:0 0 6px">Latest trades</h3>`;
  }
  table($("hw-whx"), [{ k: "t", t: "Last trade seen", f: r => `<span style="white-space:nowrap">${hwWhen(r.t * 1000)}</span>` }, { k: "a", t: "Trader", f: r => whWho(r.a, r.nm) }, { k: "c", t: "Coin", f: r => coin(r.c) },
    { k: "net", t: "Net, 24h", r: 1, f: r => `<span class="${r.net > 0 ? "up" : "down"}" style="white-space:nowrap">${r.net > 0 ? "Bought" : "Sold"} ${hwUsd(Math.abs(r.net))}</span>` },
    { k: "pos", t: "Position now", r: 1, f: r => r.pos ? `<span class="${r.pos > 0 ? "up" : "down"}" style="white-space:nowrap">${r.pos > 0 ? "Long" : "Short"} ${hwUsd(Math.abs(r.pos))}</span>` : "Out" },
    { k: "px", t: "Price then", r: 1, f: r => hwPx(r.px) }, { k: "all", t: "Profit, all time", r: 1, f: r => hwPnl(r.all) }, { k: "mo", t: "Profit, 30 days", r: 1, f: r => hwPnl(r.mo) }], R, "No $500K+ trades by these accounts in the last 24 hours.");
  $("hw-whn").textContent = `"Sold" can mean opening or adding to a short, or cutting a long; "bought" is the reverse. Position now shows which. Accounts are re-read about every 15 minutes, so quick in-and-out trades are missed. Profit includes spot holdings. Information, not advice.`;
}
// Wallets up $1M+ on perps (docs/smart/winners.json, bot/winners.py): what they added or cut in 24 h + the record of what the price did next
const WN_F = { "-1": '<span class="down">Mostly selling</span>', 1: '<span class="up">Mostly buying</span>', 0: "Split" };
async function hwWin(coin) {
  const J = await getJSON(`/smart/winners.json?t=${Math.floor(Date.now() / 3e5)}`); if (HW.wk !== "win") return;
  if (!J?.rows) { $("hw-whw").innerHTML = ""; $("hw-whn").textContent = ""; $("hw-wht").textContent = ""; return table($("hw-whx"), [{ k: "c", t: "Coin" }], [], "The first reading of these wallets arrives with the next data update."); }
  $("hw-wht").textContent = `updated ${ago(J.at)}`;
  const r = J.rec || {}, line = (x, t) => x?.n ? `<tr><td>${t}</td><td class="r">${x.n}</td><td class="r">${x.down}%</td><td class="r">${sgn(x.avg)}</td></tr>` : `<tr><td>${t}</td><td class="r">0</td><td class="r">–</td><td class="r">–</td></tr>`;
  const log = (J.log || []).slice(0, 12);
  $("hw-whw").innerHTML = `<p class="sub" style="margin:0 0 10px">${J.since ? `Position changes of $25K+ since ${hwWhen(J.since * 1000)} in ${J.n} wallets that are up $1M+ trading perps.` : `Positions of ${J.n} wallets that are up $1M+ trading perps. Changes need two readings a day apart: the first comparison is due about ${hwWhen((J.first + 86400) * 1000)}.`}</p>
    <h3 style="margin:0 0 6px">What the price did 24 hours later <span class="sub">live record</span></h3><div class="scroll"><table><thead><tr><th>Once a day, per coin</th><th class="r">Cases</th><th class="r">Price fell</th><th class="r">Average change</th></tr></thead><tbody>${line(r.s, "Mostly selling")}${line(r.b, "Mostly buying")}${line(r.all, "All coins with 3+ wallets moving")}</tbody></table></div>
    <p class="sub" style="margin:8px 0 0">Our test before this record began (Aug 30 to Dec 25, 2026, 495 wallets, 7 coins): the price fell 55% of the time after mostly selling, against 51% normally, and most of the difference came from ZEC. A gap that small could be luck.</p>
    ${log.length ? `<details style="margin:8px 0 0"><summary class="sub">Latest logged cases</summary><div class="scroll"><table><tbody>${log.map(e => `<tr><td>${hwWhen(e[0] * 1000)}</td><td>${coin(e[1])}</td><td>${WN_F[e[2]]}</td><td class="r">${hwPx(e[6])}</td><td class="r">${e[7] == null ? "not scored" : sgn(e[7])}</td></tr>`).join("")}</tbody></table></div></details>` : ""}<h3 style="margin:14px 0 6px">By coin</h3>`;
  table($("hw-whx"), [{ k: "c", t: "Coin", f: r => coin(r.c) }, { k: "fl", t: "Last 24h", f: r => WN_F[r.fl] ? `<span style="white-space:nowrap">${WN_F[r.fl]}</span>` : "–" }, { k: "s", t: "Sold", r: 1, f: r => J.since ? r.s : "–" }, { k: "b", t: "Bought", r: 1, f: r => J.since ? r.b : "–" },
    { k: "net", t: "Net change", r: 1, f: r => r.s + r.b ? hwPnl(r.net) : "–" }, { k: "nl", t: "Now long", r: 1, f: r => r.nl }, { k: "ns", t: "Now short", r: 1, f: r => r.ns }, { k: "L", t: "Longs", r: 1, f: r => hwUsd(r.L) }, { k: "S", t: "Shorts", r: 1, f: r => hwUsd(r.S) },
    { k: "d", t: "Price 24h", r: 1, f: r => sgn(r.d) }, { k: "fu", t: "Funding / yr", r: 1, f: r => sgn(r.fu) }],
    J.rows.map(([c, s, b, net, nl, ns, L, S, fl, px, d, fu]) => ({ c, s, b, net, nl, ns, L, S, fl, px, d, fu })), "No positions read yet.");
  $("hw-whn").textContent = `"Sold" means a wallet cut a long or added to a short; "bought" is the reverse. "Mostly" needs 3+ wallets, more on that side, and net dollars the same way. Our test rebuilt positions from trades, which leave out some split-up (TWAP) orders; trading costs are not included. Wallets that were short without adding told nothing: prices fell about as often as on any day. Wallets come from Hyperliquid's public leaderboard (${J.vet[0]} of ${J.vet[1]} candidates checked so far; very fast trading bots left out). Information, not advice.`;
}
// Ten long-holding wallets (docs/smart/longterm.json, bot/longterm.py): what they hold now + how their own past shorts did (research/hl_longterm.py)
async function hwLong(coin) {
  const J = await getJSON(`/smart/longterm.json?t=${Math.floor(Date.now() / 3e5)}`); if (HW.wk !== "lt") return;
  if (!J?.coins) { $("hw-whw").innerHTML = ""; $("hw-whn").textContent = ""; $("hw-wht").textContent = ""; return table($("hw-whx"), [{ k: "c", t: "Coin" }], [], "The first reading of these wallets arrives with the next data update."); }
  $("hw-wht").textContent = `updated ${ago(J.at)}`;
  const side = p => `<span style="white-space:nowrap"><span class="${p[1] > 0 ? "up" : "down"}">${p[1] > 0 ? "Long" : "Short"}</span> ${coin(p[0])} ${hwUsd(p[2])}</span>`, held = h => h == null ? "–" : h < 1 ? `${Math.max(1, Math.round(h * 24))} h` : `${Math.round(h)} d`;
  const at = HW.lt || "new", X = $("hw-whx"), note = t => $("hw-whn").textContent = t + " Information, not advice.";
  $("hw-whw").innerHTML = `<div class="seg" id="hw-ltk" style="margin:0 0 10px"></div><p class="sub" style="margin:0 0 10px" id="hw-ltp"></p>`;
  tabs($("hw-ltk"), Object.entries(HW_LT).map(([k, label]) => ({ k, label })), () => {});
  $("hw-ltk").querySelectorAll("button").forEach((b, i) => { const k = Object.keys(HW_LT)[i]; b.classList.toggle("on", k === at); b.onclick = () => { HW.stay = 1; hwGo("lt", k); }; });
  const intro = t => $("hw-ltp").textContent = t, picked = "The ten were picked on Dec 25, 2026 from 495 wallets on Hyperliquid's public leaderboard, by looking back, so some may have been lucky; the list does not change by itself.";
  if (at === "new") {
    const N = J.new || [], T = J.test || {}, hold = { ...(J.hd || {}), ...Object.fromEntries(J.w.map(w => [w[0], w[3]])) }, wk = N.filter(r => r[0] > J.at - 7 * 86400), sm = s => { const x = wk.filter(r => r[3] === s); return `${x.length} ${s > 0 ? "long" : "short"}${x.length === 1 ? "" : "s"}${x.length ? ` (${hwUsd(x.reduce((t, r) => t + r[4], 0))})` : ""}`; };
    intro(`Positions of $100K+ that ${J.npof} profitable long-term holders started from nothing (or almost nothing) in the last 45 days and still hold. Opened in the last 7 days: ${sm(1)}, ${sm(-1)}.`);
    table(X, [{ k: "t", t: "Opened", f: r => `<span style="white-space:nowrap">${hwWhen(r.t * 1000)}</span>` }, { k: "c", t: "Coin", f: r => coin(r.c) }, { k: "s", t: "Side", f: r => `<span class="${r.s > 0 ? "up" : "down"}">${r.s > 0 ? "Long" : "Short"}</span>` }, { k: "v", t: "Size now", r: 1, f: r => hwUsd(r.v) },
      { k: "e", t: "Entry", r: 1, f: r => hwPx(r.e) }, { k: "px", t: "Price now", r: 1, f: r => hwPx(r.px) }, { k: "u", t: "Open PnL", r: 1, f: r => hwPnl(r.u) }, { k: "a", t: "Trader", f: r => whWho(r.a) }, { k: "h", t: "Usually holds", r: 1, f: r => r.h == null ? "–" : r.h >= 120 ? "120+ d" : `${r.h} d` }],
      N.map(([t, a, c, s, v, e, px, u]) => ({ t, a, c, s, v, e, px, u, h: hold[a] })), "No new positions of this size in the last 45 days.");
    note(`${T.n ? `We tested copying these: after ${T.n} past openings by ${T.w} of these wallets, the price went their way ${T.r7}% of the time over 7 days (any other day: ${T.a7}%) and ${T.r30}% over 30 days (any other day: ${T.a30}%). So an opening is a fact about what they did, not a buy or sell signal. ` : ""}Entry is the trader's average price and moves when they add. A position can be a hedge for coins held elsewhere. The wallets were picked by looking back. ${J.np} of ${J.npof} read.`);
  } else if (at === "moves") {
    intro(`Positions opened, closed or flipped ($25K+), or changed by $100K+ and at least 10%, by ${J.npof || "the ten"} long-term holders. Recorded since ${hwWhen(J.since * 1000)}.`);
    table(X, [{ k: "t", t: "Seen", f: r => `<span style="white-space:nowrap">${hwWhen(r.t * 1000)}</span>` }, { k: "c", t: "Coin", f: r => coin(r.c) }, { k: "a", t: "Trader", f: r => whWho(r.a) }, { k: "k", t: "Move", f: r => whAct(r.e) },
      { k: "d", t: "Change", r: 1, f: r => hwUsd(r.d) }, { k: "n", t: "Position after", r: 1, f: r => r.n ? hwUsd(r.n) : "–" }, { k: "px", t: "Price", r: 1, f: r => hwPx(r.px) }],
      (J.ev || []).map(([t, a, c, act, sd, d, n, px]) => ({ e: [0, 0, 0, 0, act, sd], t, a, c, k: act, d, n, px })), "No moves of this size yet. These traders often go days without one.");
    note("Moves are found by comparing positions between site updates (every 10 to 60 minutes), so the time is when we saw it and the price is from that moment, not the trader's own. A move that is undone between two updates is missed. Slow orders are counted once they add up to the limit.");
  } else if (at === "coins") {
    intro("What the ten traders hold now, added up by coin.");
    table(X, [{ k: "c", t: "Coin", f: r => coin(r.c) }, { k: "nl", t: "Traders long", r: 1, f: r => r.nl }, { k: "ns", t: "Traders short", r: 1, f: r => r.ns }, { k: "L", t: "Longs", r: 1, f: r => hwUsd(r.L) }, { k: "S", t: "Shorts", r: 1, f: r => hwUsd(r.S) }, { k: "u", t: "Open PnL", r: 1, f: r => hwPnl(r.u) }],
      J.coins.map(([c, nl, ns, L, S, u]) => ({ c, nl, ns, L, S, u })), "No open positions.");
    note(`${J.more ? `${J.more} smaller coins are not shown. ` : ""}Large positions may be old, or hedge coins held elsewhere.`);
  } else if (at === "shorts") {
    intro(`How their closed shorts did, checked ${J.hat}. These wallets were picked because they made money, so a high win rate is partly built in. The last two columns are the fairer look: how often the price was lower 30 days after they opened a short, against any day. There are few cases per coin, so differences can be luck.`);
    table(X, [{ k: "c", t: "Coin", f: r => coin(r.c) }, { k: "n", t: "Closed shorts", r: 1, f: r => r.n }, { k: "w", t: "Traders", r: 1, f: r => r.w }, { k: "wr", t: "Won", r: 1, f: r => r.n ? `${r.wr.toFixed(0)}%` : "–" }, { k: "net", t: "Net result", r: 1, f: r => r.n ? hwPnl(r.net) : "–" },
      { k: "worst", t: "Worst one", r: 1, f: r => r.n ? hwPnl(r.worst) : "–" }, { k: "hold", t: "Typical hold", r: 1, f: r => held(r.hold) }, { k: "fr", t: "Lower after 30 days", r: 1, f: r => r.n30 ? `${r.fr.toFixed(0)}% of ${r.n30}` : "–" }, { k: "any30", t: "Any day", r: 1, f: r => r.any30 == null ? "–" : `${r.any30}%` }],
      Object.entries(J.h).map(([c, x]) => ({ c, ...x, wr: x.won / (x.n || 1) * 100, fr: x.f30 / (x.n30 || 1) * 100 })), "No history yet.");
    note("A short counts if it reached $25K+; net result is after trading fees, without funding. Hyperliquid only serves about the latest 10,000 trades per wallet, so the history of busy wallets is incomplete, and it leaves out trades made with TWAP orders: 42 of 175 shorts with such gaps are not counted.");
  } else {
    intro(`Ten wallets that made $1M+ on perps, were up in at least 65% of their months, and typically held a position for a week or more from September to December 2026. Click a wallet for its positions and trades. ${J.n} of ${J.of} read.`);
    table(X, [{ k: "a", t: "Trader", f: r => whWho(r.a) }, { k: "p", t: "Perp profit", r: 1, f: r => hwPnl(r.p) }, { k: "m", t: "Months up", r: 1, f: r => `${r.m}% of ${r.mn}` }, { k: "L", t: "Longs", r: 1, f: r => hwUsd(r.L) }, { k: "S", t: "Shorts", r: 1, f: r => hwUsd(r.S) },
      { k: "u", t: "Open PnL", r: 1, f: r => hwPnl(r.u) }, { k: "np", t: "Biggest positions", f: r => r.top.length ? r.top.map(side).join(", ") : "None" }],
      J.w.map(([a, m, mn, hd, p, L, S, u, np, top]) => ({ a, m, mn, hd, p, L, S, u, np, top })), "No wallets read yet.");
    note(picked + " Months are 30-day periods with real activity, as of that day.");
  }
}
// ---------- Command bar (Bloomberg-style mnemonics in the search box) ----------
const CMDS = {
  WEI: ["markets/wei", "World equity indexes"], GC: ["markets/gc", "US Treasury yield curve"], CURVE: ["markets/gc", "US Treasury yield curve"],
  FED: ["calendar/expect", "What markets expect: Fed odds and price ranges"], ECO: ["calendar/eco", "Economic calendar"], ERN: ["calendar/ern", "Earnings calendar"], EVTS: ["calendar/ern", "Earnings calendar"],
  DVD: ["calendar/dvd", "Ex-dividend calendar"], TOP: ["stocks/news", "Top headlines"], NEWS: ["stocks/news", "Top headlines"],
  HEAT: ["markets/heat", "S&P 500 heatmap"], IMAP: ["markets/heat", "S&P 500 heatmap"], PORT: ["portfolio", "My portfolio"],
  INS: ["insiders", "Insider trades"], CG: ["politicians", "Congress trades"], INST: ["inst", "Institutional investors (13F)"], OVER: ["screener/oversold", "Oversold S&P 500 stocks"], SECT: ["sector", "Sectors"], LEAD: ["leaders", "Leaderboards"], HOME: ["stocks", "Market overview"], ABOUT: ["about", "About, sources and changes"],
  NOW: ["now", "Signals now: which are firing"], REACT: ["react", "Earnings reactions"], TOG: ["together", "Moving together: insiders, Congress and funds on the same side"], CHECK: ["check", "Data check: our numbers against official filings"], FLOW: ["flow", "Public flow: buying vs. similar companies"], LAG: ["flow/lag", "How late insider and Congress reports arrive"], GOV: ["gov", "Government contractors"], OPT: ["options", "Options activity"], FIL: ["filings", "Activist and passive stakes over 5%"], "8K": ["filings/ev", "Company news (8-K filings)"], IPO: ["filings/ipo", "IPO calendar"], BT: ["tester", "Rule tester: backtest on any ticker"], TEST: ["evidence", "Verified signals"], WATCH: ["portfolio/wl", "My watchlist"], WL: ["portfolio/wl", "My watchlist"], FUNDS: ["funds", "ETF & fund screener"],
  INDEX: ["index", "Index funds"], EQS: ["screener", "Stock screener"], SCREEN: ["screener", "Stock screener"], CRYPTO: ["crypto", "Crypto"], WALLET: ["wallet", "Hyperliquid wallet tracker"], LONG: ["wallet/long-term", "Hyperliquid long-term traders"], WHALE: ["wallet/whales", "Hyperliquid whale moves"], HLT: ["wallet", "Hyperliquid wallet tracker"], OUTCOMES: ["outcomes", "Hyperliquid outcome markets"], ODDS: ["outcomes", "Hyperliquid outcome markets"], CAL: ["calendar", "Market calendar"],
};
const SFN = { GP: ["", "Chart"], OMON: ["opt", "Options"], OPTIONS: ["opt", "Options"], SEC: ["sec", "SEC filings"], SI: ["short", "Short interest"], INS: ["ins", "Insider trades"], CG: ["cg", "Congress trades"], "13F": ["inst", "Changes by large managers"], DES: ["about", "Company description"], CN: ["news", "News"], DVD: ["dvd", "Dividends"], ERN: ["ern", "Earnings"],
  EE: ["ern", "Earnings estimates"], FA: ["fin", "Financial statements"], HDS: ["own", "Institutional holders"], ANR: ["val", "Analyst ratings"], RV: ["val", "Valuation"], COMP: ["comp", "Compare"] };
// "senators buying AI stocks last 90 days", "ceo buys over $1M in energy", "what did pelosi sell": turned into the filters of the Insider or Congress page
const SEC_WORDS = [[/\b(tech|technology|information technology)\b/, "Information Technology", "technology"], [/\b(health ?care|health|medical)\b/, "Health Care", "health care"], [/\b(financials?|finance)\b/, "Financials", "financial"], [/\benergy\b/, "Energy", "energy"], [/\b(utilities|utility)\b/, "Utilities", "utility"], [/\b(industrials?)\b/, "Industrials", "industrial"], [/\b(materials|mining)\b/, "Materials", "materials"], [/\b(real estate|reits?)\b/, "Real Estate", "real estate"], [/\b(staples)\b/, "Consumer Staples", "consumer staples"], [/\b(discretionary)\b/, "Consumer Discretionary", "consumer discretionary"], [/\b(communications?|media)\b/, "Communication Services", "communication"]];
const THEME_WORDS = [[/\b(ai|artificial intelligence)\b/, "ai", "AI"], [/\b(chips?|semis?|semiconductors?)\b/, "chips", "chip"], [/\bsoftware\b/, "software", "software"], [/\b(defen[sc]e|aerospace|military)\b/, "defense", "defense"], [/\bbanks?\b/, "banks", "bank"], [/\b(insurance|insurers?)\b/, "insurance", "insurance"], [/\boil\b/, "oil", "oil and gas"], [/\b(biotech|pharma|drugs?|drugmakers?)\b/, "drugs", "drug and biotech"], [/\b(gold|silver)\b/, "gold", "gold and silver"], [/\b(crypto|bitcoin)\b/, "crypto", "crypto"], [/\b(autos?|cars?|carmakers?)\b/, "autos", "car"], [/\bairlines?\b/, "airlines", "airline"], [/\bsolar\b/, "solar", "solar"], [/\b(homebuilders?|housing)\b/, "homes", "homebuilder"], [/\b(retail|retailers?)\b/, "retail", "retail"]];
let PEOPLE = null; const pplLoad = () => PEOPLE ? null : (PEOPLE = []) && getJSON("/people.json").then(j => { PEOPLE = (j || []).map(p => ({ slug: p[0], n: p[1], k: p[2], d: p[3], l: p[1].toLowerCase() })); });
function qPlain(q) {
  const raw = q.trim(), l = " " + raw.toLowerCase().replace(/[’']s?\b/g, "").replace(/[?!,]/g, " ").replace(/\s+/g, " ") + " ", out = []; if (raw.length < 4 || !/\s/.test(raw)) return out;
  const P = (PEOPLE || []).filter(p => p.k === "c"), last = p => p.l.replace(/,? (jr|sr|ii|iii|iv)\.?$/, "").split(" ").pop(), who = P.filter(p => l.includes(" " + p.l + " ") || (last(p).length > 3 && l.includes(` ${last(p)} `)));
  const sen = /\b(senators?|senate)\b/.test(l), hou = /\b(house|representatives?|congress(wo)?m[ae]n)\b/.test(l), con = sen || hou || /\b(congress|politicians?|members|lawmakers?)\b/.test(l), top = /\b(ceos?|cfos?|presidents?)\b/.test(l), ins = top || /\b(insiders?|officers?|directors?|executives?|cluster)\b/.test(l);
  const sell = /\b(sell|sells|selling|sold|sales?|dump(ed|ing)?)\b/.test(l), buy = /\b(buy|buys|buying|bought|purchas\w*)\b/.test(l);
  if (/\b(both|together|agree|same side)\b/.test(l) && (con || ins) || (con && ins)) out.push({ cmd: 1, s: "Search", t: "Page", n: `Stocks insiders, Congress and funds are ${sell && !buy ? "selling" : "buying"} at the same time`, go: sell && !buy ? "together/dn" : "together" });
  let m = l.match(/\b(?:last|past|previous|in|within)\s+(\d+|a|one|two|three|six)?\s*(days?|weeks?|months?|quarters?|years?)\b/), p = "", pt = "";
  if (m) { const n = { a: 1, one: 1, two: 2, three: 3, six: 6 }[m[1]] || +m[1] || 1; p = Math.min(730, Math.round(n * { d: 1, w: 7, m: 30.4, q: 91, y: 365 }[m[2][0]])); p = { 61: 60, 91: 90, 182: 180, 30: 30 }[p] || p; pt = `, last ${n === 1 ? "" : n + " "}${n === 1 ? m[2].replace(/s$/, "") : m[2].replace(/s?$/, "s")}`; }
  else if (/\b(today|this week)\b/.test(l)) { p = 7; pt = ", last 7 days"; } else if (/\bthis month\b/.test(l)) { p = 30; pt = ", last 30 days"; } else if (/\bthis year\b/.test(l)) { p = 365; pt = ", last year"; }
  const a = l.match(/\b(?:over|above|more than|at least|bigger than)\s+\$?([\d.,]+)\s*(k|thousand|m|mm|mil|million|b|billion)?\b/), v = a ? Math.round(+a[1].replace(/,/g, "") * ({ k: 1e3, t: 1e3, m: 1e6, b: 1e9 }[(a[2] || "")[0]] || 1)) : 0;
  const th = THEME_WORDS.find(([re]) => re.test(l)), se = th ? null : SEC_WORDS.find(([re]) => re.test(l)), s = th ? "@" + th[1] : se ? se[1] : "", st = th ? th[2] + " stocks" : se ? se[2] + " stocks" : "stocks";
  const stop = /^(AI|CEO|CFO|A|I|IN|THE|OF|US|USA|IPO|ETF|SEC|K|M|B)$/, tk = (raw.match(/\$?\b[A-Z][A-Z.\-]{0,5}\b/g) || []).map(x => x.replace("$", "").replace(".", "-")).find(x => !stop.test(x) && allStocks[x] && raw !== raw.toUpperCase()) || "", of = tk || st, mn = v ? ` over ${usd(v).replace(/\.0(?=[KMB])/, "")}` : "";
  const verb = sell && !buy ? "sales of" : buy && !sell ? "purchases of" : "trades in";
  if ((con || who.length) && (buy || sell || s || p || v || tk)) {
    const y = sell && !buy ? "SELL" : buy && !sell ? "BUY" : "";
    for (const x of who.length ? who.slice(0, 3) : [null]) out.push({ cmd: 1, s: "Search", t: "Congress", n: `${x ? x.n + ":" : sen && !hou ? "Senators:" : hou && !sen ? "House members:" : "Congress:"} ${verb} ${of}${mn}${pt}`, go: "politicians/" + (fltQ({ h: x ? "" : sen && !hou ? "Senate" : hou && !sen ? "House" : "", y, v: v || "", p, s, q: x ? x.n : tk }) || "y=") });
  }
  if (ins && (buy || sell || s || p || v || tk || top)) {
    const cl = /\bcluster\b/.test(l), k = cl ? "cl" : sell && !buy ? "s" : "new", d = Math.min(p || (cl ? 14 : 30), 366);
    out.push({ cmd: 1, s: "Search", t: "Insiders", n: `${top ? "CEOs, CFOs and presidents" : "Insiders"}: ${cl ? "cluster buys of" : k === "s" ? "sales of" : "purchases of"} ${of}${mn}${pt || `, last ${d} days`}`, go: "insiders/" + (fltQ({ k, p: d, w: top ? "t" : "", v: v || "", s, q: tk }) || "k=new") });
  }
  return out;
}
const qPeople = q => { const l = q.trim().toLowerCase(); return l.length < 3 ? [] : (PEOPLE || []).filter(p => p.l.startsWith(l) || p.l.includes(" " + l)).slice(0, 4).map(p => ({ cmd: 1, s: p.k === "c" ? "Congress" : "Manager", t: p.d, n: p.n, go: (p.k === "c" ? "politicians/" : "inst/") + p.slug })); };
const qFilters = q => { const l = q.trim().toLowerCase(); return l.length < 2 ? [] : flSaved().filter(x => x.n.toLowerCase().includes(l)).slice(0, 3).map(x => ({ cmd: 1, s: "Saved", t: "Your filters", n: x.n, go: x.h })); };
function qCmds(q) {
  const t = q.trim().toUpperCase().split(/\s+/).filter(Boolean);
  if (!t.length) return [];
  const it = (code, label, go) => ({ cmd: 1, s: code, n: label, t: "Command", go });
  if (t.length === 1 && /^0X[0-9A-F]{40}$/.test(t[0])) return [it("WALLET", "Hyperliquid wallet " + t[0].slice(0, 6).toLowerCase() + "…" + t[0].slice(-4).toLowerCase(), "wallet/" + t[0].toLowerCase())];
  if (t[0] === "HELP" || t[0] === "?") return [...Object.entries(CMDS).filter(([k], i, a) => a.findIndex(x => x[1][0] === CMDS[k][0]) === i).map(([k, [g, l]]) => it(k, l, g)),
    it("AAPL DVD", "Any ticker + DVD, ERN, FA, HDS, DES, CN, GP", "s/AAPL/dvd"), it("AAPL COMP MSFT", "Compare tickers", "s/AAPL/comp/MSFT")];
  // plain words: "insiders", "earnings", "nvda insiders"
  const W = [[/^INSIDERS?$/, "ins", "Insider trades"], [/^(CONGRESS|HOUSE)$/, "cg", "Congress trades"], [/^(INSTITUTIONS?|13F|FUNDS?)$/, "inst", "Changes by large managers"], [/^EARNINGS?$/, "ern", "Earnings"], [/^DIVIDENDS?$/, "dvd", "Dividends"], [/^NEWS$/, "news", "News"], [/^OPTIONS?$/, "opt", "Options"], [/^(FILINGS?|8-?K|13D)$/, "sec", "SEC filings"],
    [/^(FINANCIALS?|REVENUE|INCOME)$/, "fin", "Financial statements"], [/^(ANALYSTS?|VALUATION|TARGET)$/, "val", "Valuation and analysts"], [/^SHORT$/, "short", "Short interest"], [/^(HOLDERS|OWNERSHIP|OWNERS)$/, "own", "Institutional holders"]];
  if (t.length === 2) { const w = W.find(([re]) => re.test(t[1])); if (w && /^[A-Z0-9.\-^=]{1,12}$/.test(t[0])) return [it(`${t[0]} ${t[1]}`, `${w[2]}: ${t[0]}`, `s/${encodeURIComponent(t[0])}/${w[1]}`)]; }
  if (t.length === 1 && !CMDS[t[0]] && t[0].length >= 2 && allStocks[t[0]] && !t[0].startsWith("^")) return [];
  if (!CMDS[t[0]] && q.trim().length >= 3) { const Q = q.trim().toLowerCase().replace(/s$/, ""), seenG = new Set(), hit = Object.entries(CMDS).filter(([, [g, l]]) => (" " + l.toLowerCase()).includes(" " + Q) && !seenG.has(g) && seenG.add(g)).slice(0, 4); if (hit.length) return hit.map(([k, [g, l]]) => it(k, l, g)); }
  if (t.length === 1 && CMDS[t[0]]) return [it(t[0], CMDS[t[0]][1], CMDS[t[0]][0])];
  if (t.length >= 2 && SFN[t[1]] && /^[A-Z0-9.\-^=]{1,20}$/.test(t[0])) {
    const [sec, l] = SFN[t[1]], extra = t.slice(2).filter(x => /^[A-Z0-9.\-^=]{1,20}$/.test(x)).slice(0, 3).join(",");
    return [it(`${t[0]} ${t[1]}${extra ? " " + extra.replace(/,/g, " ") : ""}`, `${l}: ${t[0]}${extra ? " vs " + extra.replace(/,/g, ", ") : ""}`,
      `s/${encodeURIComponent(t[0])}${sec ? "/" + sec : ""}${extra ? "/" + extra : ""}`)];
  }
  return [];
}
const PG_SEC = { opt: "pg-opt-card", sec: "pub-sec", ins: "pub-ins", cg: "pub-cg", inst: "pub-13f", short: "pg-short-card", si: "pg-short-card", fin: "pg-fin-card", own: "pg-own-card", dvd: "pg-div-card", ern: "pg-earn-card", val: "pg-val-card", about: "pg-about-card", news: "pg-news-card", comp: "pg-comp-card" };
function pgFocus(sec, extra) {
  if (sec === "comp" && extra) { CMP.syms = extra.split(",").slice(0, 3); $("cmp-in").value = CMP.syms.join(", "); loadCompare(); }
  if (/^(ins|cg|inst|sec)$/.test(sec)) { let n = 0; const go = () => { const e = $(PG_SEC[sec]) || (n > 12 && $("pg-smart-card")); if (e) e.scrollIntoView({ behavior: "smooth", block: "start" }); else if (n++ < 14) setTimeout(go, 250); }; setTimeout(go, 250); return; }
  const el = $(PG_SEC[sec]); if (el) setTimeout(() => el.scrollIntoView({ behavior: "smooth", block: "start" }), 250);
}

// ---------- stock search: instant from today's data, then any ticker worldwide via /api/search ----------
const SX = [], sxSeen = new Map();  // [symbol, name, type, d1]
function sxAdd(s, n, t, d1) { if (!s) return; const o = sxSeen.get(s); if (o) { if (n && n !== o[1] && o[1] === "Perpetual future") o[1] = n; return; } const r = [s, n || "", t, d1]; sxSeen.set(s, r); SX.push(r); }
{
  const add = sxAdd;
  const d1 = {}; for (const [s, , d] of (D.heat || [])) d1[s] = d;
  for (const [s, n] of (D.names || [])) add(s, n, "Stock", d1[s]);
  for (const r of Object.values(allStocks)) if (!(/-USD$/.test(r.symbol || "") && allCoins[r.symbol.replace(/-USD$/, "")])) add(r.symbol, r.name, r.fund_cat || r.category ? "Fund" : (r.symbol || "").startsWith("^") ? "Index" : "Stock", r.d1);
  for (const c of Object.values(allCoins)) add("c:" + c.symbol, c.name, PERP[c.symbol] ? "Crypto, perp" : "Crypto", c.d1);
  for (const x of Object.values(PERP)) add("c:" + x.s, x.n === x.s ? "Perpetual future" : x.n, "Crypto, perp", x.d1);
}
// "INIT-USDC", "init/usdt", "INITUSDC", "init perp", "kPEPE" -> the coin. Returns null when the text isn't a pair of a coin we know.
function qPair(q) {
  const u = q.toUpperCase().replace(/\b(PERPS?|PERPETUALS?|FUTURES?|HYPERLIQUID)\b/g, " ").replace(/[-/_:\s]+$/, "").trim(), m = u.match(/^([A-Z0-9]{1,15}?)(?:[-/_:\s]*(?:USDC|USDT|USDH|USD|PERP))?$/);
  if (!m) return null;
  const b = [m[1], m[1].replace(/^(K|1000)(?=[A-Z])/, "")].find(isCoinSym);
  return b && b !== q.trim().toUpperCase() ? b : null;
}
function qLocal(q) {
  moreCoins(); const pr = qPair(q); if (pr) return SX.filter(x => x[0] === "c:" + pr).map(([s, n, t, d1]) => ({ s, n, t, d1, score: 0 }));
  const Q = q.toUpperCase(), ql = q.toLowerCase(), out = [];
  for (const [s, n, t, d1] of SX) {
    const sym = s.replace(/^c:/, ""), nl = n.toLowerCase();
    const score = sym === Q ? 0 : sym.startsWith(Q) ? 1 : nl.startsWith(ql) ? 2 : nl.includes(" " + ql) ? 3 : nl.includes(ql) ? 4 : 9;
    if (score < 9) out.push({ s, n, t, d1, score });
  }
  return out.sort((a, b) => a.score - b.score || a.s.length - b.s.length).slice(0, 8);
}
let qTimer, qSel = -1, qItems = [];
function qRender(local, remote, loading) {
  const seen = new Set(local.map(r => r.s)), Q = (qPair($("q").value) || $("q").value.trim()).toUpperCase(), ex = r => r.s === Q || r.s === Q + "-USD" ? 0 : 1;
  const extra = (remote || []).filter(r => !seen.has(r.s) && !(/-USD$/.test(r.s) && seen.has("c:" + r.s.slice(0, -4)))).sort((a, b) => ex(a) - ex(b));
  const v = $("q").value, plain = qPlain(v), C = qCmds(v), cmds = [...qFilters(v), ...(C[0] && /^s\//.test(C[0].go) ? [...C, ...plain] : [...plain, ...C])], ppl = plain.length ? [] : qPeople(v);
  local = [...cmds, ...(/^[A-Z.\-]{1,5}$/.test(v.trim()) ? [...local, ...ppl] : [...local.slice(0, 2), ...ppl, ...local.slice(2)])];
  qItems = [...local, ...extra.map(r => ({ s: r.t === "Crypto" && isCoinSym(r.s.replace(/-USD$/, "")) ? "c:" + r.s.replace(/-USD$/, "") : r.s, n: r.n, t: r.t, x: r.x }))];
  const row = (r, i) => r.cmd ? `<div class="qr${i === qSel ? " on" : ""}" role="option" data-i="${i}"><span class="cmdk">${esc(r.s)}</span>
    <span class="nm2">${esc(r.n)}</span><span class="ty">${esc(r.t || "Command")}</span></div>` : `<div class="qr${i === qSel ? " on" : ""}" role="option" data-i="${i}"><b>${esc(r.s.replace(/^c:/, "").replace(/^\^/, ""))}</b>
    <span class="nm2">${esc(r.n)}</span>${r.d1 != null ? pct(r.d1) : ""}<span class="ty">${esc(r.t)}${r.x ? " · " + esc(r.x) : ""}</span></div>`;
  let h = qItems.slice(0, local.length).map(row).join("");
  if (extra.length) h += `<div class="qhead">More results</div>` + qItems.slice(local.length).map((r, j) => row(r, local.length + j)).join("");
  if (!qItems.length) h = `<div class="qhead">${loading ? "Searching…" : "No matches. Try a ticker (AAPL), a company, a member of Congress, a coin pair (INIT-USDC), or insiders selling energy stocks."}</div>`;
  $("qres").innerHTML = h; $("qres").hidden = false; $("q").setAttribute("aria-expanded", "true");
  $("qres").querySelectorAll(".qr").forEach(el => el.onmousedown = e => { e.preventDefault(); qGo(qItems[+el.dataset.i]); });
}
function qClose() { $("qres").hidden = true; $("q").setAttribute("aria-expanded", "false"); qSel = -1; }
function qGo(r) {
  if (!r) return;
  qClose(); $("q").value = ""; $("q").blur();
  if (r.cmd) { location.hash = r.go; return; }
  location.hash = r.s.startsWith("c:") ? "c/" + r.s.slice(2) : "s/" + encodeURIComponent(r.s.toUpperCase());
}
$("q").addEventListener("input", () => {
  const q = $("q").value.trim(); qSel = -1; clearTimeout(qTimer);
  if (!q) return qMenu();
  pplLoad()?.then(() => { if ($("q").value.trim() === q && !$("qres").hidden) qRender(qLocal(q), null, false); });
  const local = qLocal(q); qRender(local, null, true); if (qPlain(q).length) return;   // a question: no ticker to look up
  qTimer = setTimeout(async () => {
    let remote = []; await moreCoins(); if ($("q").value.trim() !== q) return; local.splice(0, 99, ...qLocal(q)); if (qPair(q)) return qRender(local, null, false);   // a coin pair: nothing to look up
    try { remote = (await (await fetch(`/api/search?q=${encodeURIComponent(q)}`)).json()).results || []; } catch (e) {}
    if ($("q").value.trim() === q) qRender(local, remote, false);
  }, 220);
});
$("q").addEventListener("keydown", e => {
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault(); if (!qItems.length) return;
    qSel = (qSel + (e.key === "ArrowDown" ? 1 : -1) + qItems.length) % qItems.length;
    $("qres").querySelectorAll(".qr").forEach(el => el.classList.toggle("on", +el.dataset.i === qSel));
    $("qres").querySelector(".qr.on")?.scrollIntoView?.({ block: "nearest" });
  } else if (e.key === "Enter") {
    const q = $("q").value.trim();
    if (qSel >= 0) qGo(qItems[qSel]);
    else if (qItems.length) qGo(qItems[0]);
    else if (/^[A-Za-z0-9.\-^=]{1,12}$/.test(q)) qGo({ s: q });  // typed a ticker we haven't seen: try it anyway
  } else if (e.key === "Escape") { qClose(); $("q").blur(); }
});
$("q").addEventListener("blur", () => setTimeout(qClose, 120));
// empty box: recent stocks and the main pages, plus shortcuts for the stock that is open
const RC_KEY = "cc-recent-v1", recents = () => { try { return JSON.parse(localStorage.getItem(RC_KEY)) || []; } catch (e) { return []; } };
function qMenu() {
  const it = (s, n, go, ty = "Page") => ({ cmd: 1, s, n, go, ty }), t = PG_KIND === "s" && CH.sym && !CH.sym.startsWith("^") ? CH.sym : null, G = [];
  if (t) G.push([t, [["ins", "Insider trades"], ["cg", "Congress trades"], ["inst", "Changes by large managers"], ["ern", "Earnings"], ["fin", "Financial statements"], ["opt", "Options"], ["sec", "SEC filings"], ["news", "News"]].map(([k, l]) => it(t, l, `s/${encodeURIComponent(t)}/${k}`, ""))]);
  const rc = recents().filter(x => x !== t).slice(0, 5); if (rc.length) G.push(["Recent", rc.map(x => it(x, NAME[x] || "", "s/" + encodeURIComponent(x), ""))]);
  G.push(["Go to", ["INS", "CG", "INST", "FIL", "OPT", "IPO", "BT", "TEST", "EQS", "OVER", "ERN", "HEAT", "WL", "PORT", "CRYPTO"].map(k => it(k, CMDS[k][1], CMDS[k][0], ""))]);
  qItems = G.flatMap(g => g[1]); let i = -1;
  $("qres").innerHTML = G.map(([h, L]) => `<div class="qhead">${esc(h)}</div>` + L.map(r => { i++; return `<div class="qr" role="option" data-i="${i}"><span class="cmdk">${esc(r.s)}</span><span class="nm2">${esc(r.n)}</span></div>`; }).join("")).join("") + `<div class="qhead">Arrow keys and Enter to open. Try "AAPL insiders", "senators buying AI stocks last 90 days" or "CEO buys over $1M". Type HELP for all codes.</div>`;
  $("qres").hidden = false; $("q").setAttribute("aria-expanded", "true");
  $("qres").querySelectorAll(".qr").forEach(el => el.onmousedown = e => { e.preventDefault(); qGo(qItems[+el.dataset.i]); });
}
$("q").addEventListener("focus", () => { if ($("q").value.trim()) $("q").dispatchEvent(new Event("input")); else qMenu(); });
document.addEventListener("keydown", e => {
  if ((e.key === "/" && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k")) { e.preventDefault();
    if (!$("q").offsetParent) $("tb-search")?.click(); $("q").focus(); $("q").select(); if (!$("q").value.trim()) qMenu(); return; }
  if (e.ctrlKey || e.metaKey || e.altKey || /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) return;
  if (e.key === "?") { e.preventDefault(); if (!$("q").offsetParent) $("tb-search")?.click(); $("q").focus(); $("q").value = "HELP"; $("q").dispatchEvent(new Event("input")); }
  else if (e.key === "j" || e.key === "k") {   // j and k walk through the rows of the main table, Enter opens the one in focus
    const root = $("page").classList.contains("on") ? $("page") : document.querySelector(".view.on"), T = [...(root?.querySelectorAll("table") || [])].filter(t => t.offsetParent && t.querySelector("td a.sym")).sort((a, b) => b.rows.length - a.rows.length)[0]; if (!T) return;
    const L = [...T.querySelectorAll("tr")].map(x => x.querySelector("td a.sym")).filter(Boolean), i = L.indexOf(document.activeElement), n = L[Math.max(0, Math.min(L.length - 1, i < 0 ? 0 : i + (e.key === "j" ? 1 : -1)))]; e.preventDefault(); n.focus(); n.scrollIntoView({ block: "center" }); }
});

// ---------- live updates: new brief appears by itself; new data offers a refresh ----------
// Polling is kept light (each poll is a Cloudflare Functions request; the free plan allows 100k a day for the whole site):
// nothing while the tab is hidden; version.json every 2 min and ai.json every 5 min while visible; every 10 min after
// 30 min without any interaction (dashboards left open on a second screen).
let briefSeen = D.ai_time || "", lastAct = Date.now(), hiddenAt = 0, lastV = 0, lastA = 0;
["pointerdown", "keydown", "wheel", "touchstart"].forEach(ev => addEventListener(ev, () => { lastAct = Date.now(); }, { passive: true }));
const getLive = f => fetch(`/${f}?t=${Math.floor(Date.now() / 60000)}`, { cache: "no-store" }).then(r => r.ok ? r.json() : null).catch(() => null);
async function poll(force) {
  if (document.hidden || !location.protocol.startsWith("http")) return;
  const now = Date.now(), idle = now - lastAct > 30 * 60e3;
  const vEvery = idle ? 10 * 60e3 : 2 * 60e3, aEvery = idle ? 10 * 60e3 : 5 * 60e3;
  const wantV = force || now - lastV >= vEvery, wantA = force || now - lastA >= aEvery;
  if (!wantV && !wantA) return;
  if (wantV) lastV = now; if (wantA) lastA = now;
  const [a, v] = await Promise.all([wantA ? getLive("ai.json") : null, wantV ? getLive("version.json") : null]);
  if (a && a.ai && a.time_label !== briefSeen) { briefSeen = a.time_label; showBrief(a.ai, a.ai_crypto, a.time_label, a.kind, a.source, a.time); }
  if (v && D.version && v.version > D.version) {
    if (force === "back") location.reload();          // came back after a while: just show the fresh page
    else { $("fresh").hidden = false; $("fresh").textContent = `New data (${v.time_label.split("· ").pop()}) · refresh`; }
  }
}
$("fresh").onclick = () => location.reload();
document.addEventListener("visibilitychange", () => {
  if (document.hidden) { hiddenAt = Date.now(); return; }
  lastAct = Date.now();
  if (hiddenAt && Date.now() - hiddenAt > 60e3) poll(Date.now() - hiddenAt > 5 * 60e3 ? "back" : true);
});
setTimeout(() => poll(), 2 * 60e3); setInterval(() => poll(), 30e3);

// ---------- Signal scorecard: bot/evidence.json (numbers from research/RESULTS*.md) ----------
// Scorecard tests the Rule Tester can run on one ticker: [tester address, how close it is]
const EV_RT = {
  dip: ["r=rsi&n=2&a=10&b=70&t=1&s=SPY", "Closest version: sells when RSI(2) rises above 70, which differs from the tested exit."],
  trend200: ["r=ma&n=200&s=SPY", "Same rule, used as a buy/sell switch."],
  trend10: ["r=ma&n=210&s=SPY", "About 10 months of trading days, checked every day instead of at month end."],
  btctrend: ["r=ma&n=50&s=BTC-USD", "Same rule on Bitcoin."],
  oversold: ["r=drop&a=15&n=21&b=21&s=AAPL", "Same rule on one stock at a time; the test used all S&P 500 stocks."],
  rsi: ["r=rsi&n=14&a=30&b=55&s=AAPL", "Closest version: buy under 30, sell above 55."],
  rsi2: ["r=rsi&n=2&a=10&b=70&t=1&s=AAPL", "Closest version: sells on RSI(2) above 70 instead of after 5 days."],
  setups: ["r=break&a=252&b=20&s=AAPL", "One of the tested patterns: the 52-week-high breakout."],
};
const EV_V = { held: ["Held up", "up"], mixed: ["Mixed", "mix"] };   // "No edge" results are left off the site (bot/main.py verified())
let evF = "";
// extra return over the S&P 500 in the month after a signal, for signals of the last 1, 3 and 5 years (research/scorecard_recent.py)
const evRec = (id, y) => ((D.evidence.recent || {}).rows || {})[id]?.[y], evNum = r => r ? `<span class="${r.ex >= 0 ? "up" : "down"}" title="${r.n.toLocaleString("en-US")} cases, ${r.beat}% beat the S&amp;P 500">${r.ex >= 0 ? "+" : "−"}${Math.abs(r.ex).toFixed(1)}</span>` : '<span class="sub">–</span>';
(function homeSC() {   // home page: the verified signals
  const X = D.evidence, el = $("home-sc"); if (!X || !X.items.length) { el.hidden = true; return; }
  const T = X.items.filter(x => EV_V[x.v]), L = T, wk = T[Math.floor((Date.now() / 864e5 + 3) / 7) % T.length], n = k => T.filter(x => x.v === k).length;
  el.innerHTML = `<h2>Verified signals <span class="tag">${n("held")} held up, ${n("mixed")} mixed</span> <a class="ev-l" href="#now">Firing now</a> <a class="ev-l" href="#evidence">All verified signals</a></h2>
    <div class="scroll"><table class="sc-h"><thead><tr><th>Signal</th><th>Verdict</th><th class="r">Last year</th><th class="r o">3 years</th><th class="r">5 years</th></tr></thead><tbody>${L.map(x =>
      `<tr><td><a hre\u0066="#evidence/${x.id}">${esc(x.name)}</a></td><td><span class="ev-v ${EV_V[x.v][1]}">${EV_V[x.v][0]}</span></td>${X.recent?.rows[x.id] ? ["1", "3", "5"].map(y => `<td class="r${y === "3" ? " o" : ""}">${evNum(evRec(x.id, y))}</td>`).join("") : `<td class="r sub" colspan="3" title="${esc(x.unit)}">${esc(x.got)}${x.vs ? " vs " + esc(x.vs) : ""}</td>`}</tr>`).join("")}</tbody></table></div>
    <div class="note">Year columns: average return in the month after a signal, minus the S&amp;P 500, in percentage points. ${X.recent ? `Any of the same stocks on any day: ${["1", "5"].map(y => evNum(evRec("_any", y)) + (y === "1" ? " over the last year, " : " over 5 years")).join("")}, so a signal has to beat that.` : ""}</div>
    <p class="sc-w"><b>Signal of the week: ${esc(wk.name)}.</b> ${esc(wk.what)} ${wk.got ? `Result: ${esc(wk.got)}${wk.vs ? " against " + esc(wk.vs) : ""} (${esc(wk.unit)}).` : ""} <a hre\u0066="#evidence/${wk.id}">How we tested it</a></p>`;
})();
// the same signals in different markets (bot/evidence_regimes.json, made by research/regimes.py)
function evReg() { const R = (D.evidence || {}).reg; if (!R) return "";
  const C = [["all", "All"], ["up", "Above"], ["down", "Below"], ["calm", "Under 20"], ["vol", "20 or more"], ["low", "Under 2%"], ["high", "2% or more"]], nm = Object.fromEntries(D.evidence.items.map(x => [x.id, x.name])), cells = [];
  const cell = r => { if (!r || r.ex == null) return '<td class="r sub">–</td>'; const on = Math.abs(r.t) >= 2; cells.push(on);
    return `<td class="r${on ? " rg-on" : ""}" title="${r.n.toLocaleString("en-US")} cases in ${r.mo} months, ${r.beat}% beat the average stock, t ${r.t}"><span class="${on ? (r.ex >= 0 ? "up" : "down") : "sub"}">${Math.abs(r.ex) < .05 ? "" : r.ex > 0 ? "+" : "−"}${Math.abs(r.ex).toFixed(1)}</span></td>`; };
  const rows = Object.entries(R.rows).map(([k, x]) => `<tr><td><a hre\u0066="#evidence/${k}">${esc(nm[k] || k)}</a><div class="nm">since ${x.from.slice(0, 4)}</div></td>${C.map(([c]) => cell(x[c])).join("")}</tr>`).join("");
  return `<div class="card" id="ev-regimes"><h2>Does the market matter? <span class="tag">the same signals in different markets</span></h2><p class="ev-lead">Extra return over the average S&amp;P 500 stock in the month after a signal, in percentage points, split by the market on the day before buying. Grey numbers are too small or too erratic to tell from luck.</p>
    <div class="scroll" style="max-height:none"><table class="rgt" data-noclip="1"><thead><tr><th rowspan="2">Signal</th><th class="r" rowspan="2">All</th><th class="c" colspan="2">S&amp;P 500 vs its 200-day average</th><th class="c" colspan="2">VIX (expected swings)</th><th class="c" colspan="2">3-month Treasury rate</th></tr><tr>${C.slice(1).map(c => `<th class="r">${c[1]}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div>
    <div class="note">${cells.filter(Boolean).length} of ${cells.length} numbers stand out; about 1 in 20 would by luck alone. High and low rates cover two separate periods, so that split also compares years. Today's S&amp;P 500 companies, cases to ${isoDay(R.to)}. Point at a number for its sample.</div></div>`; }
function evShow(id) {
  const X = D.evidence, el = $("ev-root"); if (!X) { el.innerHTML = `<div class="card empty">The scorecard arrives with the next update.</div>`; return; }
  if (id) evF = EV_V[id] ? id : "";
  const I = X.items.filter(x => EV_V[x.v]), cnt = k => I.filter(x => x.v === k).length, L = I.filter(x => !evF || x.v === evF);
  el.innerHTML = `<div class="card"><p class="ev-lead">${I.length} signals passed our tests on real prices. <b>${cnt("held")} held up in every period tested and ${cnt("mixed")} held up in part.</b></p>
    <div class="seg seg-wrap" id="ev-f">${[["", "All"], ...Object.entries(EV_V).map(([k, v]) => [k, v[0]])].map(([k, t]) => `<button class="${evF === k ? "on" : ""}" data-k="${k}">${t} (${k ? cnt(k) : I.length})</button>`).join("")}</div>
    <div class="scroll" style="max-height:none"><table class="evt" data-noclip="1"><thead><tr><th>Signal</th><th>Sample</th><th class="r">Result</th><th class="r">Benchmark</th><th>Measure</th><th class="r" title="Extra return over the S&amp;P 500 in the month after a signal, percentage points">1 yr</th><th class="r">3 yrs</th><th class="r">5 yrs</th><th>Verdict</th></tr></thead><tbody>${L.map(x => `<tr id="ev-${x.id}"><td><h3><a hre\u0066="${esc(x.go)}">${esc(x.name)}</a></h3><p>${esc(x.what)}</p><p>${esc(x.why)}</p>${x.how ? `<details${x.id === id ? " open" : ""}><summary>Rule, sample and method</summary><dl class="ev-dl"><dt>Rule</dt><dd>${esc(x.what)}</dd>${x.n ? `<dt>Sample</dt><dd>${esc(x.n)}</dd>` : ""}<dt>Measured as</dt><dd>${esc(x.unit || "–")}</dd><dt>How it was tested</dt><dd>${esc(x.how)}</dd></dl>${EV_RT[x.id] ? `<a class="ev-rt" hre\u0066="#tester/${EV_RT[x.id][0]}">Try it on any ticker in the Rule Tester</a> <span class="sub">${esc(EV_RT[x.id][1])}</span>` : ""}</details>` : ""}</td>
      <td class="m">${esc(x.kind)}${x.n ? "<br>" + esc(x.n) : ""}</td><td class="r">${esc(x.got || "–")}</td><td class="r">${esc(x.vs || "–")}</td><td class="m">${esc(x.unit || "")}</td>${["1", "3", "5"].map(y => `<td class="r">${evNum(evRec(x.id, y))}</td>`).join("")}<td><span class="ev-v ${EV_V[x.v][1]}">${EV_V[x.v][0]}</span></td></tr>`).join("")}</tbody></table></div>
      <div class="note">1, 3 and 5 yrs: average return in the month after a signal minus the S&amp;P 500, in percentage points, for signals from that period. The same stocks on any day: ${["1", "3", "5"].map(y => evNum(evRec("_any", y))).join(", ")}. A dash means the signal isn't about single stocks or there isn't enough history.</div></div>
    ${evReg()}
    <div class="card"><h2>How we test</h2><ul class="ev-how"><li>A signal is only acted on after it is public: the next day's close for stocks, and the day after disclosure for Congress trades.</li>
      <li>Every result is compared with doing nothing clever: holding the same stocks, coin or index over the same days.</li>
      <li>"Held up" means it worked in separate time periods, not just on average. "Mixed" means it worked in some periods or on some measures but not all. Signals that did not reliably beat the comparison are not listed.</li>
      <li>Stock tests use today's S&amp;P 500 companies, so companies that failed and left the index are missing. That makes the results look a little better than they really were. The index tests don't have this problem.</li>
      <li>Past results don't predict future returns. This is research, not financial advice. Last updated ${fDay(X.updated)}, ${X.updated.slice(0, 4)}.</li></ul></div>`;
  $("ev-f").querySelectorAll("button").forEach(b => b.onclick = () => { evF = b.dataset.k; evShow(""); });
  el.querySelectorAll(".evt tbody tr").forEach(tr => { const d = tr.querySelector("details"); if (!d) return; tr.classList.add("ev-x");   // a click anywhere on the row opens its details
    tr.onclick = e => { if (e.target.closest("a,summary,details") || getSelection().toString()) return; d.open = !d.open; }; });
  setTitle("Verified signals · Capital Circuit");
  const t = id && document.getElementById("ev-" + id); if (t) { t.classList.add("hit"); setTimeout(() => t.scrollIntoView({ block: "center" }), 60); }
}

// ---------- Hyperliquid outcome markets (#outcomes, /hyperliquid-outcomes): docs/smart/outcomes.json from bot/outcomes.py, prices refreshed live from allMids ----------
// Hyperliquid only: Polymarket/Kalshi terms bar sharing their data. Sportsbook column only when the bot has The Odds API key ("bk" on a game).
const OC = { tab: "g", f: "", s: "", mids: null, timer: null, J: null };
const ocGet = () => getJSON(`/smart/outcomes.json?t=${Math.floor(Date.now() / 3e5)}`);
const ocP = (coin, px) => OC.mids?.[coin]?.[0] ?? px;
const ocTh = (coin, th) => OC.mids?.[coin]?.[1] ?? th;   // no usable order book (same rule as _thin in bot/outcomes.py)
const ocPct = v => v == null ? "–" : v > 0 && v < .005 ? "<1%" : v < 1 && v > .995 ? ">99%" : Math.round(v * 100) + "%";
const ocPts = d => d == null || !isFinite(d) ? "–" : `<span class="${d >= .005 ? "up" : d <= -.005 ? "down" : ""}">${d >= .0005 ? "+" : d <= -.0005 ? "−" : ""}${Math.abs(d * 100).toFixed(1)}</span>`;
const ocWhen = u => new Date(u * 1000).toLocaleString("en-US", { timeZone: "America/New_York", weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" }) + " ET";
const ocSt = a => a.map(x => `<div style="white-space:nowrap;line-height:1.55">${x}</div>`).join("");
const OC_SORT = { g: [["st", "Start time"], ["vol", "24h volume"], ["mv", "Biggest 24h move"], ["fav", "Biggest favorite"], ["close", "Closest odds"], ["gap", "Biggest gap vs sportsbooks"]],
  f: [["px", "Chance"], ["mv", "Biggest 24h move"]], fed: [["px", "Chance"]], x: [["t", "Ends soonest"], ["vol", "24h volume"], ["px", "Chance"]] };
async function ocShow() {
  setTitle("Hyperliquid Outcome Markets · Capital Circuit");
  const J = await ocGet(); if (!J) { $("oc-x").innerHTML = '<tr><td class="empty">The markets could not be loaded. Try again in a minute.</td></tr>'; return; }
  OC.J = J; $("oc-at").textContent = `updated ${ago(J.at)}`;
  if (!$("oc-t").children.length) {
    $("oc-l").onchange = () => { OC.f = $("oc-l").value; ocDraw(); };
    $("oc-s").onchange = () => { OC.s = $("oc-s").value; ocDraw(); };
    tabs($("oc-t"), [{ k: "g", label: "Games" }, { k: "f", label: "Season winners" }, { k: "fed", label: "Fed decision" }, { k: "x", label: "Crypto prices" }], d => { OC.tab = d.k; OC.f = ""; OC.s = ""; ocDraw(); });
  } else ocDraw();
  clearInterval(OC.timer); ocLive(); OC.timer = setInterval(() => { if (lastView !== "outcomes") return clearInterval(OC.timer); if (!document.hidden) ocLive(); }, 30e3);
}
// live: Hyperliquid's mark price per outcome share (allMids is useless here: its mid is 0.5 whenever a book is empty or very wide)
function ocLive() { hlInfo({ type: "spotMetaAndAssetCtxs" }).then(([, c]) => { const m = {};
  for (const x of c) if (x.coin?.[0] === "#" && x.markPx != null) m[x.coin] = [+x.markPx, +(x.midPx == null || (+x.midPx === .5 && Math.abs(x.markPx - .5) > .05))];
  OC.mids = m; if (lastView === "outcomes") ocDraw(); }).catch(() => {}); }
function ocOpts(list, all) {   // filter + sort menus for the open tab
  const S = OC_SORT[OC.tab].filter(([k]) => k !== "gap" || (OC.J.g || []).some(g => g.bk));
  if (!S.some(([k]) => k === OC.s)) OC.s = S[0][0];
  $("oc-s").innerHTML = S.map(([k, t]) => `<option value="${k}"${k === OC.s ? " selected" : ""}>Sort: ${t}</option>`).join("");
  $("oc-l").hidden = !list; if (list) $("oc-l").innerHTML = `<option value="">${all}</option>` + list.map(x => `<option${x === OC.f ? " selected" : ""}>${esc(x)}</option>`).join("");
}
function ocDraw() {
  const J = OC.J, now = Date.now() / 1000, el = $("oc-x"), books = Object.keys(J.ob || {}).length > 0;
  if (OC.tab === "g") {
    const seen = {}, G = [];
    for (const g of J.g || []) { if (g.st < now - 5 * 3600) continue;   // the same game listed by two market makers: keep the busier one
      const k = g.lg + g.st + g.o.map(r => r[0].split(" ")[0]).sort().join(); if (seen[k] && seen[k].vol >= g.vol) continue; if (seen[k]) G.splice(G.indexOf(seen[k]), 1); seen[k] = g; G.push(g); }
    ocOpts([...new Set(G.map(g => g.lg))].sort(), "All leagues");
    const R = G.filter(g => !OC.f || g.lg === OC.f).map(g => { const p = g.o.map(r => ocP(r[1], r[2])), s = [...p].filter(x => x != null).sort((a, b) => b - a);
      return { g, p, st: g.st, lg: g.lg, vol: g.vol, fav: s[0] ?? 0, close: s.length > 1 ? s[0] - s[1] : 1,
        mv: Math.max(0, ...g.o.map((r, i) => r[3] > 0 && p[i] != null ? Math.abs(p[i] - r[3]) : 0)), gap: g.bk ? Math.max(...g.bk.map((b, i) => p[i] != null ? Math.abs(p[i] - b) : 0)) : null }; });
    const d = { st: 1, close: 1 }[OC.s] ? 1 : -1; R.sort((a, b) => ((a[OC.s] ?? -1e9) - (b[OC.s] ?? -1e9)) * d || a.st - b.st);
    const anyBk = R.some(r => r.g.bk);
    const thin = R.some(r => r.g.o.some(o => ocTh(o[1], o[4])));
    table(el, [{ t: "Start", f: r => (r.st < now ? `<span class="tag">Started</span>` : `<span style="white-space:nowrap">${ocWhen(r.st).replace(/ ET$/, "")}</span>`) + `<br><small class="sub">${esc(r.lg)}${r.g.stg && !/^(Regular Season|Match ?day \d+|MD \d+|Matchweek \d+)$/i.test(r.g.stg) ? " · " + esc(r.g.stg) : ""}</small>` },
      { t: "Outcome", f: r => ocSt(r.g.o.map((o, i) => (r.p[i] === r.fav ? "<b>" + esc(o[0]) + "</b>" : esc(o[0])))) }, { t: "Hyperliquid", r: 1, f: r => ocSt(r.p.map((p, i) => (ocTh(r.g.o[i][1], r.g.o[i][4]) ? '<small class="sub">thin</small> ' : "") + ocPct(p))) },
      { t: "24h change, pts", r: 1, f: r => ocSt(r.g.o.map((o, i) => o[3] > 0 && r.p[i] != null ? ocPts(r.p[i] - o[3]) : "–")) },
      ...(anyBk ? [{ t: "Sportsbooks", r: 1, f: r => r.g.bk ? ocSt(r.g.bk.map(ocPct)) : "–" }, { t: "Hyperliquid minus books, pts", r: 1, f: r => r.g.bk ? ocSt(r.g.bk.map((b, i) => r.p[i] != null ? ocPts(r.p[i] - b) : "–")) : "–" }] : []),
      { t: "24h volume", r: 1, f: r => r.vol ? hwUsd(r.vol) : "–" }], R, "No open games right now.");
    $("oc-n").textContent = "Times are U.S. Eastern. Chance = Hyperliquid's mark price for the outcome's share (the median of best bid, best ask and last trade), refreshed every 30 s." + (thin ? " \u201cThin\u201d = no usable order book right now, so that price may be old." : "") + " Soccer: win, draw and loss trade separately, so they can add up to a little more or less than 100%. Markets with low volume can be far off."
      + (books ? " Sportsbooks = the median chance across U.S. sportsbooks with their margin removed, from The Odds API, updated every few hours; must be 21+ to bet in most states." : "");
  } else if (OC.tab === "f") {
    const F = J.f || []; ocOpts(F.length > 1 ? F.map(f => f.lg) : null, "All competitions");
    const R = F.filter(f => !OC.f || f.lg === OC.f).flatMap(f => f.o.map(o => { const p = ocP(o[1], o[2]); return { lg: f.lg + (f.season ? ` ${f.season}` : ""), n: o[0], px: p, mv: o[3] > 0 && p != null ? p - o[3] : null }; }));
    R.sort((a, b) => OC.s === "mv" ? Math.abs(b.mv ?? 0) - Math.abs(a.mv ?? 0) : a.lg.localeCompare(b.lg) || (b.px ?? 0) - (a.px ?? 0));
    table(el, [{ t: "Competition", f: r => esc(r.lg) }, { t: "Team", f: r => esc(r.n) }, { t: "Chance to win", r: 1, f: r => ocPct(r.px) }, { t: "24h change, pts", r: 1, f: r => ocPts(r.mv) }], R, "No season markets open.");
    $("oc-n").textContent = "Only the teams Hyperliquid lists have their own market; the rest of the field shares one “other” market, so the listed chances add up to less than 100%. Volume, 24h: " + F.map(f => `${f.lg} ${hwUsd(f.vol)}`).join(", ") + ".";
  } else if (OC.tab === "fed") {
    const F = J.fed; ocOpts(null);
    if (!F) { table(el, [], [], "No Fed market open."); $("oc-n").textContent = ""; return; }
    const fut = F.fut ? { Cut: F.fut[0], "No change": F.fut[1], Hike: F.fut[2] } : {};
    const R = F.o.map(o => { const p = ocP(o[1], o[2]); return { n: o[0], px: p, mv: o[3] > 0 && p != null ? p - o[3] : null, fu: fut[o[0]] != null ? fut[o[0]] / 100 : null }; }).sort((a, b) => (b.px ?? 0) - (a.px ?? 0));
    table(el, [{ t: `Fed decision, ${esc(F.label)}`, f: r => esc(r.n) }, { t: "Hyperliquid", r: 1, f: r => ocPct(r.px) }, { t: "24h change, pts", r: 1, f: r => ocPts(r.mv) },
      { t: "Fed funds futures", r: 1, f: r => r.fu == null ? "–" : ocPct(r.fu) }, { t: "Hyperliquid minus futures, pts", r: 1, f: r => r.fu == null || r.px == null ? "–" : ocPts(r.px - r.fu) }], R);
    $("oc-n").innerHTML = `Decision on ${esc(F.d)}. Futures odds are worked out from 30-day fed funds futures and the New York Fed's rate (one size of move per meeting); see <a href="/market-expectations">What markets expect</a>.`;
  } else {
    const B = {}; for (const x of J.x || []) { if (x.t <= now || x.vol < 100 || ocTh(x.coin, x.th)) continue; const k = x.a + x.k + x.lvl + "@" + x.t; if (!B[k] || B[k].vol < x.vol) B[k] = x; }   // one market per question: the busiest; under $100 a day left out (empty books show stale prices)
    const X = Object.values(B); ocOpts([...new Set(X.map(x => x.a))].sort(), "All assets");
    const R = X.filter(x => !OC.f || x.a === OC.f).map(x => ({ ...x, px: ocP(x.coin, x.px) }));
    R.sort((a, b) => OC.s === "t" ? a.t - b.t : (b[OC.s] ?? 0) - (a[OC.s] ?? 0));
    const lv = v => "$" + v.toLocaleString("en-US", { maximumFractionDigits: v < 10 ? 4 : v < 1000 ? 2 : 0 });
    table(el, [{ t: "Asset", f: r => esc(r.a) }, { t: "Question", f: r => (r.k === "touch" ? `Touches ${lv(r.lvl)} before ` : `Above ${lv(r.lvl)} at `) + `<span style="white-space:nowrap">${ocWhen(r.t)}</span>` },
      { t: "Settles on", f: r => `<small class="sub">${esc(r.src || "–")}</small>` }, { t: "Chance of yes", r: 1, f: r => ocPct(r.px) }, { t: "Ends in", r: 1, f: r => hwDur((r.t - now) / 60) }, { t: "24h volume", r: 1, f: r => r.vol ? hwUsd(r.vol) : "–" }], R, "No crypto price markets open.");
    $("oc-n").textContent = "When several markets ask the same question, only the busiest is listed; markets without a usable order book or with under $100 of volume in 24 hours are left out, because their prices are often stale. Short markets are created all day; new ones appear with each update.";
  }
}

// ---------- top nav + routing: #crypto, #markets, #s/NVDA, #c/BTC ----------
function show(v) {
  lastView = v;
  const grp = { insiders: "invest", gov: "invest", now: "invest", react: "invest", flow: "invest", inst: "invest", politicians: "invest", leaders: "invest", sector: "markets", screener: "invest", stocks: "overview", markets: "markets", calendar: "markets", funds: "invest", index: "invest", crypto: "crypto", wallet: "crypto", outcomes: "crypto", together: "invest", check: "invest", evidence: "evidence", portfolio: "money" }[v];
  document.querySelectorAll("#nav .nv").forEach(b => b.classList.toggle("on", b.dataset.g === grp));
  if (v !== lastShown) { window.scrollTo({ top: 0 }); lastShown = v; }
  document.querySelectorAll(".view").forEach(el => el.classList.toggle("on", el.id === "view-" + v));
  if (v === "markets") { loadMarkets(); loadWEI(); drawCurve(); LQ.sub("heat", (D.heat || []).map(x => x[0]), drawHeat); }
  else if (v === "stocks") { const cap = {}; for (const r of (D.fscreen || [])) cap[r.s] = r.cap || 0;
    homeHeat(); LQ.sub("heat", [...(D.heat || []).map(x => x[0]).sort((a, b) => (cap[b] || 0) - (cap[a] || 0)).slice(0, 60), ...(C.coins || []).filter(c => PERP[c.symbol]).slice(0, 35).map(c => c.symbol + "-USD")], homeHeat); }
  else LQ.unsub("heat");
  if (v !== "inst") LQ.unsub("inst"); if (v !== "politicians") LQ.unsub("pol"); if (v !== "sector") LQ.unsub("sec");
  if (v === "crypto") { cxStart(); cxRef(); } else cxStop();
  setSkin(); viewHead(v); if (v !== "portfolio") wlChip();
  clearInterval(pfTimer);
  if (v === "portfolio") { wlRender(); pfRender(true); pfTimer = setInterval(() => { if (!document.hidden) pfRender(true); }, 60e3); }
}
let lastShown = null;
const VIEWS = ["screener", "stocks", "crypto", "funds", "index", "portfolio", "calendar", "markets", "inst", "politicians", "sector", "leaders", "evidence", "gov", "insiders", "options", "filings", "tester", "now", "react", "flow", "together", "check", "wallet", "outcomes", "about"];
const DETAIL = { inst: instShow, politicians: polShow, sector: secShow, leaders: ldShow, gov: govShow, options: optShow, filings: filShow, tester: rtShow, now: a => flShow("now", a), react: a => flShow("react", a), flow: a => flShow("flow", a), together: a => tgShow("together", a), check: a => tgShow("check", a), wallet: hwShow, outcomes: ocShow, insiders: insShow, evidence: evShow, screener: scrShow };
// Real addresses for the main views (served by functions/_page.js, so they can be shared, bookmarked and found by search engines).
const PATHS = { portfolio: "/portfolio", "portfolio/wl": "/watchlist", sector: "/sectors", leaders: "/leaderboards", "markets/wei": "/world-markets", markets: "/world-markets", "filings/ipo": "/ipo-calendar", "filings/ev": "/8-k-filings", filings: "/activist-stakes", options: "/options-activity", tester: "/strategy-tester", now: "/signals-now", react: "/earnings-reactions", "flow/lag": "/disclosure-delays", flow: "/public-flow", together: "/moving-together", check: "/data-check", "screener/oversold": "/oversold-stocks", insiders: "/insider-buying", politicians: "/congress-trades", inst: "/institutions", gov: "/government-contractors", evidence: "/signal-scorecard", calendar: "/earnings-calendar", "calendar/expect": "/market-expectations",
  crypto: "/crypto", wallet: "/hyperliquid-wallet-tracker", outcomes: "/hyperliquid-outcomes", "markets/heat": "/heatmap", index: "/index-funds", funds: "/etf-screener", screener: "/stock-screener", about: "/about" };
const pathRoute = p => { p = p.replace(/\/+$/, "") || "/"; const s = p.match(/^\/stock\/([^/]+)$/); if (s) return "s/" + s[1];
  const w = p.match(/^\/hyperliquid-wallet-tracker\/(0x[0-9a-fA-F]{40})$/); if (w) return "wallet/" + w[1].toLowerCase();
  const d = p.match(/^\/(congress-trades|institutions)\/([a-z0-9-]+)$/); if (d) return (d[1] === "institutions" ? "inst/" : "politicians/") + d[2];
  return p === "/" ? "" : Object.keys(PATHS).find(k => PATHS[k] === p) ?? null; };
const routePath = h => { const [v, a] = h.split("/"); return PATHS[h] || (v === "wallet" && /^0x[0-9a-fA-F]{40}$/.test(a || "") ? PATHS.wallet + "/" + a.toLowerCase() : v === "c" && a ? "/stock/" + encodeURIComponent(a.toUpperCase()) + "-USD" : v === "s" && a ? "/stock/" + encodeURIComponent(a.toUpperCase()) : /^(politicians|inst)$/.test(v) && /^[a-z0-9-]+$/.test(a || "") ? PATHS[v] + "/" + a : PATHS[v] || "/"); };
const PAGE_ROUTE = document.querySelector('meta[name="cc-route"]')?.content;   // the view this address was opened for
const SEO_ROUTE = PAGE_ROUTE ?? decodeURIComponent(pathRoute(location.pathname) ?? "");
{ const x = $("seo"); if (x) { if (x.hasAttribute("data-home")) x.remove();   // the app shows the same facts on the home page
  else { if (/^s\//.test(SEO_ROUTE)) document.querySelector("#page .pg").append(x); else document.querySelector("footer.foot").before(x); x.classList.add("in"); } } }
// plain clicks on our own addresses switch the view without a page load; Ctrl/middle click opens the real page
document.addEventListener("click", e => { const a = e.target.closest('a[href^="/"]'); if (!a || e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || a.target) return;
  const u = new URL(a.href), r = pathRoute(u.pathname) == null ? null : decodeURIComponent(u.hash.slice(1)) || pathRoute(u.pathname); if (r == null) return; e.preventDefault(); closeMenus(); setNav(false);
  if (location.hash.slice(1) === r) route(); else location.hash = r; });
function route() {
  const h = decodeURIComponent(location.hash.slice(1)), np = routePath(h); lastRoute = h;
  if (location.protocol.startsWith("http") && location.hostname !== "localhost" && np !== location.pathname) history.replaceState(null, "", np + location.hash);
  if ($("seo")) $("seo").hidden = h !== SEO_ROUTE;
  const m = h.match(/^([sc])\/([^/]+)(?:\/(\w+)(?:\/(.+))?)?$/);
  if (m && !mcDone && (m[1] === "c" || /-USD[CT]?$/i.test(m[2])) && !Object.hasOwn(allCoins, m[2].replace(/-USD[CT]?$/i, "").toUpperCase())) { moreCoins().then(route); return; }   // a smaller coin: its details come first
  if (m && m[1] === "s" && /-USD[CT]?$/i.test(m[2]) && isCoinSym(m[2].replace(/-USD[CT]?$/i, "").toUpperCase())) { m[1] = "c"; m[2] = m[2].replace(/-USD[CT]?$/i, ""); }   // coins have their own page, not a company page
  if (m) { let t = m[2].toUpperCase(); if (m[1] === "c" && !isCoinSym(t) && /^K./.test(t) && isCoinSym(t.slice(1))) t = t.slice(1);   // Hyperliquid's kPEPE is listed here as PEPE (price per coin)
    if (CH.label !== t || !$("page").classList.contains("on")) openPage(m[1], t); if (m[3]) pgFocus(m[3], m[4]); return; }
  closePage();
  const [v, sec] = h.split("/");
  if (VHEAD[v] && v !== "stocks") setTitle(VHEAD[v][0] + " · Capital Circuit");
  if (v === "backtest") { location.replace("#evidence"); return; }   // removed page: old links land on the scorecard
  show(VIEWS.includes(v) ? v : "stocks");
  if (DETAIL[v]) { DETAIL[v](h.slice(v.length + 1) || ""); return; }
  if (sec) setTimeout(() => document.getElementById(`${v}-${sec}`)?.scrollIntoView({ behavior: "smooth", block: "start" }), 120);
}
// dropdown menus. Mouse: hover opens after a short pause, sliding to the next tab swaps menus without fading, leaving closes after a
// grace period; a click keeps the menu open (it never closes the one hover just opened). Touch: tap toggles. Keyboard: arrows + Esc.
let ddOpenT = 0, ddCloseT = 0, ddPinned = null;
const closeMenus = (except) => { clearTimeout(ddOpenT); clearTimeout(ddCloseT); if (ddPinned !== except) ddPinned = null;
  document.querySelectorAll(".dd.open").forEach(dd => { if (dd !== except) { dd.classList.remove("open"); dd.querySelector("button").setAttribute("aria-expanded", "false"); } }); };
document.querySelectorAll(".dd").forEach(dd => {
  const b = dd.querySelector("button"), items = [...dd.querySelectorAll(".menu a")], isOpen = () => dd.classList.contains("open");
  const set = o => { const swap = o && !!document.querySelector(".dd.open"); $("nav").classList.toggle("swap", swap); closeMenus(dd); if (!o) ddPinned = null;
    dd.classList.toggle("open", o); b.setAttribute("aria-expanded", String(o)); };
  let viaMouse = false;
  b.addEventListener("pointerdown", e => { viaMouse = e.pointerType === "mouse"; });
  b.addEventListener("click", e => { e.stopPropagation(); const key = e.detail === 0, mouse = viaMouse && !key;
    if (isOpen() && !(mouse && ddPinned !== dd)) return set(false);
    set(true); ddPinned = dd; if (key) items[0].focus(); });
  b.addEventListener("keydown", e => { if (e.key === "ArrowDown") { e.preventDefault(); set(true); items[0].focus(); } });
  dd.addEventListener("pointerenter", e => { if (e.pointerType !== "mouse") return; clearTimeout(ddCloseT); clearTimeout(ddOpenT); if (!isOpen()) ddOpenT = setTimeout(() => set(true), 80); });
  dd.addEventListener("pointerleave", e => { if (e.pointerType !== "mouse") return; clearTimeout(ddOpenT); if (ddPinned !== dd) { clearTimeout(ddCloseT); ddCloseT = setTimeout(() => closeMenus(), 300); } });
  dd.querySelector(".menu").addEventListener("keydown", e => {
    const i = items.indexOf(document.activeElement);
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); items[(i + (e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length].focus(); }
    if (e.key === "Escape") { set(false); b.focus(); }
  });
});
document.addEventListener("click", () => closeMenus());
// phone header: the menu button opens the full menu, the search button opens the search row
const setNav = o => { document.body.classList.toggle("nav-open", o); $("tb-menu").setAttribute("aria-expanded", String(o)); if (o) setSrch(false); };
const setSrch = o => { document.body.classList.toggle("srch-open", o); $("tb-search").setAttribute("aria-expanded", String(o)); };
$("tb-menu").addEventListener("click", e => { e.stopPropagation(); setNav(!document.body.classList.contains("nav-open")); });
$("tb-search").addEventListener("click", e => { e.stopPropagation(); const o = !document.body.classList.contains("srch-open"); setNav(false); setSrch(o); if (o) $("q").focus(); });
document.addEventListener("click", e => { if (!e.target.closest("#nav")) setNav(false); });
window.addEventListener("hashchange", () => { setNav(false); setSrch(false); });
document.addEventListener("keydown", e => { if (e.key === "Escape") closeMenus(); });
// any in-page link to the current hash still navigates (e.g. clicking "Calendar" while on #calendar scrolls back to it)
document.addEventListener("click", e => { const a = e.target.closest('a[href^="#"]'); if (!a) return; closeMenus();
  if (a.getAttribute("href") === location.hash || (a.getAttribute("href") === "#" && !location.hash)) { e.preventDefault(); route(); } });
window.addEventListener("hashchange", route);
window.addEventListener("popstate", () => setTimeout(() => { if (curRoute() !== lastRoute) route(); }, 0));   // Back/Forward between different addresses fires no hashchange
{ // crawlable URLs: /stock/AAPL opens the AAPL page; /?q=apple runs a search (used by Google's sitelinks search box)
  const m = location.pathname.match(/^\/stock\/([^/]+)\/?$/), q = new URLSearchParams(location.search).get("q");
  if (m && !location.hash) history.replaceState(null, "", location.pathname + "#s/" + m[1]);
  else if (PAGE_ROUTE == null && !location.hash && pathRoute(location.pathname)) history.replaceState(null, "", location.pathname + "#" + pathRoute(location.pathname));   // served without its own text for a moment
  else if (PAGE_ROUTE && !location.hash) { const pr = pathRoute(location.pathname); history.replaceState(null, "", location.pathname + "#" + (pr && pr.startsWith(PAGE_ROUTE + "/") ? pr : PAGE_ROUTE)); }
  else if (q && !location.hash) { history.replaceState(null, "", "/");
    setTimeout(() => { $("q").value = q.slice(0, 60); $("q").focus(); $("q").dispatchEvent(new Event("input")); }, 50); }
}
firstRoute = curRoute();
let rsz; window.addEventListener("resize", () => { clearTimeout(rsz); rsz = setTimeout(() => { if (CH.sym && $("page").classList.contains("on")) loadChart(); }, 250); });
route();
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
