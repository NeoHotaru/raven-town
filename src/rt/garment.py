"""clothes cut from the MPFB body surface, draped with the XPBD solver while the skeleton moves from the rest pose into the final pose"""
from rt.core import *
from rt import mp
from rt.xpbd import Cloth
from scipy.spatial import cKDTree
nz=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def subd(V,F,n):
    if not n: return V,F
    o=mesh('tmp',V,np.asarray(F)); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=n; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); v=np.zeros(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',v); L=np.zeros(len(e.loops),np.int32); e.loops.foreach_get('vertex_index',L); D.objects.remove(o); return v.reshape(-1,3).astype(float),L.reshape(-1,4)
def compact(V,F,*A): u=np.unique(F); r=np.full(len(V),-1); r[u]=np.arange(len(u)); return (V[u],r[F])+tuple(a[u] for a in A)
def normals(V,F):
    n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]) if F.shape[1]==4 else np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for i in range(F.shape[1]): np.add.at(N,F[:,i],n)
    return nz(N)
def cut(V,F,f,snap=True):
    """keep f(V)<0; boundary vertices slide onto f=0"""
    for _ in range(2):
        d=f(V); e=1e-4; g=np.stack([(f(V+np.eye(3)[i]*e)-f(V-np.eye(3)[i]*e))/(2*e) for i in range(3)],1); k=(d<0)[F]; mixed=k.any(1)&~k.all(1); b=np.unique(F[mixed]); near=b[np.abs(d[b])<.6*np.median(np.linalg.norm(V[F[:,0]]-V[F[:,1]],axis=1))*np.linalg.norm(g[b],axis=1)]; V=V.copy(); V[near]-=(d[near]/(np.maximum((g[near]**2).sum(1),.2)))[:,None]*g[near]
    d=f(V); return compact(V,F[(d<2e-4)[F].all(1)])
def lap(V,F,it,w=None,lam=.5):
    E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); E=np.unique(np.sort(E,1),axis=0); c=np.bincount(E.ravel(),minlength=len(V)); w=np.ones(len(V)) if w is None else w
    for _ in range(it):
        S=np.zeros_like(V)
        for a in range(3): S[:,a]=np.bincount(E[:,0],V[E[:,1],a],len(V))+np.bincount(E[:,1],V[E[:,0],a],len(V))
        V=V+(S/np.maximum(c,1)[:,None]-V)*(lam*w)[:,None]
    return V
def rings(F,n):
    """topological distance (in edges) from the open boundary and boundary id mask"""
    E=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1); u,c=np.unique(E,axis=0,return_counts=True); b=u[c==1]; return b
def loops(b):
    """ordered closed loops from boundary edges"""
    nb={}
    for x,y in b: nb.setdefault(x,[]).append(y); nb.setdefault(y,[]).append(x)
    seen=set(); out=[]
    for s in nb:
        if s in seen: continue
        l=[s]; seen.add(s); p=None; c=s
        while True:
            q=[x for x in nb[c] if x not in seen]
            if not q: break
            c=q[0]; seen.add(c); l.append(c)
        out.append(np.array(l))
    return sorted(out,key=len,reverse=True)
def armu(K,S,V,P=None):
    """arc parameter along the arm axis (0 shoulder,1 elbow,2 wrist), radial vector, axis point"""
    R=K.rest; h=lambda b:R[K.ix[b+'.'+S]][:3,3]; A=np.array([h('upperarm01'),h('lowerarm01'),h('wrist')]); best=np.full(len(V),9e9); U=np.zeros(len(V)); Q=np.zeros_like(V)
    for i in(0,1):
        a,b=A[i],A[i+1]; d=b-a; t=((V-a)@d)/(d@d); tt=np.clip(t,-.6 if i==0 else 0,1.3 if i==1 else 1); q=a+tt[:,None]*d; l=np.linalg.norm(V-q,axis=1); m=l<best; best[m]=l[m]; U[m]=i+tt[m]; Q[m]=q[m]
    return U,V-Q,Q
class Body:
    """collision body: part of the posed human, subdivided once, animated through skeleton poses"""
    def __init__(s,o,K,keep,F,sub=1):
        k=np.zeros(len(K.v),bool); k[keep]=True; f=F[k[F].all(1)]; V,f,i=compact(K.v,f,np.arange(len(K.v))); s.v,s.f=subd(V,f,sub); s.W=knnw(K,s.v,only=np.where(k)[0]); s.K=K; ar=[i for i,n in enumerate(K.names) if any(q in n for q in('upperarm','lowerarm','wrist','finger','metacarpal'))]; s.arm=s.W[:,ar].sum(1); s.tag=s.arm<.3
    def pose(s,P): s.p=s.K.skin(s.v,P=P) if False else lbs(s.K,s.v,s.W,P); s.n=normals(s.p,s.f); s.kd=cKDTree(s.p); return s
def knnw(K,v,k=4,only=None):
    idx=np.arange(len(K.v)) if only is None else only; d,i=cKDTree(K.v[idx]).query(v,k=k,workers=-1); w=1/(d+1e-5)**2; w/=w.sum(1,keepdims=True); return np.einsum('ij,ijk->ik',w,K.W[idx][i])
def lbs(K,v,W,P): M=(P@K.inv)[:,:3,:]; T=np.tensordot(W,M,axes=(1,0)); return np.einsum('nij,nj->ni',T[:,:,:3],v)+T[:,:,3]
def poselerp(K,P0,P1,n):
    """joint-space interpolation between two poses (world matrices)"""
    from scipy.spatial.transform import Rotation as Ro, Slerp
    N=len(K.names); loc=lambda P:np.array([np.linalg.inv(P[K.par[i]])@P[i] if K.par[i]>=0 else P[i] for i in range(N)]); A,B=loc(P0),loc(P1); order=sorted(range(N),key=lambda i:(lambda d:d)(depth(K,i))); sl=[Slerp([0,1],Ro.from_matrix(np.stack([ortho(A[i][:3,:3]),ortho(B[i][:3,:3])]))) for i in range(N)]
    for t in n:
        W=np.zeros((N,4,4))
        for i in order:
            m=np.eye(4); m[:3,:3]=sl[i](t).as_matrix(); m[:3,3]=A[i][:3,3]*(1-t)+B[i][:3,3]*t; W[i]=m if K.par[i]<0 else W[K.par[i]]@m
        yield W
def depth(K,i):
    d=0
    while K.par[i]>=0: i=K.par[i]; d+=1
    return d
def ortho(R): u,_,v=np.linalg.svd(R); return u@v
def drape(K,body,X0,F,P1,off,pins=(),W=None,move=26,settle=26,sub=12,mass=.35,stretch=1e-7,bend=4e-3,damp=3.,fric=.5,rest=None,g=(0,0,-9.81),every=3,out=None,P0=None,extra=None,wind=None,seed=0,log=True,ground=None,ctag=None,pair=.011,seq=None):
    """X0 garment in the rest pose (N,3). off (N,) clearance. pins indices follow the skin. returns draped verts"""
    W=knnw(K,X0) if W is None else W; P0=K.rest if P0 is None else P0; C=Cloth(lbs(K,X0,W,P0),F,pins,mass=mass,stretch=stretch,bend=bend,rest=X0 if rest is None else rest,seed=seed); off=np.broadcast_to(off,len(X0)).astype(float); pins=np.asarray(pins,int); st=dict(k=0); O=[]
    path=list(poselerp(K,P0,P1,[smooth(0,1,(i+1)/move) for i in range(move)]))+[P1]*settle; n0=len(path); prev=P0
    if seq is not None: path+=list(seq); out=n0
    for f,P in enumerate(path):
        tg0=lbs(K,X0[pins],W[pins],prev); tg1=lbs(K,X0[pins],W[pins],P); b0=getattr(body,'p',None); new=f<move or f==0 or f>=n0
        if new: body.pose(P)
        if f<move:    # carry the cloth with the body most of the way, the solver adds the rest
            a=lbs(K,X0,W,prev); b=lbs(K,X0,W,P); C.x+=(b-a)*.96
        nn=dict(i=None)
        def col(p,x,t,fr,body=body):
            if st['k']%every==0 or nn['i'] is None: nn['i']=body.kd.query(p,workers=-1)[1]
            st['k']+=1; i=nn['i']; n=body.n[i]; d=((p-body.p[i])*n).sum(1); oo=off if ctag is None else np.where(ctag&body.tag[i],pair,off); m=(d<oo)&(d>-.06); 
            if m.any():
                q=p[m]+n[m]*(oo[m]-d[m])[:,None]; dv=q-x[m]; tan=dv-(dv*n[m]).sum(1)[:,None]*n[m]; p[m]=q-tan*fr
            if extra is not None: p=extra(p,x,t,fr)
            if ground is not None: k=p[:,2]<ground+.004; p[k,2]=ground+.004; p[k,:2]=x[k,:2]+(p[k,:2]-x[k,:2])*.3
            return p
        t0=[0]
        def pf(t,_): t0[0]+=1; a=min(t0[0]/sub,1.); return tg0*(1-a)+tg1*a
        r=C.run(1,fps=24,sub=sub,g=g,collide=col,pinfn=pf if len(pins) else None,damp=damp if f<move+settle*.6 or f>=n0 else damp*2.5,fric=fric,wind=wind); prev=P
        if log and f%12==0: print('drape',f,'vmax %.2f'%np.abs(C.v).max(),flush=True)
        if out is not None and f>=out: O.append(C.x.copy())
    return C.x.copy() if out is None else np.stack(O)
# ---------------------------------------------------------------- cloth materials
def wool(name='Wool',c=(.020,.0195,.019),spacing=.0011,slub=.5,fog=True,sheen=.35,worn=.4,twill=True,rough=.85,bump=.55):
    """coarse hand-woven wool; weave lives in the cut coordinates 'cuv' (metres)"""
    def b(N):
        at=N.new('ShaderNodeAttribute',attribute_name='cuv',attribute_type='GEOMETRY'); p=at.outputs['Vector']; wb=N.vm('ADD',p,N.vm('SCALE',N.vm('SUBTRACT',N.noise(p,90,3,.6,color=True),(.5,.5,.5)),scale=.0016)); s=N.sep(wb); k=2*math.pi/spacing; u=N.mul(s[0],k); v=N.mul(s[1],k)
        warp=N.math('ABSOLUTE',N.math('SINE',N.mul(u,.5))); weft=N.math('ABSOLUTE',N.math('SINE',N.mul(v,.5))); sel=N.math('SINE',N.add(u,v) if twill else N.mul(u,1)); sel=N.mr(sel,-.5,.5,0,1,True); h=N.mixf(sel,N.add(weft,N.mul(N.math('SINE',N.mul(u,6)),.10)),N.add(warp,N.mul(N.math('SINE',N.mul(v,6)),.10)))
        sl=N.noise(N.mapping(p,scale=(30,900,1)),1.,3,.6); sl2=N.noise(N.mapping(p,scale=(900,30,1)),1.,3,.6); h=N.add(h,N.mul(N.add(N.sub(sl,.5),N.sub(sl2,.5)),slub*2.2)); ob=N.noise(p,26,5,.62); pil=N.mr(N.noise(p,420,3,.6),.60,.78,0,1); t=np.array(c)
        a=N.mix(N.mr(ob,.30,.72,0,1),tuple(t*.62),tuple(t*1.5)); a=N.mix(N.mr(h,.0,1.1,.75,0),a,tuple(t*.25)); a=N.mix(N.mul(pil,.45*worn),a,tuple(t*3.2)); a=N.mix(N.mul(N.mr(N.noise(p,7,4),.5,.75,0,1),.35*worn),a,tuple(t*2.4))
        return N.prin(a,rough,.25,normal=N.bump(N.add(h,N.mul(pil,.8)),bump,spacing*.42,N.bump(ob,.25,.004)),sheen=sheen,sheenr=.42)
    return material(name,b,fog=fog)
def silk(name='Ribbon',c=.012,fog=True): return material(name,lambda N:N.prin(c,N.mr(N.noise(N.obj(),300,3),.3,.7,.46,.62),.35,normal=N.bump(N.noise(N.mapping(N.obj(),scale=(1,1,6)),900,2),.12,.0003),sheen=.4,sheenr=.3,aniso=.4),fog=fog)
def voile(name='Voile',c=.018,fog=True,alpha=.72):
    def b(N):
        s=N.sep(N.uv()); g=N.math('MAXIMUM',N.math('ABSOLUTE',N.math('SINE',N.mul(s[0],2600))),N.math('ABSOLUTE',N.math('SINE',N.mul(s[1],2600)))); e=N.mr(s[2],0,1,0,0); return N.prin(c,.7,.3,alpha=N.mr(g,.55,.95,alpha*.55,min(1,alpha*1.25)),sheen=.4,sheenr=.4)
    return material(name,b,fog=fog)
def cloth_obj(name,V,F,cuv,mat,thick=.0011,sub=1):
    o=mesh(name,V,np.asarray(F),mat); attr(o,'cuv',cuv,'FLOAT_VECTOR'); 
    if thick: m=o.modifiers.new('th','SOLIDIFY'); m.thickness=thick; m.offset=-1
    if sub: m=o.modifiers.new('sub','SUBSURF'); m.levels=0; m.render_levels=sub
    return o
def frill(path,nrm,out,h,mat,name,pleat=.0075,amp=.0035,m=6,flare=.0015,seed=0,closed=True,uvk=1.):
    """gathered edging along a closed curve. path (n,3), nrm outward normals, out direction the frill stands (n,3)"""
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([path,path[:1]]),axis=0),axis=1))]; N_=int(L[-1]/pleat*9); s=np.linspace(0,L[-1],N_,endpoint=False); g=lambda A:np.stack([np.interp(s,L,np.r_[A[:,i],A[:1,i]]) for i in range(3)],1); p,n,o=g(path),nz(g(nrm)),nz(g(out)); t=nz(np.gradient(p,axis=0)); ph=s/pleat*2*math.pi; q=np.c_[np.cos(s/L[-1]*2*math.pi)*9,np.sin(s/L[-1]*2*math.pi)*9,0*s+seed]; ph=ph+3.*vnoise(q*1.7); am=amp*(.75+.6*vnoise(q*2.3+5)); V=[];U=[]
    for j in range(m): a=j/(m-1); V.append(p+o*(h*(1+.10*vnoise(q*3+9)))[:,None]*a+n*(flare*a+np.sin(ph)*am*a**.75)[:,None]+t*(np.cos(ph)*am*.55*a**.75)[:,None]); U.append(np.c_[s*1.8,0*s+h*a])
    o=mesh(name,np.vstack(V),grid_faces(m,N_,wrapv=True),mat,uv=np.vstack(U)); q=o.modifiers.new('s','SUBSURF'); q.levels=0; q.render_levels=1; return o
def binding(path,nrm,w,th,mat,name):
    """flat ribbon / piping along a closed curve"""
    n=len(path); t=nz(np.roll(path,-1,0)-np.roll(path,1,0)); nn=nz(nrm-(nrm*t).sum(1)[:,None]*t); b=np.cross(t,nn); V=[]; pr=[(-1,0),(-.8,.8),(-.3,1.),(.3,1.),(.8,.8),(1,0),(.8,-.5),(-.8,-.5)]
    for x,y in pr: V.append(path+b*(x*w/2)+nn*(y*th))
    return mesh(name,np.vstack(V),grid_faces(len(pr),n,wrapu=True,wrapv=True),mat)
def fuzzcloth(o,n,rng,mat,L=(.0008,.0026),r=.0000085,mask=None):
    """stray wool fibres on a cloth object"""
    from rt import hair
    sf=hair.Surf(o); p,nr,_=sf.sample(n,np.ones(len(sf.p),bool) if mask is None else mask(sf.p),rng); k=5; T=np.linspace(0,1,k)[None,:,None]; le=rng.uniform(*L,n)[:,None,None]; d=hair.nz(nr+rng.normal(0,.55,(n,3))); C=p[:,None]+le*T*d[:,None]+le*.35*T**2*hair.nz(rng.normal(size=(n,1,3)))*np.sin(T*3); return hair.curves(o.name+'Fuzz',C,np.full(k,r),mat)
