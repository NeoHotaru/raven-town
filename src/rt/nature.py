from rt.core import *
from rt import sdf
# ------------------------------------------------------------ grass
def blade_mesh(rng,n,h,spread,bend,w,seg=5,curl=.5,wilt=0.):
    V=[];F=[];T=[]
    for i in range(n):
        a=rng.uniform(0,2*np.pi); r=spread*np.sqrt(rng.uniform()); x0=np.array([r*np.cos(a),r*np.sin(a),-.02])
        hh=h*rng.uniform(.45,1.1); da=a+rng.normal(0,.9); d=np.array([np.cos(da),np.sin(da),0]); sd=np.array([-d[1],d[0],0]); b=bend*rng.uniform(.2,1.3); ww=w*rng.uniform(.6,1.2)
        fa=rng.uniform(0,np.pi); side=np.cos(fa)*sd+np.sin(fa)*d*.5; k=len(V)
        ang=rng.uniform(.0,.35); p=x0.copy()
        for s in range(seg+1):
            t=s/seg; wd=ww*(1-t**1.8)*(.75+.5*t*(1-t)*2)
            V.append(p-side*wd/2); V.append(p+side*wd/2); T+= [t,t]
            ang+=b/seg*(1+curl*t*2)+ (wilt*t*1.6/seg if wilt else 0); p=p+(d*np.sin(ang)+np.array([0,0,1])*np.cos(ang))*hh/seg
        for s in range(seg): F.append((k+2*s,k+2*s+1,k+2*s+3,k+2*s+2))
    return np.array(V),np.array(F),np.array(T)
def tufts(name,mat,count=6,seed=1,**kw):
    o=[]
    for i in range(count):
        rng=np.random.default_rng(seed*100+i); V,F,T=blade_mesh(rng,**kw); x=mesh(f'{name}{i}',V,F,mat); attr(x,'t',T); attr(x,'v',np.full(len(V),rng.uniform())); o.append(x)
    return o
def grass_mat(name='Grass',lo=.05,hi=.28,rough=.55,trans=.35,dry=0.):
    def b(N):
        t=N.attr('t'); r=N.new('ShaderNodeObjectInfo').outputs['Random']; n=N.noise(N.pos(),.6,3)
        c=N.add(N.mul(N.ramp(t,[(0,lo*.5),(.35,lo),(1,hi)]),N.add(.65,N.mul(r,.6))),N.mul(N.sub(n,.5),.12*hi))
        c=N.math('MAXIMUM',c,.01)
        tr=N.new('ShaderNodeBsdfTranslucent'); N.put(tr.inputs[0],c); return N.mixsh(trans,N.prin(c,rough,.35),tr.outputs[0])
    return material(name,b)
def daisies(mat_petal,mat_stem,n=5,seed=3,h=.35):
    out=[]
    for i in range(n):
        rng=np.random.default_rng(seed+i); V=[];F=[];M=[]
        for k in range(rng.integers(2,5)):
            b=np.array([rng.normal(0,.05),rng.normal(0,.05),0]); hh=h*rng.uniform(.7,1.2); lean=np.array([rng.normal(0,.12),rng.normal(0,.12),0]); top=b+lean*hh+np.array([0,0,hh]); s=len(V); w=.0016
            for j,p in enumerate((b,b+lean*hh*.3+np.array([0,0,hh*.5]),top)):
                for q in range(3): V.append(p+w*np.array([np.cos(q*2.1),np.sin(q*2.1),0]))
            for j in range(2):
                for q in range(3): F.append((s+j*3+q,s+j*3+(q+1)%3,s+j*3+3+(q+1)%3,s+j*3+3+q)); M.append(1)
            nrm=np.array([rng.normal(0,.35),rng.normal(0,.35),1]); nrm/=np.linalg.norm(nrm); u=np.cross(nrm,[0,1,0]); u/=np.linalg.norm(u); v=np.cross(nrm,u); R=rng.uniform(.014,.021); np_=11
            for q in range(np_):
                a=q/np_*2*np.pi+rng.normal(0,.05); d=np.cos(a)*u+np.sin(a)*v; e=np.cross(nrm,d); s=len(V); dr=rng.uniform(-.3,.15)
                V+= [top+d*R*.25-e*R*.07,top+d*R*.25+e*R*.07,top+d*R*.75+e*R*.16+nrm*R*dr*.4,top+d*R*1.05+nrm*R*dr,top+d*R*.75-e*R*.16+nrm*R*dr*.4]; F.append((s,s+1,s+2,s+3,s+4)); M.append(0)
            s=len(V); V.append(top+nrm*R*.14)
            for q in range(8): a=q/8*2*np.pi; V.append(top+(np.cos(a)*u+np.sin(a)*v)*R*.3+nrm*R*.02)
            for q in range(8): F.append((s,s+1+q,s+1+(q+1)%8)); M.append(1)
        o=mesh(f'daisy{i}',V,F,[mat_petal,mat_stem]); o.data.polygons.foreach_set('material_index',M); out.append(o)
    return out
def umbels(mat,n=4,seed=5,h=.9):
    out=[]
    for i in range(n):
        rng=np.random.default_rng(seed+i); P=[]; V=[];F=[]
        def tube(a,b,r0,r1):
            a=np.array(a);b=np.array(b); d=b-a; u=np.cross(d,[.3,.5,.1]); u/=np.linalg.norm(u)+1e-9; v=np.cross(d,u); v/=np.linalg.norm(v)+1e-9; s=len(V)
            for p,r in((a,r0),(b,r1)):
                for q in range(4): V.append(p+r*(np.cos(q*np.pi/2)*u+np.sin(q*np.pi/2)*v))
            for q in range(4): F.append((s+q,s+(q+1)%4,s+4+(q+1)%4,s+4+q))
        hh=h*rng.uniform(.75,1.2); ln=np.array([rng.normal(0,.1),rng.normal(0,.1),0]); pts=[ln*hh*t*t+np.array([0,0,hh*t]) for t in np.linspace(0,1,5)]
        for a,b in zip(pts[:-1],pts[1:]): tube(a,b,.0028,.0024)
        heads=[(pts[-1],np.array([0,0,1.]),1.)]
        for k in range(rng.integers(1,4)):
            t=rng.integers(2,4); d=np.array([rng.normal(),rng.normal(),1.6]); d/=np.linalg.norm(d); e=pts[t]+d*hh*rng.uniform(.22,.38); tube(pts[t],e,.002,.0016); heads.append((e,(d+[0,0,1])/2,.7))
        for p,d,s0 in heads:
            for q in range(11):
                a=q/11*2*np.pi; rr=(.35+.65*rng.uniform()); dd=d+rr*.75*np.array([np.cos(a),np.sin(a),0]); dd/=np.linalg.norm(dd); e=p+dd*.055*s0; tube(p,e,.0009,.0007)
                for z in range(7):
                    c=e+np.array([rng.normal(0,.0065),rng.normal(0,.0065),rng.normal(.003,.002)])*s0; r=.0035*s0; s=len(V); V+= [c+[r,0,0],c+[0,r,0],c+[-r,0,0],c+[0,-r,0],c+[0,0,r*.6]]; F+= [(s,s+1,s+4),(s+1,s+2,s+4),(s+2,s+3,s+4),(s+3,s,s+4)]
        out.append(mesh(f'umbel{i}',V,F,mat))
    return out
# ------------------------------------------------------------ terrain
def terrain(name,hf,x0,x1,y0,y1,res,mat,near=None):
    """hf(x,y)->z numpy"""
    nx=int((x1-x0)/res)+1; ny=int((y1-y0)/res)+1; X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny),indexing='ij'); Z=hf(X,Y)
    return mesh(name,np.stack([X,Y,Z],-1).reshape(-1,3),grid_faces(nx,ny),mat)
def field(rng,cam,aimpt,hfov,rmax,d0,r0,power=1.3,rmin=.5,pad=.12,mask=None):
    """positions in the horizontal view wedge, density d0 (per m2) inside r0 falling as r^-power"""
    cam=np.array(cam[:2]); a0=np.arctan2(aimpt[1]-cam[1],aimpt[0]-cam[0]); ha=np.radians(hfov)/2+pad
    edges=np.geomspace(max(rmin,.3),rmax,40); out=[]
    for a,b in zip(edges[:-1],edges[1:]):
        m=(a+b)/2; dn=d0*min(1,(r0/m)**power); n=rng.poisson(dn*ha*(b*b-a*a)); r=np.sqrt(rng.uniform(a*a,b*b,n)); th=a0+rng.uniform(-ha,ha,n); out.append(np.c_[cam[0]+r*np.cos(th),cam[1]+r*np.sin(th),r])
    P=np.vstack(out)
    if mask is not None: P=P[rng.uniform(size=len(P))<mask(P[:,0],P[:,1])]
    return P
# ------------------------------------------------------------ trees
class Tree:
    """recursive twisted tree -> list of limbs (points, radii)"""
    def __init__(s,seed,h=6.,r=.35,levels=5,twist=.5,droop=0.,spread=.9,up=.25,wig=.35,lean=(0,0),kids=(2,4),ratio=.72,first=.35,minr=.004):
        s.rng=np.random.default_rng(seed); s.limbs=[]; s.p=dict(levels=levels,twist=twist,droop=droop,spread=spread,up=up,wig=wig,kids=kids,ratio=ratio,first=first,minr=minr)
        d=np.array([lean[0],lean[1],1.]); s.grow(np.zeros(3),d/np.linalg.norm(d),h*.55,r,0)
    def grow(s,p,d,L,r,lv):
        q=s.p; rng=s.rng; n=max(5,int(9-lv)); pts=[p.copy()]; rad=[r]; end=r*(.62 if lv==0 else .45 if lv<q['levels'] else .2); dd=d.copy(); st=L/n
        ph=rng.uniform(0,6.28); ax=rng.normal(size=3)
        for i in range(n):
            w=rng.normal(size=3)*q['wig']*(.55+.25*lv)*(.55 if lv==0 else 1.); dd=dd+w*.55+np.array([0,0,q['up']*(.4 if lv<2 else .25)-q['droop']*lv*.12]); dd/=np.linalg.norm(dd); p=p+dd*st; pts.append(p.copy()); rad.append(r+(end-r)*((i+1)/n)**.85)
        s.limbs.append((np.array(pts),np.array(rad),lv))
        if lv>=q['levels'] or end<q['minr']: return
        k=rng.integers(*q['kids'])+ (1 if lv<2 else 0)
        for j in range(k):
            t=rng.uniform(q['first'],1.) if j else 1.; i=min(n,int(t*n)); dr=pts[i]-pts[i-1]; dr/=np.linalg.norm(dr); side=np.cross(dr,rng.normal(size=3)); side/=np.linalg.norm(side)
            sp=q['spread']*rng.uniform(.6,1.25)*(1 if j else .28); nd=dr*np.cos(sp)+side*np.sin(sp); s.grow(pts[i],nd,L*q['ratio']*rng.uniform(.75,1.2),rad[i]*(.97 if j==0 else rng.uniform(.45,.7)),lv+1)
def tube_mesh(name,limbs,mat,sides=8,seg=3,bark=0.,seed=0):
    V=[];F=[];b=0; U=[]; RD=[]
    for pts,rad,lv in limbs:
        n=max(len(pts)*seg,4); q=catmull(np.c_[pts,rad],n); ta=q[0,:3]-q[1,:3]; ta/=np.linalg.norm(ta)+1e-9; tb=q[-1,:3]-q[-2,:3]; tb/=np.linalg.norm(tb)+1e-9; q=np.vstack([np.r_[q[0,:3]+ta*q[0,3]*.8,q[0,3]*.96],q,np.r_[q[-1,:3]+tb*q[-1,3]*.35,q[-1,3]*.72],np.r_[q[-1,:3]+tb*q[-1,3]*.5,q[-1,3]*.04]]); n+=3; P=q[:,:3]; R=np.maximum(q[:,3],.0006); S=max(4,sides if R[0]>.05 else 6 if R[0]>.012 else 4)
        T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; u=np.cross(T[0],[.31,.77,.2]); u/=np.linalg.norm(u); fr=[]
        for t in T: u=u-t*(u@t); u/=np.linalg.norm(u); fr.append((u.copy(),np.cross(t,u)))
        A=np.linspace(0,2*np.pi,S,endpoint=False); ring=np.stack([P[i]+R[i]*(np.cos(A)[:,None]*fr[i][0]+np.sin(A)[:,None]*fr[i][1]) for i in range(n)])
        V.append(ring.reshape(-1,3)); f=grid_faces(n,S,wrapv=True)+b; F.append(f); U.append(np.repeat(np.linspace(0,1,n),S)); RD.append(np.repeat(R,S)); b+=n*S
    V=np.vstack(V);F=np.vstack(F)
    o=mesh(name,V,F,mat); attr(o,'rad',np.concatenate(RD)); return o
def bark_mat(name='Bark',lo=.015,hi=.11,scale=1.,rough=.85,fog=True):
    def b(N):
        o=N.obj(); p=N.mapping(o,scale=(9*scale,9*scale,1.7*scale)); w=N.noise(o,2.2*scale,4,.6,color=True); p=N.vm('ADD',p,N.vm('SCALE',w,scale=3.2))
        v=N.voro(p,1.,'DISTANCE_TO_EDGE'); n=N.noise(p,2.5,6,.65); h=N.add(N.mul(N.ramp(v,[(0,0),(.22,.8),(.6,1)]),.7),N.mul(n,.5))
        c=N.mixf(N.math('MULTIPLY',h,.85,clamp=True),lo,hi); m=N.noise(o,1.3*scale,5,.6); c=N.mixf(N.mr(m,.55,.75,0,.6),c,hi*1.8)
        return N.prin(c,rough,.3,normal=N.bump(h,.9,.03/scale))
    return material(name,b,fog=fog)
