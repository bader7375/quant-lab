# Round 129 results: the payout climb is real but small, and lives in Kuwait, Dubai and Qatar, not in Saudi Arabia any more (25 December 2026)

**Short answer.** Companies that pay once a year, 2% or more: buy at the open seven sessions before the dividend date D, sell at the open of D. The payout belongs to whoever held the share the evening before. All six lines hold. But with the strictest count the gain is about **+1.2% a trade after 0.4% costs in the Gulf (45 to 55 trades a year) and close to nothing in Saudi Arabia since 2020**. It is a small extra for somebody who can trade cheaply in Kuwait, Dubai and Qatar, no more.

| | trades | after 0.4% costs | above 0 | over the own market (t by weeks) | **strict count**: after costs / over the market (t) |
|---|---|---|---|---|---|
| Saudi 2013-26 | 201 | +1.24% | 60% | +0.89% (3.1) | +0.96 / +0.60 (2.1) |
| Saudi 2020-26 | 58 | +0.93% | 55% | +0.93% (1.5) | **+0.17 / +0.25 (0.4)** |
| Kuwait 2010-26 | 243 | +2.14% | 72% | +2.12% (7.3) | +1.88 / +1.75 (6.3) |
| Qatar 2010-26 | 360 | +0.77% | 56% | +0.53% (2.2) | +0.68 / +0.47 (1.9) |
| Dubai 2010-26 | 126 | +1.53% | 62% | +1.28% (3.7) | +1.24 / +0.99 (2.8) |
| the three Gulf markets | 729 | +1.36% | 62% | +1.19% (7.0) | **+1.18 / +0.99 (5.9)** |
| the same, sold at the close of D | 729 | +0.88% | 57% | +0.67% (3.8) | +0.77 / +0.53 (3.0) |

*Strict count* (`redate129.py`): in 3 to 10% of the payouts the opening prices show that the true date was a day or more later or earlier than in Yahoo's list; there the trade was moved to the true date.

| line | result |
|---|---|
| 1. Saudi, both periods above 0 and above the market, t 2 or more, 55% above 0 | **holds** (t 3.1, 60%); in the strict count 2020-26 is above 0 by a hair only |
| 2. Gulf, also from 2020 on, also at the close of D | **holds** |
| 3. better than 95% of 500 random choices | **holds** (+1.24% against a 95th place of +0.49%) |
| 4. double costs +0.83%, a day late +1.29%, sold at the close +1.30% | **holds** |
| 5. the account | **holds**, see below |
| 6. were the dates public? 30 drawn at random, 23 found, 23 known before the purchase (`dates.md`) | **holds** |

**The account, strict count** (growth a year / worst fall, 2.5% of the account in each trade; `account129.out`):

| | 2013-19 | 2020-26 | 2023-26 |
|---|---|---|---|
| Strategy A alone | +2.6 / 5.9 | +1.1 / 3.8 | +0.9 / 3.4 |
| with the Saudi payouts | +3.3 / 6.0 | +1.1 / 3.8 | +0.9 / 3.4 |
| with the Gulf payouts | +3.6 / 6.0 | **+3.1 / 4.0** | **+3.3 / 3.4** |
| the same, double costs on them | +3.2 / 6.3 | +2.5 / 4.2 | +2.7 / 3.4 |
| the same, sold at the close of D | +3.4 / 6.0 | +2.1 / 4.4 | +2.1 / 3.4 |

**The gain lives one morning only** (`exits129.out`). Two sessions after D nothing is left over the market in any of the four markets: people who want the payout push the price up, and it sinks back when they leave. Whoever does not sell in the opening auction of D loses the trade.

**Most of it stands in one opening price** (`path129.out`, strict dates, over the market, before costs; drawn for the terminal, seen after the exam). In the Gulf a holder is +0.15% ahead after one session, +0.45% at the opening
of the last day before D, and +1.39% at the opening of D: two thirds of the gain is that the price opens lower by less than the payout. Three sessions later it is +0.09%. In Saudi Arabia +0.62%, then +1.00%. So the trade stands or falls with one
order in one opening auction.

**After 2020 in 20 other countries** (never looked at before; `extra129.out`): +0.97% over the own market before costs (t 6.3, 1,430 trades), above 0 in 12 of 14 countries. So it is no Gulf oddity; in most countries the tax on payouts eats it.

**A mistake of mine, corrected.** The first version of this page said +1.77% a trade in the Gulf. In Dubai 22 payouts had been counted twice, and nine payouts of one Qatari company were about 3.6 times too large in Yahoo's list. I found it by counting every trade again from the plain prices (`rawcheck129.py`); the numbers above are the repaired ones, the first ones are in `first/`. No line changed, but the gain is smaller.

**Limits, to be told with it**
- It needs a broker for Kuwait, Dubai and Qatar and a real round trip below about 0.8%. The dates come from the companies' announcements; there is no machine feed here.
- About four trades in ten lose. All fall between February and June.
- A foreigner who pays tax on payouts loses part of it.

`PREREG.md` (with the addendum) · `yearly129.py/.out` · `extra129.py/.out` · `rawcheck129.py/.out` · `exits129.py/.out` · `redate129.py/.out` · `account129.py/.out` · `path129.py/.out/.json` · `dates.md` · `first/`.
