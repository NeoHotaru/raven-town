from rt.core import *
from rt.sdf import Sculpt
def mat():
    def b(N):
        o=N.obj(); s=N.sep(o); back=N.mr(s[2],-.018,.040,0,1,True); n=N.noise(o,28,5,.6)
        row=N.math('FLOOR',N.mul(s[0],95)); p=N.comb(N.mul(s[0],95),N.add(N.mul(s[2],78),N.mul(N.math('MODULO',row,2.),.5)),0); sc=N.voro(N.comb(N.add(N.mul(s[0],105),N.mul(s[2],46)),N.sub(N.mul(s[2],80),N.mul(s[0],52)),0),1.,'F1',rand=.45); sm=N.mr(N.math('ABSOLUTE',N.add(s[0],-.0)),.0,1,1,1); body=N.mr(s[0],-.165,-.130,0,1); head=N.mr(s[0],.085,.100,1,0); m=N.mul(body,head)
        c=N.mixf(back,.60,.055); c=N.mul(c,N.add(.75,N.mul(n,.45))); c=N.mul(c,N.mixf(N.mul(m,N.mr(sc,.30,.62,0,1)),1.,.78)); rot=N.mr(N.noise(N.vm('ADD',o,N.vm('SCALE',(9,7,3),scale=N.rnd())),16,5,.65),.60,.72,0,.75); c=N.mixf(rot,c,.10); wz=N.sep(N.pos())[2]; c=N.mul(c,N.math('EXPONENT',N.mul(N.math('MINIMUM',wz,0.),26.)))
        return N.prin(c,N.add(.16,N.mul(n,.16)),.6,normal=N.bump(N.add(N.mul(N.mul(sc,m),-1.),N.mul(n,.4)),.45,.0022),sss=.15,sssr=(.008,.008,.008),coat=.5,coatr=.08)
    return material('Fish',b)
def fin(P,Q,n=9,m=14,wave=.004,seed=0):
    """membrane between root curve P(t) and tip curve Q(t)"""
    r=np.random.default_rng(seed); P=catmull(P,m);Q=catmull(Q,m)*1.; Q=Q+(Q-P)*(.10*r.normal(size=(m,1))*(np.arange(m)%2)[:,None]); V=[]
    for i in range(m):
        for j in range(n): t=j/(n-1); p=P[i]+(Q[i]-P[i])*t; nrm=np.cross(Q[i]-P[i],P[-1]-P[0]); nrm/=np.linalg.norm(nrm)+1e-9; V.append(p+nrm*(wave*t*np.sin(i*1.3+seed)+.0007*(-1)**i))
    return np.array(V),grid_faces(m,n)
def build(M,Fm,Em,seed=0,gape=.35):
    """length .36 along x (head +x), back +z, belly -z"""
    r=np.random.default_rng(seed); S=Sculpt((-.20,-.05,-.085),(.20,.05,.075),.0021); fat=1+r.uniform(-.06,.14)
    S.chain([(-.170,0,.004),(-.130,0,.003),(-.06,0,.0),(.02,0,-.004),(.09,0,-.001),(.135,0,.001),(.165,0,-.002)],[.0155,.021,.044,.053,.046,.034,.020],.0,flat=((0,1,0),.56),n=26)
    S.ell((.0,0,-.018),(.092,.030*fat,.046*fat),.03); S.ell((.110,0,-.002),(.050,.0265,.038),.02)
    for s in(1,-1):
        S.ell((.098,s*.0235,-.004),(.026,.006,.030),.006); S.chain([(.079,s*.030,.026),(.070,s*.0335,.0),(.078,s*.030,-.026)],[.0022]*3,.002,'cut',n=8); S.ell((.133,s*.0235,.010),(.0085,.005,.0085),.003,'cut')
    S.chain([(.166,0,-.004),(.180,0,-.003)],[.0125,.0135],.004); S.ell((.183,0,-.004),(.014,.0085,.0095*(1+gape)),.002,'cut')
    S.warp(lambda p:.0010*fbm(p*40+seed,3,seed),.02); b=S.mesh('FishBody',M); V=[];F=[];k=0
    for (P,Q,sd) in (([(-.162,0,.018),(-.168,0,.0),(-.162,0,-.014)],[(-.232,.004,.060),(-.198,.0,.002),(-.228,-.004,-.056)],1),([(.035,0,.050),(-.01,0,.048),(-.055,0,.038)],[(.015,.004,.088),(-.030,.006,.080),(-.072,.004,.056)],2),([(-.075,0,-.036),(-.10,0,-.028),(-.125,0,-.020)],[(-.105,.004,-.072),(-.122,.005,-.056),(-.142,.003,-.040)],3),([(.066,.028,-.026),(.060,.029,-.033),(.054,.027,-.039)],[(.030,.060,-.034),(.022,.058,-.052),(.028,.046,-.062)],4),([(.066,-.028,-.026),(.060,-.029,-.033),(.054,-.027,-.039)],[(.030,-.060,-.034),(.022,-.058,-.052),(.028,-.046,-.062)],5),([(-.010,.014,-.058),(-.018,.013,-.058),(-.026,.012,-.056)],[(-.038,.026,-.084),(-.048,.024,-.082),(-.052,.018,-.074)],6),([(-.010,-.014,-.058),(-.018,-.013,-.058),(-.026,-.012,-.056)],[(-.038,-.026,-.084),(-.048,-.024,-.082),(-.052,-.018,-.074)],7)):
        v,f=fin(np.array(P,float),np.array(Q,float),seed=sd+seed*10); V.append(v);F.append(f+k);k+=len(v)
    f=mesh('FishFins',np.vstack(V),np.vstack(F),Fm); import bmesh; es=[]
    for s in(1,-1): me=D.meshes.new('fe'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=.0078); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(Em); o=link(D.objects.new('FishEye',me)); o.location=(.133,s*.0205,.010); o.scale=(1,.6,1); es.append(o)
    return [b,f,*es]
