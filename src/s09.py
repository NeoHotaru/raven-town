"""shot 9: Laven and the withered rose. She looks up from the flower into the lens"""
from rt.core import *
import laven
from rt import mp, life
F=SHOTS[9][0]
A=sys.argv; quick='--quick' in A; nomant='--nomantle' in A
sc=reset(); gpu(); setup_render(sc,F,samples=224,bounces=8); sc.cycles.transparent_max_bounces=64
CAM=Vector((.03,-1.62,1.375))
make_fog(start=2.2,a=.035,b=.0,H=3,z0=0,col=.004,glow=.030,sun=(.22,1,.10),gpow=12,namp=.45,nscale=.5,wind=(.12,.02,.02),reach=14,far=30)
def wall(N,d):      # an out-of-focus old wall, barely there
    n=N.noise(N.mapping(d,scale=(1,1,1.4)),3.2,6,.62,.6); m=N.noise(d,11,4,.6); return N.mul(N.mul(N.mr(n,.34,.72,.0015,.030,True),N.mr(m,.3,.7,.6,1.3)),N.mr(N.sep(d)[0],-.5,.5,.55,1.15))
world(wall,lambda N,d:N.add(.003,N.mul(N.mr(N.sep(d)[2],.1,1.,0,1,True),.010)),1.)
QUICK=quick; O=laven.build(quick=quick,cache='gq' if quick else 'gothic',nhair=26000 if quick else 60000,fz=8000 if quick else 26000,look=tuple(CAM+Vector((0,0,.02))),mant=not nomant); K=O['K']; V=O['V']; o=O['o']; C=Vector(O['C'])
e=Vector((V[mp.groups(o,'helper-l-eye')].mean(0)+V[mp.groups(o,'helper-r-eye')].mean(0))/2); f=Vector(K.xf('head')[:3,:3]@np.array([0,-1.,0])); H=e+Vector((0,0,-.03)); print('eye',e.to_tuple(3),'face',f.to_tuple(2))
area(H+Vector((.80,-1.25,.62)),H,.62,11.5,spread=math.radians(110))          # tall soft window, camera right and above
area(H+Vector((-.75,1.10,.55)),H+Vector((0,0,-.1)),.35,9); area(H+Vector((.85,1.0,.60)),H+Vector((0,0,-.1)),.30,6)
area(H+Vector((-1.2,-1.3,-.2)),H,1.4,.85)
K1=area(C+Vector((-.30,-.70,.30)),C,.12,.12,spread=math.radians(26))
c=camera(tuple(CAM),(-.005,-.12,1.318),43,fstop=4.5,focus=1.3)
fv=f.normalized(); EY=D.collections.new('EyesOnly'); elx=V[mp.groups(o,'helper-l-eye')].mean(0); near=lambda x:np.linalg.norm(co(x).mean(0)@np.array(x.matrix_world)[:3,:3].T+np.array(x.matrix_world)[:3,3]-elx)<.022; bpy.context.view_layer.update(); [EY.objects.link(x) for x in sc.objects if x.type=='MESH' and (x.name.split('.')[0]=='Cornea' or x.name.split('.')[0] in('EyeBall','Tear','Caruncle','LidEdge') and near(x))]; el=Vector(V[mp.groups(o,'helper-l-eye')].mean(0)); v_=(c.location-el).normalized(); n_=(v_+Vector((.17,0,.035))).normalized(); l_=(2*v_.dot(n_)*n_-v_).normalized(); E2=area(el+l_*.95,el,.07,.12,sizey=.11,spread=math.radians(40)); E2.light_linking.receiver_collection=EY

# ---- life: she breathes, lifts her head a little, and the lids open from the flower to us
def E_(a,b,f): t=min(max((f-a)/(b-a),0.),1.); return t*t*t*(t*(t*6-15)+10)
def mood(f):
    t=f/24.; up=E_(16,46,f); nz=lambda k,s:float(vnoise(np.array([t*k,s,0.]))); return dict(breath=.5+.5*math.sin(t*1.9-.9),pitch=3.6*(1-up)+.20*math.sin(t*1.1),yaw=1.4*(1-up)+.25*math.sin(t*.8+1.),roll=-.9*(1-up)+.12*math.sin(t*.7),hand=(.0006*nz(2.2,1.),.0004*nz(2.2,5.),.0008*math.sin(t*1.9-1.2)+.0005*nz(3.,9.)),lid=1.-E_(19,40,f))
LF=life.Life(mood,F,K.h('neck02')+np.array([0,.01,0]),zr=(K.h('neck01')[2]+.005,K.h('neck01')[2]+.085)); print('pivot',LF.piv,LF.zr)
strands=[x for x in O['face'] if x is not None]; nm=lambda x:x.name.split('.')[0]; wets=[x for x in sc.objects if nm(x) in('Tear','LidEdge','Caruncle')]
life.lidstates(o,K,V,O['body'],O['used'],strands,wets,laven.lids,full=(19.5,-.5))
keep=('EyeBall','Cornea'); LF.apply([x for x in sc.objects if x.type in('MESH','CURVES') and nm(x) not in keep and not x.hide_render])
er=[x for x in O['eyes'] if x.type=='EMPTY']; Cw=np.array(C)
for x in er:
    c0=x.location.copy(); tgt1=CAM+Vector((0,0,.02))
    for f_ in range(0,F+2):
        g_=E_(17,37,f_); M=LF.head(f_); ce=M@c0; down=(Vector(Cw+[0,-.02,.045])-ce).normalized(); lens=(tgt1-ce).normalized(); q0=down.to_track_quat('-Y','Z'); q1=lens.to_track_quat('-Y','Z'); q0=q1.slerp(q0,.60); x.location=ce; life.lookat(x,f_,q0.slerp(q1,g_))
def cam(f):
    e=f/80; q=min(e,1.); e=.45*e+.55*q*q*(3-2*q); a=E_(0,60,f); return (.044-.020*e,-1.765+.175*e,1.380-.006*e),(-.003-.002*a,-.12,1.3555-.0345*a),0
key_cam(c,cam,F)
for f_ in range(0,F+2): l,t_,_=cam(f_); v_=np.array(t_)-l; v_/=np.linalg.norm(v_); c.data.dof.focus_distance=float((LF.point(Cw+[0,-.022,0],f_)-l)@v_); c.data.dof.keyframe_insert('focus_distance',frame=f_)
sc.camera=c; save(9)
