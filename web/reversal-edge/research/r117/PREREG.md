# Round 117 plan: the twins (written and pushed on 24 December 2026, before any run)

**The idea in plain words.** Large US companies have several papers on the stock exchange that pay a fixed amount every quarter: preferred shares and small bonds, usually sold at $25. Bank of America alone has about fifteen. They are
like twins: same company, almost the same promise. Households and index funds trade them, thinly. When somebody sells one of them in a hurry it falls and its twins do not. Later the difference tends to close. It is the same kind of
reversal as the discount rebound of round 114: there is something solid to compare the price with, here the price of the twins.

**Words.** *Twins*: other papers of the same company. *Look-alikes*: the eight papers, of any company, that moved most like this one over the past year. *Gap*: how much more this paper fell than its twins or look-alikes, in units of its normal swing.

**Why I look here.** The user, 24 December: "Find something help the system to make money. Try to make ml to make score based on data that learn from. Try to make advanced indicators etc.." The money of the US pot waits most of the time (31% at work in the
discount book). No round of this project has touched these papers: **every year is closed.**

## What was looked at before this plan
Only the data: names, how many papers, prices, traded money, missing payments, jumps, up to 2019. No return after any signal, for no year.

## Data
Yahoo's price feed (`fetch117.py`): 7,920 symbols tried, 595 exist, 540 are such papers (ordinary shares, warrants and funds taken out by hand, `lib117.NOT`). **Only papers that still trade in December 2026.** Two kinds are missing: papers the
company bought back at $25 (harmless, slightly bad for a buyer above 25) and papers of failed companies (Silicon Valley Bank, Signature, First Republic in 2023, some shop owners in 2020: nearly everything lost). The second kind flatters the
result, so a "graves" line is part of the exam. **The learning years are thin**: 155 papers with a year of data before 2020, about 40 usable a day until 2016 and 60-130 from 2017 on; 190-290 in 2020-26.
Usable on a day: at least 120 sessions of prices, price of $5 or more, at least $0.2m traded a day (middle of 60 sessions), traded on at least 50 of the last 60 sessions. A price that jumps 15% or more and is back the next day is a wrong print and left out.

## Trading
Signals at the close, trades at the next open, 0.4% round trip, payments included, free money in US bills (nothing: a line of its own). No borrowing, no short selling.

## Steps
1. **Design on data up to 2019 only** (the loader refuses later days). Judged years 2012-2015 and 2016-2019; earlier years only for learning. Exploration is free, every variant is written down:
   the plain gaps (3 to 120 sessions; twins, look-alikes, all papers), then a **learned score** with the recipe of round 114 (trees and a straight line, average of their ranks, holding times 5, 10, 20, 40 sessions, retrained each January on the
   past). Facts: gaps, yield against the look-alikes, price against $25, days since the last payment, days to the month's end (index funds trade then), traded money, swings, where in the day's range it closed, US share and bond market moves.
2. **Bar to go on, in both halves:** rank link with the next 20 sessions at least +0.05; the average trade of the rule beats the average usable paper bought and sold on the same days by at least 0.3 points after costs; growth above
   bills by at least 1 point a year. If one is missed, the round ends there and 2020-26 stays closed.
3. The exact rule goes into an addendum here, pushed before the exam. **Exam once: 2020-26 and 2023-26.**

## Pass lines of the exam, fixed now
1. Growth at least 1 point a year above bills in 2020-26 and in 2023-26.
2. Worst fall 2020-26 not above 20% and at most half of the average paper's.
3. The average trade beats the average usable paper bought and sold on the same days by 0.3 points or more after costs, in both.
4. Beats 95% of 400 books that buy random usable papers on the same days.
5. With 0.8% costs, and (separately) a day late, and (separately) filled at the day's average price instead of the opening price: growth above bills in 2020-26.
6. One pot with the discount book (this rule takes only money the discount book leaves): more growth in 2020-26 and in 2023-26, and growth per point of fall not lower.
7. "Graves": 1% of all trades lose 80%: growth in 2020-26 still above 0.
8. Truncation (cut 2022-06-30 and 2024-06-28): the same trades.
**All hold: passed, and I propose it for paper. One fails: not passed, and I say so.**

## What I expect
Chance to reach the exam: 55 in 100. Chance to pass everything: 20 in 100. The likeliest failures: the thin learning years; costs (the gaps may be real but smaller than 0.4%); March 2020.
