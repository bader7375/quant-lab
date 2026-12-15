# Round 95 plan: a pick indicator - which crossed stock to buy (written 2026-12-15, before any test run)

## Why
The user: "of course, there is better way to select best trade. i can't just buy the one who crossed. create indicator by your
intelligent help this strategy." When several stocks cross the buy line on one day, the swing buys the most volatile first.
Rounds 66 and 79 tried six simple orders and none beat "most volatile first"; Rebound Edge (round 80) was descriptive at best.
This round builds a learned indicator from every stretched-stock event since 2002 and tests whether it picks better trades.

## Events (what the indicator learns from)
Every liquid stock's first close at stretch Z -2.0 or lower, and every first close at -2.5 or lower (one row per stock and day),
in any weather: 2002-2012 from the Tadawul library (round 92's panel), 2013-2026 from the live Saudi panel (Yahoo). Liquid = the
live rule's eligibility (120+ sessions of history, a 60-session median value traded of SAR 3m or more).

## What it predicts (three targets; one is chosen on the design years)
The trade the swing would make: buy at the next open, sell at the open after the first close with stretch Z at 0 or above, or
after 40 sessions; 0.4% round trip.
- T1: the net result.
- T2: the net result above the equal-weight market over the same days (stock choice only).
- T3: the net result minus half of the worst fall below the buy price during the trade (reward with a risk penalty).

## What it sees (features, all known at the signal close)
Stock: stretch Z and its 10, 20 and 60-session parts; weekly stretch Z; 60-session volatility and its rank among liquid stocks; the
stock-specific 20-session fall and the stock's beta (round 79's measures); distance from the 1-year high and from the 1-year low;
the 12-month trend to a month ago; distance from the 200-session average; the day's move; down closes in the last 10 sessions;
limit-down closes (9.5% or more) in the last 5; value traded in the last 5 sessions against its 60-session median; liquidity;
where the close sits in the day's range; the close against the 5-session low; sessions since the stock's previous event; the
average result and the number of the stock's own earlier events whose trades had finished.
Market: market momentum and the weather; the equal-weight market's move over 5 and 20 sessions; the share of liquid stocks at
stretch Z -2 or lower; the number of events that day; sessions since the sell-off began; the market's fall from its 1-year high
and its bounce off its 20-session low.
Not used: the ML rank, the market model and the company accounts. They start in 2013. They stay as the gated strategies' filters,
and the ML rank is a comparison.

## How it is trained (walk-forward, replayable)
One model per year: LightGBM with fixed settings (Huber loss, 8 leaves, at least 50 events a leaf, 300 rounds at learning rate
0.03, 80% of features and rows per tree, L2 penalty 1, fixed seed, deterministic). The model for year Y learns only from events
whose trade had finished before 1 January of Y. 2006-2012 scores come from models that learned from the library alone; from 2013,
the models also learn from the 2013+ events. A year's model never changes during that year, so a day's score never moves
afterwards. The models are saved with the round.

## Years
Design: 2006-2012 (library) and 2013-2019. Confirm: 2020-2026, opened once for the chosen target, with a check on 2023-2026.

## How it is judged
Decision sets: S1 = the price-only swing's candidates (first close at -2.5 or lower in storm or deep weather, liquid); S2 = the
paper swing's candidates (S1 with the live gates, 2013 on).
- Daily pick: on every day with two or more candidates, the trade result (T1) of the indicator's top pick minus that of the most
  volatile candidate (the current rule), averaged over those days, with the share of days it is better and a t-value.
- Ranking: rank correlation between score and result, by year (all events); top third against bottom third (S1).
- Accounts: the paper swing, the price-only swing and the 3-a-day swing (round 94), taking candidates best-score-first instead
  of most-volatile-first, everything else unchanged. Idle money earning nothing, 0.4% round trip.
- Comparisons: deepest stretch first; random order; the ML rank (2013 on, S2).
Design step: the target with the higher average daily-pick gain on S1, which must be above 0 in both design eras (2006-12 and
2013-19). If no target meets that, the round ends with "no indicator" and the confirm years are not opened.

**PASS (confirm years, once):**
1. Daily pick: the indicator's pick beats the most volatile candidate on average in 2020-26, on S1 and on S2.
2. Ranking: rank correlation above 0 in at least 4 of the 7 years 2020-2026.
3. Account: the paper swing taking best-score-first has growth not lower and drawdown not higher than most-volatile-first, in
   2020-26 and in 2023-26.
**HELPS** = 1, 2 and 3. **DESCRIPTIVE** = 2 holds but 1 or 3 fails (it ranks trades but does not improve the swing's choice).
**NO** = 2 fails.
Also reported, without a verdict: 0.8% costs and one session late for the account test; a quality bar (skip candidates whose
score is in the lowest 30% of the year's model's scores on its training events). A truncation test at six cut dates: features
and scores computed with the data cut there must equal the full run's.

## The bias, stated now
- Earlier rounds tried simple orders and Rebound Edge on these years; the swing's 2020-26 results have been seen many times. The
  indicator's own scores for 2020-26 have not been looked at.
- Survivorship in 2002-2012 (only companies listed in 2020).
- Many features: the model is small and walk-forward, but a learned model can still fit noise. The daily-pick test compares it
  with the current rule on the same days, which is the comparison that matters.

## What follows
Nothing live changes. The scores, with plain-word reasons, go into the terminal next to every candidate and every signal in the
strategy book, with this round's verdict. A HELPS would be offered as a paper version of the swing that picks by score.
