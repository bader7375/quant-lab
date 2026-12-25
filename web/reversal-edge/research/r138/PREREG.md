# Round 138 plan: how can a forecast of the size of moves earn money? (written and pushed on 25 December 2026, before any result was worked out)

**The request.** "So you said it cannot generate money bu selling cal and put. How can make it generate money. Create strategies and find ways. As volatility is forcastable. With managing the tisk."

**Why there is hope after round 137.** Round 137 sold insurance on single shares; it did not pay. Published work says that was the wrong shop: buyers overpay for insurance on the *whole market*, hardly for insurance on single shares (Driessen, Maenhout, Vilkov 2009). The fear futures (bets on the VIX) lose value most of the time because buyers of protection pay for it (Simon, Campasano 2012), and it helps to step aside when the forecast says that fear is *underpriced* (Cheng 2019, "The VIX Premium"; Yang 2024). A second road is to own the market and let the forecast decide how much (Moreira, Muir 2017); there the evidence is mixed (Cederburg and others 2020).

Words: *fear index (VIX)* = the swing of the S&P 500 over the next month that buyers of insurance pay for, in % a year. *VIX3M* = the same for the next three months. *Fear futures* = bets on where the VIX will stand in one or two months. *The fund* = a listed fund that earns half of what the short-term fear futures lose each day, and loses half of what they gain (SVXY). *Bills* = short US government debt, 0.25% a year taken off. *Worst fall* = the deepest drop from a high of the account. *t* = how far from luck, 2 or more is good.

## The two dials (every evening, from closes)
- **My forecast** = the swing of the S&P 500 over the next 21 sessions: a straight line in logarithms from its own mean squared daily moves of the last 5, 21, 63, 126 and 252 sessions, taught each January on all evenings since 1950 whose 21 sessions were over.
- **Price dial:** VIX divided by my forecast. Above 1 = fear costs more than I expect to come.
- **Time dial:** VIX divided by VIX3M. Below 1 = the next month is feared less than the next three. That is the normal, calm state.

## What was already seen
- Rounds 113 and 116 timed the S&P 500 in 2020-26 by the market's momentum (bad), and hedged with a short fund. Round 137 showed the index of selling S&P 500 puts: +9.2% a year in 2020-26 with a fall of 30%.
- No price of a fear future or of a fund on them was ever looked at in this project, and no option on a market fund. Until now I looked only at their dates, and checked up to 2019 that the records fit each other.
- I know from the news that fear jumped in February to March 2020, in August 2024 and in April 2025. No setting below is made for that.

## Strategy A: the insurance seller, with a small part of the money
| version | in the fund while ... |
|---|---|
| A0 | always (yardstick) |
| A1 | the time dial is below 1 |
| A2 | the price dial is above 1 |
| A3 | both |
| A4 | both; and the share is smaller in rough weather: times m / forecast, at most 1 (m = the middle of all earlier forecasts) |
| A5 | both; and the share grows with the overprice: times (price dial - 1) / 0.25, at most 1 |
| A6 | both; and while both are off, the same share in the opposite (half of what fear futures gain) |

- *Practice years:* 17 July 2006 (first VIX3M) to 2019, in two windows, 2006-12 and 2013-19. Prices: Cboe's index of being short fear futures (^SHORTVOL), half of its daily move, less 0.95% a year. Its record is too kind for 5 and 6 February 2018, because the real funds were settled later that evening. There I put in what really hit such funds: fear futures +96.1% on the 5th, -33.8% on the 6th.
- *Orders:* decided on a close, done at the next close in the practice years (the index has no opening price). Cost 0.4% for in and out together. The held share is set right only when it is a quarter or more away from the wanted one. Waiting money in bills.
- *Choice:* growth above bills divided by the worst fall, in both windows; the smaller of the two counts. The highest wins; within a tenth of it the simplest (A1, A2, A3, A5, A4, A6).
- *Share of the account:* the largest of 10, 15, 20, 25% with (a) at most a tenth of the account lost if fear futures double in one night, and (b) a worst fall of at most 10% in 2006-19.

**The exam, once: 2020-26, check 2023-26,** with the real opening prices of the real fund (SVXY), orders at the next open. "Above" means more than the waiting money earned.
1. *It earns:* growth above bills, t of 2 or more in 2020-26; above 0 in 2023-26.
2. *The dials help:* against always holding the same share: a smaller worst fall and more growth for each point of fall in both windows; and more growth in 2020-26 than 90 of 100 copies whose dials are moved to another time.
3. *Better than the plain market:* more growth in both windows than the S&P 500 mixed with bills so that the worst fall is the same.
4. *The risk stays in its cage:* worst fall of the account at most 12.5%, no evening worse than -10%.
5. *It survives:* a session late; 0.8% costs; waiting money earning nothing; all three together: above 0 in both windows.
6. *Neighbours:* each dial's line at 0.95 and 1.05; the same rule on the middle-term fear futures (half against VIXM); on the newer full-size fund at half the share (SVIX, since 2022): above 0 in at least five of six.

**A passes if 1 to 6 hold.** If only 3 fails, the page says that it earned, but the plain market did as well for the same risk.

## Strategy B: own the market, let the forecast decide how much
| version | share of the money in the S&P 500 |
|---|---|
| B1 | m20 / swing of the last 20 sessions, at most 1 (no forecast; yardstick) |
| B2 | m / forecast, at most 1 |
| B3 | (m / forecast) squared, at most 1 |
| B4 | 1, and less only in the roughest fifth of all evenings before: p80 / forecast |
| B5 | 1.5 m / forecast, at most 2 (with a fund that moves twice as much) |

m = the middle, p80 = the 80th of 100 of all earlier forecasts. Orders at the next close, only when the wanted share is 0.1 or more away. Each version is compared with **a constant share of the same average size**: only so one sees what the forecast adds.
- *Practice years:* S&P 500 in 1960-89, 1990-2012, 2013-19. *Choice:* the smallest advantage over the three windows in growth for each point of fall; the largest wins, within a tenth the simplest (B2, B4, B3, B5).
- *The exam:* 23 share indexes of other countries, with the S&P 500's formula unchanged, 2020-26 and 2023-26 (never opened for this question); and the S&P 500 in 1928-49 (never used). The S&P 500 in 2020-26 is shown beside it, but it was seen before.
  1. smaller worst fall than the constant share in at least three quarters of the countries in 2020-26, and in 1928-49 in the US;
  2. growth not smaller than that of the constant share, on average over the countries, in 2020-26 and 2023-26;
  3. both still so a session late and with 0.8% costs.

## Strategy C: insurance on the whole market, with a floor under the loss (real option prices)
**One version, fixed now. For information:** the years were partly seen (the put index above), so it can be called "promising" at best, never "passed".
- The three broad market funds SPY, DIA, MDY; every second week, last evening with quotes; only while the dials chosen in A are on.
- Sell the put nearest 5% below the price (3 to 7), ending in about 30 days (20 to 45); buy the put nearest 5 points lower (3 to 8 lower) with the same end. So the most one can lose is known on the first day.
- Sold at the bid and bought at the ask of the next evening with quotes, held to the end, 0.65 dollar a contract and leg. Source as in round 137.
- Shown: result for each 100 at risk, 2020-26 and 2023-26, with t; with the dials off; without the bought put; one evening late; double cost; the same on 17 funds of single industries.

## For every strategy
Cut-data test (dials made again from data that end on that evening), a second calculation written separately, every version reported. For information: a choice made anew each January, the strategies together in one account, and beside the user's own plan.
Whatever comes: nothing is traded, no scheduled task changes, and the Saudi and US 200 pages stay as they are.

My guess before looking: A passes all six lines one in three (line 1 five in ten, line 3 five in ten); B holds its three lines one in two; C earns something six in ten.

Sources: [Driessen, Maenhout, Vilkov 2009](https://ideas.repec.org/a/bla/jfinan/v64y2009i3p1377-1406.html), [Simon, Campasano 2012](https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2013-Reading/papers/VIX%20paper_EFMA.pdf), [Cheng 2019](https://ideas.repec.org/a/oup/rfinst/v32y2019i1p180-227..html), [Yang 2024](https://english.phbs.pku.edu.cn/uploadfile/2024/0530/20240530092144610.pdf), [Cederburg and others 2020](https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117), [fear futures +96.1% on 5 February 2018](https://www.prweb.com/releases/vix_spike_and_xiv_termination_invest_in_vol_the_volatility_advisor_explains/prweb15187114.htm).

---
## Addition 1 (25 December 2026, about 19:40 UTC; practice years seen, nothing of 2020-26 opened)
**What the practice years said.** Kept for the record in `design138.json` and `steer138.json`:
- *A1-A6:* none beats "always in" (A0) in both windows. The price dial does not tell when the premium is paid, and the dials switch 8 to 16 times a year, which costs. By the rule above A2 would be the choice, with 10% of the account.
- *B1-B5:* against a constant share of the same average size the steered share falls less in every window (by 3 to 15 points), but it earns no more. For each point of fall the difference is nearly nothing.

**What I then looked at, in the practice years only** (`look138.py`): in which weather the seller is really paid. One picture held in both windows. While the curve is calm (time dial below 1) *and the VIX stands above the middle of all evenings since 1990* (about 18), the half fund earned +43% and +58% a year for its days, 1.4 and 1.5 for each point of swing. With a calm curve and a *low* VIX it earned +21% and +10%, 0.8 and 0.3 for each point, and the great jumps of February 2007 and February 2018 came from there. In plain words: insurance pays when it is dear and the storm is easing, not when it is cheap.

**Two new versions of A, one of B:**
| version | rule |
|---|---|
| A7 | in the fund while the time dial is below 1 and the VIX is above its middle (of all evenings since 1990 before this one) |
| A8 | as A1, but only half the share while the VIX is below its middle |
| B6 | share of the S&P 500 = (price dial / its middle so far) squared, at most 2: own more when fear is dear (practice 1991-2012 and 2013-19 only, VIX starts in 1990) |

- The same choice rule as above, now among A1-A8 (order for "simplest": A1, A2, A7, A3, A8, A5, A4, A6) and among B2-B6 (B6 last).
- A7 was made from what the practice years showed, so its practice result is flattered. Only the exam counts.
- If A7 or A8 is chosen, the neighbours of line 6 are: the time dial's line at 0.95 and 1.05, the middle of the VIX times 0.9 and times 1.1, the middle-term fear futures, the newer fund.
- If B6 is chosen, the exam of B is on the Nasdaq 100 with its own fear index (VXN) and the Dow (VXD) beside the S&P 500, because the other countries' fear indexes cannot be reached; lines 1 and 2 must then hold in all three.
- One more look for information: is A the insurance premium, or only the market's rebound after a storm? Shown as what is left after the S&P 500's part is taken out (a straight line on the same evenings).

## Addition 2 (25 December 2026, about 19:50 UTC; practice years seen, nothing of 2020-26 opened)
A7, A8 and B6 in the practice years: no better by the rule of choice (scores 0.06, 0.07, -0.42; the choice is still A2 and B2). The reason for A7 is the cost of going in and out 12 times a year: the lines are crossed back and forth. So two last versions with **two lines instead of one**, in between nothing is changed:
| version | rule |
|---|---|
| A9 | in when the time dial falls below 0.95, out when it rises above 1 |
| A10 | in when the time dial is below 0.95 and the VIX above its middle; out when the time dial rises above 1 or the VIX falls below 0.85 times its middle |

The lines were not searched: 0.95 because between 0.95 and 1 the seller earned nothing in both windows, 0.85 as a round step. Same rule of choice (A9 after A2, A10 after A7 in the order of simplicity). No further version of A after this. Neighbours if A9 or A10 is chosen: both lines of the time dial 0.05 lower, both 0.05 higher; the middle of the VIX times 0.9, times 1.1 (A9: instead of these two the lines 0.90/1 and 0.95/1.05); the middle-term fear futures; the newer fund.

**What the practice years said to A9 and A10.** A10 is the choice by the rule: score 0.34 against 0.17 of "always in"; both windows above bills (+18.0 and +6.2 at a full share); in the fund on 26 of 100 evenings, 3.6 round trips a year. The largest share that keeps rules (a) and (b) is **20% of the account**: 2006-19 +2.6% a year above bills (t 2.9), worst fall 5.9%, worst evening -1.6%. (Made on these very years, so flattered.) **Frozen: A10 with 20% of the account.**

## Addition 3 (25 December 2026, about 20:00 UTC; practice years seen, nothing of 2020-26 opened)
The steered market (B) loses its growth in one place: the forecast stays high for months after a storm, while the market already recovers. In the practice years the market did well when the forecast was high but the curve calm again (+9% and +31% a year for those days), and only the days with a high forecast *and* an upside-down curve were wild (swing 38 and 22). So one last version, the forecast says when to step back, the curve says when to come back:
| version | rule |
|---|---|
| B7 | share 1 while the curve is calm (the two lines of A9: in below 0.95, out above 1); else m / forecast, at most 1 |

VIX3M starts in July 2006, so B7 is judged on 17 July 2006-2012 and 2013-19, beside B2 on the same two windows. B7 replaces B2 if its smaller advantage of the two is larger. No further version of B after this. In the exam the countries use the American curve (no other can be reached) and their own forecast.

**What the practice years said to B7.** Smaller advantage 0.02 against 0.04 of B2: B2 stays. **Frozen: B2.**

## Frozen (25 December 2026, about 20:20 UTC; nothing of 2020-26 opened)
- **A = A10 with 20% of the account** in the half fund (SVXY). **B = B2.** **C** as above with A10's dials.
- One detail of C, found on 2019: the source seldom quotes the very same pair on the next evening. Then the nearest quoted pair is taken: end at most 7 days away, strikes at most 3% away, both with the same end (the rule of round 137).
- One detail of B: the 1928-49 test is counted from 1930 (the forecast needs a year of prices, its middle another), with the line taught up to 2018, and waiting money earns nothing there (no bill rate that old is at hand). Index closes that jump by more than 15% and are back the next session are misprints and dropped.
- *The machines were tried on the old years* (`exam138.py rehearsal`, `spread138.py rehearsal`; the lines have no meaning there). A10 with the real fund and next-open orders 2012-19: +2.3% a year above bills (t 2.5), worst fall 4.4%. But the S&P 500 with the same worst fall earned more (+4.2% against +2.8%). B2 on the countries 2006-19: smaller falls in 21 of 23, but 0.55% a year less growth.
- *Cut-data test, old years:* 90 evenings, none different. *Second calculation of A, old years:* the same evenings in and out (286 of 2,013), the same forecast, +2.9% against +2.8% a year (it holds half of the old full-size fund, the first one a made-up half fund).
- **My guess now:** A holds lines 1, 2, 4, 5, 6 three in ten, and line 3 one in four. B holds line 1, not line 2. C earns something with the dials on, too few evenings for a t of 2.
