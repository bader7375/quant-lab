# Round 90 plan (written 2026-12-04 before any result): better use of Strategy A's daily cap
Loop 2 (the user, 2026-12-04: "Do another loop to improve the strategy"). Strategy A buys at most 2 new stocks a day, most volatile
first; the other signals of that day are skipped and, as in the tested rule, their stocks stay blocked for 40 sessions. Round 88 found
A gives up growth in fast rebounds (2020-26), where the first sell-off day held the best trades. Four ways to handle the cap:
- C1 weekly signals first: among a day's signals, weekly touches go first (they were the stronger signals in rounds 33 and 86), then
  the most volatile. Neighbours: the same order with 1 and 3 buys a day (each judged against A with that cap).
- C2 a bigger first-day cap: on the first signal day of a sell-off (a new one starts after 20 sessions with no signal) up to 4 buys,
  then 2 a day. Neighbours: first-day caps 3 and 5.
- C3 carry skipped signals: a signal skipped by the cap stays a candidate for 5 sessions and can be bought at a later open (held 40
  sessions from its own entry), ordered with the new signals by volatility. Neighbours: 3 and 10 sessions.
- C4 no block for skipped signals: only bought stocks are blocked (while held); a skipped stock can be bought on its next fresh touch.
  Neighbours: the same with 1 and 3 buys a day (each judged against A with that cap).
Everything else as A: lines -2.22 / -1.87, ML 50%+, market model above 0, momentum -1.18 or lower, profitable, liquid, 10 slots x 2.5%,
hold 40, no stop, costs, T-bill on idle money. Era 1 (2004-12, terminal library): the simplified rule (no ML parts) with the same lines.

## Comparison: "scaled A" = Strategy A with smaller or bigger positions (1.25% to 7.5%), read at the candidate's worst drawdown.
## Decision (fixed now). A candidate passes only if all hold:
1. 2013-19 AND 2020-26: growth higher than A's and higher than scaled A.
2. Both neighbours beat their own scaled comparator in both periods.
3. Noise: in 100 paired replays (ML rank sd 3 points, market model sd 0.15 points) it beats that replay's scaled A in 70%+ of replays,
   in each period.
4. 2004-12 (simplified rule): growth higher than the simplified A scaled to the same drawdown.
A passing candidate is offered to the user; nothing live changes in this round.
