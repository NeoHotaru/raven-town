from rt.core import *
from rt import nature as nt, fish, raven, sim
sc=reset(); F=SHOTS[7][0]; setup_render(sc,F,samples=144,bounces=6)
rng=np.random.default_rng(77); make_fog(start=3.6,a=.012,b=.10,H=1.0,z0=0,col=.17,glow=.16,sun=(.1,1,.2),gpow=3,namp=.45,nscale=.22,wind=(.25,.03,0),reach=22,far=60,vgrad=.5)
CAM=(0,-3.2,1.72)
def skyl(N,d):
    z=N.sep(d)[2]; n=N.noise(N.vm('MULTIPLY',d,(1,1,2.5)),2.3,7,.58,.6); return N.mul(N.mr(z,-.1,.9,.40,.16),N.mr(n,.32,.68,.30,1.75))
world(skyl,skyl,1.6); sun((-.75,.35,.55),1.1,.3)
def bankh(x,y): return -.5+smooth(7.1,8.6,y+.35*fbm(P3(x*.5,0*y),3,4))*(.62+.22*fbm(P3(x*.8,y*.8),3,6))+smooth(9.,16.,y)*.7
def mud(N): p=N.pos(); n=N.noise(p,5,6,.6); wz=N.sep(p)[2]; return N.prin(N.mixf(N.mr(wz,0,.16,0,1),.012,N.add(.02,N.mul(n,.05))),N.mixf(N.mr(wz,0,.12,0,1),.15,.75),.5,normal=N.bump(n,.6,.04))
nt.terrain('Bank',bankh,-13,13,5.6,18,.07,material('Mud',mud))
bed=mesh('Bed',[(-20,-6,-.55),(20,-6,-.55),(20,9,-.55),(-20,9,-.55)],[(0,1,2,3)],material('Bed',lambda N:N.prin(.010,.9,.1)))
# ---- fish: belly up
FM=fish.mat(); Fm=material('Fin',lambda N:N.mixsh(.35,N.prin(N.add(.06,N.mul(N.noise(N.mapping(N.obj(),scale=(30,220,220)),3,3),.22)),.35,.5),N.new('ShaderNodeBsdfTranslucent').outputs[0])); Em=material('FishEye',lambda N:N.prin(.42,.12,.7,coat=1))
VR=[fish.build(FM,Fm,Em,s,g) for s,g in((1,.2),(2,.6),(3,.4))]
for v in VR:
    for o in v:
        for c in list(o.users_collection): c.objects.unlink(o)
L=[(-.34,-.62,1.20,.40,.18),(.52,-.12,1.02,-2.5,-.30),(-.95,.45,1.12,2.75,.35),(.06,.95,.92,.95,-.42),(1.38,.98,1.15,-.35,.22),(-1.75,1.75,1.0,-2.2,-.15),(.72,2.15,1.05,2.2,.30),(-.55,2.9,.95,.15,-.30),(2.35,2.75,1.1,-2.8,.12),(-2.9,3.6,1.1,.7,.2),(1.25,4.2,1.05,-.9,-.2),(-1.5,4.9,1.0,2.4,.1)]
FP=[]
for i,(x,y,s,yw,rl) in enumerate(L):
    e=empty(f'Fish{i}'); v=VR[i%3]; e.scale=(s,)*3; e.rotation_mode='XYZ'
    for o in v: d=link(D.objects.new(o.name,o.data)); d.location=o.location; d.scale=o.scale; d.parent=e
    for f in range(0,F+2):
        t=f/24; e.location=(x+.030*t,y+.008*t,-.004+.0055*math.sin(t*2.3+i*1.7)); e.rotation_euler=(math.pi+rl+.055*math.sin(t*1.9+i*2.1),.05*math.sin(i*3.1)+.030*math.sin(t*2.3+i),yw+.035*t*math.sin(i*5)); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
    sim.linear(e); FP.append((x+.03,y))
# ---- water
def water(N):
    p=N.pos(); t=N.time(); w1=N.noise(N.vm('ADD',N.mapping(p,scale=(1.,1.5,1)),N.vm('SCALE',(-.10,.03,0),scale=t)),2.1,3,.5,.4,w=N.mul(t,.35)); w2=N.noise(N.vm('ADD',p,N.vm('SCALE',(-.16,-.05,0),scale=t)),9.,3,.5,.2,w=N.mul(t,.7)); h=N.add(N.mul(w1,1.),N.mul(w2,.13))
    s=N.sep(p)
    for i,(x,y) in enumerate(FP[:9]):
        dx=N.sub(s[0],x); dy=N.sub(s[1],y); r=N.math('SQRT',N.add(N.mul(dx,dx),N.mul(dy,dy))); h=N.add(h,N.mul(N.mul(N.math('EXPONENT',N.mul(r,-4.2)),N.math('SINE',N.add(N.mul(r,52.),N.add(N.mul(t,-4.6),i*1.3)))),.060))
    nb=N.bump(h,1.,.045); fr=N.new('ShaderNodeFresnel'); N.put(fr.inputs['IOR'],1.33); N.put(fr.inputs['Normal'],nb); g=N.new('ShaderNodeBsdfGlossy'); N.put(g.inputs['Roughness'],.035); N.put(g.inputs['Normal'],nb); tr=N.new('ShaderNodeBsdfTransparent'); N.put(tr.inputs[0],.30); sc_=N.mr(N.noise(N.vm('ADD',N.mapping(p,scale=(.8,2.6,1)),N.vm('SCALE',N.noise(p,1.4,3,color=True),scale=.9)),1.6,6,.68),.60,.74,0,.30); sil=N.prin(N.add(.03,N.mul(sc_,.30)),.7,.2)
    body=N.mixsh(.45,tr.outputs[0],N.prin(.011,.6,.0)); return N.mixsh(N.mul(sc_,.8),N.mixsh(N.math('ADD',N.mul(fr.outputs[0],1.15),.02,clamp=True),body,g.outputs[0]),sil)
mesh('Water',[(-20,-6,0),(20,-6,0),(20,9.5,0),(-20,9.5,0)],[(0,1,2,3)],material('Water',water))
# ---- scum, leaves, twigs, a black feather
from rt import yard
zf=lambda x,y:np.zeros_like(np.asarray(x,float))-.010
yard.leaves(rng,zf,(-3.4,3.4,-1.6,6),260,mask=lambda x,y:smooth(.0,.30,fbm(P3(x*.9,y*1.6),3,5)+.06),size=(.016,.034))
Tw=[]; 
for k in range(16): x,y=rng.uniform(-2.4,2.6),rng.uniform(-1.0,5); a=rng.uniform(0,6.28); l=rng.uniform(.10,.34); d=np.array([math.cos(a),math.sin(a),0]); Tw.append((np.array([[x,y,.0],[x,y,.004]+d*l*.5+np.array([0,0,0]),np.array([x,y,-.004])+d*l+rng.normal(0,.02,3)*[1,1,0]]),np.array([.0045,.004,.002]),0))
nt.tube_mesh('Twigs',Tw,nt.bark_mat('Twig',.01,.06,4))
RM=raven.mats(); fo=raven.feather('LooseQuill',RM['feather'],rng,w=.17,tip=.25,nu=26,nv=9,splits=2,camber=.2); fo.scale=(.24,)*3; fo.location=(.02,-.78,.006); fo.rotation_euler=(.1,0,2.2)
# ---- far bank: reeds and bare trees, mirrored by the water
G=nt.grass_mat('Reed',.02,.15,.5,.3); n=2600; x=rng.uniform(-11,11,n); y=7.35+rng.gamma(2.,.35,n)-.35*fbm(P3(x*.5,0*x),3,4); scatter('Reeds',nt.tufts('reed',G,6,9,n=13,h=.95,spread=.06,bend=.55,w=.0075,wilt=.4),np.c_[x,y,np.maximum(bankh(x,y),-.12)-.03],np.c_[rng.normal(0,.10,(n,2)),rng.uniform(0,6.28,n)],rng.uniform(.55,1.25,n),rng.integers(0,6,n),sway=(.06,.5,.5))
Bk=nt.bark_mat('Bark',.006,.04)
for sd,loc,h,r in((71,(-3.2,10.2),8.5,.30),(72,(2.6,9.8),9.,.34),(75,(6.6,11.5),9.5,.34),(79,(-7.6,11.5),9,.34),(91,(.2,13),10,.36)): T=nt.Tree(sd,h,r,levels=6,up=.12,wig=.36,spread=.95,kids=(2,5),minr=.003); o=nt.tube_mesh('DeadTree',T.limbs,Bk); o.location=(*loc,.1)
c=camera(CAM,(0,1.1,0),32,fstop=4,focus=3.9)
key_cam(c,lambda f:((CAM[0]+.16*(f/F),CAM[1]+.10*(f/F),CAM[2]-.01*(f/F)),(.04+.15*(f/F),1.30+.10*(f/F),0),.008*math.sin(f*.05)),F); save(7)
