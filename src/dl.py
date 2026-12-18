import json,sys,os,time,urllib.request
R=(os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + '/audio/'); J={}
for q in('q1_r.json','q2_r.json'):
    for k,L in json.load(open(R+q,encoding='utf-8')).items():
        for r in L: J[r['id']]=r
SEL=dict(cart='437078 437085 841364',mud='543775 560289 488069',horse='365138 752136 475483 397236',meadow='855955 855953',laugh='346039 503620 619051 480748 72848',fire='717579 382616',cloth='330639 330638 701647',wind='785818 215853 620100 438857 554651 620759',bell='824588 479985 329324 454855 569356',wing='655322 445259 561009 330967 153277',glass='487138 675853 349905 758207 336425 583065 341070 221528 675854 523063',thud='447922 276600',raven='476693 651186 519591 275466 346318 716962 474266 156227',sob='790620 790618 849642 196156 686336 172738',sniff='467203 346681',murmur='634880',water='827295 614299 318064 851989 528067',flies='528060 324590',splat='406582 55234 739188 199452 195954',drip='68328 166325 533146 22438',drone='266413 638914 473725 184313 453405',bow='465558 333064 215571 571173',steps='377317 331167 854489',leather='536187 388307')
M=[]
for c,ids in SEL.items():
    d=f'{R}assets/{c}'; os.makedirs(d,exist_ok=True)
    for i in ids.split():
        r=J.get(i); 
        if not r: print('missing',i); continue
        u=r['ogg'].replace('-lq','-hq'); p=f'{d}/fs-{i}.ogg'
        if not os.path.exists(p):
            try:
                b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read(); open(p,'wb').write(b); time.sleep(.5)
            except Exception as e: print('fail',i,e); continue
        M.append(dict(cat=c,id=i,title=r['title'],user=r['user'],dur=r['dur'],url=f"https://freesound.org/people/{r['user']}/sounds/{i}/",licence='CC0 1.0',file=p,bytes=os.path.getsize(p)))
json.dump(M,open(R+'assets/manifest.json','w',encoding='utf-8'),indent=1,ensure_ascii=False); print(len(M),sum(m['bytes'] for m in M)//1024,'KB')
