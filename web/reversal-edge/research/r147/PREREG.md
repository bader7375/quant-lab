# Round 147 plan: "Money is back", one exam for the Saudi short class (written and pushed on 26 December 2026, before any result of 2020-26 was looked at)

**The request.** "For Saudi short strategy. Work more in this one." Six analysts studied both markets on practice years (up to 2019) and wrote 19 idea cards; a head of research attacked them. Of all cards for earning money he let exactly **one** sit an exam: this one. His odds: 12 in 100. The likeliest answer is still "nothing beat the current rule".

**The idea in plain words.** The Saudi market is moved by private people who come and go together. When the average share rises **and** clearly more money than usual is traded, buyers are coming back, and that usually lasts about a week. A rise without extra money brought nothing in the practice years.

## The rule, exactly
| | |
|---|---|
| Shares | 120 or more sessions of history, middle value traded of SAR 3 million or more a day over 60 sessions. Cleaning as in rounds 100-103; a step over 25% is a company event, not a gain |
| Signal, evening | The average of these shares rose 0.5% or more, and all of them together traded at least 1.4 times the middle of the 20 sessions before |
| No signal | (a) In the first 15 sessions after a gap of 6 or more calendar days between two sessions. (b) On index-fund days, known from the calendar: the last five sessions of February, May, August and November; the last session up to the third Friday of March, June, September and December, and the next two. (c) While shares are held; a signal on the evening before the sale counts. (d) My addition: on an evening after a missing weekday (a one-day holiday, or a session our price source lacks), because the move of "one day" then covers more than a day |
| Which ten | From the 60 with the most value traded (60-session middle), three ranks added: moves most with the average share (120 sessions), furthest below its one-year high, furthest behind its sector over 5 sessions |
| Orders | Next open, ten places of 5% of the account each; half of the money stays in cash. Sale at the open five sessions later. A share that opens at its upper limit is skipped for the next name, down to the 13th. One that opens at its lower limit, or does not trade, is sold at the first possible open |
| Costs | 0.4% for buying and selling together, and 0.8%. Idle money earns nothing |

Why (a) and (b): after long holidays money comes back by itself, and index funds trade on fixed days (in 2019 with up to 11 times the usual money). Neither is a crowd that returns. Both blocks make the practice result smaller, not bigger.

## Practice (nothing after 2019 was loaded; `practice147b.json`)
| growth a year / worst fall | 2004-08 | 2009-12 | 2013-16 | 2017-19 |
|---|---|---|---|---|
| this version, 0.4% | +13.0 / 15.5 | +6.5 / 5.1 | +5.2 / 6.7 | +4.9 / 2.5 |
| 0.8% | +10.9 / 15.6 | +5.7 / 5.9 | +4.1 / 6.7 | +4.0 / 2.7 |
| bought one session late | +13.6 / 20.1 | +8.3 / 3.4 | +3.7 / 8.6 | +3.1 / 4.1 |
| evenings | 47 | 16 | 18 | 12 |

**What speaks against it, said before the exam.** It is the best of about 320 market signals tried on these practice years, and the way to choose the ten was picked after seeing results: on the same evenings the ten most traded shares made only +2.1 a year in 2013-19 and +0.9 in 2017-19. In 2013-19 the ten moved 1.35 times as much as the average share and nothing was left beyond that. The relief rule held for five sessions, a cousin, lost since 2023. The old files hold only companies that stayed listed, which flatters "far below its high". In 2020-26 the crowd of small investors shrank.

## The exam: 2020-26 once, and 2023-26 apart (`R147_OPEN=1 python3 exam147.py exam`)
Compared with 2,000 sets of random evenings (the same number in each year, 5 or more sessions apart, blocked days left out, the same way to choose ten shares) and with 2,000 random tens from the same 60 shares on the same evenings.

All lines are needed:
0. At least 20 evenings.
1. Growth above 0 at 0.4% and at 0.8%, in both windows.
2. The average trade better than 97.5 of 100 random sets in 2020-26, and than 80 of 100 since 2023. One number an evening: ten shares bought on one evening are one test.
3. Better than the middle random ten, both windows.
4. Worst fall at most 12%.
5. Bought one session late: above 0 at 0.4%, both windows.
6. Above 0 in 2020-26 without its three best evenings.

Rules without any skill pass these lines about 2 times in 100; a rule that keeps half of its practice gain, 40 times; one that keeps all of it, 92 times (his 20,000 trials; in my rehearsal 0 of 12 drawings by chance passed).

Reported whatever comes: money 1.3x and 1.5x; rise 0.3% and 0.8%; held 3, 4, 7 and 10 sessions; 5 and 20 shares; the ten most traded; blocked days let in; without days up 1.5% or more; what is left after the ten's bigger swing; every year; the setting chosen anew every January from 27 (the honesty check); the average share on these evenings; cut-data test at four dates; a second calculation with the analyst's own tables and account.

**If it passes:** nothing starts. I ask the user whether to follow it on paper. No word about real money before 12 more signal evenings, probably two to three years. Its signal needs the money traded in all shares every evening, which the page does not have today: that would change a daily task and needs a yes as well.
**If it fails:** the page says "tested, failed". No second version on 2020-26.
