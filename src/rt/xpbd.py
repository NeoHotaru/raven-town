"""small-step XPBD cloth with per-face aerodynamics and capsule / sdf collision (numpy)"""
import numpy as np
from rt.core import vnoise, fbm
class Cloth:
    def __init__(s,X,F,pins=(),mass=.25,stretch=1e-7,bend=2e-3,rest=None,seed=0):
        """X (N,3); F quads or tris (list/array)"""
        s.x=np.array(X,float); s.p0=s.x.copy(); s.v=np.zeros_like(s.x); R=s.x if rest is None else np.asarray(rest,float); F=[tuple(f) for f in F]
        T=[]; E={}; 
        for f in F:
            if len(f)==4: T+=[(f[0],f[1],f[2]),(f[0],f[2],f[3])]
            else: T.append(f)
        s.T=np.array(T); ed={}
        for f in F:
            for i in range(len(f)): a,b=f[i],f[(i+1)%len(f)]; E[(min(a,b),max(a,b))]=stretch
            if len(f)==4: E[(min(f[0],f[2]),max(f[0],f[2]))]=stretch*40; E[(min(f[1],f[3]),max(f[1],f[3]))]=stretch*40
        # bending: distance between opposite vertices of neighbouring tris
        for t in T:
            for i in range(3): ed.setdefault((min(t[i],t[(i+1)%3]),max(t[i],t[(i+1)%3])),[]).append(t[(i+2)%3])
        for k,o in ed.items():
            if len(o)==2 and o[0]!=o[1]: q=(min(o),max(o)); E.setdefault(q,bend)
        # skip-one bending on quad strips: vertices two edges apart
        nb={}
        for f in F:
            for i in range(len(f)): nb.setdefault(f[i],set()).update((f[(i+1)%len(f)],f[i-1]))
        for c,n in nb.items():
            n=list(n)
            for i in range(len(n)):
                for j in range(i+1,len(n)):
                    d1=R[n[i]]-R[c]; d2=R[n[j]]-R[c]
                    if d1@d2< -.8*np.linalg.norm(d1)*np.linalg.norm(d2): E.setdefault((min(n[i],n[j]),max(n[i],n[j])),bend)
        I=np.array(list(E.keys())); al=np.array(list(E.values())); L=np.linalg.norm(R[I[:,0]]-R[I[:,1]],axis=1)
        # greedy colouring
        rng=np.random.default_rng(seed); order=rng.permutation(len(I)); used=[set() for _ in range(len(s.x))]; col=np.zeros(len(I),int)
        for q in order:
            a,b=I[q]; c=0; ua,ub=used[a],used[b]
            while c in ua or c in ub: c+=1
            ua.add(c); ub.add(c); col[q]=c
        s.batches=[(I[col==c,0],I[col==c,1],L[col==c],al[col==c]) for c in range(col.max()+1)]
        a=np.linalg.norm(np.cross(R[s.T[:,1]]-R[s.T[:,0]],R[s.T[:,2]]-R[s.T[:,0]]),axis=1)/2; m=np.zeros(len(s.x)); 
        for i in range(3): np.add.at(m,s.T[:,i],a*mass/3)
        s.m=np.maximum(m,1e-7); s.w=1/s.m; s.pins=np.array(list(pins),int); 
        if len(s.pins): s.w[s.pins]=0
        s.area=a
    def run(s,frames,fps=24,sub=14,g=(0,0,-9.81),wind=None,drag=1.0,collide=None,pinfn=None,damp=.6,fric=.4,out_from=0,rho=1.2,cb=None):
        dt=1/fps/sub; g=np.array(g,float); O=[]; tri=s.T; N=len(s.x); t=0
        for f in range(frames):
            if wind is not None: 
                Wv=wind(s.x,f/fps)
            for k in range(sub):
                t=(f+k/sub)/fps; x=s.x; v=s.v; fo=np.zeros((N,3))
                if wind is not None:
                    a,b,c=x[tri[:,0]],x[tri[:,1]],x[tri[:,2]]; n=np.cross(b-a,c-a); ln=np.linalg.norm(n,axis=1)+1e-12; n/=ln[:,None]; rel=(Wv[tri[:,0]]+Wv[tri[:,1]]+Wv[tri[:,2]])/3-(v[tri[:,0]]+v[tri[:,1]]+v[tri[:,2]])/3
                    vn=(rel*n).sum(1); sp=np.linalg.norm(rel,axis=1); fn=(.5*rho*drag*ln/2*vn*sp)[:,None]*n+(.5*rho*.03*ln/2*sp)[:,None]*rel
                    for i in range(3):
                        for ax in range(3): fo[:,ax]+=np.bincount(tri[:,i],fn[:,ax]/3,N)
                v=v+dt*(g+fo*np.minimum(1/s.m,1e5)[:,None])*(s.w>0)[:,None]; v*=max(0,1-damp*dt); p=x+dt*v
                if pinfn is not None and len(s.pins): p[s.pins]=pinfn(t,s.p0[s.pins])
                elif len(s.pins): p[s.pins]=s.p0[s.pins]
                for a,b,L,al in s.batches:
                    d=p[a]-p[b]; l=np.sqrt((d*d).sum(1))+1e-12; wa,wb=s.w[a],s.w[b]; ws=wa+wb; ok=ws>0; C=l-L; lam=np.where(ok,C/(ws+al/dt/dt+1e-12),0)/l; d*=lam[:,None]; p[a]-=d*wa[:,None]; p[b]+=d*wb[:,None]
                if collide is not None: p=collide(p,x,t,fric)
                s.v=(p-x)/dt; sp=np.linalg.norm(s.v,axis=1); m=sp>12; s.v[m]*=(12/sp[m])[:,None]; s.x=p
            if cb: cb(f,s)
            if f>=out_from: O.append(s.x.copy())
        return np.stack(O)
def gust(base,turb=.6,scale=.8,seed=0,speed=1.):
    b=np.array(base,float); B=np.linalg.norm(b)
    def w(x,t):
        g=1+.55*vnoise(np.array([t*.45*speed,seed,0.]))+.25*vnoise(np.array([t*1.3*speed,seed,3.])); p=x*scale-b*t*scale*.8; n=np.stack([vnoise(p+seed*7+k*19.) for k in range(3)],1); return b*g+n*B*turb
    return w
def capsules(caps,thick=.006):
    """caps: callable t-> list of (a,b,r1,r2) or static list"""
    def c(p,x,t,fric):
        for (a,b,r1,r2) in (caps(t) if callable(caps) else caps):
            a=np.asarray(a,float);b=np.asarray(b,float); ba=b-a; l2=max(ba@ba,1e-9); u=np.clip(((p-a)@ba)/l2,0,1); q=a+u[:,None]*ba; d=p-q; l=np.sqrt((d*d).sum(1))+1e-9; r=r1+(r2-r1)*u+thick; m=l<r
            if m.any():
                n=d[m]/l[m][:,None]; np_=q[m]+n*r[m][:,None]; dv=np_-x[m]; tan=dv-(dv*n).sum(1)[:,None]*n; p[m]=np_-tan*fric*.5
        return p
    return c
def sdfcol(S,thick=.006,ground=None,off=None):
    """collision against a Sculpt grid"""
    from scipy.ndimage import map_coordinates
    G=np.gradient(S.d,S.v)
    def c(p,x,t,fric):
        o=np.zeros(3) if off is None else off(t); q=((p-o-S.lo)/S.v).T; d=map_coordinates(S.d,q,order=1,cval=9.); m=d<thick
        if m.any():
            n=np.stack([map_coordinates(g,q[:,m],order=1) for g in G],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; np_=p[m]+n*(thick-d[m])[:,None]; dv=np_-x[m]; tan=dv-(dv*n).sum(1)[:,None]*n; p[m]=np_-tan*fric
        if ground is not None:
            g=ground(p[:,0],p[:,1])+.004 if callable(ground) else ground+.004; k=p[:,2]<g; gg=g[k] if callable(ground) else g; p[k,2]=gg; p[k,:2]=x[k,:2]+(p[k,:2]-x[k,:2])*.4
        return p
    return c
