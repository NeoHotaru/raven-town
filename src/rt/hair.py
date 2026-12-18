"""strand hair: Blender Hair Curves + Principled Hair BSDF, grown from the MPFB scalp / lid margins / skin"""
from rt.core import *
from rt import mp
from scipy.spatial import cKDTree
def getat(m,q,n):
    r=m.attributes.get(q); a=np.zeros(n,np.float32)
    if r is not None: r.data.foreach_get('value',a)
    return a
class Surf:
    """dense posed surface with normals; vectorised signed distance"""
    def __init__(s,objs,at=()):
        s.a={k:[] for k in at}; dg=bpy.context.evaluated_depsgraph_get(); P=[];N=[];R=[];F=[];n0=0
        for o in (objs if isinstance(objs,(list,tuple)) else [objs]):
            e=o.evaluated_get(dg); m=e.to_mesh(); n=len(m.vertices); a=np.zeros(n*3,np.float32); m.vertices.foreach_get('co',a); P.append(a.reshape(-1,3).astype(float)); a=np.zeros(n*3,np.float32); m.vertex_normals.foreach_get('vector',a); N.append(a.reshape(-1,3).astype(float)); r=m.attributes.get('rest'); a=np.zeros(n*3,np.float32)
            if r is not None: r.data.foreach_get('vector',a)
            R.append(a.reshape(-1,3).astype(float)); [s.a[q].append(getat(m,q,n)) for q in at]; m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',t); F.append(t.reshape(-1,3)+n0); n0+=n; e.to_mesh_clear()
        s.p=np.concatenate(P); s.n=np.concatenate(N); s.r=np.concatenate(R); s.f=np.concatenate(F); s.kd=cKDTree(s.p); s.a={k:np.concatenate(v) for k,v in s.a.items()}
    def sd(s,q,k=4):
        d,i=s.kd.query(q,k=k,workers=-1); w=1/(d+1e-5)**2; w/=w.sum(1,keepdims=True); n=(s.n[i]*w[...,None]).sum(1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; return (((q[:,None]-s.p[i])*s.n[i]).sum(2)*w).sum(1),n,i[:,0]
    def push(s,q,off):
        d,n,_=s.sd(q); m=d<off; off=np.broadcast_to(off,d.shape); q[m]+=n[m]*(off[m]-d[m])[:,None]; return q
    def sample(s,n,mask,rng,dens=None):
        """area-uniform points on triangles whose three verts satisfy mask -> pos,normal,rest"""
        t=s.f[mask[s.f].all(1)]; a,b,c=s.p[t[:,0]],s.p[t[:,1]],s.p[t[:,2]]; A=np.linalg.norm(np.cross(b-a,c-a),axis=1); 
        if dens is not None: A=A*dens[t].mean(1)
        i=rng.choice(len(t),n,p=A/A.sum()); u=rng.random((n,2)); m=u.sum(1)>1; u[m]=1-u[m]; w=np.c_[1-u.sum(1),u][:,:,None]; T=t[i]; g=lambda x:(x[T]*w).sum(1); nn=g(s.n); return g(s.p),nn/np.linalg.norm(nn,axis=1)[:,None],g(s.r)
def curves(name,P,rad,mat,extra={}):
    """P (n,k,3) strands, rad (n,k) or (k,) radii in metres"""
    n,k,_=P.shape; h=D.hair_curves.new(name); h.add_curves([k]*n); h.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel()); r=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); r.data.foreach_set('value',np.broadcast_to(rad,(n,k)).astype(np.float32).ravel())
    for q,v in extra.items(): a=h.attributes.new(q,'FLOAT','CURVE'); a.data.foreach_set('value',np.asarray(v,np.float32))
    o=link(D.objects.new(name,h)); h.materials.append(mat); return o
def hairmat(name='Hair',col=(.012,.0105,.0100),rough=.24,radial=.34,coat=.12,var=.45,fog=True,grey=0.):
    def b(N):
        x=N.new('ShaderNodeBsdfHairPrincipled'); x.parametrization='COLOR'
        try: x.model='CHIANG'
        except Exception: pass
        I=N.new('ShaderNodeHairInfo').outputs; rn=I['Random']; c=N.mix(rn,tuple(np.array(col)*(1-var)),tuple(np.array(col)*(1+var)))
        if grey: c=N.mix(N.math('LESS_THAN',N.math('FRACT',N.mul(rn,17.3)),grey),c,(.42,.41,.40))
        for k,v in {'Color':c,'Roughness':rough,'Radial Roughness':radial,'Coat':coat,'IOR':1.55,'Offset':math.radians(2.5),'Random Roughness':.25,'Random':rn}.items():
            if k in x.inputs: N.put(x.inputs[k],v)
        return x.outputs[0]
    m=material(name,b,fog=fog); return m
nz=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def wob(rng,n,k,freq=(1.,3.),amp=1.):
    """smooth random lateral offset (n,k,3), three sines per strand"""
    t=np.linspace(0,1,k)[None,:,None]; o=0
    for i in range(3): f=rng.uniform(*freq,(n,1,1))*(1+i*.9); o=o+nz(rng.normal(size=(n,1,3)))*np.sin(2*math.pi*(f*t+rng.random((n,1,1))))/(1+i)
    return o*amp
def taper(k,r,root=1.,tip=.15,p=3.): t=np.linspace(0,1,k); return r*(root*(1-t**p)+tip*t**p)
# ---------------------------------------------------------------- face
def lashes(sf,c0,R,ax,sg,mat,rng,up=(.0066,.0092),lo=(.0022,.0036),n=(190,70)):
    """lashes along the posed lid margins. sf skin surface, c0 rest eye centre, ax=(right,up,forward) of the posed head, sg +1 left eye"""
    from rt import eyes
    P,Q,t=eyes.margin_rest(sf,c0,R,144); NQ=sf.sd(Q,12)[1]
    for _ in range(6): NQ=nz(.5*NQ+.25*(np.roll(NQ,1,0)+np.roll(NQ,-1,0)))
    rt,u,fw=ax; S=[]; rr=[]; k=9; T=np.linspace(0,1,k); inn=-sg*rt
    for top,nn,L in((1,n[0],up),(0,n[1],lo)):
        a=np.where(np.sin(t)>.10 if top else np.sin(t)<-.15)[0]; E=P*.35+Q*.65; m=E[a].mean(0); hw=np.abs((E[a]-m)@rt).max()
        for q in range(nn):
            g=((q//3+.5+rng.normal(0,.16))/(nn/3) if top else rng.random()); g=np.clip(g,0.02,.98); x=a[0]+g*(len(a)-1); i=int(x); fr=x-i; j=min(i+1,len(t)-1); w=rng.uniform(.35,.85); w=w if top else w*.40+.05; p=(P[i]*(1-w)+Q[i]*w)*(1-fr)+(P[j]*(1-w)+Q[j]*w)*fr; lat=((p-m)@inn)/hw
            if lat>.86: continue
            le=rng.uniform(*L)*(1-.55*np.clip(lat+.1,0,1)**1.2)*(.92 if lat<-.85 else 1); sd=rt*(-sg*lat*(1.25 if lat<0 else .38)+rng.normal(0,.09))
            nq=NQ[i]; h=nz(nq*.70+fw*.42+sd*(1.15 if lat<0 else .60)+u*-.16) if top else nz(fw*.85+sd+u*-.40); e=nz(u*(1. if top else -.5)+fw*.40+sd*.4); C=p[None]+le*(T[:,None]*h[None]*.95+(T[:,None]**2.1)*e[None]*(.74 if top else .12)); C+=rng.normal(0,.0003,3)[None]*T[:,None]**1.5; C[2:]=sf.push(C[2:].copy(),.00035) if top else C[2:]; S.append(C); rr.append(.000062 if top else .000034)
    S=np.array(S); return curves('Lashes',S,np.array(rr)[:,None]*taper(k,1.,1.,.10,1.5)[None],mat)
def brow(surf,A,rng,mat,n=420,wid=.0034,lmin=.0065,lmax=.0105,thick=.000036,arch=1.):
    """A: polyline (m,3) inner->outer end in world near the skin; hairs lie on the skin"""
    A=np.asarray(A); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; L/=L[-1]; u=rng.random(n)**.92; tl=(u>.74)&(rng.random(n)<.62); u[tl]=rng.uniform(.12,.72,tl.sum()); u=np.where(u>.93,rng.uniform(.5,.93,n),u); p=np.stack([np.interp(u,L,A[:,i]) for i in range(3)],1); T=nz(np.gradient(A,axis=0)); tg=nz(np.stack([np.interp(u,L,T[:,i]) for i in range(3)],1)); _,nr,_=surf.sd(p); up=nz(np.cross(nr,tg)); up*=np.sign(up[:,2:3]); w=wid*np.interp(u,[0,.12,.45,.75,1],[.75,1.,1.05,.75,.18]); o=rng.normal(0,.40,n); bad=np.abs(o)>1; o[bad]=rng.uniform(-.6,.6,bad.sum()); p=p+up*(o*w)[:,None]; d,nr,_=surf.sd(p); p=p-nr*(d+.0002)[:,None]
    k_=rng.random(n)<np.interp(u,[0,.10,.22],[.45,.75,1.]); an=np.interp(u,[0,.15,.5,1],[1.20,.72,.36,.05])-o*.35*arch+rng.normal(0,.13,n); di=nz(tg*np.cos(an)[:,None]+up*np.sin(an)[:,None]); le=np.where(k_,1.,.55)*rng.uniform(lmin,lmax,n)*np.interp(u,[0,.2,.8,1],[.8,1,.95,.7]); k=8; C=np.zeros((n,k,3)); C[:,0]=p; q=p.copy(); bend=nz(tg)
    for i in range(1,k):
        di=nz(di+bend*.06+nr*(.16 if i<3 else -.10)); q=q+di*(le/(k-1))[:,None]; dd,nr,_=surf.sd(q); m=dd<.00025; q[m]+=nr[m]*(.00025-dd[m])[:,None]; C[:,i]=q
    return curves('Brow',C,taper(k,thick,1.,.2,2.),mat)
def fuzz(surf,mask,n,rng,mat,L=(.0016,.0034),flow=(0,-.1,-1.),r=.000011,dens=None):
    p,nr,_=surf.sample(n,mask,rng,dens); g=np.asarray(flow,float)[None]; t=nz(g-nr*(nr@g[0])[:,None]+rng.normal(0,.25,(n,3))); le=rng.uniform(*L,n); k=4; T=np.linspace(0,1,k)[None,:,None]; C=p[:,None]+le[:,None,None]*(T*nr[:,None]*.55+T**1.6*t[:,None]*.8); return curves('Fuzz',C,taper(k,r,1.,.3),mat)
# ---------------------------------------------------------------- long hair
def drape(surf,p,n,flow,L,steps,off,grav=.22,flowk=.16,keep=.30,side=None,bias=None,G=(0,0,-1.)):
    """gravity streamlines over the collision surface. p roots, n normals, flow(p)-> comb direction, L (m,) lengths, off (m,) layer offset"""
    m=len(p); C=np.zeros((m,steps,3)); C[:,0]=p; q=p.copy(); ds=(L/(steps-1))[:,None]; f=flow(p); d=nz(n*.55+f); s=0*L; G=np.asarray(G,float)
    for i in range(1,steps):
        s=s+ds[:,0]; kf=np.exp(-s/flowk)[:,None]; w=nz(f*kf+G[None]*(1-kf)+(0 if bias is None else bias(q,s) if callable(bias) else bias*(smooth(.06,.16,s)*smooth(.40,.24,s))[:,None]))
        dd,nr,_=surf.sd(q); on=smooth(.03,.004,dd-off)[:,None]; w=w-nr*np.minimum((w*nr).sum(1),0)[:,None]*on; al=1-(1-keep)**(ds/.010); d=nz(d*(1-al)+nz(w)*al); q=q+d*ds; o=off*smooth(0,.02,s)+.0006; dd,nr,_=surf.sd(q); k=dd<o; q[k]+=nr[k]*(o[k]-dd[k])[:,None]; d=nz(q-C[:,i-1]); q=C[:,i-1]+d*ds; C[:,i]=q
    return C
def smoothc(C,it=3,fix=1):
    for _ in range(it): C[:,fix:-1]=.5*C[:,fix:-1]+.25*(C[:,fix-1:-2]+C[:,fix+1:])
    return C
def children(G,gr,r,n,rng,grp_g=None,grp=None,k=3,spread=1.):
    """interpolate guides G (g,s,3) rooted at gr (rest space) to roots r (rest), world root n"""
    out=np.zeros((len(r),G.shape[1],3)); rel=G-G[:,:1]
    for q in (np.unique(grp) if grp is not None else [None]):
        gi=np.arange(len(G)) if q is None else np.where(grp_g==q)[0]; ci=np.arange(len(r)) if q is None else np.where(grp==q)[0]; kk=min(k,len(gi)); d,i=cKDTree(gr[gi]).query(r[ci],k=kk,workers=-1); d=d.reshape(len(ci),kk); i=i.reshape(len(ci),kk); w=1/(d+.0012)**2; w/=w.sum(1,keepdims=True); out[ci]=n[ci][:,None]+np.einsum('ij,ijkl->ikl',w,rel[gi][i])
    return out
def clump(C,roots,ncl,rng,amt=.75,shape=.8,start=.0,grp=None):
    """pull strands toward their lock's centre strand, growing to the tip"""
    n,k,_=C.shape; ci=rng.choice(n,ncl,replace=False); X=roots if grp is None else np.c_[roots,grp*10.]; _,i=cKDTree(X[ci]).query(X,workers=-1); t=np.clip((np.linspace(0,1,k)-start)/(1-start),0,1)**shape; a=amt*rng.uniform(.55,1.1,ncl)[i]; return C+(C[ci][i]-C)*(np.clip(a,0,.97)[:,None]*t[None])[...,None],i
