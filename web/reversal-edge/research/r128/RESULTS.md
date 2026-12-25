# Round 128 results: shares climb before their dividend date, but my first rule used some dates nobody knew yet (25 December 2026)

**Short answer: the effect is real, this version of the rule does not pass.** Lines 1 to 5 held, line 6 failed: 3 of the first 11 payouts I looked up had been announced only *after* the day of the purchase. The repaired rule (companies that pay once a year only) is round 129.

| line | rule A: yearly payouts of 2% or more, bought at the open of D-7, sold at the open of D | rule B: board payouts, bought D-2, sold D |
|---|---|---|
| 1. Saudi 2020-26, after 0.4% costs | 163 trades, +1.34% each, 61% above 0, +1.24% over the market (t 3.4): **holds** | 705 trades, -0.03% each: **fails** |
| 2. Kuwait, Qatar, Dubai 2010-26, never looked at | 896 trades, +1.46% each, +1.22% over the market (t 8.0): Kuwait +2.23, Qatar +0.48, Dubai +1.09: **holds** | holds |
| 3. against 500 random choices | better than 100%: **holds** | holds |
| 4. double costs; a day late | +0.94%; +1.48%: **holds** | -0.43%; -0.02%: **fails** |
| 5. the account with Strategy A, 2.5% each | 2013-19 +2.6/5.9 -> +4.0/5.9; 2020-26 +1.1/3.8 -> +1.9/3.9; 2023-26 +0.9/3.4 -> +1.9/3.4: **holds** | not looked at |
| 6. was the date public? | 8 of the 11 found: **FAILS** (9 in 10 were needed) | not looked at |

(growth a year / worst fall in %. D = dividend date, the first day a new buyer gets no payout.)

**The three late ones:** Maharah, D 20 March 2022, announced 10 March, my purchase 9 March (https://www.argaam.com/en/reports/company-dividend/27331). Cenomi Centers, D 2 April 2024, announced 26 March, purchase 24 March (https://www.argaam.com/en/reports/company-dividend/40308). Saudi Cement, D 30 June 2025, announced 24 June, purchase 19 June
(https://www.argaam.com/en/article/articledetail/id/1823263). All three boards pay twice a year without the shareholder meeting.

**The learned payout score fails** (`learn128.out`). Taught by up to 19,900 payouts of 20 other countries, its better half beat the plain rule by at most +0.19 points a trade (+0.30 was asked), and for yearly payouts it ordered them slightly the wrong way round. Which payouts climb more cannot be told from price, size of the payout, its growth, trend, swing or market.

## Two data errors, found and repaired after the exam (the numbers above are the repaired ones, the first ones are in `first/`)
1. Yahoo's "dividends included" prices for Kuwait hold each payout 1000 times too small. I first put the missing payouts in again, but
2. in Dubai some payouts sit one row away from their date in those prices, so my repair counted them **twice** (22 of 126 yearly trades), and Yahoo's list holds impossible ones (Widam, Qatar: nine payouts of 15 to 24%, about 3.6 times too large).

Now all prices are built from the plain closing prices and the list alone, each payout exactly once, double and impossible entries left out (`../r121/payouts121.py`). The first Gulf number, +1.86% a trade, was too good; the right one is **+1.46%**. No line changed. Rounds 121 and 122 had used Yahoo's prices; they were repeated too, see there.

**Selling later loses it again** (`closes128.out`): at the close of D the three Gulf markets still had +0.68% over the market (t 4.2), at the next open +0.37%.

`PREREG.md` (with the addendum) · `lib128.py` · `design128.py/.out` (36 versions, 2013-19) · `opens128.py/.out` · `learn128.py/.out` · `exam128.py/.out` · `account128.py/.out` · `dates128.py/.out` · `closes128.py/.out` · `first/` (all outputs before the repair; `exam128_crashed.out`: the very first run stopped with a program error in rule B, after rule A was done).
