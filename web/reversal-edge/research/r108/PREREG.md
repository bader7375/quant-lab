# Round 108 plan: the same rebound rule, on a short list of giants (written before the closed years were opened)

Round 107 found a real rebound effect in the US and in 32 of 39 countries, but the account fell 27.3% at worst. Limit: 20%. This round looks for less risk.

## What I tried on the data that is already open (US and 39 countries, 2004-26)
| Idea | Result |
|---|---|
| 38 brakes and size rules, one at a time (`levers108.out`) | none cuts the falls more than it cuts the growth |
| An inverse index fund against the shares (`hedge108.out`) | worse: after costs it eats most of the profit |
| Half the size | cuts both in half: US 2004-26 +6.8% a year, worst fall 14.1% |
| Failed companies put back, random bankruptcies (`stress108.out`) | the rule survives; 1 in 100 bad-weather trades going to zero costs 1.5% a year |
| Does it need small, hard-to-trade shares? (`size108.out`) | no: it pays the same in the most traded ones |
| **Only the most traded shares (`short108.out`)** | **better for the risk, for every list length from 75 to 200, also over 54 neighbour settings** |

US 2004-26, growth a year / worst fall, idle money earns nothing:
| List | Growth / fall | Trades a year | Money in use | Middle of 54 neighbours: reward for risk (Sharpe) |
|---|---|---|---|---|
| all, about 700 shares | +13.3 / 27.3 | 302 | 51% | 0.87 |
| 400 most traded | +11.8 / 27.6 | 247 | 41% | 0.93 |
| 200 most traded | +10.2 / 23.4 | 171 | 26% | 1.06 |
| 150 most traded | +8.4 / 18.4 | 144 | 22% | 1.09 |
| **100 most traded** | **+7.3 / 10.7** | **109** | **16%** | **1.16** |
| 75 most traded | +6.0 / 9.5 | 88 | 13% | 1.02 |
| 50 most traded | +4.7 / 9.8 | 65 | 9% | 0.94 |

Why it could be true and not luck: the most traded shares are giants. They fall less in a crash and come back faster. A short list also has few signals on quiet days, so the money is still free when the whole market dips.
Why it could be luck: I chose "100" after looking at these very years. **That is why it needs years nobody has looked at.**

## The rule for the exam ("Rebound 100")
Round 107's rule with every number unchanged, and two simplifications:
- only the **100 most traded US shares** of that day (middle of the money traded over 60 sessions, known at the close);
- the weather comes from these shares alone (no world gauge; on opened data it makes no difference).

20 places of 5% (calm), 20 places of 2.5% (bad weather). For information also 10 places of 10% and 10 of 5%.

## The closed data
| Set | What | Years |
|---|---|---|
| **Main** | US shares of the same list, at least $1m traded a day (money was worth more, trading was thinner) | January 1980 to May 2003 |
| Second | the other countries whose files start early enough | January 2001 to May 2003 |

No rule of this project was ever run on these years. I only counted rows: 212 US shares in 1980, 364 in 1990, 610 in 2000.

**One change is forced by the files.** Before 2003 the "open" is often just yesterday's close (75% of days in the 1970s, 35% in the early 1990s). A trade at such a price is not real. So **every trade is made at the next CLOSE**, a full day after the signal. On opened data this costs about 1% a year (+7.1 becomes +6.1).

Known weakness: these are companies that still existed after 2003. The list is flattered, the older the more. So the fair judge is again random strong shares from the same list on the same days.

## Pass lines, main set. All must hold.
1. 1980-2003: at least +3% a year after 0.4% costs, and above 0 in each of 1980-89, 1990-99 and 2000-03.
2. Worst fall no more than 15%, the crash of 19 October 1987 included.
3. More growth for each 1% of fall than an S&P 500 fund, and than the list's own average, held all the time.
4. At least 50 trades a year, at least 55% won.
5. Better than 95% of 200 random accounts of both kinds over all years, and better than 80% of random strong shares in each of the three periods.
6. Above 0 over all years with 0.8% costs, and with every trade one more day late.
7. Over all years: at least 80% of the 54 neighbour settings above 0, and the lists of 75, 150, 200 and all shares above 0.
8. The rule in its daily form (one evening at a time) makes the same trades as the test, 2004-26; readings from files cut at random evenings are identical.

Second set, for confirmation only: mean trade above 0 after costs and better than 95% of random strong shares.

**All 8 hold: "Rebound 100" passes, goes on paper as a daily list, and becomes my suggestion for a US pot next to the Saudi plan. One fails: not passed, and I say so. Nothing is re-tuned on these years.**

## What I expect
+3% to +7% a year, worst fall 10-17%. My guess of passing all 8: about 1 in 2. The likeliest failure is line 2 (October 1987).
