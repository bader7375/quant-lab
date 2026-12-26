# Round 148 plan: the mark "Hot: wait one session" (written and pushed on 26 December 2026, before any result of 2020-26 was looked at)

A **warning** for the Saudi short class, not a rule that earns. On the practice years one pattern was stronger than all buying ideas: a share that jumps on heavy trading is, on average, **cheaper to buy one session later**. The head of research lets the mark sit its own exam. It may not be tested inside the trend strategy, whose years 2020-26 are used up (rounds 104 and 105).

## Exactly
| | |
|---|---|
| Hot tonight | A liquid Saudi share (list as in round 147) closed 3% or more above its last close, having traded in both sessions, on at least 4 times the middle volume of its 20 sessions before. Left out if it opens next day at its upper limit: nobody could buy it |
| Measure | From the next open to the open one session later. One number an evening: the average of its hot shares, raw, and less the average share over the same hours. t with a memory of one session |

## Practice (nothing after 2019 loaded; `practice148.json`)
| next open to the open after | 2004-08 | 2009-12 | 2013-16 | 2017-19 |
|---|---|---|---|---|
| hot shares | -0.35% (t -2.2) | -0.36% (-2.6) | -0.39% (-3.0) | -0.44% (-3.3) |
| less the average share | -0.45% (-3.8) | -0.47% (-3.9) | -0.38% (-3.2) | -0.43% (-3.4) |
| evenings a year | 148 | 173 | 171 | 167 |

The same rise **without** heavy trading (less than twice the usual volume) brought 0.00% in 2013-19: the heavy trading is the sign, not the rise. Shares drawn by chance on the same evenings: 0 of 20 trials passed the lines below.

## The exam: 2020-26 once, and 2023-26 apart (`R147_OPEN=1 R148_OPEN=1 python3 hot148.py exam`)
All lines are needed:
1. Less the average share: -0.15% or lower with t of -2.5 or beyond in 2020-26, and below 0 since 2023.
2. Raw: below 0 in both windows, t of -1.5 or beyond in 2020-26.
3. Below the average share in at least 5 of the 7 years.
4. Line 1 also holds without opens that equal the same day's close (a fault of the price source).

Reported whatever comes: rises of 2% and 5%; 3 and 6 times the volume; closed at the upper limit; opened 2% or more higher; held five sessions; a rise without heavy trading; a second calculation with the analyst's own tables.

**If it passes,** a share on the Saudi short page may carry the words "Jumped today on heavy trading. If you want it, wait one session." It changes no running rule. The page has no volumes today, so the mark appears only when the user allows the daily task to write them.
**If it fails:** no mark. No second version on 2020-26. Round 112 opened a cousin on these years (the biggest one-day rise of 20 sessions, held for weeks); this question, one session, was never opened.

The head of research gives it 65 in 100. My guess: 70.
