from rt.core import *
def petal(rng,L,W,cup,curl,ruff,nu=26,nv=21,wilt=0.,tear=.0):
    """rose petal, base at origin growing +z, inner face -y..; returns verts (nu*nv,3), uv"""
    u=np.linspace(0,1,nu)[:,None]; v=np.linspace(-1,1,nv)[None,:]
    wid=W*np.sin(np.pi*np.clip(.06+.80*u**.85,0,1))**.75; notch=.05*L*np.exp(-(v/.22)**2)*u**6; edge=np.clip((np.maximum(np.abs(v)**2.4,u**3)-.35)/.65,0,1)
    x=v*wid*.5; z=u*L*(1-.16*np.abs(v)**2.2*u)-notch; y=-cup*L*((v**2)*.55*np.sin(np.pi*np.clip(u,0,1)*.9)+.35*np.sin(np.pi*u*.8)); s=rng.uniform(0,90); X,Z=np.broadcast_arrays(x,z)
    n1=fbm(np.stack([X/L*3.2+s,Z/L*3.2,0*X],-1),3,3); n2=fbm(np.stack([X/L*9+s,Z/L*7,0*X+3],-1),3,5); y=y+ruff*L*(n1*.32*edge+n2*.12*(edge+.25))
    # curl the rim outward (+y)
    th=curl*np.clip((u-.45)/.55,0,1)**1.6+wilt*u**1.4; th=np.broadcast_to(th,X.shape); dz=np.gradient(Z,axis=0); r=dz; yy=np.cumsum(np.sin(th)*r,0); zz=np.cumsum(np.cos(th)*r,0); P=np.stack([X,np.broadcast_to(y,X.shape)*np.cos(th)+yy,zz-np.broadcast_to(y,X.shape)*np.sin(th)],-1)
    return P.reshape(-1,3),np.stack(np.broadcast_arrays(v*.5+.5,u),-1).reshape(-1,2)
def redmat(name='RosePetal',fog=True,dry=.55,k=1.):
    def b(N):
        uv=N.sep(N.uv()); u=uv[1]; v=N.math('ABSOLUTE',N.mul(N.sub(uv[0],.5),2.)); r=N.attr('rnd'); p=N.obj(); n=N.noise(p,55,6,.65); vein=N.noise(N.comb(N.mul(uv[0],26),N.mul(u,1.6),N.mul(r,50)),1.4,4,.6)
        ed=N.math('MAXIMUM',N.math('POWER',v,5.),N.math('POWER',u,9.)); dr=N.math('MULTIPLY',N.mr(N.add(ed,N.mul(N.sub(n,.5),.9)),.34,.80,0,1,True),dry,clamp=True); sp=N.mr(N.noise(N.vm('ADD',p,(3,1,2)),38,5,.7),.60,.72,0,dry)
        base=N.mix(N.mr(u,0,.75,0,1),(.20*k,.0012,.003),(.40*k,.002,.005)); base=N.mix(N.mul(N.mr(vein,.45,.7,0,1),.45),base,(.22*k,.001,.002)); base=N.mix(dr,base,(.045,.004,.003)); base=N.mix(sp,base,(.07,.003,.003))
        h=N.add(N.mul(vein,.8),N.mul(n,.5)); nb=N.bump(h,.40,.0011); t=N.new('ShaderNodeBsdfTranslucent'); N.put(t.inputs[0],base); N.put(t.inputs[1],nb); return N.mixsh(.30,N.prin(base,.60,.18,normal=nb,sheen=.18,sheenr=.4),t.outputs[0])
    return material(name,b,red=True,fog=fog)
def rose(mat,rng,R=.034,wilt=1.,name='Rose',drop=None):
    """half-withered rose, centre at origin, opening +z. drop: index of the petal returned separately"""
    V=[];F=[];U=[];Rn=[];k=0; out=None; GA=2.39996; n=34; sep=None
    for i in range(n):
        t=i/(n-1); a=i*GA+rng.normal(0,.10); L=R*(.62+.62*t)*rng.uniform(.93,1.07); W=L*(1.02+.22*t); open_=np.radians(4+30*t**1.25+(0 if t<.55 else wilt*rng.uniform(0,1)**1.5*62*(t-.45)/.55)); curl=.30*t+.95*t*t*rng.uniform(.6,1.3); P,uv=petal(rng,L,W,.62*(1-.55*t),curl,.35+.75*t*wilt,wilt=.0)
        rb=R*(.015+.17*t); P[:,1]+=-.0*L; ca,sa=np.cos(open_),np.sin(open_); y=P[:,1]*ca+P[:,2]*sa; z=-P[:,1]*sa+P[:,2]*ca; y=y+rb; z=z-R*(.02+.28*t); x=P[:,0]; ca,sa=np.cos(a),np.sin(a); Q=np.stack([x*ca-y*sa,x*sa+y*ca,z],1); f=grid_faces(26,21)
        if drop is not None and i==drop: sep=(Q,f,uv); continue
        V.append(Q);F.append(f+k);U.append(uv);Rn.append(np.full(len(Q),rng.uniform())); k+=len(Q)
    o=mesh(name,np.vstack(V),np.vstack(F),mat,uv=np.vstack(U)); attr(o,'rnd',np.concatenate(Rn)); solid(o,.00032)
    return (o,sep) if drop is not None else o
def solid(o,t):
    m=o.modifiers.new('sol','SOLIDIFY'); m.thickness=t; m.offset=0; s=o.modifiers.new('sub','SUBSURF'); s.levels=1; s.render_levels=2
def sepals(mat,rng,R=.034,name='Calyx'):
    V=[];F=[];k=0
    A=np.linspace(0,2*np.pi,20,endpoint=False); pr=catmull(np.array([(.0035,-.030),(.0045,-.024),(.0095,-.0185),(.0115,-.0125),(.0085,-.006),(.004,-.003)]),16); V.append(np.vstack([np.stack([r*np.cos(A),r*np.sin(A),np.full(20,z)],1) for r,z in pr])*R/.034); F.append(grid_faces(16,20,wrapv=True)); k=320
    for i in range(5):
        a=i/5*2*np.pi+rng.normal(0,.1); L=R*rng.uniform(.75,1.05); u=np.linspace(0,1,14)[:,None]; v=np.linspace(-1,1,5)[None,:]; w=R*.22*np.sin(np.pi*np.clip(.12+.88*u,0,1))**.7*(1-u*.35); bend=np.radians(60)+u*rng.uniform(1.,2.2); r=np.cumsum(np.sin(bend)*L/13,0)+R*.24; z=np.cumsum(np.cos(bend)*L/13,0)-R*.42; x=v*w; r,z,x=np.broadcast_arrays(r-.0*v,z+.10*w*np.abs(v),x); ca,sa=np.cos(a),np.sin(a); V.append(np.stack([x*ca-r*sa,x*sa+r*ca,z],-1).reshape(-1,3)); F.append(grid_faces(14,5)+k); k+=70
    o=mesh(name,np.vstack(V),np.vstack(F),mat); m=o.modifiers.new('sol','SOLIDIFY'); m.thickness=.0006; m.offset=0; s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=1; return o
_dh=None
def deadhead(p,rng,R):
    global _dh
    if _dh is None: _dh=material('DeadPetal',lambda N:N.prin(N.add(.03,N.mul(N.noise(N.obj(),60,4),.14)),.75,.2))
    V=[];F=[];k=0
    for i in range(12):
        t=i/11; L=R*(.7+.5*t); P,uv=petal(rng,L,L,.6,.3*t,1.1,nu=9,nv=7); op=.12+.45*t; a=i*2.4; y=P[:,1]*np.cos(op)+P[:,2]*np.sin(op)+R*.1*t; z=-P[:,1]*np.sin(op)+P[:,2]*np.cos(op); V.append(np.stack([P[:,0]*np.cos(a)-y*np.sin(a),P[:,0]*np.sin(a)+y*np.cos(a),z],1)); F.append(grid_faces(9,7)+k); k+=63
    o=mesh('DeadHead',np.vstack(V),np.vstack(F),_dh); o.location=p; o.rotation_euler=(rng.uniform(.5,1.4),rng.normal(0,.5),rng.uniform(0,6)); return o
