# Round 86 plan (written 2026-12-04 before any result): what does each part of the rule add?
Part of the improvement loop (the user, 2026-12-04). Rounds 77-85 tried to add things; none passed. This round goes the other way: it
removes one part of the live rule at a time. A part that adds nothing is a cost: it is one more thing that can flip a decision (round 77:
4321's buy was cancelled by the market model moving from +0.16% to -0.00%) and one more model to refit.

## Versions (each is the live rule minus one part; everything else unchanged: 5 x 5%, most volatile first, hold 40, costs, T-bill)
- no market model gate (the yearly market model above 0)
- no ML rank gate (ranker C at 50% or more)
- no loss filter (the user's rule since round 36: no buys in loss-making companies) - reported for information; it stays the user's call
- daily touches only (no weekly touch)
- weekly touches only (no daily touch)
- no market momentum gate (any market, not only sell-offs)

## Reported
Growth, worst drawdown, trades, winners and average trade per period (2013-19, 2020-26), and the change against live. For the parts the
simplified rule also has (daily, weekly, market momentum), the same on Saudi 2004-12 (terminal library, simplified rule).

## Decision (fixed now)
A part is offered for removal (a simpler rule) only if, without it:
1. in 2013-19 AND 2020-26, growth is at most 0.25 points lower than live and the worst drawdown at most 0.5 points deeper;
2. in 100 paired noise replays (round 77's revision noise), condition 1 holds against that replay's live in at least 70% of replays, in
   each period;
3. for the daily / weekly / market momentum parts, condition 1 also holds on 2004-12 with the simplified rule.
The ML-based parts (market model, ML rank, loss filter) cannot be checked on 2004-12; that is stated with the result.
A part that passes is offered to the user; nothing live changes in this round. The loss filter is not offered for removal whatever
the result, because it is the user's own rule; its effect is reported only.
