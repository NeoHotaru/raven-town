#!/bin/bash
ROOT="${RAVEN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
# anim.sh shot a b step cols : low-res motion contact sheet
cd "$ROOT"; F=$(python -c "print(','.join(map(str,range($2,$3+1,$4))))"); src/b.sh src/render.py -- $1 $F ${6:-12} $ROOT/preview/low 28 > /dev/null 2>&1
python - $1 $F <<'P'
import sys,json
n=int(sys.argv[1]); L=json.load(open('src/look.json')).get(f'{n:02d}',{}); q=dict(L); q['up']=1; q['grain']=0; q['soft']=0; q['weave']=0
P
src/b.sh src/lowsheet.py -- $1 $F ${5:-6}
