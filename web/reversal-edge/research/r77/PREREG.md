# Round 77 plan (written 2026-12-04 before any result): how fragile is the live rule?
The user (2026-12-04): "Now let's do a loop of trying to improve the strategy. Take all tokens needed and time." Round 77 opens the
loop. Since 24 Nov the live list changed its own past decisions several times (6004 entered and left the plan book six times; the
4321 buy of Thu 26 Nov was cancelled on Sunday morning). Both cases sat right on a gate: the ML rank bar (50%) and the market model
bar (above 0). Before trying new rules, this round measures how much the plan's results hang on such knife-edges.
Data: a frozen copy of the live pipeline (scratchpad/snap: prices, features, ranker C, market model, to the Thu 03 Dec 2026 close).
Baseline (replicated before writing this plan, it equals the live record): 5 x 5%, 2013-19 +3.10% a year / worst drawdown 6.6%,
2020-26 +5.22% / 4.9%.

## Tests (all on the plan book's own engine: same signals, slots, volatility order, 40-session hold, costs, T-bill on idle money)
A. Threshold surfaces. ML bar 40/45/50/55/60% x market-model bar -0.50/-0.25/0/+0.25/+0.50% (25 settings), and the market momentum bar
   -0.8/-1.0/-1.18/-1.4/-1.6 with the others live. Growth, worst drawdown and their ratio per era (2013-19, 2020-26).
B. Knife-edge census: the share of the plan's trades (2013-26) whose ML rank was within 3 points above the bar or whose market model
   was within 0.25 points above 0, and how those trades did against the rest.
C. Noise test: 200 replays with random revisions of the kind seen live: each ML rank moved by a normal amount (sd 3 points, each
   stock-day on its own) and each day's market model by a normal amount (sd 0.15 points); also half and double these sizes.
   Reported: the 5-95% range of growth and drawdown per era, and where the live numbers fall in it.
D. Live drift: the snapshot's values today for the two cases seen live (6004 on 19 Nov, 4321 on 26 Nov) against what the lists said.

## Decisions fixed now
- The bars stay unless a neighbouring setting has higher growth AND no deeper drawdown in BOTH eras AND the settings next to it are
  also at least as good as live (a plateau, not a single lucky point).
- If the noise band (C, observed sizes) of yearly growth is wider than 1 point in either era, the published records are labelled
  approximate and a decision log (each decision frozen once it is sent) is proposed as a live fix. Nothing live changes in this round.
