"""eye close-up look-dev"""
import sys; from rt.core import *
from rt import mp,skel,eyes,skin
import laven
reset(); gpu(); sc=bpy.context.scene; o,a=laven.base(); K=skel.Skel(o,a); body=mp.groups(o,'body'); v0=K.v; L=skin.landmarks(o,v0); mpz=skin.maps(o,v0,L); C,sd=laven.posed(K); V=K.skin(); o.hide_render=True
S=skin.skin(fog=False); b,_=mp.extract(o,V,body,'Body',S,rest=v0,extra=mpz,levels=3); E=laven.eyes_(o,K,V,v0)
setup_render(sc,1,samples=96); sc.render.resolution_x=900; sc.render.resolution_y=600; world(lambda N,d:.02,lambda N,d:.035,1.); sc.view_settings.view_transform='Standard'; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'
H=Vector(K.h('head'))+Vector((0,-.02,.04)); area(H+Vector((-1.05,-.75,.40)),H,.22,11); area(H+Vector((.7,1.0,.6)),H,.3,8); area(H+Vector((.8,-1.3,.0)),H,1.2,1.1)
f=Vector(K.P[K.ix['head']][:3,:3]@K.rest[K.ix['head']][:3,:3].T@np.array([0,-1.,0]))
er=Vector(V[mp.groups(o,'helper-r-eye')].mean(0)); cam=camera(tuple(er+f*.5),tuple(er),180,fstop=22,focus=.49); sc.camera=cam
def shot(n): sc.render.filepath=f'{ROOT}/qa/mp/{n}.png'; bpy.ops.render.render(write_still=True)
shot('eyeA')
if '--dbg' in sys.argv:
    for x in E:
        if x.name.startswith('Cornea'): x.hide_render=True
    shot('eyeB'); dm=material('White',lambda N:N.prin(.8,.8),fog=False)
    for x in E:
        if x.name.startswith('EyeBall'): x.data.materials[0]=dm
    shot('eyeC')
