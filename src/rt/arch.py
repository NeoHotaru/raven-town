from rt.core import *
from rt import nature as nt
class Batch:
    """collect many small solids into one mesh with a per-vertex uv (along, around) and random"""
    def __init__(s): s.V=[];s.F=[];s.U=[];s.R=[];s.n=0
    def add(s,V,F,U=None,r=0):
        V=np.asarray(V,float); s.V.append(V); s.F+= [tuple(int(i)+s.n for i in f) for f in F]; s.U.append(np.zeros((len(V),2)) if U is None else np.asarray(U,float)); s.R.append(np.full(len(V),r)); s.n+=len(V)
    def beam(s,a,b,w,d,up=(0,-1,0),rng=None,seg=None,wob=.012,ch=.16,bow=0.,taper=1.):
        """timber from a to b; w across, d along 'up' (outward normal); chamfered, hand-hewn wobble"""
        rng=rng or np.random.default_rng(int(abs(a[0]*131+a[2]*717+b[0]*37+b[2]*91+a[1]*11)*10)%99991)
        a=np.array(a,float);b=np.array(b,float); L=np.linalg.norm(b-a); t=(b-a)/L; n=np.array(up,float); n-=t*(n@t); n/=np.linalg.norm(n); c=np.cross(t,n); seg=seg or max(2,int(L/.16)); sd=rng.uniform(0,900)
        ce=ch*min(w,d); pr=[(-w/2+ce,-d/2),(w/2-ce,-d/2),(w/2,-d/2+ce),(w/2,d/2-ce),(w/2-ce,d/2),(-w/2+ce,d/2),(-w/2,d/2-ce),(-w/2,-d/2+ce)]; V=[];U=[]
        T=np.linspace(0,1,seg+1)
        for i,q in enumerate(T):
            ctr=a+(b-a)*q+c*(bow*np.sin(np.pi*q)+wob*1.2*vnoise(np.array([sd,q*L*.9,0.])))+n*wob*.5*vnoise(np.array([sd+9,q*L*1.1,0.])); k=1+(taper-1)*q
            for j,(x,y) in enumerate(pr):
                ww=1+wob*4*vnoise(np.array([sd+j*3.1,q*L*3.,1.])); V.append(ctr+c*x*ww*k+n*y*ww*k); U.append((q*L+sd,j/8.))
        F=[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(seg) for j in range(8)]+[tuple(range(7,-1,-1)),tuple(seg*8+j for j in range(8))]
        s.add(V,F,U,rng.uniform())
    def box(s,c,h,rot=0.,r=0,tilt=(0,0),ch=.0):
        x,y,z=h; V=np.array([(sx*x,sy*y,sz*z) for sz in(-1,1) for sy in(-1,1) for sx in(-1,1)],float); R=np.array(Euler((tilt[0],tilt[1],rot)).to_matrix()); V=V@R.T+np.array(c); s.add(V,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],None,r)
    def build(s,name,mat,smooth_=False,bevel=None):
        if not s.V: return None
        o=mesh(name,np.vstack(s.V),s.F,mat,smooth=smooth_); U=np.vstack(s.U); l=o.data.uv_layers.new(name='UVMap'); idx=np.zeros(len(o.data.loops),dtype=np.int32); o.data.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',U[idx].astype(np.float32).ravel()); attr(o,'rnd',np.concatenate(s.R))
        if bevel: m=o.modifiers.new('b','BEVEL'); m.width=bevel; m.segments=2; m.limit_method='ANGLE'
        return o
def stone_block(rng,w,h,d,rough=.02,seg=4):
    """rounded, chipped ashlar block centred at 0, front -y"""
    n=seg+2; import bmesh; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=seg,use_grid_fill=True); me=D.meshes.new('sb'); bm.to_mesh(me); bm.free(); o=D.objects.new('sb',me); link(o); v=co(o)*2
    r=.14; q=np.sign(v)*np.minimum(np.abs(v),1-r); dl=v-q; ln=np.linalg.norm(dl,axis=1)[:,None]; v=q+np.where(ln>1e-6,dl/np.maximum(ln,1e-6)*r*np.minimum(1,ln/r*1.2),0)
    v=v*np.array([w,d,h])/2; s0=rng.uniform(0,99); v+=rough*np.stack([fbm(v*5+s0+i*31,3) for i in range(3)],1); setco(o,v); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return o
# ---------------------------------------------------------------- materials
def wood(name='Timber',lo=.018,hi=.10,rough=.75,fog=True,scale=1.,grey=.0):
    def b(N):
        uv=N.sep(N.uv()); r=N.attr('rnd'); o=N.obj(); p=N.comb(N.mul(uv[0],2.2*scale),N.mul(uv[1],9.),N.mul(r,37)); g=N.noise(p,3.5,6,.62,.6); g2=N.noise(N.comb(N.mul(uv[0],1.2*scale),N.mul(uv[1],26.),N.mul(r,11)),2.5,4,.6); ck=N.ramp(g2,[(.36,0),(.47,1)]); m=N.noise(o,1.7,4,.6)
        c=N.mixf(N.mul(g,ck),lo,N.mul(hi,N.add(.65,N.mul(r,.7)))); c=N.add(c,N.mul(N.mr(m,.5,.8,0,1),grey)); h=N.add(N.mul(g,.5),N.mul(ck,.6)); return N.prin(c,rough,.3,normal=N.bump(h,.8,.012))
    return material(name,b,fog=fog)
def plaster(name='Plaster',lo=.20,hi=.52,fog=True):
    def b(N):
        p=N.pos(); n=N.noise(p,.9,6,.62); n2=N.noise(p,7,6,.65); st=N.noise(N.mapping(p,scale=(3.5,3.5,.45)),1.4,5,.6); z=N.sep(p)[2]; cr=N.voro(N.vm('ADD',p,N.vm('SCALE',N.noise(p,3,4,color=True),scale=.5)),1.6,'DISTANCE_TO_EDGE'); crk=N.ramp(cr,[(0,0),(.012,1)])
        c=N.mixf(N.math('MULTIPLY',N.mr(n,.3,.7,0,1),N.mr(st,.3,.65,.25,1),clamp=True),lo,hi); c=N.mul(c,N.mixf(crk,.45,1.)); c=N.mul(c,N.mr(z,.1,1.2,.55,1.)); h=N.add(N.add(N.mul(n2,.5),N.mul(n,1.2)),N.mul(crk,.5)); return N.prin(c,.92,.15,normal=N.bump(h,.55,.03))
    return material(name,b,fog=fog)
def stone(name='StoneW',lo=.05,hi=.30,scale=1.,moss=.5,rough=.85,fog=True,pos=True,bump=.7,inst=False):
    def b(N):
        p=N.pos() if pos else N.obj(); r=N.rnd() if inst else N.attr('rnd'); n=N.noise(p,2.2*scale,7,.62); n2=N.noise(p,14*scale,6,.7); n3=N.noise(p,60*scale,3,.6); st=N.noise(N.mapping(p,scale=(3*scale,3*scale,.35*scale)),1.5,5,.62)
        c=N.mixf(N.mr(N.add(N.mul(n,.6),N.mul(n2,.4)),.32,.68,0,1),lo,hi); c=N.mul(c,N.add(.72,N.mul(r,.55))); c=N.mul(c,N.mr(st,.35,.62,.38,1.)); li=N.mr(N.noise(p,5*scale,5,.7,.5),.60,.70,0,moss); c=N.mixf(li,c,N.mul(hi,1.45)); dk=N.mr(N.noise(p,3.1*scale,5,.65),.60,.74,0,moss); c=N.mixf(dk,c,lo)
        pit=N.voro(p,38*scale,'F1'); h=N.add(N.add(N.mul(n2,.8),N.mul(n3,.25)),N.mul(N.mr(pit,0,.35,0,1),.2)); return N.prin(c,rough,.3,normal=N.bump(h,bump,.02/scale))
    return material(name,b,fog=fog)
def glass(name='Pane',rough=.03,refl=.10,tint=.9,fog=True,wob=.05):
    def b(N):
        nr=N.bump(N.noise(N.pos(),5,3),wob,.05); fr=N.new('ShaderNodeFresnel'); N.put(fr.inputs['IOR'],1.45); N.put(fr.inputs['Normal'],nr); g=N.new('ShaderNodeBsdfGlossy'); N.put(g.inputs['Roughness'],rough); N.put(g.inputs['Normal'],nr); t=N.new('ShaderNodeBsdfTransparent'); d=N.mr(N.noise(N.pos(),4,5,.7),.35,.8,tint,tint*.55); N.put(t.inputs[0],d)
        return N.mixsh(N.math('ADD',fr.outputs[0],refl,clamp=True),t.outputs[0],g.outputs[0])
    return material(name,b,fog=fog)
def leaded(B_lead,G,x0,x1,z0,z1,y,cell=.13,rng=None,broken=0,diamond=True,out=-1):
    """diamond lattice window pane quads + lead cames in an axis aligned opening on plane y"""
    rng=rng or np.random.default_rng(1); w=cell*.8;h=cell; 
    from mathutils.geometry import intersect_line_line_2d
    def clip(poly):
        for ax,lim,sg in((0,x0,1),(0,x1,-1),(1,z0,1),(1,z1,-1)):
            r=[]; 
            for i in range(len(poly)):
                p,q=poly[i],poly[(i+1)%len(poly)]; ip=(p[ax]-lim)*sg>=0; iq=(q[ax]-lim)*sg>=0
                if ip: r.append(p)
                if ip!=iq: t=(lim-p[ax])/(q[ax]-p[ax]); r.append([p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t])
            poly=r
            if len(poly)<3: return []
        return poly
    nx=int((x1-x0)/w)+3; nz=int((z1-z0)/h)+3; cx,cz=(x0+x1)/2,(z0+z1)/2
    for i in range(-nx,nx+1):
        for j in range(-nz,nz+1):
            if diamond:
                if (i+j)%2: continue
                c=[cx+i*w/1.,cz+j*h/1.]; poly=[[c[0]-w,c[1]],[c[0],c[1]-h],[c[0]+w,c[1]],[c[0],c[1]+h]]; poly=[[c[0]+(p[0]-c[0])*1.0/1.,c[1]+(p[1]-c[1])] for p in poly]; poly=[[c[0]+(p[0]-c[0])*.5*1.0*2/2*1.0,p[1]] if False else p for p in poly]
            else: c=[cx+(i+.5)*w,cz+(j+.5)*h]; poly=[[c[0]-w/2,c[1]-h/2],[c[0]+w/2,c[1]-h/2],[c[0]+w/2,c[1]+h/2],[c[0]-w/2,c[1]+h/2]]
            poly=clip(poly)
            if len(poly)<3 or rng.uniform()<broken: continue
            t=rng.normal(0,.006,2); G.add([(p[0],y+(p[0]-c[0])*t[0]*6+(p[1]-c[1])*t[1]*6,p[1]) for p in poly],[tuple(range(len(poly)))],None,rng.uniform())
            for a,b in zip(poly,poly[1:]+poly[:1]):
                if np.hypot(a[0]-b[0],a[1]-b[1])>.01 and (a[0]<b[0] or (a[0]==b[0] and a[1]<b[1])): B_lead.beam((a[0],y,a[1]),(b[0],y,b[1]),.008,.010,(0,-1,0),rng,1,.0)

# ---------------------------------------------------------------- gothic bits
def pointed(w,hs,n=14,k=1.0):
    """pointed-arch outline from left foot to right foot: (x,z), w half width, hs spring height; k radius factor (1=equilateral)"""
    R=2*w*k; cx=R-w; a1=np.arccos(cx/R); T=np.linspace(0,a1,n); L=[(cx-R*np.cos(t),hs+R*np.sin(t)) for t in T]; return np.array([(-w,0.)]+[(-w,hs*q) for q in np.linspace(.2,.98,5)]+L+[(-x,z) for x,z in L[::-1][1:]]+[(w,hs*q) for q in np.linspace(.98,.2,5)]+[(w,0.)])
def inside(poly,x,z):
    c=np.zeros(np.shape(x),bool); n=len(poly)
    for i in range(n):
        (x1,z1),(x2,z2)=poly[i],poly[(i+1)%n]; m=((z1>z)!=(z2>z)); c^=m&(x<(x2-x1)*(z-z1)/(z2-z1+1e-12)+x1)
    return c
def offset(poly,d):
    p=np.asarray(poly,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; return p+d*np.stack([-t[:,1],t[:,0]],1)
def moulding(B,poly,prof,place,close=False,r=.5):
    """prof: list of (outward offset, depth y). place(x,y,z)->world"""
    V=[]; 
    for (o,y) in prof:
        q=offset(poly,o); V+= [place(x,y,z) for x,z in q]
    n=len(poly); m=len(prof); F=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(m-1) for j in range(n if close else n-1)]; B.add(V,F,None,r)
class Masonry:
    """coursed ashlar as instances on planar walls, with holes"""
    def __init__(s,rng,cw=.46,ch=.26): s.rng=rng; s.P=[];s.R=[];s.S=[]; s.cw=cw; s.ch=ch
    def wall(s,o,u,L,H,holes=(),top=None,z0=0.,batter=0.):
        """o origin (x,y,z), u unit horizontal dir, outward normal = u x z. holes: list of polys in (along,z). top(a)->max z"""
        rng=s.rng; o=np.array(o,float); u=np.array(u,float); nr=np.cross(u,[0,0,1]); yaw=np.arctan2(u[1],u[0]); z=z0; k=0
        while z<H:
            h=s.ch*rng.uniform(.82,1.15); a=-(s.cw*.5 if k%2 else 0)
            while a<L:
                w=s.cw*rng.uniform(.7,1.35); a0,a1=max(a,0),min(a+w,L); a+=w
                if a1-a0<.07: continue
                c=(a0+a1)/2; zc=z+h/2
                if top is not None and zc+h*.35>top(c): continue
                if any(inside(q,np.array(c),np.array(zc)) for q in holes): continue
                if any(inside(q,np.array(a0+.02),np.array(zc)) or inside(q,np.array(a1-.02),np.array(zc)) for q in holes): 
                    w2=(a1-a0)*.55; c=a0+w2/2 if inside(holes[0],np.array(a1-.02),np.array(zc)) else a1-w2/2; a0,a1=c-w2/2,c+w2/2
                s.P.append(o+u*c+np.array([0,0,zc])+nr*rng.normal(0,.007)); s.R.append((rng.normal(0,.008),rng.normal(0,.008),yaw+rng.normal(0,.008))); s.S.append(((a1-a0)*.985,.30,h*.97))
            z+=h; k+=1
    def emit(s,name,mat,col=None):
        V=[stone_block(s.rng,1,1,1,.032,4) for _ in range(10)]
        for o in V: o.data.materials.append(mat)
        return scatter(name,V,np.array(s.P),np.array(s.R),np.array(s.S),s.rng.integers(0,10,len(s.P)))
def slates(rng,P0,U,N_,L,slope_len,mat_objs,w=.26,ex=.20,width=None,holes=.015):
    """rows of slates on a roof plane: P0 eave origin, U along eave, N_ outward normal; width(t)->(a0,a1) span fraction. returns lists"""
    U=np.array(U,float);N_=np.array(N_,float); D_=np.cross(N_,U); 
    if D_[2]<0: D_=-D_
    P=[];R=[];S=[]; n=int(slope_len/ex)
    for i in range(n+1):
        t=i/n; a0,a1=(0,L) if width is None else width(t); x=a0+(w*.5 if i%2 else 0)*1.
        while x<a1:
            if rng.uniform()>holes:
                M=np.stack([U,D_,N_],1); e=Matrix(M).to_euler(); P.append(np.array(P0)+U*x+D_*(i*ex)+N_*(.02+rng.uniform(0,.012))); q=Matrix(M)@Euler((rng.normal(.055,.02),rng.normal(0,.015),rng.normal(0,.03))).to_matrix(); R.append(tuple(q.to_euler())); S.append((w*rng.uniform(.88,1.02),ex*1.75*rng.uniform(.95,1.1),1.))
            x+=w
    return P,R,S
def slate_variants(mat,n=6):
    out=[]
    for i in range(n):
        r=np.random.default_rng(i+40); k=7; xs=np.linspace(-.5,.5,k); bot=-.5+.035*np.abs(r.normal(size=k))+.05*np.maximum(0,np.abs(xs)*2-.8); V=[(x,b,.016) for x,b in zip(xs,bot)]+[(x,.0,.012+.006*r.normal()) for x in xs]+[(x,.5,.004) for x in xs]+[(x,b,.0) for x,b in zip(xs,bot)]; F=[tuple(int(q) for q in f[::-1]) for f in grid_faces(3,k)]+[(j,j+1,3*k+j+1,3*k+j) for j in range(k-1)]+[(0,3*k,k),(k-1,2*k-1,4*k-1)]; out.append(mesh(f'slate{i}',V,F,mat,smooth=False))
    return out
def mistcard(name,c,w,h,col=.5,dens=.6,scale=1.2,speed=(.04,.0),seed=0.,face=None,soft=.35):
    def b(N):
        uv=N.uv(); u=N.sep(uv); t=N.time(); p=N.comb(N.add(N.mul(u[0],w/h*scale),N.mul(t,-speed[0])),N.add(N.mul(u[1],scale),N.mul(t,-speed[1])),N.add(seed,N.mul(t,.02))); n=N.noise(p,1.6,7,.58,.5); ed=N.mul(N.mul(N.mr(u[0],0,soft,0,1,True),N.mr(u[0],1,1-soft,0,1,True)),N.mul(N.mr(u[1],0,soft,0,1,True),N.mr(u[1],1,1-soft,0,1,True))); return N.mixsh(N.mul(N.mul(ed,N.mr(n,.34,.72,0,1)),dens),N.new('ShaderNodeBsdfTransparent').outputs[0],N.emit(col,1))
    o=mesh(name,[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],material(name,b,fog=False),uv=[(0,0),(1,0),(1,1),(0,1)]); o.location=c
    if face is not None: o.rotation_euler=(0,0,math.atan2(face[1]-c[1],face[0]-c[0])+math.pi/2)
    for a in('visible_shadow','visible_diffuse','visible_glossy'): setattr(o,a,False)
    return o
