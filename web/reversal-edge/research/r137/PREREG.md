# Round 137 plan: does selling puts and calls with the forecast earn money? (written and pushed on 25 December 2026, before any option price was read for it)

**The request.** "Here i could sell puts and sell calls. Volatility is predictable thing. So make stratey that works based on this concept."
Round 136 showed that the size of a share's moves can be forecast. That alone earns nothing: the price of an option already holds the market's own forecast. Money is made only when the buyer pays more than the promise costs on average. This round asks that, with real option prices.

Words: *put sold* = you promise to buy the share at the floor price until a date, and you are paid for the promise today. *Call sold* = you promise to deliver the share at the ceiling price. *Bid* = the price a buyer really pays now (a seller gets the bid, not the middle). *Fair price* = what the promise cost on average by the forecast of round 136 (the mean of how far shares ended beyond the level). *Paid against fair* = bid divided by fair price.

## What was already seen
In 2011-19 the five US shares with an index of their option prices were charged for more swing than came (Apple 28 against 25, Amazon 32 against 29, Goldman 28 against 24, IBM 22 against 19). That selling puts on the S&P 500 made less than owning it, with smaller falls, is published. Nothing after 2019 and no price of a single option was looked at.
The forecast of round 136 is used as it stands (formula A, repaired tail table, each year by the formula taught on earlier years, each quarter by the table made of earlier quarters).

## Part A: the five shares with an index of their option prices (Cboe's indices of Apple, Amazon, Alphabet, Goldman Sachs, IBM; daily since 2011)
A1. *The market charges more than comes:* the mean of ln(swing charged / swing that came in the next 21 sessions). Holds if above 0 in 2020-26 for at least four of the five and together with t of 2 or more, and above 0 together in 2023-26.
A2. *The forecast knows something the option price does not:* every fifth evening each share is placed by (swing charged / swing forecast) among its own last 52 such evenings. Holds if the upper third is followed by a higher ln(charged / came) than the lower third, with t of 2 or more in 2020-26, and above 0 in 2023-26. 2011-19 is shown beside it.
A3. For information: the index of selling puts on the S&P 500 against owning it (growth a year, worst fall) in 2007-12, 2013-19, 2020-26, 2023-26.

## Part B: real option prices of single shares
Source: DoltHub, "post-no-preference/options" (end-of-day bid and ask, from February 2019; licence CC BY-SA 4.0), if the person allows the address. Companies that died since are in it as of their time; their share prices come from the same author's table "stocks". 2019 is used only to test the machinery, never to choose.
**One version, fixed now. No choice will be made on the results.**
- *When:* every second week, on the last evening of the week with quotes.
- *Which shares:* the busy list of round 136 (200), with quotes that evening.
- *Which option:* the end date nearest to 30 days away (20 to 45), the put nearest to 10% below the close (8 to 12).
- *Left out:* a report of results more likely than not before the end; a promise below 85 of 100; a bid below 0.10 dollar; a gap between bid and ask above 30% of their middle.
- *Order:* paid against fair, from the bid of that evening. **The 20 best with at least 1.0 are sold, at the bid of the next evening with quotes** (so a day late by design), each with the same money set aside (the floor price). If fewer pass, fewer are sold and the rest of the money waits and earns nothing.
- *End:* held to the last day and settled at the close of the share. Cost 0.65 dollar a contract of 100 shares.
- *Calls:* the same with 10% above, only as a call on shares one owns ("covered"): judged is what the sold call adds to owning the share.

**The lines, for puts** (2020-26, with the check on 2023-26; t over the rounds, overlap allowed for):
1. *It earns:* the mean of a round, after costs, on the money set aside, is above 0 with t of 2 or more; above 0 in 2023-26.
2. *The forecast helps:* the 20 make more than all shares that passed the quote rules, sold the same way: t of 2 or more; above 0 in 2023-26.
3. *Low risk:* the account that has all its money set aside for such puts has a worst fall of no more than half that of owning the same 20 shares over the same days, and not deeper than that of the S&P 500.
4. *It survives:* a further evening late, double cost, and the bid less a quarter of the gap: still above 0 in both windows.
5. *Neighbours:* 7% and 15% below, 14 and 50 days: above 0 in 2020-26 in at least three of the four.
**For calls:** 1c the call sold adds more than 0 with t of 2 or more (above 0 in 2023-26); 2c more than calls on all shares.
For information: the 20 with the highest option price in swings, the 20 safest by the forecast, the 20 picked at random (100 draws), the worst ten rounds, results by year, results by groups of paid against fair (does more pay mean more profit?), rounds with a report inside, how often the floor held against the promise.

**If lines 1 to 4 hold for puts** the page may call it a tested strategy (on paper, with a forward record). **If line 1 or 4 fails** the page says plainly that selling did not pay after costs, and the class stays what it is: a tool that shows how far shares are likely to move and whether a price is fair. If only line 2 fails, the page says that the picking added nothing.
Whatever comes: nothing is traded, no scheduled task changes, and the Saudi and US 200 sides stay as they are. A sold call on a share one does not own has no limit to its loss; the page will never propose it without saying so.

My guess before looking: A1 eight in ten, A2 one in two; line 1 six in ten (the years were good for shares), line 2 four in ten, line 3 six in ten, all of 1 to 4 one in four.

---

## Details of part B, fixed on 25 December 2026 at 16:25 UTC (before any result of 2020-26 was worked out)
The person allowed the address, and the whole table was taken once with the site's own download (option_chain, ohlcv, split, dividend). Seen so far: the test year 2019, and for 2020-23 only counts (how many contracts there are, how often one is quoted again). The plan above stays; this only says how its words are read.

1. *Which day a quote belongs to* was found from the quotes themselves: a call minus a put at the same strike gives the share price. On every evening the quotes fit the close of the same day (on a holiday: of the last session). So a list is made after a week's last close and sold at the bid of the next session with quotes, mostly Monday's close.
2. *Rounds:* every second week from the week of 8 February 2019 on. 2019 was stored once a week, so "the next evening" was a week later there; it is a test of the machine only.
3. *Shares:* my list and the companies that are gone since (about 3 of 100 cases: Twitter, Activision, Pioneer, Xilinx, SVB ...), matched by their daily moves year by year, because names are given away again. Their days of results are not known to me: the formula treats them so, and they are not left out for it.
4. *Fit:* a share is left out that evening if its calls and puts point to a price more than 3% away from its close.
5. *The contract:* first the end date nearest to 30 days (ties: the earlier), then the strike nearest to 10% (ties: the farther).
6. *The sale.* The source keeps a changing choice of end dates and strikes: only about half of the chosen contracts are quoted again on the next evening. Then the nearest one of the same share is sold, as a person would: end date at most 7 days away (the same one first), strike at most 3% away, at its own real bid, with its own strike and end. Nothing is estimated. If nothing is that near, or there are no quotes for more than 8 days, nothing is sold. As a price for this freedom, line 4 gets a fourth hurdle: *the very same contract only* must also stay above 0 in both windows.
7. *A round* is the sum of its results divided by 20: money without a contract earns nothing. t with four rounds of overlap.
8. *Line 2* compares the mean contract of the 20 with the mean contract of all shares that passed the quote rules (bid of 0.10 or more, gap of 30% or less), reports and low promises included.
9. *Line 3:* each round sets aside half of what the account is worth, or what is free. Open puts are marked every day with the option formula at the swing charged on the evening of the sale, raised when the fear index rises. The shares beside it: the same money in the same shares, bought at the close of the sale and sold on the last day, dividends included, no costs. S&P 500 with dividends.
10. *Neighbours:* 7% (5 to 9), 15% (13 to 17), 14 days (8 to 19), 50 days (46 to 70); everything else the same.
11. *Splits and spin-offs* change strike and price alike. *Shares that stopped trading:* a takeover ends at the last price; banks closed by the regulator (SVB, Signature, First Republic) end at zero.
12. *What 2019 showed* (test of the machine, 24 rounds): the 20 puts +0.13 of 100 set aside a round (t 1.4), all +0.13; calls -0.14. A made-up market gave back the profit that was put in. Nothing was changed because of it.

### One repair of the data before the exam (25 December 2026, 16:50 UTC; still no result of 2020-26 worked out)
When the last years had arrived, the check of point 1 showed 84 evenings (6 in October to December 2025, 78 in February to October 2026) whose quotes fit no close: they lie between two closes, so they were taken during the day (error above 0.65 of 100 and the second-best session less than twice as far). In 2019 to September 2025 there is none.
- On such an evening the share price comes from the quotes themselves (a call minus a put, as in point 1), for the distance of the strike, the fair price and the swing charged. The 3% rule of point 4 becomes 15% there, as a guard against a wrong name only.
- Nothing else changes: the bids stay the real ones, the sale is always on a later evening than the list, the settlement is the close.
- It touches the list of 11 of the 182 rounds and the sale of 4.
