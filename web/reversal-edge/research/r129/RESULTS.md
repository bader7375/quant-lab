# Round 129 results: the payout climb holds all six lines, mostly in Kuwait, Qatar and Dubai (25 December 2026)

**Short answer: yes, on paper from February 2027.** Companies that pay once a year, 2% or more: buy at the open seven sessions before the dividend date D, sell at the open of D. The payout belongs to whoever held the share the evening before. In 944 trades since 2010/2013 the average was about **+1.6% after costs in seven sessions**.

| | trades | after 0.4% costs | above 0 | over the own market (t by weeks) |
|---|---|---|---|---|
| Saudi 2013-19 | 145 | +1.38% | 62% | +0.90% (2.7) |
| Saudi 2020-26 | 58 | +0.81% | 55% | +0.81% (1.2) |
| Saudi 2023-26 | 35 | +0.53% | 51% | +0.48% (0.5) |
| Kuwait 2010-26 | 246 | +2.13% | 72% | +2.16% (7.4) |
| Qatar 2010-26 | 369 | +1.24% | 57% | +0.92% (3.3) |
| Dubai 2010-26 | 126 | +2.64% | 67% | +2.24% (5.6) |
| the three Gulf markets, sold at the *close* of D (the careful number) | 741 | **+1.31%** | 59% | **+1.04% (5.2)**; from 2020 +1.13% (4.0) |

| line | result |
|---|---|
| 1. Saudi, both periods above 0 and above the market, t 2 or more, 55% above 0 | **holds** (t 2.8, 60%) |
| 2. Gulf, also from 2020 on, also at the close of D | **holds** |
| 3. better than 95% of 500 random choices | **holds** (+1.22% against a 95th place of +0.44%) |
| 4. double costs +0.81%, a day late +1.23%, sold at the close +1.30% | **holds** |
| 5. the account | **holds**, see below |
| 6. were the dates public? 30 drawn at random, 23 found, 23 known before the purchase (`dates.md`) | **holds** |

**The account** (growth a year / worst fall, 2.5% of the account in each trade, at most 20 at once in each market):

| | 2013-19 | 2020-26 | 2023-26 |
|---|---|---|---|
| Strategy A alone | +2.6 / 5.9 | +1.1 / 3.8 | +0.9 / 3.4 |
| with the Saudi payouts | +3.3 / 6.0 | +1.3 / 3.8 | +1.0 / 3.4 |
| with Saudi and Gulf payouts | **+5.1 / 5.9** | **+4.0 / 5.0** | **+4.3 / 3.4** |
| the same, double costs on them | +4.5 / 5.9 | +3.3 / 5.1 | +3.6 / 3.4 |
| the payout trades alone | +2.5 / 1.9 | +2.9 / 2.9 | +3.4 / 1.5 |

**What is new and what is not.** The Gulf had never been looked at for payouts before round 128; the rule was fixed on Saudi 2013-19, so the Gulf numbers are a real exam. Saudi 2020-26 was already open. The stricter definition was made for the dates, not for the result, and it made the Saudi result weaker, not better.
**After 2020 in 20 other countries** (never looked at; `extra129.out`): +0.99% over the own market before costs (t 6.4, 1,432 trades), above 0 in 12 of 14 countries with 20 or more trades. So the climb is not a Gulf oddity and has not died; in most countries a tax on payouts eats it, in the Gulf locals pay none.

**Limits, to be told with it**
- In Saudi Arabia alone it is small now: more and more companies pay two or four times a year, and only about 8 payouts a year fit. The gain needs Kuwait, Qatar and Dubai, so a broker who trades there, and costs near 0.4% a round trip (at 0.8% it still holds, at 1.5% nothing is left).
- About a third of the trades lose; the worst Saudi one -14%. All trades fall between February and June, up to two thirds of the account at work in the busiest weeks.
- A purchase needs an announced date. If a meeting is moved or votes the payout down, the trade is off; the test cannot see such cases (rare).
- Half of the gain is the night into D, when the price falls by less than the payout. A foreigner who pays tax on payouts loses part of it.
- It is the seventeenth question of the night, but with t values of 5 to 8 in markets it was not made for, luck is not a likely explanation.

`PREREG.md` (with the addendum) · `yearly129.py/.out` · `extra129.py/.out` · `dates.md`.
