"""Laven: 19, lean, European. MPFB2 macro + detail targets."""
from rt.core import *
from rt import mp
T={'head/head-oval':.40,'head/head-round':.04,'head/head-fat-incr':.03,'cheek/*-cheek-bones-incr':.22,'cheek/*-cheek-volume-incr':.03,'cheek/*-cheek-trans-up':.10,
 'chin/chin-width-decr':.22,'chin/chin-triangle':.18,'chin/chin-height-decr':.26,'chin/chin-bones-decr':.25,'chin/chin-jaw-drop-decr':.15,
 'nose/nose-scale-horiz-decr':.24,'nose/nose-point-width-decr':.14,'nose/nose-nostrils-width-decr':.20,'nose/nose-width2-decr':.12,'nose/nose-hump-incr':.05,'nose/nose-base-up':.16,
 'eyes/*-eye-scale-incr':.10,'eyes/*-eye-bag-incr':.12,'eyes/*-eye-eyefold-down':.05,'eyebrows/eyebrows-angle-up':.0,
 'mouth/mouth-scale-horiz-decr':.50,'mouth/mouth-upperlip-volume-incr':.14,'mouth/mouth-lowerlip-volume-incr':.10,'mouth/mouth-cupidsbow-incr':.22,'mouth/mouth-angles-down':.08,
 'neck/neck-scale-horiz-decr':.22,'neck/neck-scale-vert-incr':.16,'neck/neck-scale-depth-decr':.12,'forehead/forehead-nubian-decr':.20,'forehead/forehead-scale-vert-decr':.22,
 'asym/asym-brown-1-l':.30,'asym/asym-eye-3-r':.20,'asym/asym-mouth-1-l':.22,'asym/asym-nose-2-r':.20,'asym/asym-jaw-1-l':.18,'asym/asym-cheek-1-r':.20,
 'hands/*-hand-fingers-diameter-decr':.35,'hands/*-hand-fingers-length-incr':.25}
def base(rig=True): return mp.human('Laven',gender=0.,age=.455,muscle=.40,weight=.30,prop=.70,height=.52,cup=.3,targets=T,rig=rig)
import json
from rt import skel
from rt.skel import rotm,segdist
G=json.load(open(ROOT+'/assets/grasp.json')) if os.path.exists(ROOT+'/assets/grasp.json') else None
def grip(K,S,g=None,loosen=0.):
    g=g or G; x=np.array(g['x']); m=1 if S=='L' else -1; W0=K.P[K.ix['wrist.'+S]][:3,:3]@K.rest[K.ix['wrist.'+S]][:3,:3].T
    for i,f in enumerate((2,3,4,5)): K.curl(S,f,x[i*4:i*4+3]*(1-loosen),x[i*4+3]*m)
    h=lambda b:K.rest[K.ix[b+'.'+S]][:3,3]; w=h('wrist'); fd=h('finger3-1')-w; fd/=np.linalg.norm(fd); pn=K.flex['palm.'+S]; t=x[16:21]
    K.turn('finger1-1.'+S,W0@fd,t[0]*m); K.turn('finger1-1.'+S,W0@pn,t[1]*m)
    for j in(1,2,3): b=f'finger1-{j}.{S}'; K.turn(b,K.P[K.ix[b]][:3,:3]@K.flex[b],[t[2],t[3],t[4]][j-1])
HF=json.load(open(ROOT+'/assets/handframe.json')) if os.path.exists(ROOT+'/assets/handframe.json') else None
def hframe(K,S,g):
    """carry a solved grip (Laven's left hand) to any hand of any skeleton"""
    h=lambda b:K.rest[K.ix[b+'.'+S]][:3,3]; fd=h('finger3-1')-h('wrist'); hl=np.linalg.norm(fd); fd/=hl; pn=K.flex['palm.'+S]; pn=pn-fd*(pn@fd); pn/=np.linalg.norm(pn); sg=1 if S=='L' else -1; F=np.stack([fd,pn,np.cross(fd,pn)*sg],1); Q=F@np.array(HF['F']).T; return Q@np.array(g['p'])*hl/HF['hl'],Q@np.array(g['d'])
def place(K,S,stem_p,stem_d,prefer,pole,tilt=0.,g=None):
    """bring the solved grip of hand S onto the stem: point stem_p, upward axis stem_d. prefer = wanted finger heading"""
    g=g or G; p,d=hframe(K,S,g); h=lambda b:K.rest[K.ix[b+'.'+S]][:3,3]; fd=h('finger3-1')-h('wrist'); fd/=np.linalg.norm(fd); sd=np.asarray(stem_d,float); sd/=np.linalg.norm(sd)
    R0=skel.between(d,sd); v=R0@fd; v=v-sd*(v@sd); q=np.asarray(prefer,float); q=q-sd*(q@sd); an=math.atan2(np.cross(v,q)@sd,v@q); R=rotm(sd,an)@R0; wr=np.asarray(stem_p,float)-R@p; K.arm(S,wr,R,pole); return R,wr
PN=json.load(open(ROOT+'/assets/pinch.json')) if os.path.exists(ROOT+'/assets/pinch.json') else None
def lids(K,up=9.,lo=-1.5):
    sx=K.xf('head')[:3,:3]@np.array([1.,0,0])
    for S in'LR': K.turn('orbicularis03.'+S,sx,up); K.turn('orbicularis04.'+S,sx,lo)
def posed(K,yaw=12.,head=(-40.,13.,5.),C=(.0,-.325,1.205),sd=(.07,-.10,1.),gap=(.080,.158),cur=3.5,flip=1,pref=((-.80,-.55,.0),(.50,-.86,.0)),poles=((.75,.25,-1.),(-.75,.25,-1.)),loose=.10,lid=13.):
    """body turned by yaw, head=(yaw to her right, pitch down, roll) relative to camera front. C bloom centre"""
    for b in('spine04','spine03','spine02','spine01'): K.turn(b,(1,0,0),cur*.8)
    K.turn('spine02',(0,1,0),-1.5); K.turn('spine01',(0,1,0),2.0)
    i=K.ix['root']; R=rotm((0,0,1),math.radians(yaw)); K.rot('root',R,about=(0,0,0)); ry=math.radians(head[0]-yaw); 
    for b,k in(('neck01',.18),('neck02',.18),('neck03',.14),('head',.50)): K.rot(b,rotm((0,0,1),ry*k))
    f=np.array([math.sin(math.radians(head[0])),-math.cos(math.radians(head[0])),0]); sdx=np.cross(f,(0,0,1)); 
    for b,k in(('neck01',.25),('neck02',.2),('head',.55)): K.turn(b,sdx,-head[1]*k)
    K.turn('head',f,head[2])
    sd=np.array(sd,float); sd/=np.linalg.norm(sd); C=np.array(C,float); pL=C-sd*gap[0]; pR=C-sd*gap[1]
    pn=dict(PN); pn['d']=[q*flip for q in pn['d']]; place(K,'L',pL,sd,pref[0],poles[0],g=pn); place(K,'R',pR,sd,pref[1],poles[1]); grip(K,'L',PN); grip(K,'R',None,loose); lids(K,lid); return C,sd
def eyes_(o,K,V,v0,fog=False,look=None,gaze=(.10,0,-.34),R=None):
    from rt import eyes
    Rm=K.P[K.ix['head']][:3,:3]@K.rest[K.ix['head']][:3,:3].T; f=Rm@np.array([0,-1.,0]); sx=Rm@np.array([1.,0,0]); up=Rm@np.array([0,0,1.]); out=[]; M=(eyes.eyemat(fog),eyes.cornea(fog))
    for S in'lr': i=mp.groups(o,f'helper-{S}-eye'); e=V[i]; c=V[i].mean(0); c0=v0[i].mean(0); r=np.linalg.norm(v0[i]-c0,axis=1).mean(); out+=eyes.eyeball(c,(f+sx*gaze[0]+up*gaze[2]) if look is None else np.asarray(look,float)-c,R or r*EYER,mats=M)
    return out

EYER=.985
def facehair(o,K,V,v0,sf,rng,fog=True,fz=26000):
    """lashes, brows, peach fuzz. sf = hair.Surf of the skin"""
    from rt import hair,eyes,lids as ld
    T=ld.topo(o,K)
    X=K.xf('head'); Rm=X[:3,:3]; f=Rm@np.array([0,-1.,0]); sx=Rm@np.array([1.,0,0]); B=V[mp.groups(o,'body')]; lm=hair.hairmat('LashMat',(.010,.009,.009),.30,.40,.08,.3,fog); bm=hair.hairmat('BrowMat',(.022,.018,.016),.36,.45,.06,.5,fog); out=[]
    for S in'lr':
        i=mp.groups(o,f'helper-{S}-eye'); c=V[i].mean(0); c0=v0[i].mean(0); r=np.linalg.norm(v0[i]-c0,axis=1).mean()*.995; sg=1 if S=='l' else -1
        out.append(ld.lashes(T,S,K,lm,rng)); ld.wet(T,S,V,c,r*EYER,fog); A=np.array([(-.0172,-.02,.0186),(-.0090,-.02,.0186),(.003,-.02,.0186),(.0140,-.018,.0176),(.0272,-.010,.0126)]); A[:,0]*=sg; A=c0+A; 
        if sg<0: A[:,2]+=.0008
        A=(X[:3,:3]@catmull(A,30).T).T+X[:3,3]; d,n,_=sf.sd(A); A=A-n*d[:,None]; d,n,_=sf.sd(A); A=A-n*d[:,None]; out.append(hair.brow(sf,A,rng,bm,n=640,wid=.0038,lmin=.0060,lmax=.0100,thick=.000033))
    if fz: 
        e=(K.rest[K.ix['head']][:3,3]); mk=(sf.r[:,2]>v0[mp.groups(o,'lips')][:,2].mean()-.16)&(sf.a['mlip']<.1)&(sf.r[:,1]<.02); out.append(hair.fuzz(sf,mk,fz,rng,hair.hairmat('FuzzMat',(.55,.45,.38),.4,.5,0,.2,fog),flow=-X[:3,2]+sx*0))
    return out
def tresses(o,K,V,v0,sf,col,rng,n=62000,nb=6800,ng=1500,L=.54,steps=48,fog=True,mat=None,front=.14):
    """long straight black hair + blunt fringe. sf = skin surface (attribute mscalp), col = collision surface (skin+dress)"""
    from rt import hair; nz=hair.nz
    X=K.xf('head'); Rm=X[:3,:3]; inv=np.linalg.inv(X); el=v0[mp.groups(o,'helper-l-eye')].mean(0); er=v0[mp.groups(o,'helper-r-eye')].mean(0); e=(el+er)/2; mat=mat or hair.hairmat('LavenHair',fog=fog)
    sm=sf.a['mscalp']; mask=sm>.42; sc=sf.r[mask]; top=sc[:,2].max(); yf=sc[np.abs(sc[:,0])<.02][:,1].min(); print('scalp',np.round(sc.min(0),3),np.round(sc.max(0),3),'front',round(yf,3),'eye',np.round(e,3))
    apex=np.array([0.,yf+.062,top]); bang=lambda r:(r[:,1]<yf+.056)&(np.abs(r[:,0])<.064*np.clip(1-(r[:,1]-yf-.018)/.042,0.,1.)**.7)
    part=lambda r:r[:,0]+.004*vnoise(np.c_[r[:,1]*60,r[:,1]*0,r[:,1]*0+4.])
    def flow(r):
        sg=np.sign(part(r)); ax=np.abs(r[:,0]); mid=np.exp(-(ax/.045)**2); back=smooth(yf+.10,yf+.17,r[:,1]); fr=1-smooth(yf+.02,yf+.09,r[:,1]); F=np.c_[sg*(.30+1.1*mid)*(1-.6*back),.10+.55*back+.25*mid-.05*fr,-(1.-.75*mid)]; return nz(F)
    P,N,R=sf.sample(int((n+nb)*1.0),mask,rng); R=R+rng.normal(0,.0012,R.shape); isb=bang(R+rng.normal(0,.0022,R.shape)); 
    # ---- long hair
    g=rng.choice(np.where(~isb)[0],ng,replace=False); rg=R[g]; lay=smooth(e[2]-.02,top,rg[:,2])*rng.uniform(.55,1,ng)+.12*rng.random(ng); off=.0010+.0048*lay; yb=smooth(yf+.050,yf+.105,rg[:,1]+rng.normal(0,.008,ng)); fs=(1-yb); sp=K.P[K.ix['spine01']][:3,:3]@K.rest[K.ix['spine01']][:3,:3].T; bx=sp@np.array([1.,0,0]); by=sp@np.array([0,1.,0]); cn=K.h('neck01'); tuck=(rg[:,0]<0)*(rng.random(ng)<.28)   # her right side is swept behind the shoulder
    def bias(q,s): lat=(q-cn)@bx; w=smooth(cn[2]+.03,cn[2]-.02,q[:,2])*smooth(cn[2]-.20,cn[2]-.10,q[:,2]); return ((by[None]*(1.7*yb-.22*fs*(1-tuck)+.9*fs*tuck)[:,None]-bx[None]*(np.clip(lat*(1.2*yb+1.*fs),-.3,.3))[:,None])*w[:,None])
    Fl=(Rm@flow(rg).T).T; G=hair.drape(col,P[g],N[g],lambda p:Fl,L*rng.uniform(.93,1.04,ng),steps,off,bias=bias,flowk=.055,keep=.42); G=hair.smoothc(G,3,2)
    c=np.where(~isb)[0]; c=c[:n]; side=lambda r:(part(r)>0).astype(int); C=hair.children(G,rg,R[c],P[c],rng,side(rg),side(R[c]),k=3); m=len(c); t=np.linspace(0,1,steps)
    C,i1=hair.clump(C,R[c],430,rng,.76,.75,.03,side(R[c])); C,i2=hair.clump(C,R[c],5200,rng,.50,1.2,.15,side(R[c]))
    C+=hair.wob(rng,430,steps,(.5,1.6))[i1]*(.0052*t**1.3)[None,:,None]; C+=hair.wob(rng,5200,steps,(.8,2.6))[i2]*(.0022*t**1.1)[None,:,None]; fz=np.where(rng.random(m)<.10,.0030,.0008)[:,None]*t[None]**.8; C+=hair.wob(rng,m,steps,(1.2,5.))*fz[...,None]
    fl=rng.random(m)<.030; k=fl.sum(); d=nz(N[c][fl]+rng.normal(0,.5,(k,3))); C[fl]+=d[:,None]*(rng.uniform(.003,.016,k)[:,None]*np.sin(np.linspace(0,1,steps)*math.pi*.9)[None]**.7)[...,None]+hair.wob(rng,k,steps,(1.,3.))*(.006*t)[None,:,None]
    q=C[:,2:].reshape(-1,3); q=col.push(q,.0005); C[:,2:]=q.reshape(m,steps-2,3)
    cut=rng.uniform(.80,1.,m)**.6; u=t[None]*cut[:,None]; C=resamp(C,u); H=[hair.curves('HairLong',C,hair.taper(steps,.000042,1.,.25,3.),mat)]
    # ---- fringe
    bi=np.where(isb)[0][:nb]; rb=R[bi]; m=len(bi); ng2=min(420,m//3); g=rng.choice(m,ng2,replace=False); fb=nz(np.c_[(rb[:,0]-0)*9.,-1.+0*rb[:,0],-.25+0*rb[:,0]]); Fb=(Rm@fb.T).T; dn=nz(.90*(-Rm[:,2])+.12*np.array([0,0,-1.])-.04*(Rm@np.array([0,-1.,0]))); lay=smooth(yf,yf+.055,rb[g][:,1]); st=26; hd=lambda p:(inv[:3,:3]@p.reshape(-1,3).T).T.reshape(p.shape)+inv[:3,3]
    GB=hair.drape(sf,P[bi][g],N[bi][g],lambda p:Fb[g],np.full(ng2,.155),st,.0012+.0045*lay,flowk=.032,keep=.45,G=dn); GB=hair.smoothc(GB,3,2); CB=hair.children(GB,rb[g],rb,P[bi],rng,k=3); t=np.linspace(0,1,st); CB,i1=hair.clump(CB,rb*[1,.35,1],40,rng,.66,1.0,.20); CB,i2=hair.clump(CB,rb*[1,.5,1],330,rng,.62,1.0,.12)
    CB+=hair.wob(rng,46,st,(.4,1.1))[i1]*(.0030*t**1.3)[None,:,None]+hair.wob(rng,420,st,(.6,1.8))[i2]*(.0012*t)[None,:,None]+hair.wob(rng,m,st,(.8,3.))*(np.where(rng.random(m)<.08,.0030,.0005)[:,None]*t[None])[...,None]
    q=CB[:,2:].reshape(-1,3); q=sf.push(q,.0007); CB[:,2:]=q.reshape(m,st-2,3); z=hd(CB)[...,2]; x=hd(CB)[...,0]; zc=e[2]+.0305+.0016*np.sin(i1*2.1)+rng.normal(0,.0011,m)-.10*np.abs(x[:,-1]-0)*0-.0035*smooth(.028,.055,np.abs(x[:,-1])); far=rng.random(m)<.03; zc[far]-=rng.uniform(.002,.010,far.sum()); tc=np.ones(m)
    for j in range(m):
        w=np.where(z[j]<zc[j])[0]
        if len(w) and w[0]>0: a=w[0]; tc[j]=t[a-1]+(t[a]-t[a-1])*(z[j,a-1]-zc[j])/(z[j,a-1]-z[j,a]+1e-9)
    CB=resamp(CB,t[None]*tc[:,None]); H.append(hair.curves('HairFringe',CB,hair.taper(st,.000044,1.,.55,6.),mat))
    return H
def resamp(C,u):
    """C (n,k,3) at uniform parameter, u (n,k) new parameters in 0..1"""
    n,k,_=C.shape; x=np.clip(u,0,1)*(k-1); i=np.minimum(x.astype(int),k-2); f=(x-i)[...,None]; r=np.arange(n)[:,None]; return C[r,i]*(1-f)+C[r,i+1]*f

NECK='high'
def neckline(p):
    if NECK=='high': return p[:,2]-(1.3085+.52*(p[:,1]+.02))
    return p[:,2]-(1.203+.135*smooth(.070,.112,np.abs(p[:,0]))+.012*smooth(-.04,.03,p[:,1]))
def skinmask(o,K):
    """body vertices that stay visible next to the dress: head, neck, decollete, hands"""
    v=K.v; b=np.zeros(len(v),bool); b[mp.groups(o,'body')]=True; ar=[i for i,n in enumerate(K.names) if any(q in n for q in('wrist','finger','metacarpal'))]; h=K.W[:,ar].sum(1)>.02; g=__import__('rt.garment',fromlist=['x']); u=np.zeros(len(v))
    for S in'LR': uu,r,q=g.armu(K,S,v); m=(np.sign(v[:,0])==(1 if S=='L' else -1)); u[m]=uu[m]
    if NECK=='high': return b&((neckline(v)>-.024)&(np.abs(v[:,0])<.085)&(v[:,2]>1.2)|h&(u>1.80))
    return b&((neckline(v)>-.026-.055*smooth(.088,.115,np.abs(v[:,0])))&(np.abs(v[:,0])<.20)&(v[:,2]>1.12)|h&(u>1.80))
def dress(o,K,P1,mats,res=2,skirt=True,quick=False,wind=None,hem=.012,cache=None,hemr=.40):
    """black wool gown: fitted bodice, narrow puffs gathered above the elbow, long sleeves, gathered skirt"""
    from rt import garment as g; nz=g.nz
    v=K.v; F=mp.faces(o); b=np.zeros(len(v),bool); b[mp.groups(o,'body')]=True; nm=K.names; col=lambda *q:K.W[:,[i for i,n in enumerate(nm) if any(x in n for x in q)]].sum(1); hand=col('wrist','finger','metacarpal'); aw=col('upperarm','lowerarm'); leg=col('upperleg','lowerleg','foot'); hd=col('neck','head','jaw')
    key=f'{ROOT}/assets/dress_{cache}.npz' if cache else None
    if key and os.path.exists(key): Z=np.load(key); X,Fc,cuv,U,isarm,Xr,XS,FS,cuS=[Z[k] for k in('X','F','cuv','U','isarm','Xr','XS','FS','cuS')]
    else:
        kp=b&(hand<.75)&(v[:,2]>.86)&(v[:,2]<1.36); f=F[kp[F].all(1)]; V,f,i0=g.compact(v,f,np.arange(len(v))); V,f=g.subd(V,f,res); ob=np.where(b&(hd<.6))[0]
        V,f=g.cut(V,f,neckline); V,f=g.cut(V,f,lambda p:.885-p[:,2])
        def au(p):
            u=np.full(len(p),-1.); 
            for S in'LR': uu,r,q=g.armu(K,S,p); m=(np.sign(p[:,0])==(1 if S=='L' else -1)); u[m]=uu[m]
            return u
        W=g.knnw(K,V,only=ob); arm=lambda W:W[:,[i for i,n in enumerate(nm) if any(x in n for x in('upperarm','lowerarm','wrist','metacarpal'))]].sum(1); V,f=g.cut(V,f,lambda p:(au(p)-1.90)*.18); W=g.knnw(K,V,only=ob); a=smooth(.25,.85,arm(W)); u=au(V); N=g.normals(V,f); bod=1-a
        X=g.lap(V,f,70,bod*smooth(-.002,-.02,neckline(V))*smooth(.06,.02,V[:,1]+.0)); X=X+N*(.0045*bod)[:,None]; bs=g.Body(o,K,np.where(b&(hand<.9))[0],F,1); bs.v=g.lap(bs.v,bs.f,26,smooth(.6,.2,bs.arm)*smooth(1.23,1.19,bs.v[:,2])*smooth(-.02,-.06,bs.v[:,1])); bs.pose(K.rest)
        for _ in range(3): i=bs.kd.query(X)[1]; d=((X-bs.p[i])*bs.n[i]).sum(1); m=d<.0035; X[m]+=bs.n[i][m]*(.0035-d[m])[:,None]
        Xr=X.copy(); cuv=np.zeros((len(V),3)); cuv[:,0]=np.arctan2(X[:,0],-(X[:,1]+.04))*.12; cuv[:,1]=X[:,2]
        for S in'LR':
            m=(np.sign(V[:,0])==(1 if S=='L' else -1))&(a>0); uu,r,q=g.armu(K,S,V[m]); rl=np.linalg.norm(r,axis=1); rn=r/rl[:,None]; ax=nz(K.rest[K.ix['lowerarm01.'+S]][:3,3]-K.rest[K.ix['upperarm01.'+S]][:3,3]); e1=nz(np.cross(ax,[0,1.,0])); e2=np.cross(ax,e1); ph=np.arctan2(r@e2,r@e1); pf=smooth(-.10,.12,uu)*smooth(.47,.36,uu); ez=.0042+.0165*pf+.0022*smooth(.5,.7,uu)*smooth(1.85,1.6,uu)+.002*np.exp(-((uu-1)/.15)**2); ga=np.exp(-((uu-.40)/.055)**2)+.9*np.exp(-((uu-.02)/.05)**2); ez=ez*(1+.20*np.sin(26*ph)*ga); am=a[m][:,None]; sh=K.rest[K.ix['upperarm01.'+S]][:3,3]; X[m]=V[m]+rn*(ez[:,None]*am)+(X[m]-V[m])*(1-am); qs=sh+(q-sh)*(1+.010*smooth(.45,.8,uu)+.012*smooth(0,.3,uu))[:,None]; Xr[m]=X[m]+(qs-q)*am
            cuv[m,0]=ph*.045*a[m]+cuv[m,0]*bod[m]; cuv[m,1]=(uu*.2+.5)*a[m]+cuv[m,1]*bod[m]
            if NECK=='high': ii=np.where(m)[0]; cuv[ii,0]=np.where(a[m]>.5,ph*.045,X[ii,2]); cuv[ii,1]=np.where(a[m]>.5,np.maximum((1.90-uu)*.19,.0),1.)
        if NECK=='high': tr=a<.5; cuv[tr,0]=X[tr,2]; cuv[tr,1]=1.
        nl=neckline(X); pin=(nl>-.010)|(X[:,2]<.925)|((a>.6)&((np.abs(u-.455)<.018)|(u>1.865))); isarm=a>.5
        ct=isarm&(u>.40); X=g.drape(K,bs,X,f,P1,.0032,np.where(pin)[0],W,move=10 if quick else 26,settle=10 if quick else 30,sub=10 if quick else 14,rest=Xr,ctag=ct,bend=2.5e-3,stretch=2e-8); Fc=f; U=u
        # ---- skirt
        nph,nr=264,84; ph=np.arange(nph)/nph*2*math.pi; zw=1.005; c=np.array([0,-.050]); kd=v[b&(aw<.2)&(hand<.1)&(np.abs(v[:,2]-zw)<.02)]; an=np.arctan2(kd[:,0]-c[0],-(kd[:,1]-c[1])); rr=np.hypot(kd[:,0]-c[0],kd[:,1]-c[1]); bn=np.array([rr[np.abs((an-t+math.pi)%(2*math.pi)-math.pi)<.22].max() for t in ph]); bn=np.convolve(np.r_[bn[-9:],bn,bn[:9]],np.ones(19)/19,'valid')+.003
        tz=np.linspace(0,1,nr)**1.12; XS=[]; cu=[]
        for t in tz: R=bn+(hemr-bn)*(.42*t**.55+.58*t)*1.0; pl=np.sin(ph*44+1.2*np.sin(ph*5))*(.0050*(1-t)**2*smooth(0,.04,t)+.004*t); R=R+pl+.012*smooth(0,.05,t); XS.append(np.c_[c[0]+R*np.sin(ph),c[1]-R*np.cos(ph),np.full(nph,zw+(hem-zw)*t)]); cu.append(np.c_[ph*.30,0*ph+t*zw,0*ph])
        XS=np.vstack(XS); cuS=np.vstack(cu); FS=g.grid_faces(nr,nph,wrapv=True)[:,::-1]; XSr=XS.copy()
        if skirt:
            lg=np.where(b&(hand<.1)&(aw<.2)&(v[:,2]<1.15))[0]; WS=g.knnw(K,XS,only=lg); bl=g.Body(o,K,lg,F,1); top=np.arange(nph*2)
            for q in(0,): WS[:]=WS[:nph].mean(0)[None]*0+WS
            WS=np.repeat(WS[:nph].mean(0)[None],len(XS),0); XS=g.drape(K,bl,XS,FS,P1,.006,top,WS,move=8 if quick else 16,settle=14 if quick else 60,sub=10 if quick else 12,rest=XSr,bend=6e-3,mass=.45,ground=.0,wind=wind,stretch=1e-7)
        if key: np.savez_compressed(key,X=X,F=Fc,cuv=cuv,U=U,isarm=isarm,Xr=Xr,XS=XS,FS=FS,cuS=cuS)
    tr=~isarm; cuv=cuv.copy(); cuv[tr]=np.c_[np.arctan2(Xr[tr,0],-(Xr[tr,1]+.04))*.12,1.+Xr[tr,2],0*Xr[tr,0]]
    out={}; wo,rb,vo,fm=mats[:4]; out['bodice']=g.cloth_obj('Gown',X,Fc,cuv,wo); out['skirt']=g.cloth_obj('Skirt',XS,FS,cuS,wo)
    N=g.normals(X,Fc); L=g.loops(g.rings(Fc,0)); info=[]
    for l in L[:4]:
        p=X[l].copy(); n=N[l].copy()
        for _ in range(140): p=p+.5*(.5*(np.roll(p,1,0)+np.roll(p,-1,0))-p); p=p-.53*(.5*(np.roll(p,1,0)+np.roll(p,-1,0))-p); n=.5*n+.25*(np.roll(n,1,0)+np.roll(n,-1,0))
        inn=X[l]-X[Fc].mean(1)[g.cKDTree(X[Fc].mean(1)).query(X[l])[1]]; 
        for _ in range(10): inn=.5*inn+.25*(np.roll(inn,1,0)+np.roll(inn,-1,0))
        info.append((l,p,nz(n),nz(inn)))
    kind=['neck' if (~isarm[l]).mean()>.5 and neckline(Xr[l]).mean()>-.05 else 'waist' if (~isarm[l]).mean()>.5 else 'cuff' for l,*_ in info]; print('loops',[(k,len(i[0])) for k,i in zip(kind,info)])
    for k,(l,p,n,d) in zip(kind,info):
        if k=='neck': out['neckpath']=(p,n,d)
        if k=='neck' and NECK!='high': out['bind']=g.binding(p+n*.0004,n,.0062,.0007,rb,'NeckRibbon'); out['frill']=g.frill(p-n*.0012,n,nz(d+n*.10),.0105,vo,'NeckFrill',.0072,.0015,flare=.0006,seed=3)
        if k=='cuff' and NECK=='high': out.setdefault('cuffpath',[]).append((p,n,d))
        elif k=='cuff': c=p.mean(0); out['cb'+str(len(out))]=g.binding(p+n*.0003,n,.0065,.0006,wo,'CuffRibbon'); out['cf'+str(len(out))]=g.frill(p-n*.0010,n,nz(d+n*.45),.0165,vo,'CuffFrill',.0066,.0030,flare=.0035,seed=5+len(out))
    # waist ribbon over the skirt gathers
    nph=264; p=XS[:nph].copy(); n=nz(np.c_[p[:,:2]-p[:,:2].mean(0),0*p[:,0]]); r=p+n*.002; 
    for _ in range(20): r=.5*r+.25*(np.roll(r,1,0)+np.roll(r,-1,0))
    out['sash']=g.binding(r+n*.0025+np.array([0,0,.004]),n,.024,.0016,rb,'Sash')
    # jet buttons down the front
    fr=(~isarm)&(np.abs(Xr[:,0])<.004)&(Xr[:,1]<-.05); q=X[fr]; qn=N[fr]; o_=np.argsort(-q[:,2]); q=q[o_]; qn=qn[o_]; z=np.linspace(q[0,2]-.014,1.015,10)
    import bmesh
    for j,zz in enumerate(z):
        w=np.abs(q[:,2]-zz)<.006; 
        if not w.any(): continue
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=.0042); me=D.meshes.new('Button'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mats[4] if len(mats)>4 else rb); x=link(D.objects.new('Button',me)); nn=nz(qn[w].mean(0)); x.location=q[w].mean(0)+nn*.0016; x.rotation_mode='QUATERNION'; x.rotation_quaternion=Vector(nn).to_track_quat('Z','Y'); x.scale=(1,1,.6); out[f'bt{j}']=x
    if fm is not None:
        rng=np.random.default_rng(8); out['fz']=g.fuzzcloth(out['bodice'],70000,rng,fm)
    return out

POSE=dict(C=(-.01,-.30,1.26),sd=(-.12,-.12,1),gap=(.066,.160),pref=((-.5,-.8,0),(.6,-.75,0)),poles=((.0,.3,-1),(-.5,.25,-1)))
def choker(K,V,mat,z=1.338,w=.011):
    from rt import garment as g
    v=K.v; c=np.array([0,-.018]); m=(np.abs(v[:,2]-z)<.012)&(np.abs(v[:,0])<.07); q=v[m]; an=np.arctan2(q[:,0]-c[0],-(q[:,1]-c[1])); r=np.hypot(q[:,0]-c[0],q[:,1]-c[1]); t=np.arange(120)/120*2*math.pi; R=np.array([np.average(r,weights=np.exp(-(((an-x+math.pi)%(2*math.pi)-math.pi)/.16)**2)) for x in t]); p=np.c_[c[0]+R*np.sin(t),c[1]-R*np.cos(t),np.full(120,z)+.004*np.cos(t)]
    for _ in range(4): p=.5*p+.25*(np.roll(p,1,0)+np.roll(p,-1,0))
    b=np.where(v[:,2]>1.25)[0]; n=g.nz(np.c_[np.sin(t),-np.cos(t),0*t]); W=g.knnw(K,p,only=b); P=g.lbs(K,p+n*.0018,W,K.P); Q=g.lbs(K,p+n*.01,W,K.P); return g.binding(P,g.nz(Q-P),w,.0009,mat,'Choker'),P[0],g.nz(Q-P)[0]
def rose_(C,sd,fog=True,drop=None,rot=(50,-9,8),Rr=.0345,seed=17,k=.82,dry=.62):
    from rt import flower, nature as nt
    Rm=flower.redmat(fog=fog,dry=dry,k=k); fr=np.random.default_rng(seed); gm=material('Calyx',lambda N:N.prin(N.add(.03,N.mul(N.noise(N.obj(),80,4),.07)),.6,.3,normal=N.bump(N.noise(N.obj(),700,3),.3,.0004)),fog=fog); rs=flower.rose(Rm,fr,Rr,1.,drop=drop); sep=None
    if drop is not None: rs,sep=rs
    sp=flower.sepals(gm,fr,Rr); root=empty('Bloom',tuple(C)); root.rotation_euler=[math.radians(x) for x in rot]; rs.parent=root; sp.parent=root; B=np.array(Euler(root.rotation_euler).to_matrix())@np.array([0,0,-.027])+C; ax=np.array(Euler(root.rotation_euler).to_matrix())@np.array([0,0,-1.]); E1=C-sd*.064; T0=ax*.050; T1=-sd*.058; H_=lambda t:B*(2*t**3-3*t*t+1)+T0*(t**3-2*t*t+t)+E1*(3*t*t-2*t**3)+T1*(t**3-t*t); S=[*[H_(t) for t in(0,.2,.4,.6,.8,1.)],C-sd*.09,C-sd*.15,C-sd*.215,C-sd*.262+np.array([.003,.002,0])]; out=[root,rs,sp,nt.tube_mesh('Stem',[(np.array(S),np.array([.0030,.0027,.0025,.0025,.0025,.0025,.0026,.0026,.0025,.0024]),0)],gm,sides=12,seg=6)]
    e1=np.cross(sd,[1.,0,0]); e1/=np.linalg.norm(e1); e2=np.cross(sd,e1)
    for q,a in((.078,2.2),(.112,.6),(.120,3.9),(.205,1.3),(.222,4.2),(.243,2.9)):
        r=e1*math.cos(a)+e2*math.sin(a); p=C-sd*q; out.append(nt.tube_mesh('Thorn',[(np.array([p+r*.0018-sd*-.0022,p+r*.0045,p+r*.0088-sd*.0016]),np.array([.0021,.0012,.00015]),0)],gm,sides=10,seg=4))
    return out,sep
POSE10=dict(yaw=6.,C=(-.088,-.285,1.305),sd=(-.10,-.16,1),gap=(.066,.160),pref=((-.5,-.8,0),(.6,-.75,0)),poles=((.2,.3,-1),(-.6,.25,-1)),head=(-34.,20.,4.),lid=13.,cur=4.5)
POSEG=dict(C=(-.01,-.30,1.235),sd=(-.12,-.12,1),gap=(.066,.160),pref=((-.5,-.8,0),(.6,-.75,0)),poles=((.0,.3,-1),(-.5,.25,-1)),head=(-19.,1.,3.5),lid=-5.2)
def gothic(O,K,V,v0,sf,fullob,bo,rng,fog,quick,ms,nhair,yawh,cache,seed=2,hairy=True,mant=True):
    """pearl band, parted hair, lace, velvet mantle"""
    from rt import gothic as go, hair, garment as g
    o=O['o']; X=K.xf('head'); Rm=X[:3,:3]; e=(v0[mp.groups(o,'helper-l-eye')].mean(0)+v0[mp.groups(o,'helper-r-eye')].mean(0))/2; sc=sf.r[sf.a['mscalp']>.42]; yf=sc[np.abs(sc[:,0])<.02][:,1].min(); top=sc[:,2].max(); c0=np.array([0,e[1]+.073,e[2]+.034]); gold,prl=go.oldgold(fog),go.pearl(fog)
    H=hair.hairmat('LavenHair',(.011,.0092,.0085),fog=fog); col=hair.Surf([fullob,bo]); col2=col
    O['band'],(bp,bn,ba)=go.headband(sf,X,c0,-.24,.0078,rng,gold,prl)
    la=go.lacemat('LaceRuff',h=.057,fog=fog); lb=go.lacemat('LaceCuff',h=.030,fog=fog,cell=.0026); p,n,d=O['dress']['neckpath']; up=nz_(d*.35+np.array([0,0,1.])); O['ruff']=[go.ruff(p-n*.0025,n,up,.060,la,'RuffA',wave=.036,amp=.0165,lean=.80,seed=seed),go.ruff(p+n*.0012,n,nz_(up*.55+n*.75),.054,la,'RuffB',wave=.033,amp=.0150,lean=1.25,droop=.60,seed=seed+5)]
    for i,(p,n,d) in enumerate(O['dress'].get('cuffpath',[])): O['ruff'].append(go.ruff(p-n*.0012,n,nz_(d),.030,lb,f'CuffLace{i}',wave=.022,amp=.0065,lean=.32,seed=seed+9+i))
    def locks(inner=None):
        if hairy: O['hair']=go.gothichair(dict(X=X,e=e,yf=yf,top=top),K,V,v0,sf,col,rng,H,n=nhair,inner=inner)
    if not mant: return locks()
    key=f'{ROOT}/assets/mantle_{cache}.npz'; vm=go.velvet('MantleVelvet',fog=fog); bs=g.Body(o,K,np.where(body_(o,K))[0],mp.faces(o),1); bs.pose(K.P); W=bs.W; nm=K.names; cs=lambda *q:W[:,[i for i,n_ in enumerate(nm) if any(x in n_ for x in q)]].sum(1); sca=g.cKDTree(v0).query(bs.v)[1]; hd=ms[sca]; bs.fat=.0015+.0105*smooth(.2,.8,hd)+.0055*cs('spine','clavicle','shoulder','breast')+.010*cs('upperarm')+.006*cs('lowerarm')+.030*np.exp(-((bs.v[:,2]-1.335)/.028)**2)*(np.abs(bs.v[:,0])<.075)
    tp=Rm@(c0+np.array([0,.030,.075]))+X[:3,3]; i=bs.kd.query(tp)[1]; tp=bs.p[i]+bs.n[i]*(bs.fat[i]+.006)
    rb_=lambda x:(lambda i:bs.p[i]+bs.n[i]*(bs.fat[i]+.008))(np.argmin(((bs.v-np.array([x,-.085,1.225]))**2).sum(1)+9*(bs.v[:,1]>-.04))); ties=[((-.405,.03),rb_(-.125)),((.415,.03),rb_(.135))]
    O['mantle'],O['mX'],O['mF'],O['mn']=go.mantle(K,bs,None,None,X,tp,math.radians(yawh*.25+4),vm,y0=.050,ties=ties,quick=quick,key=key,seed=seed)
    mo=O['mantle']; [setattr(m,'show_viewport',False) for m in mo.modifiers]; bpy.context.view_layer.update(); ms_=hair.Surf(mo); ms_.n*=np.sign(((ms_.p-K.h('spine01'))*ms_.n).sum(1).mean()); [setattr(m,'show_viewport',True) for m in mo.modifiers]; locks(ms_)
def nz_(a): return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def body_(o,K): b=np.zeros(len(K.v),bool); b[mp.groups(o,'body')]=True; return b
def build(fog=True,cache='main',pose=POSEG,nhair=64000,fz=26000,quick=False,skirt=True,cloth=None,hair_=True,look=None,style='gothic',mant=True,hem=.012,hemr=.40,drop=None):
    from rt import skin as sk, hair, garment as g
    o,a=base(); K=skel.Skel(o,a); body=mp.groups(o,'body'); v0=K.v; L=sk.landmarks(o,v0); mz=sk.maps(o,v0,L); ms=np.zeros(len(v0)); ms[mp.groups(o,'scalp',.3)]=1; mz['mscalp']=ms; C,sd=posed(K,**pose); V=K.skin(); o.hide_render=True; a.hide_render=True; O={}
    hm,tl=sk.handmaps(K); mz.update(hm); S=sk.skin(fog=fog,hand=tl,hands=.10); O['o']=o; O['body'],O['used']=mp.extract(o,V,skinmask(o,K),'LavenSkin',S,rest=v0,extra=mz,levels=3); O['eyes']=eyes_(o,K,V,v0,fog,look=look)
    rb=g.silk('Ribbon',.010,fog); from rt import gothic as go
    mats=cloth or (go.velvet('GownVelvet',fog=fog) if style=='gothic' else g.wool('GownWool',(.021,.0205,.020),.0011,fog=fog),rb,g.voile('Voile',.022,fog),hair.hairmat('WoolFuzz',(.10,.10,.10),.5,.6,0,.4,fog),material('Jet',lambda N:N.prin(.006,.08,.6,coat=.6,coatr=.03),fog=fog)); O['dress']=dress(o,K,K.P.copy(),mats,quick=quick,cache=cache,skirt=skirt,hem=hem,hemr=hemr); 
    if style!='gothic': ch,p0,n0=choker(K,V,rb); O['choker']=ch
    full,_=mp.extract(o,V,body,'tmpfull',None,rest=v0,extra={'mscalp':ms,'mlip':mz['mlip']},levels=2); full.modifiers[0].levels=2; bo=O['dress']['bodice']; [setattr(m,'show_viewport',False) for m in bo.modifiers]; sf=hair.Surf(full,('mscalp','mlip')); col=hair.Surf([full,bo]); rng=np.random.default_rng(4); O['face']=facehair(o,K,V,v0,sf,rng,fog,fz)
    if style=='gothic': gothic(O,K,V,v0,sf,full,bo,rng,fog,quick,ms,nhair if hair_ else 0,pose['head'][0],cache,hairy=hair_,mant=mant)
    elif hair_: O['hair']=tresses(o,K,V,v0,sf,col,rng,n=nhair,fog=fog)
    D.objects.remove(full); [setattr(m,'show_viewport',True) for m in bo.modifiers]; O['rose'],O['sep']=rose_(C,sd,fog,drop=drop); O['C']=C; O['sd']=sd; O['K']=K; O['V']=V; O['o']=o
    # no bare solver meshes in the file
    return O
