"""the red figure of shot 8: a young woman walking in a hooded robe -> assets/cast/R.blend"""
import time; from rt.core import *
from rt import folk,garment as g,xpbd
from rt.folk import Folk,pose_hand
F=SHOTS[8][0]; T0=time.time(); reset()
make_fog(start=24,a=.0016,b=.020,H=1.6,z0=0,col=.30,glow=.16,sun=(0,1,.05),gpow=4,namp=.45,nscale=.045,wind=(.9,.05,0),reach=90,far=150,vgrad=-.6)
def redwool(N): n=N.noise(N.obj(),3,5,.6); f=N.noise(N.obj(),60,4,.7); return N.prin(N.mix(N.mr(n,.3,.7,0,1),(.30,.0012,.003),(.52,.003,.007)),.75,.25,normal=N.bump(f,.2,.003),sheen=.3,sheenr=.4)
RW=material('RedWool',redwool,red=True,fogk=.25); LB=folk.leather(); V,FQ=.86,.90
s=Folk('Cast_R',seed=5,lod=1,targets={},wr=.05,bald=False,gender=0.,age=.5,muscle=.42,weight=.40,height=.50,prop=.6); K=s.K; rh=s.h0('upperarm01.L')[2]/1.375
def pose(t):
    folk.walk(s,t,V,FQ,stoop=8.,head=(3.*math.sin(t*.9),12.,0.)); b=np.array([K.h('spine02')[0]*.5,0,0])
    for S,sg in(('L',1),('R',-1)): pose_hand(K,S,np.array([sg*.055,-.205-.012*sg,(1.13+.03*sg)*rh])+b,(-sg*.62,-.10,.42),(0,1,.1),(sg*.8,.1,-1),(50,60,34),(24,26))
seq=[]
for f in range(0,F+2): pose(f/24.); seq.append(K.P.copy())
K.P=seq[0].copy(); s.seq=seq; s.X0=K.xf('head'); s.flesh(hands=.2,gaze=(0,0,-.1)); s.brows(__import__('rt.hair',fromlist=['x']).hairmat('HairR',(.018,.015,.013),.34,.45,.06,.5),n=160,thick=.00012,L=(.006,.011)); wd=xpbd.gust((2.6,.7,.1),.75,.7,5.)
s.coif(g.wool('CoifBlack',(.010,.009,.008),.0016)); s.tunic(RW); s.skirt(RW,r1=.42,hem=.035,nfold=26,wind=wd); print('skirt',round(time.time()-T0)); s.cloak(RW,L=1.26,gap=.30,wind=wd,low=.034,bend=.03); print('cloak',round(time.time()-T0)); s.veil(RW,W=1.0,Dp=.84,y0=.105,wind=xpbd.gust((1.7,.5,.1),.75,.7,5.),seed=2,name='Hood'); print('hood',round(time.time()-T0))
s.animate(); r=s.root((0,0,0),0.); C=D.collections.new('cast_R'); bpy.context.scene.collection.children.link(C)
for o in [r]+list(r.children_recursive):
    for c in list(o.users_collection): c.objects.unlink(o)
    C.objects.link(o)
r['yaw']=0.; r['pos']=(0.,0.); r['v']=V; bpy.context.scene.frame_end=F; bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/assets/cast/R.blend',compress=True); print('saved R',round(time.time()-T0))
