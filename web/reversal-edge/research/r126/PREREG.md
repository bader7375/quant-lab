# Round 126 plan: a bounce after the tax year in other countries? (written and pushed on 25 December 2026, before any result)

**Why.** Rounds 123 and 125 found a bounce of American funds after the end of the tax year, and the reason given is tax selling. If the reason is right, the same must happen in countries whose tax year ends in another month, at *their* date. That is a hard test of the reason, and it could give the waiting money
two or three windows a year instead of one.

**Countries** (chosen because many private savers hold listed funds with a fixed number of shares there, and Yahoo has the prices): **Australia**, tax year ends 30 June. **Britain**, 5 April. **Canada**, 31 December. Studies of shares, not funds, reported such effects for Australia (July) and Britain (April)
long ago; I know of none on these funds after costs.

**Funds.** The lists in `fetch126.py` were written from memory before any price was looked at: 320 + 178 + 152 tickers, of which Yahoo has 189 + 106 + 57. Read off the names only, companies, exchange-traded funds, bullion and tax-free venture trusts were thrown out (`NOT` in `tax126.py`). Price errors are repaired by round 125's rule;
a factor of 100 (pounds and pence) is added to its list.

**The rule: round 125's, unchanged except dates and costs.** Evening of the fifth-last session up to the tax date. Funds whose price is lower than at the tax date a year before. Of these the ones furthest below their own 250-session average in units of their own swing, 30% of the usable funds, 8 to 40. Bought at the next close, sold at the close of the first
session after one more month. A year counts when at least 15 funds are usable. Costs a round trip: Australia 0.8%, Canada 0.8%, Britain 1.2% (0.5% stamp duty on purchases). Payouts counted.

**Step 1, each country on its own, turns 2000 to 2019 (Canada to 2018/19).**
1. Average +1.0% or more after costs, and above 0 in at least 65% of the turns.
2. Better than the same choice around the same day of the other eleven months, difference with t 2 or more.

A country that fails one of them ends there; its later years are not computed.

**Step 2, once, the 7 turns 2020 to 2026 (Canada 2019/20 to 2025/26).**
3. Average +1.0% or more after costs, at least 5 of 7 above 0.
4. Better than the same choice in the other months.
5. Better than 90% of 200 random choices of as many funds on the same evenings.
6. Above 0 with double costs and one day late together.

All hold: proposed for paper as another window, never started without the user's yes. Reported whatever comes.

**Known weakness.** Mostly funds that hold shares, so the market of these weeks adds noise. Only funds that still exist. Three countries are three more questions; one lucky yes among them has a chance of about 1 in 14 at step 1.

My guess: Australia 1 in 3, Canada 1 in 3, Britain 1 in 6 to hold step 1.
