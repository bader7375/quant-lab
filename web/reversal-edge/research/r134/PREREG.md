# Round 134 plan: which US shares to favour for the next two weeks (written on 25 December 2026, before anything of this round was computed)

**Why another round.** Rounds 131 to 133 look for a US score over **eight weeks**, the time the Saudi score works on. Prices alone failed (round 131), official accounts failed (round 132: +0.75 points in 2011-15, -0.09 in 2016-19), round 133 is not judged yet.
What those rounds promised stays: if they fail, the US map gets no eight-week score. This round asks another question, about **two weeks**, because that is the time on which something did pass in US shares:
rounds 107 to 111 bought short dips of strong shares in calm weather, and deep falls in bad weather, and sold at the bounce (about ten sessions). That rule names a few shares a week. The question here: can every share of the map get a mark for the same two weeks, so that the best picks stand out every evening?

## What was already seen (so parts of the exam are not clean)
- The rule of round 107 was opened on 955 US shares written from memory, 2004-26 (+0.82% a trade in 2013-19, +1.46% in 2020-26, after costs). Rounds 108, 109 and 111 opened the 100 most traded US shares for 1972-2026.
- So "a dip in a strong share did well in US shares in 2020-26" is known. A mark made of the same thing will probably do well there too: lines 1, 2 and 6 of the exam are a check, not a proof. **New are:** the shares ranked 1,001 to 2,000 by trading (never used), the marks of all the other shares, every fact below except strength, stretch and weather, and the comparison with luck.
- `learn107.py` taught trees which dips bounce, on 21 foreign markets until 2019: the best fifth of dips made +1.9% a trade, the others 0 to +0.6%, but an account did not do better with it than with the plain order.

## Data
US: every share of rounds 107 and 111 (`panel131`, 2,674 shares before 2020), lists and "could be bought" as in round 131; every evening. Other countries: the 42 markets of round 131, only for the lessons. Nothing after 2019 is read before the exam. Weakness as always: dead companies are missing.
Only daily open, high, low and close of the last 255 sessions are used, no volume: the page has exactly these for its US shares, so it can work out the marks by itself, and no scheduled task has to change.

## The 13 facts (known at the close; "swing" = the share's own usual daily move over 60 sessions, measured before the move)
| Fact | | Direction the learner must respect |
|---|---|---|
| up120 | change over 120 sessions, as a place in the evening's list | more is better |
| up250 | change of months 12 to 2, place | more is better |
| high | distance from the one-year high, place | none |
| z3 | move of the last 3 sessions in swings (a dip is below 0) | less is better |
| own3 | the same without the part the market explains | none |
| S | stretch of the map: average of the moves over 10, 20 and 60 sessions in swings | none |
| jump | the worst single day of the last 3, in swings (a jump speaks for news) | none |
| gap3 | the part of the last 3 sessions that came overnight, in swings | none |
| low | where the close stands in the range of the last 3 sessions (0 = at the low) | none |
| wild | usual daily swing, place | less is better (guards against the missing dead) |
| weather | the market's 60 sessions in its own swings (calm above -0.59), from the 200 most traded | none |
| mdip | the market's last 3 sessions in its own swings | none |
| crowd | how many shares of the list are in a dip (z3 at -1.5 or lower) | none |

## Versions that may win (3)
- **R**, nothing learned: calm weather: place of up120 (0 to 1) x normal(-z3); other weather: normal(-S). "normal" turns swings into 0 to 1 (the bell curve). The mark is the share's place in the evening's list.
- **T**, learned: decision trees (LightGBM, 8 leaves, 200 trees, step 0.05, 60% of the facts and 50% of the rows a tree, at least 0.5% of the rows in a leaf, three seeds averaged), aim: result of the next 10 sessions minus the list's average, cut at +-20%. Taught anew every January on all earlier years: US 1-1,000 from 1980 and the other countries from 1997, every third evening, a gap of 25 sessions, each market-evening the same weight. These settings are fixed here and will not be tuned.
- **RT**: equal votes of the two places.
For information: T taught on the US only; T taught on the other countries only.

## Measured
Every evening, buy at the next open, sell at the open 10 sessions later, against the average share of the same list the same evening. *Favourites* = highest tenth of the marks. *Picks* = highest 2.5% (5 of 200). *Link* = rank link x 100. Lists 1-200, 201-1,000, 1-1,000. Eras 2004-12 and 2013-19; 1980-2003 for information (R only). t-values for overlapping evenings (lag 20).
Neighbours for information: 5 and 20 sessions, and "sold at the bounce" (first close with z3 above +1, or after 20 sessions).
**Choice:** the highest t of the favourites on 1-1,000 over 2004-19; within 0.5 of the best the simplest wins (R, T, RT).
**Gate:** (a) favourites above 0 in both eras with t of **3** or more over 2004-19 on 1-1,000 (a high bar: it is the fourth US attempt of the day and the idea is not new); (b) above 0 on the 200 most traded in both eras; (c) link above 0 in both eras inside groups of equal wildness and equal 12-month change; (d) better than strength alone and than the dip alone;
(e) the picks of the 200 most traded beat the average share by more than the 0.4 points a trade costs, in both eras.
If the gate fails, the round ends, 2020-26 is not opened, and the US map gets no mark.

## The exam, once: 2020-26 with a check on 2023-26 (T taught each January as before)
1. 1-1,000: favourites above 0 in 2020-26 with t 2 or more, and above 0 in 2023-26.
2. The 200 most traded: favourites above 0 in both.
3. **Never seen: shares ranked 1,001 to 2,000:** favourites above 0 in 2020-26 with t 1.65 or more, and above 0 in 2023-26.
4. Luck: on 1-1,000 better than 95% of 200 random marks with the same habits (each share gets another share's marks).
5. Better on 1-1,000 than strength alone and than the dip alone.
6. Money, the 200 most traded: buy the picks (mark 97.5 or more), best first, at most 3 a day, 20 places of 5%, sell at the bounce or after 20 sessions. The mean trade after 0.4% beats the average share over the same days in 2020-26 and in 2023-26; it is still above 0 with 0.8% and a day late; and the account makes money in both.
**If all hold:** the mark becomes the height of the US map, with a list of favourites, plain reasons and a sealed report card, on paper. **If one fails:** the page says so and the map gets no such recommendation.
Not touched: any trading rule, Rebound 100, the live system, any scheduled task.

My guess before looking: 2 in 3 that something passes the gate, 1 in 2 that it passes the exam (partly because the years were seen), and that R will be chosen.

## Addendum, 25 December 2026, 11:01 UTC: joining it with round 133 (written before any mark of this round was judged)
Round 133 passed its gate on 2005-19 (moves without a company report come back, moves with one go on; favourites over 20 sessions +0.19 points, t 3.7; among the companies that file reports alone +0.20, t 4.4, the lowest fifth -0.19, `../r133/fair133.out`). It is steady but small: alone it cannot pay for trading.
So one joined mark is judged on the old years before anything is opened:
- **J** = equal votes of Q's place (round 133, its four facts worked out on every evening) and the place of the version this round chooses (R, T or RT). A company without reports gets the middle from Q.
- J is taken if, on 1-1,000 over 10 sessions and 2005-19, it passes the same gate (a) to (e) and its favourites have both a higher average and a higher t than each of its two parts. Then **J is what goes into the exam**, with the six lines above; its parts are shown for information.
- If J is not better, the version of this round goes into the exam alone (if it passed its gate), and Q gets the exam registered in round 133.
The exam opens 2020-26 once for all of them together.
