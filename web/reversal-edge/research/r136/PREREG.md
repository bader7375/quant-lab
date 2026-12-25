# Round 136 plan: how far will a share move? (written and pushed on 25 December 2026, before any forecast was computed)

**The request.** "I want to add third in stocks called Usoption. This class I want to pick to predict two things stocks will not fall/rise more by percentage (I chose the percentage). Here i could sell puts and sell calls. Volatility is predictable thing. So make stratey that works based on this concept. Keep saudi and us200 as it is."

This round answers the first half: **can it be said in advance how likely a US share is to stay above a floor (X% below today's close) and below a ceiling (X% above) until a date, for the percentage and the date the user picks?**
Round 137 answers the second half: does selling puts and calls with this knowledge earn money at real option prices. A good forecast alone earns nothing: the option's price already holds a forecast.

## What was already looked at
Nothing on this question. That 2020 had a crash and 2022 a long fall is known and cannot be unlearned. No setting below was chosen by looking at 2020-26.

## Data
Prices: the 3,730 US shares of round 131 (Yahoo: open, high, low, close, volume), from 2003. Report dates: the arrival times of round 133 (official service of the US regulator, 8-K item 2.02, since August 2004). Other countries: the 42 markets of round 134.
**Weakness: companies that no longer trade are missing**, so great falls are a little too rare here. Round 137 checks the promises again on a list that contains the dead, if that list becomes available.
**The busy list** (what the page shows): every evening the 200 shares with the highest money traded x square root of their daily swing, out of the 1,000 most traded that could be bought (round 135). Every fifth evening is used.

## The question, exactly
Evening t, last close C. Time h = sessions until the date. Floor broken: the close h sessions later is more than X% below C. Ceiling broken: more than X% above C. Times 5, 10, 21, 42 sessions; percentages 5, 10, 15, 20: with the two sides 32 questions.

## How the forecast is made
1. **The usual day.** Swing of one day = overnight move squared + the part from the day's open, high, low and close (Garman-Klass), averaged over 5, 10, 21, 63 and 250 sessions; the same for the whole list (its middle share).
2. **Reports of results.** Days of results move far more than others. They are taken out of the usual day and added again when a report is expected inside the time. *Expected*, not known: last year's report of the same quarter plus 52 weeks; the chance that it really falls inside is learned from old years. So nothing is used that was not known that evening. Its size: the share's own report days of the last 400 sessions, pulled towards the average share.
3. A formula turns this into the expected swing until the date.
4. **The tail table.** How often a share ended 1, 1.5, 2, 3 ... expected swings lower or higher in the past, for each time, with and without a report, for calm, middle and wild shares. That gives the chance for every X, not only the four of the test.

Every January everything is taught again on all earlier years from 2005 (a gap of 45 sessions). List for teaching: the 1,000 most traded, every fifth evening.

## Versions
Yardsticks: **B** the swing of the last 60 closes and the bell curve (what most calculators do). **H** the share's own past: how often it broke that level in its last 500 sessions (with 2 of 20 made-up average cases so that it never says never).
- **L** ladder: the five averages, own and of the list (a straight line in logarithms, as in Corsi's HAR). No reports.
- **LR** = L + reports.
- **A** = LR + ten more facts: stretch, its size, distance from the year's high, price, money traded a day, jumpiness, share of the swing that comes overnight, swing of the average of the list over 21 and 63 sessions, its last three days.
- **M** the same facts as A, learned by decision trees (LightGBM, 31 leaves, 400 trees, step 0.03, 50% of facts and rows a tree, at least 1,000 rows a leaf); its tail table comes from its own forecasts of years it had not seen.
- **AM** the average of A and M.
Five versions, nothing else is tried. For information only: A plus the VIX (the page does not get the VIX every day).

**Measure:** the log-loss (the usual mark for chances: it punishes a confident promise that breaks) in every one of the 32 questions, divided by the log-loss of always saying the long-term average; the mean of the 32. t-values over evenings with the overlap allowed for (lag 9).
**Choice, on 2013-19 only:** the lowest mean on the busy list; a simpler version within 0.005 of the best wins (order L, LR, A, AM, M).

**Gate on 2013-19** (else stop): the chosen version is better than B and than H for floors and for ceilings, in 2013-16 and in 2017-19, with t of 2 or more over the seven years; and in no group of promises (50-70, 70-80, 80-90, 90-95, 95-98, 98-100 of 100, all questions together, floors and ceilings apart, at least 500 cases) does it come true more than 2 points less often than promised.

## The exam: 2020-26 with the check on 2023-26, opened once, for the chosen version only
1. **Honest:** in no group of promises from 80 of 100 upwards does it come true more than 2 points less often than promised; floors and ceilings apart, both windows.
2. **Better than the yardsticks** B and H, floors and ceilings: t of 2 or more in 2020-26, better in 2023-26.
3. **It sorts:** 10% and 21 sessions: the 20 safest of the 200 break less than half as often as the average share; both sides, both windows.
4. **With a report inside the time:** promises of 80 and more come true at most 3 points less often than promised; both sides, both windows.
5. **Never taught:** times of 7, 15 and 30 sessions, and percentages of 7 and 12: honest as in line 1. Shares ranked 201 to 1,000 of the busy order: honest as in line 1.
6. **Other countries:** the US-taught version unchanged on the 42 other markets (no reports known there): better than B in more than half of the markets and over all, and promises of 80 and more come true at most 3 points less often than promised over all.
Reported whatever comes: the ten worst months for the twenty safest shares (breaks come together), the chance to touch the level on the way, how far below the floor it ended when it broke, and a shuffled lesson (must be no better than the long-term average).
Cut-data test: facts and forecasts of five evenings, rebuilt from tables cut at that evening, must be the same.

**If all six hold** the page may show the chance as a promise with its record beside it. **If line 1 or 4 fails** the page shows the lower figure that came true instead of the promise, and says so. If line 2 or 3 fails there is no third class with a forecast.
Nothing traded, no scheduled task and neither the Saudi nor the US 200 side changes.

My guess before looking: lines 2 and 3 nine in ten; line 1 seven in ten (the crash of 2020 breaks many floors at once); all six together one in two.

## Written on 25 December 2026, 13:42 UTC, after the choice on 2013-19 and before anything after 2019 was opened for this question
Marks on 2013-19 (loss divided by the loss of always saying the long-term average, lower is better): B 0.900, H 0.931, L 0.858, LR 0.850, **A 0.845**, AM 0.844, M 0.846. For information: A with the VIX 0.844, A taught with shuffled results 1.038 (worse than saying nothing).
The best is AM; the simplest version within 0.005 of it is **A**, the straight-line formula. That is the chosen version. The learning machine adds nothing worth its size. Gate: passed (better than B and H in every window, t 5.3, 10.3, 4.1 and 6.9; no group of promises more than 1.9 points short).
Details fixed before opening: "with a report inside" = the chance of a report inside the time is 50 or more of 100, as the page knows it that evening. Other times: straight lines between the four taught times, in the logarithm of the time. In other countries the price of a share says nothing (other money), so the middle price of the US list is used.

## The first exam (2020-26), written on 25 December 2026, 13:50 UTC: failed
Lines 3 (it sorts) and 6 (other countries) hold. Lines 1, 4 and 5 fail by up to 1.7 points more than allowed (promises of 85 came true 83 times, ceilings 82 since 2023), line 2 fails by a hair (floors against the bell curve: better by 0.061, t 1.9 instead of 2). By the rule above **this version does not go on the page.**
What the opened years show: the size of the moves was forecast well in every year (came against expected: within 5%, except 2020 +10%); the errors of single years come from the direction of the market, which nobody can forecast (floors 6 points short in 2022, ceilings 6 points short in 2010); shares that move more than 3% a day were promised too much; since 2020 all moves were about 5% larger than expected.

## Second attempt (one repair, a fresh exam), written before any number of it was computed
**The repair.** The formula stays A. Changed is only the tail table (step 4): (R1) a fourth level of wildness, 7% a day, beside 1.2, 2.2 and 4; (R2) made anew every quarter from the formula's own forecasts of the last 2 years, the last 4 years or all years; (R3) from the 1,000 most traded or from the busy list alone. Six versions, nothing else.
**Choice on 2010-19:** the lowest average distance between promised and came true, floors and ceilings taken together (so that the direction of a year cancels), over the years and the four groups of promises from 80 upwards; the loss may not be more than 0.002 above that of the old table. Equal within 0.05 points: the longer memory, then the 1,000.
**The fresh exam: US shares 1994-2004.** Never used for this question. It holds a boom, a crash (2000-02) and very wild shares. The formula is taught each January from 1985 on, without reports (their calendar starts in August 2004). Lines 1, 2, 3 and 5 as above, word for word, windows 1994-2004 and 2000-04 instead of 2020-26 and 2023-26.
**2020-26 is no longer an exam**: it has been seen. The repaired version is shown there too, with the same lines, marked "already seen".
**Decision.** The third class gets the forecast only if lines 2 and 3 hold in the fresh years **and** the repaired version is better than B and H for floors and ceilings in 2020-26 and in 2023-26. The number on the page is the promise only where line 1 holds in the fresh years and in 2020-26, floors and ceilings apart; otherwise the page shows the lowest figure that came true for such a promise in 1994-2004, 2013-19, 2020-26 or 2023-26. The worst year stands beside it in any case.
If this fails too, there is no third attempt: the page may then sort the shares, but it gives no chance.
My guess: lines 2 and 3 nine in ten; line 1 one in three, because of the direction of the market.
