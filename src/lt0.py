from rt.core import *
from rt import mp,skel,flower,nature as nt,eyes
import laven
reset(); sc=bpy.context.scene; o,a=laven.base(); K=skel.Skel(o,a); body=mp.groups(o,'body'); v0=K.v; H=v0[body][:,2].max(); 
lip=v0[mp.groups(o,'lips')].mean(0); q=v0[body]; cm=q[(np.abs(q[:,0])<.008)&(q[:,1]<lip[1]+.03)&(q[:,2]<lip[2]-.015)&(q[:,2]>lip[2]-.08)]; chin=cm[np.argmin(cm[:,1])][2]-.012; print('H',round(float(H),3),'chin z',round(float(chin),3),'heads',round(float(H/(H-chin)),2))
C,sd=laven.posed(K); V=K.skin(); print('wrist twist',K.tw,'wrist L',K.h('wrist.L').round(3),'elbow L',K.h('lowerarm01.L').round(3),'wrist R',K.h('wrist.R').round(3),'elbow R',K.h('lowerarm01.R').round(3)); print('head',K.h('head').round(3),'chest y',V[body][(V[body][:,2]>1.2)&(V[body][:,2]<1.25)&(np.abs(V[body][:,0])<.03)][:,1].min())
M=material('C',lambda N:N.prin(.42,.45,.4),fog=False); b,_=mp.extract(o,V,body,'Body',M,rest=v0)
f=K.P[K.ix['head']][:3,:3]@K.rest[K.ix['head']][:3,:3].T@np.array([0,-1,0])
for S in'lr':
    i=mp.groups(o,f'helper-{S}-eye'); e=V[i]; c=(e.max(0)+e.min(0))/2; R=np.linalg.norm(v0[i]-(v0[i].max(0)+v0[i].min(0))/2,axis=1).max(); print('eye',S,c.round(4),'R',R.round(5)); eyes.eyeball(c,f+np.array([0,0,-.10]),R*.985)
fr=np.random.default_rng(17); Rm=flower.redmat(fog=False,dry=.62,k=.82); rs=flower.rose(Rm,fr,.0345,1.); root=empty('Bloom',tuple(C)); rs.parent=root; root.rotation_euler=(math.radians(50),math.radians(-9),math.radians(8)); nt.tube_mesh('Stem',[(np.array([C-sd*.02,C-sd*.10,C-sd*.24]),np.array([.0027]*3),0)],M,sides=12,seg=6)
setup_render(sc,1,samples=48); sc.render.resolution_x=1000; sc.render.resolution_y=750; world(lambda N,d:.12,lambda N,d:.22,1.); sc.view_settings.view_transform='Standard'; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'
ct=Vector((0,-.1,1.33)); area(ct+Vector((-1.3,-.3,.5)),ct,.4,22); area(ct+Vector((.9,.9,.6)),ct,.4,14)
for k,(l,t,le) in enumerate((((0,-1.95,1.36),(0,0,1.335),50),((-1.5,-1.2,1.4),(0,-.1,1.3),50),((.0,-1.2,1.13),(.0,-.3,1.10),70),((1.2,-1.1,1.3),(.0,-.25,1.12),60))): cam=camera(l,t,le,fstop=16,focus=1.6); sc.camera=cam; sc.render.filepath=f'{ROOT}/qa/mp/pose{k}.png'; bpy.ops.render.render(write_still=True)
