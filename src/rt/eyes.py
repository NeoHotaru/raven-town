"""eyeball with a real cornea bulge, iris well, limbus, veins; caruncle and tear film"""
from rt.core import *
KI=1.09   # iris scale for the larger MakeHuman eyeball
def eyemat(fog=False,iris=(.017,.070)):
    def b(N):
        o=N.obj(); s=N.sep(o); r=N.div(N.math('SQRT',N.add(N.mul(s[0],s[0]),N.mul(s[2],s[2]))),KI); a=N.math('ARCTAN2',s[0],s[2]); ray=N.noise(N.comb(N.mul(N.math('SINE',a),7.),N.mul(N.math('COSINE',a),7.),N.mul(r,90)),1.6,5,.65); ray2=N.noise(N.comb(N.mul(N.math('SINE',a),24.),N.mul(N.math('COSINE',a),24.),N.mul(r,60)),1.2,3,.6); q=N.div(r,.0059)
        ir=N.ramp(q,[(0,.0),(.43,.0),(.49,.45),(.62,.9),(.80,.60),(.92,.16),(1.,.03)]); ic=N.mul(N.mul(ir,N.mixf(N.add(N.mul(ray,.6),N.mul(ray2,.4)),iris[0]*.45,iris[1]*1.15)),1.); wob=N.add(.00590,N.mul(N.sub(N.noise(o,700,2),.5),.0006)); m=N.mr(r,N.sub(wob,.0005) if False else .0054,.0064,1,0,True)
        vn=N.voro(N.vm('ADD',o,N.vm('SCALE',N.noise(o,260,3,color=True),scale=.0035)),330,'DISTANCE_TO_EDGE'); vv=N.mul(N.mr(vn,.0,.045,1,0,True),N.mr(r,.0070,.0115,0,.5)); w=N.mul(N.mixf(N.noise(o,170,4),.40,.50),N.mr(r,.0062,.0122,1.,.55)); w=N.mul(N.mixf(vv,w,.20),N.mr(r,.0080,.0128,1.,.72)); return N.prin(N.mixf(m,w,ic),.32,.35,sss=.12,sssr=(.0025,.0015,.001),normal=N.bump(N.noise(o,900,2),.10,.0002))
    return material('EyeBall',b,fog=fog)
def cornea(fog=False):
    def b(N):
        g=N.new('ShaderNodeBsdfGlossy'); N.put(g.inputs['Roughness'],.035); nb=N.bump(N.noise(N.obj(),420,3),.05,.0002); N.put(g.inputs['Normal'],nb); fr=N.new('ShaderNodeFresnel'); N.put(fr.inputs['IOR'],1.42); N.put(fr.inputs['Normal'],nb); return N.mixsh(N.mul(N.math('ADD',fr.outputs[0],.012,clamp=True),N.sub(1,N.geo('Backfacing'))),N.new('ShaderNodeBsdfTransparent').outputs[0],g.outputs[0])
    return material('Cornea',b,fog=False)
def eyeball(c,gaze,R=.0123,fog=False,mats=None):
    """c centre, gaze direction (world). local -y = gaze"""
    import bmesh; M=mats or (eyemat(fog),cornea(fog)); e=empty('EyeRoot',c); g=Vector(gaze).normalized(); e.rotation_mode='QUATERNION'; e.rotation_quaternion=g.to_track_quat('-Y','Z'); out=[e]
    for k,(nm,mt) in enumerate((('EyeBall',M[0]),('Cornea',M[1]))):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=96,v_segments=64,radius=1.); bmesh.ops.rotate(bm,cent=(0,0,0),matrix=Matrix.Rotation(math.pi/2,3,'X'),verts=bm.verts[:]); me=D.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(mt); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=link(D.objects.new(nm,me)); v=co(o); r=np.hypot(v[:,0],v[:,2])*R/KI; fr=v[:,1]<0; v=v*R
        if k==0: v[:,1]+=fr*np.where(r<.0062,.0016*(1-(r/.0062)**4),0)                              # iris sits back behind the cornea
        else: v*=1.003; v[:,1]-=fr*.00085*np.clip(1-(r/.0068)**2,0,1)**1.0
        setco(o,v); o.parent=e; out.append(o)
    return out

def margin(c,R,f,V,n=72):
    """lid margin: innermost skin around the gaze axis at eyeball radius. c centre, f forward, V skin vertices -> (n,3) polyline by angle (0 = +right of f, ccw), frame"""
    f=np.asarray(f,float); f/=np.linalg.norm(f); up=np.array([0,0,1.])-f*f[2]; up/=np.linalg.norm(up); rt=np.cross(up,f); d=V-np.asarray(c); l=np.linalg.norm(d,axis=1); m=(np.abs(l-R)<.0016)&((d@f)>R*.35); q=d[m]; x=q@rt; z=q@up; a=np.arctan2(z,x); r=np.hypot(x,z); out=np.zeros(n)
    for i in range(n):
        t=-math.pi+(i+.5)*2*math.pi/n; w=np.abs((a-t+math.pi)%(2*math.pi)-math.pi)<math.pi/n*2.2; out[i]=r[w].min() if w.any() else np.nan
    t=-math.pi+(np.arange(n)+.5)*2*math.pi/n; ok=~np.isnan(out); out=np.interp(t,t[ok],out[ok],period=2*math.pi); k=np.array([1,2,3,2,1.])/9; out=sum(np.roll(out,j-2)*k[j] for j in range(5)); X=rt[None]*(out*np.cos(t))[:,None]+up[None]*(out*np.sin(t))[:,None]; Y=np.sqrt(np.maximum(R*R-out*out,1e-8)); return np.asarray(c)+X+f[None]*Y[:,None],t,(rt,up,f)
def margin_rest(sf,c0,R,n=72):
    """lid margin picked on the open eye in the rest pose, returned at its posed place: waterline P and outer lash edge Q (n,3), angle t (0 = +x rest, ccw seen from the front)"""
    d=sf.r-np.asarray(c0); l=np.linalg.norm(d,axis=1); fr=-d[:,1]>R*.35; a=np.arctan2(d[:,2],d[:,0]); r=np.hypot(d[:,0],d[:,2]); t=-math.pi+(np.arange(n)+.5)*2*math.pi/n; out=[]
    for lo,hi in((-.0016,.0013),(.0013,.0040)):
        m=np.where((l-R>lo)&(l-R<hi)&fr&(r<R*1.3))[0]; q=np.full((n,3),np.nan)
        for i in range(n):
            w=np.abs((a[m]-t[i]+math.pi)%(2*math.pi)-math.pi)<math.pi/n*2.4
            if w.any(): j=m[w]; o=np.argsort(r[j])[:3]; q[i]=sf.p[j[o]].mean(0)
        ok=~np.isnan(q[:,0]); q=np.stack([np.interp(t,t[ok],q[ok,k],period=2*math.pi) for k in range(3)],1)
        for _ in range(4): q=.5*q+.25*(np.roll(q,1,0)+np.roll(q,-1,0))
        out.append(q)
    return out[0],out[1],t
def tearmat():
    def b(N): g=N.new('ShaderNodeBsdfGlossy'); N.put(g.inputs['Roughness'],.04); return N.mixsh(N.mul(.30,N.sub(1,N.geo('Backfacing'))),N.new('ShaderNodeBsdfTransparent').outputs[0],g.outputs[0])
    return material('TearFilm',b,fog=False)
def fleshmat(fog=False):
    def b(N): o=N.obj(); n=N.noise(o,900,4,.6); return N.prin(N.mix(n,(.62,.36,.31),(.50,.24,.21)),.16,.6,sss=.5,sssr=(.002,.001,.0007),normal=N.bump(n,.35,.0003))
    return material('Caruncle',b,fog=fog)
def lidmat(fog=False):
    def b(N): o=N.obj(); n=N.noise(o,700,3,.6); return N.prin(N.mix(n,(.44,.27,.225),(.35,.20,.17)),.20,.55,sss=.5,sssr=(.002,.001,.0006),normal=N.bump(n,.18,.0002))
    return material('LidEdge',b,fog=fog)
def wet(c,R,f,V,inner,fog=False,rest=None):
    """tear meniscus on the lower lid and the caruncle in the inner corner. inner = direction (world) to the nose"""
    P,t,(rt,up,fw)=margin(c,R,f,V); s=np.sign(np.asarray(inner)@rt)
    if rest is not None: P,_,t=margin_rest(rest[0],rest[1],R)
    lo=np.where(np.sin(t)<-.02)[0]; p=P[lo]; d=p-np.asarray(c); d/=np.linalg.norm(d,axis=1)[:,None]; cen=p.mean(0); p=np.asarray(c)+d*(R+.00008)+(up*.00018); rr=np.interp(np.arange(len(p)),[0,4,len(p)-5,len(p)-1],[.00010,.00030,.00030,.00010]); o=tube(p,rr,tearmat(),'Tear')
    cs=np.asarray(c); lid=P[lo]; ld=lid-cs; ld/=np.linalg.norm(ld,axis=1)[:,None]; dn=-up+ld*(ld@up)[:,None]; dn/=np.linalg.norm(dn,axis=1)[:,None]; led=cs+ld*(R+.00012)+dn*.00050; sn=-np.sin(t[lo]); rl=.00003+.00055*smooth(.10,.55,sn); led=led-ld*(.0009*smooth(.45,.10,sn))[:,None]; tube(led,rl,lidmat(fog),'LidEdge',12)
    k=np.argmax((P-np.asarray(c))@(rt*s)); q=P[k]; import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.); me=D.meshes.new('Caruncle'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(fleshmat(fog)); b=link(D.objects.new('Caruncle',me)); v=co(b); n=fbm(v*2.3+7,3)*.22; v=v*(1+n[:,None]); w=v[:,:1]*rt*.0024+v[:,1:2]*up*.0017+v[:,2:3]*fw*.0015; setco(b,w+q-rt*s*.0012-fw*.0010); return o,b,P,t
def tube(p,r,mat,name,k=8):
    p=np.asarray(p); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; a=np.array([0,0,1.]); u=np.cross(T,a); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(T,u); an=np.arange(k)/k*2*math.pi; v=p[:,None]+r[:,None,None]*(np.cos(an)[None,:,None]*u[:,None]+np.sin(an)[None,:,None]*w[:,None]); return mesh(name,v.reshape(-1,3),grid_faces(len(p),k,wrapv=True),mat)
