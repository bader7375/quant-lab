# Round 131 plan: a stock score for the US side of the map (written and pushed on 25 December 2026, before any result was computed)

**The request.** "Now I want to improve picking stocks like saudi for us market in the map. I want somthing to favor stock picks. Something very advanced but not overfitting."
The Saudi map has a learned stock score as its height. The US map has only the stretch: nothing there says which share to favour. This round tries to build that score.

## What was already looked at (so it cannot be a clean exam any more)
Round 112 and 119 looked at 2020-26 for the **200 most traded** US shares with the Saudi recipe (42 price facts, taught on those 200), with nine more facts, with other learners up to 2019, and with 17 single ideas. Weak links: +1.8 to +4.3 (Saudi +11 to +16).
Never looked at for a stock score: US shares ranked 201 to 1,000 by trading after 2019, and a US-taught score in any other country.

## Data
2,674 US shares with prices before 2020 (4,100 to today), Yahoo, lists and cleaning of rounds 107 and 111. Every fifth evening from 1971, only shares that could be bought: 250 sessions of history, at least 2 million dollars a day in today's money (5% a year less going back), no one-day move above 60% in 250 sessions.
**Weakness: companies that no longer trade are missing.** So wild and fallen shares look better here than they were. Three guards: (1) for 28 of the 48 facts the direction is fixed beforehand from published research on complete databases, and the learner is not allowed to turn it round, so it cannot learn "wild is good" or "fallen is good" from the missing dead;
(2) company size, price level and age are not used at all; (3) every result is also measured inside groups of equal wildness and equal 12-month change.

## The 48 facts (`facts131.py`), price and volume only, all known at the evening's close
trend (11): 12-month, 6-month, "months 12 to 7" and 3-month change, change not explained by the market, distance from the one-year high and its age, steadiness of the climb, 200- and 50-day averages, slope x straightness. dip (6): own change over 1, 5 and 20 days, change of years 3 to 2, stretch and distance from the 20-day low.
calm (10): swing over 250, 60 and 20 days, own swing, beta, best days, skew, share of the swing that is downward, worst day, daily range. money (6): volume jump, volume trend, share of money traded on rising days, place of the close in the day's range, price-volume link, unsteadiness of volume.
night (4): change overnight and in the session, 20 and 250 days. news (4): the reaction on the busiest day of the quarter (stands for the day of the results), its age and size, the average of four quarters. group (7): season, sector trend and dip, look-alikes over 5, 20 and 120 days, change against the own sector.
Each is used as the share's place in that evening's list. Directions and sources: `facts131.py`, `RESULTS.md`.

## Step 1: years up to 2019 only (2020-26 is not loaded)
Taught anew every January from 1994 to 2019 on all earlier years (from 1975), a gap of 122 sessions before the first judged evening, every evening the same weight. Settings are fixed here and not tuned.
- **E**: nothing learned. Each fact with a fixed direction votes, equal votes inside a family, equal votes for the families.
- **L**: a straight line with a pull to zero that must respect the directions. **M**: decision trees (LightGBM, 16 leaves, 300 trees, step 0.03, 40% of the facts and 50% of the rows a tree, at least 1% of the rows in a leaf, three seeds) that must respect the directions. **ML**: equal votes of L and M.
- Taught on the 1,000 most traded shares of each evening or on all. Aim: the share's place over the next 40 sessions, or the average of its places over 20, 40, 60 and 120 sessions.
So 1 + 3 x 2 x 2 = **13 versions that may win**. For information only, because they could learn the missing dead: **T** (trees without directions) and **N** (five small neural nets), taught on the 1,000, second aim. Yardsticks: 12-month change alone, nearness to the one-year high alone, round 112's recipe on its 200 shares.

**Measured** every fifth evening over the next 40 sessions (buy at the next open): *favourites* = average result of the highest fifth minus the average of the whole list, in points; *link* = rank link x 100. Lists: the 200 most traded (what the map shows), 201 to 1,000, and 1 to 1,000. Eras 1994-2003, 2004-12, 2013-19. t-values for overlapping weeks (lag 8).
**The choice:** the version with the highest t-value of *favourites* on the 1-1,000 list over 1994-2019 among those above 0 in all three eras; versions within 0.3 of the best count as equal, then the simplest wins (E, L, M, ML; then the 1,000; then the 40 sessions).
**Gate to go on:** (a) t of 2 or more over 1994-2019 on 1-1,000 and above 0 in each era; (b) on the 200 most traded above 0 in at least two of three eras and over all; (c) *link* inside groups of equal wildness and equal 12-month change above 0 in all three eras; (d) better than 12-month change alone.
Also computed: the chance that this kind of choice picks luck (Bailey and Lopez de Prado's test: 16 blocks of time, every split into halves; "probability of backtest overfitting"), the same lessons with shuffled results (must give nothing), and the cut-data test (facts rebuilt from files cut at three dates must be the same).

## Step 1b: company filings (only if the user allows the regulator's site)
Yahoo keeps four yearly accounts, too few to test. The US regulator (SEC) keeps every filing with its date. If the user allows it, a second expert is taught from those, with its own plan written before any number, on 2010-2019 only. 2020-26 stays closed until everything is frozen.

## Step 2: the exam, opened once, 2020-26 with a check on 2023-26
The frozen version, taught each January as before. All six must hold:
1. US 1-1,000: favourites above 0 in 2020-26 with t 1.65 or more, and above 0 in 2023-26.
2. US 200 most traded: favourites above 0 in both.
3. **Countries it never saw:** the US-taught score, unchanged, on the large shares of the 42 other markets on my disk (24 of round 72, 18 of round 107): favourites above 0 in 2020-26 with t 1.65 or more over all markets, and above 0 in more than half of them.
4. Luck: better on 1-1,000 than 95% of 200 random scores with the same habits (each share gets another share's score).
5. Better on 1-1,000 than 12-month change alone.
6. A basket of the 20 highest of the 200 most traded, renewed every 40 sessions (four starting weeks averaged), after 0.4% a round trip: ahead of the average share of the list in 2020-26 and in 2023-26; still ahead with 0.8% and a day late.

**If all hold:** the score becomes the height of the US map, with a list of favourites, on paper, with a sealed report card from the first evening on. **If one fails:** that is what the page says, and the map does not get this score as a recommendation.
Not touched: any trading rule, the live system, any scheduled task.

My guess before looking: 1 in 2 to reach the exam, 1 in 5 to pass all six. US shares are far harder than Saudi ones; an honest success here is small, about half a point to one point over eight weeks.

## Addendum, 25 December 2026, 10:24 UTC: a second attempt, written before the first one was judged
The yearly lessons were still running when this was written; no learned version had been judged. It is used **only if the 13 versions above fail their gate**.
**Why.** The first table (every fact alone) shows that price facts come and go: what paid until 2003 paid nothing later. A fixed recipe cannot follow that. Published work says that facts which paid lately tend to go on paying for a while ("factor momentum": Ehsani and Linnainmaa 2022), and that following winners fails after market falls (Cooper, Gutierrez, Hameed 2004; Daniel and Moskowitz 2016).
**What.** All 48 facts vote every evening, on the 1,000 most traded shares. The weight of a fact is its average link with the 40-session results over the last 12, 36 or 60 months, counting only results that are already known that evening (41 sessions back or older). A fact with a fixed direction gets weight 0 while its recent link points the other way. Inside a family the weighted votes are averaged; the families are added.
Versions: **A12, A36, A60**, and **AV** (equal votes of the three); and the same four with the trend family silent while the market (the list's average share) stands below its own average of the last 250 sessions: **W12, W36, W60, WV**. Eight versions, nothing else.
**Choice:** as above, the simplest within 0.3 (order: AV, A36, A12, A60, WV, W36, W12, W60). **Gate:** the same four lines, but because it is the second attempt t must be **2.3** or more. The chance of picking luck is counted over all versions of both attempts together.
