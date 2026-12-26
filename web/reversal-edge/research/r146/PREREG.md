# Round 146 plan: how far does a Saudi share move? (written and pushed on 26 December 2026, before any result of 2020-26 was looked at)

A **tool** for the Saudi short class, not a rule that earns. "Will this share be 5% lower in ten sessions?" The answer is a chance in 100, and it must come true as often as it says. It never says which share is good.

## What practice changed
The head of research demanded a stronger opponent first: half and half the swings of the last 20 and the last 250 closes. He said: if the learned recipe (ten facts, taught anew every January) does not beat it on the practice years, drop the recipe.

| practice 2010-19 / 2016-19 | recipe | plain mix | last 60 closes |
|---|---|---|---|
| error of the size, 5 sessions | .404 / .399 | .448 / .443 | .491 / .491 |
| 10 sessions | .375 / .362 | .406 / .391 | .451 / .441 |
| 21 sessions | .353 / .325 | .376 / .347 | .425 / .402 |
| smaller penalty for wrong chances than the plain mix | +0.46% (t 1.0) / +0.36% (t 0.6) | | |
| the plain mix against the last 60 closes | | +1.56% (t 4.2) / +1.82% (t 4.5) | |

The recipe guesses the size better, but its **chances** are not clearly better. So it is dropped, and the **plain mix** sits the exam. It needs nothing but closes: the page can work it out by itself every evening, and nobody can say it was tuned.

## Exactly
| | |
|---|---|
| Shares and evenings | Liquid Saudi shares (120+ sessions of history, SAR 3 million or more a day), every fifth evening, windows that are finished |
| Expected swing | The middle (geometric) of the swing of the last 20 daily moves and the swing of the last 250, times the root of the number of sessions. Steps over 25% are company events and are left out. A share with too short a past gets the swing of its last 60 closes |
| Chance table | Every quarter anew: how often Saudi shares ended so many expected swings lower or higher, from all earlier evenings since 2004 whose result was known, for four levels of wildness (1.2%, 2.2%, 4%, 7% a day) |
| Questions | 5, 10 and 21 sessions; 3%, 5%, 10% and 15% below and above |
| Opponent | The swing of the last 60 closes, with its own chance table made the same way |

## The exam: 2020-26 once, and 2023-26 apart (`R146_OPEN=1 python3 chance146.py exam`)
All four lines are needed:
1. **Honest.** Promises of 80 to 98 in 100 come true at most 2 points less often than said; floors and ceilings apart, each time, both windows.
2. **The size.** Its error is at least 5% smaller than with the last 60 closes, each time, both windows.
3. **The chances.** Smaller penalty for wrong chances than with the last 60 closes: t of 2.5 or more in 2020-26, and smaller since 2023.
4. **Useful for choosing.** The calmest fifth of the shares breaks a 5% floor within 10 sessions at most three quarters as often as all shares, both windows.

Reported whatever comes: every quarter; what happened to the floors when the average share fell 5 to 10% and more than 10%; shares listed under a year; shares at their limit tonight; the recipe and the US formula beside it; every year; cut-data test at four dates; a second calculation.

**Said before the exam.** On the practice years, floors promised at 90 held 92 to 96 times when the market did not fall much. When the average share fell more than 10% within the time, they held only 11 to 29 times. The page must say both numbers together, always. The practice years also show promises of 98 and more that came true only 97.5 times over 21 sessions: the page says nothing above 97.

**If it passes:** the Saudi short page shows the picture of dots for each share, and the sizes tool. **If it fails:** only "the usual move of the last 60 sessions", without a promise. The head of research gave the recipe 75 in 100; the plain mix has no reason to do worse.
