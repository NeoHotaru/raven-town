from rt.core import *
from rt import arch, nature as nt
from rt.arch import Batch, pointed, inside, moulding, Masonry
def build(rng,full=True):
    """west tower with front on y=0 (faces -y), centre x=0. nave runs +y. returns dict of key positions"""
    St=arch.stone('ChurchStone',.035,.27,.55,moss=.55,inst=True); Sd=arch.stone('Dressed',.06,.33,.8,moss=.4); Mo=arch.stone('Mortar',.03,.12,1.,moss=.2); W_=arch.wood('ChurchWood',.02,.11,grey=.02); Wx=arch.wood('CrossWood',.16,.46,grey=.12); Gr=arch.glass('RoseGlass',.05,.42,.35); XB=Batch(); Gl=arch.glass('ChurchGlass',.04,.10,.35); Ld=material('CLead',lambda N:N.prin(.03,.5,.5,metal=.6)); Dk=material('CDark',lambda N:N.prin(.008,.95,.05)); Sl=material('Slate',lambda N:(lambda r,n:N.prin(N.mul(N.add(.028,N.mul(r,.06)),N.add(.6,N.mul(n,.8))),N.add(.42,N.mul(n,.3)),.5,normal=N.bump(N.noise(N.obj(),9,5,.6),.4,.02)))(N.rnd(),N.noise(N.pos(),.9,5,.6)))
    M=Masonry(rng); DB=Batch(); GB=Batch(); LB=Batch(); WB=Batch(); KB=Batch(); sh=lambda poly,dx,dz=0: [(x+dx,z+dz) for x,z in poly]
    T=2.25; TH=11.2; TD=4.3; RW=8.15; RR=.86
    circ=lambda r,n=40:[(r*np.cos(a),r*np.sin(a)) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
    door=pointed(.78,1.75); bel=pointed(.40,1.15); lan=pointed(.36,1.75); nw=pointed(.46,1.9)
    # ---- tower faces: origin, u
    faces=[((-T,0,0),(1,0,0)),((T,0,0),(0,1,0)),((T,TD,0),(-1,0,0)),((-T,TD,0),(0,-1,0))]
    for i,(o,u) in enumerate(faces):
        L=2*T if i%2==0 else TD; h=[sh(bel,L/2-.62,9.35),sh(bel,L/2+.62,9.35)]
        if i==0: h=[sh(circ(RR+.10),L/2,RW-1.15),sh(door,L/2,.15),sh(pointed(.26,.85),L/2,4.35)]+[sh(bel,L/2-.62,9.35),sh(bel,L/2+.62,9.35)]
        if i in(1,3): h+= [sh(lan,L/2,3.2)]
        M.wall(o,u,L,TH,h)
    RWz=RW-1.15
    def box(c,h): KB.box(c,h)
    # mortar core (4 slabs, slightly inside, with a through hole simulated by dark recess boxes)
    e=.10
    KB.box((0,TD/2,TH/2),(T-e,TD/2-e,TH/2-.05))
    def opening(poly,o,u,ox,oz,depth=.42,glaze=True,wood=None,cell=.12,fw=.14,hood=True):
        o=np.array(o,float);u=np.array(u,float); nr=np.cross(u,[0,0,1]); pl=lambda x,y,z:tuple(o+u*(ox+x)+np.array([0,0,oz+z])-nr*y); closed=np.hypot(*(np.array(poly[0])-np.array(poly[-1])))<.2
        moulding(DB,poly,[(fw+.40,.05),(fw+.40,-.128),(fw+.05,-.132)],pl,closed,rng.uniform()); moulding(DB,poly,[(fw+.05,.10),(fw+.05,-.17),(fw-.02,-.19),(fw*.55,-.17),(fw*.45,-.10),(.02,-.06),(0,.02),(0,depth)],pl,closed,rng.uniform())
        if hood and not closed:
            q=np.array([p for p in poly if p[1]>poly[6][1]-.25]); moulding(DB,q,[(fw+.04,-.14),(fw+.05,-.27),(fw+.12,-.25),(fw+.14,-.14)],pl,False,rng.uniform())
        KB.add([pl(x,depth*.80 if not glaze else depth,z) for x,z in poly],[tuple(range(len(poly)))],None,0)
        return pl,nr
    # west door
    pl,_=opening(door,faces[0][0],faces[0][1],T,.15,.40,False)
    for x in np.linspace(-.68,.68,8): 
        zt=float(np.max([z for a,z in door if abs(a-x)<.16])); WB.beam(pl(x,.24,0),pl(x,.24,zt-.02),.188,.05,(0,-1,0),rng,wob=.003)
    for z in(.55,1.5): 
        for s in(-1,1): LB.beam(pl(s*.74,.205,z),pl(s*.12,.205,z),.06,.014,(0,-1,0),rng)
    LB.beam(pl(.1,.19,1.02),pl(.1,.19,1.16),.03,.03,(0,-1,0),rng)
    # round window with the wooden cross
    pl,_=opening(circ(RR,48),faces[0][0],faces[0][1],T,RWz,.34,True,fw=.20); y=-.03; rw=np.array(pl(0,y,0))
    XB.beam(pl(0,y,-RR),pl(0,y,RR),.15,.14,(0,-1,0),rng,wob=.004); XB.beam(pl(-RR,y-.012,0),pl(RR,y-.012,0),.15,.14,(0,-1,0),rng,wob=.004); moulding(XB,circ(RR,48),[(0.,y-.06),(-.075,y-.06),(-.075,y+.06)],pl,True,.4)
    GB.add([pl(x,y+.01,z) for x,z in circ(RR-.01,48)],[tuple(range(48))])
    # small niche over the door, belfry louvres, side lancets
    opening(pointed(.26,.85),faces[0][0],faces[0][1],T,4.35,.4,False,fw=.10)
    for i,(o,u) in enumerate(faces):
        L=2*T if i%2==0 else TD
        for s in(-.62,.62):
            pl,nr=opening(bel,o,u,L/2+s,9.35,.45,False,fw=.10)
            for z in np.arange(.12,1.55,.17): w=.36 if z<1.15 else .36*(1-(z-1.15)/.75); WB.beam(pl(-w,.16,z),pl(w,.16,z),.17,.02,tuple(nr*.8+np.array([0,0,.75])),rng,2,.003)
        if i in(1,3): pl,nr=opening(lan,o,u,L/2,3.2,.36,False,fw=.11)
    # string courses, plinth, parapet
    for z,ex,h in((.22,.14,.22),(4.05,.07,.07),(6.75,.07,.07),(9.05,.08,.08),(TH+.05,.16,.12)):
        for (a,b,up) in (((-T-ex,-ex+.02,z),(T+ex,-ex+.02,z),(0,-1,0)),((T+ex-.02,-ex,z),(T+ex-.02,TD+ex,z),(1,0,0)),((T+ex,TD+ex-.02,z),(-T-ex,TD+ex-.02,z),(0,1,0)),((-T-ex+.02,TD+ex,z),(-T-ex+.02,-ex,z),(-1,0,0))): DB.beam(a,b,h*2,.22,up,rng,wob=.010)
    # angle buttresses
    for sx in(-1,1):
        for (d,H) in ((.72,3.9),(.50,6.6),(.30,8.8)):
            for (o,u,L) in (((sx*(T-.18)-.31,-d,0),(1,0,0),.62),): 
                z0={3.9:0,6.6:3.9,8.8:6.6}[H]; M.wall((o[0],o[1],0),u,L,H,z0=z0); M.wall((o[0]+L,-d,0),(0,1,0),d,H,z0=z0); M.wall((o[0],0,0),(0,-1,0),d,H,z0=z0); KB.box((o[0]+L/2,-d/2,(z0+H)/2),(L/2-.08,d/2-.06,(H-z0)/2)); DB.beam((o[0]-.04,-d*.5+.02,H+.10),(o[0]+L+.04,-d*.5+.02,H+.10),d*1.15,.10,(0,-.55,.85),rng,wob=.008)
    # ---- spire (octagonal, shingled) with broaches
    SZ=TH+.15; SH=8.4; SR=T+.16; sl=arch.slate_variants(Sl); PP=[];RR_=[];SS=[]
    for k in range(8):
        a=k*np.pi/4-np.pi/2; n_=np.array([np.cos(a),np.sin(a),0]); u=np.array([-np.sin(a),np.cos(a),0]); half=SR*np.tan(np.pi/8); base=np.array([0,TD/2,SZ])+n_*SR; sll=np.hypot(SH,SR); nn=(n_*SH+np.array([0,0,SR]))/sll
        p,r,s=arch.slates(rng,base-u*half,u,nn,2*half,sll,None,.19,.17,lambda t,h=half:(h*t,2*h-h*t),.008); PP+=p;RR_+=r;SS+=s; ap=np.array([0,TD/2,SZ+SH]); KB.add([base-u*half,base+u*half,ap],[(0,1,2)])
        for q in (1,): LB.beam(base+u*half+nn*.02,ap,.06,.05,tuple(n_*np.cos(.39)+u*np.sin(.39)),rng,wob=.006)
    for sx in(-1,1):
        for sy in(-1,1):
            c=np.array([sx*SR,TD/2+sy*SR,SZ]); b1=np.array([sx*SR*.41,TD/2+sy*SR,SZ]); b2=np.array([sx*SR,TD/2+sy*SR*.41,SZ]); tp=np.array([sx*SR*.60,TD/2+sy*SR*.60,SZ+1.55]); KB.add([c,b1,tp,b2],[(0,1,2),(0,2,3)],None,.3)
    KB.box((0,TD/2,SZ-.06),(SR,SR,.06))
    # finial cross
    top=np.array([0,TD/2,SZ+SH]); C0=top+np.array([0,0,.05]); LB.box(tuple(top+np.array([0,0,-.05])),(.07,.07,.16)); LB.beam(C0,C0+np.array([0,0,1.55]),.075,.06,(0,-1,0),rng,4,.002); LB.beam(C0+np.array([-.48,0,1.02]),C0+np.array([.48,0,1.02]),.075,.06,(0,-1,0),rng,4,.002)
    for e in ((-.48,1.02),(.48,1.02),(0,1.55)): LB.box(tuple(C0+np.array([e[0],0,e[1]])),(.075,.04,.075))
    # ---- nave
    NW=3.7; NL=15.; NY=TD-.1; NH=4.6; RZ=10.2
    sh2=[sh(nw,x,1.35) for x in (2.1,5.6,9.1,12.6)]
    M.wall((NW,NY,0),(0,1,0),NL,NH,sh2); M.wall((-NW,NY+NL,0),(0,-1,0),NL,NH,[sh(nw,NL-x,1.35) for x in(2.1,5.6,9.1,12.6)]); gt=lambda a:NH+(RZ-.1-NH)*(1-abs(a-NW)/NW)
    M.wall((-NW,NY,0),(1,0,0),2*NW,RZ,[[(NW-T+.1,-1),(NW+T-.1,-1),(NW+T-.1,20),(NW-T+.1,20)]],gt); KB.box((0,NY+NL/2,NH/2),(NW-.1,NL/2-.1,NH/2)); KB.add([(-NW+.1,NY+.12,NH),(NW-.1,NY+.12,NH),(0,NY+.12,RZ-.2)],[(0,1,2)])
    for s,o,u in((1,(NW,NY,0),(0,1,0)),(-1,(-NW,NY+NL,0),(0,-1,0))):
        for x in(2.1,5.6,9.1,12.6):
            xx=x if s>0 else NL-x; pl,nr=opening(nw,o,u,xx,1.35,.34,False,fw=.13); DB.beam(pl(0,.16,0),pl(0,.16,2.0),.07,.09,tuple(nr),rng,wob=.003); [DB.beam(pl(0,.16,2.0),pl(q*.30,.16,2.42),.06,.08,tuple(nr),rng,4,.003,bow=-.05*q) for q in(-1,1)]
            for q in np.arange(-.4,.41,.10): h=2.0+.8*(1-abs(q)/.46)*.9; LB.beam(pl(q,.20,0),pl(q,.20,h),.008,.012,tuple(nr),rng,1,0)
            for z in np.arange(.1,2.6,.13): w=.46 if z<1.95 else .46*(1-(z-1.95)/.85); LB.beam(pl(-w,.20,z),pl(w,.20,z),.008,.012,tuple(nr),rng,1,0)
        for x in(.35,3.85,7.35,10.85,14.5):
            yy=NY+x; d=.75
            for (H,z0,dd) in((2.7,0,d),(4.0,2.7,d*.6)):
                M.wall((s*(NW),yy-.28,0) if s>0 else (-NW-dd,yy-.28,0),(1,0,0),dd,H,z0=z0); M.wall((s*(NW+dd),yy-.28 if s>0 else yy+.28,0),(0,s,0),.56,H,z0=z0); KB.box((s*(NW+dd/2),yy,(z0+H)/2),(dd/2-.04,.22,(H-z0)/2)); DB.beam((s*(NW+dd*.5),yy-.33,H+.09),(s*(NW+dd*.5),yy+.33,H+.09),dd*1.15,.09,(s*.55,0,.85),rng,wob=.006)
    for s in(-1,1):
        ov=.35; ea=np.array([s*(NW+ov),NY-.18,NH-.05-ov*(RZ-NH)/NW]); sll=np.hypot(NW+ov,RZ-ea[2]); nn=np.array([s*(RZ-ea[2]),0,NW+ov])/sll; u=np.array([0,1.,0]); p,r,q=arch.slates(rng,ea,u,nn,NL+.3,sll,None,.27,.21,None,.02); PP+=p;RR_+=r;SS+=q; KB.add([ea-nn*.02,ea+u*(NL+.3)-nn*.02,(0,NY+NL+.12,RZ-.02),(0,NY-.18,RZ-.02)],[(0,1,2,3)])
    for y in np.arange(NY-.1,NY+NL,.42): DB.beam((0,y,RZ+.03),(0,y+.41,RZ+.03),.24,.10,(0,0,1),rng,2,.01)
    n=len(PP); scatter('Slates',sl,np.array(PP),np.array(RR_),np.array(SS),rng.integers(0,len(sl),n)); M.emit('Masonry',St)
    DB.build('DressedStone',Sd); KB.build('Core',Mo); GB.build('RosePanes',Gr); XB.build('RoseCross',Wx); LB.build('Iron',Ld); WB.build('ChurchTimber',W_)
    print('blocks',len(M.P),'slates',n); return dict(rose=tuple(rw),top=tuple(top),T=T)
def headstones(mat,n=9,seed=2,vox=.0095):
    from rt.sdf import Sculpt
    out=[]
    for i in range(n):
        r=np.random.default_rng(seed*50+i); w=r.uniform(.25,.33); h=r.uniform(.60,.92); d=.052; S=Sculpt((-.45,-.16,-.35),(.45,.16,1.32),vox); t=i%9
        def slab(f,d=d): # extrude a 2D profile, rounded arris
            S.field(lambda X,Y,Z:(lambda q:np.sqrt(np.maximum(q[0],0)**2+np.maximum(q[1],0)**2)+np.minimum(np.maximum(q[0],q[1]),0)-.012)((f(X,Z)+.012,np.abs(Y)-d+.012)))
        bx=lambda X,Z,w=w,h=h:np.maximum(np.abs(X)-w,Z-h)
        if t in(0,3,7): slab(lambda X,Z:np.minimum(bx(X,Z),np.hypot(X,Z-h)-w))                                  # round headed
        elif t in(1,5): slab(lambda X,Z:np.minimum(bx(X,Z),np.hypot(X,Z-h-.02)-w*.66))                          # shouldered
        elif t in(2,6): slab(lambda X,Z:np.minimum(np.maximum(np.abs(X)-.070,Z-1.16),np.maximum(np.abs(X)-.26,np.abs(Z-.86)-.068))); S.box((0,0,.02),(.22,.12,.20),.02)  # cross
        elif t==4: slab(lambda X,Z:np.maximum(np.abs(X)-w,(Z-h-.24)*.78+np.abs(X)*.62))                         # gabled
        else: slab(lambda X,Z:np.maximum(np.maximum(np.abs(X)-w,Z-h),(Z-h+.20)*.8-(X+.02)*.55))                  # broken top
        for k in range(3): a=r.choice([-1,1]); c=(a*w*r.uniform(.92,1.08) if t not in(2,6) else a*.27,r.choice([-1,1])*d,r.uniform(.15,h)); S.ell(c,(r.uniform(.02,.045),.022,r.uniform(.02,.05)),.012,'cut')
        S.warp(lambda p:.0055*fbm(p*5+i*9,3,3)+.0028*fbm(p*20+i*9,3,5),.05); o=S.mesh(f'hs{i}',mat); out.append(o)
    return out
