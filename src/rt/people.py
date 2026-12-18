from rt.core import *
from rt.sdf import Sculpt
from rt import xpbd, sim
from rt.raven import m2e
def wool(name='Wool',lo=.008,hi=.026,sheen=.35,red=False,fog=True,rough=.85):
    def b(N):
        uv=N.uv(); u=N.sep(uv); n=N.noise(N.obj(),3,5,.6); w=N.math('MULTIPLY',N.math('SINE',N.mul(u[0],900)),N.math('SINE',N.mul(u[1],900))); f=N.noise(uv,90,4,.7)
        return N.prin(N.mixf(N.mr(n,.3,.7,0,1),lo,hi),rough,.25,normal=N.bump(N.add(N.mul(w,.2),f),.25,.002),sheen=sheen,sheenr=.4)
    return material(name,b,fog=fog)
def skin(name='Skin',c=.46,fog=True): return material(name,lambda N:N.prin(N.mul(N.add(.75,N.mul(N.noise(N.obj(),14,5,.6),.5)),c),.5,.4,normal=N.bump(N.noise(N.obj(),60,4),.12,.002),sss=.2,sssr=(.012,.006,.004)),fog=fog)
POSES={ # (elbow L, hand L, elbow R, hand R) in local coords, facing +y, L = -x
 'clasp':((-.24,.03,1.17),(-.03,.25,1.05),(.24,.03,1.17),(.03,.26,1.03)),
 'weep':((-.22,.10,1.16),(-.04,.22,1.12),(.21,.20,1.25),(.035,.165,1.545)),
 'book':((-.23,.08,1.18),(-.085,.33,1.22),(.23,.08,1.18),(.085,.33,1.22)),
 'hang':((-.24,-.02,1.15),(-.25,.05,.90),(.24,-.02,1.15),(.25,.05,.90)),
 'akimbo':((-.24,-.02,1.15),(-.25,.05,.90),(.37,-.06,1.18),(.19,.10,1.04)),
 'watch':((-.24,-.02,1.15),(-.25,.05,.90),(.25,.05,1.17),(.10,.27,1.16)),
 'cane':((-.23,.02,1.15),(-.08,.22,1.02),(.24,.08,1.14),(.20,.34,1.00))}
class Person:
    def __init__(s,pos,yaw,M,h=1.70,pose='clasp',stoop=0.,headrot=(0,0,0),motion=None,headmotion=None,seed=0,fat=1.,walk=0.,vox=.011):
        s.pos=np.array(pos,float); s.yaw=yaw; s.k=h/1.70; s.M=M; s.pose=POSES[pose]; s.stoop=stoop; s.motion=motion or (lambda t:(0,0,0,0)); s.hm=headmotion or (lambda t:(0,0,0)); s.hr=np.array(headrot,float); s.seed=seed; s.fat=fat; s.walk=walk; s.rng=np.random.default_rng(seed); s.obs=[]; s.name=f'P{seed}'; s.vox=vox
        s.root=empty(s.name); s.head=empty(s.name+'Head'); s.head.parent=s.root; s.nk=s.bend(np.array([0,.0,1.47])); s.head.location=tuple(s.nk*s.k)
    def bend(s,p):
        """stoop: bend the spine forward about the waist"""
        p=np.array(p,float); q=np.atleast_2d(p).copy(); a=s.stoop*smooth(.92,1.45,q[:,2]); z0=.95; y=q[:,1]*np.cos(a)+(q[:,2]-z0)*np.sin(a); z=z0+(q[:,2]-z0)*np.cos(a)-q[:,1]*np.sin(a); m=q[:,2]>z0; q[m,1]=y[m]; q[m,2]=z[m]; return q.reshape(p.shape)
    def xf(s,t):
        dx,dy,dyaw,roll=s.motion(t); a=s.yaw+dyaw; R=np.array(Euler((0,roll,a)).to_matrix()); f=R@np.array([0,1.,0]); p=s.pos+np.array([dx,dy,0])@np.array(Euler((0,0,s.yaw)).to_matrix()).T+np.array([-math.sin(s.yaw),math.cos(s.yaw),0])*s.walk*t; return R,p
    def W(s,p,t): R,o=s.xf(t); return (np.atleast_2d(s.bend(p))*s.k)@R.T+o
    def caps(s,t,arms=True,head=False):
        f=s.fat; W=lambda p:s.W(p,t)[0]; L=[(W((0,0,1.00)),W((0,.005,1.30)),.145*f*s.k,.150*f*s.k),(W((-.135,-.01,1.385)),W((.135,-.01,1.385)),.072*s.k,.072*s.k),(W((-.06,-.015,.92)),W((.06,-.015,.92)),.155*f*s.k,.155*f*s.k),(W((0,-.01,1.40)),W((0,.005,1.52)),.075*s.k,.058*s.k)]
        g=2*math.pi*.92*t+s.seed if s.walk else 0.; st=.30 if s.walk else 0
        for i,x in enumerate((-.095,.095)):
            ph=g+i*math.pi; sw=st*math.sin(ph); L.append((W((x,0,.90)),W((x,sw*.55,.48)),.095*f*s.k,.070*s.k)); L.append((W((x,sw*.55,.48)),W((x,sw-.05*st*(1+math.cos(ph)),.09+.10*st*max(0,math.cos(ph)))),.070*s.k,.055*s.k))
        if arms:
            for (e,h,x) in ((s.pose[0],s.pose[1],-.175),(s.pose[2],s.pose[3],.175)): L+= [(W((x,0,1.375)),W(e),.066*s.k,.056*s.k),(W(e),W(h),.056*s.k,.042*s.k)]
        if head: L.append((W((0,.015,1.585)),W((0,.03,1.64)),.098*s.k,.100*s.k))
        return L
    def add(s,o,p): o.parent=p; s.obs.append(o); return o
    def body(s,coat=None,skinm=None,legs=True,shoe=None):
        M=s.M; b=s.bend; S=Sculpt(np.array((-.55,-.40,-.02)),np.array((.55,.75,1.60)),s.vox); f=s.fat; B=lambda p:tuple(b(p))
        S.ell(B((0,0,1.27)),(.165*f,.115*f,.20)); S.ell(B((0,.0,1.05)),(.150*f,.115*f,.17),.06); S.ell(B((0,-.01,.93)),(.175*f,.135*f,.13),.06); S.chain([B((-.165,-.005,1.385)),B((-.07,-.01,1.435)),B((.07,-.01,1.435)),B((.165,-.005,1.385))],[.060,.058,.058,.060],.05); S.cone(B((0,-.005,1.42)),B((0,.01,1.50)),.062,.054,.03)
        for (e,h,x) in ((s.pose[0],s.pose[1],-.175),(s.pose[2],s.pose[3],.175)): hh=np.array(h)+(np.array(e)-h)*.16; S.chain([B((x,0,1.375)),B(e),B(hh)],[.062,.054,.050],.03)
        S.warp(lambda p:.010*fbm(p*np.array([7,7,4])+s.seed*5,3,2)+.004*fbm(p*22+s.seed,3,4),.04); o=S.mesh(s.name+'Torso',coat or M['coat'],smooth_iter=2); o.scale=(s.k,)*3; s.add(o,s.root)
        sk=skinm or M['skin']
        for i,(e,h) in enumerate(((s.pose[0],s.pose[1]),(s.pose[2],s.pose[3]))):
            e=np.array(b(e));h=np.array(b(h)); d=(h-e)/np.linalg.norm(h-e); up=np.array([0,0,1.]) if abs(d[2])<.8 else np.array([0,1.,0]); sd=np.cross(d,up); sd/=np.linalg.norm(sd); G=Sculpt(h-.14,h+.14,.005); G.cone(h-d*.05,h,.027,.028); G.ell(h+d*.035,(.032,.032,.032),.02)
            for q in range(4): c=h+d*.055+sd*(q-1.5)*.018; G.chain([c,c+d*.035-up*.010,c+d*.052-up*.030],[.0105,.0095,.007],.006)
            G.cone(h+d*.015+sd*.03*(1 if i else -1),h+d*.055+sd*.045*(1 if i else -1)-up*.01,.012,.008,.01); o=G.mesh(s.name+'Hand',sk); o.scale=(s.k,)*3; s.add(o,s.root)
        if legs:
            for i,x in enumerate((-.095,.095)):
                G=Sculpt((x-.09,-.16,-.01),(x+.09,.24,.62),.009); G.chain([(x,0,.60),(x,-.005,.35),(x,-.02,.10)],[.066,.060,.042],.02); G.chain([(x,-.035,.035),(x*1.1,.07,.035),(x*1.25,.145,.028)],[.040,.042,.034],.02,flat=((0,0,1),.8)); G.field(lambda X,Y,Z:.004-Z,'inter'); o=G.mesh(s.name+'Leg',M['boot']); o.scale=(s.k,)*3; s.add(o,s.root); s.legs=getattr(s,'legs',[])+[o]
        return s
    def skull(s,hair='short',old=0.,face=True):
        nobun=hair=='swept'; hair='bun' if nobun else hair; M=s.M; n=np.array([0,0,1.47]); S=Sculpt((-.13,-.15,-.10),(.13,.17,.31),.005); H=lambda x,y,z:(x,y,z-1.47)
        S.ell(H(0,-.012,1.635),(.076,.094,.088)); S.ell(H(0,.035,1.585),(.060,.066,.078),.03); S.ell(H(0,.062,1.530),(.030,.030,.028),.03); S.cone(H(0,-.015,1.43),H(0,-.005,1.55),.056,.052,.03)
        S.chain([H(0,.094,1.612),H(0,.118,1.578),H(0,.112,1.570)],[.010,.014,.010],.012)
        for x in(-1,1): S.ell(H(x*.030,.093,1.608),(.018,.012,.011),.012,'cut'); S.ell(H(x*.078,.0,1.590),(.010,.020,.032),.008); S.chain([H(x*.012,.094,1.622),H(x*.045,.082,1.620)],[.008,.007],.010)
        S.chain([H(-.022,.092,1.548),H(0,.097,1.548),H(.022,.092,1.548)],[.004,.005,.004],.004,'cut'); s.add(S.mesh(s.name+'Skull',M['skin']),s.head); s.obs[-1].scale=(s.k,)*3
        r=s.rng; P=[]; dens={'short':2600,'bun':3400,'fringe':1300,'bald':0}.get(hair,2600)
        for q in range(dens):
            a=r.uniform(0,2*np.pi); e=r.uniform(-.35,1.5); d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]); 
            if d[1]>.55-.5*max(d[2]-.5,0) and d[2]<.80: continue
            if hair=='fringe' and d[2]>.42: continue
            p=np.array(H(0,-.012,1.635))+d*np.array([.077,.095,.089]); L=r.uniform(.05,.09) if hair!='bun' else r.uniform(.08,.12); fl=np.array([d[0]*.35,-.75 if hair=='bun' else -.4,-.55 if hair!='bun' else .05]); pts=[p]
            for k in range(6):
                g=fl+r.normal(0,.10,3); c=p-np.array(H(0,-.012,1.635)); nn=c/np.array([.077,.095,.089])**2; nn/=np.linalg.norm(nn); g=g-nn*(g@nn)+nn*.03; g/=np.linalg.norm(g); p=p+g*L/6; pts.append(p)
            P.append(pts)
        if P: o=s.add(hair_(s.name+'Hair',np.array(P),.0011 if hair!='fringe' else .0013,M['hairw'] if old>.5 else M['hair']),s.head); o.scale=(s.k,)*3
        if hair=='bun' and not nobun: G=Sculpt((-.07,-.2,.08),(.07,-.04,.26),.005); G.ell((0,-.118,.175),(.040,.036,.038)); G.warp(lambda p:.004*np.sin(p[:,2]*260+p[:,0]*190),.02); o=s.add(G.mesh(s.name+'Bun',M['hairw'] if old>.5 else M['hair']),s.head); o.scale=(s.k,)*3
        return s
    def hat(s,kind='wide'):
        M=s.M; A=np.linspace(0,2*np.pi,56,endpoint=False); r=s.rng
        if kind=='wide': pr=[(.0,.122),(.050,.125),(.080,.119),(.089,.105),(.093,.070),(.099,.030),(.102,.018),(.135,.012),(.195,.016),(.215,.022),(.216,.018),(.195,.010),(.135,.005),(.100,.006),(.094,.010)]
        elif kind=='low': pr=[(.0,.110),(.060,.112),(.088,.104),(.097,.085),(.100,.030),(.104,.016),(.130,.008),(.165,.002),(.178,.004),(.179,.0),(.163,-.004),(.125,.001),(.098,.006)]
        q=catmull(np.array(pr),52); V=[]
        for rr,z in q: w=1+.02*np.sin(2*A+s.seed); V.append(np.stack([rr*.92*w*np.cos(A),rr*1.06*w*np.sin(A)-.008,z+smooth(.10,.21,rr)*(.018*np.sin(2*A+s.seed*2)+.010*np.sin(3*A+s.seed))],1))
        o=mesh(s.name+'Hat',np.vstack(V),grid_faces(52,56,wrapv=True),M['felt']); o.location=(0,-.004*s.k,(1.668-1.47)*s.k); o.rotation_euler=(-.06+r.normal(0,.03),r.normal(0,.03),0); o.scale=(s.k,)*3; s.add(o,s.head); 
        B=np.vstack([np.stack([rr*.92*np.cos(A),rr*1.06*np.sin(A)-.008,np.full(56,z)],1) for rr,z in((.1015,.022),(.1000,.030),(.0975,.048),(.0955,.052))]); o2=mesh(s.name+'Band',B,grid_faces(4,56,wrapv=True),M['coat']); o2.location=o.location; o2.rotation_euler=o.rotation_euler; o2.scale=o.scale; s.add(o2,s.head); return s
    def bonnet(s,m=None):
        S=Sculpt((-.14,-.17,.0),(.14,.17,.34),.005); c=(0,-.014,.168); S.ell(c,(.104,.124,.116)); S.ell((0,-.070,.085),(.066,.052,.070),.04); S.ell((0,-.01,.16),(.090,.108,.102),.0,'cut'); S.field(lambda X,Y,Z:-(Y-.062-.35*(Z-.14)*0-.10*(Z-.12)),'cut',.004)
        A=np.linspace(-.30,np.pi+.30,40); P=[(.104*np.cos(a),.060+.018*np.sin(a),.165+.110*np.sin(a)) for a in A]; S.chain(P,[.014]*40,.016); S.warp(lambda p:.0016*np.sin(np.arctan2(p[:,0],p[:,2]-.165)*26)*smooth(.02,.08,p[:,1])+.003*fbm(p*30,3,2),.02); o=S.mesh(s.name+'Bonnet',m or s.M['coat'],keep=2); o.scale=(s.k,)*3; return s.add(o,s.head) and s
    def key(s,F,fps=24):
        for f in range(0,F+2):
            t=(f-1)/fps; R,p=s.xf(t); s.root.location=tuple(p); s.root.rotation_euler=Matrix(R).to_euler(); s.root.keyframe_insert('location',frame=f); s.root.keyframe_insert('rotation_euler',frame=f); h=s.hr+np.array(s.hm(t)); s.head.rotation_euler=(-h[0]-s.stoop*.85,h[1],h[2]); s.head.keyframe_insert('rotation_euler',frame=f)
            if s.walk:
                for i,o in enumerate(s.legs):
                    ph=2*math.pi*.92*t+s.seed+i*math.pi; sw=.30*math.sin(ph); o.rotation_euler=(math.atan(sw/.85),0,0); o.location=(0,0,.05*max(0,math.cos(ph))); o.keyframe_insert('rotation_euler',frame=f); o.keyframe_insert('location',frame=f)
        for x in [s.root,s.head]+(s.legs if s.walk else []): sim.linear(x)
        return s
    # ------------------------------------------------ simulated garments
    def garment(s,X0,faces,uv,pins,mat,F,pre=64,rest=None,wind=None,ground=None,head=False,mass=.38,bend=.8,name='Cloth',thick=.004,arms=True,sub=12,cols=(),pinlocal=None,drag=1.,fric=.5):
        """X0 local coords. runs in world space. pins follow the body"""
        t0=-pre/24.; k=s.k; pl=np.asarray(X0,float)[list(pins)]
        def W(p,t): R,o=s.xf(max(t,0.)); return (np.atleast_2d(s.bend(p))*k)@R.T+o
        Xw=W(X0,0); C=xpbd.Cloth(Xw,faces,pins,mass=mass,bend=bend,rest=None if rest is None else np.asarray(rest)*k,seed=s.seed); cap=xpbd.capsules(lambda t:s.caps(max(t+t0,0.),arms,head)+list(cols),.010)
        def col(p,x,t,fr):
            p=cap(p,x,t,fr); g=(ground(p[:,0],p[:,1]) if callable(ground) else np.full(len(p),ground or 0.))+.008; m=p[:,2]<g; p[m,2]=g[m]; p[m,:2]=x[m,:2]+(p[m,:2]-x[m,:2])*.3; return p
        arr=C.run(pre+F,wind=wind,collide=col,pinfn=lambda t,p:W(pl,t+t0),sub=sub,out_from=pre,damp=.8,fric=fric,drag=drag)
        o=mesh(s.name+name,arr[0],np.array(faces),mat,uv=uv); sim.play(o,arr); m=o.modifiers.new('sub','SUBSURF'); m.levels=m.render_levels=1; m=o.modifiers.new('sol','SOLIDIFY'); m.thickness=thick; m.offset=0; return o
    def skirt(s,mat,F,z0=1.04,r0=.135,r1=.40,hem=.04,n=84,m=30,folds=15,wind=None,ground=None,**kw):
        A=np.linspace(0,2*np.pi,n,endpoint=False); X=[];U=[]; f=s.fat; ph=s.rng.uniform(0,6)
        for j in range(m):
            t=j/(m-1); z=z0+(hem-z0)*t; r=(r0*f+(r1-r0*f)*t**.8); am=.010+.050*t; rr=r+am*(np.cos(folds*A+ph+.9*np.sin(2*A+ph))+.5*np.cos((folds*.6//1)*A+2*ph)); X.append(np.stack([rr*np.cos(A),rr*.80*np.sin(A)-.006,np.full(n,z)],1)); U.append(np.stack([A/6.28*2.5,np.full(n,t)],1))
        X=np.vstack(X); fc=grid_faces(m,n,wrapv=True); return s.garment(X,fc,np.vstack(U),range(n),mat,F,wind=wind,ground=ground,name='Skirt',**kw)
    def cloak(s,mat,F,L=1.15,r0=.085,z0=1.475,phi=1.0*np.pi,n=70,m=34,gap=.55,alpha=.62,wind=None,ground=None,hood=False,name='Cloak',**kw):
        """open-front cape. rest = flat annulus sector of angle phi -> natural folds"""
        A=np.linspace(np.pi/2+gap/2,np.pi/2+2*np.pi-gap/2,n); B=np.linspace(0,phi,n); X=[];R=[];U=[]
        for j in range(m):
            q=j/(m-1)*L; R.append(np.stack([(r0*1.5+q)*np.cos(B),(r0*1.5+q)*np.sin(B),0*B],1)); d=min(q,.17); e=q-d; r=r0+d*np.sin(1.20)+e*np.sin(.20); z=z0-d*np.cos(1.20)-e*np.cos(.20)+.03; fo=.0+.035*smooth(.15,.8,q)*np.cos(11*A+s.seed); X.append(np.stack([(r*1.18+fo)*np.cos(A),(r*.92+fo)*np.sin(A)-.005,np.full(n,z)],1)); U.append(np.stack([B*.8,np.full(n,q)],1))
        X=np.vstack(X); fc=grid_faces(m,n)[:,::-1]; return s.garment(X,fc,np.vstack(U),range(n),mat,F,rest=np.vstack(R),wind=wind,ground=ground,name=name,**kw)
    def veil(s,mat,F,w=.95,d=.95,n=46,wind=None,ground=None,off=-.17,name='Veil',**kw):
        u=np.linspace(-.5,.5,n); X,Y=np.meshgrid(u*w,u*d+off,indexing='ij'); P=np.stack([X,Y,np.full_like(X,1.765)],-1).reshape(-1,3); r2=(P[:,0]/.05)**2+((P[:,1]-.02)/.06)**2; pins=np.where(r2<1)[0]; return s.garment(P,grid_faces(n,n),np.stack([X,Y],-1).reshape(-1,2),pins,mat,F,wind=wind,ground=ground,head=True,name=name,**kw)
def hair_(name,P,r,mat): return hair(name,P,r,r*.4,mat)
if __name__=='__main__':
    from rt.clay import clay
    reset(); M={k:None for k in('coat','skin','boot','hair','hairw','felt')}; import time; t=time.time()
    a=Person((0,0,0),0,M,pose='weep',seed=1).body().skull('bun').key(2); a.skirt(None,2,ground=0.); a.veil(None,2,ground=0.); a.cloak(None,2,L=.62,ground=0.,gap=.8)
    b=Person((1.1,0,0),.4,M,pose='hang',seed=2,h=1.78).body().skull('short').hat('wide').key(2); b.cloak(None,2,L=1.22,ground=0.)
    c=Person((2.2,0,0),-.6,M,pose='book',seed=3,h=1.74,stoop=.12,headrot=(.5,0,0)).body().skull('fringe',old=1).key(2); c.skirt(None,2,z0=1.36,r0=.16,r1=.33,ground=0.); print('t',time.time()-t)
    clay(ROOT+'/qa/people',views=((90,6),(-60,10)),res=(1100,900),zoom=1.35,samples=24)
