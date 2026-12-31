#!/bin/sh
# Every test of the page, four at a time (about 80 seconds):   sh run.sh <store>
# <store> = a folder with the documents of the online page, one file each: <store>/<collection>/<document>.json (python3 ../../store_from_list.py writes it from a list read with the artifact tools).
# The tests of the numbers (python3 ../src/test_*.py) need the research folder too: RE_WORK, and R131_OPEN=1.   Pictures: SA=1 STORE=<store> VIEW=chart-2222 node crop.cjs <page> <prefix> light 390 844 full=name
cd "$(dirname "$0")" || exit 1; [ -d "$1" ] || { echo "give the folder with the documents"; exit 1; }
STORE=$(cd "$1" && pwd); export STORE; PAGE=$PWD/../reversal-edge-fable.html; export PAGE; LOG=${LOG:-$(mktemp -d)}; export LOG
one='set -- $1; n=$1_$2_$4; t=$(date +%s); timeout 200 node $1.cjs "$PAGE" "$STORE" $2 $3 $4 > "$LOG/$n.log" 2>&1; r=$?; echo "$n: $(tail -1 "$LOG/$n.log" | cut -c1-150) ($(( $(date +%s) - t )) s)"; exit $r'
printf '%s\n' "walk 390 844" "walk 360 740 dark" "walk 1280 860" "ideastest 390 844" "ideastest 1280 860" "shorttest 390 844" "shorttest 1280 860" "vwtest 390 844" "vwtest 1280 860" "vwtest 360 740" "optest 390 844" "optest 1280 860" "risktest 390 844" "risktest 1280 860" "earntest 390 844" | xargs -P "${JOBS:-4}" -I{} sh -c "$one" sh {} && echo "EVERY TEST PASSED" || { echo "SOMETHING FAILED, see $LOG"; exit 1; }
