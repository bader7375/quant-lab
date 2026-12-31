# Round 151: walk-forward, VWAP ideas, footprints. The footprints passed, the VWAP rules did not, and Strategy A's settings are ordinary

**In four sentences.** (1) Walk-forward test of the rule you trade: its idea stands (all 1,536 versions of it made money in 2016-26), but today's exact settings are partly hindsight:
since 2020 they are an average version, so expect the middle, about +1.2% a year on the whole account. (2) No VWAP rule is worth trading: the rule that looked best each January
promised +2.2% a trade over the average share and paid -1.4% (2020-26: promised +2.3%, paid -1.2%). (3) Volume does not make a better line than a plain average. (4) But three footprints of big money, put together, do say which Saudi shares do a little better
in the next weeks; that held on seven years never looked at before and in 33 of 41 other countries. It is a sign, not a trade.

Opened once on 31 December 2026, after `PREREG.md` was pushed. Panel up to 23 December 2026.

## A. The walk-forward of Strategy A (growth a year / worst fall of the whole account, idle money earns nothing, 0.4% a round trip)

| | 2016-26 | 2020-26 | 2023-26 |
|---|---|---|---|
| today's rule | +2.4 / 3.8 | +1.2 / 3.8 | +1.1 / 3.1 |
| **the walk: every January the best setting of the past** | **+0.8 / 4.6** | **+0.5 / 4.6** | **+0.1 / 1.6** |
| the walk, last five years only | +1.1 / 4.1 | +1.0 / 1.5 | +0.7 / 1.5 |
| the walk, a setting together with its neighbours | +1.7 / 3.4 | +0.8 / 3.4 | +0.1 / 1.6 |
| the middle setting of all 1,536 | +2.0 / 4.2 | +1.2 / 4.1 | +1.3 / 2.5 |
| nobody chooses: the money spread over all 1,536 | +2.0 / 3.2 | +1.2 / 3.2 | +1.3 / 1.9 |
| today's setting is better than ... of the settings | 83 of 100 | 51 of 100 | 36 of 100 |
| settings that made money | 100 of 100 | 100 of 100 | 99 of 100 |

| Line of the plan | Came | |
|---|---|---|
| 1. The walk makes money in all three windows | +0.8, +0.5, +0.1 | holds, barely |
| 2. It keeps half of today's growth per worst fall, 2016-26 | 0.16 against 0.63 | **fails** |
| 3. Choices close to today's in 6 of 11 Januaries | 6 | holds, barely |
| 4. The best of one half is below the middle in the other half in under 40 of 100 splits | 41.8 of 100 (3,432 splits) | **fails** |

What it means. The rule trades rarely (about 15 trades a year), so "best so far" is mostly luck: 42 of 100 times the best setting of one half of the years was below average in the other half (50 = pure luck).
A yearly re-choice is therefore the wrong tool for this rule, and nobody should tune it. That also holds for today's setting: its +2.4% since 2016 contains the good year 2016 and some hindsight.
**Nothing in the live rule changes**; the number to expect is the middle of the menu.
At 0.8% costs: today +2.3 / 3.8, the walk +1.7 / 4.6 in 2016-26. A day late: +2.6 / 3.7 and +1.6 / 3.6. (The walk moves that much because of one single choice: with 0.8% costs January 2016 picked another setting and made +12.3% that year instead of +1.9%. Again luck.)
Price-only rule on 2004-19 (library; the choices start in 2007): 2007-19 today's setting +1.6 / 14.4, the walk +1.2 / 15.6, the middle +0.6 / 14.8; below the middle in 50.1 of 100 splits.

**Would spreading help?** (`spread151.py`, information; these years are known for this rule.) The same rule at four depths x four market states x four holding times x three sizes at once:
2013-19 +2.4 / 4.9 (today +2.6 / 5.9), 2020-26 +1.3 / 2.6 (+1.2 / 3.8), 2023-26 +1.3 / 2.3 (+1.1 / 3.1). Smoother. But on 2004-19 with prices only: +0.8 / 14.1 against +1.3 / 14.4. No reason to change.
What each single choice was worth: the most volatile share first is the only choice that helped in every window (+0.3, +0.2, +0.1, +0.2 points a year); the calmest first hurt in every window. How long to hold turned round:
60 sessions best in 2013-19, 30 best since 2020.

## B. The VWAP family, walk-forward (576 rules: 8 lines, SD or ATR bands, 5 behaviours; after 0.4%, over the average share)

| each January the best ... rules of the last five years | practice 2009-19 | 2020-26 | 2023-26 |
|---|---|---|---|
| best 1 | -1.44 | +0.61 (t 1.2) | +1.72 (t 1.4) |
| best 5 | -1.56 | +1.32 (t 3.0) | +2.27 (t 2.7) |
| best 20 | -0.72 | +1.05 (t 2.7) | +1.69 (t 2.3) |
| best 20 with plain averages instead of VWAP | -0.58 | +0.80 (t 2.6) | +1.56 (t 2.7) |
| all 576, no choosing (average of the years) | -0.58 | -0.33 | -0.22 |

Lines: best rule with t 2: **fails** (1.2). Best 20 with t 2: holds, which I had not expected. Volume better than plain in 5 of 7 years: **fails** (1 of 7).
Why this is no find: the practice gate had failed, so no VWAP rule could become a candidate (written down before). The good years are the breakouts of 2021-23 (+0.8, +1.1, +3.4), the same with plain averages:
that is the trend effect of rounds 104-106, which the trend book already trades. Buying under the VWAP (bounce, back inside the band) lost against the average share in **every** year 2020-26.
US, 300 largest, 1993-2019: +1.0 in the first ten years, then -0.5 and -1.2.

## C. The footprints (three equal votes; nothing learned)
Late buyers trapped (the month's VWAP above its plain average) = bad. Buyers of the biggest-money day winning (price above the VWAP since that day) = good. Many false breaks downward = bad.

| Saudi, next 20 sessions | practice 2004-19 | **2020-26** | **2023-26** |
|---|---|---|---|
| rank link of the mark | +5.8 (t 5.8) | **+5.7 (t 4.4)** | **+4.8 (t 3.5)** |
| after eight ordinary signs are taken out | +3.0 (t 5.7) | +2.0 (t 2.6) | +1.2 (t 1.0) |
| best fifth over the average share | +0.43 | +0.51 | +0.58 |
| worst fifth over the average share | -0.60 | -0.54 | -0.46 |

| Line of the plan | Came | |
|---|---|---|
| 1. Rank link, t of 2 | +5.7 (t 4.4), since 2023 +4.8 | holds |
| 2. Beyond the ordinary signs, t of 1.65 | +2.0 (t 2.6), since 2023 +1.2 | holds |
| 3. Best fifth above, worst fifth below, both windows | +0.51 / -0.54 and +0.58 / -0.46 | holds |
| 4. Other countries, above 0 in 24 with t 2 | +2.5 (t 4.8), above 0 in 33 of 41 | holds |
| 5. Better than 95 of 100 mixes of the names | 200 of 200 (highest mix +2.0) | holds |
| 6. One evening late | +5.7 (t 4.6) | holds |

**All six hold.** By year: 2020 -0.8, 2021 +11.6, 2022 +9.6, 2023 +5.5, 2024 -0.2, 2025 +4.8, 2026 +9.7.
A second calculation written from scratch (`second151.py`: plain loops on the raw table) gives +5.74 (t 4.4) and +4.92 (t 3.5).

For information. Votes one by one, 2020-26: late +4.9 (t 4.4), day +6.0 (t 4.1), breaks -0.8 (t -0.8: **the vote of the false breaks brought nothing in Saudi since 2020**; abroad +0.9, t 2.2).
5 sessions +3.7, 40 sessions +7.2, 60 sessions +7.3. Next to the live ranker (its own link +11.8): the mark beyond it +3.5 (t 3.1), since 2023 +2.7 (t 2.0); ranker plus half a vote 12.3 against 11.8.
A book of the 20 best, renewed every 20 sessions, against holding every share: +6.7 points a year after 0.4% (t 1.9), +5.3 after 0.8% (t 1.5); since 2023 +8.7 (t 2.4) and +7.4 (t 2.0); practice years +3.5 (t 1.4).

**What it is good for.** The page may show the footprints of a Saudi share beside its VWAP picture, with the size in plain words: the best fifth did half a point better than the average share in a month, the worst fifth half a point worse.
That is about the cost of one trade. It enters no list, no map and no ranker.

## One repair on the way
The first run of line 5 gave no number because a mixed share list can leave fewer than 30 pairs on an evening; those evenings are now left out of the mix. Everything else in the output stayed the same to the last digit.

## Files
`lines151.py` (lines and bands), `family151.py` (576 rules), `walk151.py`, `facts151.py` (40 facts), `feet151.py` (the mark), `live151.py` (Strategy A's menu), `check151.py`, `exam151.py` + `.json`/`.out`, `spread151.py`, `second151.py`.

## Correction (31 December 2026, while making the page)

The plan and the first version of this file said that the best VWAP rule of each January 2009-19 had promised +4.4% a trade **over the average share**. That number was the promise in money after costs. Over the average share the promise was **+2.2%**; what it paid (-1.4%, above 0 in 4 of 11 years) is unchanged. Year by year, 2009-26: `walk151_years.json` (made by `page151.py`). No verdict changes.

## A hole in the data, found while making the page (31 December 2026)
On 31 evenings from March to May 2023 the source gives almost no volume for most Saudi shares (about 1/150 of the usual; four more evenings since July 2025 have none at all). On such days the average price paid simply skips the day. `holes151.py` fills the 31 evenings with each share's usual money and repeats the two exam parts that use volume. No verdict changes:

| | exam | holes filled |
|---|---|---|
| footprint mark, rank link 2020-26 | +5.7 (t 4.4) | +5.7 |
| the year 2023 alone | +5.5 | +5.9 |
| beats shuffled names | 200 of 200 | 200 of 200 |
| book of 20, points a year after 0.4% | +6.7 (t 1.9) | +6.4 (t 1.8) |
| best VWAP rule of each January, 2020-26 | +0.61 (t 1.2) | +0.70 (t 1.4) |
| the best 20, 2020-26 | +1.05 (t 2.7) | +1.06 (t 2.7) |

The exam's own numbers stay the record.
