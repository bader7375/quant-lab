# Round 95 results: a pick indicator - NO INDICATOR (plan in PREREG.md, pushed before any run)
Scripts and outputs: `r95.py build` (events, features, outcomes, 63 yearly models; nothing judged), `r95.py design` (r95_design.out,
r95_design.json). Features, outcomes and models: `fable/pick.py`.

## Verdict: no indicator; the confirm years were not opened
The plan's design step needed a target whose daily pick beat the most volatile candidate in both design eras (2006-12 and
2013-19). None did, so by the plan the round ends here and 2020-26 stays closed.

## The data
6,698 events (every liquid stock's first close at stretch Z -2.0 or -2.5, any weather): 2,472 from the library (2002-12), 4,226
from the live Saudi panel (2013-26); 6,587 with a finished trade. 2,274 are the price-only swing's candidates, 595 the paper swing's.
Yearly models learned from 145 finished events (the 2006 model) up to 6,127 (the 2026 model).

## Daily pick against the current rule (design years only; days with 2+ price-only swing candidates)
Gain = the trade result of the pick minus that of the most volatile candidate, average over the days.
| pick | 2006-12 (90 days) | 2013-19 (72 days) |
|---|---|---|
| random | -1.77% | -2.90% |
| deepest stretch first | -0.99% | -3.65% |
| T1 learned (net result) | +0.40% (t 0.2) | **-1.88%** (t -1.2) |
| T2 learned (result above the market) | +0.08% (t 0.0) | **-2.20%** (t -1.4) |
| T3 learned (result with a risk penalty) | -1.47% (t -0.8) | **-2.11%** (t -1.6) |

## What it shows
- **"Most volatile first" is already a strong picker.** A random pick among the same day's candidates did 1.8 to 2.9 points a trade
  worse; the deepest stretch did 1.0 to 3.7 points worse.
- **The learned models did not pick better.** Their rank correlation with the result flipped sign from year to year (T1: from
  -0.29 to +0.79), and on the 2013-19 swing candidates the bottom third of T1 scores did better than the top third (+9.95% against
  +6.50% a trade). T2 ranked 2013-19 the right way (top third +9.90%, bottom +6.23%) but 2006-12 the wrong way (-4.02% against +4.67%).
- Why, in one line: each model learned from every event across all days, so most of what it learned is when trades do well (the
  same for every candidate on a day), not which candidate beats the others that day, which is the decision the swing makes.

## Notes
- One detail not fixed in the plan was set before the run: "time since the stock's previous event" is counted in calendar days
  (at most 730), so that the library and Yahoo events line up.
- The Huber loss threshold (not stated in the plan) was set to 0.1 (a 10% result) before the run.

## What follows
Nothing live changes, and the swing keeps "most volatile first". A second, different attempt that learns the decision itself
(which candidate beats the others on the same day) is round 96, with its own plan and a stricter bar.
