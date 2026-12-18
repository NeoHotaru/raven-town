from rt.core import *
from rt import nature as nt, arch, tomb, yard, raven
sc=reset(); F=SHOTS[6][0]; setup_render(sc,F,samples=128)
rng=np.random.default_rng(66); SUN=Vector((-.55,.75,.42)).normalized()
make_fog(start=9.5,a=.007,b=.055,H=2.6,z0=0,col=.30,glow=.42,sun=SUN,gpow=3,namp=.45,nscale=.10,wind=(.45,.05,0),reach=38,far=80,vgrad=.2)
def sky(N,d):
    z=N.sep(d)[2]; p=N.vm('DIVIDE',d,N.comb(*(N.math('MAXIMUM',N.add(z,.25),.08),)*3)); n=N.noise(N.vm('ADD',p,N.vm('SCALE',(.03,.004,0),scale=N.time())),1.0,8,.57,.5); g=N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(SUN)),0),4); return N.mul(N.add(.26,N.mul(g,.42)),N.mr(n,.34,.66,.40,1.6))
world(sky,lambda N,d:N.add(N.mr(N.sep(d)[2],-.15,1,.10,.60),N.mul(N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(SUN)),0),3),.9)),1.); sun(SUN,1.9,.25)
TX=-.35
mound=lambda x,y:np.exp(-(np.abs(x-TX)/.52)**4-(np.abs(y+1.25)/1.0)**4)
def hf(x,y): p=P3(x,y); return .14*fbm(p*.25,3,1)+.035*fbm(p*1.6,3,2)+mound(x,y)*(.22+.05*fbm(p*5,4,4))
bare=lambda x,y:smooth(.15,.6,mound(x*1.0,y)+.25*fbm(P3(x*3,y*3),2,8))
yard.ground(hf,bare,(-9,10,-11.5,14),.06); yard.clods(rng,hf,lambda x,y:bare(x,y)*.9,(TX-.9,TX+.9,-2.5,-.2),2600,yard.earth_mat(),.010,.05)
h0=lambda x,y:float(hf(np.array(float(x)),np.array(float(y))))
T=tomb.build(tomb.stonemat(),vox=.0055); T.location=(TX,0,h0(TX,0)-.03); T.rotation_euler=(math.radians(-1),math.radians(1.1),0)
CAM=(1.0,-12.4,1.72); C=np.array(CAM[:2])
pp=[(-1.20,-1.75),(-1.95,-3.4),(2.15,-3.1),(2.95,-1.8),(2.45,-4.1),(3.08,-4.6),(3.7,-5.1),(1.42,-2.3),(-3.15,1.5),(-2.45,1.8),(2.05,.9),(.10,1.5),(.75,-.40)]
yard.graves(rng,hf,420,(-11,12),(-8,20),lambda x,y:all(np.hypot(x-a,y-b)>1.0 for a,b in pp+[(TX,0),(TX,-1.2)]) and abs(x-TX)>.9 and not(abs(x-.6)<3.0 and y<-.6) and np.hypot(x-4.3,y-.8)>1.2,mind=1.55,vox=.018)
# ---- the withered tree
Bk=nt.bark_mat('OldBark',.008,.075,.8); best=nt.Tree(310,7.6,.46,levels=7,up=.035,wig=.50,spread=1.05,kids=(2,4),minr=.0035,lean=(-.30,-.05),ratio=.74,first=.30); TL=np.array([4.35,.8,0]); TL[2]=h0(4.35,.8)-.15
best.limbs=[q for q in best.limbs if q[2]<2 or (q[0][:,2].min()>2.45 and not(q[0][:,1].min()<-2.6))]
# a bough that lost its continuation ends as a weathered snag, not a saw cut
for q in best.limbs:
    if q[2]<4 and q[1][-1]>.045 and not any(np.linalg.norm(k[0][0]-q[0][-1])<.03 for k in best.limbs if k is not q): n_=len(q[1]); u_=np.linspace(0,1,n_); print('snag',q[2],q[0][-1].round(2),q[1][-1].round(3)); q[1][:]=q[1]*(1-smooth(.15,1.,u_)*.93); q[0][:]+= (np.array([-.10,0,.16])*u_[:,None]**2)
# flared roots
R0=np.random.default_rng(4)
for k in range(7): a=k/7*6.28+R0.normal(0,.2); d=np.array([np.cos(a),np.sin(a),0]); best.limbs.append((np.array([d*.05+[0,0,.85],d*.30+[0,0,.40],d*.62+[0,0,.13],d*1.15+[0,0,-.08]]),np.array([.16,.19,.12,.05]),1))
tr=nt.tube_mesh('OldTree',best.limbs,Bk,sides=14,seg=4); tr.location=TL; RDV=np.zeros(len(tr.data.vertices),dtype=np.float32); v=co(tr); rad=np.linalg.norm(v[:,:2],axis=1); tn=vnor(tr); v+=tn*(.030*fbm(v*np.array([6,6,1.4]),4,3)+.012*fbm(v*np.array([22,22,5]),3,5))[:,None]*np.clip((lambda a:(a.data.foreach_get('value',RDV),RDV)[1])(tr.data.attributes['rad'])/.16,0,1)[:,None]; setco(tr,v)
yard.deadtrees(hf,[(71,(-7.5,9.5),10.,.36),(75,(-2.5,17),11,.4),(79,(8.8,13),12,.42)])
# ---- ravens on the boughs
RM=raven.mats(); VAR=raven.variants(RM); raven.hidevars(VAR); cand=[]
for pts,rd,lv in best.limbs:
    q=catmull(np.c_[pts,rd],24); d=np.gradient(q[:,:3],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]
    for i in range(3,21):
        if .016<q[i,3]<.07 and abs(d[i,2])<.45: cand.append((*(q[i,:3]+TL),q[i,3],*d[i]))
cand=np.array(cand); dist=cand[:,1]-CAM[1]; fx=(cand[:,0]-CAM[0])/dist*30/22; fz=(cand[:,2]-CAM[2])/dist*30/22-.075; ok=(np.abs(fx)<.46)&(fz<.335)&(fz>.0); cand=cand[ok]; fx=fx[ok];fz=fz[ok]; print('perches',len(cand)); sel=[]
for tx,tz in ((.10,.27),(.20,.16),(.28,.28),(.02,.18),(.33,.10),(.40,.24)):
    s=np.hypot(fx-tx,fz-tz)+.2*np.array([min([1]+[max(0,.085-np.hypot(fx[i]-fx[j],fz[i]-fz[j]))*30 for j in sel]) if sel else 0 for i in range(len(cand))]); j=int(np.argmin(s)); sel.append(j); print('raven at',cand[j][:3].round(2),'screen',fx[j].round(2),fz[j].round(2))
CAW=[(.25,1.05,1.95,3.20),(.55,1.45,2.35,3.45),(.10,.80,1.70,2.85),(.95,1.80,2.75),(.40,1.25,2.2,3.05),(.70,1.6,2.6,3.4)]; import json; json.dump(CAW,open(ROOT+'/audio/caws.json','w'))
for k,j in enumerate(sel):
    x,y,z,r=cand[j][:4]; yw=[math.pi+.35,math.pi-.2,-.25,math.pi+.5,math.pi-.45,.3][k]; pt=.50; b=raven.build(RM,VAR,(0.,0.),beak=.1,tail=.12,seed=20+k,name=f'Rv{k}',hi=False); rt=b['root']; rt.scale=(1.12,)*3; R=np.array(Euler((0,-pt,yw)).to_matrix()); foot=np.array([-.018,0,-.108])+np.array(Euler((0,pt,0)).to_matrix())@np.array([.012,0,-.066]); rt.location=tuple(np.array([x,y,z+r+.004])-R@foot*1.12); rt.rotation_euler=(0,-pt,yw)
    for f_ in b['foot']: f_.rotation_euler=(0,pt,0)
    for f in range(0,F+2):
        t=(f-1)/24; o=max([0]+[smooth(0,.07,t-c)*(1-smooth(.26,.40,t-c)) for c in CAW[k]]); b['jaw'].rotation_euler=(0,.04+.62*o,0); b['head'].rotation_euler=(.10*math.sin(t*2+k),pt*.75+.18*math.sin(t*1.3+k)*.3-.35*o+.12,.35*math.sin(t*.9+k*2)*(1-o)); rt.rotation_euler=(0,-pt+.16*o,yw)
        for q in(b['jaw'],b['head'],rt): q.keyframe_insert('rotation_euler',frame=f)
# ---- the townspeople: built, dressed and animated one by one by cast.py
CAST={}
for w in ('a','b','c','d','e','g','w1','w2','x','y','P'):
    with D.libraries.load(f'{ROOT}/assets/cast/{w}.blend',link=False) as (S_,T_): T_.collections=['cast_'+w]
    C_=T_.collections[0]; sc.collection.children.link(C_); r=next(o for o in C_.objects if 'yaw' in o); p=list(r['pos']); yw=r['yaw']; p,yw=((2.45,-4.1),.90) if w=='e' else (p,yw); r.rotation_euler=(0,0,yw); r.location=(p[0],p[1],h0(p[0],p[1])-.014); CAST[w]=r
    if w=='e':
        d=np.array([math.sin(yw),-math.cos(yw)])
        for f in range(0,F+2): q=np.array(p[:2])+d*.80*(f/24.); r.location=(q[0],q[1],np.mean([h0(*(q+d*k)) for k in(-.25,0,.25)])-.010); r.keyframe_insert('location',frame=f)
for o in D.objects:
    if o.name.startswith('Cast_') and o.type=='EMPTY': print(o.name,tuple(round(x,2) for x in o.location))
# ---- grass
ft=np.array(pp); 
def msk(x,y): m=(1-.97*bare(x,y))*(1-((np.abs(x-TX)<.52)&(np.abs(y)<.14))); return m
def hg(x,y): k=np.ones_like(x); 
for _ in (0,): pass
def hg(x,y):
    k=np.ones_like(x)
    for a_,b_ in pp: k*=1-.62*np.exp(-(((x-a_)/.55)**2+((y-b_)/.55)**2))
    return k*(1-.35*np.exp(-((x-1)/3.2)**4-((y+2)/3.2)**4))
yard.grass(rng,CAM,(1,0),46,hf,msk,rmax=42,d=150,r0=7,tall=.30,short=.15,rmin=2.5,hgt=hg); yard.leaves(rng,hf,(-5,7,-8,3),900,size=(.02,.05))
c=camera(CAM,(1.0,0,2.55),30,fstop=5.6,focus=11.5)
key_cam(c,lambda f:((CAM[0]-.10*(f/F),CAM[1]+.45*(f/F),CAM[2]),(1.0-.06*(f/F),0,2.55),0),F); save(6)
