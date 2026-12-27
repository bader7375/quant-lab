# Analyst 1 (volatility): report, 26 December 2026

## Short answer

1. **Can the forecast of the size of moves get better? Yes, with one new ingredient: the option's own price.** Share prices alone have little left to give. Trees added nothing in round 136. In [a study of about 1,450 US shares](https://arxiv.org/pdf/2406.08041) learning machines did not beat a simple formula that was fitted well.
2. **Does a better forecast find wrongly priced options after the bid-ask gap? Not at normal costs, says the published evidence.** Of 24 published option signals 17 earned before costs, [none after](https://papers.ssrn.com/abstract=4806038). The logic is plain: the more my forecast listens to the option's price, the less it can find a mistake in it.
3. **What hurts a put seller most is not a wrong size. It is many floors breaking together when the market falls.** In my practice years 5 of 100 evenings caused 51 to 60 of 100 of all payments for broken floors.
4. So all five cards are **tools**. They can prevent losses. None is an income.

Words: a *floor of 90* should hold in 90 of 100 cases. *Error* = the usual measure for swing forecasts (QLIKE), lower is better. *Mark* = loss for wrong chances, lower is better. *t* of 2 or more = probably not luck. "a / b" = 10 / 21 sessions ahead. A = the page's present formula.

## What I computed (practice years only, scripts in my folder)

My files hold no single US shares. So Saudi shares 2007-19 were my laboratory for *methods*. The numbers must be made again for US shares before anything goes on the page. Saudi shares have a daily price limit, so US crashes can cut deeper.

**Table 1. What a promise is worth in bad weather** (`calib.py`, `weather.py`)

| promise | held on average | 8 of 10 quarters | worst year | worst quarter | when the middle share fell 5-10% | when it fell over 10% |
|---|---|---|---|---|---|---|
| 90 | 90.5 / 91.3 | 82-97 / 81-98 | 84 / 82 | 66 / 55 | 63 / 82 | **37 / 48** |
| 95 | 95.4 / 95.9 | 89-99 / 88-100 | 91 / 89 | 79 / 69 | 82 / 93 | 58 / 68 |
| 98 | 98.1 / 98.4 | 95-100 / 97-100 | 96 / 94 | 87 / 83 | 94 / 98 | 75 / 85 |

About 90 of 100 of these ups and downs go with the market's move, which nobody knows that evening (`domino.py`).

**Table 2. Can a clever repair keep the promise of 90?** (`calib.py`)

| repair | a year misses by (points) | worst quarter | distance of the floor | mark against the plain table |
|---|---|---|---|---|
| plain table of all earlier years (as on the page) | 2.6 / 4.2 | 66 / 55 | 9.0% / 13.9% | |
| only the last 2 years | 2.9 / 4.6 | 66 / 56 | 9.0% / 13.7% | 1% / 2% worse |
| separate tables for calm and wild markets | 2.6 / 4.2 | 61 / 46 | 8.7% / 13.4% | 2% / 4% worse |
| self-correcting, slow | 2.7 / 3.9 | 62 / 50 | 9.1% / 14.0% | 2% / 5% worse |
| self-correcting, fast | 1.4 / 1.9 | 70 / 59 | 11.7% / 21.4% | 25% / 54% worse |
| bell curve | 2.2 / 3.4 | 64 / 50 | 8.3% / 12.4% | 1% / 2% better, but its 98 held only 96 |

No repair saves the worst quarter. The fast one only moves the floor far away after the damage. Two more (last 4 years, middle speed) had a worse mark too. For ceilings no repair beat the plain table with t of 2; the bell curve did in 5 of 6 cases (t 2.0 to 2.7).

**Table 3. Twenty floors of 90 on the 20 safest shares: how many break together?** (`domino.py`, `depth.py`; of 100 evenings)

| | each floor counted alone | one common wind (card 1) | what came |
|---|---|---|---|
| no floor broke | 12 | 55 / 58 | 53 / 59 |
| more than 10 broke | 0 | 5 / 5 | 5 / 5 |
| limit that 95 of 100 evenings should respect | 4 broken | 11 broken | |
| evenings that passed it (5 promised) | 14 / 13 | 4 / 4 | |
| a broken floor ended this far below its line | | | 2.6% / 3.5% when up to 5 broke, 5.5% / 8.1% when more than 10 broke |

**Table 4. S&P 500, fear index (VIX) added to a formula from past prices, 2009-19** (`spx_vix.py`, `spx_chance.py`, `weather.py`)

| sessions ahead | error of the swing | mark of ceilings | mark of floors | 5% fall on the way: stormiest evenings, others | average gain after stormiest, calmest evenings |
|---|---|---|---|---|---|
| 5 | 26% lower (t 6.3) | not run | not run | not run | not run |
| 10 | 25% lower (t 5.2) | 4-9% better (t 2.2-2.8) | 0-2% better (t up to 1.4) | 22, 3-10 of 100 | +1.0%, +0.1% |
| 21 | 17% lower (t 3.6) | 3-8% better (t 1.7-2.8) | 1% better (t up to 1.0) | 35, 9-18 of 100 | +1.9%, +0.3% |

**Lesson:** even a much better size forecast hardly improves floors. Direction decides them.

## The cards, best first

The same for all five. *Other side:* option dealers already know the size of moves, so there is no slow payer to live from. *Costs, capacity, trades:* a tool has none of its own. Whoever sells puts with it pays half the gap once if they hold to the end: 3 to 6% of a straddle's price, and I expect more for far puts. In round 137 that was 10 to 15 options every second week, held about 30 days.

### 1. The domino gauge: how many floors break together?

| | |
|---|---|
| Rule | Before selling 20 puts, look at one number: "in 1 of 20 cases more than 11 of these floors break". Sell only what you can pay for then. |
| Numbers in | Each floor's chance p of breaking (from the page). One number r: how strongly all shares feel the same wind. |
| Formula | In wind m (a normal random number) a floor breaks with chance N((N⁻¹(p) − √r·m) / √(1−r)); N = the normal curve. Count the breaks, average over all winds. r = the value that fits all earlier evenings best, taught each January (0.60 to 0.72 at the end of my tests). |
| How to size | Use the depth of a crash, not of a normal month. Example: the worst round lost 21% of the money set aside (February 2020, round 137). Whoever can bear a loss of 5% of the account sets aside less than a quarter of it. |
| What a put seller gains | They know the bad month before it comes, and hold fewer puts. |
| Evidence | Honest in all 16 settings (`domino2.py`): the limit for 95 was passed on 3 to 5 of 100 evenings, the limit for 99 on about 1 or fewer. Counting each floor alone: 5 to 14 and 4 to 10. |
| Link to money | Earns nothing. It keeps one month from eating years. |
| Different from | Round 136 warned in words that breaks come together. As far as the notes show, no round forecast the number. |
| Data | Have; no option prices needed. Practice: US 2005-19. Exam: Saudi and the 41 other markets 2020-26, closed for this question as far as the notes show. US 2020-26 is half seen (February 2020). |
| Worst case | All 20 break. It happened in my practice years. "How much shares moved together lately" did not foresee it (t 1.2 and −0.7). Whether option prices do is disputed ([yes](https://www.netspar.nl/assets/uploads/061_Driessen.pdf), [not beyond a quarter](http://wp.lancs.ac.uk/fofi2018/files/2018/04/FoFI-2017-0033-Lorenzo-Schonleber-1.pdf)). |
| Lines to hold | 1. Limit for 95 passed on 2 to 8 of 100 evenings, limit for 99 on 3 at most. 2. Better than counting alone, t of 2. 3. The same in two of three markets. 4. Also for 5 and 10 puts and floors of 95. |
| **My odds** | **65% as a tool**, 0% as an income |

### 2. Ask the options too

| | |
|---|---|
| Rule | For each share mix two forecasts of the swing: ours, and the one its own options charge. No good quote: ours alone. |
| Numbers in | A = our daily swing until the date. O = daily swing charged by the put and call nearest to the price, middle of bid and ask, from the two end dates around yours (variance × time on a straight line between them). Quotes of the evening before, bid above 0, gap below 30%. R = report expected inside. |
| Formula | ln S = a + b·ln A + c·ln O + d·R. One line per horizon for all shares together, least squares, taught each January on finished windows. a learns how much options ask too much. S then goes into the page's table of chances. |
| How much better | Published: option prices beat past swings in [26 of 34 studies](https://www.aeaweb.org/articles?id=10.1257%2F002205103765762743). S&P 100, with 118 facts, 102 of them from options: squared error [9% lower](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3776915) than the standard formula. Using past swings and options together [adds a real gain](https://onlinelibrary.wiley.com/doi/abs/10.1002/jae.2864). Weaker where options [trade little](https://www.researchgate.net/publication/229863664_Stock_return_dynamics_option_volume_and_the_information_content_of_implied_volatility). My guess for us: error 5 to 10% lower, mark about 0.01 lower. |
| What a put seller gains | A little: in a made-up market 10% less error cuts the breaks of the 20 safest from 3.9 to 3.4 of 100 (`worth.py`). More important, it believes an option that screams: puts paid above 1.6 times our fair price broke 15.2 times of 100, not 6.5 (round 137, seen years). |
| Link to money | None. A forecast that copies the price cannot beat the price. |
| Different from | Round 136 added only the VIX (no gain). Rounds 137 and 142 used the option price as an opponent. Here it is a teacher. |
| Data | Practice: Cboe's indices of Apple, Amazon, Goldman, Google, IBM 2011-19 for b and c; quotes of February to December 2019 for a (the indices use another recipe, so their level does not carry over). Not in my folder, so not tested. Exam: 2020-26, about 1,000 shares, once. **Half seen:** round 142's table already hints at weights near 0.2 for us and 0.8 for the option. |
| Worst case | Old or wide quotes give nonsense for small shares. |
| Lines to hold | 1. Error at least 3% below A, t of 2, also lower since 2023. 2. Mark of floors and ceilings together lower, t of 2. 3. Promises of 85 to 97 true within 2 points. 4. The 20 safest break no more often than A's. 5. Line 1 also for shares ranked 201 to 1,000. |
| **My odds** | **Line 1: 80%. All five: 35%.** Income: 3% |

### 3. Calibrated chances: never show "90" alone

| | |
|---|---|
| Rule | Show the usual range and what is left if the market falls. Whoever wants about 90 even in a bad year takes the line that promises 95. |
| Evidence for it | Table 1: in its worst year the 95 line still held 91 / 89, the 98 line 96 / 94. The price is distance: 12.6% instead of 9.0%, 19.1% instead of 13.9%. Table 2: keep the plain table, no clever repair. |
| Show it like this | "**90 of 100.** Usual quarter 82 to 97. Worst quarter 66. If the market falls more than 10%: 37." (Saudi numbers, only as a pattern) |
| Formula | (a) Range: 8 of 10 past quarters, and the worst. (b) Weather row: how many held when the market fell 5-10% and over 10%. (c) Second opinion: the options' chance pO = N(−d2) + e^(rT) · vega · (slope of the charged swing from strike to strike). Then logit p = a + b·logit pA + c·logit pO, floors and ceilings apart, taught each January. |
| Published | Dow shares: option-based chances, corrected for fear, best in [87% of comparisons](https://eprints.lancs.ac.uk/id/eprint/85884). Raw ones ["cry wolf"](https://personal.lse.ac.uk/martiniw/oib_martin_shi_latest.pdf) in crises. The average of two honest forecasts is [no longer honest](https://arxiv.org/abs/1106.1638), so the mix must be taught. |
| What a put seller gains | No false comfort: 91 of 100 on average, but 48 when the market falls hard. |
| Link to money | None. It prevents positions that are too big. |
| Different from | The page shows one lowest figure per promise (round 136). New: range, weather row, second opinion. |
| Data | (a), (b): have. Practice US 2005-19; exam Saudi 2020-26 (never asked, as far as the notes show) and the 41 markets (only their average was seen). (c): quotes, exam as in card 2. Final judge: the page's own record since 25 December 2026. |
| Worst case | A fall worse than any in the table. |
| Lines to hold | 1. At least 7 of 10 quarters inside the range. 2. Weather row right within 5 points. 3. The 95 line holds 90 or more in 6 of 7 years. 4. Mixed chance: lower mark than ours alone, t of 2. |
| **My odds** | **(a), (b): 65%. (c): 50%. All: 35%.** Income: 0% |

### 4. The report jump, read from the options

| | |
|---|---|
| Rule | Read in which week the options expect the report, and how big a jump they charge for. Put no line inside that jump. |
| Numbers in | Charged swing O at the share's price for 3 or 4 end dates T; our guessed report date; the share's last 8 report moves. |
| Formula | V = O²·T for each end date. Calm level k = lowest step ΔV/ΔT between end dates. The report sits in the step with the largest excess E = ΔV − k·ΔT. If all end dates lie after it: E = (O1² − O2²) / (1/T1 − 1/T2). Jump: ln J = a + b·ln √E + c·ln(own past moves), taught each January. J replaces the own-history number in A. |
| How much better | Published: the charged jump [foretells the real one](https://econpapers.repec.org/article/ouprfinst/v_3a32_3ay_3a2019_3ai_3a2_3ap_3a646-687..htm), [beyond past moves](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2501750); past moves [still add](https://www.mdpi.com/1911-8074/16/5/270). Options [price moved report dates](https://ideas.repec.org/a/cup/jfinqa/v53y2018i06p2431-2464_00.html). The size of the gain was not in what I could read. |
| What a put seller gains | Fewer traps: our guessed date is within 5 sessions only 79 times of 100, and more than 10 off in 15. |
| Link to money | None found. Straddles *bought* 3 days before a report earned [+3.3% before costs](https://ideas.repec.org/a/cup/jfinqa/v53y2018i06p2587-2617_00.html), so sellers lost. Small buyers lose 5 to 14%, but [costs eat the seller's side](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4050165). |
| Different from | Rounds 136 and 137 used guessed dates and own history only. |
| Data | Have. Practice 2020-21, exam 2022-26, closed for this question as far as the notes show. |
| Worst case | Another event (a court ruling, a drug test) looks like a report. Still a reason to stay away. |
| Lines to hold | 1. Error of the report move below own history, t of 2. 2. Within 5 sessions in 88 of 100. 3. Lower mark with a report inside. 4. Those promises true within 2 points. |
| **My odds** | **Line 1: 75%. All four: 35%.** Income: 3% |

### 5. Market weather: stormy evenings

| | |
|---|---|
| Rule | If tonight belongs to the stormiest fifth of all past evenings, sell less or farther away. It is no signal to leave the market. |
| Numbers in | S&P 500 closes and the VIX (VIX9D for one week). |
| Formula | ln(swing²) = a + Σ b·ln(mean squared daily move of 5, 21, 63, 126, 252 sessions) + c·ln(VIX²/252), taught each January, then ranked against all earlier forecasts. Never use the raw VIX: the swing that came was only about 0.7 of it. |
| How much better | Table 4. Published: in [10 indices](https://onlinelibrary.wiley.com/doi/full/10.1002/fut.22241) formulas with option prices beat those without; corrected for the usual excess they were [best](https://www.sciencedirect.com/science/article/abs/pii/S0378426613004640). |
| What a put seller gains | A fair warning: on such evenings a 5% fall is at least twice as likely. Past prices alone sorted these falls just as well; the VIX helps ceilings. |
| Link to money | None. After stormy evenings the market gained *more*. Trading fear failed in round 138. Round 139 made +2.6% a year above bills in 2020-26, but nothing in 2013-19. |
| Different from | Round 138 traded it. Here it only sets the size. |
| Data | Have. Practice 1990-2019. Exam 2020-26, half seen (138); cleaner: Nasdaq (VXN) and Dow (VXD). |
| Worst case | It is late: 65 to 73 of 100 of the big falls began on other evenings. |
| Lines to hold | 1. Error 10% below prices alone, t of 2, also since 2023. 2. The same for Nasdaq and Dow. 3. At least twice the usual number of 5% falls. |
| **My odds** | **75% as a forecast**, 3% as an income |

## The honest link to money

| question | evidence |
|---|---|
| Can a forecast pick cheap and dear options? | One famous rule fell from [22.7% to 3.9% a month](https://www.sciencedirect.com/science/article/abs/pii/S0304405X09001251) at quoted prices. Some studies used tomorrow's data by mistake: [2.3% became 0.1%](https://www.cxoadvisory.com/equity-options/look-ahead-bias-in-option-trading-backtests/). Ours lost 8.9 a round for each 100 of forecast swing (t −2.6, round 142). |
| Evidence against me | Careful trading brought [7 of the 24 signals](https://papers.ssrn.com/abstract=4806038) back to a profit. A large machine study reports [over 2% a month, after costs](https://academic.oup.com/rfs/article-abstract/36/9/3548/7056660). I could check neither. |
| Is there a premium to harvest? | In five giants a little: buyers paid for 32.8, 30.0 came (round 137). In 23,352 straddles of busy shares: none (round 142). |
| What is as big as the gap? | The fill. Traders who time orders well pay [under 40% of the usual cost](https://ideas.repec.org/a/oup/rfinst/v33y2020i11p4973-5014..html), probably out of reach for most private people. **Missing data:** bid, ask and own price of the user's next 20 trades. |

## Looked at and rejected

- Learning machines and foundation models: [one of nine beat the simple formula, by 1 to 2%](https://arxiv.org/abs/2607.05291).
- Formulas from minute prices: we have no such data.
- Neighbour networks and regime models: gains mostly within a week, or unclear.
- VIX against VIX3M, on top of the VIX: own test, no gain, sometimes much worse.
- Swing of the VIX itself: helped two of ten indices.
- Steering the market or fear funds: failed (round 138).
- Cheap against dear straddles, market against shares: failed (round 142).
- Straddles before reports: the gap is larger than the published gain.
- Direction from option prices: nothing (round 143).

## Notes for the boss

- **First step:** card 1 and parts (a), (b) of card 3. They need no option prices. Cards 2 and 4 need quotes every evening, card 5 the VIX. That changes the daily task, so it needs the user's yes.
- I read abstracts and search summaries, not full papers. Check a paper before building on it.
- 2020-26 results I have seen: rounds 136 to 143. Some papers may reach into those years too (the newest on report buyers, crash chances, option costs and foundation models).
- My S&P formula used closes only. With highs and lows the VIX would probably win by less.
- Nothing outside my folder was changed.
