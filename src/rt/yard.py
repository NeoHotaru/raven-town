from rt.core import *
from rt import nature as nt, arch, church, tomb
def earth_mat():
    def earth(N): p=N.pos(); a=N.attr('path'); n=N.noise(p,2.5,6,.6); n2=N.noise(p,20,5,.65); n3=N.voro(p,42,'F1'); w=N.mul(N.mr(n,.46,.6,0,1),a); c=N.mixf(w,N.mixf(a,.018,N.add(.030,N.mul(n2,.060))),.014); return N.prin(c,N.mixf(w,.8,.22),.5,normal=N.bump(N.add(N.add(N.mul(n,.5),N.mul(n2,.5)),N.mul(n3,-.25)),.85,.03))
    return material('Earth',earth)
def ground(hf,bare,box,res,far=True):
    M=earth_mat(); g=nt.terrain('Yard',hf,*box,res,M); v=co(g); attr(g,'path',bare(v[:,0],v[:,1]))
    if far: g=nt.terrain('Far',lambda x,y:hf(x,y)-.09,-110,110,box[3]-.6,150,2.,M)
def clods(rng,hf,bare,box,n,mat,smin=.008,smax=.05):
    import bmesh
    V=[]
    for i in range(6):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); me=D.meshes.new('cl'); bm.to_mesh(me); bm.free(); o=link(D.objects.new('cl',me)); v=co(o); v=v*(1+.5*fbm(v*1.3+i*7,4,i))[:,None]*np.array([1,.85,.7]); setco(o,v); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mat); V.append(o)
    x=rng.uniform(box[0],box[1],n); y=rng.uniform(box[2],box[3],n); k=rng.uniform(size=n)<bare(x,y); x=x[k];y=y[k]; s=rng.lognormal(math.log(smin*1.8),.55,len(x)).clip(smin*.5,smax); scatter('Clods',V,np.c_[x,y,hf(x,y)+s*.15],rng.uniform(0,6.28,(len(x),3)),s,rng.integers(0,6,len(x)))
def grass(rng,CAM,tgt,hfov,hf,mask,rmax=50,d=85,r0=6,tall=.40,short=.18,hgt=None,wilt=.5,lo=.020,hi=.17,rmin=.8,sway=(.12,.45,.4),cams=None):
    G=nt.grass_mat('Grass',lo,hi,.55,.35); Q=np.vstack([nt.field(rng,c,tgt,hfov,rmax,d,r0,1.35,rmin=rmin,mask=mask) for c in (cams or [CAM])]); n=len(Q); pat=fbm(P3(Q[:,0]*.45,Q[:,1]*.45),3,20); kind=np.where(rng.uniform(size=n)<.60-pat*.7,1,0); idx=np.where(kind==0,rng.integers(0,7,n),rng.integers(7,13,n)); far=np.clip(Q[:,2]/8,1,3.); sc=np.c_[far,far,np.minimum(far,1.2)]*rng.uniform(.65,1.2,n)[:,None]
    if hgt is not None: sc*=hgt(Q[:,0],Q[:,1])[:,None]
    scatter('Grass',nt.tufts('tall',G,7,1,n=26,h=tall,spread=.075,bend=1.1,w=.0048,wilt=wilt)+nt.tufts('short',G,6,2,n=32,h=short,spread=.08,bend=1.2,w=.0050),np.c_[Q[:,:2],hf(Q[:,0],Q[:,1])],np.c_[rng.normal(0,.1,(n,2)),rng.uniform(0,6.28,n)],sc,idx,sway=sway); print('grass',n)
def graves(rng,hf,N_,xr,yr,ok,sc=(.85,1.2),mind=1.4,vox=.014):
    HS=arch.stone('HeadStone',.045,.25,2.2,moss=.6,inst=True,pos=False); P=[];R=[];S=[]
    for k in range(N_):
        x=rng.uniform(*xr);y=rng.uniform(*yr)
        if not ok(x,y) or any(np.hypot(x-q[0],y-q[1])<mind for q in P): continue
        P.append((x,y,float(hf(np.array(x),np.array(y)))-.04)); R.append((rng.normal(0,.085),rng.normal(0,.085),rng.normal(0,.16))); S.append(rng.uniform(*sc))
    V=church.headstones(HS,vox=vox); scatter('Graves',V,P,R,S,rng.integers(0,len(V),len(P))); print('graves',len(P)); return np.array(P)
def deadtrees(hf,L,col=.06,levels=6):
    Bk=nt.bark_mat('Bark',.008,col)
    for seed,loc,h,r in L:
        T=nt.Tree(seed,h,r,levels=levels,up=.13,wig=.34,spread=.95,kids=(2,5),minr=.003); o=nt.tube_mesh('DeadTree',T.limbs,Bk); o.location=(*loc,float(hf(np.array(float(loc[0])),np.array(float(loc[1]))))-.2)
def leaves(rng,hf,box,n,mask=None,size=(.018,.042)):
    """dead leaves on the ground"""
    M=material('DeadLeaf',lambda N:(lambda n:N.prin(N.add(.03,N.mul(n,.16)),.7,.3,normal=N.bump(n,.4,.004)))(N.add(N.mul(N.rnd(),.6),N.mul(N.noise(N.obj(),6,3),.4)))); V=[]
    for i in range(5):
        r=np.random.default_rng(i+60); U=np.linspace(0,1,9); S=np.linspace(-1,1,5); v=[]
        for u in U:
            hw=.34*np.sin(np.pi*u**.8)**.8*(1+.12*r.normal())
            for s in S: v.append((u-.5,s*hw,.16*abs(s)*hw*2+.18*np.sin(u*2.6+i)*.6-.10*u+.03*r.normal()))
        v=np.array(v); v[:,2]-=v[:,2].min()+.03; V.append(mesh(f'leaf{i}',v,grid_faces(9,5),M))
    x=rng.uniform(box[0],box[1],n);y=rng.uniform(box[2],box[3],n)
    if mask is not None: k=rng.uniform(size=n)<mask(x,y); x=x[k];y=y[k]
    n=len(x); scatter('DeadLeaves',V,np.c_[x,y,hf(x,y)+.003],np.c_[rng.normal(0,.17,(n,2)),rng.uniform(0,6.28,n)],rng.uniform(*size,n)*2,rng.integers(0,5,n))
