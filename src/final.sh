#!/bin/bash
ROOT="${RAVEN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
# final.sh "1 2 3": full-quality resumable render of whole shots. create qa/STOP to end after the current shot
cd "$ROOT"; declare -A N=([1]=187 [2]=199 [3]=235 [4]=96 [5]=200 [6]=92 [7]=70 [8]=92 [9]=97 [10]=181 [11]=96)
for s in $1; do [ -f qa/STOP ] && break; echo "start $s $(date +%H:%M:%S)" >> qa/final.log
  TAIL=400 src/b.sh src/render.py -- $s 1-${N[$s]} 0 $ROOT/renders > qa/final_$s.log 2>&1
  echo "end $s $(date +%H:%M:%S) frames $(ls renders/S$(printf %02d $s) | wc -l)/${N[$s]}" >> qa/final.log; done; echo "ALL DONE $(date +%H:%M:%S)" >> qa/final.log
