from rt.core import *
from rt import nature as nt, arch, church
from rt.arch import Batch
sc=reset(); F=SHOTS[3][0]; setup_render(sc,F,samples=112)
rng=np.random.default_rng(33); SUN=Vector((.35,1,.55)).normalized()
make_fog(start=20,a=.0030,b=.034,H=2.0,z0=0,col=.22,glow=.34,sun=SUN,gpow=3,namp=.42,nscale=.06,wind=(.5,.05,0),reach=70,vgrad=.2,far=75)
def sky(N,d):
    z=N.sep(d)[2]; p=N.vm('DIVIDE',d,N.comb(*(N.math('MAXIMUM',N.add(z,.22),.08),)*3)); n=N.noise(N.vm('ADD',p,N.vm('SCALE',(.035,.004,0),scale=N.time())),.95,8,.56,.5); n2=N.noise(N.vm('ADD',p,N.vm('SCALE',(.05,.0,0),scale=N.time())),2.6,6,.6,.8); g=N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(SUN)),0),5); m=N.add(N.mul(n,.72),N.mul(n2,.28)); return N.mul(N.add(.085,N.mul(g,.40)),N.mr(m,.37,.62,.16,1.9))
world(sky,lambda N,d:N.add(N.mr(N.sep(d)[2],-.15,1,.16,.62),N.mul(N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(SUN)),0),3),.55)),1.)
sun((-.80,-.25,.50),2.0,.2); sun(SUN,.9,.3)
K=church.build(rng)
CAM=(-14.5,-29.0,1.5)
def pathx(y): return .0+.9*np.sin((y+1)*.16)*smooth(0,-6,y)-.02*(y*y)*.18*(y<0)
def pm(x,y): return np.exp(-((x-pathx(y)+.25*fbm(P3(x*1.2,y*1.2),2,3))/.85)**4)*smooth(.6,-.4,y)
def hf(x,y): p=P3(x,y); return .30*fbm(p*.14,3,1)*smooth(0,-5,y)+.05*fbm(p*1.1,3,2)-.05*pm(x,y)+smooth(-2,-30,y)*-.35
foot=lambda x,y:((np.abs(x)<2.75)&(y>-.85)&(y<4.6))|((np.abs(x)<4.6)&(y>4.0)&(y<19.8))
def earth(N): p=N.pos(); a=N.attr('path'); n=N.noise(p,2.5,6,.6); n2=N.noise(p,20,5,.65); w=N.mul(N.mr(n,.46,.6,0,1),a); c=N.mixf(w,N.mixf(a,.020,N.add(.055,N.mul(n2,.08))),.02); return N.prin(c,N.mixf(w,.8,.16),.5,normal=N.bump(N.add(N.mul(n,.5),N.mul(n2,.4)),.8,.03))
Er=material('Earth',earth); g=nt.terrain('Yard',hf,-30,24,-31,24,.10,Er); v=co(g); attr(g,'path',pm(v[:,0],v[:,1])); g=nt.terrain('Far',lambda x,y:hf(x,y)-.08,-120,120,23.5,160,2.,Er)
HS=arch.stone('HeadStone',.05,.26,2.2,moss=.5,inst=True,pos=False,bump=.35)
# graves either side of the path
P=[];R=[];S=[]; 
for k in range(420):
    x=rng.uniform(-19,15); y=rng.uniform(-22.5,7); 
    if abs(x-pathx(y))<1.7 or foot(np.array(x),np.array(y)) or abs(x)<3.3 and y>-2.5 or np.hypot(x-CAM[0],y-CAM[1])<5.6: continue
    if any(np.hypot(x-q[0],(y-q[1])*.8)<1.35 for q in P): continue
    # keep the sight line to the porch open
    P.append((x,y,float(hf(np.array(x),np.array(y)))-.04)); R.append((rng.normal(0,.09),rng.normal(0,.085),rng.normal(.0,.16))); S.append(rng.uniform(.85,1.2))
V=church.headstones(HS); print('graves',len(P)); scatter('Graves',V,P,R,S,rng.integers(0,len(V),len(P)))
G=nt.grass_mat('Grass',.022,.20,.5,.35)
def msk(x,y): return (1-.95*pm(x,y))*(1-foot(x,y))
Q=nt.field(rng,CAM,(1.,4),56,60,95,8,1.3,rmin=1.6,mask=msk); n=len(Q); pat=fbm(P3(Q[:,0]*.4,Q[:,1]*.4),3,20); kind=np.where(rng.uniform(size=n)<.55-pat*.7,1,0); idx=np.where(kind==0,rng.integers(0,6,n),rng.integers(6,12,n)); far=np.clip(Q[:,2]/9,1,3.)
scatter('Grass',nt.tufts('tall',G,6,1,n=26,h=.42,spread=.08,bend=1.0,w=.006)+nt.tufts('short',G,6,2,n=30,h=.2,spread=.08,bend=1.1,w=.006),np.c_[Q[:,:2],hf(Q[:,0],Q[:,1])],np.c_[rng.normal(0,.1,(n,2)),rng.uniform(0,6.28,n)],np.c_[far,far,np.minimum(far,1.2)]*rng.uniform(.7,1.2,n)[:,None],idx,sway=(.13,.5,.4)); print('grass',n)
# dead trees
Bk=nt.bark_mat('Bark',.008,.06)
for seed,loc,h,r,s in((71,(-10.5,-3.5),9.5,.36,0),(72,(10.2,-4.0),10.5,.42,0),(75,(-15,10),11,.4,0),(79,(15,12),12,.42,0)):
    T=nt.Tree(seed,h,r,levels=6,up=.13,wig=.34,spread=.95,kids=(2,5),minr=.003); o=nt.tube_mesh('DeadTree',T.limbs,Bk); o.location=(*loc,float(hf(np.array(float(loc[0])),np.array(float(loc[1]))))-.2)
# churchyard wall behind, at both sides
M=arch.Masonry(rng,.42,.2); [M.wall((x0,9.5,-.1),(1,0,0),12,1.25) for x0 in(-17.5,5.)]; M.emit('YardWall',bpy.data.materials['ChurchStone'])
arch.mistcard('MistA',(2.5,-1.2,17.0),26,8,.40,.62,1.1,(.030,0),1.,CAM); arch.mistcard('MistB',(-2,14,14.5),56,13,.33,.75,1.3,(.022,0),4.,CAM); arch.mistcard('MistC',(0,-8,.9),44,3.2,.34,.45,1.2,(.05,0),8.,CAM)
c=camera(CAM,(-.3,2,9.6),21.5,fstop=8,focus=32)
def cam(f): e=(f-1)/(F-1); return (CAM[0]+.5*e,CAM[1]+1.3*e,CAM[2]+.05*e),(1.1,2,7.75+.25*e),0
key_cam(c,cam,F); save(3)
