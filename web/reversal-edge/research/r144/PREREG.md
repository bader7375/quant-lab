# Round 144 plan: a better forecast of how far a US share will move (written and pushed on 26 December 2026, before any result of 2020-26 was looked at)

**The request.** "I want you to make advanced predictions of volatility." The forecast on the page (version A of round 136) knows only the past: how much a share has moved lately, how much the market moved, how much money trades in it, and when its next report is expected. It cannot know what is coming.

**The idea in plain words.** People who trade options know about coming events, and the price of an option contains how much movement they are paying for. So: read from the option prices how much movement is charged **until the chosen date**, and join that with the formula, **half and half**.

## What is known already
- Option prices usually forecast the size of moves better than past moves do, and the two together do best. This is one of the oldest results in the field. My round 142 says the same from the other side: buying what the formula calls cheap and selling what it calls dear lost money.
- **What this round cannot do:** find options with a wrong price. The new forecast borrows from the option price, so it agrees with it more. It can make the chances on the page truer, warn of traps (a share that has been quiet and for which options suddenly charge a lot), and help to choose the line and the size of a position. That is worth money only through fewer bad surprises.

## Data
- End-of-day bids and asks of all US shares with options (DoltHub, 1,277 evenings from February 2019 to December 2026; three end dates an evening). The stamps were checked: the table's own past swing equals the swing of the closes up to that evening, in every year.
- The share prices, the list of the 200 busiest shares and formula A, all as in round 136, unchanged.
- **Swing charged until a date:** from the middle prices of calls and puts of one end date I take the price of the share for that date, and the swing at the money. Between two end dates: a straight line in the total movement. Outside: the nearest end date. At most a week old, otherwise formula A stays.

## The new forecast, exactly
1. A = the logarithm of the swing of formula A; O = the logarithm of the swing charged until the same date.
2. The usual gap: buyers of options pay on average for a little more (or less) than the formula says. Each quarter the average of O - A over **all evenings known so far** is measured, one number for each time (5, 7, 10, 15, 21, 30, 42 sessions).
3. **Joined = A + half of (O - A - the usual gap).**
4. The table that turns a swing into chances ("in how many cases of 100 did a share end below ...") is made as before, each quarter anew, from all forecasts made so far.

Nothing else is taught. Practice before this plan, only with years up to 2019:

| error of the size (lower is better), until | formula A | joined | option price alone |
|---|---|---|---|
| 5 sessions, busy list, May to December 2019 | 0.265 | 0.254 | 0.267 |
| 10 sessions | 0.241 | 0.220 | 0.219 |
| 21 sessions | 0.217 | 0.205 | 0.208 |
| 42 sessions | 0.203 | 0.205 | 0.211 |
| 21 sessions, four big shares, 2011-19 (option index of the exchange) | 0.272 | 0.253 | 0.250 |

Tried in practice and left out: weights of 25, 40, 60 and 75 of 100 (all nearly as good; best between 40 and 60), taught weights (no better), the chance of a report as an extra (little), the gap between bid and ask (nothing), the source's own single number instead of my number for the date (worse), the level taught from what came (worse in practice; in the stress table).

## The exam: every fifth evening of 2020-26, the 200 busiest shares, 32 questions each (5, 10, 21, 42 sessions; 5, 10, 15, 20%; floors and ceilings), against formula A on the same cases
| line | asked |
|---|---|
| 1 better chances | the penalty for wrong chances (log-loss) smaller than A's over all questions with t of 2.5 or more in 2020-26, and smaller for floors and for ceilings in 2020-26 and in 2023-26 |
| 2 better size | error of the size smaller at all four times in both windows, in at least six of the seven years, and at least 3% smaller on average in 2020-26 |
| 3 the 20 safest | the 20 shares called safest (10%, 21 sessions) break together, floors and ceilings, no more often than A's 20, in both windows |
| 4 honest | promises of 80 of 100 and more come true at most 2 points less often than said, in both windows (floors and ceilings apart) |
| 5 traps | where options charge half as much again as the formula or more: better chances with t of 2 or more in 2020-26, and better in 2023-26 |
| 6 other shares | better on the shares ranked 201 to 1,000, both windows |

**What follows.** Lines 1 and 2 hold: the page uses the joined forecast wherever a fresh option price is known, and says so; formula A everywhere else. Line 4 fails for one side: the page keeps showing the figure that really came true next to that side's promise, as today. Line 5 holds: the warning "options expect more than its past" may stand on the page. Lines 1 or 2 fail: formula A stays, and the result is written down.

Reported whatever comes: every year; the other weights (0.25, 0.4, 0.6, 0.75, 1); the level taught from what came; both weights taught every quarter; option prices a week older; option swings handed to the wrong shares of the same evening (luck: must be worse than A).

Checks before the exam: (a) the exam's code with invented option swings (must fail) and with swings that know half of the surprise (must pass): both came out so. (b) Cut-data test at four dates: no difference in any digit. (c) After the exam: a second calculation of the main numbers in separate code.

2020-26 is opened once for this forecast. No second version of it on these years. The clean judge afterwards is the page's own record since 25 December 2026.

**My guess:** lines 1, 2 and 6 hold (nine in ten); line 5 (eight in ten); line 3 (six in ten); all of line 4 (six in ten). And it will not make selling options pay by itself.

## Amendment of 26 December 2026, evening, before the exam was run (nothing of this forecast had been looked at in 2020-26)
The head of the research team read this plan and the code and let it through with three changes.

1. **Quotes one session old are the main case.** The source writes the evening of day t at 06:33 UTC of day t+1 (its own log: the twelve updates from 11 to 26 December 2026 all came at that minute). The page's morning update runs at 04:20 UTC, so it would know the quotes of the evening before. In the exam a quote therefore counts from the next evening on. Quotes of the same evening, and quotes six sessions old, go to the stress table.
2. **These years are not untouched, and the plan has to say so.** Formula A was opened on 2020-26 in round 136, and round 142 already showed there that option prices know more than the formula. This third forecast is allowed because it uses a new kind of data, tunes nothing on these years and claims no income. It is the last one on 2020-26. For this he asked for t of 4 in line 1. The rehearsal says that t of 4 in 2020-26 cannot be reached: even an invented forecast that knows half of every surprise gets 3.3 there, because a few evenings of March 2020 swing the average (since 2023 the same forecast gets 10.7). So line 1 now asks for **t of 2.5 or more in 2020-26 and t of 4 or more in 2023-26**; whether his 4 also held in 2020-26 is printed next to it.
3. **Line 3 is judged on floors alone.** A seller of puts lives from floors. The joined 20 safest floors (10%, 21 sessions) break no more often than A's 20 in both windows, and at most 2 points more often in the tenth of evenings after which the average share fell most. If only this line fails, floors keep formula A. Ceilings are reported.

Repeated after the changes: the rehearsal with invented swings fails (as it must); with swings that know half of the surprise all lines hold except the honesty of ceilings, which formula A misses in the same way; the cut-data test shows no difference at four dates.

**After a pass** the page may no longer call an option cheap or dear, because half of the forecast is then the option's own price. Fresh quotes every day would change a daily task: that needs the user's yes.
