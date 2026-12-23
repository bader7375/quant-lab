#!/bin/sh
# Fable daily step. Run it AFTER the live pipeline (research/daily/run.sh) has refreshed the work folder: it reads that folder and
# changes nothing in it except its own subfolder fable/. About 10 seconds.
# Usage: sh run.sh <work folder>      -> <work>/fable/fable_latest.json, day_<close>.json, brief_<close>.md (printed), strat_*.json (the strategy book and the Saudi short book),
#                                        fin_table.json and financials.xlsx (company figures; Yahoo accounts refetched when older than 6 days),
#                                        lab_leaders.json (the Leaders of round 106, on paper)
W=${1:?usage: sh run.sh <work folder>}; H=$(cd "$(dirname "$0")" && pwd); export RE_WORK=$(cd "$W" && pwd)
python3 "$H/export.py" > "$RE_WORK/fable_run.log" 2>&1 || { echo "FAILED at fable export"; tail -5 "$RE_WORK/fable_run.log"; exit 1; }
python3 "$H/brief.py" || { echo "FAILED at fable brief"; exit 1; }
python3 "$H/strategies.py" > "$RE_WORK/fable_strat.log" 2>&1 || { echo "FAILED at the strategy book"; tail -5 "$RE_WORK/fable_strat.log"; exit 1; }
python3 "$H/strategies_short.py" > "$RE_WORK/fable_short.log" 2>&1 || { echo "FAILED at the Saudi short book"; tail -5 "$RE_WORK/fable_short.log"; exit 1; }
python3 "$H/fundamentals.py" --fetch > "$RE_WORK/fable_fin.log" 2>&1 || { echo "FAILED at the company figures (the terminal keeps the ones it has)"; tail -3 "$RE_WORK/fable_fin.log"; }
python3 "$H/leadersbook.py" > "$RE_WORK/fable_leaders.log" 2>&1 || { echo "FAILED at the Leaders' paper book (the terminal keeps the one it has)"; tail -3 "$RE_WORK/fable_leaders.log"; }
