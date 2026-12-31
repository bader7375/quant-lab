# Round 91 plan (written 2026-12-04 before any result): size Strategy A's positions by how broad the sell-off is
Loop 2 (the user: "Do another loop to improve the strategy"). Strategy A is mostly cash (about 3.5% of the account in stocks on average);
its worst drawdowns come from broad sell-offs, when many positions are bought together and fall together. Idea: a position bought when
few stocks are stretched (a narrow sell-off) adds less shared risk than one bought when many are, so it can be bigger.
- Breadth on a signal day = the share of eligible (liquid, listed 120+ sessions) stocks whose daily stretch Z is at or below -2.22.
- Threshold = the median breadth of A's candidate signals in 2013-19 (design data only).
- B1: positions 3.75% on narrow days (breadth below the threshold) and 1.25% on broad days (A: 2.5% always).
  Neighbours: the threshold at the 35th and at the 65th percentile.
  Information only (not in the decision): a milder split 3.125% / 1.875%.
Everything else as A: lines -2.22 / -1.87, ML 50%+, market model above 0, momentum -1.18 or lower, profitable, liquid, 10 positions,
at most 2 new buys a day, most volatile first, hold 40, no stop, costs, T-bill on idle money. Era 1 (2004-12, terminal library):
the simplified rule (no ML parts), breadth computed the same way on the library, the same numeric threshold.

## Comparison: "scaled A" = A with smaller or bigger positions (1.25% to 7.5%), read at the candidate's worst drawdown.
## Decision (fixed now). B1 passes only if all hold:
1. 2013-19 AND 2020-26: growth higher than A's and higher than scaled A.
2. Both neighbours beat scaled A in both periods.
3. Noise: in 100 paired replays (ML rank sd 3 points, market model sd 0.15 points) it beats that replay's scaled A in 70%+ of replays,
   in each period.
4. 2004-12 (simplified rule): growth higher than the simplified A scaled to the same drawdown.
A passing candidate is offered to the user; nothing live changes in this round.
