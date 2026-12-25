# Round 130 plan: the January rebound in single US shares, plain and learned (written 25 December 2026, before any number)

**Why.** Round 123's January rebound works in income funds because American savers sell their losers in December to lower the tax bill. The same reason holds for single shares. If it works there too, there would be more to buy in the same five weeks. The literature calls it the January effect; it was strong before 1990 and is said to have faded, so I expect little.

**Data.** The US shares on my disk (about 4,000 files from Yahoo: my lists of rounds 107 and 111). **Weakness:** companies that no longer trade are missing, which makes every "fallen share" look better than it was. So a January number alone proves nothing here. The judge is the *difference* between January and the same choice in the other eleven months, which carry the same weakness, and the difference to the average share of the list on the same evening.
The years 1962-1970 stay closed.

**Who can be chosen,** on the evening of the fifth-last session of a month: 250 sessions of history, no one-day move above 60% in the last 250 sessions, middle daily trading of 60 sessions at least $2m (*wide list*) or $20m (*big list*), both in dollars of today (lowered by 5% a year going back). The price level itself is not used, neither here nor as a fact: Yahoo rewrites old prices after later share splits, so an old price level knows the future.

**Rules.** Buy at the next open, sell at the first open after the end of the next month (December's evening: first open of February). 0.4% costs a round trip. 40 shares, 2.5% each.
- **L, plain:** price lower than at the last close 250 sessions earlier (for December: about a year); of these the 40 with the deepest fall over that time.
- **M, learned:** trees (LightGBM) and a straight line, average of the two orders, taught only by the December evenings of earlier years, from 25 facts of the evening: returns over 5, 20, 60, 120, 250 and 500 sessions; distance from the highest and lowest price of 250 sessions; place of the price among all closes of the year weighted by volume (how many holders sit on a loss); swing of 20, 60 and 250 sessions;
  stretch from the 20- and 100-day average; money traded, its change in December against the year, and in the last week; share of falling days; largest one-day fall and rise of 60 sessions; the share's own result in the last January; sector-free beta to the average share; the market's return of 20 and 250 sessions; how many shares of the list are down for the year. The 40 with the highest score.
  First lesson year 1980. Target: place of the result among all shares of that evening.

**Step 1, only turns up to January 2019.** Judged on the 15 turns 2004/05 to 2018/19, for L and M on both lists (4 versions, all reported):
(a) average after costs 3% or more, above 0 in at least 10 of 15; (b) over the average share of the list the January result is better than the same choice made in the other eleven months by 1.5 points or more, t 2 or more (for M: a second score taught in the same way by the other months' evenings chooses there); (c) no turn worse than -15%.
If no version holds all three, the round ends and the turns 2019/20 to 2025/26 are not computed. If one holds, the best of them (highest t of (b)) goes to
**step 2, once, the 7 turns 2019/20 to 2025/26:** 1. average 2% or more after costs, at least 5 of 7 above 0; 2. better than the average share by 1.5 points or more; 3. better than 95% of 200 random choices of 40 fallen shares; 4. above 0 at 0.8% costs and a day late; 5. all turns from 2004/05: January against other months t 2 or more.

My guess: 1 in 5 to reach step 2, 1 in 12 to pass.
