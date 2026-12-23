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
