from rt.core import *
from rt import nature as nt, yard
sc=reset(); F=SHOTS[8][0]; setup_render(sc,F,samples=128)
rng=np.random.default_rng(88); SUN=Vector((-.6,-.55,.5)).normalized(); D0=50.
make_fog(start=24,a=.0016,b=.020,H=1.6,z0=0,col=.30,glow=.16,sun=(0,1,.05),gpow=4,namp=.45,nscale=.045,wind=(.9,.05,0),reach=90,far=150,vgrad=-.6)
def sky(N,d):
    z=N.sep(d)[2]; p=N.vm('DIVIDE',d,N.comb(*(N.math('MAXIMUM',N.add(z,.085),.05),)*3)); pt=N.vm('ADD',p,N.vm('SCALE',(.10,-.03,0),scale=N.time())); n=N.noise(pt,.42,9,.57,.7); n2=N.noise(pt,1.5,7,.6,.9); m=N.add(N.mul(n,.68),N.mul(n2,.32)); band=N.math('EXPONENT',N.mul(N.math('MAXIMUM',z,0.),-13.)); return N.add(N.mul(N.mr(m,.38,.62,.020,.30),N.mr(z,.0,.35,1.,.45)),N.mul(band,N.mul(.40,N.mr(m,.36,.64,.35,1.4))))
world(sky,lambda N,d:N.mr(N.sep(d)[2],-.1,1.,.22,.50),1.); sun(SUN,1.25,.35)
roadx=lambda y:2.9*np.sin((y-D0)*.062)*np.exp(-((y-D0)/60.)**2)*1.+ .9*np.sin((y-D0)*.15)*smooth(D0,8,y)-.0*y
def hf(x,y):
    p=P3(x,y); r=np.exp(-((x-roadx(y))/1.25)**4); m=.55*fbm(p*.035,3,1)+.10*fbm(p*.35,3,2); crest=1.15*np.exp(-((y-56.)/17.)**2)-1.8*smooth(58,110,y); d=x-roadx(y); ruts=-.09*(np.exp(-((np.abs(d)-.62)/.16)**4))+.03*fbm(p*2.5,4,5); return m*(1-.75*np.exp(-((x-roadx(y))/4.)**2))*smooth(0,14,y)+crest*(1-.12*np.abs(x/40.)**1.5)+r*(ruts-.05)+.02*fbm(p*3.,3,6)
bare=lambda x,y:np.exp(-((x-roadx(y)+.35*fbm(P3(x*.9,y*.9),3,3))/1.25)**4)
g1=yard.earth_mat()
for (x0,x1,y0,y1,res) in((-7,7,-1,20,.05),(-22,22,19.8,80,.14)): g=nt.terrain('Plain',hf,x0,x1,y0,y1,res,g1); v=co(g); attr(g,'path',bare(v[:,0],v[:,1])*.999)
g=nt.terrain('Side',lambda x,y:hf(x,y)-.03,-140,140,-2,170,1.1,g1); v=co(g); attr(g,'path',bare(v[:,0],v[:,1])); 
CAM=(0,-.6,1.55); CAM=(0,-.6,float(hf(np.array(0.),np.array(-.6)))+1.5)
G=nt.grass_mat('DryGrass',.035,.24,.6,.3)
Q=nt.field(rng,CAM,(0,50),30,95,60,9,1.18,rmin=2.2,mask=lambda x,y:(1-bare(x,y))*np.clip(.28+1.1*fbm(P3(x*.22,y*.22),3,9)+.25*fbm(P3(x*1.1,y*1.1),2,4),0.02,1)); n=len(Q); far=np.clip(Q[:,2]/12,1,3.4); idx=np.where(rng.uniform(size=n)<.45,rng.integers(0,6,n),rng.integers(6,12,n)); print('tufts',n)
scatter('Dry',nt.tufts('tall',G,6,31,n=22,h=.40,spread=.07,bend=1.2,w=.0046,wilt=.7)+nt.tufts('low',G,6,32,n=26,h=.16,spread=.08,bend=1.4,w=.005,wilt=.5),np.c_[Q[:,:2],hf(Q[:,0],Q[:,1])],np.c_[rng.normal(.10,.12,n),rng.normal(.16,.12,n),rng.uniform(0,6.28,n)*.0+rng.uniform(0,6.28,n)],np.c_[far,far,np.minimum(far,1.25)]*rng.uniform(.6,1.25,n)[:,None],idx,sway=(.20,.8,.35,(-3.,.4,0)))
yard.clods(rng,hf,lambda x,y:bare(x,y)*.8+.04,(-4,4,1.5,18),5200,g1,.006,.06)
# a few broken posts and two far thorn trees keep the scale
import importlib
from rt import arch; B=arch.Batch()
for y,s,l in((15,-1,.06),(21,-1,-.10),(27.5,-1,.16),(34,-1,-.04),(41,-1,.09)): x=float(roadx(np.array(float(y))))+s*2.6; z=float(hf(np.array(x),np.array(float(y)))); B.beam((x,y,z-.3),(x+l,y,z+1.05),.11,.11,(0,-1,0),rng,wob=.03)
B.build('Posts',arch.wood('PostW',.02,.09)); yard.deadtrees(hf,[(72,(15.5,64),6.,.24),(79,(-19,74),6.5,.25)])
# ---- the red figure (red8.py): walks towards us along the track
with D.libraries.load(ROOT+'/assets/cast/R.blend',link=False) as (S_,T_): T_.collections=['cast_R']
sc.collection.children.link(T_.collections[0]); R_=next(o for o in T_.collections[0].objects if 'yaw' in o); fy=D0+2.6; fx=float(roadx(np.array(fy))); y_=fy
gz=lambda y:np.mean([float(hf(np.array(float(roadx(np.array(y+k)))),np.array(y+k))) for k in(-.3,-.15,0.,.15,.3)])
for f in range(0,F+2):
    q=lambda y:np.array([float(roadx(np.array(y))),y]); d=q(y_-.3)-q(y_+.3); d/=np.linalg.norm(d); R_.location=(*q(y_),gz(y_)+.012); R_.rotation_euler=(0,0,math.atan2(d[0],-d[1])); R_.keyframe_insert('location',frame=f); R_.keyframe_insert('rotation_euler',frame=f); y_+=d[1]*R_['v']/24.
c=camera(CAM,(.0,D0,2.0),52,fstop=8,focus=D0)
def cam(f): e=f/F; return (CAM[0],CAM[1]+.35*e,CAM[2]+.02*e),(.12,D0,5.6),0
key_cam(c,cam,F); print('fig',fx,fy,hf(np.array(fx),np.array(fy))); save(8)
