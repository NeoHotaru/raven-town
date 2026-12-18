"""dress look-dev in clay / final"""
import sys,time; from rt.core import *
from rt import mp,skel,eyes,skin,hair,garment as g
import laven
reset(); gpu(); sc=bpy.context.scene; o,a=laven.base(); K=skel.Skel(o,a); v0=K.v; C,sd=laven.posed(K); V=K.skin(); o.hide_render=True; P1=K.P.copy(); q='--quick' in sys.argv; nm=sys.argv[-1] if '--cache' in sys.argv else None
import rt.nature as nt; nt.tube_mesh('Stem',[(np.array([C-sd*.02,C-sd*.10,C-sd*.26]),np.array([.0027]*3),0)],material('St',lambda N:N.prin(.05,.5),fog=False),sides=12,seg=6); B_=v0[mp.groups(o,'body')]; print('H',B_[:,2].max())
clay=material('Clay',lambda N:N.prin(.45,.7),fog=False); dk=material('Dk',lambda N:N.prin(.16,.6),fog=False); b,_=mp.extract(o,V,laven.skinmask(o,K),'Body',clay,rest=v0,levels=2)
t=time.time(); d=laven.dress(o,K,P1,(material('Gr',lambda N:N.prin(.28,.75),fog=False),dk,dk,None),quick=q,cache=nm); print('dress',time.time()-t)
setup_render(sc,1,samples=48); sc.render.resolution_x=900; sc.render.resolution_y=1100; world(lambda N,d:.12,lambda N,d:.12,1.); sc.view_settings.view_transform='Standard'; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'
H=Vector((0,-.05,1.2)); area(H+Vector((-1.4,-1.2,.9)),H,.5,40); area(H+Vector((1.2,1.2,.8)),H,.5,25)
for k,(l,t,le) in enumerate((((-.15,-1.9,1.25),(0,-.12,1.2),60),((1.5,-1.0,1.25),(0,-.12,1.13),66),((-.1,-1.4,1.2),(0,-.3,1.10),110),((-1.2,-4.2,1.2),(0,-.05,.72),70))): sc.camera=camera(l,t,le,fstop=16,focus=1.8); sc.render.filepath=f'{ROOT}/qa/mp/dress{k}.png'; bpy.ops.render.render(write_still=True)
