"""eyelids from the mesh's own edge loops: waterline (A), lash line (B), first skin loop (C). Lashes, tear line and caruncle all hang on these loops, in every lid position"""
from rt.core import *
from rt import mp
from collections import defaultdict
nz=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
_C={}
def topo(o,K):
    k=o.name
    if k in _C: return _C[k]
    v=K.v; b=np.zeros(len(v),bool); b[mp.groups(o,'body')]=True; F=mp.faces(o); F=F[b[F].all(1)]; adj=defaultdict(set); ef=defaultdict(list); vf=defaultdict(list)
    for j,f in enumerate(F):
        n=[int(x) for x in f]
        for i in range(4): p,q=n[i],n[(i+1)%4]; adj[p].add(q); adj[q].add(p); ef[(min(p,q),max(p,q))].append(j); vf[p].append(n[(i+2)%4])
    E=lambda a,c:set(ef[(min(a,c),max(a,c))])
    def follow(p,q):
        L=[p,q]
        while len(L)<80:
            a,c=L[-2],L[-1]; nx=[r for r in adj[c] if r!=a and not(E(r,c)&E(a,c))]
            if len(nx)!=1: return None
            if nx[0]==p: return L
            L.append(nx[0])
        return None
    T=dict(adj=adj,vf=vf,eye={})
    for S,sg in(('l',1),('r',-1)):
        i=mp.groups(o,f'helper-{S}-eye'); c=v[i].mean(0); R=np.linalg.norm(v[i]-c,axis=1).mean(); near=np.where(b&(np.linalg.norm(v-c,axis=1)<.024)&(np.abs(v[:,0]-c[0])<.0022)&(v[:,2]<c[2])&(v[:,1]<c[1]))[0]; Ls={}
        for p in near:
            p=int(p)
            for q in adj[p]:
                if abs(v[q][0]-v[p][0])>np.linalg.norm(v[q]-v[p])*.7:
                    L=follow(p,q)
                    if L: Ls[frozenset(L)]=L
                    break
        L=list(Ls.values()); st=[]     # the waterline is the outermost loop that still touches the eyeball: mean height over the ball under 1.2 mm, then come B and C outwards
        for q in L: d=v[q]-c; st.append((np.median(np.linalg.norm(d,axis=1)-R),np.abs(d[:,1]).mean()))
        fr=[(m,j) for j,(m,y) in enumerate(st)]; nb=lambda q:{r for x in L[q] for r in adj[x]}; near_ball=[j for m,j in fr if -.0003<m<.0012 and np.hypot(*(v[L[j]]-c)[:,[0,2]].T).mean()<.0103 and (v[L[j]]-c)[:,1].max()<-.004]
        A=min(near_ball,key=lambda j:abs(st[j][0]-.0003)); out=[j for j in range(len(L)) if j!=A and set(L[j])&nb(A)]; B=max(out,key=lambda j:st[j][0]); C_=max([j for j in range(len(L)) if j not in(A,B) and set(L[j])&nb(B)],key=lambda j:st[j][0]); a=L[A]; d=v[a]-c; an=np.arctan2(d[:,2],d[:,0]*sg)   # 0 = temple side, pi = nose side
        if np.sum(np.diff(np.unwrap(an)))<0: a=a[::-1]; an=an[::-1]
        k0=int(np.argmax((v[a]-c)[:,0]*sg)); a=a[k0:]+a[:k0]; st_=lambda a,l:[next(x for x in adj[p] if x in set(l)) for p in a]; bb=st_(a,L[B]); cc=st_(bb,L[C_]); inn=int(np.argmin((v[a]-c)[:,0]*sg)); T['eye'][S]=dict(c=c,R=R,A=a,B=bb,C=cc,nose=inn,sg=sg); print('lid loops',S,'A',len(a),'B',len(bb),'C',len(cc),'nose at',inn,'ball gap mm',(np.linalg.norm(v[a]-c,axis=1)-R).round(5).min()*1e3,(np.linalg.norm(v[a]-c,axis=1)-R).round(5).max()*1e3)
    _C[k]=T; return T
def limit(T,V,idx):
    """Catmull-Clark limit position of mesh vertices"""
    out=[]
    for p in idx: e=list(T['adj'][p]); f=T['vf'][p]; n=len(e); out.append((n*n*V[p]+4*V[e].sum(0)+V[f].sum(0))/(n*n+4*n+len(f)))
    return np.array(out)
def arc(P,n,m):
    """resample a polyline at parameters m (0..1, arc length); returns points and fractional vertex index"""
    q=catmull(P,24*len(P)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s/=s[-1]; j=np.interp(m,s,np.linspace(0,len(P)-1,len(q))); return np.stack([np.interp(m,s,q[:,k]) for k in range(3)],1),j
def frame(T,S,V,part):
    """(index list, A, B, C limit curves) of one lid from the nose to the temple"""
    e=T['eye'][S]; n=len(e['A']); k=e['nose']; ix=list(range(k,-1,-1)) if part=='up' else list(range(k,n))+[0]; g=lambda L:limit(T,V,[e[L][i] for i in ix]); return ix,g('A'),g('B'),g('C')
def carry(K,o_,P0=None):
    """4x4 of every lash root (rest -> pose P0 or the current pose)"""
    r=np.array(o_['root']).reshape(-1,2); w=np.array(o_['rootw'])[:,None]; W=K.W[r[:,0]]*(1-w)+K.W[r[:,1]]*w; return np.tensordot(W,((K.P if P0 is None else P0)@K.inv),axes=(1,0))
def lashes(T,S,K,mat,rng,n=(174,60),L=(.0070,.0094),Lo=(.0028,.0044)):
    """lashes standing in the lash line: combed on the open rest eye, then carried by the lid vertices of their roots, so they close with the lid"""
    from rt import hair
    out=[];rr=[];rt=[]; k=11; t=np.linspace(0,1,k)[:,None]; e=T['eye'][S]; V=K.v; c=e['c']; up_=np.array([0,0,1.])
    for part,m in(('up',n[0]),('lo',n[1])):
        ix,A,B,C=frame(T,S,V,part); g=np.arange(m); u=((g//3+.5+rng.normal(0,.10,m))/(m/3)+rng.normal(0,.010,m)); u=np.clip((.13+.85*u) if part=='up' else (.22+.70*u),.10,.985); u.sort()
        Bp,j=arc(B,len(B),u); Ap=np.stack([np.interp(j,np.arange(len(A)),A[:,q]) for q in range(3)],1); Cp=np.stack([np.interp(j,np.arange(len(C)),C[:,q]) for q in range(3)],1); tn=nz(arc(B,len(B),np.clip(u+.02,0,1))[0]-arc(B,len(B),np.clip(u-.02,0,1))[0]); mg=nz(Bp-Ap); sk=nz(Cp-Bp); er=nz(Bp-c)
        # three irregular rows between the margin edge and the first skin
        row=rng.choice([0.,.12,.25],m)+rng.uniform(-.03,.05,m); P=Bp+(Cp-Bp)*np.clip(row,0,.3)[:,None]-er*.00010
        if part=='up': th=np.radians(np.interp(u,[0,.35,.7,1.],[-20,2,30,50])+rng.normal(0,5.,m)); le=np.interp(u,[.1,.3,.75,1.],[.62,.86,1.,.90])*rng.uniform(*L,m)*np.where(rng.random(m)<.14,.65,1.); h0=nz(er*.80+mg*.45-sk*.14); cl=nz(sk*.75+np.asarray(up_)*.55+er*.15); kc=rng.uniform(.50,.66,m)
        else: th=np.radians(np.interp(u,[0,.5,1.],[-22,4,36])+rng.normal(0,8.,m)); le=rng.uniform(*Lo,m); h0=nz(er*.72+mg*.25+sk*.45); cl=nz(sk*.8-er*.10); kc=rng.uniform(.10,.24,m)
        h=nz(h0*np.cos(th)[:,None]+tn*np.sin(th)[:,None]); G=g//3       # little tufts: neighbours lean together
        for q in range(m): tip=h[G==G[q]].mean(0); hq=nz(h[q]*.62+tip*.38); out.append(P[q]+le[q]*(hq*(t-.22*t**2)+cl[q]*kc[q]*t**2.3)); rr.append(.000088 if part=='up' else .000034); f=j[q]; a=min(int(f),len(ix)-2); rt.append((e['B'][ix[a]],e['B'][ix[a+1]],f-a))
    o=hair.curves('Lashes',np.array(out),np.array(rr)[:,None]*hair.taper(k,1.,1.,.12,1.6)[None],mat); o['root']=np.array([r[:2] for r in rt],int).ravel().tolist(); o['rootw']=[float(r[2]) for r in rt]; M=carry(K,o); Q=np.array(out); Q=np.einsum('nij,nkj->nki',M[:,:3,:3],Q)+M[:,None,:3,3]; o.data.attributes['position'].data.foreach_set('vector',Q.astype(np.float32).ravel()); return o
def wet(T,S,V,c,R,fog=False):
    """tear line where the lower lid meets the ball, and the caruncle filling the inner corner"""
    from rt import eyes
    ix,A,B,C=frame(T,S,V,'lo'); p,_=arc(A,len(A),np.linspace(.08,.97,60)); d=nz(p-c); r=np.linalg.norm(p-c,axis=1); w=.00020; q=c+d*np.maximum(R+w*.5,np.minimum(r,R+.0012))[:,None]; rr=np.interp(np.arange(60),[0,6,52,59],[.00006,.00022,.00022,.00006]); o=eyes.tube(q,rr,eyes.tearmat(),'Tear')
    import bmesh; e=T['eye'][S]; pk=limit(T,V,[e['A'][e['nose']]])[0]; iu,Au,_,_=frame(T,S,V,'up'); inw=nz((Au[2]+A[2])/2-pk); er=nz(pk-c); up=nz(Au[2]-A[2]); up=nz(up-inw*(up@inw)); fw=np.cross(inw,up); fw*=np.sign(fw@er); h=np.linalg.norm(Au[1]-A[1]); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.); me=D.meshes.new('Caruncle'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(eyes.fleshmat(fog)); b=link(D.objects.new('Caruncle',me)); x=co(b); x=x*(1+.16*fbm(x*2.3+7,3,3))[:,None]; setco(b,x[:,:1]*inw*.0019+x[:,1:2]*up*.0012+x[:,2:3]*fw*.0009+pk+inw*.0015-fw*.0015); return o,b
