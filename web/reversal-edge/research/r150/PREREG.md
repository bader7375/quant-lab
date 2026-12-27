# Round 150 plan: before the index funds must buy (written on 27 December 2026, before the lists were complete and before any price of 2020-26 was looked at for this question)

**The request.** "For Saudi short strategy. Work more in this one." This is card 1 of the Saudi analyst, "Sell to the index funds". The head of research put it first in line and set the condition: a complete list of added shares with notice day and index day, made before any price is opened, 80 or more trades on 30 or more days. Three list makers now collect the reviews of MSCI and FTSE from February 2020 to December 2026, by search only. They were told not to look at prices.

**The idea in plain words.** Funds that copy an index must own what the index owns. Four times a year MSCI and FTSE announce which Saudi shares join. On one fixed evening, the index day, all these funds buy at the closing price, whatever it is. They are judged by matching the index, not by the price they pay. The rule buys a week earlier and sells to them at that close.

## The rule, exactly (fixed by the analyst on 26 December, before any list existed; nothing was tuned)
| | |
|---|---|
| Shares | Every Saudi share that a regular MSCI review adds to the standard or the small cap index, or moves up from small cap to standard. Every Saudi share that a regular FTSE review adds to the large, mid or small group, or moves up into one of them |
| Left out | Shares that move down (funds sell more than they buy), FTSE's micro group (hardly any fund), early entries of new listings (shown beside) |
| Index day | The last Riyadh session at whose close the funds trade |
| Buy | At the open five sessions before the index day. Not bought: a share that opens at its upper limit or does not trade, or whose notice came after that open |
| Sell | In the closing auction of the index day, at the closing price. If it closes at its lower limit or does not trade: the first possible open after it. This is the one place where the house rule "sell at the next open" is left, because the forced buyer stands at the close. The next open is reported beside it |
| Size | 10% of the account for each share, at most ten at once, the most traded first. Idle money earns nothing |
| Costs | 0.4% for buying and selling together, and 0.8% |
| Left out of the count | Trades with a step of more than 25% inside (a company event or a fault in the prices) |

**Which reviews count.** Only reviews whose list of added shares is complete: the number of names equals the number the index company or the press gives. A list with holes would hold the names the press found worth telling. The day must come from a source, or be the last Riyadh session before the index company's own day. As a check, the money traded that day is compared with a usual day (money only, no price move). Where another day has the jump, the sources are read again; only a source can change a day.

**No practice years.** Saudi Arabia joined these indexes in 2019, and the lists before that do not matter for foreign funds. So nothing here was fitted on Saudi prices; the rule comes from the reason itself and from published studies of other countries.

## What is known already (so not blind)
- The analyst read a press average for 2024: 26 added shares, +2.2% in the five sessions before, +0.8% on the index day, -0.5% in the five after. So 2024 is judged apart (line 7).
- The analyst's picture of 2019, eight index days, shares picked by the jump itself: +1.2 points over the average share in the five sessions before, +3.0 on the day.
- A study of 56 markets, 2006-23: added shares rise from the notice to the last session before the change.
- The head of research gave it 15 in 100.
- It is the third money exam for the class Saudi short on 2020-26 (rounds 147 and 149 failed). So line 1 asks for a t of 2.5, not 2.

## The exam: 2020-26 once, and since 2023 apart (`R147_OPEN=1 R150_OPEN=1 python3 index150.py exam`)
All shares of one index day are one test: one number a day. All lines are needed:
0. At least 80 trades on at least 30 index days. If the lists of FTSE cannot be completed, MSCI alone is judged when it gives at least 80 trades on at least 24 days; with fewer nothing is opened.
1. The average index day is above 0 after 0.4% in both windows, with a t of 2.5 or more in 2020-26, and above 0 at 0.8% in both.
2. It beats the average share over the same hours: t of 2 or more in 2020-26, above 0 since 2023; after costs still above 0 in both.
3. Better than luck: the same groups of shares on other days of the same years (2,000 sets, each group moved together, 10 or more sessions from every index day): more than 97.5 of 100 sets, and 80 of 100 since 2023.
4. Bought one session late it is still above 0 after costs in both windows.
5. Without its three best trades it is above 0 in 2020-26, and no single index day brings more than a quarter of the profit.
6. The account grows in both windows and never falls more than 10%.
7. Without 2024 it is above 0 after costs, and above the average share, in both windows.

**Rehearsal on 2013-19 (nothing later loaded; `rehearsal150.json`).** With 45 days and names drawn by chance the lines held in 0 of 40 tries, part B's in 0 of 40. With a rise planted into the five sessions, on 40 days, they held in 1 of 12 tries at +1%, 5 of 12 at +2% and 11 of 12 at +3%. So a pass means something. A fail does not prove that nothing is there: a small effect cannot be proven with so few days.

**Reported in any case:** every year; 0.8%; a session late; bought 3, 7 and 10 sessions before, and at the first open after the notice; sold at the open of the index day, and at the next open after it; the five sessions after; MSCI and FTSE apart; standard and small cap apart; new names and moved up; easily traded shares only; early entries; when the average share rose or fell; the shares that were deleted, before and after; a cut-data test; a second calculation written apart.

**A picture, no rule (`path150.py`, run only after the exam):** the average path of these shares from ten sessions before the index day to ten after, less the average share. Nothing on it may become a rule on these years.

**Part B, card 2 of the same analyst, "Buy what the index funds dumped", opened with it because the days are the same.** On the evening of every index day (MSCI and FTSE, complete list or not): easily traded shares with three times their usual money and a close at least 1.5 points weaker than the average share that day. Buy at the next open, sell at the open five sessions later. The same lines 0 to 6. The head of research gave it 6 in 100.

**If a part passes:** a dashed card "on paper" in the class Saudi short, with the next index day, after the user's yes. No real money before 30 more trades on paper. **If it fails:** the page says "tested, failed", and there is no second version on 2020-26.

## Fixed before the exam (27 December 2026, after the lists and the money check, before any price move was looked at)
1. **MSCI: complete for all 28 reviews from February 2020 to November 2026.** 21 of them added shares or moved them up: 96 shares. The names equal the number MSCI prints wherever its Saudi line could be read (all small cap lists with changes; 16 of 21 standard lists), and the press for the rest. Two headlines read apart give the same counts (12 in November 2022; 8 added and 6 dropped in May 2024).
   The money agrees: shares that moved between the two indexes traded 13 to 52 times their usual money on the index day in the file.
2. **Our price file has holes.** On 30 November 2022 and on 30 May 2024, two of the biggest index days, about half of the Saudi shares have no price at all (Yahoo has none; its monthly record repeats the day before, so it cannot fill the hole). 20 March 2025, a FTSE day, is missing completely.
   A share without a closing price on an index day that is such a hole (prices for fewer than 60 of 100 shares) is **not judged**. A sale at a later open would not be the rule, and a guessed price would be invented. This was decided before any result was known, and both programs do it. The rehearsal was repeated with it: 0 of 40 and 0 of 40.
3. "Five sessions before" counts the sessions in the price file. A few whole sessions are missing there too, so some purchases fall a day or two earlier than in real life.
4. **FTSE: 16 of 28 reviews count.** There the number of names equals the number that FTSE or the press gives: March, June, September and December 2021 (none in December), March and June 2022, June and December 2023, June and December 2024, June, September and December 2025, June, September and December 2026.
   Not counted: March, June and December 2020, December 2022 (no names found); September 2020 (a number only for the large and middle groups); September 2022, March 2023, March 2024 (no number); September 2023, September 2024, March 2025 (read from a table, no number); March 2026 (two sources differ).
   A table read in pieces from search extracts cannot prove that no row is missing. These reviews appear only in the row "all reviews, complete or not".
5. **Counted without looking at any result: 119 shares in complete lists, 97 trades on 31 index days** (since 2023: 58 on 19). 18 shares fall into the two holes, 3 have no opening price on the day of the purchase, 1 is not in the price file. Line 0 asks for 80 trades on 30 days, so the exam may run.
6. Part B takes every index day of both families since 2020 (56 days, `indexdays150.csv`), also those without a Saudi name, as the plan above says. The program had taken only the days that stand in the list; this was put right before the exam. A day that is missing in the price file is left out.
