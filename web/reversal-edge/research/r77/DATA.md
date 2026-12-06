Data for rounds 77-79: a frozen copy ("snap") of the live pipeline, with data to the Thu 03 Dec 2026 close. It was copied from the
scheduled-run work folder (daily, r27, edge26, strat, tadawul, r33, ml26: prices, features, ranker C, market model) into
scratchpad/snap, so the live list's data could keep updating while the research ran on fixed data. lab.py looks for it at ../snap
(next to the round folders). It is not committed here (735 MB); rebuild it with daily/bootstrap.sh and the daily run up to that close.
