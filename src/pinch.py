"""solve the grip of one relaxed hand round a 2.6 mm stem (hand frame = rest pose of the wrist). writes assets/pinch.json"""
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
pri=np.array([38,44,20,1, 46,46,20,0, 54,48,24,1, 58,44,24,4],float)
def side(b,a0,b0):
    i=K.ix[b]; ax=K.P[i][:3,:3]@K.flex[b]; dd=K.d(b); pal=np.cross(ax,dd); h,t=K.h(b),K.t(b); _,u,v=segdist(h,t,a0,b0); return (a0+(b0-a0)*v-h-(t-h)*u)@pal,u,(a0+(b0-a0)*v)-(h+(t-h)*u)
def pose(x):
    K.P=P0.copy(); u=unpack(x)
    for f in FG: K.curl(S,f,u['f'][f][0],u['f'][f][1])
    t=u['th']; K.turn('finger1-1.L',fd,t[0]); K.turn('finger1-1.L',pn,t[1])
    for j in(1,2,3): b=f'finger1-{j}.L'; K.turn(b,K.P[K.ix[b]][:3,:3]@K.flex[b],[t[2],t[3],t[4]][j-1])
    q=u['st']; p=(K.h('finger2-3.L')+K.t('finger2-3.L'))/2+fd*q[0]+pn*q[1]; d=rad+fd*q[2]+pn*q[3]; d/=np.linalg.norm(d); return p,d
def res(x):
    p,d=pose(x); a0,b0=p-d*.07,p+d*.07; r=[]; sg={f:segs(f) for f in(1,)+FG}; vv={}
    for f,uw in((2,.62),(3,.70),(1,.60)):
        b=f'finger{f}-3.L'; D_=segdist(*sg[f][2][:2],a0,b0)[0]-(sg[f][2][2]*.90+rs); r.append(D_*(2600 if f!=3 else 1500)); s_,u,vec=side(b,a0,b0); r.append((s_-sg[f][2][2]*.85)*900); r.append((u-uw)*5); vv[f]=vec/(np.linalg.norm(vec)+1e-9)
    r+=list((vv[1]+vv[2])*6); r.append(((K.h('finger1-3.L')+K.t('finger1-3.L'))/2-(K.h('finger2-3.L')+K.t('finger2-3.L')+K.h('finger3-3.L')+K.t('finger3-3.L'))/4)@d*300)
    for f in FG+(1,):
        for k in range(3): q=segdist(*sg[f][k][:2],a0,b0)[0]-(sg[f][k][2]*.93+rs+(.0 if f in(1,2,3) else .001)); r.append(min(0,q)*2600)
    for f,g in((2,3),(3,4),(4,5)):
        for i in range(3):
            q=segdist(*sg[f][i][:2],*sg[g][i][:2])[0]-(sg[f][i][2]+sg[g][i][2])*.90; r.append(min(0,q)*2000); r.append(max(0,q-.0035)*300)
    for f in FG:
        for i in range(3):
            for j in(1,2): q=segdist(*sg[1][j][:2],*sg[f][i][:2])[0]-(sg[1][j][2]+sg[f][i][2])*.94; r.append(min(0,q)*2200)
    r+=list((x[:16]-pri)/np.tile([13,13,9,4],4)); r+=list((x[16:21]-np.array([10,0,8,18,18]))/np.array([26,26,16,14,14])); r+=[x[21]/.02,(x[22]-.010)/.02,x[23]/.35,x[24]/.35,0]
    return np.array(r)
from rt.skel import segdist
from scipy.optimize import least_squares
best=None
for t0 in(-30,0,30,50):
    for t1 in(-30,0,30):
        x0=np.r_[pri,np.array([t0,t1,10,16,18]),[0,.010,0,0,0]]; q=least_squares(res,x0,max_nfev=60,x_scale=np.r_[np.full(21,10.),[.01,.01,.2,.2,1]],diff_step=1e-3)
        if best is None or q.cost<best.cost: best=q; print(t0,t1,q.cost)
x=best.x; p,d=pose(x); a0,b0=p-d*.07,p+d*.07; print('x',x.round(2)); 
for f in(1,2,3,4,5): print(f,[round((segdist(a1,b1,a0,b0)[0]-rr-rs)*1000,1) for a1,b1,rr in segs(f)])
json.dump(dict(x=x.tolist(),p=(p-w).tolist(),d=d.tolist(),w=w.tolist()),open(ROOT+'/assets/pinch.json','w'))
# picture
V=K.skin(); i=mp.groups(o,'body'); import bmesh; setco(o,V); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); near=set(i[np.linalg.norm(V[i]-(w+fd*.08),axis=1)<.17].tolist()); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in near],context='VERTS'); bm.to_mesh(o.data); bm.free(); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=2; [o.modifiers.remove(m) for m in list(o.modifiers) if m.type=='ARMATURE']; o.parent=None; o.matrix_world=Matrix.Identity(4)
o.data.materials.clear(); o.data.materials.append(material('C',lambda N:N.prin(.42,.45,.4),fog=False)); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons)); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
from rt import nature as nt; nt.tube_mesh('Stem',[(np.array([p-d*.10,p,p+d*.10]),np.array([rs]*3),0)],material('S',lambda N:N.prin(.05,.5),fog=False),sides=12,seg=4)
sc=bpy.context.scene; gpu(); setup_render(sc,1,samples=40); sc.render.resolution_x=640; sc.render.resolution_y=640; world(lambda N,d:.12,lambda N,d:.3,1.); sc.view_settings.view_transform='Standard'; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'; c=Vector(p); area(c+Vector((-.5,-.6,.6)),c,.25,3.5); area(c+Vector((.6,.2,.4)),c,.2,2)
for k,vv in enumerate((fd,-pn,pn,rad)): cam=camera(tuple(c+Vector(vv)*.62),tuple(c),70,fstop=32,focus=.6); cam.rotation_mode='XYZ'; q=(Vector(vv)).to_track_quat('Z','Y'); sc.camera=cam; sc.render.filepath=f'{ROOT}/qa/mp/pinch{k}.png'; bpy.ops.render.render(write_still=True)
