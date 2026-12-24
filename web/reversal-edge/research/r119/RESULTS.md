# Round 119 results: a second kind of learner in the stock score (24 December 2026)

**Short answer: no. Today's score stays as it is.** On Saudi stocks no blend was better than today's recipe in both old windows, so the round stopped at step 1 and 2020-26 was not computed.

Rank link x 100 with the next 40 sessions (difference to today's recipe, t-value):
| | Saudi 2013-16 | Saudi 2017-19 | US 1994-2003 | US 2004-12 | US 2013-19 |
|---|---|---|---|---|---|
| **today: decision trees** | **+13.98** | **+16.14** | +3.15 | +4.32 | +1.83 |
| straight line alone | +10.51 (-2.1) | +10.81 (-4.6) | +3.02 (-0.2) | +2.47 (-2.1) | +1.50 (-0.4) |
| small neural nets alone | +8.41 (-3.6) | +14.15 (-2.0) | +4.60 (+1.8) | +4.42 (+0.1) | +1.73 (-0.1) |
| trees + line | +13.37 (-0.7) | +15.01 (-2.1) | +3.55 (+0.8) | +3.77 (-1.1) | +1.89 (+0.1) |
| trees + nets | +12.04 (-2.5) | +16.13 (-0.0) | +4.30 (+2.7) | +4.70 (+1.1) | +1.87 (+0.1) |
| all three | +12.20 (-1.8) | +15.22 (-1.7) | +4.13 (+1.7) | +4.20 (-0.2) | +1.90 (+0.2) |

- On Saudi stocks the trees find something the other two learners do not see (combinations of facts), and averaging waters it down.
- On US shares trees + nets was better in all three windows (+0.58 on average, t 2.6), but the US link itself is a quarter of the Saudi one: nothing to trade on.
- With this, three rounds in a row (106: longer history, 112: nine more facts, 119: other learners) could not improve this score on Saudi stocks. **More data of a new kind would be needed, not a cleverer model.**

`PREREG.md` (pushed before the run) · `learners119.py` · `judge119.py/.out/.json` (every number, also for stocks that fell and for the heavy and light thirds).
