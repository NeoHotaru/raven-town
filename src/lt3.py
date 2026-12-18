"""head look-dev: skin, eyes, lashes, brows, hair"""
import sys,time; from rt.core import *
from rt import mp,skel,eyes,skin,hair
import laven
reset(); gpu(); sc=bpy.context.scene; o,a=laven.base(); K=skel.Skel(o,a); body=mp.groups(o,'body'); v0=K.v; L=skin.landmarks(o,v0); mpz=skin.maps(o,v0,L); ms=np.zeros(len(v0)); ms[mp.groups(o,'scalp',.3)]=1; mpz['mscalp']=ms; C,sd=laven.posed(K); V=K.skin(); o.hide_render=True
S=skin.skin(fog=False); b,_=mp.extract(o,V,body,'Body',S,rest=v0,extra=mpz,levels=3); laven.eyes_(o,K,V,v0)
b.modifiers[0].levels=2; sf=hair.Surf(b,('mscalp','mlip')); rng=np.random.default_rng(4); t=time.time(); laven.facehair(o,K,V,v0,sf,rng,fog=False); print('face',time.time()-t); laven.tresses(o,K,V,v0,sf,sf,rng,fog=False); print('hair',time.time()-t)
setup_render(sc,1,samples=160); sc.render.resolution_x=1000; sc.render.resolution_y=1100; world(lambda N,d:.02,lambda N,d:.035,1.); sc.view_settings.view_transform='Standard'; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'
H=Vector(K.h('head'))+Vector((0,-.02,.04)); area(H+Vector((-1.05,-.75,.40)),H,.22,11); area(H+Vector((.7,1.0,.6)),H,.3,14); area(H+Vector((.8,-1.3,.0)),H,1.2,1.1)
Rm=K.xf('head')[:3,:3]; f=Vector(Rm@np.array([0,-1.,0])); ec=Vector(V[mp.groups(o,'helper-l-eye')].mean(0)+V[mp.groups(o,'helper-r-eye')].mean(0))/2; er=Vector(V[mp.groups(o,'helper-r-eye')].mean(0))
cs=[(ec+f*1.1+Vector((0,0,.02)),ec-Vector((0,0,.03)),80),(ec+Vector((.25,-1.5,.0)),ec-Vector((0,0,.12)),62),(er+f*.5,er,130),(ec+Vector((1.2,.9,.2)),ec-Vector((0,0,.1)),60)]
w=[int(x) for x in sys.argv[sys.argv.index('--')+1].split(',')] if '--' in sys.argv else range(4)
for k in w: l,t,le=cs[k]; sc.camera=camera(tuple(l),tuple(t),le,fstop=16,focus=(l-t).length-.015); sc.render.filepath=f'{ROOT}/qa/mp/head{k}.png'; bpy.ops.render.render(write_still=True)
