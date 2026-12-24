# Round 121 plan: the Saudi score on its neighbours (written and pushed on 24 December 2026, before any result was computed)

**Why.** Round 119 ended with "more data of a new kind would be needed, not a cleverer model". The strongest learned thing in this system is the Saudi stock score (rank link about 0.14 with the next 40 sessions). Kuwait, Qatar and Dubai have the same kind of
investors, the same trading week for most of the years and currencies tied to the dollar like the riyal, and a Saudi broker can usually trade there. If the score also works there, the system gets three more markets of opportunities, on days when Riyadh is in a storm.

**Data.** Every share of the three markets that Yahoo's price feed knows (`fetch121.py`, codes written from memory): Kuwait 128 (from 2000), Qatar 53, Dubai 54 (from 2010); Abu Dhabi is not there. Dividends are included in the prices.
Missing: companies that left the exchange. So a level is flattered; the comparison with random books of the same list on the same days is the fair one.

**Not untouched.** Round 106 tried a world score on 15-23 large shares in each of these markets and I have seen its numbers: link in 2020-26 Dubai +0.102, Kuwait +0.059, Qatar +0.035; books of 3 places -0.3%, +9.4%, +2.7% a year. Round 107 tried the
Rebound rule on Dubai and Kuwait (+1.4% a year). The complete lists, and the score taught by Saudi shares, are new.

## The score
42 price facts as places of the day inside each market, four holding times (5, 10, 20, 60 sessions), the recipe of the live score (decision trees), learned again each January from the years before only (labels that end after the cut left out). Three schools:
**S** learns from Saudi shares only (since 2002), it has never seen a Gulf share; **G** from the three markets only; **B** from both.
Shares that count on a day: 250 sessions of history, traded on 80% of the last 60 sessions, $100,000 a day in the middle of the last 60 sessions; the market must have ten of them.
Measure: once a week, the rank link with the next 40 sessions; t-values for overlapping weeks.

## The book ("Gulf Leaders"): the frozen rule of the Leaders, nothing tuned
Each market's own weather: only when calm (market momentum above -0.59 and the 20-session brake above -1.5). At the close of the week's fifth session: sell what is below the middle, fill free places with shares in the best tenth, best first. Out at the
next open when that market's weather turns. One pot for the three markets, 10 places of 7.5%. Signals at the close, trades at the next open. **Costs 0.8% a round trip** (two commissions of about 0.28% and the gap between buying and selling prices). Idle money earns nothing.

## Step 1: years up to 2019 only
The school with the highest mean link in 2013-16 and 2017-19 (three markets, equal weight) is taken. It goes on only if
(a) its link is 0.05 or more with t 2 or more in 2013-19, and above 0 in at least five of the six market windows;
(b) the book makes money in 2013-19, and beats 95% of 200 random books (same days, same weather, random shares of the same list).
Otherwise the round ends and 2020-26 is not computed.

## Step 2, once: 2020-26
1. Link 0.04 or more with t 2 or more in 2020-26, and above 0 in 2023-26.
2. Growth 5% a year or more in 2020-26, and above 0 in 2023-26.
3. Worst fall in 2020-26 at most 20%.
4. Better than 95% of 200 random books in 2020-26.
5. Above 0 in 2020-26 with 1.2% costs and a day late, both together.
6. Whole account (half Strategy A with the Leaders at 50%, half Rebound 100 at 1.5): giving the Gulf book a fifth, taken evenly from both, raises growth per point of fall in 2013-19 and in 2020-26.
7. With all later data cut off (two dates) the same trades; and 80% of the neighbours (buy line 85 / 90 / 95, sell line 40 / 50 / 60, 8 / 10 / 15 places, each weekday) above 0 in 2020-26.
All hold: proposed as a paper book. One fails: not passed, reported as it is.

My guess: 2 chances in 5 to reach step 2, 1 in 5 to pass everything.
