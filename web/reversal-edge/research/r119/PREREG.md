# Round 119 plan: a second kind of learner in the stock score (written and pushed on 24 December 2026, before the run)

**Why.** The Saudi stock score (the "ML rank" of the terminal) is made by one kind of learner: decision trees, on 42 price facts, for four holding times. Tonight's two scores for US income papers were better when a second, very different learner had a
vote: a straight-line model on the same facts. Two learners that make different mistakes often guess better together. The facts stay exactly the same; only the way of learning changes.

This is the third try at improving this score (round 106: a longer history, no gain; round 112: nine more facts, two attempts, not passed). So the bar is a second market and the older years first, as in round 112.

## What is run
Tables of round 112 (`model112.py data`): Saudi stocks weekly from 2011, judged from 2013; the 200 most traded US shares weekly from 1988, judged from 1994. Retrained on the past only (Saudi each quarter, US each January), labels that end after the cut left out.
- **T**: today's recipe (trees). **L**: straight line with a pull to zero (ridge, strength 100) on the day's places of the 42 facts, same four holding times, same refits. **N**: five small neural nets (two layers of 32 and 16), average, one target (the mean of the
  four holding times), retrained each January in both markets.
- Blends, equal votes of day places: T+L, T+N, T+L+N.
- Measure (round 112's): each week, the rank link of the score with the next 40 sessions against that day's list, and the heavy third minus the light third; differences to T with t-values for overlapping weeks.

## Step 1, years up to 2019 only
A blend goes on only if its link is above T's in 2013-16 and in 2017-19 on Saudi stocks, and in at least two of the three US windows (1994-2003, 2004-12, 2013-19). If several do, the one with the highest sum of the two Saudi t-values and the US t-value of
1994-2019. If none does, the round ends and 2020-26 is not computed.

## Step 2, once, 2020-26 (already seen for T, not for any blend)
1. Saudi: link above T's in 2020-26 with t 1.65 or more, and above in 2023-26.
2. Saudi: heavy third minus light third not smaller than T's in both.
3. Saudi, stocks that fell (stretch -1 or lower): link not below T's in both.
4. US: link above T's in 2020-26.
All hold: the blend may be proposed as a better "ML rank", first on paper beside the old one. One fails: not passed.

My guess: 1 chance in 3 to reach step 2, 1 in 5 to pass.
