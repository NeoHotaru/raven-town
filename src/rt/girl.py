"""porcelain gothic girl. origin = between the eyes, face looks to -y, z up, metres"""
from rt.core import *
from rt.sdf import Sculpt
from rt import people
EX=.0298; EY=-.0415; EZ=0.; ER=.0120
def head(mat,vox=.0011):
    S=Sculpt((-.095,-.090,-.185),(.095,.130,.125),vox); E=S.ell
    E((0,.028,.028),(.0715,.089,.080)); E((0,-.016,.036),(.056,.045,.046),.030); E((0,-.008,-.024),(.0525,.050,.054),.030)
    for s in(1,-1):
        E((s*.029,-.027,-.030),(.0225,.0215,.0215),.022); S.chain([(s*.0475,.016,-.034),(s*.0370,-.005,-.060),(s*.0185,-.0265,-.0785)],[.0155,.0145,.0120],.030)
    E((0,-.0385,-.0825),(.0155,.0130,.0115),.020); E((0,-.0405,-.0575),(.0235,.0150,.0170),.018); S.blur(.0030)            # chin, muzzle
    for s in(1,-1): E((s*.0300,-.0640,.0005),(.0200,.0150,.0125),.015,'cut')                                  # orbit
    for s in(1,-1): S.chain([(s*.010,-.0505,.0150),(s*.028,-.0510,.0180),(s*.046,-.0370,.0135)],[.0048,.0052,.0040],.013)  # brow ridge
    S.chain([(0,-.0500,.0060),(0,-.0570,-.0120),(0,-.0628,-.0265)],[.0056,.0054,.0060],.012); E((0,-.0640,-.0300),(.0070,.0064,.0060),.007)
    for s in(1,-1): E((s*.0078,-.0570,-.0332),(.0048,.0062,.0048),.006); E((s*.0042,-.0620,-.0374),(.0023,.0034,.0018),.0022,'cut')
    # lips
    S.chain([(-0.0157,-0.0492,-0.0590),(-0.0079,-0.0557,-0.0562),(-0.0028,-0.0580,-0.0548),(0.0000,-0.0575,-0.0556),(0.0028,-0.0580,-0.0548),(0.0079,-0.0557,-0.0562),(0.0157,-0.0492,-0.0590)],[.0016,.0030,.0034,.0032,.0034,.0030,.0016],.0042,n=26)
    S.chain([(-0.0136,-0.0500,-0.0606),(-0.0062,-0.0554,-0.0640),(0.0000,-0.0564,-0.0648),(0.0062,-0.0554,-0.0640),(0.0136,-0.0500,-0.0606)],[.0018,.0038,.0042,.0038,.0018],.0045,n=22)
    S.chain([(-0.0172,-0.0507,-0.0600),(-0.0079,-0.0590,-0.0592),(0.0000,-0.0612,-0.0597),(0.0079,-0.0590,-0.0592),(0.0172,-0.0507,-0.0600)],[.0008,.0013,.0014,.0013,.0008],.0016,'cut',n=26)
    S.chain([(0.0000,-0.0612,-0.0440),(0.0000,-0.0617,-0.0520)],[.0016,.0020],.004,'cut')                                     # philtrum
    S.cone((0,.020,-.070),(0,.030,-.18),.0295,.0330,.022); S.blur(.0011)
    # lids: shell round the eyeball with an almond opening (heavy, half lowered)
    for s in(1,-1):
        c=(s*EX,EY,EZ); E(c,(ER+.0017,)*3,.0050)
        def alm(X,Y,Z,s=s):
            u=(X-s*EX)*s/.0136; a=np.clip(1-u*u,0,1); zu=.0040*a**.72+.0006*u; zl=-.0038*a**.80+.0004*u; d=np.maximum(Z-EZ-zu,zl-(Z-EZ)); d=np.where(np.abs(u)<1,d,np.maximum(d,(np.abs(u)-1)*.0136)); return np.maximum(d,Y-EY)
        S.field(alm,'cut',.0010); E(c,(ER+.0002,)*3,0,'cut')
        S.chain([(s*(EX-.0115),EY-.0110,EZ+.0070),(s*EX,EY-.0128,EZ+.0090),(s*(EX+.0125),EY-.0085,EZ+.0068)],[.0006,.0009,.0006],.0028,'cut',n=12)  # crease
        pass
    return S.mesh('Head',mat,smooth_iter=1),S
def skinmat(fog=False):
    def b(N):
        o=N.obj(); s=N.sep(o); ax=N.math('ABSOLUTE',s[0]); n=N.noise(o,38,5,.6); n2=N.noise(o,420,3,.6); mott=N.noise(o,16,4,.6)
        def spot(cx,cz,rx,rz,lo,hi):
            dx=N.div(N.sub(ax,cx),rx); dz=N.div(N.sub(s[2],cz),rz); d=N.math('SQRT',N.add(N.mul(dx,dx),N.mul(dz,dz))); return N.mr(d,hi,lo,0,1,True)
        face=N.mr(s[1],-.015,-.03,0,1); e1=N.mul(spot(.0295,-.0030,.0225,.0165,.25,1.05),face); e2=N.mul(spot(.0270,-.0105,.0170,.0085,.1,1.1),face); dark=N.math('ADD',N.mul(e1,.62),N.mul(e2,.40),clamp=True); dark=N.mul(dark,N.add(.75,N.mul(mott,.5)))
        lip=N.mul(spot(0,-.0600,.0165,.0078,.55,1.05),face); c=N.mul(N.add(.60,N.mul(n,.10)),N.mixf(N.mr(mott,.35,.7,0,1),.88,1.)); c=N.mixf(N.math('MULTIPLY',dark,1.,clamp=True),c,.060); c=N.mixf(N.mul(lip,.75),c,.10)
        return N.prin(c,N.add(.36,N.mul(n,.14)),.45,normal=N.bump(n2,.10,.0006),sss=.30,sssr=(.0060,.0040,.0030),coat=.10,coatr=.25)
    return material('Porcelain',b,fog=fog)
def eyemat():
    def b(N):
        o=N.obj(); s=N.sep(o); r=N.math('SQRT',N.add(N.mul(s[0],s[0]),N.mul(s[2],s[2]))); fr=N.mr(s[1],-.002,-.006,0,1); a=N.math('ARCTAN2',s[0],s[2]); ray=N.noise(N.comb(N.mul(a,9.),N.mul(r,220),0),1.2,4,.6); iris=N.ramp(N.div(r,.0062),[(0,.004),(.34,.004),(.40,.16),(.72,.30),(.90,.12),(.99,.012),(1.,.012)]); m=N.mul(N.mr(r,.0060,.0064,1,0),fr); scl=N.mul(N.add(.40,N.mul(N.noise(o,260,4),.12)),N.mr(r,.0115,.006,.45,1.)); return N.prin(N.mixf(m,scl,N.mul(iris,N.add(.55,N.mul(ray,.8)))),.16,.5,coat=1.,coatr=.02)
    return material('Iris',b,fog=False)
def eyes():
    import bmesh; M=eyemat(); out=[]
    for s in(1,-1):
        me=D.meshes.new('Eye'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=32,radius=ER); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(M); o=link(D.objects.new('Eye',me)); v=co(o); r=np.hypot(v[:,0],v[:,2]); v[:,1]-=(v[:,1]<0)*.0010*np.exp(-(r/.0052)**4); setco(o,v); o.location=(s*EX,EY,EZ); o.rotation_euler=(.035,0,s*-.015); out.append(o)
    return out
def strands(rng,root,d0,L,K,grav,coll,stiff=.55,wav=.0,cut=None,seed=0):
    """vectorised hair growth: root (N,3), d0 (N,3). coll(p,i)->p"""
    n=len(root); p=root.copy(); d=d0.copy(); P=[p.copy()]; st=(L/K)[:,None]; ph=rng.uniform(0,6.28,n)
    for k in range(K):
        g=grav(p,k/K); d=d*stiff+g*(1-stiff); d+=wav*np.stack([np.sin(ph+k*.7),np.cos(ph*1.3+k*.6),0*ph],1); d/=np.linalg.norm(d,axis=1)[:,None]; q=coll(p+d*st,k); 
        if cut is not None: q=np.where((q[:,2]<cut)[:,None],p+(q-p)*.02,q)
        d=q-p; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; p=q; P.append(p.copy())
    return np.stack(P,1)
def hairdo(mat,rng,n=30000,nb=7000):
    c=np.array([0,.028,.028]); R=np.array([.0735,.0910,.0820])
    caps=[((0,.034,-.10),(0,.034,-.16),.037,.042),((-.095,.045,-.166),(.095,.045,-.166),.048,.048),((-.04,.035,-.21),(.04,.035,-.21),.074,.074)]
    def coll(off,face=True):
        def f(p,k):
            q=(p-c)/(R+off[:,None]); l=np.linalg.norm(q,axis=1); m=l<1; p=p.copy(); p[m]=c+q[m]/l[m][:,None]*(R+off[:,None])[m]
            if face: # keep the side locks off the face: outside |x| > w(z)
                fr=(p[:,1]<-.010)&(p[:,2]<.030)&(p[:,2]>-.11); w=.0445+.012*smooth(-.03,-.10,p[:,2])*0+off*.6; s=np.sign(p[:,0]+1e-6); b=fr&(np.abs(p[:,0])<w); p[b,0]=s[b]*w[b]
            for a,b_,r1,r2 in caps:
                a=np.array(a);b_=np.array(b_); ba=b_-a; t=np.clip(((p-a)@ba)/(ba@ba),0,1); qq=a+t[:,None]*ba; dd=p-qq; l=np.linalg.norm(dd,axis=1); rr=r1+off*.8; m=l<rr; p[m]=qq[m]+dd[m]/(l[m][:,None]+1e-9)*rr[m][:,None]
            return p
        return f
    # long hair, parted in the middle
    u=rng.normal(size=(n*3,3)); u/=np.linalg.norm(u,axis=1)[:,None]; u=u[(u[:,2]>-.28)&~((u[:,1]<-.62)&(u[:,2]<.62))&~((u[:,1]<-.30)&(u[:,2]<.05))][:n]; root=c+u*(R-.002); s=np.sign(u[:,0]); d0=np.stack([s*.8,.25+.2*u[:,1],.15+0*s],1); off=rng.uniform(.0005,.0105,len(u))*(1-.35*np.clip(u[:,2],0,1)); L=rng.uniform(.34,.46,len(u)); cl=rng.integers(0,260,len(u)); 
    P=strands(rng,root,d0,L,26,lambda p,t:np.stack([np.sign(p[:,0])*.03*(1-t),-.06*(p[:,1]<.03)*(p[:,2]<-.05),-np.ones(len(p))],1),coll(off),.50,.018)
    # clumping towards guide strands, stronger at the tips
    for k in range(260):
        m=np.where(cl==k)[0]
    from scipy.spatial import cKDTree
    g=rng.choice(len(P),900,replace=False); t=cKDTree(P[g][:,13]); _,j=t.query(P[:,13]); w=np.linspace(0,1,P.shape[1])**1.3*.62; P=P+(P[g][j]-P)*w[None,:,None]; P[:,:,:]+=rng.normal(0,.00035,(len(P),1,3))
    h1=hair('HairLong',P,.000050*rng.uniform(.8,1.3,len(P)),None,mat); h1.data.attributes['radius'].data.foreach_set('value',np.repeat(.00005*rng.uniform(.8,1.35,len(P))[:,None],P.shape[1],1).astype(np.float32).ravel())
    # fringe
    a=rng.uniform(-.98,.98,nb); b=rng.uniform(.0,1.,nb); u=np.stack([a*.62,-.42-.30*b*0-.25*(1-np.abs(a))*b,np.sqrt(np.clip(1-(a*.62)**2-(.42+.25*(1-np.abs(a))*b)**2,0,1))],1); root=c+u*(R-.001); off=rng.uniform(.0015,.0085,nb); d0=np.stack([a*.15,-.9*np.ones(nb),.25*np.ones(nb)],1); cut=.0085+.0016*rng.normal(size=nb)+.0035*np.abs(a)**2-.0022*np.sin(a*9+1)-.003*np.exp(-((a-.12)/.05)**2)*-1
    B=strands(rng,root,d0,np.full(nb,.105),22,lambda p,t:np.stack([.10*p[:,0]/.05,-.30+.25*t+0*p[:,0],-np.ones(len(p))],1),coll(off,False),.55,.010,cut=cut); g=rng.choice(nb,260,replace=False); t=cKDTree(B[g][:,12]); _,j=t.query(B[:,12]); w=np.linspace(0,1,B.shape[1])**1.5*.55; B=B+(B[g][j]-B)*w[None,:,None]
    h2=hair('HairFringe',B,.00005,.00003,mat)
    fl=[]; 
    for k in range(420): # flyaways for the rim light
        i=rng.integers(0,len(P)); q=P[i].copy(); o=np.cumsum(rng.normal(0,.0016,(len(q),3)),0); q=q+o+np.linspace(0,1,len(q))[:,None]*np.array([np.sign(q[-1,0])*rng.uniform(0,.018),rng.normal(0,.012),0]); fl.append(q)
    h3=hair('HairFly',fl,.000035,.00002,mat)
    La=[]
    for s in(1,-1):
        for k in range(95):
            u=rng.uniform(-.96,.98); x=s*EX+s*u*.0136; z=EZ+.0040*(1-u*u)**.72+.0006*u; y=EY-np.sqrt(max((ER+.0016)**2-(u*.0130)**2-z*z,1e-8)); ln=rng.uniform(.0050,.0085)*(1+.25*u); p=np.array([x,y,z]); d=np.array([s*u*.45,-1.,-.10]); L_=[p]
            for q in range(6): d=d+np.array([s*.03*u,0,.16]); d/=np.linalg.norm(d); p=p+d*ln/6; L_.append(p)
            La.append(L_)
        for k in range(45): u=rng.uniform(-.8,.95); x=s*EX+s*u*.0130; z=EZ-.0038*(1-u*u)**.8; y=EY-np.sqrt((ER+.0015)**2-(u*.0128)**2-z*z); p=np.array([x,y,z]); d=np.array([s*u*.4,-.8,-.55]); La.append([p+d*t*.0032 for t in np.linspace(0,1,7)])
    h4=hair('Lashes',La,.000055,.00001,mat); return [h1,h2,h3,h4]
def ruffle(r0,r1,z0,z1,n,amp,mat,cy=.03,sq=.85,seed=0,m=10,N_=420,scal=.0,tilt=0.,name='Ruffle'):
    A=np.linspace(0,2*np.pi,N_,endpoint=False); V=[];U=[]; nz=np.array([vnoise(np.array([np.cos(a)*3+seed,np.sin(a)*3,seed*1.])) for a in A])
    for j in range(m):
        t=j/(m-1); f=np.sin(n*A+2.2*nz+seed)*amp*t**.8; r=r0+(r1-r0)*t; V.append(np.stack([(r+f*.35)*np.cos(A),cy+(r+f*.35)*sq*np.sin(A),z0+(z1-z0)*t+f*.9+tilt*np.sin(A)+(scal*np.abs(np.sin(n*1.5*A)) if j==m-1 else 0)],1)); U.append(np.stack([A/6.28*60,np.full(N_,t)],1))
    o=mesh(name,np.vstack(V),grid_faces(m,N_,wrapv=True),mat,uv=np.vstack(U)); return o
def lace(name,c=.012,holes=True,fog=False):
    def b(N):
        uv=N.sep(N.uv()); p=N.comb(N.mul(uv[0],1.),N.mul(uv[1],3.2),0); v=N.voro(p,2.,'DISTANCE_TO_EDGE',rand=.35); v2=N.voro(p,7.,'DISTANCE_TO_EDGE',rand=.6); band=N.mr(uv[1],.80,.84,0,1); band2=N.mr(uv[1],.18,.14,0,1); a=N.math('MAXIMUM',N.math('MAXIMUM',N.mr(v,.10,.13,1,0),N.mul(N.mr(v2,.045,.06,1,0),.9)),N.math('MAXIMUM',N.mul(band,N.mr(v2,.16,.14,0,1)),band2)); return N.prin(c,.7,.3,alpha=a if holes else None,sheen=.3)
    return material(name,b,fog=fog)
def velvet(name='Velvet',c=.006,fog=False): return material(name,lambda N:N.prin(N.add(c,N.mul(N.noise(N.obj(),30,4),c)),.75,.2,normal=N.bump(N.noise(N.obj(),900,2),.15,.0005),sheen=.9,sheenr=.28),fog=fog)
def dress(Ve,La,Wh):
    S=Sculpt((-.23,-.16,-.50),(.23,.16,-.125),.0022); S.ell((0,.030,-.265),(.094,.062,.115)); S.ell((0,.032,-.40),(.078,.056,.12),.05); S.chain([(-.102,.040,-.176),(-.045,.030,-.150),(.045,.030,-.150),(.102,.040,-.176)],[.034,.034,.034,.034],.035); S.cone((0,.026,-.17),(0,.024,-.118),.040,.034,.02)
    S.warp(lambda p:.0016*np.sin(p[:,0]*300)*smooth(-.185,-.2,p[:,2])*smooth(.055,.045,np.abs(p[:,0]))*(p[:,1]<.03)+.0012*fbm(p*22,3,2),.02); S.mesh('Bodice',Ve)
    for s in(1,-1):
        T=Sculpt((-.05,-.22,-.42) if s>0 else (-.26,-.22,-.42),(.26,.13,-.12) if s>0 else (.05,.13,-.12),.0022); sh=np.array([s*.118,.038,-.184]); el=np.array([s*.170,-.030,-.345]); T.ell(tuple(sh+[s*.014,-.004,-.012]),(.054,.056,.060)); 
        def gath(p,s=s): d=p-sh-np.array([s*.014,-.004,-.012]); a=np.arctan2(d[:,1],d[:,0]*s); return .0034*np.sin(a*19+1.3*np.sin(a*3))*smooth(.0,.04,np.abs(d[:,2]))
        T.warp(gath,.02); T.chain([sh+[s*.020,-.010,-.045],el],[.033,.029],.016); wr=np.array([s*.085*HK,-.205+(.048 if s<0 else .0355)*HK,-.190+(-.0985 if s<0 else -.117)*HK+HD]); T.chain([el,wr],[.029,.0198],.014); T.warp(lambda p:.0024*fbm(p*np.array([26,26,26]),3,4)+.0022*np.sin((p@np.array([s*.6,-.5,.62]))*170+3*fbm(p*9,2,5)),.02); T.mesh('Sleeve',Ve)
        # lace cuff
        ax=(wr-el)/np.linalg.norm(wr-el); for_=ruffle(.0185,.0268,0,.016,15,.0024,La,cy=0,sq=1.,seed=3+s,N_=260,name='Cuff'); for_.location=tuple(wr-ax*.004); for_.rotation_mode='QUATERNION'; for_.rotation_quaternion=Vector(ax).to_track_quat('Z','Y')
    ruffle(.0345,.079,-.1265,-.1330,26,.0062,La,cy=.026,sq=.90,seed=1,name='CollarA'); ruffle(.0345,.062,-.1215,-.1200,24,.0056,Wh,cy=.026,sq=.90,seed=2,name='CollarB'); ruffle(.0335,.0345,-.129,-.104,40,.0007,Ve,cy=.0265,sq=.93,seed=4,m=8,name='Choker')
    # small silver cross on a ribbon
    Si=material('Silver',lambda N:N.prin(.62,.28,.5,metal=1.,normal=N.bump(N.noise(N.obj(),300,3),.2,.0006)),fog=False); from rt import arch; B=arch.Batch(); r=np.random.default_rng(1); B.beam((0,-.0365,-.160),(0,-.0395,-.190),.0040,.0028,(0,-1,0),r,3,0); B.beam((-.0095,-.0378,-.1690),(.0095,-.0378,-.1690),.0040,.0028,(0,-1,0),r,3,0); B.build('Cross',Si)
    hair('Cord',[[(-.030,-.010,-.128),(-.020,-.0285,-.142),(-.004,-.0362,-.158),(0,-.0372,-.160)],[(.030,-.010,-.128),(.020,-.0285,-.142),(.004,-.0362,-.158),(0,-.0372,-.160)]],.0007,.0007,Ve)
HK=.85; HD=-.0065
def hands(mat,C,vox=.00065,nail=None):
    """two hands clasped round the stem below the bloom centre C"""
    C=np.array(C,float); S=Sculpt((-.112,-.055,-.160),(.112,.095,-.005),vox)
    def finger(m,p,d,t,r,bend=0):
        pts=np.array([m,p,d,t],float); r=r*HK*.93; S.chain(pts,[r*1.12,r*1.0,r*.88,r*.70],.0024,n=None); S.ell(p,(r*1.05,)*3,.004); S.ell(d,(r*.94,)*3,.003)
        for q,(a,b) in ((p,(m,d)),(d,(p,t))): # skin folds over the joints
            v=(np.array(b)-np.array(a)); v/=np.linalg.norm(v); o=np.array(q)+np.array([0,-1,.0])*r*1.06; u=np.cross(v,[0,-1,0]); u/=np.linalg.norm(u)+1e-9
            for k in(-.0016,0,.0016): S.chain([o+v*k-u*r*.55,o+v*k*1.2+np.array([0,-.0002,0]),o+v*k+u*r*.55],[.00012,.00032,.00012],.0009,'cut')
    H=[]; NL=[]
    for side,(dy,dz) in ((-1,(0,0)),(1,(-.0125,-.0185))):
        f=lambda x,y,z:(side*x*HK,(y+dy)*HK,(z+dz)*HK+HD)
        S.ell(f(.037,.012,-.076),(.027*HK,.0128*HK,.0325*HK),.006,rot=(0,0,side*-.35)); S.chain([f(.050,.018,-.080),f(.074,.034,-.094),f(.100,.073,-.108)],[.0178*HK,.0142*HK,.0150*HK],.011,flat=((0,1,0),.82)); 
        if side<0: FG=[((.0215,-.004,-.0525),(-.0085,-.0175,-.0490),(-.0250,-.0105,-.0505),(-.0305,.0040,-.0520),.0064),((.0200,-.006,-.0680),(-.0120,-.0205,-.0650),(-.0290,-.0125,-.0665),(-.0345,.0035,-.0680),.0067),((.0205,-.005,-.0830),(-.0100,-.0195,-.0805),(-.0265,-.0115,-.0820),(-.0320,.0040,-.0830),.0063),((.0230,-.002,-.0965),(-.0030,-.0150,-.0950),(-.0170,-.0090,-.0955),(-.0230,.0040,-.0960),.0055)]
        else: FG=[((.0235,-.006,-.0540),(-.0060,-.0205,-.0525),(-.0220,-.0150,-.0545),(-.0305,-.0020,-.0560),.0064),((.0220,-.008,-.0695),(-.0090,-.0235,-.0685),(-.0265,-.0165,-.0700),(-.0345,-.0020,-.0710),.0067),((.0225,-.007,-.0845),(-.0075,-.0225,-.0840),(-.0245,-.0155,-.0850),(-.0325,-.0015,-.0855),.0063),((.0245,-.004,-.0980),(-.0010,-.0175,-.0985),(-.0155,-.0125,-.0990),(-.0235,-.0005,-.0990),.0055)]
        for m,p,d,t,r in FG: finger(f(*m),f(*p),f(*d),f(*t),r)
        th=[(.0330,-.002,-.0660),(.0215,-.0110,-.0470),(.0125,-.0150,-.0350),(.0055,-.0150,-.0260)] if side<0 else [(.0360,.004,-.0580),(.0270,-.0040,-.0360),(.0190,-.0060,-.0230),(.0125,-.0050,-.0130)]
        finger(*[f(*q) for q in th],.0074); S.ell(f(.034,-.001,-.066),(.0130*HK,.0108*HK,.0165*HK),.009); NL.append((np.array(f(*th[2])),np.array(f(*th[3]))))
    S.blur(.0009); o=S.mesh('Hands',mat,keep=2); o.location=tuple(C)
    # dark lacquered thumb nails, pressed into the tips
    if nail is not None:
        for a,t in NL:
            ax=(t-a)/np.linalg.norm(t-a); nn=np.array([0,-1.,.12]); nn-=ax*(nn@ax); nn/=np.linalg.norm(nn); sd=np.cross(nn,ax); r=.0074*HK*.93*.80; V=[]
            for u in np.linspace(0,1,12):
                for v in np.linspace(-1,1,11):
                    hw=r*.88*(1-max(0,(u-.62)/.38)**2.6*.75)*(1-max(0,(.18-u)/.18)**2*.45); V.append(t+ax*(-.0062+.0098*u)+sd*v*hw+nn*(r*(1.0-.46*(v*hw/r)**2*1.1)+.0002-.0016*max(0,u-.55)**1.5))
            q=mesh('Nail',V,grid_faces(12,11),nail); q.modifiers.new('s','SOLIDIFY').thickness=.0004; m=q.modifiers.new('b','SUBSURF'); m.levels=m.render_levels=1; q.parent=o
    return o
def handmat(C,fog=False):
    def b(N):
        o=N.obj(); n=N.noise(o,60,5,.6); n2=N.noise(o,900,3,.6); pt=N.geo('Pointiness'); cav=N.mr(pt,.44,.495,.45,1.); kn=N.mr(N.noise(o,30,3),.55,.8,0,.22); c=N.mul(N.add(.52,N.mul(n,.14)),cav); c=N.mixf(kn,c,.30); return N.prin(c,.42,.42,normal=N.bump(n2,.14,.0004),sss=.28,sssr=(.0050,.0035,.0025))
    return material('HandSkin',b,fog=fog)
if __name__=='__main__':
    from rt.clay import clay
    reset(); M=skinmat(); h,_=head(M); e=eyes(); kw=dict(own=True,res=(800,900),samples=48,key=2.2,bg=.5); hs=hands(handmat(0),(0,-.205,-.195))
    clay(ROOT+'/qa/girl',objs=[h],views=((-90,0),(-50,4),(-12,0)),center=(0,0,-.01),size=.125,**kw); clay(ROOT+'/qa/hand',objs=[hs],views=((-90,0),),center=(0,-.205,-.27),size=.09,**kw)
