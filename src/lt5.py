"""hand pose variants (forearms only)"""
import sys; from rt.core import *
from rt import mp,skel,garment as g, nature as nt
import laven
reset(); gpu(); sc=bpy.context.scene; o,a=laven.base(); K=skel.Skel(o,a); v0=K.v; o.hide_render=True; R0=K.P.copy(); b=np.zeros(len(v0),bool); b[mp.groups(o,'body')]=True
u=np.zeros(len(v0)); arm=np.zeros(len(v0),bool)
for S in'LR': uu,r,q=g.armu(K,S,v0); m=(np.sign(v0[:,0])==(1 if S=='L' else -1)); u[m]=uu[m]
keep=b&(((u>.9)&(np.abs(v0[:,0])>.25))|(v0[:,2]>1.30))
clay=material('Clay',lambda N:N.prin(.45,.5),fog=False); st=material('St',lambda N:N.prin(.05,.5),fog=False)
setup_render(sc,1,samples=32); sc.render.resolution_x=640; sc.render.resolution_y=640; world(lambda N,d:.12,lambda N,d:.12,1.); sc.view_settings.view_transform='Standard'; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'
H=Vector((0,-.05,1.2)); area(H+Vector((-1.4,-1.2,.9)),H,.5,40); area(H+Vector((1.2,1.2,.8)),H,.5,25)
B=dict(C=(0,-.315,1.245),gap=(.066,.150))
V_=[dict(B,pref=((-.65,-.76,0),(.75,-.65,0)),poles=((.3,.3,-1),(-.75,.25,-1))),dict(B,pref=((-.45,-.9,0),(.75,-.65,0)),poles=((.2,.3,-1),(-.75,.25,-1))),dict(B,pref=((-.85,-.5,0),(.75,-.65,0)),poles=((.5,.3,-1),(-.75,.25,-1))),dict(B,sd=(-.10,-.06,1),pref=((-.65,-.76,0),(.75,-.65,0)),poles=((.1,.5,-1),(-.75,.25,-1))),
 dict(B,C=(-.02,-.315,1.255),sd=(-.22,-.05,1),pref=((-.65,-.76,0),(.75,-.65,0)),poles=((.2,.3,-1),(-.75,.25,-1))),dict(B,C=(-.01,-.30,1.26),sd=(-.12,-.12,1),gap=(.066,.160),pref=((-.5,-.8,0),(.6,-.75,0)),poles=((.0,.3,-1),(-.5,.25,-1))),dict(B,C=(-.02,-.315,1.255),sd=(.15,-.05,1),pref=((-.65,-.76,0),(.75,-.65,0)),poles=((.2,.3,-1),(-.75,.25,-1))),dict(B,C=(0,-.34,1.265),sd=(-.15,-.2,1),pref=((-.6,-.8,0),(.75,-.65,0)),poles=((.2,.3,-1),(-.75,.25,-1)))]
sc.camera=camera((-.0,-1.5,1.25),(0,-.2,1.13),75,fstop=32,focus=1.2)
for k,kw in enumerate(V_):
    K.P=R0.copy(); C,sd=laven.posed(K,**kw); V=K.skin(); q,_=mp.extract(o,V,keep,'B',clay,rest=v0,levels=2); t=nt.tube_mesh('Stem',[(np.array([C,C-sd*.10,C-sd*.26]),np.array([.0027]*3),0)],st,sides=12,seg=6); w=K.h('wrist.L'); e=K.h('lowerarm01.L'); f_=K.h('finger3-1.L')-w; a_=w-e; print(k,'flex',round(math.degrees(math.acos(f_@a_/np.linalg.norm(f_)/np.linalg.norm(a_)))),'tw',{a_:round(float(b_)) for a_,b_ in K.tw.items()},K.h('lowerarm01.L').round(2))
    sc.render.filepath=f'{ROOT}/qa/mp/hp{k}.png'; bpy.ops.render.render(write_still=True); D.objects.remove(q); D.objects.remove(t)
