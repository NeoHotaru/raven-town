"""the townspeople: MPFB2 anatomy, weight-shifted poses, strand hair and beards, wool clothes solved on the posed skeleton"""
from rt.core import *
from rt import mp,skel,skin as sk,hair,eyes,garment as g
from rt.skel import rotm
from scipy.spatial import cKDTree
import laven
nz=g.nz; D2R=math.radians
def frames_(X,F,e):
    n=g.normals(X,F); t=X[e]-X; t=nz(t-n*(t*n).sum(1)[:,None]); return np.stack([t,np.cross(n,t),n],2)
def pose_hand(K,S,wr,fd,pn,pole,curl=(20,24,14),thumb=(8,10)):
    """wrist position, finger heading fd, palm normal pn (world)"""
    h=lambda b:K.rest[K.ix[b+'.'+S]][:3,3]; f0=nz(h('finger3-1')-h('wrist')); p0=K.flex['palm.'+S]; p0=nz(p0-f0*(p0@f0)); fd=nz(np.asarray(fd,float)); pn=np.asarray(pn,float); pn=nz(pn-fd*(pn@fd)); A=np.stack([f0,p0,np.cross(f0,p0)],1); B=np.stack([fd,pn,np.cross(fd,pn)],1); K.arm(S,np.asarray(wr,float),B@A.T,pole)
    for f in(2,3,4,5): K.curl(S,f,np.array(curl)*(1+.10*(f-2)))
    for j,a in((2,thumb[0]),(3,thumb[1])): b=f'finger1-{j}.{S}'; K.turn(b,K.P[K.ix[b]][:3,:3]@K.flex[b],a)
def walk(s,t,v=.80,freq=.86,stoop=7.,head=(0.,7.,0.),arms='cloak'):
    """in-place walking cycle (the root moves at v): planted heel-to-toe stance, lifted swing, pelvis sway and counter-turn"""
    K=s.K; K.P=K.rest.copy(); w=2*math.pi*freq; an={S:K.h('foot.'+S) for S in'LR'}; st=.62; step=v/freq; K.move('root',(.020*math.sin(w*t),-.01,-.044-.014*math.cos(2*w*t-2*w*.21/freq))); K.rot('root',rotm((0,0,1),D2R(5*math.cos(w*t))),about=K.h('spine05')); K.rot('root',rotm((0,1,0),D2R(2.6*math.sin(w*t))),about=K.h('spine05'))
    for b,k in(('spine04',.5),('spine03',.8),('spine02',1.2),('spine01',1.5)): K.turn(b,(1,0,0),stoop/4*k); K.turn(b,(0,0,1),-2.3*math.cos(w*t)); K.turn(b,(0,1,0),-.7*math.sin(w*t))
    for b,k in(('neck01',.3),('neck02',.2),('head',.5)): K.turn(b,(1,0,0),(head[1]+.8*math.sin(2*w*t))*k); K.rot(b,rotm((0,0,1),D2R(head[0]*k)))
    for S,ph,sg in(('L',0.,1),('R',.5,-1)):
        u=(t*freq+ph+.31)%1.; a=an[S].copy(); a[0]*=.55
        if u<st: q=u/st; y=-step*st*(.5-q); lift=.0; pit=np.interp(q,[0,.12,.62,1],[-16,0,0,38])
        else: q=(u-st)/(1-st); y=step*st*(.5-(q*q*(3-2*q))); lift=.060*math.sin(math.pi*q)**1.2; pit=np.interp(q,[0,.35,.8,1],[38,24,-12,-16])
        a[1]+=y; a[2]+=lift+.192*math.sin(D2R(max(pit,0)))+.050*math.sin(D2R(max(-pit,0))); K.leg(S,a,7.,-pit,(sg*.08,-1,0))
    if arms=='swing':
        for S,sg,ph in(('L',1,math.pi),('R',-1,0.)): s.hang(S,(.235,-.07+.10*math.cos(w*t+ph),.90),(24,30,18))
    laven.lids(K,6.,-2.); return s
OLD={'nose/nose-hump-incr':.30,'nose/nose-scale-vert-incr':.10,'eyes/*-eye-bag-incr':.45,'eyes/*-eye-scale-decr':.10,'mouth/mouth-angles-down':.25,'cheek/*-cheek-volume-decr':.25,'cheek/*-cheek-bones-incr':.25,'asym/asym-brown-1-l':.35,'asym/asym-mouth-1-l':.35,'asym/asym-nose-2-r':.35,'asym/asym-jaw-1-l':.30}
class Folk:
    def __init__(s,name='Folk',gender=1.,age=.8,muscle=.5,weight=.55,prop=.45,height=.5,cup=.4,targets=OLD,seed=0,fog=True,lod=0,tone=(.40,.265,.205),wr=.85,bald=True):
        s.bald=bald
        s.name=name; s.rng=np.random.default_rng(seed); s.seed=seed; s.fog=fog; s.lod=lod; s.o,s.a=mp.human(name,gender=gender,age=age,muscle=muscle,weight=weight,prop=prop,height=height,cup=cup,targets=targets); s.K=skel.Skel(s.o,s.a); s.v0=s.K.v; s.L=sk.landmarks(s.o,s.v0); s.b=np.zeros(len(s.v0),bool); s.b[mp.groups(s.o,'body')]=True; s.F=mp.faces(s.o); s.out=[]; s.lb=[]; s.fol=[]; s.dyn=[]; s.seq=None; s.P0=None; s.o.hide_render=s.a.hide_render=True; s.tone=tone; s.wr=wr; nm=s.K.names; s.col=lambda *q:s.K.W[:,[i for i,n in enumerate(nm) if any(x in n for x in q)]].sum(1); s.H=s.v0[s.b][:,2].max()
    def h0(s,b): return s.K.rest[s.K.ix[b]][:3,3]
    # ------------------------------------------------------------ pose
    def stand(s,shift=.035,roll=3.,stoop=12.,side=-4.,twist=6.,head=(10.,26.,-5.),feet=((.02,10),(-.06,22)),shrug=3.,stance=.62):
        """shift: pelvis towards the standing leg (+ = left), roll: pelvic tilt, stoop: spine flexion, side: lateral bend, twist: shoulders, head=(turn,bow,tilt), feet=((forward,toe-out) L, R)"""
        K=s.K; K.P=K.rest.copy(); an={S:K.h('foot.'+S) for S in'LR'}; sg=np.sign(shift) or 1; K.move('root',(shift,.0016*stoop,-.012-abs(roll)*.0012)); K.rot('root',rotm((0,1,0),D2R(-sg*abs(roll))),about=K.h('spine05'))
        for b,k in(('spine04',.5),('spine03',.8),('spine02',1.2),('spine01',1.5)): K.turn(b,(1,0,0),stoop/4*k); K.turn(b,(0,1,0),side/4+sg*abs(roll)/4); K.turn(b,(0,0,1),twist/4)
        for S,c in(('L',1),('R',-1)): K.turn('clavicle.'+S,(0,0,1),-c*stoop*.22); K.turn('clavicle.'+S,(0,1,0),c*(-shrug*.3+stoop*.10))
        hy,hp,hr=head
        for b,k in(('neck01',.2),('neck02',.2),('neck03',.15),('head',.45)): K.rot(b,rotm((0,0,1),D2R(hy*k)))
        yw=D2R(hy+twist); sx=np.array([math.cos(yw),math.sin(yw),0]); f=np.array([math.sin(yw),-math.cos(yw),0])
        for b,k in(('neck01',.30),('neck02',.22),('head',.48)): K.turn(b,sx,hp*k)
        K.turn('head',f,hr)
        for S,(fy,to) in zip('LR',feet): q=an[S].copy(); q[0]*=stance; q[1]-=fy; K.leg(S,q,to,pole=((.25 if S=='L' else -.25),-1,0))
        return s
    def lids(s,up=8.,lo=-2.): laven.lids(s.K,up,lo); return s
    def hang(s,S,wr=(.30,-.06,.86),curl=(18,26,16)):
        sg=1 if S=='L' else -1; K=s.K; K.arm(S,np.array([wr[0]*sg,wr[1],wr[2]]),None,(sg*.4,1.,0));
        for f in(2,3,4,5): K.curl(S,f,np.array(curl)*(1+.12*(f-2)))
        return s
    # ------------------------------------------------------------ skin, eyes, face hair
    def flesh(s,hands=1.,gaze=(0.,0,-.25),look=None,keep=None,levels=None,neck=.095):
        o,K,v0=s.o,s.K,s.v0; s.V=K.skin(); mz=sk.maps(o,v0,s.L); ms=np.zeros(len(v0)); ms[mp.groups(o,'scalp',.3)]=1; mz['mscalp']=ms; hm,tl=sk.handmaps(K); mz.update(hm); s.mz=mz; hand=s.col('wrist','finger','metacarpal')>.02; keep=s.b&((v0[:,2]>s.L['chin'][2]-neck)|hand) if keep is None else keep
        S=sk.skin(s.name+'Skin',tone=s.tone,age=s.wr,dark=1.1,pore=1.15,fog=s.fog,hand=tl,hands=hands,scalp=.10 if s.bald else .6); s.skinob,s.skinu=mp.extract(o,s.V,keep,s.name+'Flesh',S,rest=v0,extra=mz,levels=levels or (3 if s.lod==0 else 2)); s.add(s.skinob); X=K.xf('head'); Rm=X[:3,:3]; s.X=X; f=Rm@np.array([0,-1.,0]); sx=Rm[:,0]; up=Rm[:,2]; M=(eyes.eyemat(s.fog),eyes.cornea(False))
        for c_ in'lr': i=mp.groups(o,f'helper-{c_}-eye'); c=s.V[i].mean(0); r=np.linalg.norm(v0[i]-v0[i].mean(0),axis=1).mean()*.995; s.out+=eyes.eyeball(c,(f+sx*gaze[0]+up*gaze[2]) if look is None else np.asarray(look,float)-c,r,mats=M)
        full,_=mp.extract(o,s.V,s.b,'tmpf',None,rest=v0,extra={'mscalp':ms,'mlip':mz['mlip']},levels=2); full.modifiers[0].levels=2 if s.lod==0 else 1; s.sf=hair.Surf(full,('mscalp','mlip')); D.objects.remove(full); s.rk=cKDTree(s.sf.r); return s
    def add(s,*q):
        for x in q: s.out.append(x)
        return q[0]
    def sq(s,r): return s.rk.query(r,workers=-1)[1]
    def brows(s,mat,n=420,thick=.00005,L=(.008,.014),drop=0.,lash=True):
        K=s.K; X=s.X; Rm=X[:3,:3]; f=Rm@np.array([0,-1.,0]); sx=Rm[:,0]; bl=s.V[s.b]; lm=hair.hairmat(s.name+'Lash',(.016,.014,.013),.30,.40,.08,.3,s.fog)
        for S in'lr':
            i=mp.groups(s.o,f'helper-{S}-eye'); c0=s.v0[i].mean(0); c=s.V[i].mean(0); r=np.linalg.norm(s.v0[i]-c0,axis=1).mean()*.995; sg=1 if S=='l' else -1
            if s.lod==0 and lash: s.add(hair.lashes(s.sf,c0,r,(sx,X[:3,2],f),sg,lm,s.rng,up=(.0048,.0070),lo=(.0018,.0030),n=(120,60))); s.add(*eyes.wet(c,r,f,bl,sx*-sg,s.fog,rest=(s.sf,c0))[:2])
            A=np.array([(-.0172,-.02,.0180),(-.0085,-.02,.0192),(.003,-.02,.0202),(.0140,-.018,.0192),(.0262,-.010,.0130)]); A[:,2]-=drop; A[:,0]*=sg; A=c0+A; A=(Rm@catmull(A,30).T).T+X[:3,3]
            for _ in(0,1): d,n_,_=s.sf.sd(A); A=A-n_*d[:,None]
            s.add(hair.brow(s.sf,A,s.rng,mat,n=n,wid=.0046,lmin=L[0],lmax=L[1],thick=thick))
        return s
    def strands(s,name,dens,flow,n,L,mat,steps=14,off=.002,locks=90,fine=900,amt=(.6,.5),curl=.002,flyk=.03,G=(0,0,-1.),keep=.5,flowk=.05,r=.00005,ng=700):
        """generic short hair. dens(rest)->0..1, flow(rest)->rest-space direction, L (lo,hi) or fn(rest,rng)"""
        sf=s.sf; rng=s.rng; d=dens(sf.r); mask=d>.02; P,N,R=sf.sample(int(n*2.2),mask,rng); k=rng.random(len(R))<dens(R); P,N,R=P[k][:n],N[k][:n],R[k][:n]; m=len(P); Rm=s.X[:3,:3]; ng=min(ng,max(m//3,4)); q=rng.choice(m,ng,replace=False); Ls=(L(R,rng) if callable(L) else rng.uniform(*L,m)); Fl=(Rm@nz(flow(R)).T).T; Gd=hair.drape(sf,P[q],N[q],lambda p:Fl[q],Ls[q],steps,off*rng.uniform(.3,1.2,ng),flowk=flowk,keep=keep,G=G); Gd=hair.smoothc(Gd,2,2); C=hair.children(Gd,R[q],R,P,rng,k=3); t=np.linspace(0,1,steps); locks=min(locks,m//4); fine=min(fine,m//3); C,i1=hair.clump(C,R,locks,rng,amt[0],.9,.08); C,i2=hair.clump(C,R,fine,rng,amt[1],1.,.1)
        C+=hair.wob(rng,locks,steps,(.6,1.8))[i1]*(curl*1.6*t**1.1)[None,:,None]+hair.wob(rng,fine,steps,(.8,2.4))[i2]*(curl*t)[None,:,None]+hair.wob(rng,m,steps,(.8,3.))*(np.where(rng.random(m)<flyk*3,curl*1.8,curl*.35)[:,None]*t[None])[...,None]
        p=C[:,2:].reshape(-1,3); C[:,2:]=sf.push(p,.0005).reshape(m,steps-2,3); C=laven.resamp(C,t[None]*rng.uniform(.75,1.,m)[:,None]); return s.add(hair.curves(s.name+name,C,hair.taper(steps,r,1.,.3,3.),mat))
    def hairs(s,style='short',mat=None,n=24000,L=(.035,.06),off=.0045,hat=False):
        e=s.L['e']; top=s.L['top']; k=1 if s.lod==0 else .22; yf=e[1]-.005
        def dens(r):
            d=smooth(.30,.65,s.sf.a['mscalp'][s.sq(r)]); nn=.10*fbm(r*55,2,3)
            if style=='bald': z=(r[:,2]-e[2])/(top-e[2]); d=d*smooth(.62,.42,z+nn-.35*smooth(e[1]+.09,e[1]+.17,r[:,1]))
            elif style=='recede': q=r[:,1]-yf; z=(r[:,2]-e[2])/(top-e[2]); d=d*np.maximum(smooth(.030,.055,q+nn*.05+.010*np.cos(r[:,0]*60)),smooth(.62,.45,z))*(1-.35*smooth(.8,1.,z))
            return d*(smooth(e[2]+.050,e[2]+.034,r[:,2]) if hat else 1.)
        fl=lambda r:np.c_[np.sign(r[:,0])*.35+r[:,0]*6,.30+0*r[:,0]+.35*smooth(yf+.02,yf+.1,r[:,1]),-.75+0*r[:,0]]
        if style in('swept','bun'): fl=lambda r:np.c_[-r[:,0]*3,1.+0*r[:,0],.10-.5*smooth(e[2]+.02,e[2]+.09,r[:,2])]; L=(.10,.14)
        return s.strands('Hair',dens,fl,int(n*k),L,mat,steps=16,off=off,locks=170,fine=1500,curl=.0024,r=.00005 if s.lod==0 else .00011,flowk=.09 if style in('swept','bun') else .045)
    def beard(s,mat,L=(.022,.045),full=1.,n=15000,must=True):
        e,lip,chin,nose=s.L['e'],s.L['lip'],s.L['chin'],s.L['nose']; lw=s.L['lipw']; k=1 if s.lod==0 else .22; rr=.000055 if s.lod==0 else .00012; ml=lambda r:s.sf.a['mlip'][s.sq(r)]
        def dens(r):
            ax=np.abs(r[:,0]-e[0]); y=r[:,1]; z=r[:,2]; n_=.006*fbm(r*70,2,5); side=np.interp(y,[lip[1]+.012,lip[1]+.035,e[1]+.055,e[1]+.085],[lip[2]+.004,lip[2]+.010,lip[2]+.036,e[2]-.004]); d=smooth(.004,-.004,z-side+n_)*smooth(chin[2]-.045,chin[2]-.022,z+n_)*smooth(e[1]+.098,e[1]+.080,y+n_); li=np.exp(-((ax/(lw*1.02))**4)-((z-lip[2])/.0085)**4)*(y<lip[1]+.03); d=d*(1-li)*(1-.65*np.exp(-((ax-.013)/.008)**2-((z-lip[2]+.014)/.006)**2)*(y<lip[1]+.02)); return d*(ml(r)<.2)*full
        fl=lambda r:np.c_[(r[:,0]-e[0])*4,-.35+0*r[:,0]-.4*smooth(lip[1]+.04,lip[1],r[:,1]),-1.+0*r[:,0]]
        ln=lambda r,rng:rng.uniform(*L,len(r))*(.55+.6*smooth(lip[2]+.01,chin[2],r[:,2])); s.strands('Beard',dens,fl,int(n*k),ln,mat,steps=12,off=.004,locks=130,fine=1300,amt=(.55,.5),curl=.0038,r=rr,flowk=.03,keep=.55,ng=900)
        if must:
            def dm(r): ax=np.abs(r[:,0]-e[0]); zt=nose[2]-.0125-.25*ax; zb=lip[2]+.005-.35*np.maximum(ax-.012,0); return smooth(zt,zt-.004,r[:,2])*smooth(zb-.006,zb,r[:,2])*smooth(lw*1.28,lw*1.02,ax)*(r[:,1]<lip[1]+.022)*(ml(r)<.25)
            s.strands('Moustache',dm,lambda r:np.c_[np.sign(r[:,0]-e[0])*(.5+18*np.abs(r[:,0]-e[0])),-.25+0*r[:,0],-.95+0*r[:,0]],int(3600*k),(.012,.022),mat,steps=9,off=.0035,locks=36,fine=260,amt=(.5,.5),curl=.0018,r=rr,flowk=.02,keep=.5,ng=300)
        return s
    # ------------------------------------------------------------ clothes
    def arms_u(s,p):
        u=np.full(len(p),-1.)
        for S in'LR': uu,r,q=g.armu(s.K,S,p); m=(np.sign(p[:,0])==(1 if S=='L' else -1)); u[m]=uu[m]
        return u
    def tunic(s,mat,neck=None,hem=None,ease=.010,sleeve=.013,cuff=1.90,peplum=.020,res=None,thick=.0022,name='Doublet',move=22,settle=26,slack=.012,waist=False):
        K=s.K; v=s.v0; hand=s.col('wrist','finger','metacarpal'); hd=s.col('head','jaw'); zn=s.h0('neck01')[2]; hip=s.h0('upperleg01.L')[2]; hem=hip-.03 if hem is None else hem; neck=neck or (lambda p:p[:,2]-(zn+.012+.45*(p[:,1]+.02))); res=res if res is not None else (2 if s.lod==0 else 1)
        kp=s.b&(hand<.75)&(v[:,2]>hem-.03)&(v[:,2]<zn+.075)&(hd<.9); f=s.F[kp[s.F].all(1)]; V,f=g.compact(v,f); V,f=g.subd(V,f,res); ob=np.where(s.b&(hd<.6))[0]; V,f=g.cut(V,f,neck); V,f=g.cut(V,f,lambda p:hem-p[:,2]); W=g.knnw(K,V,only=ob); ai=[i for i,n in enumerate(K.names) if any(x in n for x in('upperarm','lowerarm','wrist','metacarpal'))]; V,f=g.cut(V,f,lambda p:(s.arms_u(p)-cuff)*.2); W=g.knnw(K,V,only=ob); a=smooth(.25,.85,W[:,ai].sum(1)); u=s.arms_u(V); bod=1-a
        X=g.lap(V,f,26,bod*smooth(-.002,-.03,neck(V))); N=g.normals(X,f); wz=s.h0('spine04')[2]; X=X+N*(ease*bod)[:,None]; fl=smooth(wz,hem,X[:,2])*bod; X[:,:2]+=N[:,:2]*(peplum*fl)[:,None]; bs=g.Body(s.o,K,np.where(s.b&(hand<.9)&(v[:,2]>hem-.12))[0],s.F,1); bs.v=g.lap(bs.v,bs.f,30,smooth(.6,.2,bs.arm)*smooth(zn-.03,zn-.08,bs.v[:,2])*smooth(.0,-.05,bs.v[:,1])); bs.pose(K.rest)
        for _ in range(3): i=bs.kd.query(X)[1]; d=((X-bs.p[i])*bs.n[i]).sum(1); m=d<ease*.6; X[m]+=bs.n[i][m]*(ease*.6-d[m])[:,None]
        Xr=X.copy(); cuv=np.zeros((len(V),3)); cuv[:,0]=np.arctan2(X[:,0],-(X[:,1]+.02))*.15; cuv[:,1]=X[:,2]
        for S in'LR':
            m=(np.sign(V[:,0])==(1 if S=='L' else -1))&(a>0); uu,r,q=g.armu(K,S,V[m]); rl=np.linalg.norm(r,axis=1); rn=r/rl[:,None]; ax=nz(s.h0('lowerarm01.'+S)-s.h0('upperarm01.'+S)); e1=nz(np.cross(ax,[0,1.,0])); e2=np.cross(ax,e1); ph=np.arctan2(r@e2,r@e1); ez=sleeve*(.50+.50*smooth(1.9,1.3,uu))+.002*fbm(np.c_[np.cos(ph)*2,np.sin(ph)*2,uu*4+s.seed],2,3); am=a[m][:,None]; X[m]=V[m]+rn*(ez[:,None]*am)+(X[m]-V[m])*(1-am); sh=s.h0('upperarm01.'+S); qs=sh+(q-sh)*(1+slack); Xr[m]=X[m]+(qs-q)*am; cuv[m,0]=ph*.05*a[m]+cuv[m,0]*bod[m]; cuv[m,1]=(uu*.24+.5)*a[m]+cuv[m,1]*bod[m]
        pin=(neck(X)>-.014)|((a>.6)&(u>cuff-.05))|(waist&(np.abs(X[:,2]-wz-.02)<.016)&(a<.3)); ct=(a>.5)&(u>.4); X=g.drape(K,bs,X,f,K.P.copy(),ease*.45,np.where(pin)[0],W,move=move if s.lod==0 else 14,settle=settle if s.lod==0 else 14,sub=12 if s.lod==0 else 9,rest=Xr,ctag=ct,pair=ease*.45+.010,bend=3e-3,stretch=3e-8,mass=.5,log=False)
        s.tun=(X,f); s.tunr=(Xr,a); o=g.cloth_obj(s.name+name,X,f,cuv,mat,thick=thick,sub=1 if s.lod==0 else 0); s.add(o); s.tunob=o; L=g.loops(g.rings(f,0)); N=g.normals(X,f); s.loops=[]; s.fol.append((o,X))
        for l in L[:4]: ua=s.arms_u(Xr[l]).mean(); s.loops.append(('cuff' if a[l].mean()>.5 else 'neck' if neck(Xr[l]).mean()>-.05 else 'hem',X[l],N[l]))
        return s
    def buttons(s,mat,n=15,r=.0058):
        """cloth-covered buttons down the front, with the worked edge of the opening"""
        X,f=s.tun; Xr,a=s.tunr; N=g.normals(X,f); fr=(a<.3)&(Xr[:,1]<-.02)&(np.abs(Xr[:,0])<.012); w=s.h0('spine04')[2]; zt=Xr[fr][:,2].max()-.010; zz=np.linspace(zt,w+.01,n); P=[]
        for z in np.linspace(zt,w+.005,120): k=np.exp(-((Xr[fr][:,2]-z)/.006)**2-((Xr[fr][:,0])/.005)**2); k/=k.sum(); P.append(np.r_[(X[fr]*k[:,None]).sum(0),(N[fr]*k[:,None]).sum(0),z])
        P=np.array(P); P[:,3:6]=nz(P[:,3:6]); T=nz(np.gradient(P[:,:3],axis=0)); B=nz(np.cross(T,P[:,3:6])); V=[P[:,:3]+B*(x+.010)+P[:,3:6]*y for x,y in((-.0012,.0002),(-.0008,.0020),(.0,.0024),(.0008,.0020),(.0012,.0002))]; s.add(mesh(s.name+'Edge',np.vstack(V),grid_faces(5,len(P)),mat)); C=[];
        import bmesh
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=r); v=np.array([q.co[:] for q in bm.verts])*[1,1,.62]; ff=[[q.index for q in x.verts] for x in bm.faces]; bm.free(); VV=[];FF=[]
        for z in zz: i=int(np.argmin(np.abs(P[:,6]-z))); M_=np.stack([B[i],np.cross(P[i,3:6],B[i]),P[i,3:6]],1); FF+=[[q+len(VV)*len(v) for q in x] for x in ff]; VV.append(v@M_.T+P[i,:3]+P[i,3:6]*.0028)
        s.add(mesh(s.name+'Buttons',np.vstack(VV),FF,mat)); return s
    def collar(s,mat,h=.022,seed=1,pleat=.011,amp=.0035,out=.45,skip=()):
        """linen edge standing out of the collar and the cuffs"""
        for i,(k,p,n) in enumerate(s.loops):
            if k=='hem' or k in skip: continue
            p=p.copy(); n=n.copy()
            for _ in range(10): p=.5*p+.25*(np.roll(p,1,0)+np.roll(p,-1,0)); n=.5*n+.25*(np.roll(n,1,0)+np.roll(n,-1,0))
            c=p.mean(0); ax=nz(np.linalg.svd(p-c,full_matrices=False)[2][2]);
            if k=='neck': ax=ax*np.sign(ax[2]); hh=h
            else: w=s.K.h('finger3-1.'+('L' if np.linalg.norm(c-s.K.h('wrist.L'))<np.linalg.norm(c-s.K.h('wrist.R')) else 'R'))-c; ax=ax*np.sign(ax@w); hh=h*.70
            s.add(g.frill(p-nz(n)*.0035,nz(n),nz(ax[None]+nz(n)*(out if k=='neck' else .18)),hh,mat,s.name+'Linen',pleat,amp,m=7,flare=.003,seed=seed+i))
        return s
    def band(s,mat,h=.027,fall=.046,gap=.42,seed=2,off=.004):
        """plain falling band: a soft turned-down linen collar, open at the front"""
        p,n=next((p,n) for k,p,n in s.loops if k=='neck'); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([p,p[:1]]),axis=0),axis=1))]; m=256; u=np.linspace(0,L[-1],m,endpoint=False); q=np.stack([np.interp(u,L,np.r_[p[:,i],p[:1,i]]) for i in range(3)],1); f=np.fft.rfft(q,axis=0); f[5:]=0; q=np.fft.irfft(f,m,axis=0); c=q.mean(0); ax=np.linalg.svd(q-c,full_matrices=False)[2][2]; ax*=np.sign(ax[2]); t=nz(np.roll(q,-1,0)-np.roll(q,1,0)); o=nz(np.cross(t,ax)); o*=np.sign(((q-c)*o).sum(1).mean()); i0=np.argmin(q[:,1]); q,o=np.roll(q,-i0,0),np.roll(o,-i0,0); a=np.linspace(0,1,m); N_=200; w=np.linspace(gap*.06,1-gap*.06,N_); g_=lambda A:np.stack([np.interp(w,a,A[:,i]) for i in range(3)],1); q,o=g_(q),nz(g_(o)); e=np.minimum(w,1-w)*2; V=[];U=[]; pr=[(0,-.006,.0),(.35,.0,.0),(.70,.0,.001),(.93,.0015,.003),(1.,.005,.005),(.95,.0095,.007),(.75,.0125,.0075),(.45,.0155,.008),(.15,.019,.009),(-.08,.023,.010)]; z=np.c_[w*7,0*w+seed,0*w]; ln=0
        for j,(k,r,b_) in enumerate(pr): y=k*h if j<5 else h+(k-1)*(fall/1.08)*(1+.25*smooth(.22,.0,e)); cr=.0030*fbm(np.c_[w*26,0*w+j*.30,0*w+seed],3,3)*(.35+.65*(j>3))+.0022*np.sin(w*60+4*vnoise(z*2)+j*.35)*smooth(.3,.9,np.abs(vnoise(z*3+4))); V.append(q-o*off+ax*(y+.0030*vnoise(z*1.3+j*.10))[:,None]+o*(r+cr)[:,None]); ln+=.012; U.append(np.c_[w*.42,0*w+j*.0078])
        o_=mesh(s.name+'Band',np.vstack(V),grid_faces(len(pr),N_),mat,uv=np.vstack(U)); d=o_.modifiers.new('th','SOLIDIFY'); d.thickness=.0011; d=o_.modifiers.new('s','SUBSURF'); d.levels=0; d.render_levels=1; s.add(o_); return s
    def cloak(s,mat,L=.95,seq=True,rx=1.10,low=0.,fine=False,slope=48.,gap=.60,r0=.072,settle=84,mass=.75,bend=.02,name='Cloak',wind=None,thick=.0032,off=.012,ground=.0,front=0.,start=72.):
        K=s.K; k=1 if s.lod==0 else .55; nph=int(300*k); nr=int(112*k); zn=s.h0('neck01')[2]; z0=zn-.012; a=np.linspace(front+gap/2,front+2*math.pi-gap/2,nph); t=np.linspace(0,1,nr)**1.05; X=[];c=[];Xf=[]
        for q in t*L:
            for sl_,st in((start,X),(slope,Xf)): sl=D2R(sl_); r=r0+q*math.sin(sl); R=r+.004*smooth(.10,.35,q)*np.sin(a*15+1.3*np.sin(a*3+s.seed)); st.append(np.c_[R*rx*np.sin(a),-.004-R*np.cos(a),np.full(nph,z0-q*math.cos(sl))])
            c.append(np.c_[a*(r0+q*.7),np.full(nph,q)+1.,0*a])
        X=np.vstack(X); Xf=np.vstack(Xf); cuv=np.vstack(c); F=g.grid_faces(nr,nph)[:,::-1]; W=np.zeros((len(X),len(K.names)),np.float32); W[:,K.ix['spine01']]=1.; bs=g.Body(s.o,K,np.where(s.b&(s.v0[:,2]>.25))[0],s.F,1 if s.lod==0 or fine else 0); top=np.arange(nph*2)
        X=g.drape(K,bs,X,F,K.P.copy(),off+low*smooth(.26,.46,cuv[:,1]-1.),top,W,rest=Xf,P0=K.P.copy(),move=1,settle=settle if s.lod==0 else 46,sub=12 if s.lod==0 else 9,bend=bend,stretch=1e-7,mass=mass,ground=ground,wind=wind,damp=1.6,fric=.65,log=False,every=1 if fine else 3,seq=s.seq if seq else None); fr=X if X.ndim==3 else None; X=X[0] if fr is not None else X; s.clk=(X,F,nph,nr); s.clkfr=fr; s.cuv=cuv; o=g.cloth_obj(s.name+name,X,F,cuv,mat,thick=thick,sub=1); s.add(o); s.clkob=o; s.dyn.append((o,fr)) if fr is not None else s.fol.append((o,X)); return s
    def cape(s,mat,w=.085,name='CloakCollar',lift=.007,seed=0):
        """turned-down collar lying on the cloak"""
        X,F,nph,nr=s.clk; N=g.normals(X,F); N*=np.sign((N*(X-X.mean(0))).sum(1).mean()); j=[int(q) for q in np.linspace(0,np.searchsorted(s.cuv[::nph,1]-1.,w),9)]; V=[];c=[]; a=np.linspace(0,1,nph)
        for i,q in enumerate(j): p=X[q*nph:(q+1)*nph]; n=N[q*nph:(q+1)*nph]; t=i/8; V.append(p+n*(lift*(.6+.6*math.sin(math.pi*t)**.5)+.0015*fbm(np.c_[a*14,0*a+t*2,0*a+seed],2,2))[:,None]+np.array([0,0,.012*(1-t)**2])); c.append(s.cuv[q*nph:(q+1)*nph])
        V0=V[0]-N[:nph]*.012+np.array([0,0,-.012]); V=np.vstack([V0]+V); c=np.vstack([c[0]]+c); f=g.grid_faces(10,nph); V=g.lap(V,f,2)
        for _ in range(26): R_=V.reshape(10,nph,3); R_[:,1:-1]=.5*R_[:,1:-1]+.25*(R_[:,:-2]+R_[:,2:]); V=R_.reshape(-1,3)
        kd=cKDTree(X); d,i=kd.query(V); h=((V-X[i])*N[i]).sum(1); m=h<lift*.55; V[m]+=N[i][m]*(lift*.55-h[m])[:,None]; V=g.lap(V,f,2); o=g.cloth_obj(s.name+name,V,f[:,::-1],c+.31,mat,thick=.004,sub=1); s.add(o); s.bound(o,V); return s
    def legs(s,breech,hose,shoe,ease=.030):
        """knee breeches, knitted hose and latchet shoes (pose-skinned, folds modelled)"""
        K=s.K; v=s.v0; ft=s.col('foot','toe'); zl=s.h0('upperleg01.L')[2]; zk=s.h0('lowerleg01.L')[2]
        kp=s.b&(v[:,2]<zl+.02)&(ft<.8)&(s.col('wrist','finger','metacarpal','lowerarm')<.1); f=s.F[kp[s.F].all(1)]; V,f=g.compact(v,f); V,f=g.subd(V,f,2 if s.lod==0 else 1); ob=np.where(s.b&(s.col('wrist','finger','metacarpal')<.1))[0]; W=g.knnw(K,V,only=ob); N=g.normals(V,f); z=V[:,2]
        eh=.0022+.0012*np.sin(z*260+3*fbm(V*18,2,3))*smooth(.10,.16,z)*smooth(zk-.05,.22,z)+.0012*fbm(V*40,2,1); eb=.0035+.0025*smooth(zl-.02,zl-.08,z)+ease*smooth(zk-.055,zk+.03,z)*smooth(zl-.015,zl-.10,z)*(1+.30*fbm(V*np.array([16,16,5])+s.seed,3,3)+.16*np.sin(np.arctan2(V[:,1]+.03,np.abs(V[:,0])-.135)*9)*smooth(zk+.12,zk,z))
        for nm,mt,e_,k in(('Hose',hose,eh,z<zk+.03),('Breeches',breech,eb,z>zk-.062)): X=g.lbs(K,V+N*e_[:,None],W,K.P); q=k[f].all(1); Y,ff,cu=g.compact(X,f[q],np.c_[np.arctan2(V[:,1],np.abs(V[:,0])-.135)*.07,V[:,2]+1.,0*z]); o_=s.add(g.cloth_obj(s.name+nm,Y,ff,cu,mt,thick=0,sub=1)); u_=np.unique(f[q]); s.lb.append((o_,(V+N*e_[:,None])[u_],W[u_]))
        return s.shoes(shoe)
    def shoes(s,shoe):
        K=s.K; v=s.v0; ft=s.col('foot','toe')
        for S,sg in(('L',1),('R',-1)):
            q=v[s.b&(v[:,2]<.125)&(np.sign(v[:,0])==sg)&(ft>.3)]; hx=s.h0('foot.'+S); d=s.h0('toe2-1.'+S)-hx; d[2]=0; d/=np.linalg.norm(d); sd=np.cross([0,0,1.],d); p=np.c_[(q-hx)@d,(q-hx)@sd,q[:,2]]; x0,x1=p[:,0].min()-.006,p[:,0].max()+.012; n=30; an=np.arange(28)/28*2*math.pi; R=[]
            for j in range(n):
                t=j/(n-1); x=x0+(x1-x0)*t; w=np.abs(p[:,0]-x)<.020+.01*(t>.9); c=p[w] if w.sum()>6 else p[np.argsort(np.abs(p[:,0]-x))[:12]]; lo,hi=c[:,1].min(),c[:,1].max(); zt=min(c[:,2].max(),.095 if t>.36 else .115); sh=min(1.,(max(1-abs(2*t-1)**7,0))**.5+.012); R.append(((lo+hi)/2,(hi-lo)/2*sh+.0055*sh,zt*(.55+.45*sh)+.0055))
            R=np.array(R);
            for _ in range(3): R[1:-1]=.5*R[1:-1]+.25*(R[:-2]+R[2:])
            V_=[];ca,sa=np.cos(an),np.sin(an); su=np.abs(ca)**.75*np.sign(ca)
            for j in range(n): x=x0+(x1-x0)*j/(n-1); c_,w_,zt=R[j]; lf=.021*float(smooth(.44,.30,j/(n-1))); zz=.012+lf*.8+(zt-.012-lf*.8)*np.where(sa>0,np.abs(sa)**.85,0)+np.where(sa<0,sa*(.012-lf*.2),0); V_.append(hx*np.array([1,1,0])+d*x+sd[None]*(c_+w_*su)[:,None]+np.c_[0*an,0*an,zz])
            V_=np.vstack(V_); V_=V_+(.0012*fbm(V_*60+s.seed,3,2))[:,None]*np.array([0,0,1.]); W_=np.zeros((len(V_),len(K.names)),np.float32); W_[:,K.ix['foot.'+S]]=1; X=g.lbs(K,V_,W_,K.P); s.lb.append((s.add(mesh(s.name+'Shoe'+S,X,grid_faces(n,28,wrapv=True),shoe)),V_,W_)); s.out[-1].modifiers.new('s','SUBSURF').render_levels=2
            # welted sole, stacked heel, tongue and latchet strap
            def pc(nm,V_,F_,sub=1): W_=np.zeros((len(V_),len(K.names)),np.float32); W_[:,K.ix['foot.'+S]]=1; o=s.add(mesh(s.name+nm+S,g.lbs(K,V_,W_,K.P),F_,shoe)); s.lb.append((o,V_,W_)); o.modifiers.new('s','SUBSURF').render_levels=sub; return o
            at=lambda x,y,z:hx*np.array([1,1,0])+d*x+sd*y+np.array([0,0,z]); tt=np.linspace(0,1,n); cr=lambda t,k:np.interp(t,tt,R[:,k]); lf=lambda t:.021*float(smooth(.44,.30,t)); xs=lambda t:x0+(x1-x0)*t
            T_=.5-.5*np.cos(np.linspace(0,math.pi,22)); rg=lambda e,dz,t0=0.,t1=1.:[at(xs(t0+(t1-t0)*t)+(e if t>.97 else -e if t<.03 else 0),cr(t0+(t1-t0)*t,0)+q*(cr(t0+(t1-t0)*t,1)+e),lf(t0+(t1-t0)*t)+dz) for q,TT in((1,T_),(-1,T_[::-1])) for t in TT]
            L_=[rg(-.010,.0005),rg(.0025,.0005),rg(.0035,.0030),rg(.0025,.0060),rg(-.006,.0065)]; m=len(L_[0]); F_=grid_faces(len(L_),m,wrapv=True); pc('Sole',np.vstack(L_),F_)
            hb=lambda e,z:[at(x,cr(.12,0)+y,z) for x,y in [(xs(0)+.030-(.030+e)*math.cos(a),(cr(.12,1)+e*.6)*math.sin(a)) for a in np.linspace(-math.pi/2,math.pi/2,13)]+[(xs(0)+.030+k*(.036+e*.5),(cr(.12,1)+e*.6)*w) for k,w in((.5,1.),(1.,.96),(1.,.5),(1.,0),(1.,-.5),(1.,-.96),(.5,-1.))]]
            L_=[[at(xs(0)+.030,cr(.12,0),.0002)]*20,hb(-.0045,.0002),hb(-.004,.0030),hb(-.002,.0120),hb(-.0015,.0185),hb(-.006,.0225)]; pc('Heel',np.vstack(L_),grid_faces(6,20,wrapv=True))
            hug=lambda t,a,e=0.:at(xs(t),cr(t,0)+(cr(t,1)+e)*np.sign(math.cos(a))*abs(math.cos(a))**.75,.030+(cr(t,2)+e-.030)*max(math.sin(a),0)**.85)
            o=pc('Tongue',np.array([hug(.47-.15*q,a,.0012)+np.array([0,0,.020*q**3*math.sin(a)**4])-d*.004*q**2 for a in np.radians(np.linspace(48,132,11)) for q in np.linspace(0,1,8)]),grid_faces(11,8)); o.modifiers.new('t','SOLIDIFY').thickness=.0028
            o=pc('Strap',np.array([hug(.415-.05*abs(math.cos(a))+k,a,.0030+.0012*(abs(k)<.02)) for a in np.radians(np.linspace(8,172,21)) for k in(-.034,-.015,.015,.034)]),grid_faces(21,4)); o.modifiers.new('t','SOLIDIFY').thickness=.0022
        return s
    # ------------------------------------------------------------ animation
    def bound(s,o,V):
        """small piece riding on the cloak"""
        X,F,_,_=s.clk; fr=s.clkfr
        if fr is None: s.fol.append((o,V)); return
        d,i=cKDTree(X).query(V,k=4,workers=-1); w=1/(d+1e-4)**2; w/=w.sum(1,keepdims=True); e=s._nbr(F,len(X)); R0=frames_(X,F,e); loc=np.einsum('nkij,nkj->nki',R0[i].transpose(0,1,3,2),V[:,None]-X[i]); O=[]
        for Y in fr: R=frames_(Y,F,e); O.append((w[...,None]*(Y[i]+np.einsum('nkij,nkj->nki',R[i],loc))).sum(1))
        s.dyn.append((o,np.stack(O)))
    def _nbr(s,F,n): e=np.zeros(n,int); e[F[:,0]]=F[:,1]; e[F[:,3]]=F[:,2]; e[F[:,1]]=F[:,0]; e[F[:,2]]=F[:,3]; return e
    def follow(s,X0,n=6):
        """rigidly skinned to the nearest body points of the first pose"""
        K=s.K; V0=K.skin(P=s.seq[0]); idx=np.where(s.b)[0]; d,i=cKDTree(V0[idx]).query(X0,k=n,workers=-1); w=1/(d+.004)**2; w/=w.sum(1,keepdims=True); W=np.einsum('ij,ijk->ik',w,K.W[idx][i]); Pi=np.linalg.inv(s.seq[0]); h=np.c_[X0,np.ones(len(X0))]; O=[]
        for P in s.seq: T=np.tensordot(W,(P@Pi)[:,:3,:],axes=(1,0)); O.append(np.einsum('nij,nj->ni',T,h))
        return np.stack(O)
    def animate(s,hats=()):
        """bake every piece over the pose sequence (frame 0 = first pose)"""
        from rt import sim
        K=s.K; P0=s.seq[0]; n=len(s.seq); u=s.skinu; sim.play(s.skinob,np.stack([K.skin(v=K.v[u],idx=u,P=P) for P in s.seq]),0)
        for o,fr in s.dyn: sim.play(o,fr,0)
        for o,X in s.fol: sim.play(o,s.follow(X),0)
        for o,V,W in s.lb: sim.play(o,np.stack([g.lbs(K,V,W,P) for P in s.seq]),0)
        E=empty(s.name+'Head'); E.rotation_mode='QUATERNION'; i=K.ix['head']; I0=np.linalg.inv(P0[i]); last=None
        for f,P in enumerate(s.seq):
            M=Matrix((P[i]@I0).tolist()); q=M.to_quaternion(); q.normalize()
            if last is not None and q.dot(last)<0: q.negate()
            last=q.copy(); E.location=M.to_translation(); E.rotation_quaternion=q; E.keyframe_insert('location',frame=f); E.keyframe_insert('rotation_quaternion',frame=f)
        own={id(o) for o,*_ in s.dyn+s.fol+s.lb}|{id(s.skinob)}
        for x in s.out:
            if x and not x.parent and id(x) not in own and (x.type=='CURVES' or x.name.split('.')[0] in('EyeRoot','Tear','Caruncle','LidEdge') or x in hats): x.parent=E
        s.out.append(E); return s
    def wearhat(s,h,tilt=-7.,dz=.036,grow=1.06,roll=0.):
        """put a hat on: h from hat(), fitted to the skull at the hat line"""
        v=s.v0[s.b]; e=s.L['e']; z=e[2]+dz; m=np.abs(v[:,2]-z)<.012; q=v[m]; c=(q.max(0)+q.min(0))/2; hx,hy=(q.max(0)-q.min(0))[:2]/2; L=np.eye(4); L[:3,:3]=rotm((1,0,0),D2R(tilt))@rotm((0,1,0),D2R(roll))@np.diag([(hx+.005)/.0865*grow,(hy+.005)/.0995*grow,1.]); L[:3,3]=[c[0],c[1],z]; h.matrix_world=Matrix((s.X@L).tolist()); s.add(h); s.hats=getattr(s,'hats',[])+[h]; return h
    def coif(s,mat,off=.0055,low=.0,name='Coif'):
        """close linen cap over hair and ears, tied under the chin"""
        e,top,chin=s.L['e'],s.L['top'],s.L['chin']; v=s.v0; fr=lambda p:np.maximum(-(p[:,1]-(e[1]-.010+.62*(e[2]+.060-p[:,2]))),-(p[:,2]-(e[2]-.070+low))); kp=s.b&(v[:,2]>e[2]-.11); f=s.F[kp[s.F].all(1)]; V,f=g.compact(v,f); V,f=g.subd(V,f,1); V,f=g.cut(V,f,fr); lab=g.loops(g.rings(f,0)); W=g.knnw(s.K,V,only=np.where(s.b)[0]); N=g.normals(g.lap(V,f,14),f); X=g.lap(V,f,22)+N*(off+.012*smooth(e[2]-.04,top,V[:,2])*smooth(e[1]+.02,e[1]+.12,V[:,1])+.0016*fbm(V*60,3,2))[:,None]; d,i=cKDTree(v[s.b]).query(X); nn=vnor(s.o)[s.b][i]; h_=((X-v[s.b][i])*nn).sum(1); m=h_<.003; X[m]+=nn[m]*(.003-h_[m])[:,None]; Y=g.lbs(s.K,X,W,s.K.P); o=g.cloth_obj(s.name+name,Y,f,X+1.,mat,thick=.0012,sub=1); s.add(o); s.lb.append((o,X,W)); return s
    def skirt(s,mat,z0=None,r1=.40,hem=.02,ease=.010,seq=True,wind=None,name='Skirt',fold=.0055,nfold=40,mass=.5,settle=44,bend=8e-3):
        """gathered skirt hung from the waist, solved on the moving legs"""
        K=s.K; v=s.v0; k=1 if s.lod==0 else .62; zw=s.h0('spine04')[2] if z0 is None else z0; nph,nr=int(264*k),int(84*k); ph=np.arange(nph)/nph*2*math.pi; hand=s.col('wrist','finger','metacarpal','upperarm','lowerarm'); kd=v[s.b&(hand<.2)&(np.abs(v[:,2]-zw)<.02)]; c=np.array([0,(kd[:,1].max()+kd[:,1].min())/2]); an=np.arctan2(kd[:,0]-c[0],-(kd[:,1]-c[1])); rr=np.hypot(kd[:,0]-c[0],kd[:,1]-c[1]); bn=np.array([rr[np.abs((an-t+math.pi)%(2*math.pi)-math.pi)<.24].max() for t in ph]); bn=np.convolve(np.r_[bn[-9:],bn,bn[:9]],np.ones(19)/19,'valid')+ease+.006; XS=[];cu=[]
        for t in np.linspace(0,1,nr)**1.1: R=bn+(r1-bn)*(.42*t**.55+.58*t); pl=np.sin(ph*nfold+1.2*np.sin(ph*5+s.seed))*(fold*(1-t)**2*smooth(0,.04,t)+.004*t); R=R+pl+.012*smooth(0,.05,t); XS.append(np.c_[c[0]+R*np.sin(ph),c[1]-R*np.cos(ph),np.full(nph,zw+(hem-zw)*t)]); cu.append(np.c_[ph*.30,0*ph+t*zw+1.,0*ph])
        XS=np.vstack(XS); F=g.grid_faces(nr,nph,wrapv=True)[:,::-1]; lg=np.where(s.b&(hand<.2)&(v[:,2]<zw+.14))[0]; WS=g.knnw(K,XS[:nph],only=lg).mean(0); WS=np.repeat(WS[None],len(XS),0); bl=g.Body(s.o,K,lg,s.F,1 if s.lod==0 else 0); X=g.drape(K,bl,XS,F,s.P0 if s.P0 is not None else K.P.copy(),.008,np.arange(nph*2),WS,move=10,settle=settle,sub=9,rest=XS,bend=bend,mass=mass,ground=.0,wind=wind,stretch=1e-7,log=False,seq=s.seq if seq else None); fr=X if X.ndim==3 else None; X0=X[0] if fr is not None else X; o=g.cloth_obj(s.name+name,X0,F,np.vstack(cu),mat,thick=.0022,sub=1); s.add(o); s.dyn.append((o,fr)) if fr is not None else s.fol.append((o,X0)); s.skt=(X0,F,fr); return s
    def veil(s,mat,W=1.15,Dp=.85,y0=.10,step=.016,frames=46,seed=0,wind=None,fat=.010,slope=40.,name='Veil',yaw=0.,hair_=.010,back=None):
        from rt import gothic as go
        K=s.K; bs=g.Body(s.o,K,np.where(s.b&(s.v0[:,2]>s.h0('spine04')[2]-.1))[0],s.F,0); bs.pose(K.P); ms=s.mz['mscalp'][cKDTree(s.v0).query(bs.v)[1]]; zn=s.h0('neck01')[2]; bs.fat=fat+.018*smooth(zn+.01,zn-.05,bs.v[:,2])+hair_*smooth(.2,.8,ms)+.030*np.exp(-((bs.v[:,2]-(s.L['chin'][2]-.07))/.03)**2)*(np.abs(bs.v[:,0])<.08); e=s.L['e']; tp=s.X[:3,:3]@np.array([e[0],e[1]+.095,s.L['top']])+s.X[:3,3]; ties=()
        if back: q=lambda x:(lambda i:bs.p[i]+bs.n[i]*(bs.fat[i]+.006))(int(np.argmin(((bs.v-np.array([x,.06,zn-.02]))**2).sum(1)))); ties=[((-W/2+.03,.03),q(-back)),((W/2-.03,.03),q(back))]
        o,X,F,nn=go.mantle(K,bs,None,None,s.X,tp,D2R(yaw)+math.atan2(s.X[1,0],s.X[0,0]),mat,y0=y0,W=W,Dp=Dp,step=step/1.7,frames=frames,seed=seed,slope=slope,wind=wind,quick=True,log=False,name=s.name+name,seq=s.seq,ties=ties); s.add(o); s.dyn.append((o,go.mantle.frames)); return s
    def handpose(s,S,wr,fd,pn,pole,curl=(20,24,14),thumb=(8,10)): pose_hand(s.K,S,wr,fd,pn,pole,curl,thumb); return s
    def root(s,loc=(0,0,0),yaw=0.):
        """gather everything under one empty"""
        e=empty(s.name+'Root'); seen=set()
        for x in s.out:
            if x is None or x.name in seen or x.parent: continue
            x.parent=e; seen.add(x.name)
        e.location=loc; e.rotation_euler=(0,0,yaw); D.objects.remove(s.o); D.objects.remove(s.a); s.rootob=e; return e
def felt(name='FeltHat',c=.014,fog=True): return material(name,lambda N:N.prin(N.mixf(N.mr(N.noise(N.obj(),22,5),.3,.7,0,1),c*.6,c*1.8),.9,.2,normal=N.bump(N.add(N.noise(N.obj(),420,4,.7),N.mul(N.noise(N.obj(),40,3),1.5)),.45,.0016),sheen=.45,sheenr=.45),fog=fog)
def leather(name='ShoeLeather',c=.012,fog=True): return material(name,lambda N:N.prin(N.mixf(N.mr(N.noise(N.obj(),30,5,.65),.35,.7,0,1),c*.6,c*3.2),N.mr(N.noise(N.obj(),90,4),.3,.7,.35,.75),.4,normal=N.bump(N.add(N.voro(N.obj(),520,'DISTANCE_TO_EDGE'),N.mul(N.noise(N.obj(),45,4),2.)),.4,.0008)),fog=fog)
def linen(name='LinenF',c=.30,fog=True,bk=.55,bl=1.): return material(name,lambda N:N.prin(N.mul(N.mul(N.add(1-.55*bl,N.mul(N.noise(N.obj(),26,6,.65),1.1*bl)),N.mr(N.noise(N.obj(),7,3),.35,.65,1-.3*bl,1+.1*bl)),c),.9,.15,normal=N.bump(N.noise(N.mapping(N.obj(),scale=(1,1,2.2)),55,5,.62,.8),bk,.0045,N.bump(N.add(N.add(N.math('SINE',N.mul(N.sep(N.uv())[0],5200)),N.math('SINE',N.mul(N.sep(N.uv())[1],5200))),N.mul(N.noise(N.obj(),300,3),2.)),.45,.0005)),sss=.2,sssr=(.003,.003,.003)),fog=fog)
def hat(mat,band,kind='wide',seed=0,name='Hat'):
    """felt hat, opening at z=0, crown up"""
    A=np.linspace(0,2*np.pi,96,endpoint=False); pr=dict(wide=[(.0,.1245),(.045,.1235),(.074,.117),(.085,.102),(.089,.070),(.094,.030),(.098,.012),(.122,.006),(.158,.010),(.172,.015),(.173,.011),(.158,.005),(.122,.001),(.096,.005),(.088,.030),(.080,.100),(.04,.112),(.0,.112)],low=[(.0,.098),(.055,.103),(.084,.094),(.095,.074),(.097,.026),(.101,.010),(.125,.003),(.152,.0),(.160,.003),(.160,-.002),(.152,-.005),(.122,-.002),(.094,.004),(.090,.070),(.05,.092),(.0,.092)])[kind]; q=catmull(np.array(pr),110); V=[]
    for rr,z in q: dent=.004*np.exp(-((A-1.2+math.pi)%(2*math.pi)-math.pi)**2/.25)*smooth(.05,.11,z)*smooth(.018,.075,rr); V.append(np.stack([rr*.94*np.cos(A),rr*1.08*np.sin(A),z+smooth(.10,.19,rr)*(.017*np.sin(2*A+seed*2)+.009*np.sin(3*A+seed))-dent],1))
    V=np.vstack(V); V=V+.0022*fbm(V*26+seed,3,4)[:,None]*np.array([1,1,.6]); o=mesh(name,V,grid_faces(110,96,wrapv=True),mat); B=np.vstack([np.stack([rr*.94*np.cos(A),rr*1.08*np.sin(A),np.full(96,z)],1) for rr,z in((.0975,.013),(.1000,.018),(.0965,.040),(.0930,.044))]); b=mesh(name+'Band',B,grid_faces(4,96,wrapv=True),band); b.parent=o; return o
