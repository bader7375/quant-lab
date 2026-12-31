# Round 154, the plan (written 31 December 2026, before any number was computed): can the VWAP help the rule that is traded?

Round 151 showed that no VWAP rule is worth trading alone. The user trades Strategy A (buy the first deep fall in a storm, hold 40 sessions). The open question: do VWAP lines help **inside** that rule,
as a way to choose between its signals, to skip some, or to sell better?

**What I already know and may be biased by.** 2020-26 was opened for VWAP rules alone (151), for the footprint mark (151) and for Strategy A's own settings (151). Never looked at: any VWAP line or mark on Strategy A's own signals.
Rounds 41, 43 and 70 found that selling when the stretch is gone is worse than holding 40 sessions; stops failed in 39, 63 and 69. So for the sales I expect a no.

## The base
Price-only Strategy A on every market: first close with stretch Z <= -2.22, or first weekly close with weekly Z <= -1.87, while the market momentum is <= -1.18; easily traded shares; one paper trade a share at a time; bought at the next open, sold at the open after 40 sessions; 0.4% a round trip.
The account: 10 places of 2.5%, at most 2 buys a day, most volatile first. In Saudi since 2013 also with the live gates (ranker, market model, profitable).

## Eleven helpers, all fixed here (lines and widths as in `r151/lines151.py`)
Which share first, when an evening brings more signals than the 2 it may buy:
- **o1** the footprint mark, highest first; **o2** deepest under the 60-session VWAP (in standard deviations) first; **o3** deepest under the holders' average cost first.

Which signals to skip:
- **f1** skip a share whose footprint mark is in the worst fifth of the evening; **f2** skip a share that is less than 2 standard deviations under its 60-session VWAP;
- **f3** wait for the turn: buy only after the first close back above the 5-session VWAP, within 10 sessions; otherwise skip it. The sale stays 40 sessions after the (later) purchase.

When to sell (at the next open, and never later than after 40 sessions unless said):
- **x1** first close at or above the 60-session VWAP; **x2** first close at or above that VWAP plus one standard deviation; **x3** first close at or above the holders' average cost;
- **x4** let winners run: after 40 sessions keep the share while it closes above the VWAP since its purchase, at most 80 sessions;
- **x5** a stop: from the fifth session on, sell after a close more than 2 standard deviations under the VWAP since its purchase.

Each helper is also run with plain averages in place of volume. That is information only: it says whether volume does anything.

## Practice (2004-2019 only)
Measure for a sale: the net result of each paper trade with the helper minus without it. For a skip: average of the kept trades minus average of all. For an order: average of the (at most 2) chosen of an evening with more than 2 signals minus the 2 chosen by today's order.
Averages are taken by calendar year of the purchase, then over the years; t over the years (at least 10 trades in a year).

A helper goes to the exam only if **all** hold:
1. 41 other countries, 2004-19: difference above 0 with t of 2 or more, and above 0 in at least 25 of the countries with 20 trades or more (or 60 of 100 of them if fewer than 41 qualify).
2. Saudi, price only, 2004-19: difference above 0, and the whole account's growth per worst fall is not lower than without the helper.
3. Saudi with the live gates, 2013-19: growth a year of the account not lower, and growth per worst fall higher.

With eleven tries about one in four rounds would send one through line 1 by luck alone; lines 2 and 3 are there for that. At most two helpers (highest t in line 1) go on.

## The exam (2020-26, once; also 2023-26)
1. Saudi with the live gates: growth a year not lower and growth per worst fall higher than today's rule, in both windows. 2. Other countries 2020-26: difference above 0 with t of 1.65. 3. The same signs at 0.8% costs and one day late. 4. Better than its plain twin, otherwise it is not the VWAP that helps.
All four or it is not proposed. Whatever comes, nothing live changes without the user's yes.

## My guess, written down
None passes. o1 a little above 0. f3 loses the best first days. x1 to x3 cut the winners. x4 is the only sale with a chance. x5 loses.
