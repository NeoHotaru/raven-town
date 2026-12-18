import sys,json,glob,os
from earshot import api
R=(os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + '/audio/assets/')
def g(d,k,default=None):
    for p in k.split('.'):
        if not isinstance(d,dict): return default
        d=d.get(p,default)
    return d
out=open(R+'../listen.txt','a',encoding='utf-8')
done=set(l.split('|')[0].strip() for l in open(R+'../listen.txt',encoding='utf-8')) if os.path.exists(R+'../listen.txt') else set()
for f in sorted(glob.glob(R+'*/*.ogg')):
    n=f.replace('\\','/').split('assets/')[1]
    if n in done: continue
    try:
        r=api.realness(f); d=api.describe(f); m=api.measure(f)
        s=f"{n} | {r.get('summary','')[:160]} | {d.get('summary','')[:420]} | {m.get('summary','')[:260]}"
    except Exception as e: s=f'{n} | ERR {e}'
    out.write(s.replace('\n',' ')+'\n'); out.flush()
