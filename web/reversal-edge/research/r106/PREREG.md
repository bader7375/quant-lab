# Round 106 plan: put the idle money to work (written before any 2020-26 run of this round)

Your request (2026-12-23): "upgrade it ... everything inside. From the chart and visuals until the strategy by itself."

## The problem in one line
Strategy A is good at what it does, but it only trades in storms. On average 95% of the account waits, and waiting earned 1-2% a year.

## The idea: one engine for each kind of weather
| Market weather | Who works | What it does |
|---|---|---|
| Storm, deep storm | **Strategy A** (live, unchanged) | buys stretched stocks, 10 places of 2.5%, holds 40 sessions |
| Calm | **the Leaders** (new) | holds the 10 stocks the ranker likes most, 7.5% each |
| Clouds | nobody new | the Leaders are sold, the money waits |

**The Leaders rule** (fable/leaders.py; everything is known at the close it is used):
1. IN only when market momentum is above -0.59 (the terminal's own "calm" line) and the market's last 20 sessions are not worse than
   -1.5 units of its normal swing (the fast brake, for a crash that starts from calm weather).
2. Once a week, at the close of the week's fifth session (a normal Thursday), when IN: sell a holding the ranker now puts below 50%;
   fill the free places with the highest-ranked liquid stocks at 90% or more. Orders for the next open (a normal Sunday).
3. After any close with the weather OUT: sell everything at the next open. Buy again only at a weekly close that finds it IN.
Costs 0.2% a side, idle money earns nothing. Strategy A is served first when both want cash.

## What is new and what is not (read this before believing the result)
- The ranker, and a book of its best stocks (Core v2, round 27), **have been seen on 2020-26 before** (+19.7% a year, worst fall 19%, with
  cash interest, round 45). So 2020-26 cannot be independent proof for this family. It can only fail it.
- New evidence of this round: **2004-12**, years the ranker had never been tested on, with a ranker trained only on earlier years.
- New in the rule: selling and buying lines (90% / 50%) instead of a fixed 20-session hold, one decision a week, calm weather only, the brake.
- The real judge is the record from today on.

## Design (2004-19 only; explore106a-i.py, r106.py design; library prices without dividends; about 200 variants looked at)
Growth a year / worst fall, whole account, A + Leaders at 75%:
| | 2004-08 | 2009-12 | 2013-16 | 2017-19 |
|---|---|---|---|---|
| Strategy A alone (price rules + ranker) | +2.0% / 14.0% | +3.3% / 4.2% | +0.4% / 7.3% | +1.9% / 3.2% |
| **A + Leaders 75%** | **+32.5% / 30.2%** | **+22.3% / 12.6%** | **+10.1% / 16.0%** | **+8.3% / 6.7%** |
| A + Leaders 50% | +22.7% / 23.1% | +16.2% / 10.6% | +6.9% / 13.2% | +5.2% / 5.5% |
| A + Leaders 25% | +12.5% / 17.6% | +9.9% / 7.4% | +3.6% / 10.1% | +3.6% / 4.3% |
| costs 0.8% | +29.1% | +19.4% | +8.1% | +6.2% |
| every trade a day late | +30.6% | +20.0% | +11.2% | +5.4% |
| Leaders alone beat this share of 200 random-pick books | 92% | 100% | 90% | 100% |
- All 18 neighbours below made money in all four periods. The weekday of the decision alone moves growth by 2 to 10 points a year, so
  the honest expectation is the average of the five weekdays, not the best one: about +31% / +17% / +10% / +6%.
- 2004-08 holds the 2005 bubble and the 2006 crash: those numbers will not come back, and the 30% fall can.
- **Negative results.** Trend-following without the ranker: no entry, exit, stop, size or market filter beat round 104's rule in all four
  periods. A ranker trained on the longer history reads better in 2013-19 (rank link 0.123 against 0.113), nearly all of it in 2013 when
  the short one had two years of data: the live ranker stays as it is. Re-choosing the settings every year from past results did
  worse than the fixed rule (2013-19: +5.9% / 25.2%). Monthly and two-weekly decisions: worse. A faster score with daily decisions
  made more in 2013-19 but needs 240 trades a year and lost most of the gain at 0.8% costs.
- Truncation test on the library (cuts 2008-02-20, 2012-08-29, 2017-05-16; panel, features, models, weather and trades rebuilt): identical.

## Step 1 on the live panel, 2013-19 only (r106.py d2)
The live panel (Yahoo, dividends counted) and the live ranker C replace the library. Two things, then the rule is frozen:
- **Data check:** A + Leaders 75% must grow at least 5% a year with a worst fall of at most 25%. If not: stop, 2020-26 stays closed.
- **The one open choice:** leave loss-making companies out (as Strategy A does). Taken only if growth / worst fall is better in both 2013-16 and 2017-19.

## Step 2: 2020-26, opened once (r106.py confirm)
**PASS only if all hold** (whole account, A + Leaders 75%, idle money earning nothing):
1. 2020-26: growth at least 5 points a year above Strategy A alone, worst fall at most 20%.
2. 2023-26: growth at least 3 points a year above Strategy A alone, worst fall at most 20%.
3. At 0.8% costs, and with every trade a day late: at least 3 points above A alone in 2020-26 and above 0 in 2023-26.
4. The 18 neighbours (8, 12, 15 places; buy line 85%, 95%; sell line 30%, 40%, 60%; calm line -0.3, -0.9, -1.18; brake -1.25, -2.0, none; the
   four other weekdays): every one at least 3 points above A alone in 2020-26, and at least 14 with a worst fall of at most 22%.
5. The Leaders alone beat at least 90% of 200 random-pick books in 2020-26 and at least 75% in 2023-26.
6. Truncation on the live panel (cuts 2021-06-30 and 2025-06-30): every trade identical.
7. The yearly re-choice grows more than A alone in 2020-26.

**Which engine to offer:** the trend book with the ranker (round 105) is already on offer. The Leaders are offered first only if A + Leaders has the
better growth / worst fall in both 2020-26 and 2023-26 at the same 75% share. Otherwise the report says so.

Everything is reported, failures included. For information, not judged: 25% and 50% shares, daily decisions, results by year.
**Even on a PASS nothing you trade changes.** It would start on paper, and the share (0, 25, 50 or 75%) is your decision.

## Addendum, for information only: other markets (written 2026-12-23, before any of it was run)
Your rule: "a second market where possible". Question: does the same recipe (learn a ranking from prices, hold the top names, decide once a
week, only in calm weather) work where no Saudi data played a part? It is **not one of the seven tests**: it can neither rescue nor sink the exam.
- **Data:** the 24 markets of round 72 (23 lists of today's large caps from Yahoo, plus the US large caps), with round 72's cleaning
  (r72/wpanel.py). Only today's large caps: levels are flattered, so only comparisons inside a market count.
- **Ranker:** ranker C's recipe (42 price features as daily percentile ranks inside each market, 5/10/20/60-session rank targets, the same model
  settings), trained on all 24 markets together, on every 10th session, refit once a year on everything before that year (purged by the
  horizon + 2 sessions). Readings from 2007.
- **Rule:** the Leaders alone with the frozen settings, except the number of places: a tenth of the market's usual number of liquid stocks, at
  least 3 (the lists are much shorter than Tadawul), together 100% of the account. 0.4% a round trip.
- **Measures:** (a) the average daily rank correlation between the reading and the next 20 sessions, all weather and calm only, per market;
  (b) the Leaders against 100 random-pick books of the same rule, per market and era (2007-12, 2013-19, 2020-26).
- **In words:** "it works abroad" only if, in 2020-26, the correlation is above 0 in at least 18 of 24 markets **and** the Leaders beat the middle
  random book in at least 17 of 24. Otherwise the report says it does not carry over. (world106.py)

## Addendum 2, for information only: both calm engines at half size (written 2026-12-23 after the exam, before it was run)
The exam is over (r106_confirm.out: all seven tests held) and the comparison with the trend book is known (r106_mix.out): at 75% the
Leaders have the better growth / worst fall in 2020-26 (1.23 against 0.69), the trend book with the ranker in 2023-26 (0.71 against 0.55).
So by the rule above the Leaders are **not** offered first. The natural next question is "why not half of each?".
- **What will be run:** one account, Strategy A first, then the Leaders at half the share, then the trend book with the ranker at half the
  share; shares 25%, 50%, 75% in total; both serving orders of the two halves. Nothing is tuned: half and half has no setting to choose.
- **What it can show:** only whether the two are different enough to soften each other's falls. Both have already been seen on 2020-26, so
  the result is **not evidence for a rule**, it is a lead for the paper record. No other split will be tried.
- **What will be reported:** growth and worst fall by period next to each engine alone at the same share, the link between their weekly
  results, and the same with idle money earning interest. (both106.py)
