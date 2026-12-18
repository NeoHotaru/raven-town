"""portrait look-dev of the bare head: skin, eyes"""
import sys; from rt.core import *
from rt import mp,skel,eyes,skin
import laven
reset(); sc=bpy.context.scene; o,a=laven.base(); K=skel.Skel(o,a); body=mp.groups(o,'body'); v0=K.v; L=skin.landmarks(o,v0); mpz=skin.maps(o,v0,L); print({k:np.round(x,4) for k,x in L.items()}); C,sd=laven.posed(K); V=K.skin(); o.hide_render=True
S=skin.skin(fog=False); b,_=mp.extract(o,V,body,'Body',S,rest=v0,extra=mpz,levels=3); laven.eyes_(o,K,V,v0)
setup_render(sc,1,samples=128); sc.render.resolution_x=1100; sc.render.resolution_y=1100; world(lambda N,d:.02,lambda N,d:.035,1.); sc.view_settings.view_transform='Standard'; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'
H=Vector(K.h('head'))+Vector((0,-.02,.04)); area(H+Vector((-1.05,-.35,.50)),H,.22,11); area(H+Vector((.7,1.0,.6)),H,.3,8); area(H+Vector((.8,-1.3,.0)),H,1.2,1.1)

import os
ec=Vector(V[mp.groups(o,'helper-l-eye')].mean(0)); f=Vector(K.P[K.ix['head']][:3,:3]@K.rest[K.ix['head']][:3,:3].T@np.array([0,-1.,0])); ms=Vector(V[mp.groups(o,'lips')].mean(0))
for k,(l,t,le) in enumerate(((ec+Vector((.15,-.9,.02)),ec,140),((ec+f*.9+Vector((-.1,0,.0))),(ec+Vector(ms))/2,75))): cam=camera(tuple(l),tuple(t),le,fstop=16,focus=(l-t).length-.015); sc.camera=cam; sc.render.filepath=f'{ROOT}/qa/mp/skin{k}.png'; bpy.ops.render.render(write_still=True)
