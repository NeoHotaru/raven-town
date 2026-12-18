"""the funeral of shot 6: one townsperson per run -> assets/cast/<name>.blend.   b.sh src/cast.py -- a [--pic]"""
import time; from rt.core import *
from rt import folk,brim,garment as g,hair,xpbd,mp
from rt.folk import Folk,OLD,pose_hand
import laven,mourner
nz=g.nz; A=sys.argv[sys.argv.index('--')+1:]; who=A[0]; F=SHOTS[6][0]; T0=time.time()
SUN=Vector((-.55,.75,.42)).normalized(); pp=dict(a=(-1.20,-1.75),b=(-1.95,-3.4),c=(2.15,-3.1),d=(2.95,-1.8),e=(2.55,-4.9),g=(1.42,-2.3),w1=(-3.15,1.5),w2=(-2.45,1.8),x=(2.05,.9),y=(.10,1.5),P=(.75,-.40)); G=(-.35,-1.2)
to=lambda p,q:math.atan2(q[0]-p[0],-(q[1]-p[1])); YAW=dict(a=to(pp['a'],G)-.42,b=to(pp['b'],G),c=to(pp['c'],G)+.50,d=to(pp['d'],G)-.35,e=1.19,g=to(pp['g'],G),w1=to(pp['w1'],pp['w2'])-.25,w2=to(pp['w2'],pp['w1'])+.25,x=to(pp['x'],G)+.25,y=to(pp['y'],G)-.1,P=to(pp['P'],(-.6,-2.8)))
def fog(): return make_fog(start=9.5,a=.007,b=.055,H=2.6,z0=0,col=.30,glow=.42,sun=SUN,gpow=3,namp=.45,nscale=.10,wind=(.45,.05,0),reach=38,far=80,vgrad=.2)
def wind(s,k=1.): y=YAW[who]; w=np.array([.75,.12]); c,d=math.cos(-y),math.sin(-y); return xpbd.gust((k*(w[0]*c-w[1]*d),k*(w[0]*d+w[1]*c),0.),.6,.8,s)
sob=lambda t,f=0.:max(0.,math.sin(t*2.6+.4+f))**.6*(.5+.5*math.sin(t*19+f*3))
br=lambda t,f=0.:math.sin(t*1.75+f)
def wool(n,c,sp=.0018,**k): return g.wool(n,tuple(np.array([1.,.97,.94])*c),sp,slub=.3,worn=.6,bump=.6,**k)
if __name__=='__main__':
    reset(); fog(); seed=60+sorted(pp).index(who); BK=[wool('WoolBlack',.012),wool('WoolCoal',.022),wool('WoolBrown',.034)]; LI=folk.linen('LinenF',.42); LB=folk.leather(); FE=folk.felt(); SI=g.silk('HatBand',.010); HO=wool('HoseW',.024,.0016); wk=dict(seed=seed)
    P=dict(a=dict(gender=0.,age=.66,muscle=.42,weight=.46,height=.46,prop=.45),b=dict(gender=1.,age=.66,muscle=.52,weight=.50,height=.62),c=dict(gender=0.,age=.78,muscle=.45,weight=.70,height=.42,prop=.35),d=dict(gender=1.,age=.55,muscle=.50,weight=.40,height=.60,prop=.6),e=dict(gender=1.,age=.70,muscle=.55,weight=.70,height=.50),g=dict(gender=0.,age=.94,muscle=.35,weight=.45,height=.32,prop=.3),w1=dict(gender=1.,age=.74,muscle=.5,weight=.62,height=.46),w2=dict(gender=0.,age=.68,muscle=.4,weight=.55,height=.46),x=dict(gender=1.,age=.80,muscle=.48,weight=.52,prop=.42,height=.50),y=dict(gender=0.,age=.50,muscle=.4,weight=.40,height=.48,prop=.6),P=dict(gender=1.,age=.85,muscle=.42,weight=.40,height=.58,prop=.5))[who]
    if who=='x': seed=11
    tg={k:v*(.35 if who in'y' else .8 if P['gender']==0 else 1.) for k,v in OLD.items()}
    if who=='x': tg=dict(OLD,**{'head/head-square':.20,'chin/chin-prominent-incr':.12})
    if who=='P': tg=dict(OLD,**{'head/head-oval':.4,'cheek/*-cheek-volume-decr':.5,'nose/nose-hump-incr':.5,'chin/chin-prominent-incr':.2})
    s=Folk('Cast_'+who,seed=seed,lod=1,targets=tg,wr=.85 if P['age']>.6 else .2,bald=who in'xP',**P); K=s.K; wd=wind(seed)
    z=lambda b:s.h0(b)[2]; sh=z('upperarm01.L'); wa=z('spine04'); L=K.len; rh=sh/1.375     # heights scale with the body
    def weepR(t,ph,H='R'):      # one hand with the kerchief at the eyes, the other under the elbow
        O='L' if H=='R' else 'R'; m=1 if H=='R' else -1; X=K.xf('head'); e=X[:3,:3]@s.L['e']+X[:3,3]; f,u,sx=-X[:3,1],X[:3,2],X[:3,0]*m; k=sob(t,ph); pose_hand(K,H,e+f*(.062-.006*k)-u*.130-sx*.040,u*.95+sx*.22-f*.18,-f,(-.75*m,-.45,-.8),(16,30,18)); w=K.h('wrist.'+H); el=K.h('lowerarm01.'+H); pose_hand(K,O,el*.35+w*.65+np.array([.085*m,-.035,-.115]),(-m,.15,.35),(0.1*m,.45,1),(.6*m,.1,-1),(34,40,22))
    def clasp(t=0,c=(0,-.245,.905)): c=np.array(c)*rh+np.array([K.h('spine02')[0]*.5,0,0]); pose_hand(K,'R',c+[-.070,.035,.020],(.80,-.25,-.50),(.12,.95,-.20),(-.6,.5,-.8),(26,30,16)); pose_hand(K,'L',c+[.072,.005,.035],(-.80,-.20,-.50),(-.12,.95,-.20),(.6,.5,-.8),(30,34,18))
    def grab(S,z_=1.20,x=.10,y=-.205): sg=1 if S=='L' else -1; pose_hand(K,S,(sg*x*rh,y*rh,z_*rh),(-sg*.62,-.10,.42),(0,1,.1),(sg*.8,.1,-1),(52,62,34),(24,26))
    def clasp_r(): pose_hand(K,'R',np.array([-.10,-.215,1.00*rh])+[K.h('spine02')[0]*.5,0,0],(.80,-.15,.10),(0,1,0),(-.8,.3,-1),(30,36,20))
    feet=((.03,10),(-.06,20)); hats=[]; G_={}
    if who=='a': pose=lambda t:(s.stand(shift=.030,roll=2.5,stoop=19+1.6*sob(t),side=-3,twist=5,head=(-4,25+4*sob(t),-6),feet=feet,shrug=5+6*sob(t)),weepR(t,0),s.lids(16))
    if who=='b': pose=lambda t:(s.stand(shift=-.038+.004*br(t),roll=3.5,stoop=9+.5*br(t),side=3,twist=-6,head=(6,17,5),feet=((-.05,20),(.04,10))),grab('R',1.19+.003*br(t)),s.hang('L'),s.lids(9))
    if who=='c': pose=lambda t:(s.stand(shift=.026,roll=2.5,stoop=15+1.5*sob(t,1.9),side=-2,twist=-5,head=(5,22+4*sob(t,1.9),5),feet=feet,shrug=4+6*sob(t,1.9)),weepR(t,1.9,'L'),s.lids(16))
    if who=='d':        # shifts his weight, looks over his shoulder, shifts back
        m=lambda t:smooth(.30,1.05,t)-smooth(1.75,2.55,t); pose=lambda t:(s.stand(shift=-.040+.080*m(t),roll=3.6,stoop=6+2*m(t),side=4-8*m(t),twist=8-16*m(t),head=(4+46*(smooth(.15,.70,t)-smooth(1.9,2.5,t)),9-5*m(t),-4+8*m(t)),feet=((.02,16),(-.05,18)),shrug=3+4*m(t)),grab('L',1.18+.05*m(t),.11),s.hang('R',(.27,-.05+.05*m(t),.87*rh)),s.lids(4))
    if who=='e':
        pose=lambda t:(folk.walk(s,t,.80,.86),grab('L',1.17,.07),clasp_r())
    if who=='g':        # bent over a stick
        cn=np.array([-.17,-.395,.80])*[1,1,rh*1.02]; pose=lambda t:(s.stand(shift=-.02,roll=2,stoop=44+1.2*br(t),side=-3,twist=-5,head=(3,-2+2*br(t,1),4),feet=((.04,12),(-.05,16)),shrug=6),pose_hand(K,'R',cn+[0,.072,.052],(.06,-.95,-.42),(.10,-.25,-1),(-.7,.6,-.5),(44,58,30)),grab('L',1.00,.04,-.31),s.lids(8))
    if who=='w1': pose=lambda t:(s.stand(shift=.034,roll=3,stoop=15+1.4*math.sin(t*2.3),side=-7,twist=6,head=(12+3*math.sin(t*2.9),13+6*max(0,math.sin(t*6.)),-9),feet=feet),clasp(),s.lids(6))
    if who=='w2': pose=lambda t:(s.stand(shift=-.030,roll=3,stoop=9+.6*br(t),side=6,twist=-5,head=(-10,11+3*max(0,math.sin(t*3.4+1)),9),feet=((-.05,18),(.03,10))),clasp(),s.lids(6))
    if who=='y':
        def pray(): c=np.array([K.h('spine01')[0]*.6,-.235,1.135])*[1,1,rh]; pose_hand(K,'R',c+[-.021,0,0],(.06,-.42,1),(1,0,0),(-.8,.2,-1),(7,6,4),(4,6)); pose_hand(K,'L',c+[.021,0,0],(-.06,-.42,1),(-1,0,0),(.8,.2,-1),(7,6,4),(4,6))
        pose=lambda t:(s.stand(shift=.030,roll=3,stoop=11+.6*br(t),side=-3,twist=4,head=(3,27+1.2*br(t,.5),-5),feet=feet),pray(),s.lids(17))
    if who=='x':
        h=folk.hat(FE,SI,'wide',3); s.add(h); Gr=None
        def pose(t):
            global Gr
            q=dict(mourner.POSE); q['stoop']=20+.7*br(t); q['head']=(13.,14+1.5*br(t,.6),-6.); s.stand(**q); Gr=brim.hold(K,h,G=Gr,**mourner.HOLD); s.lids(9.,-2.)
    if who=='P':        # Father Shield, reading with effort over the open book
        BO=np.array([.0,-.355,1.150*rh]); NB=np.array([0,math.sin(.5),math.cos(.5)]); VB=np.array([0,-math.cos(.5),math.sin(.5)]); bob=lambda t:np.array([0,.004*math.sin(t*2.1),.008*math.sin(t*2.1+.6)])
        def pose(t):
            s.stand(shift=.020,roll=2,stoop=15+2.2*math.sin(t*2.1),side=-2,twist=3,head=(2+4*math.sin(t*1.3),29+6*math.sin(t*4.3)*.5+3*math.sin(t*2.1+1),-3+2*math.sin(t*1.7)),feet=((.02,14),(-.03,16)),shrug=5); b=BO+bob(t)
            for S,sg in(('L',1),('R',-1)): pose_hand(K,S,b+np.array([sg*.112,0,0])-VB*.112-NB*.034,np.array([-sg*.40,0,0])+VB,NB,(sg*.9,.45,-1),(5,8,6),(0,4))
            s.lids(13)
    seq=[]
    for f in range(0,F+2): pose(f/24.); seq.append(K.P.copy())
    K.P=seq[0].copy(); s.seq=seq; X0=K.xf('head'); print('posed',round(time.time()-T0)); s.flesh(hands=.45,gaze=(0,0,-.30))
    gr=.55 if P['age']>.75 else .18 if P['age']>.6 else 0.; HM=hair.hairmat('HairC',(.05,.045,.04) if P['age']>.6 else (.018,.015,.013),.34,.45,.06,.5,grey=gr); s.brows(HM,n=240,thick=.00012,L=(.008,.014))
    if P['gender']==1.:
        if who=='x': s.hairs('recede',HM,L=(.035,.065)); s.beard(HM,L=(.026,.050))
        elif who=='P': s.hairs('bald',HM,L=(.022,.040))
        else:
            s.hairs('short',HM,n=26000,L=(.05,.085),hat=True)
            if who in('b','w1','e'): s.beard(HM,L=(.014,.030))
    c1,c2,c3=BK if who in'acdgx' else (BK[1],BK[0],BK[2]) if who in('b','w2','P') else (BK[2],BK[1],BK[0])
    s.tunic(c1); 
    if who in('b','d','e','w1','x','P'): s.buttons(folk.felt('ButtonCloth',.030))
    s.band(LI) if who not in('a','y','g','P') else None; s.collar(LI,skip=('neck',) if who!='P' else ()); print('tunic',round(time.time()-T0))
    if P['gender']==0.: s.skirt(c2,r1=.33 if who!='c' else .38,hem=.05,wind=wd); s.shoes(LB); print('skirt',round(time.time()-T0))
    elif who=='P': s.skirt(BK[0],r1=.33,hem=.05,nfold=26,wind=wd); s.shoes(LB)
    else: s.legs(c1,HO,LB,ease=.016)
    ck=dict(b=dict(L=1.16,gap=.50),d=dict(L=.98,gap=.95,front=.25),e=dict(L=1.06,gap=.55,fine=True),w1=dict(L=1.02,gap=.6),x=dict(L=1.02,gap=.50),a=dict(L=.46,gap=.9,start=60.),c=dict(L=.48,gap=.9,start=60.),g=dict(L=.62,gap=.7),w2=dict(L=.66,gap=.6),y=dict(L=.60,gap=.6),P=dict(L=1.10,gap=.05,front=math.pi,slope=40.,r0=.080,rx=1.2))[who]
    ck['low']=.034 if P['gender']==0. or who=='P' else .022
    s.cloak(folk.linen('Surplice',.46,bk=.18,bl=.28) if who=='P' else c3 if who not in'x' else BK[1],wind=wd,**ck)
    if who in('b','d','e','w1','x'): s.cape(c3 if who!='x' else BK[1],w=.085 if who!='d' else .12)
    print('cloak',round(time.time()-T0))
    if who in'agy': s.coif(LI)
    if who=='a': s.veil(BK[0],W=.66,Dp=.80,y0=.005,back=.11,wind=wd,seed=1)
    if who=='c': s.coif(LI); s.wearhat(folk.hat(FE,SI,'low',5),tilt=-9.,grow=1.12)
    if who=='g': s.veil(BK[1],W=.90,Dp=.70,y0=.045,wind=wd,seed=3)
    if who=='w2': s.coif(LI); s.wearhat(folk.hat(FE,SI,'wide',7),tilt=-6.,grow=1.12)
    if who=='y': s.veil(BK[2],W=.90,Dp=.80,y0=.045,wind=wd,seed=4)
    if who=='b': s.wearhat(folk.hat(FE,SI,'wide',2),tilt=-5.)
    if who in('d','w1'): s.wearhat(folk.hat(FE,SI,'low',8 if who=='d' else 9),tilt=-7.,roll=3.)
    if who=='e': s.wearhat(folk.hat(FE,SI,'wide',12),tilt=-2.)
    if who in'ac':     # kerchief crushed between the fingers
        Hd='R' if who=='a' else 'L'; X=K.xf('wrist.'+Hd); w=K.h('wrist.'+Hd); d=nz(K.h('finger3-3.'+Hd)-w); pn=X[:3,:3]@K.flex['palm.'+Hd]; sx=np.cross(d,pn); a_,b_=np.meshgrid(np.linspace(-1,1,17),np.linspace(0,1,21),indexing='ij'); q=np.stack([a_,b_,0*a_],-1).reshape(-1,3); n_=fbm(q*2.2+seed,3,5); m_=fbm(q*4.5+9,2,7); V=w+d*(.165-.155*q[:,1:2])+sx*(q[:,:1]*(.030+.040*q[:,1:2]))+pn*(.016+.016*n_[:,None]+.006*m_[:,None]); V[:,2]-=.07*q[:,1]**2; o=mesh('Kerchief',V,grid_faces(17,21),LI,uv=q[:,:2]*.12); o.modifiers.new('t','SOLIDIFY').thickness=.0012; o.modifiers.new('s','SUBSURF').render_levels=1; s.add(o); s.fol.append((o,V))
    if who=='g':
        from rt import nature as nt; o=nt.tube_mesh('Cane',[(np.array([cn+[0,.055,-.012],cn+[0,.02,.010],cn+[0,-.02,-.002],cn+[.004,-.035,-.05],cn*[1,1,.5]+[.008,-.045,0],[cn[0]+.01,cn[1]-.065,0.]]),np.array([.012,.013,.0125,.011,.010,.009]),0)],folk.leather('CaneW',.03),sides=10,seg=6); s.add(o)
    if who=='P':        # missal and black stole
        from rt import arch; E=empty('Book'); s.add(E); pg=material('Paper',lambda N:N.prin(N.mul(.50,N.mr(N.noise(N.obj(),40,4),.3,.7,.8,1.1)),.85,.2)); cv=folk.leather('BookCover',.014)
        for sg in(-1,1):
            u=np.linspace(0,1,14); x=sg*(.003+.112*u); h=.030*np.exp(-u*4.2)*smooth(0,.10,u)*1.5+.012*(1-u**6); V=[]
            for y_ in np.linspace(-.082,.082,10): V+= [np.r_[a,y_,b] for a,b in zip(x,h)]
            V=np.array(V); B=V.copy(); B[:,2]=0.; n=len(V); f1=grid_faces(10,14); rim=[i for i in range(14)]+[14*j+13 for j in range(1,10)]+[14*9+i for i in range(12,-1,-1)]+[14*j for j in range(8,0,-1)]; f2=np.array([[rim[i],rim[(i+1)%len(rim)],rim[(i+1)%len(rim)]+n,rim[i]+n] for i in range(len(rim))]); o=mesh('Pages',np.vstack([V,B]),np.vstack([f1,f2]),pg); o.parent=E; bt=arch.Batch(); bt.box((sg*.061,0,-.003),(.061,.089,.0028),0,0,(0,0)); o=bt.build('Cover',cv); o.parent=E
        E.rotation_mode='XYZ'
        for f in range(F+2): b=BO+bob(f/24.); E.location=tuple(b); E.rotation_euler=(-.5,0,0); E.keyframe_insert('location',frame=f)
        X,Fc,nph,nr=s.clk; fr=s.clkfr; R=fr.reshape(len(fr),nr,nph,3); ang=np.linspace(ck['front']+ck['gap']/2,ck['front']+2*math.pi-ck['gap']/2,nph)-2*math.pi
        for sg in(-1,1):
            c=sg*np.interp(np.linspace(0,1,nr),[0,.25,1],[.62,.30,.17]); cols=np.stack([np.interp(c+sg*d_*np.interp(np.linspace(0,1,nr),[0,.3,1],[.42,.16,.085]),ang,np.arange(nph)) for d_ in np.linspace(-.5,.5,6)],1); j=np.arange(nr)[:,None]; i0=np.floor(cols).astype(int); w_=(cols-i0)[...,None]; ok=int(nr*.97); O=[]
            for f in range(len(fr)): N_=g.normals(fr[f],Fc); N_*=np.sign((N_*(fr[f]-fr[f].mean(0))).sum(1).mean()); N_=N_.reshape(nr,nph,3); Y=R[f]; q=Y[j,i0]*(1-w_)+Y[j,(i0+1)%nph]*w_+N_[j,i0]*.0060; O.append(q[:ok].reshape(-1,3))
            O=np.stack(O); o=mesh('Stole',O[0],grid_faces(ok,6),wool('StoleW',.010,.0012)); o.modifiers.new('t','SOLIDIFY').thickness=.002; s.add(o); s.dyn.append((o,O))
    print('worn',round(time.time()-T0)); s.animate(hats=getattr(s,'hats',[])); r=s.root((0,0,0),0.); C=D.collections.new('cast_'+who); bpy.context.scene.collection.children.link(C)
    for o in [r]+list(r.children_recursive):
        for c in list(o.users_collection): c.objects.unlink(o)
        C.objects.link(o)
    if who=='x': pass
    loose=[o.name for o in bpy.context.scene.collection.objects]; print('loose',loose); r['yaw']=YAW[who]; r['pos']=pp[who]; bpy.context.scene.frame_end=F; bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/assets/cast/{who}.blend',compress=True); print('saved',who,round(time.time()-T0))
