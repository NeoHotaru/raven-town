"""solve the grip of one relaxed hand round a 2.6 mm stem (hand frame = rest pose of the wrist). writes assets/grasp.json"""
from rt.core import *
from rt import mp,skel
import laven,json
reset(); o,a=laven.base(); K=skel.Skel(o,a); S='L'; rs=.0027
w=K.h('wrist.L'); k2,k3,k4,k5=[K.h(f'finger{i}-1.L') for i in(2,3,4,5)]; pn=K.flex['palm.L']; rad=(k2-k5)/np.linalg.norm(k2-k5); fd=(k3-w)/np.linalg.norm(k3-w)
print('palm',pn.round(2),'radial',rad.round(2),'finger',fd.round(2),'radii',{k:round(v*1000,1) for k,v in K.frad.items() if k.endswith('L')})
P0=K.P.copy(); FG=(2,3,4,5)
def unpack(x): return dict(f={f:(x[i*4:i*4+3],x[i*4+3]) for i,f in enumerate(FG)},th=x[16:21],st=x[21:26])
def pose(x):
    K.P=P0.copy(); u=unpack(x)
    for f in FG: K.curl(S,f,u['f'][f][0],u['f'][f][1])
    t=u['th']; ax=K.d('finger1-1.L'); K.turn('finger1-1.L',fd,t[0]); K.turn('finger1-1.L',pn,t[1])
    for j in(1,2,3): b=f'finger1-{j}.L'; K.turn(b,K.P[K.ix[b]][:3,:3]@K.flex[b],[t[2],t[3],t[4]][j-1])
    q=u['st']; p=(k2+k5)/2+fd*q[0]+pn*q[1]; d=rad+fd*q[2]+pn*q[3]; d/=np.linalg.norm(d); return p,d
def segs(f): return [(K.h(f'finger{f}-{j}.L'),K.t(f'finger{f}-{j}.L'),K.frad[f'finger{f}-{j}.L']) for j in(1,2,3)]
pri=np.array([40,70,38,-2, 48,74,40,0, 54,76,42,1, 58,74,40,3],float)
def side(b,a0,b0):
    i=K.ix[b]; ax=K.P[i][:3,:3]@K.flex[b]; dd=K.d(b); pal=np.cross(ax,dd); h,t=K.h(b),K.t(b); _,u,v=segdist(h,t,a0,b0); return (a0+(b0-a0)*v-h-(t-h)*u)@pal
def res(x):
    p,d=pose(x); a0,b0=p-d*.07,p+d*.07; r=[]; sg={f:segs(f) for f in(1,)+FG}
    for f in FG:
        D_=[segdist(a1,b1,a0,b0)[0]-(rr*.93+rs) for a1,b1,rr in sg[f]]; r+=[min(0,q)*2600 for q in D_]; wgt={2:1.,3:1.,4:.6,5:.35}[f]; r.append((min(D_[0],D_[1],D_[2]))*1500*wgt); r.append(D_[1]*500*wgt); r.append(D_[0]*200)
        for j in(1,2,3): b=f'finger{f}-{j}.L'; r.append(min(0,side(b,a0,b0)-K.frad[b]*.75)*1600)
    if not TH: sg[1]=[(np.array([9.,9,9]),np.array([9.,9,9.1]),.001)]*3
    D_=[segdist(a1,b1,a0,b0)[0]-(rr*.93+rs) for a1,b1,rr in sg[1]]; r+=[min(0,q)*2600 for q in D_]; r.append(0 if not TH else D_[2]*700); r.append(0 if not TH else min(0,side('finger1-3.L',a0,b0)-.002)*500); ti=0.012 if not TH else ((sg[1][2][0]+sg[1][2][1])/2-(sg[2][1][0]+sg[2][1][1])/2)@d; r.append((ti-.012)*350)
    for f,g in((2,3),(3,4),(4,5)):
        for i in range(3):
            q=segdist(*sg[f][i][:2],*sg[g][i][:2])[0]-(sg[f][i][2]+sg[g][i][2])*.90; r.append(min(0,q)*2000); r.append(max(0,q-.0015)*500)
    for f in FG:
        for i in range(3): q=segdist(*sg[1][2][:2],*sg[f][i][:2])[0]-(sg[1][2][2]+sg[f][i][2])*.92; r.append(min(0,q)*2200)
        q=segdist(*sg[1][1][:2],*sg[f][2][:2])[0]-(sg[1][1][2]+sg[f][2][2])*.92; r.append(min(0,q)*2200)
        # tips stay off the palm
        for m in(2,3,4,5): q=segdist(*sg[f][2][:2],w+(K.h(f'finger{m}-1.L')-w)*.3,K.h(f'finger{m}-1.L'))[0]-(sg[f][2][2]+.0105); r.append(min(0,q)*1500)
    r+=list((x[:16]-pri)/np.tile([14,14,9,5],4)); r+=list((x[16:21]-np.array([0,0,8,20,25]))/np.array([24,24,16,16,18])); r+=[(x[21]+.006)/.010,(x[22]-.022)/.007,x[23]/.30,x[24]/.22,0]
    for i in range(3): r.append((x[(i+1)*4]-x[i*4]-4)/9)
    return np.array(r)
from rt.skel import segdist
from scipy.optimize import least_squares
TH=False
best=None
for s0 in range(5):
    r0=np.random.default_rng(s0); x0=np.r_[pri+r0.normal(0,4,16),np.array([0,0,14,16,24])+r0.normal(0,10,5),[-.006,.022,0,0,0]]; q=least_squares(res,x0,max_nfev=70,x_scale=np.r_[np.full(21,10.),[.01,.01,.2,.2,1]],diff_step=1e-3); 
    if best is None or q.cost<best.cost: best=q
    print(s0,q.cost)
xf=best.x.copy(); TH=True; best=None
def res2(t): q=xf.copy(); q[16:21]=t; return res(q)
for t0 in(-35,-10,15,40):
    for t1 in(-30,0,30):
        for t4 in(5,35):
            q=least_squares(res2,[t0,t1,10,15,t4],max_nfev=40,diff_step=1e-3,bounds=([-60,-50,-30,-10,-12],[60,50,45,60,60])); 
            if best is None or q.cost<best.cost: best=q; print('thumb',t0,t1,t4,q.cost,q.x.round(1))
x=xf.copy(); x[16:21]=best.x; p,d=pose(x); a0,b0=p-d*.07,p+d*.07
print('x',x.round(2)); 
for f in(1,2,3,4,5): print(f,[round((segdist(a1,b1,a0,b0)[0]-rr-rs)*1000,1) for a1,b1,rr in segs(f)])
json.dump(dict(x=x.tolist(),p=(p-w).tolist(),d=d.tolist(),w=w.tolist()),open(ROOT+'/assets/grasp.json','w'))
# picture
V=K.skin(); i=mp.groups(o,'body'); import bmesh; setco(o,V); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); near=set(i[np.linalg.norm(V[i]-(w+fd*.08),axis=1)<.17].tolist()); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in near],context='VERTS'); bm.to_mesh(o.data); bm.free(); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=2; [o.modifiers.remove(m) for m in list(o.modifiers) if m.type=='ARMATURE']; o.parent=None; o.matrix_world=Matrix.Identity(4)
o.data.materials.clear(); o.data.materials.append(material('C',lambda N:N.prin(.42,.45,.4),fog=False)); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons)); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
from rt import nature as nt; nt.tube_mesh('Stem',[(np.array([p-d*.10,p,p+d*.10]),np.array([rs]*3),0)],material('S',lambda N:N.prin(.05,.5),fog=False),sides=12,seg=4)
sc=bpy.context.scene; setup_render(sc,1,samples=40); sc.render.resolution_x=640; sc.render.resolution_y=640; world(lambda N,d:.12,lambda N,d:.3,1.); sc.view_settings.view_transform='Standard'; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'; c=Vector(p); area(c+Vector((-.5,-.6,.6)),c,.25,3.5); area(c+Vector((.6,.2,.4)),c,.2,2)
for k,vv in enumerate((fd,-pn,pn,rad)): cam=camera(tuple(c+Vector(vv)*.62),tuple(c),70,fstop=32,focus=.6); cam.rotation_mode='XYZ'; q=(Vector(vv)).to_track_quat('Z','Y'); sc.camera=cam; sc.render.filepath=f'{ROOT}/qa/mp/hand{k}.png'; bpy.ops.render.render(write_still=True)
