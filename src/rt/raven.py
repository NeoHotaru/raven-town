from rt.core import *
from rt.sdf import Sculpt, apply_mods
def m2e(M):
    M=np.asarray(M); return np.stack([np.arctan2(M[...,2,1],M[...,2,2]),np.arcsin(np.clip(-M[...,2,0],-1,1)),np.arctan2(M[...,1,0],M[...,0,0])],-1)
def frame(d,n):
    """columns: x=d (shaft), z~n"""
    d=np.asarray(d,float); n=np.asarray(n,float); d=d/np.linalg.norm(d,axis=-1,keepdims=True); n=n-d*(n*d).sum(-1,keepdims=True); n=n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-12); y=np.cross(n,d); return np.stack([d,y,n],-1)
def feather(name,mat,rng,w=.5,tip=.35,asym=0.,camber=.10,droop=.06,nu=12,nv=7,splits=0,pointed_=1.,linkit=True):
    """unit length along +x, vane normal +z"""
    U=np.linspace(0,1,nu); S=np.linspace(-1,1,nv); V=[];UV=[]; cut=sorted(rng.uniform(.35,.95,splits)); jag=rng.normal(0,.02,(nu,2))
    for i,u in enumerate(U):
        hw=w/2*np.sin(np.pi*np.clip(u,0,1)**.62)**.55 if u<1 else 0; hw=w/2*(min(1,(u/.22)**.7 if u>0 else 0.06))*(1-max(0,(u-(1-tip))/tip)**(2.2*pointed_))**.5
        for j,s in enumerate(S):
            ww=hw*(1+asym*np.sign(s))*(1+(jag[i,0 if s<0 else 1] if abs(s)>.9 else 0)); x=u-.10*abs(s)**1.5*w*(u>.02); 
            for c in cut:
                if abs(u-c)<.035 and abs(s)>.5: ww*=.80
            z=-camber*w*s*s*.9-droop*u*u+.010*(1-abs(s))*(abs(s)<.2); V.append((x,s*ww,z)); UV.append((u,s*.5+.5))
    o=mesh(name,V,grid_faces(nu,nv),mat,uv=UV,linkit=linkit); return o
def mats(fog=True):
    def fe(N):
        uv=N.sep(N.uv()); s=N.math('ABSOLUTE',N.sub(uv[1],.5)); r=N.rnd(); b=N.sub(N.mul(uv[0],1.),N.mul(s,.55)); ln=N.math('SINE',N.mul(b,420)); ln2=N.noise(N.comb(N.mul(b,60),N.mul(uv[1],3),r),3,3,.6); rach=N.mr(s,.0,.035,1,0)
        c=N.add(.0065,N.add(N.mul(ln2,.010),N.mul(rach,.010))); return N.prin(c,N.add(.30,N.mul(ln2,.22)),.75,normal=N.bump(N.add(N.mul(ln,.35),N.add(ln2,N.mul(rach,1.2))),.35,.0012),sheen=.10,sheenr=.3,aniso=.4)
    F=material('Feather',fe,fog=fog); K=material('RavenSkin',lambda N:N.prin(.006,.6,.4),fog=fog)
    Bk=material('Beak',lambda N:(lambda n:N.prin(N.add(.010,N.mul(n,.018)),N.add(.24,N.mul(n,.22)),.6,normal=N.bump(N.noise(N.mapping(N.obj(),scale=(60,220,220)),3,4,.6),.22,.0008)))(N.noise(N.obj(),70,5,.6)),fog=fog)
    Lg=material('Leg',lambda N:N.prin(.014,.42,.5,normal=N.bump(N.voro(N.mapping(N.obj(),scale=(1,1,1)),420,'DISTANCE_TO_EDGE'),.7,.0012)),fog=fog); Ey=material('RavenEye',lambda N:N.prin(.003,.02,.9,coat=1,coatr=.01),fog=fog)
    return dict(feather=F,skin=K,beak=Bk,leg=Lg,eye=Ey)
_var=None
def variants(M):
    r=np.random.default_rng(8); g=[]
    for i in range(5): g.append(feather(f'cf{i}',M['feather'],r,w=.46,tip=.55,camber=.14,droop=.055,nu=9,nv=7,splits=0,pointed_=.8))          # 0-4 contour
    for i in range(3): g.append(feather(f'hk{i}',M['feather'],r,w=.24,tip=.8,camber=.14,droop=.05,nu=8,nv=5,pointed_=.55))         # 5-7 hackle
    for i in range(5): g.append(feather(f'fl{i}',M['feather'],r,w=.155,tip=.22,asym=.0,camber=.16,droop=.035,nu=22,nv=9,splits=3))  # 8-12 flight
    for i in range(3): g.append(feather(f'cv{i}',M['feather'],r,w=.42,tip=.35,camber=.16,droop=.08,nu=9,nv=7,splits=1))            # 13-15 covert
    return g
def body_feathers(rng,o,n,keep,size,flow,kind,tilt=(2.6,2.2),mind=.6):
    """poisson-ish points on mesh o -> pos, euler, scale, idx"""
    me=o.data; me.calc_loop_triangles(); T=np.zeros(len(me.loop_triangles)*3,dtype=np.int32); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); v=co(o); nr=vnor(o); a=np.linalg.norm(np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]),axis=1)
    k=rng.choice(len(T),n*3,p=a/a.sum()); b=rng.dirichlet((1,1,1),n*3); P=(v[T[k]]*b[:,:,None]).sum(1); N_=(nr[T[k]]*b[:,:,None]).sum(1); N_/=np.linalg.norm(N_,axis=1)[:,None]; m=keep(P); P=P[m];N_=N_[m]; sz=size(P)
    from scipy.spatial import cKDTree
    ok=np.ones(len(P),bool); t=cKDTree(P); 
    for i in range(len(P)):
        if ok[i]: 
            for j in t.query_ball_point(P[i],sz[i]*mind*.5):
                if j>i: ok[j]=False
    P=P[ok];N_=N_[ok];sz=sz[ok]; D_=flow(P); D_=D_-N_*(D_*N_).sum(1)[:,None]; D_/=np.linalg.norm(D_,axis=1)[:,None]+1e-9; D_+=rng.normal(0,.10,D_.shape); ti=np.radians(rng.normal(*tilt,len(P)))[:,None]; D2=D_*np.cos(ti)+N_*np.sin(ti); N2=N_*np.cos(ti)-D_*np.sin(ti); n=len(P)
    return P-N_*.0008,m2e(frame(D2,N2)),sz*rng.uniform(.85,1.15,n),kind(P,rng)
def build(M,VAR,spread=(1.,1.),beak=0.,tail=.35,seed=1,dihedral=(0,0),name='Rv',legs='perch',hi=True,lid=0.,headrot=(0,0,0),wingrot=None,thigh_dir=(-.25,-1.)):
    """returns dict of empties: root, head, jaw, wing[0/1], hand[0/1]. origin = body centre. +x beak, y left"""
    rng=np.random.default_rng(seed); root=empty(name); out=dict(root=root); vox=.0022 if hi else .004
    def part(o,p): o.parent=p; return o
    S=Sculpt((-.24,-.11,-.13),(.21,.11,.13),vox); S.ell((0,0,0),(.135,.064,.070)); S.ell((.055,0,-.014),(.088,.062,.064),.04); S.chain([(.085,0,.022),(.135,0,.052),(.165,0,.068)],[.052,.041,.034],.045); S.chain([(-.08,0,.002),(-.15,0,.006),(-.205,0,.008)],[.052,.036,.018],.04,flat=((0,0,1),.8))
    for s in(1,-1): S.chain([(-.02,s*.034,-.045),(-.005,s*.036,-.085),(-.018,s*.034,-.112)],[.030,.021,.009],.025)
    b=part(S.mesh(name+'Body',M['skin'],smooth_iter=2),root)
    P,R,Z,I=body_feathers(rng,b,6500 if hi else 2600,lambda p:p[:,0]>-.2,lambda p:np.where(p[:,0]>.10,.038,np.where(p[:,2]>.0,.050,.048))*(1 if hi else 1.25)*smooth(-.25,-.1,p[:,0]+.0*p[:,2]).clip(.6,1),lambda p:np.where((p[:,0]>.08)[:,None],np.array([-.8,0,-.42]),np.array([-1.,0,.0]))+0*p,lambda p,r:np.where((p[:,0]>.085)&(p[:,2]<.06),r.integers(5,8,len(p)),r.integers(0,5,len(p))),mind=.30)
    thigh=(np.abs(P[:,1])>.012)&(P[:,2]<-.065); R[thigh]=m2e(frame(np.c_[np.full(thigh.sum(),thigh_dir[0]),0*P[thigh,1],np.full(thigh.sum(),thigh_dir[1])]+rng.normal(0,.1,(thigh.sum(),3)),np.c_[P[thigh,0]*4+.04,np.sign(P[thigh,1])*(np.abs(P[thigh,1])-.034)*8+.001,0*P[thigh,0]+.1]))
    part(scatter(name+'BF',[dupv(v) for v in VAR],P,R,Z,I),root)
    # ---- head
    hp=np.array((.150,0,.060)); head=empty(name+'Head',hp); head.parent=root; out['head']=head; head.rotation_euler=headrot
    H=Sculpt((-.05,-.06,-.06),(.10,.06,.07),.0013 if hi else .003); h=lambda x,y,z:(x-hp[0],y,z-hp[2])
    H.ell(h(.190,0,.083),(.040,.0285,.0305)); H.ell(h(.205,0,.096),(.026,.022,.018),.015); H.chain([h(.150,0,.062),h(.178,0,.076)],[.034,.030],.02); H.ell(h(.212,0,.078),(.022,.0195,.020),.012)
    for s in(1,-1): H.ell(h(.2135,s*.0225,.0915),(.0082,.006,.0078),.003,'cut'); H.chain([h(.200,s*.023,.1015),h(.222,s*.0205,.0985)],[.0040,.0030],.004)
    hb=part(H.mesh(name+'Skull',M['skin'],smooth_iter=1),head); P,R,Z,I=body_feathers(rng,hb,9000 if hi else 1800,lambda p:(p[:,0]>-.03)&(p[:,0]<.0815)&((p[:,0]-.0635)**2+(np.abs(p[:,1])-.026)**2+(p[:,2]-.0315)**2>.0080**2),lambda p:(.0165+.020*smooth(.045,-.02,p[:,0]))*(1 if hi else 1.4),lambda p:np.array([-1.,0,-.25])+0*p,lambda p,r:r.integers(5,8,len(p)),tilt=(2.2,2.),mind=.26)
    part(scatter(name+'HF',[dupv(v) for v in VAR],P,R,Z,I),head)
    import bmesh
    for s in(1,-1):
        me=D.meshes.new('e'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=.0068); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(M['eye']); o=link(D.objects.new(name+'Eye',me)); o.location=h(.2130,s*.0212,.0915); part(o,head)
        if lid>0:  # half-closed lids (dead bird): clipped shells
            for up in(1,-1):
                A=np.linspace(0,np.pi,18); B_=np.linspace(0,np.pi/2*(.35+.65*lid if up>0 else .35+.4*lid),9); V=[]
                for a in A:
                    for q in B_: V.append((.0073*np.cos(a),s*.0073*np.sin(a)*np.cos(np.pi/2-q),up*.0073*np.sin(a)*np.sin(np.pi/2-q)))
                o=mesh(name+'Lid',V,grid_faces(18,9),M['leg']); o.location=h(.2130,s*.0212,.0915); part(o,head)
    K=Sculpt((.05,-.03,-.04),(.17,.03,.05),.0008 if hi else .002); K.chain([h(.222,0,.0885),h(.250,0,.0905),h(.278,0,.0840),h(.298,0,.0715),h(.3035,0,.0640)],[.0150,.0128,.0095,.0048,.0011],.0,flat=((0,1,0),.66),n=20); K.box(h(.262,0,.068),(.052,.03,.0085),.0,.003,'cut',rot=(0,.13,0))
    for s in(1,-1): K.ell(h(.246,s*.0085,.0905),(.0060,.0030,.0024),.002,'cut')
    part(K.mesh(name+'BeakU',M['beak'],smooth_iter=1),head); jaw=empty(name+'Jaw',h(.222,0,.0745)); jaw.parent=head; out['jaw']=jaw; jaw.rotation_euler=(0,beak,0)
    J=Sculpt((-.02,-.03,-.03),(.10,.03,.03),.0008 if hi else .002); J.chain([(0,0,-.0035),(.028,0,-.0035),(.054,0,-.0005),(.0725,0,.0035)],[.0118,.0092,.0058,.0012],.0,flat=((0,1,0),.70),n=16); J.box((.035,0,.0125),(.05,.03,.0085),0,.002,'cut',rot=(0,-.04,0)); part(J.mesh(name+'BeakL',M['beak'],smooth_iter=1),jaw)
    tg=Sculpt((-.01,-.02,-.02),(.07,.02,.02),.0012); tg.chain([(.0,0,-.0005),(.03,0,.0012),(.048,0,.0010)],[.005,.0042,.0012],0,flat=((0,0,1),.45)); part(tg.mesh(name+'Tongue',M['skin']),jaw)
    # nasal bristles
    Br=[]
    for k in range(700 if hi else 80):
        s=rng.choice([-1,1]); a=rng.uniform(-.9,1.45); p=np.array(h(.2215+rng.uniform(-.004,.003),s*.0150*np.cos(a),.0875+.0145*np.sin(a))); d=np.array([1.,s*.10*np.cos(a),.12*np.sin(a)-.10]); L=rng.uniform(.014,.032); Br.append([p+d*L*t+np.array([0,s*.0012,.0030*np.sin(a)])*np.sin(t*2.2)-np.array([0,0,.003])*t*t for t in np.linspace(0,1,6)])
    part(hair(name+'Bristle',Br,.00038,.00008,M['feather']),head)
    # ---- tail
    P=[];Dv=[];Nv=[];L_=[]; 
    for k in range(12):
        q=(k-5.5)/5.5; a=q*tail; P.append((-.175,q*.014,.010+.0045*(1-abs(q)))); Dv.append((-np.cos(a),np.sin(a),-.05)); Nv.append((0,q*.25,1.)); L_.append(.235*(1-.16*abs(q)**1.5))
    P=np.array(P); part(scatter(name+'Tail',[dupv(v) for v in VAR],P,m2e(frame(np.array(Dv),np.array(Nv))),np.c_[L_,np.array(L_)*1.05,L_],rng.integers(8,13,12)),root)
    # ---- wings
    out['wing']=[];out['hand']=[]
    for w,s in enumerate((1,-1)):
        sp=spread[w]; lerp=lambda a,b:a+(b-a)*sp; ang=lambda a:np.array([np.sin(np.radians(a)),np.cos(np.radians(a)),0.]); Sh=np.zeros(3)  # angle from outward axis, + forward
        ah,au,am=lerp(-88,-24),lerp(84,27),lerp(-100,-22); E_=Sh+ang(ah)*.105; W_=E_+ang(au)*.150; Hn=ang(am)
        wing=empty(name+f'W{w}',(.056,s*lerp(.067,.050),lerp(.034,.026))); wing.parent=root; out['wing'].append(wing); hand=empty(name+f'H{w}',tuple(W_*np.array([1,s,1]))); hand.parent=wing; out['hand'].append(hand)
        # folded wing lies on the flank: rotate the wing plane down
        rx=np.radians(lerp(-74,0)+dihedral[w]); wing.rotation_euler=(rx*s,0,0) if wingrot is None or wingrot[w] is None else wingrot[w]
        fl=np.array([1,s,1.]); PA=[];DA=[];NA=[];LA=[];IA=[]; PH=[];DH=[];NH=[];LH=[];IH=[]; up=np.array([0,0,1.])
        def ad(hd,p,d,n,L,i,wd=1.):
            if hd: PH.append((p-W_)*fl);DH.append(d*fl);NH.append(n*np.array([1,s,1.]));LH.append((L,L*wd,L));IH.append(i)
            else: PA.append(p*fl);DA.append(d*fl);NA.append(n*np.array([1,s,1.]));LA.append((L,L*wd,L));IA.append(i)
        PL=[.172,.186,.204,.228,.256,.286,.310,.318,.304,.262]
        for k in range(10):
            t=k/9; a=lerp(-93+2*t,-88+74*t**1.15); p=W_+Hn*(.012+.085*t)-up*(.0016*(9-k)); ad(1,p,ang(a)-up*.02,up+ang(a-90)*.10,PL[k],int(rng.integers(8,13)),lerp(1.0,1.18-.25*t))
        for k in range(11):
            t=k/10; a=lerp(-95-4*t,-93-10*t); p=W_+(E_-W_)*(.02+.96*t)+up*(.0014*k); ad(0,p,ang(a)-up*.03,up-ang(a-90)*.08,.165-.012*abs(t-.4),int(rng.integers(8,13)),1.35)
        for k in range(4): t=k/3; a=lerp(-96,-104-6*t); ad(0,E_+(Sh-E_)*(.1+.5*t)+up*(.016+.0016*k),ang(a),up,.135-.015*t,int(rng.integers(8,13)),1.5)
        for sd in(1,-1):   # coverts top / bottom
            for row,(n_,L,off,h_) in enumerate(((17,.082,.0,.0070),(22,.055,.006,.0105),(26,.040,.014,.0130))):
                for k in range(n_):
                    t=k/(n_-1); 
                    if t<.62: q=t/.62; p=E_+(W_-E_)*q; a=lerp(-95,-96+4*q); hd=0
                    else: q=(t-.62)/.38; p=W_+Hn*.095*q; a=lerp(-93,-90+58*q); hd=1
                    ad(hd,p+ang(a)*(-.004-off*.2)+up*sd*(h_+.001*(k%3)),ang(a)+rng.normal(0,.04,3)-up*sd*.07,up*sd+rng.normal(0,.05,3),L*rng.uniform(.9,1.1)*(1 if hd==0 else .9),int(rng.integers(13,16)),1.1)
            for k in range(170 if hi else 70):
                t=rng.uniform(); 
                if t<.30: q=t/.30; p=Sh+(E_-Sh)*q; hd=0; a=lerp(-92,-100)
                elif t<.78: q=(t-.30)/.48; p=E_+(W_-E_)*q; hd=0; a=lerp(-94,-95)
                else: q=(t-.78)/.22; p=W_+Hn*.09*q; hd=1; a=lerp(-92,-88+40*q)
                f=rng.uniform(-.012,.016); ad(hd,p+ang(a)*-f+up*sd*(.0145-.35*abs(f)),ang(a)+rng.normal(0,.10,3)-up*sd*.04,up*sd+ang(a)*-.15*np.sign(f+1e-6),rng.uniform(.020,.032),int(rng.integers(0,5)),1.1)
        for (pp,dd,nn,ll,ii,par) in ((PA,DA,NA,LA,IA,wing),(PH,DH,NH,LH,IH,hand)): part(scatter(name+'WF',[dupv(v) for v in VAR],np.array(pp),m2e(frame(np.array(dd),np.array(nn))),np.array(ll),np.array(ii)),par)
        A=Sculpt((-.16,-.03,-.03),(.16,.34,.03),.003); A.chain([Sh,E_,W_],[lerp(.009,.020),lerp(.009,.0135),.0105],.0,flat=((0,0,1),.75)); o=A.mesh(name+'Arm',M['skin']); 
        if s<0: v=co(o); v[:,1]*=-1; setco(o,v); o.data.flip_normals()
        part(o,wing); A=Sculpt((-.13,-.13,-.02),(.13,.13,.02),.003); A.chain([np.zeros(3),Hn*.09],[.0105,.005],.0,flat=((0,0,1),.75)); o=A.mesh(name+'ArmH',M['skin'])
        if s<0: v=co(o); v[:,1]*=-1; setco(o,v); o.data.flip_normals()
        part(o,hand)
    # ---- legs
    out['foot']=[]
    for w,s in enumerate((1,-1)):
        e=empty(name+f'Foot{w}',(-.018,s*.034,-.108)); e.parent=root; out['foot'].append(e); G=Sculpt((-.075,-.06,-.10),(.085,.06,.03),.0014 if hi else .0025)
        an=np.array((.012,0,-.060)); G.chain([(0,0,.01),(.004,0,-.02),an],[.0062,.0046,.0048],.0)
        for k,(a,L) in enumerate(((0,.040),(.42,.031),(-.42,.031),(np.pi,.027))):
            cu={'perch':.9,'curl':2.1,'flat':.05}[legs]*(1 if k<3 else 1.1); d=np.array([np.cos(a),np.sin(a),0]); p=an.copy(); pts=[p.copy()]; th=.15; 
            for q in range(5): v=d*np.cos(th)-np.array([0,0,1])*np.sin(th); p=p+v*L/5; pts.append(p.copy()); th+=cu/5
            G.chain(pts,np.linspace(.0046,.0032,6),.003); c=[p.copy()]
            for q in range(4): th+=.32; v=d*np.cos(th)-np.array([0,0,1])*np.sin(th); p=p+v*.0042; c.append(p.copy())
            G.chain(c,[.0032,.0027,.0020,.0012,.0004],.001)
        part(G.mesh(name+'Leg',M['leg'],smooth_iter=1),e)
    return out
def dupv(o):
    n=D.objects.new(o.name,o.data); link(n); return n
def hidevars(V):
    for o in V:
        for c in list(o.users_collection): c.objects.unlink(o)
if __name__=='__main__':
    from rt.clay import clay
    reset(); M=mats(False); V=variants(M); hidevars(V)
    a=build(M,V,(1.,1.),beak=.0,seed=1,name='A',tail=.5); oa=[o for o in a['root'].children_recursive]; kw=dict(own=True,samples=64,res=(900,600),key=2.6,bg=.35)
    clay(ROOT+'/qa/raven',objs=oa,views=((60,35),(0,-60)),zoom=1.1,center=(0,0,0),size=.62,**kw)
    for o in oa: o.hide_render=True
    b=build(M,V,(0.,0.),beak=.45,seed=2,name='B',tail=.10); clay(ROOT+'/qa/ravenp',objs=[b['root']],views=((75,10),(40,14)),center=(0,0,0),size=.27,**kw)
