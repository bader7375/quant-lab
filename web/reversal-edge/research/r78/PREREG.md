# Round 78 plan (written 2026-12-04 before any result): five new rules for the Saudi Z score plan
Part of the improvement loop the user asked for on 2026-12-04. Round 77 found the live rule robust (flat threshold surfaces, few
knife-edge trades, noise band below 0.6 points a year), so new rules are compared against it directly.

## Candidates (one fixed setting each; neighbours only for the plateau check)
- C1 Market exit: sell at the open after the first close, from the 10th session held, on which market momentum is back to 0 or
  higher; at most 60 sessions. (Rationale: the edge is the market's rebound; leave when it is done.) Neighbours: momentum -0.5 / +0.5.
- C2 Pre-turn cap 3: at most 3 positions bought before the market turn at once (round 70's A3: better than live in both eras then,
  but not that round's pick). Neighbours: cap 2 / cap 4.
- C3 Deep sizing: 7.5% per position when market momentum at the signal is -2.53 or lower ("deep mean-reversion zone"), else 5%.
  Neighbours: deep line -2.0 / -3.0.
- C4 Hold 60: hold 60 sessions instead of 40 (round 70's E5: better in 2013-19, a tie in 2020-26 then). Neighbours: 50 / 70.
- C5 Two tranches: 2.5% at the signal and 2.5% 5 sessions later (same exit; the slot is taken from the first open). Neighbours: 3 / 10.
Reference only (declined by the user on 15 Nov): pacing, at least 3 sessions between two new positions.

## Data and engine
Full live rule: the plan book's engine on the frozen snapshot (round 77), 5 slots, most volatile first, costs, T-bill on idle money,
2013-19 (design) and 2020-26 (confirm). Era 1: Saudi 2004-12 from the terminal's built-in library, with the live rule minus the
parts that need the ML models (stretch Z daily/weekly touch, market momentum -1.18 or lower, liquid; no ML rank, market model or
loss filter), same slots, order, hold and costs, idle money at the same T-bill series; the same simplified rule is also shown for
2013-26 to link the two.

## Decision (fixed now)
A candidate passes only if all hold:
1. Full live rule: higher yearly growth AND a worst drawdown no deeper than live, in 2013-19 AND in 2020-26.
2. Plateau: both neighbours also have growth at least equal to live in both eras.
3. Noise: in 100 paired replays with round 77's revision noise (ML rank sd 3 points, market model sd 0.15 points), the candidate's
   growth beats live's in at least 70% of replays in each era.
4. Era 1: on the simplified rule, growth not lower and drawdown not deeper than the simplified baseline in 2004-12.
A passing candidate is offered to the user; nothing live changes in this round.
