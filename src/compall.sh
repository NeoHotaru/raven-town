#!/bin/bash
ROOT="${RAVEN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
# compall.sh "1 2 3": Double-X look over the final EXR sequences -> frames/SNN/####.png
cd "$ROOT"; declare -A N=([1]=187 [2]=199 [3]=235 [4]=96 [5]=200 [6]=92 [7]=70 [8]=92 [9]=97 [10]=181 [11]=96)
for s in $1; do S=$(printf %02d $s); rm -rf frames/S$S; mkdir -p frames/S$S; python - $S ${N[$s]} <<'P'
import os,sys,json
s,n=sys.argv[1:3]; R=os.environ.get('RAVEN_ROOT', os.getcwd()).replace('\\','/')+'/'; json.dump([dict(seq=f'{R}renders/S{s}',first=1,last=int(n),outdir=f'{R}frames/S{s}',p=json.load(open(R+'src/look.json')).get(s,{}))],open(f'{R}frames/job{s}.json','w'))
P
TAIL=5 src/b.sh src/rt/comp.py -- $ROOT/frames/job$S.json > qa/comp$S.log 2>&1; echo "S$S $(ls frames/S$S | wc -l)/${N[$s]}"; done
