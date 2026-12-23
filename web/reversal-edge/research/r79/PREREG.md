# Round 79 plan (written 2026-12-04 before any result): put the idle money to work with the other tested timing edges
Part of the improvement loop (the user, 2026-12-04). The live Saudi plan holds at most 25% in stocks and sits mostly in the
money-market fund; its edge is timing (buying in market sell-offs). Two other timing edges are already tested and shown in the daily
list: the US sell-off swing (rounds 34/36) and the SPY dip (RSI(2), round 35). This round asks whether one account that runs them
together beats the Saudi plan alone, and whether that beats simply making the Saudi positions bigger.

## Sleeves (rules exactly as in the daily list; no new parameters)
- S0 Saudi Z score plan (live): 5 slots x 5% of the account, most volatile first, hold 40 sessions.
- US1 US sell-off swing, stocks: US equal-weight large-cap momentum -1.18 or lower; a large cap whose daily stretch Z first reaches
  -1.67 (or weekly -1.13) is bought at the next US open; 5 slots x 5%, most volatile first; hold 40 sessions.
- US2 the same window with SPY instead of stocks: one 5% SPY tranche per US signal day, at most 5 open, each held 40 sessions.
- DIP SPY dip: RSI(2) below 10 while above its 200-day average -> buy SPY at the next open with 25% of the account; sell at the
  next open after a close above the 5-day average, or after 10 sessions.
Accounts: A0 = S0; A1 = S0 + US1; A2 = S0 + US2; A3 = S0 + DIP; A4 = S0 + US1 + DIP. Saudi-only scaled for comparison: S0 at 7.5%
and 10% per position. One account on the joint Saudi + US calendar: positions sized from the account value at the previous close,
0.20% per side, idle money at the T-bill rate per calendar day, Saudi and US positions marked at their own last close.
Eras: 2013-19 and 2020-26 (full Saudi rule); 2004-12 with the simplified Saudi rule (library; no ML/market model/loss filter) and the
same US sleeves (this era holds the 2006 Saudi crash and 2008).

## Decision (fixed now)
A combination is offered only if, in 2013-19 AND 2020-26:
1. its growth / worst drawdown ratio is higher than A0's, and
2. its growth is higher than the Saudi-only account scaled to the same worst drawdown (linear between the 5%, 7.5% and 10% sizes;
   beyond 10%, extended on the 7.5-10% slope), so it beats simply buying bigger Saudi positions;
3. and in 2004-12 its ratio is not lower than the simplified Saudi plan's alone.
Also reported: each sleeve alone, the worst calendar years, and the 2008 / 2020 / 2022 drawdowns. Nothing live changes in this round;
the US sleeves need a broker with US access, which is the user's call.
