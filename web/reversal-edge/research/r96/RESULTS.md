# Round 96 results: learn the day's decision - NO INDICATOR (plan in PREREG.md, pushed before any run)
Scripts and outputs: `r96.py build` (42 yearly models; nothing judged), `r96.py design` (r96_design.out, r96_design.json).
Data and features: round 95's (fable/pick.py).

## Verdict: no indicator; the confirm years were not opened
A method needed a daily-pick gain over the most volatile candidate above 0 in both design eras and a t-value of at least 1.0 over
all design days. Neither method met it.

| method | 2006-12 (90 days) | 2013-19 (72 days) | all 162 design days |
|---|---|---|---|
| R1: result minus the day's average | +0.07% | **-1.08%** | -0.44%, t -0.35 |
| R2: order within the day (LambdaRank) | +0.12% | **-1.23%** | -0.48%, t -0.35 |
Gain = the trade result of the method's top pick minus that of the most volatile candidate, on days with 2+ price-only swing
candidates. The two picked the same stock as "most volatile first" on 31% to 50% of the days.

## What it shows
- Learning the day's comparison directly did not beat "most volatile first" either. In 2006-12 the gain was about zero; in
  2013-19 it lost about a point a trade.
- Across the whole 2013-19 period, R2's top third of swing candidates did +12.2% a trade (84% won) against +6.3% (75%) for its
  bottom third, but in 2006-12 the thirds were level (+0.7% against +1.6%), and inside a day it did not pick better than volatility.
  A ranking that works in one era and not the other is not something to trade on.

## Rounds 95 and 96 together
Five learned pickers (three targets, two within-day methods) and two simple ones (deepest stretch, random) were compared with the
swing's own rule. None beat "most volatile first" on the design years. On days with two or more candidates, the most volatile one
beat a random pick by 1.8 points a trade in 2006-12 and 2.9 points in 2013-19 (round 95). The swing keeps its rule.

## What follows
Nothing live changes. The terminal will show the evidence behind the existing order (what the 1st, 2nd and later picks by
volatility did, for every strategy) instead of a learned score that failed its test.
