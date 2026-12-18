from rt.core import *
from rt import nature as nt, horse
sc=reset(); F=SHOTS[1][0]; setup_render(sc,F,samples=112,mblur=True)
rng=np.random.default_rng(11)
SUN=Vector((-.55,1,.42)).normalized()
make_fog(start=4.2,a=.006,b=.042,H=3.0,z0=.2,col=.17,glow=.95,sun=SUN,gpow=4,namp=.40,nscale=.11,wind=(.55,.1,0),reach=34,vgrad=.5)
world(lambda N,d:N.add(.42,N.mul(N.noise(d,2.2,5,.6),.25)),lambda N,d:N.add(N.mr(N.sep(d)[2],-.2,1,.18,.62),N.mul(N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(SUN)),0),3),1.1)),1.)
sun(SUN,3.6,.22)
# ---- camera path: seated in the carriage, rolling right
HX=.35; D0=11.
def path(f):
    t=(f-1)/(F-1); x=-4.55+5.0*t; return x,t
r2=np.random.default_rng(5); ft=np.arange(0,F+3)
def jolts(n,amp,fr,dec,seed):
    r=np.random.default_rng(seed); y=np.zeros(len(ft)); 
    for q in np.sort(r.uniform(-6,F,n)):
        a=amp*r.uniform(.35,1.)*r.choice([1,1,-1]); dt=(ft-q)/24; y+=np.where(dt>0,a*np.exp(-dt*dec)*np.sin(2*np.pi*fr*r.uniform(.85,1.15)*dt),0)
    return y
BZ=jolts(20,.030,2.5,3.2,2)+.010*np.sin(ft/24*2*np.pi*.83)+.0035*np.array([vnoise(np.array([q*.55,0,0]),3) for q in ft]); BR=jolts(16,.0105,1.9,2.6,8)+.004*np.sin(ft/24*2*np.pi*.55+1); BP=jolts(16,.007,2.7,3.6,21); BY=jolts(11,.012,1.7,2.8,31)
def cam(f):
    x,t=path(f); i=int(np.clip(f,0,len(ft)-1)); horse_a=math.atan2(HX-x,D0); e=.5-.5*math.cos(math.pi*min(max(t,0),1)); off=math.atan(math.tan(math.radians(21.45))*.50*(1-e)); yaw=horse_a-off
    loc=(x,BY[i],2.02+BZ[i]); pit=math.radians(-7.4)+BP[i]; tg=(loc[0]+math.sin(yaw)*10,loc[1]+math.cos(yaw)*10,loc[2]+math.tan(pit)*10); return loc,tg,BR[i]
c=camera((0,0,2.),(0,10,1),28,fstop=4.,focus=D0); key_cam(c,cam,F)
# ---- ground
def rut(x,y):
    x,y=np.broadcast_arrays(x,y); w=.16*np.sin(x*.42)+.13*fbm(P3(x*.45,0*y,3),3,4); yy=y-w; z=np.zeros(x.shape)
    for c0,dp,wd,s0 in ((4.35,.085,.17,1),(5.72,.095,.18,2),(4.78,.035,.12,3),(5.30,.030,.11,4)):
        wob=.10*fbm(P3(x*.8,0*y+c0*3,1),3,6+s0); dd=dp*(1+.55*fbm(P3(x*.7,0*y+c0*9,2),3,16+s0)); ww=wd*(1+.35*fbm(P3(x*1.1,0*y+c0,2),2,26+s0)); d=(yy-c0-wob)/ww
        z=z-dd*np.exp(-np.abs(d)**3.2*.8); e=fbm(P3(x*3.1,y*3.1,c0),4,36+s0); z=z+dd*(.30+.50*e)*np.exp(-((np.abs(d)-1.6)/.6)**2)
    hp=np.random.default_rng(77)  # hoof prints between the wheels
    for q in range(64):
        hx=hp.uniform(-10,8); hy=4.93+hp.normal(0,.17)+.16*np.sin(hx*.42); r=np.hypot((x-hx)/1.15,y-hy); z=z-.052*np.exp(-(r/.062)**4)+.016*np.exp(-((r-.095)/.028)**2)
    return z
def road(x,y): return smooth(3.1,3.5,y)*(1-smooth(5.9,6.5,y+.3*fbm(P3(x*.7,y*.7),2,9)))
def hf(x,y):
    r=road(x,y); p=P3(x,y); m=.16*fbm(p*.16,3,1)*smooth(7,16,y)+.05*fbm(p*.8,3,2)*(1-r*.6)+.018*smooth(6.2,40,y)*(y-6.2)
    return m+r*(rut(x,y)+.050*fbm(p*2.6,4,7)+.030*fbm(p*9,4,8)+.010*np.abs(fbm(p*26,2,18))-.02)+ (1-r)*.05
def mud(N):
    p=N.pos(); a=N.attr('road'); z=N.attr('low'); n1=N.noise(p,3,6,.6); n2=N.noise(p,26,5,.65); pe=N.voro(N.vm('ADD',p,N.vm('SCALE',N.noise(p,6,3,color=True),scale=.12)),16,'SMOOTH_F1',smooth=.4)
    wet=N.math('MULTIPLY',N.mr(N.sep(p)[2],WLV+.075,WLV+.004,0,1),1,clamp=True); wet=N.math('ADD',wet,N.mr(n1,.52,.66,0,.35),clamp=True)
    gr=N.mul(N.sub(1,a),.75)
    col=N.mixf(wet,N.add(.055,N.mul(n2,.06)),N.add(.014,N.mul(n2,.014))); ro=N.mixf(wet,.78,.16); h=N.add(N.add(N.mul(n1,.5),N.mul(n2,.35)),N.mul(pe,.25))
    col=N.mixf(gr,col,.018)
    return N.prin(col,ro,.55,normal=N.bump(h,N.mixf(wet,.8,.25),.03))
WLV=-.085
M=material('Mud',mud)
g=nt.terrain('Ground',hf,-11,9,3.0,18,.024,M); v=co(g); r=road(v[:,0],v[:,1]); attr(g,'road',r); attr(g,'low',np.where(r>.5,rut(v[:,0],v[:,1]),0))
g2=nt.terrain('GroundFar',lambda x,y:hf(x,y)-.02,-60,60,17.9,120,.8,M); attr(g2,'road',np.zeros(len(g2.data.vertices))); attr(g2,'low',np.zeros(len(g2.data.vertices)))
# standing water in the ruts
wm=material('Puddle',lambda N:N.prin(.012,.03,.9,normal=N.bump(N.noise(N.pos(),7,2,w=N.time(.8)),.02,.02)))
rz=v[r>.9][:,2]; WL=float(np.percentile(rz,27)); print('water level',WL)
mesh('Water',[(-11,3.6,WL),(9,3.6,WL),(9,6.3,WL),(-11,6.3,WL)],[(0,1,2,3)],wm)
# stones in the road
def stone(i):
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); me=D.meshes.new('st'); bm.to_mesh(me); bm.free(); o=D.objects.new(f'st{i}',me); link(o); v=co(o); v=v*(1+.35*fbm(v*1.1+i*7,3,i))[:,None]*np.array([1,.8,.55]); setco(o,v); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(SM); return o
SM=material('Stone',lambda N:N.prin(N.add(.06,N.mul(N.noise(N.obj(),5,5),.16)),.5,.5,normal=N.bump(N.noise(N.obj(),9,6,.7),.5,.05)))
n=520; px=rng.uniform(-10,8,n); py=rng.uniform(3.3,6.4,n); k=rng.lognormal(-4.1,.55,n).clip(.005,.06)
nt_s=scatter('Stones',[stone(i) for i in range(5)],np.c_[px,py,hf(px,py)-k*.1],rng.uniform(-.3,.3,(n,3))+np.c_[0*px,0*px,rng.uniform(0,6.28,n)],k,rng.integers(0,5,n))
# ---- grass
G=nt.grass_mat('Grass',.03,.30,.45,.5); cams=[cam(f)[0] for f in (1,F//2,F)]
def meadow(x,y): return (1-smooth(.15,.75,road(x,y)+.45*fbm(P3(x*1.6,y*1.6),2,12)*(road(x,y)>0)))
tl=nt.tufts('tall',G,7,1,n=26,h=.42,spread=.075,bend=.95,w=.0062); ts=nt.tufts('short',G,6,2,n=34,h=.34,spread=.09,bend=.95,w=.0068); tr_=nt.tufts('reed',G,4,3,n=12,h=.72,spread=.05,bend=.55,w=.0045)
allp=[]
for (cx,tx) in ((-4.5,-2.0),(-1.5,-.5),(.5,.4)): allp.append(nt.field(rng,(cx,0),(tx,12),50,46,64,10,1.45,rmin=3.2,mask=meadow))
P=np.vstack(allp); n=len(P); hz=hf(P[:,0],P[:,1]); near=np.exp(-((P[:,0]+.4)/3.6)**4)*smooth(12.5,11.2,P[:,1])*smooth(6.4,7.4,P[:,1]); pat=fbm(P3(P[:,0]*.35,P[:,1]*.35),3,20); kind=np.where(rng.uniform(size=n)<.30-pat*.5,1,0); kind=np.where(P[:,1]<7.2,np.where(rng.uniform(size=n)<.72,1,0),kind); kind=np.where((near>.4)&(rng.uniform(size=n)<.35),1,kind); kind=np.where((rng.uniform(size=n)<.05+.12*(pat>.15))&(P[:,1]>7.3),2,kind)
idx=np.where(kind==0,rng.integers(0,7,n),np.where(kind==1,rng.integers(7,13,n),rng.integers(13,17,n))); far=np.clip(P[:,2]/10,1,3.2)
far=far*(1-.35*near)
scl=np.c_[far,far,np.minimum(far,1.25)*(1-.30*near)]*(rng.uniform(.7,1.25,n)*(1+.35*pat))[:,None]
print('tufts',n)
scatter('Meadow',tl+ts+tr_,np.c_[P[:,0],P[:,1],hz],np.c_[rng.normal(0,.10,(n,2)),rng.uniform(0,6.28,n)],scl,idx,sway=(.16,.55,.45))
Pw=material('Petal',lambda N:N.mixsh(.35,N.prin(.8,.6,.2),N.new('ShaderNodeBsdfTranslucent').outputs[0])); St=material('Stem',lambda N:N.prin(.12,.6,.3)); Um=material('Umbel',lambda N:N.prin(.62,.7,.2))
q=nt.field(rng,(-2,0),(-.6,12),66,30,5.0,10,1.2,rmin=6,mask=lambda x,y:meadow(x,y)*(fbm(P3(x*.45,y*.45),2,31)>.02)); n=len(q); scatter('Daisies',nt.daisies(Pw,St,6),np.c_[q[:,:2],hf(q[:,0],q[:,1])],np.c_[rng.normal(0,.1,(n,2)),rng.uniform(0,6.28,n)],rng.uniform(.9,1.5,n),rng.integers(0,6,n),sway=(.2,.55,.45))
q=nt.field(rng,(-2,0),(-.6,12),66,30,1.1,10,1.,rmin=7.0,mask=lambda x,y:meadow(x,y)*(fbm(P3(x*.3,y*.3),2,44)>.0)*(np.hypot(x+.3,y-11)>1.9)); n=len(q); scatter('Umbels',nt.umbels(Um,5),np.c_[q[:,:2],hf(q[:,0],q[:,1])],np.c_[rng.normal(0,.08,(n,2)),rng.uniform(0,6.28,n)],rng.uniform(.65,1.05,n),rng.integers(0,5,n),sway=(.14,.55,.45))
# ---- horse
coat=material('Coat',lambda N:N.prin(N.add(.022,N.mul(N.noise(N.obj(),2.5,4),.05)),.42,.45,normal=N.bump(N.noise(N.mapping(N.obj(),scale=(22,160,60)),3,3),.12,.004),sheen=.25,sheenr=.35))
Hm=material('HorseHair',lambda N:N.prin(.012,.38,.5)); Hf=material('Hoof',lambda N:N.prin(.03,.45,.5)); Ey=material('Eye',lambda N:N.prin(.004,.04,.8))
root,obs=horse.build(coat,Hm,Hf,Ey,.007); gz=float(hf(np.array(HX),np.array(D0))); root.location=(HX+.18,D0,gz-.015); root.rotation_euler=(0,0,math.radians(203)); horse.animate(obs,F)
# ---- trees, fence, in the fog
Bk=nt.bark_mat('Bark',.012,.09); Lf=material('Leaf',lambda N:N.mixsh(.3,N.prin(N.add(.03,N.mul(N.rnd(),.06)),.5,.3),N.new('ShaderNodeBsdfTranslucent').outputs[0]))
def leafcl(i):
    r=np.random.default_rng(90+i); V=[];Fc=[]
    for k in range(34):
        c0=r.normal(0,.16,3); d=r.normal(size=3); d/=np.linalg.norm(d); u=np.cross(d,r.normal(size=3)); u/=np.linalg.norm(u); L=r.uniform(.05,.09); s=len(V); V+=[c0,c0+d*L*.5+u*L*.28,c0+d*L,c0+d*L*.5-u*L*.28]; Fc.append((s,s+1,s+2,s+3))
    return mesh(f'lc{i}',V,Fc,Lf)
def leafy(name,seed,loc,h,r,s=1.):
    T=nt.Tree(seed,h,r,levels=4,up=.28,wig=.28,spread=.85,kids=(2,4)); o=nt.tube_mesh(name,T.limbs,Bk); z=float(hf(np.array(float(loc[0])),np.array(float(loc[1])))) if loc[1]<120 else 0; o.location=(loc[0],loc[1],z-.15); rr=np.random.default_rng(seed)
    pts=np.vstack([p[int(len(p)*.3):] for p,_,lv in T.limbs if lv>=3]); pts=pts[rr.integers(0,len(pts),int(len(pts)*1.7))]+rr.normal(0,.16,(int(len(pts)*1.7),3))+np.array([loc[0],loc[1],z-.15]); return pts
LP=[leafy('T1',21,(-6.5,27),8.5,.30),leafy('T2',33,(1.8,31),10.,.34),leafy('T3',8,(8.4,24.),7.5,.26),leafy('T4',52,(-14.5,33),10,.36),leafy('T5',61,(15,38),11,.4)]
LP=np.vstack(LP); n=len(LP); print('leaf clusters',n); scatter('Leaves',[leafcl(i) for i in range(6)],LP,rng.uniform(0,6.28,(n,3)),rng.uniform(.9,1.6,n),rng.integers(0,6,n),sway=(.12,.8,.5))
Wd=material('OldWood',lambda N:N.prin(N.add(.06,N.mul(N.noise(N.mapping(N.obj(),scale=(1,1,1)),6,5),.14)),.8,.3,normal=N.bump(N.noise(N.obj(),18,5,.7),.6,.02)))
L=[]; fx=np.arange(-16,15,2.6)
for i,x in enumerate(fx):
    y=17.5+.03*x*x*.15+rng.normal(0,.12); z=float(hf(np.array(x),np.array(y))); t=rng.normal(0,.05,2); L.append((np.array([[x,y,z-.2],[x+t[0]*.5,y,z+.6],[x+t[0],y+t[1],z+1.22+rng.normal(0,.05)]]),np.array([.06,.055,.045]),0))
    if i:
        for hgt in (.45,.95):
            if i==7 and hgt>.9: continue
            a=prev+np.array([-.12,0,hgt+rng.normal(0,.05)]); b=np.array([x+.12,y,z+hgt+rng.normal(0,.05)]); m=(a+b)/2+np.array([0,0,-.03]); L.append((np.array([a,m,b]),np.array([.034,.04,.03]),0))
    prev=np.array([x,y,z])
nt.tube_mesh('Fence',L,Wd)
save(1)
