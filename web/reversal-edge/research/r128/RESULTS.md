# Round 128 results: shares climb before their dividend date, but my first rule used some dates nobody knew yet (25 December 2026)

**Short answer: the effect is real, this version of the rule does not pass.** Lines 1 to 5 held, line 6 failed: 3 of the first 10 payouts I could look up had been announced only *after* the day of the purchase. The repaired rule (companies that pay once a year only) is round 129.

| line | rule A: yearly payouts of 2% or more, bought at the open of D-7, sold at the open of D | rule B: board payouts, bought D-2, sold D |
|---|---|---|
| 1. Saudi 2020-26, after 0.4% costs | 161 trades, +1.28% each, 60% above 0, +1.25% over the market (t 3.3): **holds** | 723 trades, -0.03% each: **fails** |
| 2. Kuwait, Qatar, Dubai 2010-26, never looked at | 915 trades, +1.86% each, +1.58% over the market (t 9.6), all three above 0: **holds** | holds |
| 3. against 500 random choices | better than 100%: **holds** | holds |
| 4. double costs; a day late | +0.88%; +1.44%: **holds** | -0.43%; -0.03%: **fails** |
| 5. the account with Strategy A, 2.5% each | 2013-19 +2.6/5.9 -> +4.0/5.9; 2020-26 +1.1/3.8 -> +1.8/3.9; 2023-26 +0.9/3.4 -> +1.8/3.4: **holds** | not looked at |
| 6. was the date public? | 7 of the first 10 found: **FAILS** (9 in 10 were needed) | not looked at |

(growth a year / worst fall in %. D = dividend date, the first day a new buyer gets no payout.)

**The three late ones:** Maharah, D 20 March 2022, announced 10 March, my purchase 9 March (https://www.argaam.com/en/reports/company-dividend/27331). Cenomi Centers, D 2 April 2024, announced 26 March, purchase 24 March (https://www.argaam.com/en/reports/company-dividend/40308). Saudi Cement, D 30 June 2025, announced 24 June, purchase 19 June
(https://www.zawya.com/en/capital-markets/equities/saudi-cement-to-distribute-10-of-capital-as-dividends-for-h1-25-jmp0hj8y). All three boards pay twice a year without the shareholder meeting.

**The learned payout score fails** (`learn128.out`). Taught by up to 19,900 payouts of 20 other countries, its better half beat the plain rule by at most +0.19 points a trade (+0.30 was asked), and for yearly payouts it ordered them slightly the wrong way round. Which payouts climb more cannot be told from price, size of the payout, its growth, trend, swing or market.

**Checks of the data after the exam.** The share price really falls on D: by 74 to 96% of the payout in the middle, and D is the day of the biggest fall in 65 to 84% of the cases (`dates128.out`), so the dates are right. Sold at the *close* of D, which is always a real trade: Saudi 2020-26 +1.13% over the market (t 3.0), the three Gulf markets +1.05% (t 5.8) instead of
+1.58% (`closes128.out`). Kuwait's opening prices on D flatter the result; the closing number is the one to believe there.

**A mistake of Yahoo's, found on the way:** its "dividends included" prices for Kuwait hold each payout 1000 times too small. 968 of 976 payouts were put in again here. Rounds 121 and 122 had used the wrong prices; see their addenda.

`PREREG.md` (with the addendum) · `lib128.py` · `design128.py/.out` (36 versions, 2013-19) · `opens128.py/.out` · `learn128.py/.out` · `exam128.py/.out` (`exam128_first.out`: the first run stopped with a program error in rule B; rule A's numbers are the same) · `account128.py/.out` · `dates128.py/.out` · `closes128.py/.out`.
