#!/bin/bash
ROOT="${RAVEN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$ROOT"; run(){ for w in $1; do TAIL=30 src/b.sh src/cast.py -- $w > qa/cast_$w.log 2>&1; done; }
(run "a g w1 P" & run "e c w2 x" & run "y d" & wait); grep -l "Traceback" qa/cast_*.log; TAIL=30 src/b.sh src/s06.py > qa/s06.log 2>&1; echo CASTDONE
