"""Laven after the owner's reference: velvet mantle, lace, pearls, centre parting, soft window-like side light"""
from rt.core import *
import laven
from rt import mp
A=sys.argv; quick='--quick' in A; nomant='--nomantle' in A
sc=reset(); gpu(); setup_render(sc,1,samples=256,bounces=8); sc.cycles.transparent_max_bounces=64
CAM=Vector((.03,-1.62,1.375))
make_fog(start=2.2,a=.035,b=.0,H=3,z0=0,col=.004,glow=.030,sun=(.22,1,.10),gpow=12,namp=.45,nscale=.5,wind=(.12,.02,.02),reach=14,far=30)
def wall(N,d):      # an out-of-focus old wall, barely there
    n=N.noise(N.mapping(d,scale=(1,1,1.4)),3.2,6,.62,.6); m=N.noise(d,11,4,.6); return N.mul(N.mul(N.mr(n,.34,.72,.0015,.030,True),N.mr(m,.3,.7,.6,1.3)),N.mr(N.sep(d)[0],-.5,.5,.55,1.15))
world(wall,lambda N,d:N.add(.003,N.mul(N.mr(N.sep(d)[2],.1,1.,0,1,True),.010)),1.)
O=laven.build(quick=quick,cache='gq' if quick else 'gothic',nhair=26000 if quick else 60000,fz=8000 if quick else 26000,look=tuple(CAM+Vector((0,0,.02))),mant=not nomant); K=O['K']; V=O['V']; o=O['o']; C=Vector(O['C'])
e=Vector((V[mp.groups(o,'helper-l-eye')].mean(0)+V[mp.groups(o,'helper-r-eye')].mean(0))/2); f=Vector(K.xf('head')[:3,:3]@np.array([0,-1.,0])); H=e+Vector((0,0,-.03)); print('eye',e.to_tuple(3),'face',f.to_tuple(2))
area(H+Vector((.80,-1.25,.62)),H,.62,11.5,spread=math.radians(110))          # tall soft window, camera right and above
area(H+Vector((-.75,1.10,.55)),H+Vector((0,0,-.1)),.35,9); area(H+Vector((.85,1.0,.60)),H+Vector((0,0,-.1)),.30,6)
area(H+Vector((-1.2,-1.3,-.2)),H,1.4,.85)
K1=area(C+Vector((-.30,-.70,.30)),C,.12,.12,spread=math.radians(26))
c=camera(tuple(CAM),(-.005,-.12,1.318),43,fstop=4.5,focus=1.30); c.data.dof.focus_distance=(c.location-(e+f*.02)).length if '--faceFocus' in A else (c.location-(C+Vector((0,-.02,0)))).length
fv=f.normalized(); EY=D.collections.new('EyesOnly'); elx=V[mp.groups(o,'helper-l-eye')].mean(0); near=lambda x:np.linalg.norm(co(x).mean(0)@np.array(x.matrix_world)[:3,:3].T+np.array(x.matrix_world)[:3,3]-elx)<.022; bpy.context.view_layer.update(); [EY.objects.link(x) for x in sc.objects if x.type=='MESH' and (x.name.split('.')[0]=='Cornea' or x.name.split('.')[0] in('EyeBall','Tear','Caruncle','LidEdge') and near(x))]; el=Vector(V[mp.groups(o,'helper-l-eye')].mean(0)); v_=(c.location-el).normalized(); n_=(v_+Vector((.17,0,.035))).normalized(); l_=(2*v_.dot(n_)*n_-v_).normalized(); E2=area(el+l_*.95,el,.07,.12,sizey=.11,spread=math.radians(40)); E2.light_linking.receiver_collection=EY
cams=dict(face=(e+Vector((.06,-1.02,.00)),e+Vector((.006,0,-.028)),82,5.6,e+fv*.02),hands=(C+Vector((.10,-.80,-.02)),C+Vector((.0,.02,-.085)),70,6.3,C+Vector((0,-.0,-.07))),nails=(C+Vector((-.62,-.50,-.06)),C+Vector((0,.02,-.095)),70,6.3,C+Vector((-.02,-.02,-.09))),eye=(e+Vector((.05,-.52,.01)),e+Vector((0,0,-.004)),95,8,e+fv*.025))
cams={k:camera(tuple(l),tuple(t),le,fstop=fs,focus=(l-q).length) for k,(l,t,le,fs,q) in cams.items()}; sc.camera=c
for i,k in enumerate(('hero','face','hands','eye','nails')): m=sc.timeline_markers.new(k,frame=i+1); m.camera=c if k=='hero' else cams[k]
sc.frame_end=5; save(93)
