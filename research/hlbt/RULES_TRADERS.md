# What do the good traders do? Rules fixed before their trades were downloaded (2026-12-26)
Accounts: the random, stratified sample of 800 (losers and emptied accounts included), weighted back to all accounts with $20M+ lifetime volume. Fills since May 30 2026.
1. **Skill or luck:** rank accounts on the first part of their history (profit per dollar of volume, steadiness = average / spread of weekly profit, plain profit), then look only at what came after. Skill = the top fifth beats the rest later with p <= 0.05.
2. **Type:** maker share (orders that waited), trades a day, median holding time, coins, long share. Which types stay profitable?
3. **Trades:** a trade runs from flat to flat. For each: entry conditions known at that moment (coin's 4 h / 24 h / 7 day move, distance from its 7-day average and 30-day high, volatility, volume against normal, BTC trend, hour),
   added while losing or while winning, first cut, holding time, best and worst point, result against BTC and against the same coin at random times.
4. **Difference:** skilled accounts (picked on May 30 - Sep 15) against everyone else, on trades from Sep 16. A habit counts only if it separates them in BOTH parts.
5. **Strategy:** at most three rule sets built from the habits found on trades before Sep 16, tested on all liquid coins by the engine in RULES.md, judged on Sep 16 - Dec 25, and added to the luck bar. Passing = paper trade.
