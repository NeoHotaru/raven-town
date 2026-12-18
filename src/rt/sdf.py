"""tiny numpy SDF sculpting kit: smooth-union primitives into a grid, mesh with marching cubes"""
import numpy as np
from rt.core import *
from skimage import measure
from scipy import ndimage
class Sculpt:
    def __init__(s,lo,hi,vox):
        s.lo=np.array(lo,float); s.hi=np.array(hi,float); s.v=vox
        s.n=np.ceil((s.hi-s.lo)/vox).astype(int)+1; s.d=np.full(s.n,9.,dtype=np.float32)
    def _sub(s,lo,hi,pad):
        a=np.clip(np.floor((np.asarray(lo)-pad-s.lo)/s.v).astype(int),0,s.n-1); b=np.clip(np.ceil((np.asarray(hi)+pad-s.lo)/s.v).astype(int)+1,1,s.n)
        if (b<=a).any(): return None,None
        sl=tuple(slice(a[i],b[i]) for i in range(3))
        ax=[(s.lo[i]+np.arange(a[i],b[i])*s.v).astype(np.float32) for i in range(3)]
        return sl,np.meshgrid(*ax,indexing='ij')
    def _comb(s,sl,d,k,op):
        o=s.d[sl]
        if op=='add':
            if k<=0: r=np.minimum(o,d)
            else: h=np.maximum(k-np.abs(o-d),0)/k; r=np.minimum(o,d)-h*h*k*.25
        elif op=='cut':
            d=-d
            if k<=0: r=np.maximum(o,d)
            else: h=np.maximum(k-np.abs(o-d),0)/k; r=np.maximum(o,d)+h*h*k*.25
        elif op=='inter':
            h=np.maximum(k-np.abs(o-d),0)/max(k,1e-9); r=np.maximum(o,d)+h*h*k*.25
        s.d[sl]=r
    def cone(s,a,b,r1,r2,k=.0,op='add',flat=None):
        """round cone a->b. flat=(axis vector, factor): squash distances along axis (factor<1 thinner)"""
        a=np.array(a,float); b=np.array(b,float); R=max(r1,r2)
        sl,X=s._sub(np.minimum(a,b)-R,np.maximum(a,b)+R,k+2*s.v)
        if sl is None: return s
        p=[X[i]-a[i] for i in range(3)]; ba=b-a; 
        if flat is not None:
            n=np.array(flat[0],float); n/=np.linalg.norm(n); f=flat[1]
            dn=sum(p[i]*n[i] for i in range(3)); tt=np.clip(sum(p[i]*ba[i] for i in range(3))/max(ba@ba,1e-12),0,1); dn=dn-tt*(ba@n); p=[p[i]+n[i]*dn*(1/f-1) for i in range(3)]
        l2=max(ba@ba,1e-12); t=np.clip(sum(p[i]*ba[i] for i in range(3))/l2,0,1)
        d=np.sqrt(sum((p[i]-t*ba[i])**2 for i in range(3)))-(r1+(r2-r1)*t)
        if flat is not None and flat[1]<1: d=d*flat[1]**.5
        s._comb(sl,d,k,op); return s
    def chain(s,pts,rad,k=.0,op='add',flat=None,n=None):
        pts=np.asarray(pts,float); rad=np.asarray(rad,float)
        if n: q=catmull(np.c_[pts,rad],n); pts,rad=q[:,:3],q[:,3]
        # union of the chain first (no bulges), then blend once
        R=rad.max(); sl,X=s._sub(pts.min(0)-R,pts.max(0)+R,k+2*s.v)
        if sl is None: return s
        D0=None
        for a,b,r1,r2 in zip(pts[:-1],pts[1:],rad[:-1],rad[1:]):
            p=[X[i]-a[i] for i in range(3)]; ba=b-a
            if flat is not None:
                nn=np.array(flat[0],float); nn/=np.linalg.norm(nn); dn=sum(p[i]*nn[i] for i in range(3)); p=[p[i]+nn[i]*dn*(1/flat[1]-1) for i in range(3)]
                ba=ba+nn*(ba@nn)*(1/flat[1]-1)
            t=np.clip(sum(p[i]*ba[i] for i in range(3))/max(ba@ba,1e-12),0,1)
            d=np.sqrt(sum((p[i]-t*ba[i])**2 for i in range(3)))-(r1+(r2-r1)*t); D0=d if D0 is None else np.minimum(D0,d)
        if flat is not None and flat[1]<1: D0=D0*flat[1]**.5
        s._comb(sl,D0,k,op); return s
    def ell(s,c,r,k=.0,op='add',rot=None,p=2):
        c=np.array(c,float); r=np.array(r,float); R=r.max()
        ext=r if rot is None else np.full(3,R)
        sl,X=s._sub(c-ext,c+ext,k+2*s.v)
        if sl is None: return s
        q=[X[i]-c[i] for i in range(3)]
        if rot is not None:
            M=np.array(Euler(rot).to_matrix()).T if len(np.shape(rot))==1 else np.asarray(rot).T
            q=[sum(M[i,j]*q[j] for j in range(3)) for i in range(3)]
        if p==2:
            k0=np.sqrt(sum((q[i]/r[i])**2 for i in range(3))); k1=np.sqrt(sum((q[i]/r[i]**2)**2 for i in range(3))); d=k0*(k0-1)/np.maximum(k1,1e-9)
        else:
            k0=sum(np.abs(q[i]/r[i])**p for i in range(3))**(1/p); d=(k0-1)*r.min()
        s._comb(sl,d.astype(np.float32),k,op); return s
    def box(s,c,h,rd=.0,k=.0,op='add',rot=None):
        c=np.array(c,float); h=np.array(h,float); R=np.linalg.norm(h)+rd
        sl,X=s._sub(c-R,c+R,k+2*s.v)
        if sl is None: return s
        q=[X[i]-c[i] for i in range(3)]
        if rot is not None:
            M=np.array(Euler(rot).to_matrix()).T; q=[sum(M[i,j]*q[j] for j in range(3)) for i in range(3)]
        q=[np.abs(q[i])-h[i]+rd for i in range(3)]
        d=np.sqrt(sum(np.maximum(x,0)**2 for x in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-rd
        s._comb(sl,d.astype(np.float32),k,op); return s
    def field(s,fn,op='add',k=0): # fn(X,Y,Z)->d on whole grid
        sl,X=s._sub(s.lo,s.hi,0); s._comb(sl,fn(*X).astype(np.float32),k,op); return s
    def warp(s,fn,band=.05):
        """add displacement fn(points Nx3)->N to the SDF near the surface"""
        m=np.abs(s.d)<band; i=np.argwhere(m); s.d[m]+=fn(s.lo+i*s.v).astype(np.float32); return s
    def blur(s,sig): s.d=ndimage.gaussian_filter(s.d,sig/s.v); return s
    def mirror(s,axis=0): s.d=np.minimum(s.d,np.flip(s.d,axis)); return s
    def mesh(s,name,mat=None,keep=1,smooth_iter=0,linkit=True,level=0.):
        v,f,n,_=measure.marching_cubes(np.pad(s.d,1,constant_values=9.),level,spacing=(s.v,)*3); v=v+s.lo-s.v
        f=f[:,::-1]
        if keep:
            from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
            e=np.vstack([f[:,[0,1]],f[:,[1,2]]]); m=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2); nc,lab=connected_components(m,False)
            if nc>keep:
                big=np.argsort(-np.bincount(lab))[:keep]; ok=np.isin(lab,big); f=f[ok[f[:,0]]]; r=np.cumsum(ok)-1; v=v[ok]; f=r[f]
        o=mesh(name,v,f.copy(),mat,linkit=linkit)
        if smooth_iter:
            m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=smooth_iter
        return o
def apply_mods(o):
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    o.modifiers.clear(); old=o.data; o.data=me; D.meshes.remove(old); return o
def decimate(o,ratio):
    m=o.modifiers.new('d','DECIMATE'); m.ratio=ratio; return apply_mods(o)
