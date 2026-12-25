# Round 133 results: why did it move? (25 December 2026)

**Short answer: it was true for fifteen years, and then it stopped.** From 2005 to 2019, moves without a company report came back and moves with one went on (t 3.7). The gate held. The one exam on 2020-26 failed completely: **0 of 6 lines**. The mark is on no page.

Words: *favourites* = highest fifth of the mark minus the average share of the same evening's list, in points. **t** = how far from luck, about 2 or more is good. A *report* = a paper the company sent to the US regulator that evening or day.

## What was built
The arrival minute of every report of the companies of round 132. Each day's move of each share, without the part the market explains, was put in one of two boxes: a day with a report, or a quiet day. Four facts, directions fixed by published research, equal votes, nothing learned: quiet moves of 5 and of 20 sessions (they should come back), report moves of 20 and of 60 sessions (they should go on). Together: **Q**.

## The gate (old years)
| 1,000 most traded, favourites (t) | 2005-12 | 2013-19 | 2005-19 |
|---|---|---|---|
| **Q, 20 sessions** | +0.13 (1.7) | +0.26 (4.1) | **+0.19 (3.7)** |
| **Q, 40 sessions** | +0.09 (0.7) | +0.36 (3.8) | +0.22 (2.4) |
| the same moves without the split, 20 sessions | -0.08 (-0.7) | +0.22 (1.8) | +0.06 (0.7) |
| 12-month change, 20 sessions | -0.12 (-0.4) | +0.16 (0.8) | +0.01 (0.1) |
| Q, the 200 most traded, 20 sessions | +0.10 (1.0) | +0.25 (3.3) | +0.17 (2.5) |

All four lines held. A fairness check (`fair133.out`) compared only companies that send such reports with each other: the same picture (+0.20, t 4.4; the lowest fifth -0.19, t -4.1). So it was not simply "companies that report" against the others.

## The exam, opened once (2020-26, check 2023-26)
| Favourites (t) | 2020-26 | 2023-26 |
|---|---|---|
| 1,000 most traded, 20 sessions | **-0.01 (-0.1)** | +0.04 (0.3) |
| 1,000 most traded, 40 sessions | -0.03 (-0.2) | -0.04 (-0.2) |
| 200 most traded, 20 sessions | -0.20 (-1.2) | -0.11 (-0.5) |
| 200 most traded, 40 sessions | -0.33 (-1.2) | -0.20 (-0.6) |
| never seen, ranks 1,001 to 2,000, 20 sessions | +0.08 (0.7) | +0.03 (0.2) |
| never seen, ranks 1,001 to 2,000, 40 sessions | +0.25 (1.4) | +0.12 (0.6) |

| Line | |
|---|---|
| 1. 1-1,000 above 0 at 20 sessions (t 1.65) and at 40, and in the check years | fails |
| 2. the 200 most traded above 0 in both windows at both | fails |
| 3. never seen, ranks 1,001 to 2,000: above 0 at 20 (t 1.65) and at 40 | fails (+0.08, t 0.7) |
| 4. better than 95% of 200 random marks | fails (better than 44%) |
| 5. better than the 12-month change alone | fails |
| 6. money: twenty favourites of the 200 ahead of the average share | fails: +2.4% a year against +11.5% |

Money with 0.8% costs: -1.8% a year; a day late: +1.7%; changed every 40 sessions: +7.6% against +11.4%. All behind the list.

## Is it a mistake in the data?
Checked before the verdict was believed (`align133.out`): in every year from 2004 to 2026 the biggest move of a share stands on its report session (about 3 to 5 times a usual day), also after 2020. So the boxes are right. What is gone is the money in them. I did not test why. A likely reason is that machines now read each report within seconds, and the price is finished with it on the same day.

## What this taught
Fifteen good years, t 3.7, four lines held, and the next seven years gave nothing. **That is why a mark is not put on the map before it has passed years nobody looked at.** If the exam had been skipped, this one would be on the page now.

## Files
`PREREG.md` (with the exam's lines, written before anything after 2019 was opened), `filings133.py` (reader), `facts133.py`, `test133.py` (clock and report sessions by hand), `judge133.py/.out/.json`, `fair133.py/.out`, `align133.py/.out`, `cut133.py/.out` (no look-ahead: with 413,748 later reports and all later prices taken out, 237,116 figures of the last 12 evenings are the same, 0 different), `exam133.py/.out/.json`, `exam133_rehearsal.*` (the same code on 2013-19: 5 of 6 lines; the money line failed there already).
