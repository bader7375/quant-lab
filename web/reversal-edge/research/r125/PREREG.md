# Round 125 plan: the January rebound in older years (written and pushed on 25 December 2026, before any run)

**Why.** Round 123 passed its exam, but it stands on 21 turns of the year (2005/06 to 2025/26). The user may put money into it once a year, so one question matters most: how bad can it get? Yahoo still has prices of 25 to 121 such funds for the years
before. Their daily worths only begin between 1998 and 2005, so round 123's own measure (the gap between price and worth) cannot be computed there. This round uses a stand-in that needs prices only.

**What has been seen.** I counted the funds per year and looked at the quality of the prices (`flat days, missing opens`). I have not looked at any result before 2001. Round 114 used prices of 2001-2004 for another question (its practice years). The studies behind round 123 saw the
1990s and found the effect in municipal funds, so this is not a test of a new idea. It is a test of *this rule's* size and risk in years it was not made for.

**The stand-in rule, fixed now.**
- Funds: round 114's list, types bond, municipal bond, preferred share. Usable on the evening: at least 240 closes in the last 250 sessions, price of 2 dollars or more, traded on at least 80% of the last 60 sessions.
- Evening: the close of the fifth-last New York session of the year. Only funds whose price is lower than at the last close of the year before.
- Of these, the ones furthest below their own average close of the last 250 sessions, in units of their own swing (the measure of round 123, addendum C). As many as 30% of the usable funds, at least 8, at most 40. Equal parts.
- Bought at the **close** of the next session, sold at the **close** of the first session of February (half of the old opening prices are copies of the day before). Payouts counted; a day's payout above 10% of the price is taken as a data error and left out. Costs 0.4% a round trip. In the 1990s prices moved in steps of an eighth of a dollar, so real costs were higher: 0.8% and 1.2% are shown too.

**Step 1, years already open (2005/06 to 2025/26).** Is the stand-in a fair copy? It must make at least 60% of what the real rule made (+3.68% a turn on average, so +2.2% or more). If not, the old years say nothing about the rule: the round ends there and they are not computed.

**Step 2, once: the 16 turns from 1989/90 to 2004/05.**
1. Average +1.0% or more after 0.4% costs, and above 0 in at least 11 of 16.
2. It is the calendar: better than the same choice on the fifth-last session of the other eleven months (price lower than 247 sessions earlier, sold at the close of the first session after the next month's end), difference with t 2 or more.
3. After costs and after what short government bills paid in the same weeks: above 0 on average with t 2 or more.

Reported whatever comes: each turn, the worst turn and the deepest point on the way over all 37 turns; the eleven turns before 2001 on their own; all usable funds instead of the chosen ones; without payouts; one day later; by type.

**What follows from it.** Round 123's exam stands as it is; nothing in its rule changes. If a line fails here, the January page and the report say so plainly. If all hold, they say that too, with the worst turn of all 37.

**Known weakness.** Yahoo has only funds that still exist or closed lately. The others (most of them were merged into sister funds at full worth) are missing. That can lift all months of the old years a little; line 2 compares months inside the same list, so it is the fairest of the three.

My guess: 4 in 5 that step 1 holds, 3 in 4 that lines 1 and 2 hold, 1 in 2 for line 3 (bills paid a lot in the 1990s).

## Addendum A (written and pushed after the check on the known years, before the old years were opened)
The first run on the known years (`known125_first.out`) held one wrong price. The fund DHY put ten shares together on 2 January 2026 and Yahoo did not carry that back: +903% in one day, so the turn 2025/26 showed +23.5% instead of about +1%. Round 114's reader repairs such things with the help of the worths; this round's reader had no repair. Added now, by rule:
- A one-day move of a close by a factor of 1.7 or more is no market move for these funds (one exception checked by hand in round 114: PFD on 13 October 2008). Back within two sessions: a wrong print, left out. Near a whole ratio: a split, the days before are put on the new footing, and so are the payouts.
- In the old years the rule finds nothing to repair. One move beyond 25% is left (SBI on 28 February 1992, its first month; it cannot reach any turn).
- DHY is left out of the old years, because its payouts there are in the units of 2026, ten times too large.
- Looking at payouts I saw that Yahoo has far fewer of them in the old years (4 to 5 a year and fund, against 12 now). So the old years' results are rather too low. The line "without payouts" shows the floor. The rule and the lines stay as they are.

## Addendum B (after the old years were opened; a flaw in the script, not in the rule)
In two of the 16 old turns (1991/92 and 1995/96) no fund had fallen in the year, so nothing was bought. The script then had no dates for what bills paid and printed "nan" for line 3 (`old125_first.out`). Repaired the strict way: such a turn counts as 0% for the pot while bills are counted for the same weeks. Lines 1 and 2 are not touched by it.
