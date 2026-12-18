"""acceptance still: Laven with the rose (the look of shots 9 and 10)"""
from rt.core import *
import laven
from rt import mp
sc=reset(); setup_render(sc,1,samples=256,bounces=8); sc.cycles.transparent_max_bounces=48; quick='--quick' in sys.argv
make_fog(start=2.2,a=.035,b=.0,H=3,z0=0,col=.004,glow=.075,sun=(.22,1,.10),gpow=20,namp=.45,nscale=.5,wind=(.12,.02,.02),reach=14,far=30)
world(lambda N,d:N.mul(N.add(.0015,N.mul(N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(Vector((.22,1,.10)).normalized())),0),16),.06)),N.mr(N.noise(d,5,5,.6),.3,.7,.6,1.4)),lambda N,d:N.add(.006,N.mul(N.mr(N.sep(d)[2],.1,1.,0,1,True),.02)),1.)
O=laven.build(quick=quick,cache='quick' if quick else 'main',nhair=30000 if quick else 64000,skirt=True); K=O['K']; V=O['V']; o=O['o']; C=Vector(O['C'])
e=Vector((V[mp.groups(o,'helper-l-eye')].mean(0)+V[mp.groups(o,'helper-r-eye')].mean(0))/2); f=Vector(K.xf('head')[:3,:3]@np.array([0,-1.,0])); print('eye',e,'face',f,'C',C)
H=e+Vector((0,0,-.03))
area(H+Vector((-1.0,-.22,.50)),H,.13,10,spread=math.radians(95))                       # the candle: one side, above the eye line
R1=area(H+Vector((.75,1.05,.62)),H+Vector((0,0,-.1)),.30,20); NR=D.collections.new('NoRim'); [(NR.objects.link(x),) for k_,x in list(O['dress'].items())+[('choker',O['choker'])] if k_ in('bind','frill','choker')]; R1.light_linking.receiver_collection=NR
for q_ in NR.collection_objects: q_.light_linking.link_state='EXCLUDE'
area(H+Vector((-.65,1.1,.30)),H+Vector((0,0,-.12)),.25,7)     # back rims
area(H+Vector((.9,-1.6,-.1)),H,1.2,.28)
E1=area(H+Vector((-.62,-1.05,.02)),H+Vector((0,0,.02)),.07,.13,spread=math.radians(40))   # eye light
K1=area(C+Vector((.25,-.70,.22)),C,.10,.16,spread=math.radians(28))
c=camera(tuple(Vector((.02,-1.70,1.36))),(-.005,-.12,1.292),45,fstop=5.6,focus=1.30); c.data.dof.focus_distance=(c.location-(C+Vector((0,-.02,0)))).length
v_=(c.location-e).normalized(); up_=Vector(K.xf('head')[:3,2]); sx_=Vector(K.xf('head')[:3,0]); g_=(f+sx_*.10-up_*.34).normalized(); el=Vector(V[mp.groups(o,'helper-l-eye')].mean(0))
n_=(g_*.60+v_*.40+up_*.10).normalized(); l_=(2*v_.dot(n_)*n_-v_).normalized(); print('catch dir',l_); E2=area(el+l_*.9,el,.055,.085,spread=math.radians(30))
EY=D.collections.new('EyesOnly'); [EY.objects.link(x) for x in sc.objects if x.type=='MESH' and x.name.split('.')[0] in('EyeBall','Cornea','Tear','Caruncle')]; E1.light_linking.receiver_collection=EY; E2.light_linking.receiver_collection=EY
fv=f.normalized(); side=Vector((fv.y,-fv.x,0)).normalized()
cams=dict(face=(e+Vector((-.16,-.98,.06)),e+Vector((.010,0,-.030)),85,6.3,e+fv*.02),hands=(C+Vector((.10,-.80,-.02)),C+Vector((.0,.02,-.085)),70,6.3,C+Vector((0,-.0,-.07))),eye=(e+Vector((-.14,-.50,.03)),e+Vector((-.0,0,-.004)),100,8,e+fv*.025))
cams={k:camera(tuple(l),tuple(t),le,fstop=fs,focus=(l-q).length) for k,(l,t,le,fs,q) in cams.items()}; sc.camera=c
for i,k in enumerate(('hero','face','hands','eye')): m=sc.timeline_markers.new(k,frame=i+1); m.camera=c if k=='hero' else cams[k]
sc.frame_end=4; save(91)
