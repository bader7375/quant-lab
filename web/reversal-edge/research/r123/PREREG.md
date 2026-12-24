# Round 123 plan: the turn of the year in income funds (written and pushed on 24 December 2026, before the run)

**Why.** American investors sell losing holdings in December to lower their tax bill. Two studies found that this pushes the prices of municipal-bond closed-end funds below what they own, and that the price comes back in January while the bonds inside do nothing special: Starks, Yong and Zheng,
Journal of Finance 2006 (years up to 2000), and Carrion and Zhang, Journal of Financial Research 2024 (19 more years; stronger lately). Neither tests a trade after costs. It is a reversal with a reason, and the next window opens on Monday 28 December. Round 114's prices and worths are used.

**The rule, fixed now, nothing tuned.**
- Evening of the signal: the close of the fifth-last New York session of the year (this year 24 December). Buy at the next open.
- Which funds: closed-end funds of the types bond, municipal bond and preferred share, usable by round 114's rules, whose **price** is lower than at the last close of the year before (only those can be sold at a tax loss). Of these, the 40 whose gap (price against worth) is furthest below its own usual
  level of the last 250 sessions. 2.5% of the pot each; with fewer than 40 funds the rest stays idle.
- Sell at the first open of February. Costs 0.4% a round trip.
- *Gap part*: the change of price against worth between the two evenings. That is what the idea promises; the rest is what bonds did.

**Step 1, the 14 turns from 2005/06 to 2018/19 only.** (a) the average turn makes 1.0% or more on the money placed after costs, and at least 10 of 14 are above 0; (b) the gap part is 0.5 points or more on average with t 2 or more; (c) it is the calendar: the same choice on the fifth-last session of the
other eleven months (price lower than 247 sessions earlier, sold at the first open after the next month's end) closes less gap, difference with t 2 or more. One fails: the round ends and the later turns are not computed.

**Step 2, once, the 7 turns from 2019/20 to 2025/26.** 1. average 1.0% or more after costs, at least 5 of 7 above 0; 2. gap part 0.5 points or more on average, above 0 in at least 5 of 7; 3. better than 95% of 200 random choices (40 funds of the same types on the same evenings); 4. above 0 at 0.8% costs and a day
late together; 5. all 21 turns: after costs and after what bills paid, t 2 or more; 6. put into the idle money of the Rebound 100 pot (x1.5) in the careful account of round 115, growth is higher and the worst fall not more than 1 point deeper, in 2013-19 and in 2020-26. All hold: proposed on paper, never started without the user's yes.

**Neighbours, reported, not chosen from:** signal on the 10th-last, 3rd-last or last session of the year; 20 or 80 funds; without the "price has fallen" condition; chosen by round 114's learned score; sold in the middle of January or at the end of February.

**What I already know.** These prices are open: round 114 used them up to 23 December 2026, and I once printed the results of that book by month of purchase. I have not looked at this rule or at the average fund in January. The two studies saw the years up to about 2019.
It is the eleventh question of the night, so one lucky yes among them would not be strange. That is why there are six lines.

My guess: 1 in 2 to reach step 2, 1 in 3 to pass.

## Addendum (written and pushed before the 7 late turns were computed)
Step 1 holds: 14 turns, +4.38% on average after costs, above 0 in 11 of 14, gap part +2.97 points (t 3.1), 2.68 points more than the same choice in the other months (t 2.7) (`design123.out`). The exam script `exam123.py` was tried on closed years only (with 2012/13-2018/19 in the place of the exam).
What I saw there and what stays: line 6 will be tight, because January 2016 cost the pot 8% on the way; the lines, the rule and the script are not changed. "Data cut on the evening of the signal gives the same funds" is checked as well.

## Addendum B: harder questions (written and pushed after the exam, before these runs)
The exam: all six lines hold (`exam123.out`). Now a second market and a simpler way to do it. Fixed before running:
- **B1, second market.** The same rule and dates for the closed-end funds that hold **shares** (every other type in round 114's list). Holds if the gap part is above 0 with t 2 or more over all 21 turns and above 0 on average in the last 7.
- **B2, the lazy version.** One or two orders instead of 40: funds that themselves hold closed-end funds, PCEF (income funds, since 2010) and XMPT (municipal funds, since 2011), half each, same evenings, 0.2% a side. Holds if the last 7 turns make 1.0% or more on average after costs and at least 5 of 7 are above 0.
- Information only: by type of fund, 30% tax on payouts, orders at the close, costs of 1.2%, without the two best turns, starting gap against result, one turn checked by hand against the raw files.

## Addendum C: a third market, and the rule as it can be followed (written and pushed after addendum B's run, before this run)
B1 and B2 hold (`harder123.out`). Two last checks, then no more questions to this idea:
- **C1, third market.** The preferred shares and small bonds of round 117 (no fund, no worth inside; also held by private savers). Same evenings, price lower than at the last close of the year before, the 40 furthest below their own average price of the last 250 sessions (in units of their own swing), sold at the first
  open of February, 0.4% costs. Holds if the average of all turns is above the same choice in the other eleven months with t 2 or more, and the last 7 turns make 1.0% or more on average.
- **C2, worths one day old.** The worth of the evening is often published only the next morning. The same rule with the gaps of the session before. Holds if the result differs by less than 0.3 points a turn in both periods.
