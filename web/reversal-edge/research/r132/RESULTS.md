# Round 132 results: a US score from official company accounts (25 December 2026)

**Short answer: no.** Good companies did better in 2011-15 and no better in 2016-19. The score missed its gate by a hair, but the hair is the honest part: the second half gave nothing. 2020-26 was not opened for it.

Words: *favourites* = the highest fifth of the score minus the average share of the evening's list, in points over the next 40 sessions (eight weeks). **t** = how far from luck, about 2 or more is good.

## What was built
Every account ever filed by 3,368 US companies (6.8 million figures) and 180,540 days of results, from the free service of the US regulator (`data.sec.gov`), each used only from the evening after its filing.
16 facts in four families, with directions fixed by published research, equal votes, nothing learned: quality (profit on its assets, cash, return, honest profit, better margins), news (results better than its own past, the price's reaction), shares (buys back or prints shares, pays out, does not swell), price (cheap for its profit, cash, sales, research).

## The gate (2011-19)
| 1,000 most traded, favourites (t) | 2011-15 | 2016-19 | 2011-19 |
|---|---|---|---|
| **C: against the whole list (the choice)** | +0.75 (4.4) | **-0.09 (-0.4)** | +0.38 (2.4) |
| CS: against its own sector | +0.70 (4.1) | -0.10 (-0.4) | +0.35 (2.4) |
| CN: also among shares that swing as much | +0.56 (4.2) | -0.11 (-0.5) | +0.27 (2.0) |
| 12-month change alone | +0.31 (1.0) | -0.01 (0.0) | +0.17 (0.6) |
| quality family | +0.48 | +0.08 | +0.31 (1.9) |
| news family | +0.59 | +0.18 | +0.41 (3.0) |
| shares family | +0.64 | +0.19 | +0.45 (2.7) |
| price family | +0.35 | 0.00 | +0.19 (1.0) |
| 200 most traded, C | +0.70 (3.3) | -0.04 (-0.2) | +0.38 (2.2) |

| Line | |
|---|---|
| above 0 in 2011-15 and in 2016-19 | **FAILS** |
| t 1.5 or more over nine years | holds (2.4) |
| above 0 on the 200 most traded | holds |
| three of four families above 0 alone | holds |

For information: a straight line that learns the weights each January from 2011 on gave +0.68 in 2014-15 and -0.05 in 2016-19 (`line132.out`). Learning did not help.

What this says: knowing the accounts paid until about 2015. Since then the big funds all read the same accounts by machine, on the same evening. Fits what is published: such patterns lose about half after they are printed.

## Checks
- `test132.py`: a made-up company with 28 filings, every figure worked out by hand, also when it renames its sales line; a figure is used only after its filing day.
- By eye, before any result: AAPL, AMZN, BAC, AMD, CAT, CVX, BA. That found the renamed sales lines of 2018 and wrong share classes; both were repaired before the verdict.
- What is missing: companies that no longer trade, foreign companies (they file other forms), and the purchases by bosses (that part of the regulator's site refuses automated visits, so it was left out).

## Files
`PREREG.md`, `filings132.py` (reader), `facts132.py`, `test132.py`, `score132.py/.out/.json`, `line132.py/.out`, `final132.py` (would have joined the parts, not used).
