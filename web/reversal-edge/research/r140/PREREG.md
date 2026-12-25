# Round 140 plan: sell the put instead of buying the share, only when the rebound rule buys (written and pushed on 25 December 2026, before any option price at those moments was looked at)

**The request.** "So you said it cannot generate money by selling call and put. How can make it generate money. Create strategies and find ways. As volatility is forecastable. With managing the risk."

**Why this could work where rounds 137 to 139 failed.** The seller of a put earns from two things. *Insurance:* the buyer overpaid. That is nearly gone (rounds 137, 138, 139). *Direction:* the share does not go on falling. Round 137 sold puts on calm and falling shares alike, every second week, so there was no direction in it. This project has one rule that knows something about direction after a fall and passed its exams on closed years: **Rebound 100** (rounds 109 and 111). And after a fall the buyers of insurance pay the most, and what they pay shrinks again when the share recovers. Nagel ([2012](https://www.nber.org/papers/w17653)) shows that buying what others throw away pays more, the higher the fear index.
So: **the same shares, the same evenings, the same end, but a sold put instead of the share.** Does it earn more for each point of worst fall?

**What I already know, honestly.** All trades of the rule from 1972 to 2026 as shares (round 111: since 2020 +8.9% a year, worst fall 9.4%). How puts did in round 137. I have not seen a single option price at the rule's moments; I counted only that about three of four of its buys since 2019 have quotes. Because the share side of 2020-26 is known, **2020-26 cannot prove this idea.** It can only sink it or make it worth following on paper. Round 137 said "no second way of selling on these years": that stays true for its judgement. The judge is the paper record from now on.

Words: *put sold at the price* = you promise to buy the share at today's price until a date and are paid for it today. *Set aside* = the whole price of the promise waits in US bills. *Buy back* = you pay to get out of the promise. *Swing charged* = how much movement a year the price of the put pays for.

## Data
- The rule's own trades at normal size (round 111, complete list, 5% places in calm weather, 2.5% in bad weather), nothing changed.
- Real quotes: DoltHub `post-no-preference/options` (CC BY-SA 4.0), February 2019 to December 2026, as in round 137.
- **Before 2019 there are no quotes, so prices are estimated:** the option formula with a swing charged that hangs on the share's own swings (last 5, 21, 63, 250 sessions), the VIX, its last 3-day and 20-day move, the distance of the strike and the time left. The link is measured on the real bids and asks of 2019-26 of the 100 shares (prices only, no results). Check: against Cboe's published swing indices of five shares, 2011-19. Such numbers are marked "by formula" everywhere.

## Versions (the same number of shares in each; sold on the evening of the day on which the rule buys, at the bid; about 30 days, 20 to 45; 0.65 dollar a contract and side)
| | |
|---|---|
| H | the share itself, bought and sold at the same evenings' closes (0.4% for in and out) |
| P0 | put at the price (strike 97.5% to 102.5%), bought back at the ask on the evening of the day on which the rule sells |
| P5 | put 5% below (93% to 97%), bought back the same way |
| P0e, P5e | the same puts, held to their end |
| L0 | P0 and a put bought 10 points lower (the loss is limited), both closed when the rule sells |
| L0e | the same, held to its end |

All waiting money, and all money set aside, earns US bills less 0.25%.

## Practice, by formula: 1990-2003, 2004-12, 2013-19
Score = growth above bills for each point of worst fall, the lowest of the three windows. The put version with the best score goes on, if it is above bills in all three windows and beats the share (H) on this score in at least two of the three. Otherwise the answer is "buy the share, do not sell the put", and 2020-26 is shown only as information.

## 2020-26 with real quotes, opened once for the one version chosen
| line | asked, in 2020-26 and in 2023-26 |
|---|---|
| 1 it earns | gain a trade above 0 in both, t 2 or more in 2020-26 |
| 2 better than the share for its risk | more growth above bills for each point of worst fall than H on the same trades, both |
| 3 better than the plain market | more growth than the S&P 500 mixed with bills to the same worst fall, both |
| 4 the rule matters | better than 95 of 100 draws of other shares of the 100 on the same evenings, 2020-26 |
| 5 survives | one evening later, and double cost: above 0 in both |
| 6 neighbours | 14 days, 50 days, strike 3 points lower, strike 3 points higher: three of four above 0 in 2020-26 |

**Verdict.** All six: worth following on paper beside Rebound 100, with the user's yes. Lines 1, 2 and 5 only: a lead, shown as such. Anything else: no.

## For information
All versions in all windows; calm-weather and bad-weather buys apart; by year; twice the size; sizes by the forecast of the share's swing (every trade the same expected risk); only puts paid above the fair price of round 136; the gain by how high the VIX stood; the dollars one contract needs.
Second calculation and cut-data test before any verdict is final.

**My guess:** a put version beats the share for its risk in practice: six in ten. All six lines: one in four. Line 4 is the hard one.
