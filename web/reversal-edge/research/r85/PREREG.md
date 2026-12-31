# Round 85 plan (written 2026-12-04 before any result): a calm-near-the-high sleeve for the idle money
Part of the improvement loop (the user, 2026-12-04). This is the account test offered after round 76 (open offer 13): round 76 found a
weak, Saudi-only pattern - in normal markets, calm stocks near their 1-year high beat the market a little over the next 40 sessions
(about +1.3% per 40 sessions against the market in 2013-19, 2020-26 and 2004-12; not in the US). The live plan sits in cash in
normal markets, so this pattern could use that money without touching the plan. Round 79 showed the risk: money added outside the
plan can deepen the crashes. Round 76's evidence is already used, so this round can only measure an account, not prove the pattern.

## The sleeve (one fixed setting; neighbours only for the plateau check)
- Every 20 sessions (counted from the first session of each test period), at the close: if market momentum is above -1.18 (a normal
  market), take the liquid stocks (the plan's own liquidity rule), keep the calmest 60% by daily range (ATR %: 14-day average true
  range / close, as in round 76), and choose the 10 closest to their 1-year high (close / highest close of the last 250 sessions).
- Trades at the next open: stocks that left the list are sold; new ones are bought with 2.5% of the account each (25% in all at
  most); stocks that stay are kept as they are. 0.20% per side.
- Out of the market: at the open after any close with market momentum at -1.18 or lower (the plan's sell-off window), the sleeve
  sells everything and waits for the next 20-session date with a normal market.
- The live Z plan runs unchanged next to it (5 x 5%, its own rules); idle money earns the T-bill rate.
- Neighbours: 5 or 20 stocks (same 25%); the calmest 40% or 80%; every 10 or 40 sessions; out of the market at momentum -0.5 or -2.0.

## Comparison and decision (fixed now; as in round 84)
"Bigger live" = the live plan alone with bigger positions (2.5% to 15%) at the same worst drawdown as the combined account.
The sleeve passes only if all hold:
1. Full live rule, in 2013-19 AND 2020-26: the combined account's growth is higher than live and higher than bigger live.
2. Plateau: every neighbour's combined account also beats bigger live in both periods.
3. Noise: in 100 paired replays with round 77's revision noise (ML rank sd 3 points, market model sd 0.15 points), the combined
   account beats that replay's bigger live in at least 70% of replays, in each period.
4. Era 1 (Saudi 2004-12 from the terminal's library; the plan with the simplified rule, the sleeve unchanged): growth higher than
   the simplified plan scaled to the same worst drawdown.
Also reported: the sleeve alone (with cash), its monthly correlation with the plan, the worst calendar year, the drawdown in 2006,
2008, 2015, 2020 and 2022, the share of the account in stocks, and the number of sleeve trades.
A passing sleeve is offered to the user. Nothing live changes in this round.
