# Round 143 plan: read the options instead of trading them (written and pushed on 25 December 2026, before any signal was compared with any share's result)

**The idea in plain words.** Rounds 137 to 142 said: whoever trades options pays the middleman and gets no more than the share gives. But option prices are also a *newspaper*. People who know or fear something about a company often go to the options first: they pay more for calls than for puts, or suddenly pay a lot for protection. Published research says that such signs told something about the *share* in the following weeks. If that still holds, the forecast in the option prices is worth more to somebody who buys the share than to somebody who trades the option.

## What is known already
- Cremers and Weinbaum (2010): shares whose calls are dear against their puts rose about 0.5% a week more, 1996-2005, and less towards the end of that time. Xing, Zhang and Zhao (2010): a steep smirk (dear protection) came before falls. An, Ang, Bali and Cakici (2014): a rise of the swing charged for calls came before gains, for puts before losses. Bali and Hovakimian (2009): a high price against past swings came before gains. Baltussen, van Bekkum and van der Grient (2018): shares whose option price jumps around a lot did worse.
- Neuhierl, Tang, Varneskov and Zhou (2025): only 4 of 17 such signs say anything that ordinary facts do not say already.
- Many such signs have faded after they were published. All of them come from years before 2019.
- In this project nobody has looked at this. The share results of 2020-26 are opened for other marks (round 135), not for these.
- This is the seventh way tried for one request, so the bar is t 2.5 again.

## Data
Quotes: DoltHub as in round 137, all 1,359 evenings, about 1,500 shares an evening since 2020 (about 530 in 2019). Shares and results: the tables of round 134 (`us1000`, `us200`, `us2000`): bought at the next open, sold at the open 5, 10 or 20 sessions later. Companies that are gone since are missing in my list; that is a weakness (it hides both takeovers and collapses).
**No practice years:** the five signs and their directions are taken from the papers, the mark is their plain average, nothing is learned or chosen. 2019 is used only to see that the numbers are sensible.

## The five signs, known on the evening
Quotes with a bid above 0 and a gap of at most half the middle price; end date nearest 30 days (15 to 60). *Swing charged* = the yearly swing that a price stands for (option formula, US bills as interest, less the dividend expected inside the time: last payment, repeated at the company's own rhythm).
| sign | how | good when |
|---|---|---|
| 1 calls against puts | swing charged for the call less that for the put at the same strike, average of the strikes within 5% of the price | high |
| 2 smirk | swing charged for the put nearest 7.5% below the price (4% to 12%) less that at the price | low |
| 3 change of sign 1 | against the evening about four weeks earlier (26 to 35 days) | high |
| 4 price against past | swing charged at the price / swing of the last 21 closes | high |
| 5 jumpiness | how much the swing charged moved over the evenings of the last four weeks, against its average (at least six evenings) | low |

**Mark O** = average of the five places (0 to 1) inside the evening's list; at least four must be known. Favourites = highest tenth. Result = gain over 10 sessions from the next open, less the average share of the same list that has a mark.

## The exam: 2020-26 with the check on 2023-26, opened once, all lines must hold
1. Ranks 1-1,000: favourites above 0 with t 2.5 or more in 2020-26, above 0 with t 1 or more in 2023-26.
2. The page's 200: favourites above 0 in both, lowest tenth below 0 in 2020-26.
3. Ranks 1,001-2,000: favourites above 0 in both (if at least 200 have a mark on the middle evening).
4. Better than 95 of 100 random marks with the same habits (each share gets another share's history of marks), 200 draws, ranks 1-1,000.
5. No old acquaintance: with strength (120 sessions), the last 20 sessions, the own swing and the place in money traded in the same straight-line comparison every evening, the mark still counts with t 2 or more in 2020-26.
6. At least four of the five signs alone above 0 in 2020-26 (ranks 1-1,000).
7. Neighbours: highest 5%, highest 20%, 5 sessions, 20 sessions, one open later, marks a week old, without the dividend correction: six of seven above 0 in both windows.

For information: by year; the picks as a trade of their own (0.4% a round trip); the rule's own buys (Rebound 100, 2020-26) with a mark above and below the middle.
t-values: overlap allowed for (lag 12 evenings). Cut-data test, second calculation in separate code before any verdict.

**What follows.** All hold: O may stand on the page as "what the options market says", as a lean with a sealed report card; it would need the quotes every morning, which changes a scheduled task, so it waits for the user's yes. One fails: no mark.
**My guess:** line 1 one in five; all lines one in twelve.

## Log, 25 December 2026, 20:30 UTC (before any result was read)
- Signs collected from 1,277 evenings (2019 to 24 December 2026; 47 of them in 2019, when the source was filled less often), 963 shares an evening. The numbers are sensible: calls against puts lie around 0 (middle +0.1 points of yearly swing), protection below the price costs 2 to 4 points more, the price stands 7 to 10% above the past swing (`look`).
- Sign 1 and sign 3 are noisy: only 14% of their order is still there three evenings later (smirk 33%, the other two above 70%). I do not change them; the plan stands.
- Shares with a mark on the middle evening: 163 of the page's 200, 624 of 1,000, 169 of the ranks 1,001-2,000. The last is under the 200 asked for, so **line 3 is not judged**, as written above.
- The exam's code was rehearsed on invented results: put in 2.00 points from the lowest to the highest place, came out 2.01.
