# Round 154, the results (31 December 2026): the VWAP does not help inside Strategy A

Plan: `PREREG.md` (pushed before any number was computed). Program: `help154.py`; its checks: `check154.py` (no look-ahead: 0 answers change when the later prices are cut away; plain loops: 0 of 360 trades differ; the account sells on the day the helper names).
**None of the eleven helpers passed the practice years, so 2020-26 was not opened for this question.** Nothing changes in the live rule. My guess in the plan was the same.

## The practice years 2004-19
Points a trade that the helper adds or takes away (0.4% costs a round trip), averaged by year; in brackets t, and in how many of 40 countries it was above 0. A helper needed all three columns.

| Helper | 41 other countries (6,208 trades in 40 of them) | Saudi, price only (1,220 trades) | Saudi with the live gates, 2013-19 (299 trades) |
|---|---|---|---|
| o1 footprint mark first | +0.08 (0.2; 20) | -0.78 | -2.16 |
| o2 deepest under the 60-session VWAP first | -0.24 (-0.3; 18) | -5.70 | -4.08 |
| o3 deepest under the holders' cost first | +0.07 (0.1; 23) | -3.64 | -1.52 |
| f1 skip the worst fifth of the footprint mark | +0.15 (0.7; 22) | -3.94 | +0.95 |
| f2 only 2 standard deviations or more under the VWAP | +0.44 (0.9; 13) | -6.01 | +0.19 |
| f3 wait for the first close above the 5-session VWAP | **-1.65** (-2.2; 5) | -2.50 | -0.79 |
| x1 sell at the 60-session VWAP | -0.34 (-0.9; 29) | -4.90 | -2.31 |
| x2 sell at that VWAP plus one standard deviation | +0.05 (0.3; 31) | -3.02 | -0.78 |
| x3 sell at the holders' average cost | -0.95 (-2.5; 21) | -1.33 | -0.82 |
| x4 let winners run up to 80 sessions | +1.86 (2.0; 21) | -3.85 | +0.72 |
| x5 a stop 2 standard deviations under the VWAP since the purchase | **-1.70** (-4.3; 15) | -1.46 | -2.69 |

Line 1 asked for t of 2 and 24 of 40 countries. Only x4 reached the t, in 21 of 40 countries, and it failed in Saudi. The rest did not come near.

Whole accounts (growth a year / worst fall): Saudi price only 2004-19: today's rule +1.3 / 14.4, best helper o1 +2.0 / 13.0, worst f2 -0.1 / 19.7. With the live gates 2013-19: today's rule +2.6 / 5.9, best f1 +2.8 / 5.5, worst x1 +1.9 / 5.9.
(o1 looks good in one account and bad in the other: the two buys a day make single trades count. That is why the lines ask for all three tables.)

## Without volume (information only)
The same helpers with plain averages say the same: f3 -1.77, x5 -1.69, x3 -1.12, x4 +2.39 in the other countries. Volume adds nothing here either.

## Looked at afterwards (information, not judged)
"Let winners run" earns abroad because it stays longer in a recovering market, not because of the line: always holding 80 sessions instead of 40 added +5.84 points there (t 2.1), three times as much as x4. In Saudi it added +1.82 on trades that made +13.29 on average (years weighed equally). How long to hold was part of round 151's walk-forward, so it is not reopened here.

Counted trade by trade instead of year by year (2008 then weighs most), selling at the VWAP looks better abroad: +1.99% a trade against +1.10%, 62.5 of 100 won instead of 55.1. The plan counts by year, because the trades of one storm are nearly one trade; and in Saudi x1 is worse in both counts and in both accounts. The stop is worse in every count: 44.7 of 100 won abroad, 48.0 in Saudi.

## What to take from it
1. **Waiting for the turn costs money** in this rule: the first days after a panic are the best ones. 1.65 points a trade in other countries, in 35 of 40 of them.
2. **A stop costs money** in this rule: 1.70 points a trade, below 0 in 13 of 16 years. It sells into the panic that the rule wants to buy. The brake is the small size of each purchase (2.5%), not a stop.
3. **Selling as soon as the price is back at its average** wins more often and earns less at home. Saudi, all 1,220 trades: 62.5 of 100 won instead of 59.5, but +3.63% a trade instead of +6.74%. The best tenth of the trades brought 89% of the whole gain; without it the average trade made +0.82%. A few big rebounds carry the rule.
4. The VWAP stays a picture and a description on the chart, not a rule.
Closed: no second version of these helpers on 2004-19, and 2020-26 stays unopened for them.
