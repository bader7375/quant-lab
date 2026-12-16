# Round 101 plan: Saudi short, second search: the relief day (written 2026-12-16, before any judged run)

## Why
Round 100's calm-day shock bounce failed: it lost money in 2023-26. The user's request still stands: "I will give all tokens to
find me one." The same reading as round 100 applies: hold for days, buy only; positions of at least 1%, at most 3 buys a day.

## The lesson taken from round 100
- **A rule must hold in every part of the design years,** including the latest: 2004-08, 2009-12, 2013-16 and 2017-19. The
  measure is the average result per event day (each day's trades averaged to one number) after 0.4% costs. Each part needs at
  least 8 event days.
- **It must also be positive at 0.8% costs in 2013-19.**
- **Round 100's family is out.** Its 2020-26 result is known, so the calm shock with other exits or filters is excluded here,
  although it passed this persistence rule on the design years.

## How the rule was found (design eras only)
- explore101.py tested 12 families with 5 holds each. Only round 100's family was persistent.
- explore101b.py took the one new family that was strong after 2009, the relief day, and split it by market depth, trend,
  storm age and the size of the up day.

| Relief day, hold 5, per event day | 2004-08 | 2009-12 | 2013-16 | 2017-19 | 2013-19 at 0.8% |
|---|---|---|---|---|---|
| All relief days | -2.38% (16 days a year) | +2.82% (6) | +4.35% (13) | +3.03% (5) | +3.64% |
| Only while the market is less than 30% below its 1-year high | +2.02% (1.6 days a year) | +3.45% (4.5) | +6.03% (5.3) | +3.03% (5) | +4.36% |

- The 2004-08 losses come from the deep crashes, with the market 50% or more below its high: 2006 (43 days, -1.58% a day) and
  2008 (23 days, -6.13%).
- With the market less than 30% down, every part is positive. At 3, 5 and 10 sessions held, this is the only persistent new
  variant. Of the three, 5 sessions has the best worst part (+2.02%).

## The rule (Saudi short: the relief day)
- **Relief day:** the market (the equal-weight average of the liquid stocks' returns) rose at least 1.5% at the close, and all of:
  - at some close in the last 5 sessions (that one included), market momentum was -1.18 or lower (a storm);
  - the market (the Market returned rule's index) is less than 30% below its highest close of the past 250 sessions.
- **Buy:** at the next open, the 3 most stretched liquid stocks (lowest stretch Z at that close). Equal size w each, at most 3 new
  buys a day, at most 9 positions.
- **Sell:** at the open 5 sessions after the buy. No other exit.
- **Engine:** the same as round 100: signals at the close, trades at the next open, 0.4% round trip, idle money earning
  nothing, the frozen live panel (2013-26) and the library (2004-12).

## Size and design requirements (design eras only)
- **w:** the larger of 2.5% and 5% that meets both:
  - the worst fall is no bigger than Swing 3 a day's in each design era (2013-19 with its gates, 2004-12 price only);
  - at most 100% invested beside Swing 3 a day (9 positions x 5% + Swing 3 a day's 50% stays under 100%).
- **Requirements at w** (else no strategy): growth above 0 at 0.4% and 0.8% costs in both eras; above 0 in each of the four
  parts at 0.4%; at least 10 trades a year in 2013-19.

## PASS (confirm years, run once)
1. Growth above 0 in 2020-26 and in 2023-26, at 0.4% costs.
2. Growth above 0 in 2020-26 and in 2023-26, at 0.8% costs.
3. In 2020-26, growth above at least 80% of 200 random draws. Each draw keeps the same days, the same number of buys and the same
   5-session hold, with stocks picked at random among the liquid stocks.
4. Beside Swing 3 a day, growth per fall at least Swing 3 a day's alone, in 2020-26 and in 2023-26.
5. The truncation test passes at four cut dates.

**Reported, not judged:**
- one session late;
- neighbours: a depth limit of 25% / 35% / none, a market rise of 1.0% / 2.0%, a hold of 3 / 10 sessions, 2 / 4 stocks;
- calendar years, trades, winners, worst trade and worst day;
- idle money at interest.

## Weaknesses, stated now
- **The depth limit is fitted, and it is a knife edge.** At 35% the 2004-08 part turns to -6.6% a day; at 25% the 2013-16 part
  weakens. 2004-08 keeps only 8 event days. The limit rests on two crashes (2006 and 2008).
- **Few events:** about 5 relief days a year, so about 15 trades a year.
- **Same trigger as Swing 3 a day.** Relief days follow storms, when Swing 3 a day is buying too, so the two books bet on the same
  rebounds. Point 4 tests whether it still helps.
- **2020-26 has been used before.** Earlier rounds, including round 100 (another family), ran their confirm tests on it. The
  relief day's results there have not been looked at.

## What follows
Nothing live changes. A PASS becomes the paper strategy of the "Saudi short" section; otherwise the section shows the research
with its verdicts. The user decides.
