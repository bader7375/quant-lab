# Round 96 plan: learn the decision itself - which candidate beats the others the same day (written 2026-12-15, before any run)

## Why
Round 95's learned indicator did not beat "most volatile first" (results in r95/RESULTS.md). Diagnosis, written before this round:
each model learned from every event across all days, so it mostly learned when trades do well, which is the same for every
candidate on a day, instead of which candidate beats the others that day - the decision the swing makes. This round learns that
decision directly. It is a second attempt on the same design years, so the bar to reach the confirm years is stricter.

## Data and features
Round 95's events and features, unchanged (fable/pick.py; 6,698 events 2002-2026, 32 features known at the close).

## Two methods (one is chosen on the design years)
Both learn only from days with two or more finished events, walk-forward: the model for year Y uses days whose trades had all
finished before 1 January of Y. Same small trees as round 95 (8 leaves, at least 50 events a leaf, 300 rounds at 0.03, 80% of
features per tree, L2 penalty 1, fixed seed, deterministic).
- R1, the day's comparison as a number: predict the event's net result minus the average net result of the same day's events
  (Huber loss at 0.1, 80% of rows per tree).
- R2, the day's comparison as an order: LambdaRank with each day as a group; the label is the event's fifth within its day
  (0 = bottom fifth ... 4 = top fifth by net result); no row sampling.
Net result = the swing trade: buy at the next open, sell at the open after the first close with stretch Z at 0 or above, or after
40 sessions, 0.4% round trip.

## Years
Design: 2006-2012 (library) and 2013-2019. Confirm: 2020-2026, opened once for the chosen method, with a check on 2023-2026.

## How it is judged
S1 = the price-only swing's candidates (first close at -2.5 or lower in storm or deep weather, liquid); S2 = S1 with the live
gates (2013 on).
Design step: on days with two or more S1 candidates, the gain of the method's top pick over the most volatile candidate. A method
qualifies only if its average gain is above 0 in both design eras AND the t-value over all design days is at least 1.0. The
qualifying method with the larger average gain is chosen. If none qualifies: no indicator, and the confirm years stay closed.
**PASS (confirm years, once):**
1. Daily pick: the method's pick beats the most volatile candidate on average in 2020-26, on S1 and on S2.
2. Ranking within the day: on days with three or more events, the average rank correlation between score and result is above 0
   in at least 4 of the 7 years 2020-2026.
3. Account: the paper swing taking best-score-first has growth not lower and drawdown not higher than most-volatile-first, in
   2020-26 and in 2023-26 (idle money earning nothing, 0.4% round trip).
**HELPS** = 1, 2 and 3. **DESCRIPTIVE** = 2 holds but 1 or 3 fails. **NO** = 2 fails.
Also reported without a verdict: the price-only and 3-a-day swings, 0.8% costs, one session late, and a truncation test (scores
computed with the data cut at six dates equal the full run's).

## The bias, stated now
A second attempt on the same design years: two methods were added after seeing that round 95 failed (not after seeing any score
of these methods). The stricter design bar (t at least 1.0) is there because of that. The confirm years have not been looked at
for any learned pick.

## What follows
Nothing live changes. Whatever the verdict, the swing's candidates in the terminal will show their order and the reason, with the
verdict stated next to it.
