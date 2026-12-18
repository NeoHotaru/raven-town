#!/bin/bash
ROOT="${RAVEN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
# pv.sh shot frames samples pct 'json params'
cd "$ROOT"; S=$(printf %02d $1)
src/b.sh src/render.py -- $1 $2 ${3:-48} $ROOT/preview/exr ${4:-60}
python - "$S" "$2" "$5" "${4:-60}" <<'P'
import os,sys,json
s,fr,p,pct=sys.argv[1:5]; R=os.environ.get('RAVEN_ROOT', os.getcwd()).replace('\\','/')+'/'; L=json.load(open(R+'src/look.json')); q=L.get(s,{}); q.update(json.loads(p) if p else {}); q['up']=100/float(pct)
json.dump([dict(exr=f'{R}preview/exr/S{s}_{int(f):04d}.exr',out=f'{R}preview/S{s}_{int(f):04d}.png',frame=int(f),p=q) for f in fr.split(',')],open(R+f'preview/job{s}.json','w'))
P
src/b.sh src/rt/comp.py -- $ROOT/preview/job$S.json
