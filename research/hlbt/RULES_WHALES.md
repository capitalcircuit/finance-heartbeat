# Whale shorts: rules fixed before any of these accounts' trades were downloaded (2026-12-26)

**Questions.** 1. Are the most profitable short sellers consistently better at shorting than the average trader? 2. Does following their shorts make money after costs?

**Accounts.** The stratified random sample of 800 accounts from `research/hl_fair_fetch.py` (all accounts with $20M+ lifetime volume, whatever their profit is today, emptied ones included), weighted back
to the full pool. Fills since May 30 2026 (hourly prices go back no further). Accounts too fast to follow (2,000 fills in under 3 days) are counted and left out. TWAP orders are missing from fills, so shorts
whose fills do not connect are dropped. The wallets of `hl_sharp` (all up $1M+ today, so picked by looking back) are only a second, flattering look and are labelled so.

**Question 1.** Per account, shorts only: net result (closed PnL on shorts minus fees) and result per dollar shorted. Formation May 30 - Sep 15, evaluation Sep 16 - Dec 25; 5+ closed shorts in each.
Compared in the evaluation period: top fifth by formation short profit, all others, bottom fifth. Also each short against shorting the same coin at the same size on any day of the period (removes the falling market).
**Yes** = top fifth beats the others per dollar shorted, rank correlation above 0, both with p <= 0.05 (accounts shuffled), and still ahead after removing the market. Anything less = not shown.

**Question 2.** Signal: an eligible account adds $500K+ net to a short in one coin within 4 hours. Eligible, using only earlier fills: 5+ closed shorts, short-only net profit above 0 over the past 90 days and in the top
third of accounts at that time. Follow at the next hour's open, out after 3 days; costs and engine as in RULES.md (0.095% a side, real funding, 20 slots, one position per coin).
Variants, all counted and reported: $250K / $1M; 2 and 3 different accounts within 24 h; 1, 4 and 24 h late; hold 1 / 7 days; targets and stops 5/8, 10/10; leave when the account has covered half; market-neutral (BTC long of equal size).
Controls: random shorts in the same coins; shorts of the same size by accounts that are NOT eligible.
Choice on Jul 15 - Sep 30, judged on Oct 1 - Dec 25. **Pass** = above 0 after costs in both, still above 0 with stress costs and one hour late, better than both controls, and a 90% bootstrap interval that excludes 0.
Either way, live paper trading must agree before any money is used.
