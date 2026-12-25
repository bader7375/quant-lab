# Round 134 results: which US shares to favour for the next two weeks (25 December 2026)

**Short answer: there is a steady edge, but it is smaller than the cost of a trade.** So by its own rule the round failed, and its years 2020-26 were not opened for a trade of its own. The mark went on to round 135 with a smaller question.

Words: *favourites* = highest tenth of the marks, *picks* = highest 2.5%, both minus the average share of the same evening's list, in points over the next 10 sessions. **t** = how far from luck, about 2 or more is good.

## The marks on the old years (favourites, 1,000 most traded)
| Mark | 2004-12 | 2013-19 | 2004-19 |
|---|---|---|---|
| **R: strong share in a dip in calm weather, deep fall in bad weather (nothing learned)** | +0.28 (2.8) | +0.22 (2.6) | +0.26 (3.8) |
| T: decision trees, taught anew every January | +0.19 (1.6) | +0.16 (1.5) | +0.17 (2.2) |
| RT: both | +0.27 (2.4) | +0.21 (2.2) | +0.24 (3.2) |
| T taught on US shares only (for information) | +0.25 (2.8) | +0.12 (1.3) | +0.19 (2.9) |
| T taught on the other countries only (for information) | +0.19 (1.5) | +0.15 (1.4) | +0.17 (2.0) |
| strength alone | -0.04 | +0.11 | +0.03 (0.3) |
| the dip alone | +0.12 | +0.02 | +0.08 (2.1) |

The learned trees did **not** beat the simple rule. That is the lesson of the round for "very advanced": 4.2 million old examples from 42 countries, and three lines of plain logic did better. R was chosen, as written.

## The gate
| Line | R | J = R + the company reports of round 133 |
|---|---|---|
| favourites above 0 in both eras, t 3 or more | holds (3.8) | holds (5.1) |
| above 0 on the 200 most traded in both | holds | holds |
| holds inside equal groups of wildness and strength | holds | holds |
| better than strength alone, dip alone | holds | holds |
| **picks of the 200 beat the average by more than the 0.40 a trade costs, in both eras** | **fails: +0.32 / +0.31** | **fails: +0.55 / +0.34** |
| J better than each of its two halves | | holds |

What the reports add (picks of R, highest 5%, 200 most traded, 10 sessions): a dip **without** a company report in the last three sessions +0.37 (3.1), **with** one +0.07 (0.6). The 1,000 most traded: +0.31 (3.4) against +0.05 (0.5).

The older years (R, picks of the 200): 1980-89 +0.94, 1990-99 +0.90, 2000-03 +1.40. The edge was three times as large and has shrunk, as published research says such things do.

## A rehearsal of buying the picks (2013-19, code check, R)
After 0.4%: 7.8% a year, worst fall 26%, 64% of the trades won, mean trade +0.40%, which is 0.11 less than the average share made over the same days. With 0.8%: -0.7% a year. That is why line (e) was right to stop it.

## Checks
`test134.py`: every fact and result worked out by hand on made-up prices; cutting the data off changes nothing before the cut. `why134.py` gives the same report facts as round 133 on 622,203 shared rows.

## Files
`PREREG.md` (with the addendum on joining), `facts134.py`, `test134.py`, `learn134.py`, `why134.py`, `judge134.py/.out/.json`, `joined134.out/.json`, `exam134.py`.
