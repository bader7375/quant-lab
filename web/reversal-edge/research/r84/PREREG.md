# Round 84 plan (written 2026-12-04 before any result): extra slots for the plan's best signals
Part of the improvement loop (the user, 2026-12-04). Rounds 80-83 are used by another research branch, so this loop continues at 84.

## Why
Round 70 found the plan's main weak point: the first day of a sell-off fills the 5 slots, and they stay full for 40 sessions. Signals
from session 6 of a sell-off on were much better (2013-26: sessions 6-15, 89% winners, +23.3% per paper trade; sessions 16-40, 94%,
+15.7%), but the plan took only 2 of these 165. Signals after the market turn were also better (85% winners, +17.4%, against 66%,
+9.4% before the turn). Round 70 tested waiting (buy only from session 5 or 10) and pacing: lower drawdown, but less growth in
2020-26 at the same size. This round keeps every live trade and adds a few extra slots that only the later signals may use.

## Candidates
- L (late slots): the 5 live slots plus 3 extra 5% slots. A signal may use an extra slot only from session 6 of its sell-off.
  Sell-off: a run of signal days (days on which the rule starts a paper trade); a new one starts after 20 sessions with no signal.
  A signal's session = sessions since the first signal day of its sell-off (the first day is session 0). This uses past data only.
  Neighbours: 2 or 4 extra slots (from session 6); 3 extra slots from session 3 or from session 10.
- T (turn slots): the 5 live slots plus 3 extra 5% slots that only signals inside the market-turn window may use (the turn of
  option 7 / plan A: the TASI proxy 4% above its 20-day low after a 10% fall, within 20 sessions). Neighbours: 2 or 4 extra slots.
- A signal that may use an extra slot takes a free extra slot first and a main slot only when the extra slots are full. Every
  other signal uses the main slots exactly as live. Most volatile first, 5% each, hold 40 sessions, no stop, same costs.

## Comparison: the live plan scaled to the same worst drawdown
Extra slots add money at risk, so a candidate must beat simply buying bigger live positions. The live account is run at 2.5%, 5%,
7.5%, 10%, 12.5% and 15% per position. "Scaled live" = its growth at the candidate's worst drawdown, read off the line through these
points (straight lines between neighbouring sizes; beyond 15% extended on the 12.5-15% slope; below 2.5% towards no drawdown at the
cash return).

## Decision (fixed now). A candidate passes only if all hold:
1. Full live rule, in 2013-19 AND 2020-26: growth higher than live and higher than scaled live.
2. Plateau: every neighbour also beats scaled live in both periods.
3. Noise: in 100 paired replays with round 77's revision noise (ML rank sd 3 points, market model sd 0.15 points), the candidate's
   growth beats that replay's own scaled live in at least 70% of replays, in each period.
4. Era 1 (Saudi 2004-12 from the terminal's library, simplified rule: no ML rank, market model or loss filter): growth higher than the
   simplified live plan scaled to the same worst drawdown.
Also reported: the trades the extra slots add (number, winners, average), the worst calendar year, the drawdown in 2006, 2008,
2015, 2020 and 2022, and the average and highest share of the account in stocks.
A passing candidate is offered to the user. Nothing live changes in this round.
