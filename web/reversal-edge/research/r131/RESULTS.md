# Round 131: a stock score for US shares from prices alone (25 December 2026)

**It failed at the first gate, twice. 2020-26 was not opened for it.** What prices could teach about large US shares worked until about 2003, a little until 2012, and not at all in 2013-19.

The question came from the user: a score for the US side of the map, like the Saudi stock model. The plan (`PREREG.md`) was written and pushed before any learned version was judged; the second attempt was written before the first one was judged.

## What was taught
2,674 US shares, 48 facts a share made from its own prices and trading, its season, its sector and the ten shares that move like it; 1.79 million share-evenings from 1971 to 2019. Every January from 1994 on, the learners were taught anew on all earlier years (624 lessons), then marked the shares of the new year. Only today's listed companies are in the files (dead companies are missing), so rules could only lean the way that research on complete files supports.

## The verdict (favourites = highest fifth of the 1,000 most traded, against the average of the same evening, points over the next 40 sessions; t = how sure: 2 is a normal bar)

| version | 1994-2003 | 2004-12 | 2013-19 | all |
|---|---|---|---|---|
| nothing learned, equal votes (E) | +0.20 (0.6) | -0.59 (-1.6) | +0.06 (0.2) | -0.11 (-0.6) |
| line, best of four | +1.27 (4.3) | +0.08 (0.5) | -0.11 (-0.7) | +0.49 (3.4) |
| trees that must respect the directions, best of four | +1.34 (5.3) | +0.24 (1.3) | **-0.04 (-0.3)** | +0.60 (4.4) |
| both together, best of four | +1.36 (4.9) | +0.17 (0.9) | -0.05 (-0.4) | +0.57 (4.0) |
| free trees (information only) | +1.32 (4.9) | +0.42 (2.5) | +0.01 (0.0) | +0.66 (4.9) |
| five small neural nets (information only) | +1.35 (4.4) | +0.38 (2.7) | +0.13 (0.8) | +0.69 (4.8) |
| **second attempt:** votes that follow what paid lately, best of eight | +0.84 (2.7) | -0.24 (-0.9) | +0.02 (0.1) | +0.25 (1.4) |
| yardstick: 12-month change | +1.09 (1.8) | -0.33 (-0.8) | +0.16 (0.5) | +0.35 (1.2) |

- No version of either attempt is above 0 in all three eras (list 1-1000), so nothing could be chosen: **both gates failed**. All 21 versions, three lists and the measure inside equal groups are in `judge131.out` and `judge131_adapt.out`.
- Someone who looked only at the whole of 1994-2019 would have seen +0.60 with t 4.4, and a "chance of overfitting" of 1%, and would have believed it. The gain was simply over by 2013. That is why the plan asked for every era.
- On the 200 most traded alone the learners were above 0 in all three eras (+1.43, +0.44, +0.04), but the last one is nothing.
- A fresh choice of the version every January: 2002-12 +0.37 (t 2.0), 2013-19 -0.04 (-0.3) (`rechoice131.out`).
- **Every fact alone** (`single131.out`): the same story. A five-day fall was worth a link of -6.4 in t before 1994 and -0.9 in 2013-19; a jump in trading 5.5 and then -0.5; months 12 to 7 4.3 and then -0.3.
- Cut-data test: the table built again from files cut at 30 December 2016 shows the same 1,034,688 facts on the last 12 evenings, but for 8 in the last digit of one fact (a flat day counted as up).
- Deviations from the plan: 41 other countries instead of 42 (Abu Dhabi has no data); the count of facts with a direction was corrected from 24 to 28 before any learned result. The other countries, the nonsense lesson and round 112's recipe as a yardstick were not needed any more: the round stopped before them.

## What it means
Large US shares are watched by too many people for their own price history to say which will do better. The Saudi stock model works on the same kind of facts because that market is different. A US score needs another kind of fact: round 132 asks the companies' own filings.
