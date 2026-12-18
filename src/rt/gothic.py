"""velvet mantle with a goldwork border, needle-lace ruff, pearl band, centre-parted hair with loose curls"""
from rt.core import *
from rt import mp,hair,garment as g
nz=g.nz
def velvet(name='Velvet',c=(.0080,.0074,.0082),fog=True,border=True,tile=(.42,.078),crush=1.):
    """crushed silk velvet; the pile direction wanders, so light pools in patches. embroidery in the first 78 mm of cuv.y"""
    def b(N):
        p=N.attr('cuv','Vector'); s=N.sep(p); big=N.noise(p,9,4,.6); mid=N.noise(N.vm('ADD',p,N.vm('SCALE',N.noise(p,24,3,color=True),scale=.05)),74,5,.62,.5); fine=N.noise(p,900,3,.6); t=np.array(c)
        nap=N.mr(mid,.36,.66,0,1,True); col=N.mix(nap,tuple(t*.75),tuple(t*1.35)); h=N.add(N.mul(mid,1.5*crush),N.mul(fine,.10)); nb=N.bump(h,.42,.0022); sh=N.add(.48,N.mul(nap,.34)); v=N.prin(col,N.mixf(nap,.82,.55),.22,normal=nb,sheen=sh,sheenr=N.mixf(nap,.46,.26))
        if not border: return v
        ti=N.new('ShaderNodeTexImage',interpolation='Cubic',extension='REPEAT'); ti.image=D.images.load(ROOT+'/assets/tex/scroll.png',check_existing=True); ti.image.colorspace_settings.name='Non-Color'; N.put(ti.inputs[0],N.comb(N.div(s[0],tile[0]),N.div(s[1],tile[1]),0)); wr=N.noise(p,60,4,.65); m=N.mul(N.mr(ti.outputs[0],.16,.42,0,1,True),N.mr(s[1],tile[1]-.0002,tile[1],1,0)); m=N.mul(N.mul(m,N.mr(wr,.30,.44,.35,1)),N.mixf(N.math('MINIMUM',s[2],1.),1.,.42)); hg=N.mul(ti.outputs[0],N.mr(s[1],tile[1]-.0002,tile[1],1,0)); gb=N.bump(hg,.9,.0011,nb); tw=N.noise(p,2600,2); gold=N.mix(N.mr(N.noise(p,150,3),.35,.7,0,1),(.74,.55,.30),(.34,.24,.12)); e=N.prin(gold,N.mr(tw,.3,.7,.30,.52),.5,normal=gb,metal=.85)
        return N.mixsh(m,v,e)
    return material(name,b,fog=fog)
def lacemat(name='NeedleLace',c=(.62,.585,.53),fog=True,cell=.0030,h=.055,thread=.115,dens=1.):
    """needle lace: a web of buttonhole thread with denser motifs and a scalloped, picoted edge. uv in metres (u along, v root->edge)"""
    def b(N):
        uv=N.uv(); s=N.sep(uv); q=N.vm('ADD',uv,N.vm('SCALE',N.vm('SUBTRACT',N.noise(uv,420,2,color=True),(.5,.5,.5)),scale=.0011)); d1=N.voro(q,1/cell,'DISTANCE_TO_EDGE',rand=.85); d2=N.voro(N.vm('ADD',q,(.37,.11,0)),1/(cell*2.7),'DISTANCE_TO_EDGE',rand=.55); mot=N.voro(N.vm('ADD',uv,(.1,.2,0)),1/.0125,'F1',rand=.35); mo=N.mr(mot,.30,.40,1,0,True); fl=N.voro(N.vm('ADD',q,(.7,.3,0)),1/(cell*.62),'DISTANCE_TO_EDGE',rand=.9)
        t1=N.mr(d1,thread*.75,thread*1.25,1,0,True); t2=N.mr(d2,.050,.075,1,0,True); t3=N.mul(mo,N.mr(fl,.12,.19,1,0,True)); rim=N.mr(N.math('ABSOLUTE',N.sub(mot,.40)),.018,.034,1,0,True); sc=N.math('ABSOLUTE',N.math('SINE',N.mul(s[0],math.pi/.0115))); edge=N.sub(h,N.mul(N.sub(1,sc),.0042)); e1=N.mr(N.math('ABSOLUTE',N.sub(s[1],N.sub(edge,.0011))),.0007,.0011,1,0,True); inside=N.mr(N.sub(edge,s[1]),0,.0003,0,1)
        a=N.math('MAXIMUM',N.math('MAXIMUM',N.math('MAXIMUM',t1,t2),N.math('MAXIMUM',t3,rim)),e1); hd=N.mr(s[1],.0016,.0022,1,0); a=N.mul(N.math('MAXIMUM',a,hd),inside); tw=N.noise(uv,2400,2); hh=N.add(N.math('POWER',a,.6),N.mul(tw,.5)); t=np.array(c); col=N.mix(N.mr(N.noise(uv,60,4),.35,.7,0,1),tuple(t*.70),tuple(t)); tr=N.new('ShaderNodeBsdfTranslucent'); N.put(tr.inputs[0],col); sh=N.mixsh(.28,N.prin(col,.80,.25,normal=N.bump(hh,.8,.0005),sheen=.3,sheenr=.5),tr.outputs[0]); return N.mixsh(N.math('GREATER_THAN',a,.45),N.new('ShaderNodeBsdfTransparent').outputs[0],sh)
    return material(name,b,fog=fog)
def ruff(path,nrm,up,h,mat,name,wave=.030,amp=.0115,lean=.55,droop=0.,m=14,seed=0,closed=True,rng=None):
    """gathered lace standing from a closed neck curve: irregular, half collapsed flutes. uv in metres of real cloth length"""
    P=np.vstack([path,path[:1]]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(L[-1]/.0011); s=np.linspace(0,L[-1],n,endpoint=False); f=lambda A:np.stack([np.interp(s,L,np.r_[A[:,i],A[:1,i]]) for i in range(3)],1); p,q,u=f(path),nz(f(nrm)),nz(f(up)); t=nz(np.roll(p,-1,0)-np.roll(p,1,0)); an=s/L[-1]*2*math.pi; c=np.c_[np.cos(an)*2.2,np.sin(an)*2.2,0*an+seed]; ph=s/wave*2*math.pi; k=round(L[-1]/wave); ph=an*k+1.5*vnoise(c*2.1)+.8*vnoise(c*4.7+3); am=amp*(.80+.55*vnoise(c*3.1+9)); V=[]
    for j in range(m):
        a=j/(m-1); e=smooth(0,.55,a); ln=lean*(a**1.4)+.16*vnoise(c*1.7+5)*a; hh=h*(1+.10*vnoise(c*2.6+1)); r=am*(.18+.95*a**.85); w=np.sin(ph+.35*a*vnoise(c*5+2)*2); V.append(p+u*(hh*(a*np.cos(ln)-droop*a*a))[:,None]+q*(hh*a*np.sin(ln)*.95+w*r+.0012*fbm(np.c_[c*9][:,:3]+a*3,2,4))[:,None]+t*(np.sin(2*ph+.6)*r*.42)[:,None])
    V=np.stack(V); mid=V[int(m*.6)]; du=np.linalg.norm(np.roll(mid,-1,0)-mid,axis=1); U=np.r_[0,np.cumsum(du)][:-1]; dv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V,axis=0),axis=2).mean(1))]; dv*=h/dv[-1]; uv=np.stack([np.broadcast_to(U[None],(m,n)),np.broadcast_to(dv[:,None],(m,n))],-1).reshape(-1,2); o=mesh(name,V.reshape(-1,3),grid_faces(m,n,wrapv=True),mat,uv=uv); md=o.modifiers.new('s','SUBSURF'); md.levels=0; md.render_levels=1; return o
def spheres(C,R,mat,name,sub=3):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.); v=np.array([x.co[:] for x in bm.verts]); f=np.array([[x.index for x in q.verts] for q in bm.faces]); bm.free(); C=np.asarray(C); R=np.asarray(R); V=(v[None]*R[:,None,None]+C[:,None]).reshape(-1,3); F=(f[None]+np.arange(len(C))[:,None,None]*len(v)).reshape(-1,3); return mesh(name,V,F,mat)
def pearl(fog=True): return material('Pearl',lambda N:N.prin(N.mix(N.mr(N.noise(N.obj(),140,3),.35,.7,0,1),(.66,.62,.56),(.50,.47,.43)),.26,.55,sss=.35,sssr=(.002,.0016,.0012),coat=.7,coatr=.09,normal=N.bump(N.noise(N.obj(),700,3),.06,.0003)),fog=fog)
def oldgold(fog=True): return material('OldGold',lambda N:(lambda o:N.prin(N.mix(N.mr(N.noise(o,260,5,.7),.40,.62,0,1),(.40,.29,.15),(.045,.032,.02)),N.mr(N.noise(o,300,3),.3,.7,.24,.50),.5,metal=.95,normal=N.bump(N.add(N.voro(o,700,'DISTANCE_TO_EDGE'),N.noise(o,500,4)),.7,.0008)))(N.obj()),fog=fog)
def bandpath(sf,X,c0,tilt,off,n=110,lim=1.62):
    """curve over the head. c0 centre in rest space, tilt: how far the plane leans back (rad)"""
    Rm=X[:3,:3]; o=Rm@c0+X[:3,3]; a=np.linspace(-lim,lim,n); d=np.sin(a)[:,None]*Rm[:,0]+np.cos(a)[:,None]*(Rm@np.array([0,math.sin(tilt),math.cos(tilt)])); p=o+d*.15
    for _ in range(14): s,nr,_i=sf.sd(p); p=p-d*((s-off)/np.maximum((d*nr).sum(1),.35))[:,None]
    for _ in range(5): p[1:-1]=.5*p[1:-1]+.25*(p[:-2]+p[2:])
    _,nr,_i=sf.sd(p); return p,nr,a
def headband(sf,X,c0,tilt,off,rng,gold,prl):
    p,n,a=bandpath(sf,X,c0,tilt,off); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; T=nz(np.gradient(p,axis=0)); B=np.cross(T,n); B=nz(B); n=nz(np.cross(B,T)); V=[]
    for x,y in((-1,-.2),(-.85,.7),(-.5,1.),(0,.75),(.5,1.),(.85,.7),(1,-.2)): V.append(p+B*(x*.0052)+n*(y*.0016))
    out=[mesh('BandGold',np.vstack(V),grid_faces(7,len(p)),gold)]; out[0].modifiers.new('s','SUBSURF').render_levels=2; at=lambda A,s:np.array([np.interp(s,L,A[:,i]) for i in range(3)]); P=[];R=[];G=[];GR=[]; st=.0165; k=int(L[-1]/st); s0=(L[-1]-k*st)/2
    for i in range(k+1):
        s=s0+i*st; q=at(p,s)+at(n,s)*.0040; big=i%2==0; r=.0046 if big else .0030; P.append(q+rng.normal(0,.00015,3)); R.append(r*rng.uniform(.95,1.05)); t,b,m=at(T,s),at(B,s),at(n,s); w=r+.0011
        for j in range(12 if big else 9): an=j/(12 if big else 9)*2*math.pi; G.append(q+(t*math.cos(an)+b*math.sin(an))*w-m*.0016); GR.append(.00085)
        if i<k:
            for o in(-1,1): q2=at(p,s+st/2)+at(n,s+st/2)*.0022+at(B,s+st/2)*o*.0030; P.append(q2); R.append(.0014)
    for s in np.arange(0,L[-1],.0016):
        for o in(-1,1): G.append(at(p,s)+at(n,s)*.0012+at(B,s)*o*.0055); GR.append(.00068)
    out+=[spheres(P,R,prl,'Pearls'),spheres(G,GR,gold,'Granules',2)]; return out,(p,n,a)
def mantle(K,body,V0,F0,X,top,yaw,mat,y0,W=2.05,Dp=1.15,step=.0105,frames=70,sub=12,seed=0,pinp=None,slope=34.,wind=None,ground=0.,thick=.0034,off=.0045,name='Mantle',quick=False,lining=None,log=True,key=None,ties=(),seq=None,hb='head'):
    """big velvet cloth laid over the head. flat cloth: x across (left..right), y depth from the front border. top = world point under the cloth's balance point, y0 = distance of the front border before that point"""
    from rt.xpbd import Cloth
    st=step*(1.7 if quick else 1.); nx=int(W/st); ny=int(Dp/st); x=np.linspace(-W/2,W/2,nx); y=np.linspace(0,Dp,ny); Xg,Yg=np.meshgrid(x,y,indexing='ij'); fl=np.stack([Xg,Yg,0*Xg],-1).reshape(-1,3); ca,sa=math.cos(yaw),math.sin(yaw); rx,ry=fl[:,0],fl[:,1]-y0; r=np.hypot(rx,ry)+1e-9; sl=math.radians(slope); r1=np.minimum(r,.085); r2=r-r1; R=r1+r2*math.cos(sl); z=-r2*math.sin(sl)-.35*r1**2; th=np.arctan2(ry,rx); R=R*(1+.02*np.sin(9*th+seed)*smooth(.1,.4,r)); qx,qy=R*np.cos(th),R*np.sin(th); P=np.c_[top[0]+qx*ca-qy*sa,top[1]+qx*sa+qy*ca,top[2]+.004+z]; F=g.grid_faces(nx,ny)
    if pinp is None: pins=np.where((np.abs(fl[:,0])<.055)&(fl[:,1]<.085))[0]
    else: pins=np.where(pinp(fl,r))[0]
    if key and os.path.exists(key) and len(np.load(key)['X'])==len(P): return finish(name,np.load(key)['X'],F,fl,mat,thick,(nx,ny))
    i=body.kd.query(P[pins])[1]; d=((P[pins]-body.p[i])*body.n[i]).sum(1)-body.fat[i]; P[pins]-=body.n[i]*(d-off-.0015)[:,None]
    C=Cloth(P,F,pins,mass=.55,bend=6e-3,stretch=1e-7,rest=fl,seed=seed); n=dict(i=None,k=0); of=off
    tie=[(np.where(np.hypot(fl[:,0]-a[0],fl[:,1]-a[1])<.022)[0],np.asarray(b,float),np.array([a[0],a[1]])) for a,b in ties]
    def col(p,xo,t,fr):
        for ti,tb,_ in tie: k_=.05*min(1.,fr_[0]/18.); p[ti]+=(tb-p[ti].mean(0))*k_
        if n['k']%3==0 or n['i'] is None: n['i']=body.kd.query(p,workers=-1)[1]
        n['k']+=1; i=n['i']; nn=body.n[i]; d=((p-body.p[i])*nn).sum(1)-body.fat[i]; m=(d<of)&(d>-.05)
        if m.any(): q=p[m]+nn[m]*(of-d[m])[:,None]; dv=q-xo[m]; tan=dv-(dv*nn[m]).sum(1)[:,None]*nn[m]; p[m]=q-tan*fr
        k=p[:,2]<ground+.004; p[k,2]=ground+.004; p[k,:2]=xo[k,:2]+(p[k,:2]-xo[k,:2])*.3; return p
    fr_=[0]
    for f in range(frames if not quick else 40):
        fr_[0]=f
        C.run(1,fps=24,sub=sub if not quick else 9,collide=col,damp=1.2 if f<frames*.6 else 6.,fric=.75,wind=wind)
        if log and f%20==0: print('mantle',f,'v %.2f'%np.abs(C.v).mean(),flush=True)
    X1=C.x.copy()
    if seq is not None:      # keep simulating while the wearer moves
        H0=np.linalg.inv(K.P[K.ix[hb]]); B0=np.linalg.inv(K.P[K.ix['spine01']]); p0=C.p0[pins].copy(); tie0=list(tie); O=[]; last=p0.copy()
        for P in seq:
            body.pose(P); M=P[K.ix[hb]]@H0; q=p0@M[:3,:3].T+M[:3,3]; Mb=P[K.ix['spine01']]@B0; tie=[(a,Mb[:3,:3]@b+Mb[:3,3],c) for a,b,c in tie0]; c_=[0]; n['i']=None
            def pf(t,_,a0=last.copy(),q=q): c_[0]+=1; u=min(c_[0]/sub_,1.); return a0*(1-u)+q*u
            sub_=sub if not quick else 9; C.run(1,fps=24,sub=sub_,collide=col,damp=1.6,fric=.75,wind=wind,pinfn=pf); last=q; O.append(C.x.copy())
        mantle.frames=np.stack(O); X1=O[0]
    if key: np.savez_compressed(key,X=X1)
    return finish(name,X1,F,fl,mat,thick,(nx,ny))
def finish(name,X1,F,fl,mat,thick,nn):
    cuv=np.c_[fl[:,0]+3.,fl[:,1],0*fl[:,0]]; o=mesh(name,X1,F,mat); attr(o,'cuv',cuv,'FLOAT_VECTOR'); m=o.modifiers.new('sub','SUBSURF'); m.levels=0; m.render_levels=1; m=o.modifiers.new('th','SOLIDIFY'); m.thickness=thick; m.offset=-1; return o,X1,F,nn
def gothichair(s_,K,V,v0,sf,col,rng,mat,n=52000,L=.30,steps=40,long=.56,curls=13,baby=1700,inner=None):
    """centre parting, combed back over the ears; loose curls at the temples; baby hair along the hairline. s_: dict(X,e,yf,top)"""
    X,e,yf,top=s_['X'],s_['e'],s_['yf'],s_['top']; Rm=X[:3,:3]; sm=sf.a['mscalp']; T=np.linspace(0,1,steps); out=[]; part=lambda r:r[:,0]-.0015-.0022*vnoise(np.c_[r[:,1]*70,0*r[:,1],0*r[:,1]+2.]); side=lambda r:(part(r)>0).astype(int)
    P,N,R=sf.sample(int(n*1.35),sm>.12,rng); w=np.interp(sf.a['mscalp'][cKD(sf,R)],[.12,.42,.75],[.02,.45,1.]); gap=np.abs(part(R)); w=w*np.interp(gap,[0,.0009,.0032],[.0,.25,1.])**np.where(R[:,1]<yf+.13,1,0); k=rng.random(len(R))<w; P,N,R=P[k][:n],N[k][:n],R[k][:n]; m=len(P)
    def flow(r):
        sg=np.where(part(r)>0,1.,-1.); ax=np.abs(r[:,0]); mid=np.exp(-(ax/.040)**2); low=smooth(top-.035,e[2]+.02,r[:,2]); return nz(np.c_[sg*(.18+1.15*mid),.42+.62*low-.10*mid,-.62-.10*low+.30*mid])
    ng=min(1500,m//3); q=rng.choice(m,ng,replace=False); rg=R[q]; Fl=(Rm@flow(rg).T).T; lay=smooth(e[2]-.02,top,rg[:,2])*rng.uniform(.5,1,ng); front=smooth(yf+.055,yf+.01,rg[:,1]); isl=(rg[:,0]>0)&(rng.random(ng)<.30)&(rg[:,1]>yf+.03); Lg=np.where(isl,long,L)*rng.uniform(.92,1.05,ng); sp=K.P[K.ix['spine01']][:3,:3]@K.rest[K.ix['spine01']][:3,:3].T; by=sp@np.array([0,1.,0]); cn=K.h('neck01')
    def bias(p,s): return by[None]*(np.where(isl,-.35,.45)*smooth(cn[2]+.10,cn[2]+.02,p[:,2]))[:,None]
    G=hair.drape(col,P[q],N[q],lambda p:Fl,Lg,steps,.0010+.0042*lay+.0020*front,bias=bias,flowk=.105,keep=.42); G=hair.smoothc(G,3,2); C=hair.children(G,rg,R,P,rng,side(rg),side(R),k=3)
    C,i1=hair.clump(C,R,360,rng,.62,.8,.10,side(R)); C,i2=hair.clump(C,R,3800,rng,.52,1.1,.10,side(R)); ph=6.0*fbm(R*9,2,4); tn=nz(np.gradient(C,axis=1)); _,nn,_=sf.sd(P); sd=nz(np.cross(tn,nn[:,None])); S=T[None]*np.where(np.linalg.norm(np.diff(C,axis=1),axis=2).sum(1)>.45,long,L)[:,None]; wv=np.sin(2*math.pi*S/.085+ph[:,None])*smooth(.05,.20,S)*.0052; C+=sd*wv[...,None]
    C+=hair.wob(rng,360,steps,(.5,1.6))[i1]*(.0045*T**1.1)[None,:,None]+hair.wob(rng,3800,steps,(.8,2.6))[i2]*(.0019*T)[None,:,None]+hair.wob(rng,m,steps,(1.2,5.))*(np.where(rng.random(m)<.12,.0034,.0007)[:,None]*T[None]**.8)[...,None]
    fl=rng.random(m)<.030; kf=fl.sum(); C[fl]+=nz(N[fl]+rng.normal(0,.5,(kf,3)))[:,None]*(rng.uniform(.002,.012,kf)[:,None]*np.sin(T*math.pi*.9)[None]**.7)[...,None]+hair.wob(rng,kf,steps,(1.,3.))*(.006*T)[None,:,None]; p=C[:,2:].reshape(-1,3); C[:,2:]=col.push(p,.0005).reshape(m,steps-2,3); C=inside(C,inner); out.append(hair.curves('HairMain',C,hair.taper(steps,.000040,1.,.25,3.),mat))
    # ---- loose curls: helices falling from the temples
    z=np.abs(R[:,1]-yf); H=[];rr=[]
    cand=np.where((w[k][:n]<.98)&(R[:,1]<yf+.045)&(np.abs(R[:,0])>.046)&(R[:,2]<e[2]+.066)&(R[:,2]>e[2]-.004))[0]
    for j in range(curls):
        sg=1 if j%2==0 else -1; c=cand[np.sign(R[cand,0])==sg]; i=rng.choice(c); Lc=rng.uniform(.10,.23); ns=70; ls=int(rng.uniform(7,30)); pr=P[i][None]; fl_=nz(Rm@np.array([sg*.35,-.30,-.75]))[None]; g0=hair.drape(sf,pr,N[i][None],lambda p:fl_,np.array([Lc]),ns,np.array([rng.uniform(.003,.008)]),flowk=.03,keep=.35)[0]; g0=hair.smoothc(g0[None],6,2)[0]; t=np.linspace(0,1,ns); tg=nz(np.gradient(g0,axis=0)); a=np.cross(tg,[0,1.,0]); a=nz(a); b=np.cross(tg,a); per=rng.uniform(.046,.085); rad=rng.uniform(.0030,.0085)*smooth(0,.45,t)*(1+.45*np.sin(t*rng.uniform(3,7)+rng.uniform(0,6))); h0=rng.uniform(0,6.28); hd=rng.choice((-1,1))
        for _ in range(ls): dp=rng.normal(0,.42); dr=rng.uniform(.60,1.35); le=rng.uniform(.80,1.04); tt=np.clip(t*le,0,1); an=h0+dp+hd*2*math.pi*tt*Lc/per; o=rng.normal(0,.0013,3); c_=np.stack([np.interp(tt,t,g0[:,x]+a[:,x]*0) for x in range(3)],1); ax_=np.stack([np.interp(tt,t,a[:,x]) for x in range(3)],1); bx_=np.stack([np.interp(tt,t,b[:,x]) for x in range(3)],1); rd=np.interp(tt,t,rad)*dr; H.append(c_+ax_*(np.cos(an)*rd)[:,None]+bx_*(np.sin(an)*rd)[:,None]+o[None]*(1+1.5*t[:,None])+P[i]*0)
    H=np.array(H); H+=hair.wob(rng,len(H),70,(1.,3.))*(.0011*np.linspace(0,1,70))[None,:,None]; p=H.reshape(-1,3); H=inside(sf.push(p,.0006).reshape(H.shape),inner); out.append(hair.curves('HairCurls',H,hair.taper(70,.000042,1.,.3,3.),mat))
    # ---- baby hair and stray wisps on the forehead line
    P,N,R=sf.sample(baby*5,(sm>.02)&(sm<.60),rng); k=(R[:,1]<yf+.075)&(R[:,2]>e[2]+.005); P,N,R=P[k][:baby],N[k][:baby],R[k][:baby]; m=len(P); ks=12; t=np.linspace(0,1,ks); le=rng.uniform(.006,.032,m)*np.where(rng.random(m)<.06,2.2,1); d=(Rm@nz(flow(R)+rng.normal(0,.35,(m,3))+np.array([0,-.35,-.1])).T).T; C=P[:,None]+le[:,None,None]*(d[:,None]*t[None,:,None]+N[:,None]*(.22*np.sin(t*math.pi*.8))[None,:,None]+np.array([0,0,-1.])*(.35*t**2)[None,:,None]); C+=hair.wob(rng,m,ks,(.4,1.4))*(le[:,None]*.14*t[None])[...,None]; p=C[:,1:].reshape(-1,3); C[:,1:]=sf.push(p,.00035).reshape(m,ks-1,3); out.append(hair.curves('HairBaby',C,hair.taper(ks,.000026,1.,.3,2.),mat)); return out
def inside(C,S,gap=.0035):
    """keep strands on the body side of the mantle"""
    if S is None: return C
    p=C[:,2:].reshape(-1,3); d,i=S.kd.query(p,k=3,workers=-1); n=S.n[i].mean(1); h=((p-S.p[i].mean(1))*n).sum(1); m=(h>-gap)&(d[:,0]<.07); p[m]-=n[m]*(h[m]+gap)[:,None]; Q=p.reshape(len(C),-1,3); C[:,2:]=Q
    for _ in range(8): C[:,2:-1]=.5*C[:,2:-1]+.25*(C[:,1:-2]+C[:,3:])
    return C
def cKD(sf,r):
    from scipy.spatial import cKDTree
    if not hasattr(sf,'_rk'): sf._rk=cKDTree(sf.r)
    return sf._rk.query(r,workers=-1)[1]
