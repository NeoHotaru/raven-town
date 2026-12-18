"""numpy skeleton on the MPFB default rig: world-space FK, linear blend skinning, arm IK, grasp solver"""
from rt.core import *
from rt import mp
from scipy.optimize import least_squares
def rotm(ax,an):
    ax=np.asarray(ax,float); ax=ax/(np.linalg.norm(ax)+1e-12); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(an)*K+(1-math.cos(an))*K@K
def between(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); c=np.cross(a,b); s=np.linalg.norm(c); return np.eye(3) if s<1e-9 else rotm(c,math.atan2(s,a@b))
def segdist(p1,q1,p2,q2):
    """closest distance of two segments -> d,(s,t)"""
    d1=q1-p1;d2=q2-p2;r=p1-p2;a=d1@d1;e=d2@d2;f=d2@r;c=d1@r;b=d1@d2;den=a*e-b*b; s=np.clip((b*f-c*e)/den,0,1) if den>1e-12 else 0.; t=(b*s+f)/e
    if t<0: t=0.;s=np.clip(-c/a,0,1)
    elif t>1: t=1.;s=np.clip((b-c)/a,0,1)
    return np.linalg.norm(p1+d1*s-p2-d2*t),s,t
class Skel:
    def __init__(s,o,a):
        s.o=o; B=list(a.data.bones); s.names=[b.name for b in B]; s.ix={n:i for i,n in enumerate(s.names)}; s.par=[s.ix[b.parent.name] if b.parent else -1 for b in B]
        s.rest=np.array([np.array(b.matrix_local) for b in B]); s.len=np.array([b.length for b in B]); s.v=co(o).astype(float); n=len(s.v)
        W=mp.weights(o); s.W=np.zeros((n,len(B)),np.float32)
        for k,w in W.items():
            if k in s.ix: s.W[:,s.ix[k]]=w
        t=s.W.sum(1); m=t>0; s.W[m]/=t[m][:,None]; s.W[~m,s.ix['head'] if 'head' in s.ix else 0]=1.; s.inv=np.linalg.inv(s.rest); s.ch=[[] for _ in B]
        for i,p in enumerate(s.par):
            if p>=0: s.ch[p].append(i)
        s.sub=[]; 
        for i in range(len(B)):
            st=[i];out=[]
            while st: k=st.pop(); out.append(k); st+=s.ch[k]
            s.sub.append(np.array(out))
        s.P=s.rest.copy()
        # flexion axes of the fingers in the rest pose
        s.flex={}; s.frad={}
        for S,sg in(('L',1),('R',-1)):
            w=s.h('wrist.'+S); k2=s.h('finger2-1.'+S); k5=s.h('finger5-1.'+S); n_=np.cross(k2-w,k5-w)*sg; n_/=np.linalg.norm(n_); s.flex['palm.'+S]=n_   # sign fixed below
            # palmar side: thumb lies towards the palm
            th=s.t('finger1-3.'+S)-(k2+k5)/2; 
            if th@n_<0: n_=-n_
            s.flex['palm.'+S]=n_
            ni=mp.groups(o,'fingernails'); N_=vnor(o); q=ni[(s.v[ni][:,0]*sg>0)&(s.W[ni][:,s.ix['finger1-3.'+S]]>.5)]; nail=N_[q].mean(0); nail/=np.linalg.norm(nail); s.flex['nail.'+S]=nail
            for f in range(1,6):
                for j in(1,2,3):
                    b=f'finger{f}-{j}.{S}'; d=s.d(b); ax=np.cross(d,n_ if f>1 else -nail); s.flex[b]=s.P[s.ix[b]][:3,:3].T@(ax/np.linalg.norm(ax)); i=s.ix[b]; m=(s.W[:,i]>.55); q=s.v[m]; u=np.clip((q-s.h(b))@d/s.len[i],0,1); s.frad[b]=float(np.percentile(np.linalg.norm(q-s.h(b)-u[:,None]*d*s.len[i],axis=1),55))
    def h(s,b): return s.P[s.ix[b]][:3,3].copy()
    def d(s,b): return s.P[s.ix[b]][:3,1].copy()
    def t(s,b): return s.h(b)+s.d(b)*s.len[s.ix[b]]
    def rot(s,b,R,about=None):
        i=s.ix[b]; c=s.P[i][:3,3].copy() if about is None else np.asarray(about,float); X=np.eye(4); X[:3,:3]=R; X[:3,3]=c-R@c; s.P[s.sub[i]]=X@s.P[s.sub[i]]; return s
    def turn(s,b,ax,deg): return s.rot(b,rotm(ax,math.radians(deg)))
    def twist(s,b,deg): return s.rot(b,rotm(s.d(b),math.radians(deg)))
    def aim(s,b,v,k=1.): 
        a=s.d(b); R=between(a,np.asarray(v,float)); 
        if k<1: 
            an=math.acos(np.clip((np.trace(R)-1)/2,-1,1)); ax=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]); R=rotm(ax,an*k)
        return s.rot(b,R)
    def move(s,b,dx): X=np.eye(4); X[:3,3]=dx; i=s.ix[b]; s.P[s.sub[i]]=X@s.P[s.sub[i]]; return s
    def skin(s,v=None,idx=None,P=None):
        P=s.P if P is None else P; M=(P@s.inv)[:,:3,:]; v=s.v if v is None else v; W=s.W if idx is None else s.W[idx]; h=np.c_[v,np.ones(len(v))]; T=np.tensordot(W,M,axes=(1,0)); return np.einsum('nij,nj->ni',T,h)
    def xf(s,b): return s.P[s.ix[b]]@s.inv[s.ix[b]]
    # ---------------------------------------------------------------- arm
    def arm(s,S,wrist,R=None,pole=(0,.2,-1.),shrug=(0,0),twistk=.55):
        """two-bone IK; wrist position, optional world rotation of the hand (relative to rest)"""
        sg=1 if S=='L' else -1; s.turn('clavicle.'+S,(0,1,0),-sg*shrug[0]); s.turn('clavicle.'+S,(0,0,1),-sg*shrug[1]); ua,ub,la,lb,w=[f'{n}.{S}' for n in('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist')]
        a=s.h(ua); e=s.h(la); c=s.h(w); L1=np.linalg.norm(e-a); L2=np.linalg.norm(c-e); wrist=np.asarray(wrist,float); D_=wrist-a; l=min(np.linalg.norm(D_),(L1+L2)*.999); u=D_/np.linalg.norm(D_); x=(L1*L1-L2*L2+l*l)/(2*l); r=math.sqrt(max(L1*L1-x*x,1e-9)); p=np.asarray(pole,float); p=p-u*(p@u); p/=np.linalg.norm(p); E=a+u*x+p*r
        s.rot(ua,between(s.h(la)-s.h(ua),E-a)); s.rot(la,between(s.h(w)-s.h(la),a+u*l-s.h(la)))
        # roll the upper arm so that the elbow hinge is perpendicular to the arm plane
        if R is not None:
            cur=s.P[s.ix[w]][:3,:3]@s.rest[s.ix[w]][:3,:3].T; Q=np.asarray(R)@cur.T; ax=(s.h(w)-s.h(la)); ax/=np.linalg.norm(ax)   # swing-twist of Q about the forearm
            an=math.acos(np.clip((np.trace(Q)-1)/2,-1,1)); v=np.array([Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1]]); v=v/(np.linalg.norm(v)+1e-12)*math.sin(an/2); tw=2*math.atan2(v@ax,math.cos(an/2)); tw=(tw+math.pi)%(2*math.pi)-math.pi; s.tw=getattr(s,'tw',{}); s.tw[S]=math.degrees(tw)
            s.rot(ua,rotm(ax,0)); s.rot(la,rotm(ax,tw*.22)); s.rot(lb,rotm(ax,tw*(twistk-.0)),about=s.h(lb)); cur=s.P[s.ix[w]][:3,:3]@s.rest[s.ix[w]][:3,:3].T; s.rot(w,np.asarray(R)@cur.T)
        return s
    def leg(s,S,ankle,yaw=0.,pitch=0.,pole=(0,-1.,0)):
        """plant a foot: ankle position (world), foot heading yaw (deg, + = to its own outside), pitch (deg, heel up)"""
        sg=1 if S=='L' else -1; ua,la,ft=[f'{n}.{S}' for n in('upperleg01','lowerleg01','foot')]; a=s.h(ua); e=s.h(la); c=s.h(ft); L1=np.linalg.norm(e-a); L2=np.linalg.norm(c-e); ankle=np.asarray(ankle,float); D_=ankle-a; l=min(np.linalg.norm(D_),(L1+L2)*.9985); u=D_/np.linalg.norm(D_); x=(L1*L1-L2*L2+l*l)/(2*l); r=math.sqrt(max(L1*L1-x*x,1e-9)); p=np.asarray(pole,float); p=p-u*(p@u); p/=np.linalg.norm(p); E=a+u*x+p*r
        s.rot(ua,between(s.h(la)-s.h(ua),E-a)); s.rot(la,between(s.h(ft)-s.h(la),a+u*l-s.h(la))); cur=s.P[s.ix[ft]][:3,:3]@s.rest[s.ix[ft]][:3,:3].T; R=rotm((0,0,1),math.radians(sg*yaw))@rotm((1,0,0),math.radians(-pitch)); s.rot(ft,R@cur.T); return s
    # ---------------------------------------------------------------- fingers
    def curl(s,S,f,a,ab=0.,tw=0.):
        """a=(mcp,pip,dip) flexion degrees, ab abduction at the knuckle"""
        pn=s.P[s.ix['wrist.'+S]][:3,:3]@s.rest[s.ix['wrist.'+S]][:3,:3].T@s.flex['palm.'+S]
        if ab: s.turn(f'finger{f}-1.{S}',pn,ab)
        if tw: s.twist(f'finger{f}-1.{S}',tw)
        for j in(1,2,3): b=f'finger{f}-{j}.{S}'; s.turn(b,s.P[s.ix[b]][:3,:3]@s.flex[b],a[j-1])
        return s
