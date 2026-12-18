from rt.core import *
from rt import nature as nt, arch, tomb, yard
sc=reset(); F=SHOTS[5][0]; setup_render(sc,F,samples=128)
rng=np.random.default_rng(55); SUN=Vector((-.80,-.42,.36)).normalized()
make_fog(start=4.5,a=.010,b=.060,H=2.2,z0=0,col=.40,glow=.30,sun=(.25,1,.2),gpow=3,namp=.45,nscale=.14,wind=(.35,.04,0),reach=30,far=70,vgrad=.25)
def sky(N,d):
    z=N.sep(d)[2]; n=N.noise(N.vm('ADD',N.vm('MULTIPLY',d,(1,1,2.2)),N.vm('SCALE',(.008,0,0),scale=N.time())),2.6,7,.58,.5); return N.mul(N.add(.52,N.mul(N.mr(z,-.05,.5,0,1),.10)),N.mr(n,.3,.7,.65,1.3))
world(sky,lambda N,d:N.add(N.mr(N.sep(d)[2],-.15,1,.14,.62),N.mul(N.mr(N.sep(d)[1],0,1,0,.35),N.mr(N.sep(d)[2],-.1,.2,0,1))),1.); sun(SUN,2.5,.10)
mound=lambda x,y:np.exp(-(np.abs(x)/.52)**4-(np.abs(y+1.22)/1.05)**4)
def hf(x,y): p=P3(x,y); return .10*fbm(p*.35,3,1)+.03*fbm(p*1.6,3,2)+mound(x,y)*(.20+.05*fbm(p*5,4,4)+.03*fbm(p*14,3,5))-.02
bare=lambda x,y:smooth(.15,.6,mound(x*.82,(y+1.22)*.86-1.22)+.25*fbm(P3(x*3,y*3),2,8))
yard.ground(hf,bare,(-7,7,-5.2,9),.028); g=yard.earth_mat(); yard.clods(rng,hf,lambda x,y:bare(x,y)*.9,(-1.,1.,-2.6,.1),5200,g,.007,.045)
T=tomb.build(tomb.stonemat()); T.location=(0,0,float(hf(np.array(0.),np.array(0.)))-.03); T.rotation_euler=(math.radians(-1.0),math.radians(1.1),0); CZ=1.40+T.location.z
P=yard.graves(rng,hf,260,(-9,9),(1.8,17),lambda x,y:abs(x)>.9 or y>4.5,mind=1.5)
yard.deadtrees(hf,[(72,(4.6,10.5),9.5,.36),(71,(-5.8,13.5),10.5,.40),(75,(-11,19),11,.4),(79,(9.5,20),12,.42)])
D1=5.6
yard.grass(rng,(0,-D1-.3),(0,2),44,hf,lambda x,y:(1-.97*bare(x,y))*(1-((np.abs(x)<.50)&(np.abs(y)<.13))),rmax=32,d=230,r0=5,tall=.32,short=.16,rmin=.9,hgt=lambda x,y:1-.5*np.exp(-((x/.8)**4+((y+3.)/1.6)**4)))
yard.leaves(rng,hf,(-2.6,2.6,-4.6,1.5),420)
# withered bouquet laid against the plinth: dry stems and dead heads
St=material('DryStem',lambda N:N.prin(.07,.8,.2)); V=[]; r=np.random.default_rng(3)
for k in range(30):
    a=r.normal(0,.22); b=np.array([.16+r.normal(0,.012),-.33,float(hf(np.array(.16),np.array(-.33)))+.035+r.uniform(0,.03)]); L=r.uniform(.24,.38); d=np.array([.25+a*.8,.40,.62+r.normal(0,.1)]); d/=np.linalg.norm(d); V.append([b+d*L*t+np.array([0,-.10*t*t*t,-.10*t*t*t]) for t in np.linspace(0,1,8)])
hair('DryStems',V,.0017,.0011,St)
from rt import flower
for k in range(13): s=V[k*2]; flower.deadhead(np.array(s[-1]),r,.030*r.uniform(.8,1.2))
SX,SZ=0,0
def cam(f):
    u=np.clip((f-1-10)/(F-1-10-14),0,1); e=u*u*u*(u*(u*6-15)+10); e=.72*e+.28*smooth(0,1,u); d=1.62*(D1/1.62)**e; z=CZ+(.90-CZ)*e; return (.0+.05*e,-d,z+.06*e),(0,0,z-.02*e),0
c=camera((0,-1.5,CZ),(0,0,CZ),40,fstop=3.2,focus=1.5)
for f in range(1,F+1): c.data.dof.focus_distance=-cam(f)[0][1]-.07; c.data.dof.keyframe_insert('focus_distance',frame=f)
key_cam(c,cam,F); save(5)
