# Round 128 plan: the dividend run-up (written and pushed on 25 December 2026, before any run of this round)

**Why.** The user likes many small chances with little risk. A very early study here (`strat26/div2.py`, `div3.py`, October 2026) saw that Saudi shares rise more than the market in the last days before their dividend date: buyers who want the payout come in, and in Saudi Arabia nobody pays tax on it. Nobody built a trade from it, because one
question was open: **was the date public before the climb began?** Studies in the US found the same ("dividend month premium", Hartzmark and Solomon 2013).

**Words.** *Dividend date (ex-date, D)*: the first session on which a new buyer no longer gets the payout. *Assembly payout*: the yearly payout, voted by the shareholder meeting; the meeting has to be called weeks before, so the date is known. *Board payout*: a quarterly or half-yearly payout the board decides alone. In ten such cases found by web search
tonight (2022, 2023, 2025) the notice came 3 to 14 sessions before D, often only 3 to 6. So for a board payout only a purchase at D-2 or later counts as possible here, and part of the "run-up" of the early study was the announcement itself.

**What I already know (so it is not new):** Saudi averages over the market, before costs: last 5 sessions before D +1.12% (2013-19) and +0.70% (2020-26), last 10 sessions +1.22 / +1.15%, D itself +0.41 / +0.32%, the 20 sessions after D nothing. Not known: the split between assembly and board payouts, any filter, 2010-12, and everything in Kuwait, Qatar and Dubai.

**Data.** Yahoo's payouts and prices, shares that trade at least SAR 3 million a day (the median of 60 sessions; Gulf: round 121's rule), prices with dividends added back. Trades at opens only. 0.4% a round trip.
*Assembly payout* in the test = D between 1 March and 30 June (Gulf: 1 February to 30 June) and at most one payout in the 330 days before. All others = board payouts.

**Step 1, design on Saudi 2013-19 only.** All reported: assembly payouts, buy at the open of D-3, D-5, D-7 or D-10; board payouts, buy at the open of D-1 or D-2; sell at the open of D (the payout is already earned) or of D+1; payout at least 0%, 2% or 4% of the price. 36 versions. Chosen for each of the two kinds: (1) average after costs above the market in both
2013-16 and 2017-19; (2) at least 25 trades a year; (3) the highest t-value (counted by weeks, so that many payouts in one week count once). If a kind has no version with t of 2.5 or more, it ends.

**Step 2, only if step 1 leaves something: a learned payout score.** From the payouts of 23 other countries on disk (none of them Saudi or Gulf), up to 2012 and then every year again: which payouts have the bigger run-up? Facts known the evening before the purchase only. It is used only if, on Saudi 2013-19, the better half beats the plain rule by at least 0.3 points a trade.

**Step 3, the exam, once.** Written into an addendum before the run. Lines:
1. Saudi 2020 to 24 December 2026: average trade after costs above 0 and above the market with t of 2 or more, at least 55% of the trades above 0.
2. Never looked at: Kuwait, Qatar and Dubai 2010-26, the same rule: above the own market after costs, t of 2 or more, and above 0 in at least two of the three.
3. Better than 95% of 500 random choices (another share that can be traded, same days).
4. Above 0 with 0.8% costs; above 0 with the purchase one session late.
5. The account: Strategy A and this rule in one account (2.5% a trade, at most 20 at once): more growth, the worst fall at most 1 point deeper, in 2013-19, 2020-26 and 2023-26.
6. The dates were public: for 20 payouts drawn at random (assembly kind, 2014-26), web search; of those found, at least 9 in 10 were announced before the purchase.
Also shown: 2010-12, every year, every country, the seven years without April to June.

**My guess:** step 1 yes for assembly payouts (4 in 5), the exam 1 in 3, because 0.4% costs eat most of a small edge, and because the climb was smaller in 2020-26. It is the seventeenth question of the night.

## Addendum (written and pushed before the closed years were opened)

**Step 1 (Saudi 2013-19, `design128.out`).** Two rules are left:
- **A, yearly payouts:** 2% of the price or more, bought at the open seven sessions before the dividend date (D-7), sold at the open of D. 38 trades a year, +1.42% each after costs, +0.81% over the market (t 3.0; +0.45% in 2013-16, +1.33% in 2017-19). Its neighbours D-5 and D-10 are as good. Selling a day later is worse: after D the shares slip for three days.
- **B, board payouts:** all of them, bought at the open of D-2, sold at the open of D. 61 trades a year, +0.44% each, +0.48% over the market (t 4.7). Thin: double costs leave +0.04%.

**The opening price on D** is real (`opens128.out`): it equals yesterday's close in 5.5% of the cases (24% on ordinary days), and without those cases A still has +0.72% and B +0.46%.

**Step 2 (`learn128.out`): the learned payout score does not hold.** Taught by up to 19,900 payouts of 20 other countries, its better half beat the plain rule by at most 0.19 points a trade (0.30 was needed), and for A its order was slightly the wrong way round. It is not used. A side result: the same trade made money over the own market in 18 of 20 countries before costs
(A +1.6%, B +0.7% on average up to 2019). In most of them a tax on payouts explains much of it; in Saudi Arabia locals pay none.

**A mistake found on the way.** Yahoo's "dividends included" prices for Kuwait hold every payout 1000 times too small, so they are without dividends. Here each missing payout is put in again (`lib128.gulf`). Rounds 121 and 122 used those prices; they are repeated after this round.

**The exam** (`exam128.py`, rehearsed on open years only): the lines of the plan for each rule. "Above 0" means after costs, not compared with the market. Fewer than 60 trades in the three Gulf markets count as "not held". Lines 5 and 6 are only looked at for a rule that holds lines 1 to 4.
Guess: A 1 in 3, B 1 in 10.
