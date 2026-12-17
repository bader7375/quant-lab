# Round 102 plan: the relief day, watch-only, and an attempt to improve it (written 2026-12-17, before any judged run)

## Why
The user (2026-12-17): "Yes add it as watch only + try to improve it." "It" is round 101's 10-session relief day: one of that
round's neighbouring settings, reported after the confirm run. It made money in 2020-26 (+2.4% a year) and in 2023-26 (+1.0%).

## What can and cannot count as evidence now
- **2020-26 cannot test this family any more.** The relief day's results there were seen for 3, 5 and 10 sessions held, depth
  limits of 25% / 30% / 35% / none, market rises of 1.0% / 1.5% / 2.0%, and 2 / 3 / 4 stocks. Anything chosen now would be chosen
  with that knowledge.
- **The design years (2004-19) can still compare versions** fairly against each other.
- **The new days from the 2026-12-17 close on are the test.**

## Part 1: the watch-only rule (W1), exactly as reported
- **Relief day:** the market rose at least 1.5% at the close, there was a storm close (market momentum -1.18 or lower) within
  the last 5 sessions, and the market is less than 30% below its 250-session high.
- **Trade:** buy the 3 most stretched liquid stocks at the next open, 5% each, at most 18 positions. Sell at the open 10 sessions
  later.
- **In the Saudi short book** it carries the status "watch only". Its record counts from signals at the 2026-12-17 close on.

## Part 2: improvements, judged on the design years only
Single changes to W1, one at a time:
- **Exit:**
  - X15: hold 15 sessions;
  - X20: hold 20 sessions;
  - Z0: sell at the open after the first close with stretch Z at 0 or higher, at most 20 sessions (the swing's sale).
- **Pick:**
  - P1: the 3 most volatile among the stocks with stretch Z -2 or lower;
  - P2: only stocks that closed up on the relief day itself.
- **Count:** K2: 2 stocks a day; K4: 4 a day.
- **Book size:** B9: at most 9 positions of 5%, at most 45% invested.
- **Depth:** D25: the market less than 25% below its high.
- **Storm:** S0: the storm still on at the relief day's close (market momentum -1.18 or lower that day).

How a change is judged:
- Each change is run on 2004-12 (the library) and on 2013-19 (the live panel frozen on 2026-12-16 and cut at 2019-12-31).
- rel = growth per fall (growth a year / worst fall) against W1's in the same era. Idle money earns nothing; costs are 0.4%.
- **Kept** if rel is at least 1.05 in both eras, and the result per relief day is above 0 in each part (2004-08, 2009-12,
  2013-16, 2017-19).
- **Combinations** of kept changes, at most one per group (exit, pick, count, book, depth, storm). The one with the highest
  smaller rel of the two eras is W2, if that rel is at least 1.05.
- **W2 also needs:** growth above 0 at 0.8% costs in both eras, and at most 100% invested beside Swing 3 a day (W2's most
  invested plus Swing 3 a day's 50%). If no combination qualifies, there is no W2.
- W2, if any, goes into the Saudi short book as watch-only too, beside W1.
- Its truncation test must pass at four cut dates before it is added (W1's too).
- 2020-26 and 2023-26 are reported for W1 and W2 as **already seen: information, not evidence**.

## The forward review (fixed now)
- **When:** each watch rule is reviewed when 30 of its watch-period trades have closed, or on 2027-12-31, whichever is later.
- **Becomes a paper candidate only if,** over its watch period (signals from the 2026-12-17 close on):
  1. growth is above 0 at 0.8% costs;
  2. its trades beat at least 80% of 200 random draws with the same days, number of buys and hold;
  3. its worst fall is no bigger than Swing 3 a day's over the same days.
- **Otherwise** it stays research. Even a paper candidate goes live only with the user's yes.

## Weaknesses, stated now
- The relief day failed its own test in round 101.
- W1 was picked with hindsight.
- Relief days come about 5 a year, so 30 closed trades may take years.
