from rt.core import *
from rt import arch, raven, sim, nature as nt
from rt.arch import Batch, Masonry, moulding
sc=reset(); F=SHOTS[4][0]; setup_render(sc,F,samples=128,mblur=True,bounces=8); sc.cycles.transparent_max_bounces=40; sc.cycles.sample_clamp_direct=12
rng=np.random.default_rng(44); HIT=9; RR=.86; CW=.165
make_fog(start=3.6,a=.018,b=0,H=3,z0=0,col=.55,glow=.35,sun=(0,-1,.35),gpow=4,far=80)
def sky(N,d):
    z=N.sep(d)[2]; n=N.noise(N.vm('ADD',N.vm('MULTIPLY',d,(1,1,2.2)),N.vm('SCALE',(.01,0,0),scale=N.time())),3.2,7,.58,.5); return N.mul(N.add(.62,N.mul(N.mr(z,-.1,.45,0,1),.35)),N.mr(n,.3,.7,.62,1.35))
world(sky,lambda N,d:N.mul(N.mr(N.sep(d)[1],.1,-.6,.02,1.1,True),N.mr(N.sep(d)[2],-.3,.6,.35,1.2)),1.35)
sun((-.35,-1.,.55),3.2,.06)
St=arch.stone('Jamb',.05,.26,1.2,moss=.4); Sm=arch.stone('Blocks',.04,.2,.9,moss=.3,inst=True); Wd=arch.wood('Cross',.030,.17,grey=.05)
# ---- cross, ring, reveal
B=Batch(); B.beam((0,0,-RR-.03),(0,0,RR+.03),CW,.15,(0,1,0),rng,14,.0025,ch=.12); B.beam((-RR-.03,.012,0),(RR+.03,.012,0),CW,.15,(0,1,0),rng,14,.0025,ch=.12)
circ=lambda r,n=96:[(r*np.cos(a),r*np.sin(a)) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
pl=lambda x,y,z:(x,y,z); moulding(B,circ(RR),[(.02,-.05),(-.055,-.05),(-.062,-.04),(-.062,.04),(-.055,.052),(.03,.052)],pl,True,.4); cr=B.build('CrossFrame',Wd,True)
m=cr.modifiers.new('e','EDGE_SPLIT'); m.split_angle=.6
P=[]
nA=160; A=np.linspace(0,2*np.pi,nA,endpoint=False); prof=[(RR+.0,-.55),(RR+.0,.06),(RR+.02,.075),(RR+.07,.22),(RR+.16,.46),(RR+.175,.50),(RR+.215,.515),(RR+.26,.50),(RR+.29,.47)]
pr=catmull(np.array(prof),46); V=np.vstack([np.stack([r*np.cos(A),np.full(nA,y),r*np.sin(A)],1) for r,y in pr]); V+=(.006*fbm(V*9,4,3))[:,None]*(V*np.array([1,0,1]))/np.linalg.norm(V*np.array([1,0,1]),axis=1)[:,None]
J=mesh('Reveal',V,grid_faces(46,nA,wrapv=True),St); attr(J,'rnd',np.full(len(V),.5)); J.data.flip_normals()
M=Masonry(rng,.46,.25); M.wall((2.6,.50,-1.9),(-1,0,0),5.2,3.8,[[(2.6+(RR+.34)*np.cos(a),1.9+(RR+.34)*np.sin(a)) for a in np.linspace(0,2*np.pi,40,endpoint=False)]]); M.emit('Inner',Sm)
BK=Batch(); ring=lambda r:[(r*np.cos(a),.42,r*np.sin(a)) for a in A]; mesh('Back',np.vstack([ring(RR+.14),ring(4.)]),grid_faces(2,nA,wrapv=True),St); 
# ---- glass
def gl(N):
    nr=N.bump(N.noise(N.pos(),4.5,3),.10,.05); fr=N.new('ShaderNodeFresnel'); N.put(fr.inputs['IOR'],1.5); g=N.new('ShaderNodeBsdfGlossy'); N.put(g.inputs['Roughness'],.03); N.put(g.inputs['Normal'],nr); t=N.new('ShaderNodeBsdfTransparent'); d=N.mr(N.noise(N.obj(),5,6,.7),.35,.8,.96,.60); N.put(t.inputs[0],d); return N.mixsh(N.math('ADD',fr.outputs[0],.02,clamp=True),t.outputs[0],g.outputs[0])
Gl=material('Glass',gl,fog=False); Ge=material('GlassEdge',lambda N:N.mixsh(.45,N.prin(.75,.08,.9,emit=.10,emitc=1.),N.new('ShaderNodeBsdfTransparent').outputs[0]),fog=False)
pane=mesh('Pane',[(x,0,z) for x,z in circ(RR-.05,72)],[tuple(range(72))],Gl,smooth=False)
pane.hide_render=False; pane.keyframe_insert('hide_render',frame=HIT-1); pane.hide_render=True; pane.keyframe_insert('hide_render',frame=HIT)
from scipy.spatial import Voronoi
n1=520; r=np.abs(rng.normal(0,.26,n1))+.02; a=rng.uniform(0,2*np.pi,n1); pts=np.c_[r*np.cos(a),r*np.sin(a)]; q=rng.uniform(-.9,.9,(230,2)); pts=np.vstack([pts,q]); pts=pts[np.hypot(*pts.T)<.95]; far=np.array([(3*np.cos(t),3*np.sin(t)) for t in np.linspace(0,6.28,12)[:-1]]); vo=Voronoi(np.vstack([pts,far]))
def clip(poly,nx,nz,c):
    o=[]
    for i in range(len(poly)):
        p,q=poly[i],poly[(i+1)%len(poly)]; a=p[0]*nx+p[1]*nz-c; b=q[0]*nx+q[1]*nz-c
        if a>=0:o.append(p)
        if (a>=0)!=(b>=0): t=a/(a-b); o.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return o
SH=[]
for i in range(len(pts)):
    reg=vo.regions[vo.point_region[i]]
    if -1 in reg or not reg: continue
    poly=[tuple(x) for x in vo.vertices[reg]]
    for t in np.linspace(0,2*np.pi,40,endpoint=False):
        if len(poly)>2: poly=clip(poly,-np.cos(t),-np.sin(t),-(RR-.045))
    h=CW/2-.012
    for (sx,sz) in((1,1),(-1,1),(-1,-1),(1,-1)):
        p=clip(poly,sx,0,h) if len(poly)>2 else []; p=clip(p,0,sz,h) if len(p)>2 else []
        if len(p)>2:
            p=np.array(p); ar=.5*abs(np.dot(p[:,0],np.roll(p[:,1],1))-np.dot(p[:,1],np.roll(p[:,0],1)))
            if ar>2e-5: SH.append(p)
print('shards',len(SH)); th=.0035
V=[];Fc=[];Mi=[];own=[];C0=[]
for k,p in enumerate(SH):
    c=p.mean(0); s=len(V); n=len(p); V+= [(x,-th/2,z) for x,z in p]+[(x,th/2,z) for x,z in p]; Fc.append(tuple(range(s,s+n))); Mi.append(0); Fc.append(tuple(range(s+2*n-1,s+n-1,-1))); Mi.append(0)
    for i in range(n): Fc.append((s+i,s+(i+1)%n,s+n+(i+1)%n,s+n+i)); Mi.append(1)
    own+=[k]*(2*n); C0.append((c[0],0,c[1]))
V=np.array(V);own=np.array(own);C0=np.array(C0); g=mesh('Shards',V,Fc,[Gl,Ge],smooth=False); g.data.polygons.foreach_set('material_index',Mi)
g.hide_render=True; g.keyframe_insert('hide_render',frame=HIT-1); g.hide_render=False; g.keyframe_insert('hide_render',frame=HIT)
# time warp: real time before the hit, ~5x overcranked after it, easing back up
def simt(f):
    t=0.
    for x in np.arange(HIT,f,.25):
        u=min((x-HIT)/(72-HIT),1.); t+=.25/24*(.62*np.exp(-(x-HIT)/2.0)+.17+.26*u*u)
    return t
ST=np.array([simt(f) for f in range(1,F+1)]); print('sim end',ST[-1])
K=len(SH); rr=np.hypot(C0[:,0],C0[:,2]); dirr=np.c_[C0[:,0],np.zeros(K),C0[:,2]]/np.maximum(rr,1e-3)[:,None]; spd=(1.0+8.5*np.exp(-(rr/.34)**1.5))*rng.lognormal(0,.38,K); vel=np.c_[dirr[:,0]*spd*rng.uniform(.15,.62,K),spd*rng.uniform(.8,1.75,K),dirr[:,2]*spd*rng.uniform(.15,.62,K)]+rng.normal(0,.28,(K,3)); delay=rr*.030+rng.uniform(0,.008,K); stay=(rr>.60)&(rng.uniform(size=K)<.45)|((rr>.74)&(rng.uniform(size=K)<.55)); delay[stay]=99
W_=rng.normal(size=(K,3)); W_/=np.linalg.norm(W_,axis=1)[:,None]; om=rng.uniform(3,26,K)*np.exp(-rr*.6)
def xf(t,V,own,C0,vel,delay,W_,om,g=9.81,dr=.25):
    q=np.maximum(t-delay,0); p=C0+vel*((1-np.exp(-dr*q))/dr)[:,None]; p[:,2]-=.5*g*q*q; th=om*q; L=V-C0[own]; w=W_[own]; c=np.cos(th)[own][:,None]; s=np.sin(th)[own][:,None]; R=L*c+np.cross(w,L)*s+w*(w*L).sum(1)[:,None]*(1-c); return p[own]+R
sim.play(g,np.stack([xf(t,V,own,C0,vel,delay,W_,om) for t in ST]))
# splinters and glass dust
n=2600; r=np.abs(rng.normal(0,.22,n)); a=rng.uniform(0,6.28,n); c=np.c_[r*np.cos(a),rng.uniform(0,.02,n),r*np.sin(a)]; m=(np.abs(c[:,0])>CW/2)|(np.abs(c[:,2])>CW/2); c=c[m]; n=len(c); sz=rng.lognormal(-6.1,.55,n).clip(.0008,.008); t4=rng.normal(size=(n,4,3)); t4/=np.linalg.norm(t4,axis=2)[:,:,None]; V2=(c[:,None]+t4*sz[:,None,None]*np.array([1,.4,1])).reshape(-1,3); own2=np.repeat(np.arange(n),4); F2=np.array([[4*i+a for a in q] for i in range(n) for q in((0,1,2),(0,2,3),(0,3,1),(1,3,2))]); rr2=np.hypot(c[:,0],c[:,2]); d2=np.c_[c[:,0],0*rr2,c[:,2]]/np.maximum(rr2,1e-3)[:,None]; s2=rng.lognormal(1.35,.6,n); v2=np.c_[d2[:,0]*s2*.55,s2*rng.uniform(.6,1.8,n),d2[:,2]*s2*.55]+rng.normal(0,.5,(n,3)); w2=rng.normal(size=(n,3)); w2/=np.linalg.norm(w2,axis=1)[:,None]
Gs=material('Splinter',lambda N:N.mixsh(.35,N.prin(.85,.1,.9,emit=.12,emitc=1.),N.new('ShaderNodeBsdfTransparent').outputs[0]),fog=False); g2=mesh('Splinters',V2,F2,Gs,smooth=False); g2.hide_render=True; g2.keyframe_insert('hide_render',frame=HIT-1); g2.hide_render=False; g2.keyframe_insert('hide_render',frame=HIT); sim.play(g2,np.stack([xf(t,V2,own2,c,v2,rr2*.02,w2,rng.uniform(5,40,n) if False else np.linspace(5,40,n),dr=1.6) for t in ST]))
# ---- the raven
RM=raven.mats(); VAR=raven.variants(RM); raven.hidevars(VAR); R=raven.build(RM,VAR,(1.,1.),beak=.30,tail=.55,seed=4); rt=R['root']; rt.rotation_mode='XYZ'
for o in rt.children_recursive:
    pass
rt.scale=(1.22,)*3; NO=-.195
def key(o,p,f,v): setattr(o,p,v); o.keyframe_insert(p,frame=f)
for f in range(0,F+2):
    if f<=HIT:
        u=HIT-f; loc=(.0-.165*u,NO-.56*u,.02+.105*u+.02*math.sin(u*.9)); pit=math.radians(64-5.5*u); rot=(.03*u,-pit,math.pi/2+.035*u); ph=2*math.pi*(f-1)/7.+.3; dh=.62*math.sin(ph)*(1 if u>0 else .2)+.05; sw=.16+.02*u; hd=(0,.35-.03*u,0); ha=.40*math.sin(ph-1.1)
    else:
        t=ST[min(f,F)-1]; k=smooth(0,.05,t); fall=max(t-.10,0); loc=(.0+.06*fall,NO-.02*k-.42*fall,.02+.03*k-.5*9.81*fall*fall*.95); rot=(.0-.9*fall,-math.radians(64)-.10*k-.9*fall,math.pi/2-.5*fall); fl=math.exp(-t*3.)
        dh=.05-.30*k*fl+1.25*(1-fl)*k; sw=.16+.42*k*fl+.15*(1-fl); hd=(.35*k,.35-.75*k,.45*k); ha=-.25*k*fl+.55*(1-fl)
    key(rt,'location',f,loc); key(rt,'rotation_euler',f,rot); key(R['head'],'rotation_euler',f,hd)
    for w,s in enumerate((1,-1)):
        a=.10*(w*2-1)*(1 if f>HIT else .4); key(R['wing'][w],'rotation_euler',f,(s*(dh+a),0,s*-(sw+a*.8))); key(R['hand'][w],'rotation_euler',f,(s*ha,0,s*-.30*sw))
for o in [rt,R['head'],*R['wing'],*R['hand'],pane,g,g2]: 
    for fc in sim._fc(o):
        for kp in fc.keyframe_points: kp.interpolation='LINEAR' if 'hide' not in fc.data_path else 'CONSTANT'
# burst of loose feathers
fr=np.random.default_rng(12)
for k in range(26):
    v=VAR[int(fr.choice([0,1,2,3,13,14,8]))]; o=link(D.objects.new('Loose',v.data)); L=fr.uniform(.035,.085) if not v.name.startswith('fl') else .14; a=fr.uniform(0,6.28); p0=np.array([.10*np.cos(a),-.10,.10*np.sin(a)]); ve=np.array([np.cos(a)*fr.uniform(.5,2.6),fr.uniform(-1.2,1.9),np.sin(a)*fr.uniform(.4,2.2)+.5]); e0=fr.uniform(0,6.28,3); w=fr.normal(0,7,3)
    for f in range(HIT-1,F+2):
        t=ST[min(max(f,1),F)-1]; q=(1-math.exp(-4.5*t))/4.5; key(o,'location',f,tuple(p0+ve*q+np.array([.03*math.sin(9*t+k),0,-.9*max(0,t-.1)**1.3]))); key(o,'rotation_euler',f,tuple(e0+w*t)); s=L if f>=HIT else 0.0001; key(o,'scale',f,(s,s,s))
    for fc in sim._fc(o):
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
# distant bare tops outside
Bk=nt.bark_mat('Bark',.01,.05)
for seed,loc,h,r_ in((71,(-5.5,-15,-9.6),9.5,.3),(72,(6.0,-18,-10.5),10.5,.34),(79,(1.2,-26,-13.2),12,.4)): T=nt.Tree(seed,h,r_,levels=6,up=.13,wig=.34,spread=.95,kids=(2,5),minr=.003); o=nt.tube_mesh('DeadTree',T.limbs,Bk); o.location=loc
area((0,3.4,1.6),(0,0,0),2.2,13.); area((-2.4,2.2,.9),(0,0,0),.8,9.)
D0=3.95
def cam(f):
    u=max(0,f-HIT); sh=.016*math.exp(-u/5.)*(f>=HIT); return (sh*math.sin(u*2.3),D0-.05*(f/72),.0+sh*math.cos(u*2.9)),(sh*.6*math.sin(u*2.1),0,sh*.6*math.cos(u*2.6)),.25*sh*math.sin(u*1.7)
c=camera((0,D0,0),(0,0,0),27.5,fstop=2.8,focus=D0); key_cam(c,cam,F); save(4)
