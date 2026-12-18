#!/bin/bash
ROOT="${RAVEN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
# batch.sh "1 2 3" : rebuild + preview frames
cd "$ROOT"; declare -A FR=([1]=1,90 [2]=72 [3]=80 [4]=14,72 [5]=1,138 [6]=12,66 [7]=28 [8]=1,80 [9]=40 [10]=1,60,156)
for s in $1; do (src/b.sh src/s$(printf %02d $s).py && src/pv.sh $s ${FR[$s]} ${2:-64} ${3:-60}) > qa/b$s.log 2>&1; echo done $s; tail -n 3 qa/b$s.log; done
