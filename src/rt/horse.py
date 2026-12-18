from rt.core import *
from rt.sdf import Sculpt, apply_mods
def build(mat,hairmat,hoofmat,eyemat,vox=.008):
    """grazing horse, +x forward, z up, feet on z=0. returns root empty; armature-free: neck/head/tail weights stored as attributes"""
    S=Sculpt((-1.25,-.42,-.04),(1.95,.42,1.75),vox); E=S.ell; C=S.cone; H=S.chain
    # --- trunk
    E((.34,0,1.15),(.40,.285,.365),0); E((.02,0,1.12),(.50,.30,.345),.14); E((-.30,0,1.16),(.40,.275,.32),.14)
    E((-.55,0,1.24),(.335,.27,.30),.14)          # croup
    C((.38,0,1.43),(.10,0,1.385),.085,.10,.14); C((.10,0,1.385),(-.42,0,1.43),.10,.12,.16)  # withers / spine
    E((.60,0,1.10),(.22,.235,.27),.14)           # breast
    for s in (1,-1):
        E((-.60,s*.135,1.12),(.225,.13,.275),.08,rot=(0,.25,0))     # thigh mass
        E((-.74,s*.12,1.10),(.12,.10,.24),.07)
        C((.45,s*.175,1.33),(.68,s*.185,1.03),.10,.095,.08)        # shoulder blade -> point
        E((.52,s*.19,.98),(.15,.085,.16),.07)                       # triceps
    # --- neck (grazing) and head
    neck=[(.52,0,1.28),(.78,0,1.15),(1.02,0,.93),(1.19,0,.72)]
    H(neck,[.245,.195,.150,.118],.13,flat=((0,1,0),.60),n=14)
    H([(.50,0,1.40),(.80,0,1.295),(1.07,0,1.055),(1.255,0,.79)],[.09,.075,.06,.055],.08,flat=((0,1,0),.7),n=12) # crest
    P=np.array((1.25,0,.71)); M=np.array((1.405,0,.10)); ax=(M-P)/np.linalg.norm(M-P); fr=np.array((ax[2]*-1,0,ax[0])) ; fr=np.array((-ax[2],0,ax[0]))  # forehead side normal (forward/up)
    L=np.linalg.norm(M-P); at=lambda t,n,y=0.: tuple(P+ax*L*t+fr*n+np.array((0,y,0)))
    H([at(-.02,.03),at(.22,.035),at(.5,.03),at(.75,.018),at(.98,.0)],[.105,.104,.080,.064,.058],.07,flat=((0,1,0),.80),n=14)  # skull
    for s in (1,-1):
        E(at(.18,-.055,s*.052),(.085,.034,.10),.05)                # cheek (jowl)
        H([at(.2,-.10,s*.045),at(.5,-.055,s*.03),at(.85,-.045,s*.018)],[.045,.034,.026],.04)  # jaw bar
        C(at(.13,.075,s*.062),at(.36,.060,s*.052),.026,.016,.03)   # brow / zygomatic
        E(at(.215,.045,s*.083),(.020,.013,.020),.012)              # eye bulge
        E(at(.93,.030,s*.046),(.026,.017,.034),.02); E(at(.955,.030,s*.062),(.012,.014,.018),.010,'cut')   # nostril
        # ears
        e0=np.array(at(-.02,.055,s*.055)); H([e0,e0+(.035,s*.012,.055),e0+(.055,s*.020,.115),e0+(.055,s*.012,.165)],[.026,.031,.023,.004],.018,n=8)
        H([e0+(.05,s*.03,.05),e0+(.072,s*.032,.10),e0+(.066,s*.02,.145)],[.014,.016,.004],.008,'cut')
    E(at(.97,-.012),(.045,.052,.042),.03); E(at(.99,-.045),(.035,.040,.028),.02) # lips / chin
    C(at(.965,-.027,.07),at(.99,-.028,-.07),.004,.004,.008,'cut')
    # --- legs: list (pts, radii)
    def fore(s,dx,lift=0):
        y=s*.165; H([(.55,y,1.02),(.50+dx*.25,y,.80),(.50+dx*.6,y,.53),(.50+dx*.82,y*.98,.36),(.50+dx,y*.97,.17)],[.105,.074,.054,.036,.040],.06,n=14)
        E((.505+dx*.62,y,.505),(.050,.047,.066),.03)                # knee
        C((.480+dx*.7,y,.44),(.470+dx,y,.17),.018,.021,.02)         # tendon
        E((.495+dx,y*.97,.165),(.046,.042,.046),.02); C((.505+dx,y*.97,.15),(.565+dx,y*.97,.068),.036,.040,.02)
    fore(1,.26); fore(-1,-.06)
    def hind(s,dx):
        y=s*.155; H([(-.52,y,1.10),(-.40+dx*.2,y*1.05,.90),(-.56+dx*.5,y,.73),(-.715+dx*.7,y*.92,.585),(-.690+dx*.85,y*.9,.38),(-.665+dx,y*.9,.18)],[.17,.125,.078,.052,.041,.042],.08,n=18)
        E((-.745+dx*.7,y*.92,.60),(.040,.038,.060),.03)             # hock point
        C((-.70+dx*.7,y*.92,.70),(-.765+dx*.7,y*.92,.625),.022,.026,.03)
        E((-.665+dx,y*.9,.17),(.048,.044,.048),.02); C((-.655+dx,y*.9,.155),(-.600+dx,y*.9,.070),.037,.041,.02)
    hind(1,-.10); hind(-1,.13)
    C((-.80,0,1.40),(-.92,0,1.31),.055,.035,.06)                    # dock
    S.blur(.006); S.warp(lambda p:.0022*fbm(p*8,3,3)+.0009*fbm(p*30,2,5),.03)
    body=S.mesh('Horse',mat)
    obs=[body]
    # hooves: separate horn material
    for (x,y) in ((.565+.26+.03,.160),(.565-.06+.03,-.160),(-.600-.10+.03,.1395),(-.600+.13+.03,-.1395)):
        A=np.linspace(0,2*np.pi,28,endpoint=False); V=[]
        for z,r,dx in ((.0,.066,.012),(.012,.066,.010),(.075,.049,-.018),(.083,.044,-.022),(.083,.0,-.022)):
            V.append(np.stack([x+dx+r*1.08*np.cos(A),y+r*.95*np.sin(A),np.full_like(A,z+np.clip(-np.cos(A),0,1)*(-.012 if z>.05 else 0))],1))
        obs.append(mesh('Hoof',np.vstack(V),grid_faces(5,28,wrapv=True),hoofmat))
    for s in (1,-1):
        me=D.meshes.new('eye'); import bmesh; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=.0195); bm.to_mesh(me); bm.free(); o=link(D.objects.new('eye',me)); o.location=at(.215,.047,s*.0805); me.materials.append(eyemat); obs.append(o)
    # --- hair
    from mathutils.bvhtree import BVHTree
    bvh=BVHTree.FromPolygons([tuple(x) for x in co(body)],[tuple(p.vertices) for p in body.data.polygons])
    rng=np.random.default_rng(4); cr=catmull([(.42,0,1.515),(.62,0,1.46),(.84,0,1.335),(1.06,0,1.135),(1.24,0,.89),(1.28,0,.80)],200); P_=[]
    for q in cr:
        h=bvh.ray_cast(Vector((q[0]+.35,0,q[2]+.45)),Vector((-.35,0,-.45)).normalized()) 
        if h[0]: q[:]=np.array(h[0])-np.array((.006,0,.008))
    for i in range(5200):
        t=rng.uniform(); p=cr[int(t*199)].copy(); p[1]+=rng.normal(0,.012); sd=1 if rng.uniform()<.80 else -1; ln=rng.uniform(.22,.40)*(1-.25*t); cl=np.sin(t*70+rng.normal(0,.35)); pts=[p]; d=np.array([.10+.12*cl,sd*.75,.35]); rr=rng.uniform()
        for k in range(9):
            g=np.array([.02+.10*cl,0,-1.]); d=d*.62+g*.38*(1+k*.2); d/=np.linalg.norm(d); p=p+d*ln/9; nr=bvh.find_nearest(Vector(p))
            if nr[0] is not None:
                sg=(Vector(p)-nr[0]).dot(nr[1]); want=.004+.014*rr
                if sg<want: p=np.array(nr[0]+nr[1]*want)
            pts.append(p.copy())
        P_.append(pts)
    obs.append(hair('Mane',P_,.0011,.0003,hairmat)); F_=[]
    for i in range(700):  # forelock
        p=np.array(at(-.04,.07,rng.normal(0,.02))); d=ax*.9+fr*.35+np.array((0,rng.normal(0,.22),0)); ln=rng.uniform(.12,.26); pts=[p]
        for k in range(7): d=d+np.array((0,rng.normal(0,.04),-.12))-fr*.07*(k>1); d/=np.linalg.norm(d); p=p+d*ln/7; pts.append(p.copy())
        F_.append(pts)
    obs.append(hair('Forelock',F_,.0011,.0003,hairmat)); T_=[]
    for i in range(5200):
        u=rng.uniform(); p=np.array([-.80-.13*u,rng.normal(0,.022),1.41-.11*u]); a=rng.uniform(0,6.28); ln=rng.uniform(.55,.95); d=np.array([-.9+.35*u,.25*np.cos(a),.15]); pts=[p.copy()]; ph=rng.normal(0,.3)
        for k in range(12):
            d=d*.55+np.array([-.06+.04*np.sin(k*.7+ph),.05*np.sin(a+k*.4),-1])*.45; d/=np.linalg.norm(d); p=p+d*ln/12; sq=1-.5*smooth(.5,1,k/12); p[1]=p[1]*(.97 if k>6 else 1.0); pts.append(p.copy())
        T_.append(pts)
    obs.append(hair('Tail',T_,.0011,.0003,hairmat))
    root=empty('HorseRoot')
    for o in obs: o.parent=root
    # --- weights for a simple lattice-free animation
    hd=empty('HeadPivot',(.62,0,1.22)); hd.parent=root
    for o in obs:
        if o.name.startswith(('Horse','eye','Mane','Forelock')): pass
    return root,obs
def animate(obs,frames,fps=24):
    """graze: neck+head dips by smooth shape keys; tail swish; via per-object shape keys on mesh, parenting-free"""
    piv=np.array((.60,0,1.24))
    def w(p): return smooth(.55,1.15,p[:,0]+.35*(1.1-p[:,2])) * (p[:,0]>.5)
    def rot(p,a,pv,ax='Y'): 
        R=rotm(ax,a); return (p-pv)@R.T+pv
    for o in obs:
        if o.type=='MESH' and o.name.startswith('Horse'):
            v=co(o); 
            # exclude front legs: only above / forward of the neck base
            ww=w(v)*smooth(.0,.06,(v[:,0]-.70)*.9+(v[:,2]-.80)*.35+.0)
            ww*=np.where((v[:,2]<.78)&(v[:,0]<.98),0,1)
            o.shape_key_add(name='Basis'); k=o.shape_key_add(name='dip'); n=rot(v,.10,piv); nv=v+(n-v)*ww[:,None]; k.data.foreach_set('co',nv.astype(np.float32).ravel()); o['dip']=1
if __name__=='__main__':
    from rt.clay import clay
    reset(); r,o=build(None,None,None,None,.01)
    clay(ROOT+'/qa/horse',views=((-90,4),(-50,8),(0,5),(-140,10)),zoom=1.35,samples=16)
