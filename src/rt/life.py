"""living motion for a solved still figure. Every mesh and strand goes through one smooth space warp (breath, head turn about the neck, drift of the hands), so nothing can intersect that did not before.
Lid states are stored as point offsets (d1 half way, d2 full) next to the warp."""
from rt.core import *
from rt import mp
def s01(a,b,x): t=min(max((x-a)/(b-a),0.),1.); return t*t*(3-2*t)
class Life:
    """fn(f) -> dict(breath, pitch, yaw, roll (deg), hand=(x,y,z) m, lid 0..1)"""
    def __init__(s,fn,F,piv,zr=(1.315,1.395),name='Life'):
        s.fn,s.F,s.piv,s.zr=fn,F,np.array(piv,float),zr; g=D.node_groups.new(name,'GeometryNodeTree'); s.g=g; g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=NT(g); I=N.new('NodeGroupInput'); O=N.new('NodeGroupOutput'); L=g.links.new
        val={k:N.new('ShaderNodeValue') for k in('breath','pitch','yaw','roll','hx','hy','hz','l1','l2')}; v={k:n.outputs[0] for k,n in val.items()}
        for k,n in val.items(): n.label=k
        P=N.new('GeometryNodeInputPosition').outputs[0]
        def named(nm): n=N.new('GeometryNodeInputNamedAttribute'); n.data_type='FLOAT_VECTOR'; n.inputs[0].default_value=nm; return n.outputs[0]
        p0=N.vm('ADD',P,N.vm('ADD',N.vm('SCALE',named('d1'),scale=v['l1']),N.vm('SCALE',named('d2'),scale=v['l2'])))
        so=N.new('GeometryNodeSelfObject'); oi=N.new('GeometryNodeObjectInfo'); oi.transform_space='ORIGINAL'; L(so.outputs[0],oi.inputs[0]); M=oi.outputs['Transform']; inv=N.new('FunctionNodeInvertMatrix'); L(M,inv.inputs[0])
        def tp(p,m): n=N.new('FunctionNodeTransformPoint'); N.put(n.inputs[0],p); L(m,n.inputs[1]); return n.outputs[0]
        W=tp(p0,M); x,y,z=N.sep(W); sm=lambda q,a,b:s._mr(N,q,a,b)
        h=sm(z,*zr); rot=N.new('ShaderNodeVectorRotate',rotation_type='EULER_XYZ'); N.put(rot.inputs['Vector'],W); rot.inputs['Center'].default_value=tuple(s.piv); N.put(rot.inputs['Rotation'],N.vm('SCALE',N.comb(v['pitch'],v['roll'],v['yaw']),scale=h)); Q=rot.outputs[0]
        up=sm(z,1.0,1.2); fr=N.mul(N.mul(sm(z,1.0,1.12),N.sub(1.,sm(z,1.30,1.42))),N.sub(1.,sm(y,-.06,.06))); hd=N.mul(N.sub(1.,sm(y,-.20,-.12)),N.sub(1.,sm(z,1.31,1.37)))
        d=N.comb(N.mul(v['hx'],hd),N.add(N.mul(N.mul(v['breath'],fr),-.0042),N.mul(v['hy'],hd)),N.add(N.mul(N.mul(v['breath'],up),.0026),N.mul(v['hz'],hd))); R=tp(N.vm('ADD',Q,d),inv.outputs[0])
        sp=N.new('GeometryNodeSetPosition'); L(I.outputs[0],sp.inputs['Geometry']); N.put(sp.inputs['Position'],R); L(sp.outputs[0],O.inputs[0])
        for f in range(0,F+2):
            q=fn(f); u=q.get('lid',0.); hx=q.get('hand',(0,0,0)); vals=dict(breath=q.get('breath',0.),pitch=math.radians(q.get('pitch',0)),yaw=math.radians(q.get('yaw',0)),roll=math.radians(q.get('roll',0)),hx=hx[0],hy=hx[1],hz=hx[2],l1=4*u*(1-u),l2=u*(2*u-1))
            for k,n in val.items(): n.outputs[0].default_value=vals[k]; n.outputs[0].keyframe_insert('default_value',frame=f)
    def _mr(s,N,q,a,b): n=N.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; N.put(n.inputs[0],q); n.inputs[1].default_value=a; n.inputs[2].default_value=b; n.inputs[3].default_value=0.; n.inputs[4].default_value=1.; return n.outputs[0]
    def apply(s,objs):
        for o in objs:
            m=o.modifiers.new('Life','NODES'); m.node_group=s.g
            if len(o.modifiers)>1: o.modifiers.move(len(o.modifiers)-1,0)
    def head(s,f):
        """rigid matrix of everything above the neck at frame f"""
        q=s.fn(f); R=Euler([math.radians(q.get(k,0)) for k in('pitch','roll','yaw')],'XYZ').to_matrix().to_4x4(); return Matrix.Translation((0,0,.0026*q.get('breath',0.)))@Matrix.Translation(Vector(s.piv))@R@Matrix.Translation(-Vector(s.piv))
    def point(s,p,f):
        """numpy twin of the warp"""
        q=s.fn(f); p=np.asarray(p,float); h=s01(*s.zr,p[2]); a=[math.radians(q.get(k,0))*h for k in('pitch','roll','yaw')]; w=np.array(Euler(a,'XYZ').to_matrix())@(p-s.piv)+s.piv; hd=(1-s01(-.20,-.12,p[1]))*(1-s01(1.31,1.37,p[2])); fr=s01(1.,1.12,p[2])*(1-s01(1.30,1.42,p[2]))*(1-s01(-.06,.06,p[1])); b=q.get('breath',0.); hx=q.get('hand',(0,0,0)); return w+np.array([hx[0]*hd,-.0042*b*fr+hx[1]*hd,.0026*b*s01(1.,1.2,p[2])+hx[2]*hd])
def lidstates(o,K,V,skinob,used,strands,wets,lids,full=(24.,-3.)):
    """write d1 (half) and d2 (full) offsets. strands: hair-curve objects, wets: small meshes on the lid rim"""
    P0=K.P.copy(); P=[]
    for k in(.5,1.): K.P=P0.copy(); lids(K,full[0]*k,full[1]*k); P.append(K.P.copy())
    K.P=P0; b=mp.groups(o,'body'); from scipy.spatial import cKDTree; kd=cKDTree(V[b]); ec=np.array([V[mp.groups(o,f'helper-{c}-eye')].mean(0) for c in'lr'])
    def put(a,nm,d): q=a.get(nm) or a.new(nm,'FLOAT_VECTOR','POINT'); q.data.foreach_set('vector',d.astype(np.float32).ravel())
    for nm,Pk in zip(('d1','d2'),P): put(skinob.data.attributes,nm,(K.skin(P=Pk)-V)[used])
    def blend(W,Pk): return np.tensordot(W,(Pk@K.inv),axes=(1,0))
    def moved(root,pts):     # root (n,3) decides the weights, pts (n,k,3)
        d,i=kd.query(root,k=4,workers=-1); w=1/(d+1e-5)**2; w/=w.sum(1,keepdims=True); W=np.einsum('ij,ijk->ik',w,K.W[b][i]); T0=np.linalg.inv(blend(W,P0)); q=np.einsum('nij,nkj->nki',T0[:,:3,:3],pts)+T0[:,None,:3,3]; out=[]
        for Pk in P: T=blend(W,Pk); out.append(np.einsum('nij,nkj->nki',T[:,:3,:3],q)+T[:,None,:3,3]-pts)
        return out
    for h in strands:
        a=h.data.attributes; n=len(h.data.points); p=np.zeros(n*3,np.float32); a['position'].data.foreach_get('vector',p); m=len(h.data.curves); p=p.reshape(m,n//m,3).astype(float); 
        if 'root' in h:      # lashes follow the very vertices they grow from
            from rt import lids as ld
            T0=np.linalg.inv(ld.carry(K,h,P0)); q=np.einsum('nij,nkj->nki',T0[:,:3,:3],p)+T0[:,None,:3,3]
            for nm,Pk in zip(('d1','d2'),P): T=ld.carry(K,h,Pk); put(a,nm,np.einsum('nij,nkj->nki',T[:,:3,:3],q)+T[:,None,:3,3]-p)
            continue
        near=np.min(np.linalg.norm(p[:,0][:,None]-ec[None],axis=2),1)<.045; D_=[np.zeros_like(p),np.zeros_like(p)]
        if near.any(): q=moved(p[near][:,0],p[near]); D_[0][near],D_[1][near]=q
        put(a,'d1',D_[0]); put(a,'d2',D_[1])
    for h in wets: p=co(h); q=moved(p,p[:,None]); put(h.data.attributes,'d1',q[0][:,0]); put(h.data.attributes,'d2',q[1][:,0])
def lookat(e,f_,q): e.rotation_mode='QUATERNION'; e.rotation_quaternion=q; e.keyframe_insert('rotation_quaternion',frame=f_); e.keyframe_insert('location',frame=f_)
