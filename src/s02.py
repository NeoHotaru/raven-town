from rt.core import *
from rt import nature as nt, arch, sim, xpbd
from rt.arch import Batch
sc=reset(); F=SHOTS[2][0]; setup_render(sc,F,samples=144,mblur=False)
rng=np.random.default_rng(22)
SUN=Vector((-.75,.8,.30)).normalized()
make_fog(start=10,a=.0035,b=.026,H=2.6,z0=.0,col=.20,glow=.46,sun=SUN,gpow=3,namp=.40,nscale=.10,wind=(.35,.05,0),reach=45,vgrad=.6)
def sky(N,d):
    z=N.sep(d)[2]; p=N.vm('DIVIDE',d,N.comb(*(N.math('MAXIMUM',N.add(z,.12),.05),)*3)); n=N.noise(N.vm('ADD',p,N.vm('SCALE',(.02,.004,0),scale=N.time())),1.1,7,.58,.4); g=N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(SUN)),0),3); return N.mul(N.add(.17,N.mul(g,.42)),N.mr(n,.30,.72,.55,1.9))
world(sky,lambda N,d:N.mul(N.add(N.mr(N.sep(d)[2],-.15,1,.10,.42),N.mul(N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(SUN)),0),2),.35)),1.),1.15)
sun(SUN,1.0,.35)
def hf(x,y):
    p=P3(x,y); path=np.exp(-((x-(.9+.35*np.sin(y*.45)+.12*(y+9)*-.12))/.75)**4)*smooth(1.,-.5,y); return .16*fbm(p*.22,3,1)*smooth(.5,-3.,y)*1.+.035*fbm(p*1.6,3,2)-.05*path+.018*fbm(p*7,3,5)*path
def pathm(x,y): return np.exp(-((x-(.9+.35*np.sin(y*.45)+.12*(y+9)*-.12)+.2*fbm(P3(x*1.5,y*1.5),2,3))/.72)**4)*smooth(.8,-.3,y)
W_=arch.wood('Timber',.012,.075,grey=.02); Wg=arch.wood('GreyWood',.035,.17,grey=.04); Pl=arch.plaster('Plaster',.16,.46); St=arch.stone('Plinth',.04,.22); Gl=arch.glass('Glass',.02,.04,.95); Ld=material('Lead',lambda N:N.prin(.03,.5,.5,metal=.6)); Dk=material('Dark',lambda N:N.prin(.02,.9,.1)); Inn=material('Inner',lambda N:N.prin(.42,.9,.1),fog=False)
# ================= HOUSE: front on y=0, x -4.6..4.6, jettied upper floor at y=-.45
B=Batch();LB=Batch();GB=Batch();PB=Batch()
X0,X1=-4.4,4.4; ZP=.55; Z1=2.75; Z2=5.05; J=-.42; DP=5.4
def panel(x0,x1,z0,z1,y,nrm=-1):
    n=max(2,int((x1-x0)/.09)); m=max(2,int((z1-z0)/.09)); X,Z=np.meshgrid(np.linspace(x0,x1,n),np.linspace(z0,z1,m),indexing='ij'); ed=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Z-z0,z1-Z)); Y=y+nrm*(.018*smooth(0,.10,ed)+.014*fbm(P3(X*2.1+x0*7,Z*2.1),4,7)); PB.add(np.stack([X,Y,Z],-1).reshape(-1,3),grid_faces(n,m),None,rng.uniform())
def side(y0,y1,z0,z1,x,nrm):
    n=max(2,int((y1-y0)/.12)); m=max(2,int((z1-z0)/.12)); Y,Z=np.meshgrid(np.linspace(y0,y1,n),np.linspace(z0,z1,m),indexing='ij'); ed=np.minimum(np.minimum(Y-y0,y1-Y),np.minimum(Z-z0,z1-Z)); X=x+nrm*(.018*smooth(0,.1,ed)+.014*fbm(P3(Y*2.1,Z*2.1),4,9)); PB.add(np.stack([X,Y,Z],-1).reshape(-1,3),grid_faces(n,m),None,rng.uniform())
def storey(xs,z0,z1,y,win,door=None,brace=(),mid=None):
    mid=mid or (z0+z1)/2+.05; w=.19
    for x in xs: B.beam((x+rng.normal(0,.012),y-.02,z0),(x+rng.normal(0,.012),y-.02,z1),w+rng.normal(0,.012),.17,(0,-1,0),rng)
    for i,(a,b) in enumerate(zip(xs[:-1],xs[1:])):
        if i==door: continue
        if i in win:
            zb,zt=win[i]; B.beam((a,y-.025,zb),(b,y-.025,zb),.13,.19,(0,-1,0),rng); B.beam((a,y-.02,zt),(b,y-.02,zt),.13,.17,(0,-1,0),rng); panel(a,b,z0,zb,y); panel(a,b,zt,z1,y); lites=3 if b-a>1.3 else 2; xs2=np.linspace(a+.09,b-.09,lites+1)
            for x in xs2[1:-1]: B.beam((x,y-.02,zb),(x,y-.02,zt),.07,.12,(0,-1,0),rng)
            for q,(c,d) in enumerate(zip(xs2[:-1],xs2[1:])):
                c2,d2=c+.03,d-.03; z2,z3=zb+.065,zt-.065
                for e in ((c2,z2,c2,z3),(d2,z2,d2,z3),(c2,z2,d2,z2),(c2,z3,d2,z3)): B.beam((e[0],y+.005,e[1]),(e[2],y+.005,e[3]),.035,.05,(0,-1,0),rng,wob=.002)
                arch.leaded(LB,GB,c2,d2,z2,z3,y+.0,.085,rng,broken=.0)
        else:
            B.beam((a,y-.02,mid+rng.normal(0,.03)),(b,y-.02,mid+rng.normal(0,.03)),.15,.15,(0,-1,0),rng); panel(a,b,z0,z1,y)
            if i in brace:
                s=brace[i]; p=((a,z0+.1),(b,z1-.1)) if s>0 else ((b,z0+.1),(a,z1-.1)); B.beam((p[0][0],y-.012,p[0][1]),(p[1][0],y-.012,p[1][1]),.16,.14,(0,-1,0),rng,bow=.13*s)
xs=[X0,-3.25,-1.75,-.55,.35,1.45,2.0,3.5,X1]
storey(xs,ZP,Z1,0,{1:(1.25,2.25),6:(1.25,2.25)},door=4,brace={0:1,7:-1,2:-1})
xu=[X0-.02,-3.3,-2.35,-1.05,0.,1.1,2.35,3.3,X1+.02]
storey(xu,Z1+.22,Z2,J,{2:(3.6,4.6),5:(3.6,4.6)},brace={0:1,1:-1,3:1,4:-1,6:1,7:-1})
for (z,y,h) in ((ZP,-.03,.22),(Z1-.08,-.03,.22),(Z1+.22,J-.03,.24),(Z2,J-.03,.22)): B.beam((X0-.14,y,z),(X1+.14,y,z),h,.22,(0,-1,0),rng,wob=.02)
for x in np.linspace(X0+.1,X1-.1,15): B.beam((x,.4,Z1+.06),(x,J-.10,Z1+.06),.15,.17,(0,0,1),rng)     # joist ends under the jetty
for x in (X0+.02,-.55,2.0,X1-.02): B.beam((x,-.06,Z1-.62),(x,J-.02,Z1-.05),.13,.16,(0,-1,.4),rng,bow=.05)       # curved brackets
for s,x in ((-1,X0),(1,X1)):   # gable sides
    side(0,DP,ZP,Z1,x,s); side(J,DP,Z1+.2,Z2,x,s)
    for y in (0.08,1.3,2.6,3.9,DP-.05): B.beam((x+s*.02,y,ZP),(x+s*.02,y,Z1),.19,.17,(s,0,0),rng); B.beam((x+s*.02,y+J*(y<.2),Z1+.2),(x+s*.02,y+J*(y<.2),Z2),.19,.17,(s,0,0),rng)
    for z in (ZP,1.65,Z1-.08,Z1+.22,3.9,Z2): B.beam((x+s*.03,J if z>Z1 else 0,z),(x+s*.03,DP,z),.18,.18,(s,0,0),rng)
    for (a,b) in (((1.3,ZP+.1),(2.6,Z1-.2)),((2.6,Z1+.35),(3.9,Z2-.1)),((1.3,Z1+.35),(.1,Z2-.1))): B.beam((x+s*.01,a[0],a[1]),(x+s*.01,b[0],b[1]),.16,.14,(s,0,0),rng,bow=.1)
    ym=(J+DP)/2; RZ=8.35; g=[(x,J,Z2),(x,DP,Z2),(x,ym,RZ-.15)]; PB.add(g,[(0,1,2) if s>0 else (0,2,1)],None,.5)
    for q in (.22,.5,.78):
        yy=J+(DP-J)*q; zt=Z2+(RZ-.2-Z2)*(1-abs(q-.5)*2); B.beam((x+s*.03,yy,Z2),(x+s*.03,yy,zt),.17,.15,(s,0,0),rng)
    B.beam((x+s*.04,J+.95,Z2+1.05),(x+s*.04,DP-.95,Z2+1.05),.17,.15,(s,0,0),rng)
mesh('JettyBoard',[(X0,.06,Z1-.02),(X1,.06,Z1-.02),(X1,.06,Z1+.3),(X0,.06,Z1+.3),(X0,J,Z1+.16),(X1,J,Z1+.16)],[(0,1,2,3),(4,5,2,3)],Dk,smooth=False)
for s_,x_ in ((-1,X0),(1,X1)): mesh('SideBoard',[(x_,J,Z1-.1),(x_,DP,Z1-.1),(x_,DP,Z1+.3),(x_,J,Z1+.3)],[(0,1,2,3)],Dk,smooth=False); B.beam((x_+s_*.03,0,Z1+.07),(x_+s_*.03,DP,Z1+.07),.20,.14,(s_,0,0),rng)
# door
dx0,dx1=.35+.12,1.45-.12; dz=2.32
B.beam((dx0-.12,-.04,dz+.06),(dx1+.12,-.04,dz+.06),.17,.22,(0,-1,0),rng,bow=.03); panel(dx0-.1,dx1+.1,dz+.12,Z1-.1,0)
for i,x in enumerate(np.linspace(dx0+.08,dx1-.08,6)): B.beam((x,.06,ZP-.22),(x,.06,dz-.02),.148,.05,(0,-1,0),rng,wob=.003)
for z in (.75,1.95): LB.beam((dx0+.02,.02,z),(dx1-.10,.02,z),.05,.012,(0,-1,0),rng)
# plinth + steps
for x in np.arange(X0-.1,X1+.2,.52):
    for k,z in enumerate((.14,.40)):
        if dx0-.2<x<dx1+.2 and k==1: continue
        o=arch.stone_block(rng,.54*rng.uniform(.9,1.05),.28,.45,.018); o.location=(x+(.26 if k else 0)+rng.normal(0,.02),.12,z); o.rotation_euler=(0,rng.normal(0,.02),rng.normal(0,.03)); o.data.materials.append(St); attr(o,'rnd',np.full(len(o.data.vertices),rng.uniform()))
for s in (-1,1):
    for y in np.arange(.3,DP,.55):
        for z in (.14,.40): o=arch.stone_block(rng,.56,.28,.4,.018); o.location=(s*(4.4-.12),y+(.2 if z>.2 else 0),z); o.rotation_euler=(0,0,math.pi/2); o.data.materials.append(St); attr(o,'rnd',np.full(len(o.data.vertices),rng.uniform()))
for k,(y,z,w) in enumerate(((-.32,.20,1.25),(-.72,.04,1.6))): o=arch.stone_block(rng,w,.22,.52,.02); o.location=(.9,y,z); o.data.materials.append(St); attr(o,'rnd',np.full(len(o.data.vertices),rng.uniform()))
# interior shells so that the windows look into lit rooms
def room(x0,x1,z0,z1,y0,y1):
    V=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; mesh('room',V,[(0,1,2,3),(7,6,5,4),(3,2,6,7),(0,3,7,4),(2,1,5,6)],Inn,smooth=False)
rooms=[(-3.9,-1.0,ZP+.02,Z1-.1,.1,2.4),(1.6,4.2,ZP+.02,Z1-.1,.1,2.4),(-2.9,-.6,Z1+.25,Z2-.1,J+.1,2.2),(.7,2.9,Z1+.25,Z2-.1,J+.1,2.2)]
for r in rooms: room(*r)
# table, jug, figures of daily life seen as soft silhouettes
IB=Batch()
for (x,z,y) in ((-2.5,ZP,1.1),(2.75,ZP,1.2)):
    IB.box((x,y,z+.78),(.62,.36,.025))
    for a in(-.52,.52):
        for b in(-.28,.28): IB.box((x+a,y+b,z+.39),(.03,.03,.38))
    IB.box((x-.75,y+.55,z+.8),(.22,.04,.5)); IB.box((x+.25,2.3,z+1.35),(.55,.06,.03)); 
    for q in range(5): IB.box((x-.05+q*.16,2.28,z+1.45),(.045,.045,.07+.02*(q%3)))
IB.build('Furniture',Dk)
Cd=material('Candle',lambda N:N.prin(.75,.5,.3,sss=.4,sssr=(.02,.02,.02),emit=.6,emitc=.8),fog=False); Fl=material('Flame',lambda N:N.emit(1.,34.),fog=False)
fk=np.random.default_rng(3)
def flick(f,s): return 1+.16*vnoise(np.array([f*.16,s,0.]))+.11*vnoise(np.array([f*.45,s,5.]))-.22*max(0,vnoise(np.array([f*.09,s,9.]))-.45)
def candle(x,y,z,p,s):
    A=np.linspace(0,2*np.pi,14,endpoint=False); V=np.vstack([np.stack([x+r*np.cos(A),y+r*np.sin(A),np.full(14,z+h)],1) for r,h in((.022,0),(.021,.12),(.016,.135),(.0,.132))]); mesh('cnd',V,grid_faces(4,14,wrapv=True),Cd)
    V=np.vstack([np.stack([r*np.cos(A),r*np.sin(A),np.full(14,h)],1) for r,h in((.001,0),(.008,.012),(.010,.024),(.006,.044),(.0004,.066))]); o=mesh('flame',V,grid_faces(5,14,wrapv=True),Fl); o.location=(x,y,z+.142)
    l=point((x,y-.0,z+.20),p,.03)
    for f in range(1,F+1,2): k=flick(f,s); l.data.energy=p*k; l.data.keyframe_insert('energy',frame=f); o.scale=(1.2,1.2,1.35*k); o.rotation_euler=(.10*vnoise(np.array([f*.13,s,2.])),.12*vnoise(np.array([f*.13,s,4.])),0); o.keyframe_insert('scale',frame=f); o.keyframe_insert('rotation_euler',frame=f)
candle(-2.62,.95,ZP+.805,62,1.); candle(-2.15,.16,1.32,13,2.); candle(2.9,1.0,ZP+.805,58,3.); candle(2.45,.16,1.32,13,4.); candle(-1.55,J+.22,3.67,34,5.); candle(1.95,J+.9,3.6,34,6.)
# ---------------- roof: thatch with a soft sag
RZ=8.35; ym=(J+DP)/2; ov=.55; ex=.42
def roofz(x,t): return (Z2-.22)+(RZ-(Z2-.22))*t -.16*np.sin(np.pi*(x-X0)/(X1-X0))*t-.05*np.sin(x*1.7+1)*t+.05*np.sin(np.pi*t)*1.2
def roofpt(x,t,s): y=(J-ov)+(ym-(J-ov))*t if s<0 else (DP+ov)+(ym-(DP+ov))*t; return np.stack([x,y,roofz(x,t)],-1)
Th=material('Thatch',lambda N:(lambda n,r,t:N.mixsh(.15,N.prin(N.mul(N.add(.020,N.mul(n,.16)),N.mul(N.add(.5,N.mul(r,.8)),N.ramp(t,[(0,.35),(.5,.9),(1,1.25)]))),.85,.2),N.new('ShaderNodeBsdfTranslucent').outputs[0]))(N.noise(N.pos(),1.6,6,.65),N.rnd(),N.attr('t')))
Tb=material('ThatchBase',lambda N:N.prin(.03,.95,.1,normal=N.bump(N.noise(N.mapping(N.pos(),scale=(40,4,4)),3,4),.8,.03)))
for s in(-1,1):
    n,m=90,40; X,T=np.meshgrid(np.linspace(X0-ex,X1+ex,n),np.linspace(0,1,m),indexing='ij'); P=roofpt(X,T,s); V=P.reshape(-1,3); Q=V.copy(); Q[:,2]-=.30; o=mesh('RoofB',np.vstack([V,Q]),[tuple(f) for f in grid_faces(n,m)]+[tuple(f[::-1]+n*m) for f in grid_faces(n,m)]+[(i*m,(i+1)*m,(i+1)*m+n*m,i*m+n*m) for i in range(n-1)]+[(j,j+1,j+1+n*m,j+n*m) for j in range(m-1)]+[((n-1)*m+j,(n-1)*m+j+1,(n-1)*m+j+1+n*m,(n-1)*m+j+n*m) for j in range(m-1)],Tb)
def strawtuft(i):
    r=np.random.default_rng(i+500); V=[];Fc=[];T=[]
    for k in range(44):
        x=r.normal(0,.075); w=r.uniform(.003,.0065); L=r.uniform(.30,.52); z=r.uniform(.0,.05); sk=r.normal(0,.06); lift=r.normal(.0,.03); s=len(V)
        for j,q in enumerate((0,.5,1.)): zz=z+.03*np.sin(q*2.2)+lift*q*q; V+=[(x+sk*q-w,-L*q,zz),(x+sk*q+w,-L*q,zz)]; T+=[q,q]
        Fc+=[(s,s+1,s+3,s+2),(s+2,s+3,s+5,s+4)]
    o=mesh(f'straw{i}',V,Fc,Th); attr(o,'t',T); return o
n=30000; t=rng.uniform(-.015,1.,n); x=rng.uniform(X0-ex,X1+ex,n); sd=np.where(rng.uniform(size=n)<.72,-1,1); P=np.where(sd[:,None]<0,roofpt(x,t,-1),roofpt(x,t,1)); slope=math.atan2(RZ-Z2+.22,ym-J+ov); course=np.floor(t*11)/11; P[:,2]+=.035*(1-(t*11-np.floor(t*11)))
R=np.c_[np.full(n,slope),np.zeros(n),np.where(sd<0,0,np.pi)]; R=R+rng.normal(0,.05,(n,3)); scatter('Straw',[strawtuft(i) for i in range(8)],P,R,rng.uniform(.8,1.25,n),rng.integers(0,8,n))
n=2600; x=rng.uniform(X0-ex,X1+ex,n); P=np.stack([x,np.full(n,ym)+rng.normal(0,.06,n),roofz(x,1.)+.05],1); R=np.c_[np.where(rng.uniform(size=n)<.5,.55,-.55)+np.pi*0,np.zeros(n),np.where(rng.uniform(size=n)<.5,0,np.pi)]+rng.normal(0,.12,(n,3)); R[:,0]=.6; scatter('StrawRidge',[strawtuft(i+20) for i in range(4)],P,R,rng.uniform(.8,1.1,n),rng.integers(0,4,n))
# chimney
for k in range(13):
    for j in range(4):
        a=j*math.pi/2+(k%2)*.0; o=arch.stone_block(rng,.52,.17,.24,.02,3); c=np.array([2.55,ym+.35,7.15+k*.175]); d=np.array([math.sin(a)*.30,-math.cos(a)*.30,0]); o.location=c+d+np.array([math.cos(a),math.sin(a),0])*(.10 if k%2 else -.10); o.rotation_euler=(0,0,a+rng.normal(0,.03)); o.data.materials.append(St); attr(o,'rnd',np.full(len(o.data.vertices),rng.uniform()))
B.build('Timbers',W_); PB.build('Plaster',Pl,True); LB.build('Cames',Ld); GB.build('Panes',Gl)
# smoke
def smoke(N):
    uv=N.uv(); u=N.sep(uv); t=N.time(); p=N.comb(N.mul(u[0],1.5),N.sub(N.mul(u[1],2.8),N.mul(t,.28)),N.mul(t,.10)); n=N.noise(p,2.0,6,.6,.9); bend=N.add(.5,N.add(N.mul(N.math('POWER',u[1],1.5),.22),N.mul(N.sub(N.noise(N.comb(0,N.sub(N.mul(u[1],1.6),N.mul(t,.25)),0),1.5,2),.5),.45))); w=N.add(.035,N.mul(u[1],.30)); m=N.math('EXPONENT',N.mul(N.math('POWER',N.math('ABSOLUTE',N.div(N.sub(u[0],bend),w)),2.),-1)); a=N.mul(N.mul(m,N.mr(n,.33,.72,0,1)),N.mul(N.ramp(u[1],[(0,0),(.03,.9),(.45,.5),(1,0)]),.85)); return N.mixsh(a,N.new('ShaderNodeBsdfTransparent').outputs[0],N.emit(.50,1))
mesh('Smoke',[(.6,ym+.3,9.2),(5.6,ym+.3,9.2),(5.6,ym+.3,14.6),(.6,ym+.3,14.6)],[(0,1,2,3)],material('Smoke',smoke,fog=False),uv=[(0,0),(1,0),(1,1),(0,1)]).visible_shadow=False
# ================= yard
def mud(N):
    p=N.pos(); a=N.attr('path'); n=N.noise(p,2.5,6,.6); n2=N.noise(p,22,5,.65); wet=N.mul(N.mr(n,.46,.6,0,1),a); c=N.mixf(a,.022,N.add(.05,N.mul(n2,.07))); c=N.mixf(wet,c,.02); return N.prin(c,N.mixf(wet,.8,.18),.5,normal=N.bump(N.add(N.mul(n,.5),N.mul(n2,.4)),.7,.03))
g=nt.terrain('Yard',hf,-12,12,-15,7,.05,material('Yard',mud)); v=co(g); attr(g,'path',pathm(v[:,0],v[:,1]))
nt.terrain('Far',lambda x,y:hf(x,y)-.1+.0*x,-90,90,6.5,120,1.2,bpy.data.materials['Yard'])
CAM=(-8.3,-15.6,1.62); G=nt.grass_mat('Grass',.025,.20,.5,.35)
P=nt.field(rng,CAM,(-1.1,0),50,40,95,7,1.35,rmin=2.0,mask=lambda x,y:(1-.96*pathm(x,y))*(1-((np.abs(x)<4.75)&(y>-.18)&(y<5.6)))*(1-((np.abs(x-.9)<1.)&(y>-1.1)&(y<0)))); n=len(P); pat=fbm(P3(P[:,0]*.5,P[:,1]*.5),3,20); ed=np.exp(-((P[:,1]+.35)/.5)**2)
kind=np.where(rng.uniform(size=n)<.82-pat*.6-.5*ed,1,0); idx=np.where(kind==0,rng.integers(0,6,n),rng.integers(6,12,n)); far=np.clip(P[:,2]/9,1,3.)
scatter('Grass',nt.tufts('tall',G,6,1,n=26,h=.34,spread=.08,bend=1.0,w=.0058)+nt.tufts('short',G,6,2,n=30,h=.15,spread=.08,bend=1.1,w=.0055),np.c_[P[:,:2],hf(P[:,0],P[:,1])],np.c_[rng.normal(0,.1,(n,2)),rng.uniform(0,6.28,n)],np.c_[far,far,np.minimum(far,1.2)]*rng.uniform(.7,1.2,n)[:,None],idx,sway=(.12,.45,.4)); print('grass',n)
Pw=material('Petal',lambda N:N.prin(.75,.6,.2)); Sm=material('Stem',lambda N:N.prin(.10,.6,.3))
q=nt.field(rng,CAM,(-1.1,0),50,22,6,8,1.1,rmin=3,mask=lambda x,y:(1-pathm(x,y))*(y<-.3)*(fbm(P3(x*.6,y*.6),2,31)>.08)); n=len(q); scatter('Daisies',nt.daisies(Pw,Sm,6,h=.24),np.c_[q[:,:2],hf(q[:,0],q[:,1])],np.c_[rng.normal(0,.1,(n,2)),rng.uniform(0,6.28,n)],rng.uniform(.9,1.3,n),rng.integers(0,6,n),sway=(.15,.45,.4))
# ---- clothes line
YB=Batch(); lp=[(-8.0,-3.7),(-4.15,-3.0)]; top=2.12
for (x,y) in lp: z=float(hf(np.array(x),np.array(y))); YB.beam((x,y,z-.2),(x+.03,y,z+top+.16),.085,.085,(0,-1,0),rng,wob=.02); YB.beam((x-.30,y-.06,z+top+.02),(x+.34,y+.05,z+top+.05),.05,.05,(0,-1,0),rng)
z0=float(hf(np.array(lp[0][0]),np.array(lp[0][1])))+top; z1=float(hf(np.array(lp[1][0]),np.array(lp[1][1])))+top
def line(t): 
    t=np.asarray(t,float); return np.stack([lp[0][0]+(lp[1][0]-lp[0][0])*t,lp[0][1]+(lp[1][1]-lp[0][1])*t,z0+(z1-z0)*t-.17*4*t*(1-t)],-1)
T=np.linspace(0,1,60); hair('Rope',[line(T)],.0065,.0065,arch.wood('RopeM',.08,.22))
Ln=material('Linen',lambda N:(lambda w,n:(lambda c,b:N.mixsh(.38,N.prin(c,.9,.1,normal=b,sheen=.2),(lambda t:(N.put(t.inputs[0],c),t.outputs[0])[1])(N.new('ShaderNodeBsdfTranslucent'))))(N.mixf(N.mr(n,.4,.7,0,.35),.62,.36),N.bump(N.add(w,N.mul(N.noise(N.uv(),30,3),.6)),.25,.002)))(N.math('MULTIPLY',N.math('SINE',N.mul(N.sep(N.uv())[0],700)),N.math('SINE',N.mul(N.sep(N.uv())[1],700))),N.noise(N.uv(),2.5,5,.6)))
L0=float(np.linalg.norm(np.array(lp[1])-np.array(lp[0]))); dirx=np.array([lp[1][0]-lp[0][0],lp[1][1]-lp[0][1],0])/L0
def linen(t0,w,h,shape,seed):
    r=np.random.default_rng(seed); nu=int(w/.028); nv=int(h/.028); U=np.linspace(0,1,nu); V_=np.linspace(0,1,nv); c=line(t0+np.array(U)*w/L0); P=np.zeros((nu,nv,3)); 
    for j,q in enumerate(V_):
        k=shape(q); P[:,j]=c*1.; P[:,j,0]+=dirx[0]*(U-.5)*w*(k-1); P[:,j,1]+=dirx[1]*(U-.5)*w*(k-1); P[:,j,2]-=q*h
    P[:,:,:2]+=.010*np.stack([fbm(P*3+seed,2,1),fbm(P*3+seed,2,5)],-1); o=mesh('Linen',P.reshape(-1,3),grid_faces(nu,nv),Ln,uv=np.stack(np.meshgrid(U*w,V_*h,indexing='ij'),-1).reshape(-1,2))
    pegs=sorted(set([0,1,nu-1,nu-2]+[int(x*(nu-1)) for x in ((.5,) if w<.9 else (.33,.66))])); pin=[i*nv for i in pegs]
    C=xpbd.Cloth(P.reshape(-1,3),grid_faces(nu,nv),pin,mass=.20,bend=6e-4,seed=seed); arr=C.run(60+F,wind=xpbd.gust((.75,1.9,.05),.75,.9,seed*3.1),sub=12,out_from=60,damp=.5); sim.play(o,arr)
    for i in pegs[::1]: 
        p=line(t0+i/(nu-1)*w/L0); YB.box((p[0],p[1],p[2]+.012),(.007,.010,.038),0)
one=lambda q:1.; linen(.06,1.30,1.25,one,1); linen(.43,.56,.85,lambda q:1+.10*q,2); linen(.61,.95,1.0,one,3); linen(.88,.36,.46,one,4)
# ---- barrel, bench, wheel, woodpile, fence, bucket
def barrel(x,y,h=.95,r=.33):
    z=float(hf(np.array(x),np.array(y))); n=18
    for i in range(n):
        a=i/n*2*np.pi; V=[];Fc=[]; w=np.pi/n*.96
        for k,q in enumerate(np.linspace(0,1,9)):
            rr=r*(1+.17*np.sin(np.pi*q)); 
            for (da,dr) in((-w,0),(w,0),(w,-.03),(-w,-.03)): V.append((x+(rr+dr)*np.cos(a+da),y+(rr+dr)*np.sin(a+da),z+h*q))
        for k in range(8):
            for j in range(4): Fc.append((k*4+j,k*4+(j+1)%4,(k+1)*4+(j+1)%4,(k+1)*4+j))
        Fc.append((32,33,34,35)); YB.add(V,Fc,[(q//4*.12+i,q%4/4) for q in range(36)],rng.uniform())
    for q in(.08,.28,.72,.92):
        A=np.linspace(0,2*np.pi,40,endpoint=False); rr=r*(1+.17*np.sin(np.pi*q))+.006; HB.add(np.vstack([np.stack([x+rr*np.cos(A),y+rr*np.sin(A),np.full(40,z+h*q+d)],1) for d in(-.02,.02)]),[(j,(j+1)%40,40+(j+1)%40,40+j) for j in range(40)])
    A=np.linspace(0,2*np.pi,40,endpoint=False); YB.add(np.stack([x+r*.95*np.cos(A),y+r*.95*np.sin(A),np.full(40,z+h*.95)],1),[tuple(range(40))],None,.4)
HB=Batch(); barrel(-3.95,-.62); barrel(-3.25,-.55,.7,.26)
def wheel(c,R,tilt,rot):
    M=np.array(Euler((tilt,0,rot)).to_matrix()); 
    for i in range(12): a=i/12*2*np.pi+.1; d=np.array([np.cos(a),0,np.sin(a)]); YB.beam(M@(d*.09)+c,M@(d*R*.93)+c,.045,.05,M@np.array([0,-1,0]),rng,3,.004)
    A=np.linspace(0,2*np.pi,49)[:-1]; pr=((R,-.04),(R,.04),(R*.89,.035),(R*.89,-.035)); V=np.vstack([np.stack([r*np.cos(A),np.full(48,y),r*np.sin(A)],1) for r,y in pr])@M.T+c; YB.add(V,[(k*48+j,k*48+(j+1)%48,((k+1)%4)*48+(j+1)%48,((k+1)%4)*48+j) for k in range(4) for j in range(48)],[(j/48*5,k/4) for k in range(4) for j in range(48)],.7)
    V=np.vstack([np.stack([r*np.cos(A),np.full(48,y),r*np.sin(A)],1) for r,y in((.0,-.13),(.07,-.13),(.11,-.05),(.11,.05),(.07,.10),(0,.10))])@M.T+c; YB.add(V,grid_faces(6,48,wrapv=True),None,.6)
wheel(np.array([3.05,-.36,.60]),.60,-.22,.04)
gz=float(hf(np.array(-2.2),np.array(-.75))); YB.beam((-2.45,-.72,gz+.46),(-.65,-.72,gz+.46),.30,.06,(0,0,1),rng); [YB.beam((x,-.72+d,gz),(x,-.72+d*.6,gz+.45),.06,.06,(0,-1,0),rng) for x in(-2.25,-.85) for d in(-.12,.12)]
for r in range(5):
    for k in range(9-r): 
        x=4.95+.0; yy=.55+k*.19+r*.095; zz=.10+r*.165; a=np.array([4.62,yy,zz]); YB.beam(a,a+np.array([.95+rng.normal(0,.06),rng.normal(0,.02),0]),.17+rng.normal(0,.015),.17,(0,0,1),rng,3,.01,ch=.3)
fx=np.array([[5.6,-1.2],[6.9,-2.3],[8.2,-3.4],[9.5,-4.4]]); 
for i,(x,y) in enumerate(fx):
    z=float(hf(np.array(x),np.array(y))); YB.beam((x,y,z-.2),(x+.03,y,z+1.12),.09,.09,(0,-1,0),rng)
    if i: 
        for hh in(.42,.88): YB.beam((px,py,pz+hh),(x,y,z+hh+rng.normal(0,.03)),.10,.035,(0,-1,0),rng)
    px,py,pz=x,y,z
YB.build('YardWood',Wg); HB.build('Hoops',Ld,True)
# trees
Bk=nt.bark_mat('Bark',.01,.07); Lf=material('Leaf',lambda N:N.prin(N.add(.02,N.mul(N.rnd(),.05)),.5,.3))
def leafcl(i):
    r=np.random.default_rng(90+i); V=[];Fc=[]
    for k in range(40): c0=r.normal(0,.17,3); d=r.normal(size=3); d/=np.linalg.norm(d); u=np.cross(d,r.normal(size=3)); u/=np.linalg.norm(u); L=r.uniform(.05,.09); s=len(V); V+=[c0,c0+d*L*.5+u*L*.28,c0+d*L,c0+d*L*.5-u*L*.28]; Fc.append((s,s+1,s+2,s+3))
    return mesh(f'lc{i}',V,Fc,Lf)
LP=[]
for seed,loc,h,r in((21,(-8.6,5.5),9.5,.34),(33,(8.4,7.5),11.,.40),(8,(-14,13),11,.36),(61,(14.5,14),12,.4),(52,(1.5,19),13,.45)):
    T=nt.Tree(seed,h,r,levels=4,up=.26,wig=.28,spread=.85); o=nt.tube_mesh('Tree',T.limbs,Bk); o.location=(*loc,-.15); rr=np.random.default_rng(seed); pts=np.vstack([p[int(len(p)*.3):] for p,_,lv in T.limbs if lv>=3]); k=int(len(pts)*2.1); LP.append(pts[rr.integers(0,len(pts),k)]+rr.normal(0,.18,(k,3))+np.array([*loc,-.15]))
LP=np.vstack(LP); n=len(LP); scatter('Leaves',[leafcl(i) for i in range(6)],LP,rng.uniform(0,6.28,(n,3)),rng.uniform(1.,1.7,n),rng.integers(0,6,n),sway=(.10,.7,.5))
c=camera(CAM,(-1.15,0,3.3),26,fstop=5.6,focus=14.); 
def cam(f):
    t=(f-1)/(F-1); e=t; return (CAM[0]+.35*e,CAM[1]+.75*e,CAM[2]+.02*e),(-1.15+.15*e,0,3.35),0
key_cam(c,cam,F); save(2)
