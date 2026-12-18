from rt.core import *
from rt import flower, nature as nt, arch, raven, sim, yard, folk, mp, life
import laven
from scipy import ndimage
sc=reset(); gpu(); F=SHOTS[10][0]; setup_render(sc,F,samples=176,mblur=True,bounces=8); sc.cycles.transparent_max_bounces=64
rng=np.random.default_rng(110); F_DROP=28; F_HIT=55; QK='--quick' in sys.argv; CT=np.array([.030,-.045,0.]); SUN=Vector((.35,.75,.62)).normalized()
make_fog(start=1.6,a=.10,b=0,H=3,z0=0,col=.014,glow=.03,sun=(0,1,.2),gpow=3,namp=.3,nscale=.8,wind=(.1,0,0),reach=10,far=20)
world(lambda N,d:N.mul(.010,N.mr(N.sep(d)[2],-.1,.5,.6,1.6)),lambda N,d:N.add(N.mr(N.sep(d)[2],-.1,1.,.04,.42),N.mul(N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(SUN)),0),4),1.5)),1.)
sun(SUN,1.5,.22); YL=[area((-.9,-.7,1.2),(.2,0,0),.7,2.2),area((1.3,.6,.60),(.50,.05,.05),.45,2.8)]; LB=area((.55,1.15,.95),(.55,.0,.05),.9,5.5)
# ---- worn flagstones
pts=np.array([(.17,-.09),(.76,.00),(-.42,-.02),(.14,.50),(.72,.62),(-.42,.58),(.10,-.66),(.72,-.64),(-.5,-.65),(1.32,-.1),(1.3,.55),(.3,1.12),(.95,1.25),(-.3,1.2)])
def flag(x,y):
    w=.030*np.stack([fbm(P3(x*4,y*4),3,1),fbm(P3(x*4,y*4),3,2)],0); D_=np.sqrt((x[...,None]+w[0][...,None]-pts[:,0])**2+(y[...,None]+w[1][...,None]-pts[:,1])**2*1.25); i=np.argsort(D_,-1); d1=np.take_along_axis(D_,i[...,:1],-1)[...,0]; d2=np.take_along_axis(D_,i[...,1:2],-1)[...,0]; return (d2-d1),i[...,0]
def hf(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float); e,i=flag(x,y); p=P3(x,y); j=np.array([0,.0016,-.0012,.001,-.001,.002,.001,0,.0015,.001,.002,0,.001,0])[i]; sl=.0018*fbm(p*5,3,4)+.0011*fbm(p*18,4,5)+.0006*fbm(p*70,3,6)-.0035*smooth(.15,.45,fbm(p*9+i[...,None]*3.,3,7)); return sl+j-.010*(1-smooth(.006,.034,e))+(1-smooth(.0,.02,e))*.004*fbm(p*40,3,9)
def stonem(N):
    p=N.pos(); jt=N.attr('joint'); n=N.noise(p,6,7,.62); n2=N.noise(p,42,6,.68); n3=N.noise(p,230,4,.65); st=N.noise(N.mapping(p,scale=(1.3,2.6,1)),3.2,5,.6); li=N.mr(N.noise(p,15,6,.75,.5),.60,.67,0,.5); wet=N.mr(N.noise(p,3.4,5,.6),.47,.62,0,1)
    c=N.mixf(N.mr(N.add(N.mul(n,.55),N.mul(n2,.45)),.32,.68,0,1),.11,.31); c=N.mul(c,N.mr(st,.3,.65,.62,1.)); c=N.mixf(li,c,.42); c=N.mixf(N.mul(wet,.55),c,N.mul(c,.45)); c=N.mixf(jt,c,.018); c=N.mul(c,N.mr(N.sep(p)[1],1.0,1.9,1.,.012)); pit=N.voro(p,120,'F1'); h=N.add(N.add(N.mul(n2,.8),N.mul(n3,.45)),N.mul(N.mr(pit,0,.3,0,1),.25)); return N.prin(c,N.mixf(wet,.74,.22),.45,normal=N.bump(h,N.mixf(wet,.75,.35),.0032))
SM=material('Flag',stonem)
for (x0,x1,y0,y1,r) in((-.30,1.05,-.42,.46,.0022),): g=nt.terrain('Flags',hf,x0,x1,y0,y1,r,SM); v=co(g); attr(g,'joint',1-smooth(.004,.030,flag(v[:,0].astype(float),v[:,1].astype(float))[0]))
g=nt.terrain('FlagsFar',lambda x,y:hf(x,y)-.006*((x>-.28)&(x<1.03)&(y>-.40)&(y<.44)),-2.4,3.2,-1.6,4.5,.012,SM); v=co(g); attr(g,'joint',1-smooth(.004,.030,flag(v[:,0].astype(float),v[:,1].astype(float))[0]))
h1=lambda x,y:hf(np.array([float(x)]),np.array([float(y)]))[0]
def jmask(x,y): return 1-smooth(.004,.034,flag(x,y)[0])
def nearm(x,y): return jmask(x,y)*(y>-.6)
yard.leaves(rng,hf,(-1.3,2.2,-.5,2.4),70,mask=lambda x,y:(np.hypot(x-.03,y+.04)>.2)*(1-((x>.05)&(x<.9)&(y>-.35)&(y<.30))),size=(.022,.034))
G=nt.grass_mat('Moss',.03,.15,.6,.3); n=16000; x=rng.uniform(-1.2,2.,n);y=rng.uniform(-.5,2.2,n); k=rng.uniform(size=n)<jmask(x,y)**2*.8; x=x[k];y=y[k];n=len(x); scatter('JointGrass',nt.tufts('jg',G,6,5,n=9,h=.020,spread=.006,bend=1.2,w=.0011,wilt=.3),np.c_[x,y,hf(x,y)],np.c_[rng.normal(0,.2,(n,2)),rng.uniform(0,6.28,n)],rng.uniform(.4,1.25,n),rng.integers(0,6,n))
SMg=material('Grit',lambda N:N.prin(N.add(.05,N.mul(N.rnd(),.22)),.7,.4)); 
me=[]
import bmesh
for i in range(4): bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); m=D.meshes.new('gr'); bm.to_mesh(m); bm.free(); o=link(D.objects.new('gr',m)); v=co(o); setco(o,v*(1+.5*fbm(v*1.3+i*7,3,i))[:,None]*[1,.8,.6]); m.materials.append(SMg); me.append(o)
n=2600; x=rng.uniform(-.6,1.4,n);y=rng.uniform(-.45,1.1,n); s=rng.lognormal(-6.6,.5,n).clip(.0005,.005); scatter('Grit',me,np.c_[x,y,hf(x,y)+s*.2],rng.uniform(0,6.28,(n,3)),s,rng.integers(0,4,n))
# ---- Laven, the rose raised to her face; the robe's hem and her shoes stay behind the blood
P10=laven.POSE10; OFF=Vector((-.035,.420,0)); DR=32; had=set(D.objects)
O=laven.build(quick=QK,cache='gq10' if QK else 'gothic10',nhair=20000 if QK else 60000,fz=6000 if QK else 26000,pose=P10,look=tuple(np.array(P10['C'])+[0,0,-.02]),hem=.045,hemr=.27,drop=DR); K_=O['K']; V_=O['V']; o_=O['o']; C=Vector(O['C'])
mv=co(O['mantle']); mw=.22+.78*smooth(.0,.42,mv[:,2]); far=mv[:,0]>.30; mv[far,0]=.30+(mv[far,0]-.30)*mw[far]; far=mv[:,0]<-.34; mv[far,0]=-.34+(mv[far,0]+.34)*mw[far]; setco(O['mantle'],mv)
fk=folk.Folk.__new__(folk.Folk); fk.K=K_; fk.v0=K_.v; fk.b=laven.body_(o_,K_); fk.name='Laven'; fk.seed=3; fk.lb=[]; fk.out=[]; fk.col=lambda *q:K_.W[:,[i for i,n in enumerate(K_.names) if any(x in n for x in q)]].sum(1); fk.shoes(folk.leather('LavenShoe',.012)); sk_=co(O['dress']['skirt']); sk_=sk_[sk_[:,2]<.10]
for S_ in'LR':      # only the toe caps show under the hem
    ps=[x for x in fk.out if x.name.split('.')[0].endswith(S_)]; q_=co(ps[0]); tp=q_[q_[:,1]<q_[:,1].min()+.02]; hy=max(sk_[np.abs(sk_[:,0]-tp[:,0].mean()-k_)<.009][:,1].min() for k_ in np.linspace(-.04,.04,9)); hy=float(hy); print('toe',S_,tp.mean(0).round(3),'hem',round(float(hy),3),[x.name for x in ps]); [setattr(x,'location',(0,hy-.042-q_[:,1].min(),0)) for x in ps]
e_=Vector((V_[mp.groups(o_,'helper-l-eye')].mean(0)+V_[mp.groups(o_,'helper-r-eye')].mean(0))/2); lip=Vector(V_[mp.groups(o_,'lips')].mean(0)); H_=(e_+lip)/2+OFF
E5=lambda a,b,f:(lambda t:t*t*t*(t*(t*6-15)+10))(min(max((f-a)/(b-a),0.),1.))
LF=life.Life(lambda f:dict(breath=.5+.5*math.sin(f/24*1.9-.4),hand=(0,0,.0006*math.sin(f/24*1.9-.7)),lid=1.-E5(5,26,f)),F,K_.h('neck02'),name='Life10'); nm=lambda x:x.name.split('.')[0]; new_=[x for x in D.objects if x not in had]
life.lidstates(o_,K_,V_,O['body'],O['used'],[x for x in O['face'] if x is not None],[x for x in new_ if nm(x) in('Tear','LidEdge','Caruncle')],laven.lids,full=(-4.5,0.))
LF.apply([x for x in new_ if x.type in('MESH','CURVES') and nm(x) not in('EyeBall','Cornea') and not x.hide_render])
for x in [q for q in O['eyes'] if q.type=='EMPTY']:
    l0=x.location.copy()
    for f_ in range(0,F+2): x.location=LF.head(f_)@l0; x.keyframe_insert('location',frame=f_)
LR=empty('LavenRoot',tuple(OFF)); [setattr(x,'parent',LR) for x in new_ if x.parent is None and x.type!='ARMATURE']; bpy.context.view_layer.update()
C=np.array(C+OFF); RB=np.array(O['rose'][0].matrix_world.to_3x3()); Rm=O['rose'][1].data.materials[0]
NL=D.collections.new('NotLaven'); NLo=[x for x in new_ if x.type in('MESH','CURVES') and nm(x) not in('Skirt',) and x not in fk.out]
for x in NLo: NL.objects.link(x)
for q in NL.collection_objects: q.light_linking.link_state='EXCLUDE'
for l_ in YL: l_.light_linking.receiver_collection=NL
# her light: a candle-like source from the side and slightly behind, hair held back, faint fill
HR=D.collections.new('LavenHairOnly'); SK=D.collections.new('LavenNotHair')
for x in new_:
    if x.type=='CURVES' and nm(x) not in('Lashes','Brow','Fuzz') : HR.objects.link(x)
    elif x.type in('MESH','CURVES'): SK.objects.link(x)
print('curves',sorted({nm(x) for x in new_ if x.type=='CURVES'})); LV=D.collections.new('LavenAll'); [LV.objects.link(x) for x in new_ if x.type in('MESH','CURVES')]
a1=area(H_+Vector((-.62,-.42,.34)),H_+Vector((0,-.02,.02)),.26,2.2,spread=math.radians(52)); a1.light_linking.receiver_collection=SK; a2=area(H_+Vector((-.62,-.42,.34)),H_,.26,.12,spread=math.radians(60)); a2.light_linking.receiver_collection=HR
a3=area(H_+Vector((.70,.80,.55)),H_,.30,3.4); a3.light_linking.receiver_collection=LV; a4=area(H_+Vector((.5,-1.2,.1)),H_,1.2,.30); a4.light_linking.receiver_collection=LV
# ---- the petal
Q,f,uv=O['sep']; Qw=Q@RB.T+C; c0=Qw.mean(0); me_=mesh('FallPetal',Qw-c0,f,Rm,uv=uv); attr(me_,'rnd',np.full(len(Qw),.4)); flower.solid(me_,.00034); me_.rotation_mode='QUATERNION'
u,s_,vt=np.linalg.svd((Qw-c0),full_matrices=False); nrm=vt[2]; nrm=nrm*(1 if nrm[2]>0 else -1); qf=Vector(nrm).rotation_difference(Vector((0,0,1)))
r5=np.random.default_rng(5); gz=h1(CT[0],CT[1])
for f_ in range(0,F+2):
    if f_<=F_DROP: e=smooth(2,F_DROP,f_); p=c0+np.array([0,-.0012*e,-.0035*e*e]); q=Quaternion((1,0,0),-.10*e*e+.012*e*math.sin(f_*1.7))
    else:
        t=min((f_-F_DROP)/(F_HIT-F_DROP),1.); z=c0[2]-.0035+(gz+.0035-c0[2]+.0035)*(.35*t+.65*t*t); a=math.sin(t*math.pi*2.3); p=np.array([c0[0]+(CT[0]-c0[0])*smooth(.12,1,t)-.062*a*(1-t)**.7,c0[1]-.0012+(CT[1]-c0[1])*smooth(0,.42,t)-.014*math.sin(t*math.pi*1.7)*(1-t),z]); w=Quaternion((1,0,0),-.10)@Quaternion(); w2=Quaternion((.35,1,.1),.95*math.sin(t*math.pi*2.3+.3)*(1-t)**.8)@Quaternion((0,0,1),1.5*t)@qf; q=w.slerp(w2,smooth(0,.28,t))
    k=max(0,f_-F_HIT); sc_=max(.001,1-smooth(0,4,k)) if k else 1.; me_.location=tuple(p-np.array([0,0,.0009*k if k<8 else .0075])); me_.rotation_quaternion=q; me_.scale=(sc_**.5,sc_**.5,max(.05,1-.45*k) if k else 1.)
    for pr in('location','rotation_quaternion','scale'): me_.keyframe_insert(pr,frame=f_)
    me_.hide_render=f_>F_HIT+4; me_.keyframe_insert('hide_render',frame=f_)
sim.linear(me_)
# ---- blood: a level film with a meniscus, grown outwards over the flags
def bloodm(N):
    p=N.pos(); n=N.noise(p,40,3); return N.prin(N.mix(N.mr(n,.3,.7,0,1),(.15,.0005,.0013),(.27,.0010,.0025)),.05,.42,normal=N.bump(N.noise(p,22,2),.05,.004),coat=.12,coatr=.03,sss=.10,sssr=(.004,.0003,.0003))
BL=material('Blood',bloodm,red=True)
res=.0017; X,Y=np.meshgrid(np.arange(-.16,.56,res),np.arange(-.22,.14,res),indexing='ij'); H0=hf(X,Y); Hs=ndimage.gaussian_filter(H0,4); Hs=np.maximum(Hs,ndimage.gaussian_filter(H0,14)-.0008)
wx=.012*fbm(P3(X*22,Y*22),4,31)+.005*fbm(P3(X*70,Y*70),3,33)
# arrival distance: pool round the petal, then a tongue that finds its way to the bird
path=catmull(np.array([CT[:2],(.095,-.062),(.160,-.048),(.225,-.070),(.290,-.058),(.350,-.040)]),60); wid=np.interp(np.linspace(0,1,60),[0,.10,.28,.5,.72,.88,1],[.066,.054,.021,.016,.024,.046,.052]); al=np.cumsum(np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1)]); al/=al[-1]
def film(tm):
    """tm seconds after contact"""
    r0=.070*(1-np.exp(-tm/.24)); d=np.hypot((X-CT[0])/1.12,Y-CT[1])-r0+wx*1.5; front=np.clip((tm-.28)/1.95,0,1); front=front*(2-front)
    for i in range(0,60):
        if al[i]<=front: g_=smooth(0,.16,front-al[i]); d=np.minimum(d,np.hypot(X-path[i,0],Y-path[i,1])-wid[i]*(.30+.70*g_)+wx*(.55+.8*(i>48)))
    return d
DRP=[]; nd=130; a=rng.uniform(0,6.28,nd); sp_=rng.lognormal(-.55,.42,nd); vz=rng.uniform(.45,1.55,nd); vel=np.c_[np.cos(a)*sp_*.62+.06,np.sin(a)*sp_*.55,vz]; rad=rng.lognormal(-6.35,.50,nd).clip(.0007,.0050); st0=CT+np.c_[np.cos(a)*.016,np.sin(a)*.016,np.zeros(nd)+.004]; g9=9.81; TS=.50  # the splash is overcranked 2x
tl=(vel[:,2]+np.sqrt(vel[:,2]**2+2*g9*.004))/g9; land=st0+vel*tl[:,None]; lz=hf(land[:,0],land[:,1])
Vb=np.stack([X,Y,Hs],-1); Kt=[]; keyf=list(range(F_HIT-1,F_HIT+74,2)); arr=[]
for k,f_ in enumerate(keyf):
    tm=max(0.,(f_-F_HIT))/24*.85; d=film(tm) if tm>0 else np.full_like(X,.05)
    d=np.minimum(d,np.full_like(d,.05)); hh=.0026*np.clip(1-np.exp(np.clip(d,-.05,0)/.0026),0,1)**.5; z=np.where(d<0,Hs+hh,np.minimum(Hs,H0)-.004-np.clip(d,0,.004)); arr.append(np.stack([X,Y,z],-1).reshape(-1,3))
po=mesh('BloodFilm',arr[0],grid_faces(*X.shape),BL); po.shape_key_add(name='f0'); ks=po.data.shape_keys; ks.use_relative=False; kb=ks.key_blocks[0]; kb.data.foreach_set('co',arr[0].astype(np.float32).ravel()); kb.interpolation='KEY_LINEAR'; ps=[kb.frame]
for i in range(1,len(arr)): q=po.shape_key_add(name=f'k{i}',from_mix=False); q.data.foreach_set('co',arr[i].astype(np.float32).ravel()); q.interpolation='KEY_LINEAR'; ps.append(q.frame)
for f_,p_ in zip(keyf,ps): ks.eval_time=p_; ks.keyframe_insert('eval_time',frame=f_)
sim.linear(ks); print('film verts',X.size,'keys',len(arr))
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); U=np.array([v.co[:] for v in bm.verts]); UF=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
arr=[]
for f_ in range(1,F+1):
    t=(f_-F_HIT)/24*TS; P=np.zeros((nd,len(U),3))
    for i in range(nd):
        if t<=0: P[i]=CT-[0,0,.03]+U*.0001
        elif t<tl[i]: p=st0[i]+vel[i]*t-np.array([0,0,.5*g9*t*t]); w=vel[i]-np.array([0,0,g9*t]); sp1=np.linalg.norm(w); ax=w/sp1; k=1+min(1.4,sp1*.9)*math.exp(-t*5); L=U@ax; P[i]=p+(U-np.outer(L,ax))*rad[i]*k**-.5+np.outer(L,ax)*rad[i]*k
        else: q=min(1,(t-tl[i])/.03); rr=rad[i]*(1+1.15*q); P[i]=np.array([land[i,0],land[i,1],lz[i]+.0002])+U*np.array([rr*(1+.25*abs(math.cos(a[i]))),rr*(1+.25*abs(math.sin(a[i]))),rad[i]*(1-.72*q)])
    arr.append(P.reshape(-1,3))
dr=mesh('BloodDrops',arr[0],np.vstack([UF+i*len(U) for i in range(nd)]),BL); sim.play(dr,np.stack(arr))
# crown: thin collapsing sheet with a beaded rim
na,nm=160,14; A=np.linspace(0,2*np.pi,na,endpoint=False); jag=np.maximum(0,np.cos(A*13+1.5*np.sin(A*2)))**2*(.6+.4*np.cos(A*5+1)); arr=[]
for f_ in range(1,F+1):
    t=(f_-F_HIT)/24*TS/.125; hgt=.030*max(0,math.sin(math.pi*min(max(t,0),1)**.8)); R0=.010+.030*min(max(t,0),1)**.6; V=[]
    for j in range(nm): q=j/(nm-1); r=R0*(1+.50*q*q)+.0016*np.cos(A*13+1.5*np.sin(A*2))*q; h=hgt*q*(.55+.75*jag); V.append(np.stack([CT[0]+r*np.cos(A)*1.06,CT[1]+r*np.sin(A),np.full(na,gz+.0012)+h-(.010 if t<=0 or t>=1 else 0)],1))
    arr.append(np.vstack(V))
cr=mesh('BloodCrown',arr[0],grid_faces(nm,na,wrapv=True),BL); m=cr.modifiers.new('s','SOLIDIFY'); m.thickness=.0011; m.offset=0; m=cr.modifiers.new('ss','SUBSURF'); m.levels=m.render_levels=1; sim.play(cr,np.stack(arr)); 
for f_,h_ in((0,True),(F_HIT,False),(F_HIT+8,True)): cr.hide_render=h_; cr.keyframe_insert('hide_render',frame=f_)
# ---- the raven of shot 4, where it fell
RM=raven.mats(); VAR=raven.variants(RM); raven.hidevars(VAR)
ph=math.radians(148); rv=raven.build(RM,VAR,(.80,.62),beak=.24,tail=.30,seed=4,legs='curl',lid=.55,thigh_dir=(-1.,-.10),wingrot=((math.radians(30),math.radians(-4),-.10),(math.radians(26),math.radians(5),.30))); rt=rv['root']; rt.rotation_mode='XYZ'
yaw=math.radians(180-14); rt.rotation_euler=(ph,math.radians(2),yaw); rt.location=(.575,.055,.0735); rv['head'].rotation_euler=(math.radians(-74),math.radians(-4),math.radians(-16))
for i,f_ in enumerate(rv['foot']): f_.rotation_euler=((.12,-.2)[i],(.62,.38)[i],(.1,-.2)[i])
for i,h_ in enumerate(rv['hand']): h_.rotation_euler=((.05,-.05)[i],0,(.12,.10)[i])
RK=area((.05,-.95,1.05),(.60,.02,.06),.55,5.5); RC=D.collections.new('RavenOnly'); [RC.objects.link(o) for o in rt.children_recursive if o.type!='EMPTY']; RK.light_linking.receiver_collection=RC
NB=D.collections.new('NoBlood')
for o in(po,dr): NB.objects.link(o)
[NB.objects.link(o) for o in [*rt.children_recursive,*NLo] if o.type!='EMPTY']
for q in NB.collection_objects: q.light_linking.link_state='EXCLUDE'
LB.light_linking.receiver_collection=NB
# glass from the broken rose window, loose feathers
Gl=material('Shard',lambda N:N.mixsh(.55,N.new('ShaderNodeBsdfTransparent').outputs[0],N.prin(.55,.04,.8,normal=N.bump(N.noise(N.pos(),30,2),.1,.002)))); V=[];Fc=[]; r7=np.random.default_rng(7)
for k in range(58):
    x,y=r7.uniform(-.12,1.0),r7.uniform(-.30,.42); 
    if np.hypot(x-CT[0],y-CT[1])<.12 or (.16<x<.95 and -.02<y<.2) or (x<.4 and abs(y+.05)<.07): continue
    s=r7.lognormal(-4.25,.5); n=r7.integers(3,6); an=np.sort(r7.uniform(0,6.28,n)); rr=s*r7.uniform(.6,1.2,n); tl_=r7.normal(0,.10,2); z=h1(x,y)+.0022+abs(tl_).max()*s*.8; b=len(V)
    for h in(0,.0024): V+= [(x+rr[i]*np.cos(an[i]),y+rr[i]*np.sin(an[i]),z+h+rr[i]*(np.cos(an[i])*tl_[0]+np.sin(an[i])*tl_[1])) for i in range(n)]
    Fc+=[tuple(range(b+n-1,b-1,-1)),tuple(range(b+n,b+2*n))]+[(b+i,b+(i+1)%n,b+n+(i+1)%n,b+n+i) for i in range(n)]
mesh('Shards',V,Fc,Gl,smooth=False)
for k,(x,y,L,i) in enumerate(((.20,.075,.060,0),(.30,-.155,.080,13),(.86,-.20,.110,9),(.13,.16,.045,2),(.78,-.12,.040,3),(.415,-.175,.035,1))): o=link(D.objects.new('Loose',VAR[i].data)); o.scale=(L,)*3; o.location=(x,y,h1(x,y)+.0015+L*.045); o.rotation_euler=(r7.normal(0,.1),.06,r7.uniform(0,6.28))
# ---- camera: one take
C0=tuple(C); KF=[(1,(C[0]+.110,C[1]-.470,C[2]-.022),(C[0]+.043,C[1],C[2]+.030)),(F_DROP+1,(C[0]+.100,C[1]-.445,C[2]-.024),(C[0]+.038,C[1],C[2]+.026)),(F_HIT+1,(.034,-.400,.215),(.034,-.040,.014)),(F_HIT+17,(.046,-.410,.212),(.052,-.036,.012)),(133,(.33,-1.74,1.26),(.405,.045,.02)),(F+2,(.33,-1.74,1.26),(.405,.045,.02))]
_PL=[]
for f_ in range(0,F+2): sc.frame_set(f_); _PL.append(tuple(me_.location))
_PL=np.array(_PL); from scipy.ndimage import gaussian_filter1d; _PS=gaussian_filter1d(np.vstack([_PL[:F_HIT+1],np.repeat(CT[None],F+2-F_HIT-1,0)]),1.0,axis=0)
def cam(f):
    f=min(max(f,0),F+1)
    for (a,la,ta),(b,lb,tb) in zip(KF[:-1],KF[1:]):
        if f<=b:
            u=min(max((f-a)/(b-a),0),1); e=u*u*u*(u*(u*6-15)+10) if b!=F_HIT+1 else .22*u+.78*u*u*(1.6-.6*u); L=np.array(la)+(np.array(lb)-la)*e; T=np.array(ta)+(np.array(tb)-ta)*e
            if b==F_HIT+1: w=smooth(F_DROP,F_DROP+6,f)*1.; T=T*(1-w)+(_PS[min(int(f),F_HIT)]+np.array([0,0,.012*smooth(F_HIT-8,F_HIT,f)-.004]))*w
            return tuple(L),tuple(T),0.
    return KF[-1][1],KF[-1][2],0.
_A=[cam(f) for f in range(0,F+2)]; _L=gaussian_filter1d(np.array([a[0] for a in _A]),1.8,axis=0,mode='nearest'); _T=gaussian_filter1d(np.array([a[1] for a in _A]),0.8,axis=0,mode='nearest'); cam=lambda f:(tuple(_L[min(max(int(f),0),F+1)]),tuple(_T[min(max(int(f),0),F+1)]),0.)
HS=np.array([list(o_w) for o_w in co(O['body'])])+np.array(OFF); HS=HS[HS[:,2]<1.30]; from scipy.spatial import cKDTree; _k=cKDTree(HS)
print('petal-hand clearance (m):',[(f_,round(float(_k.query((Qw-c0)@np.array(me_.rotation_quaternion.to_matrix()).T+_PL[f_])[0].min()),3)) for f_ in range(F_DROP,F_HIT,2) if not sc.frame_set(f_)])
GF=mesh('Flag_',[(-.45,1.0,.40),(.42,1.0,.40),(.42,1.0,1.30),(-.45,1.0,1.30)],[(0,1,2,3)],material('FlagBlack',lambda N:N.prin(.0,1.,.0),fog=False)); GF.visible_camera=GF.visible_diffuse=GF.visible_shadow=GF.visible_transmission=GF.visible_volume_scatter=False
c=camera((0,-.3,.5),(0,0,.5),50,fstop=9,focus=.46)
HD=np.array([.44,-.01,.045]); RF=C+np.array([0,-.026,.004])
for f_ in range(0,F+2):
    L=np.array(cam(f_)[0]); w=smooth(F_DROP-1,F_DROP+5,f_); tgt=(1-w)*RF+w*(np.array(_PL[f_]) if f_<F_HIT else CT); w2=smooth(80,128,f_); tgt=(1-w2)*tgt+w2*HD; q=np.array(cam(f_)[1])-L; q/=np.linalg.norm(q); c.data.dof.focus_distance=float((tgt-L)@q); c.data.dof.keyframe_insert('focus_distance',frame=f_); c.data.dof.aperture_fstop=float(np.interp(f_,[0,F_DROP,F_HIT,72,133],[9.,9.,5.0,4.5,7.1])); c.data.dof.keyframe_insert('aperture_fstop',frame=f_)
key_cam(c,cam,F); 
from bpy_extras.object_utils import world_to_camera_view as wc
pr=[]
for f_ in range(F_DROP,F_HIT+2): sc.frame_set(f_); q=wc(sc,c,me_.matrix_world.translation); pr.append((f_,round(q.x,2),round(q.y,2)))
print('petal on screen',pr); sc.frame_set(1); save(10)
