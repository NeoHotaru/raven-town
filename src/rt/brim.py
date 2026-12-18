"""solve both hands on a hat brim: four fingers on the crown side, thumb behind, nothing passing through the felt"""
from rt.core import *
from rt import skel
from rt.skel import segdist
from scipy.optimize import least_squares
FG=(2,3,4,5); PRI=np.array([22,24,12,1.5, 26,26,12,0, 28,28,14,-1, 28,30,16,-2],float); RCH={2:.042,3:.050,4:.046,5:.034}; TPR=np.array([28,6,10,12,14],float)
def solve(K,S,dl=.0036,phi0=0.,ab=1.,reach=.034):
    """hand frame = rest pose of the wrist. returns x, and the brim in that frame: edge point e, inward dir ri, front normal n (towards the palm)"""
    P0=K.rest.copy(); keep=K.P.copy(); K.P=P0.copy(); sg=1 if S=='L' else -1; w=K.h('wrist.'+S); k=[K.h(f'finger{i}-1.{S}') for i in FG]; pn=K.flex['palm.'+S]; fd=k[1]-w; fd/=np.linalg.norm(fd); pn=pn-fd*(pn@fd); pn/=np.linalg.norm(pn); rd=k[0]-k[3]; rd=rd-fd*(rd@fd)-pn*(rd@pn); rd/=np.linalg.norm(rd); r=lambda f,j:K.frad[f'finger{f}-{j}.{S}']
    def pose(x):
        K.P=P0.copy()
        for i,f in enumerate(FG): K.curl(S,f,x[i*4:i*4+3],x[i*4+3]*sg)
        t=x[16:21]; K.turn('finger1-1.'+S,fd,t[0]*sg); K.turn('finger1-1.'+S,pn,t[1]*sg)
        for j in(1,2,3): b=f'finger1-{j}.{S}'; K.turn(b,K.P[K.ix[b]][:3,:3]@K.flex[b],t[1+j])
        q=x[21:]; e=(k[0]+k[1]+k[2])/3+fd*q[0]+pn*q[1]; n=-pn+fd*q[2]+rd*q[3]; n/=np.linalg.norm(n); ri=fd+rd*(q[4]+phi0); ri=ri-n*(ri@n); ri/=np.linalg.norm(ri); return e,ri,n
    def res(x):
        e,ri,n=pose(x); R=[]; sd=lambda p:(p-e)@n; inn=lambda p:(p-e)@ri; tip=lambda f:(K.h(f'finger{f}-3.{S}')*.35+K.t(f'finger{f}-3.{S}')*.65)
        for f in FG:
            p=tip(f); R.append((sd(p)-(r(f,3)*.92+dl))*2600); R.append(min(0,inn(p)-.018)*700); R.append((inn(p)-RCH[f])*420)
            for j in(1,2,3):
                for p in(K.h(f'finger{f}-{j}.{S}'),K.t(f'finger{f}-{j}.{S}')):
                    c=smooth(-.010,.0,inn(p)); R.append(c*min(0,sd(p)-(r(f,j)*.95+dl))*2600)
        p=tip(1); R.append((sd(p)+(r(1,3)*.92+dl))*2600); R.append((inn(p)-reach*.80)*120)
        for j in(2,3):
            for p in(K.h(f'finger1-{j}.{S}'),K.t(f'finger1-{j}.{S}')): c=smooth(-.012,.002,inn(p)); R.append(c*max(0,sd(p)+(r(1,j)*.95+dl))*2600)
        R.append(max(0,inn(K.h('finger1-2.'+S))+.004)*500); R.append(((tip(1)-(tip(2)+tip(3))/2)@np.cross(n,ri))*140)
        q=(K.h(f'finger2-1.{S}')+K.h('finger1-1.'+S))/2; R.append(max(0,inn(q)+.012)*900)           # the web stays outside the edge
        for a,b in((2,3),(3,4),(4,5)):
            for j in(1,2,3): q=segdist(K.h(f'finger{a}-{j}.{S}'),K.t(f'finger{a}-{j}.{S}'),K.h(f'finger{b}-{j}.{S}'),K.t(f'finger{b}-{j}.{S}'))[0]-(r(a,j)+r(b,j))*.92; R.append(min(0,q)*2000); R.append(max(0,q-.002)*600)
        R+=list((x[:16]-PRI)/np.tile([12,10,6,3],4)); R+=list((x[16:21]-TPR)/np.array([26,24,16,14,14])); R+=[x[21]/.02,(x[22]-.012)/.012,x[23]/.35,x[24]/.22,x[25]/.18]; return np.array(R)
    best=None
    for t0,t1 in((30,0),(50,10),(10,20),(40,-20)):
        for e0 in(0,-.02): q=least_squares(res,np.r_[PRI,t0,t1,10,12,14,e0,.012,0,0,0],max_nfev=70,x_scale=np.r_[np.full(21,10.),.01,.01,.2,.2,.2],diff_step=1e-3); best=q if best is None or q.cost<best.cost else best
    x=best.x; e,ri,n=pose(x); sd=lambda p:(p-e)@n*1000; print(f'brim grip {S} cost {best.cost:.1f} fingers',[round(sd(K.t(f"finger{f}-3.{S}"))) for f in FG],'thumb',round(sd(K.t('finger1-3.'+S))),'ang',x[:21].round().astype(int).tolist()); K.P=keep; return dict(x=x,e=e-w,ri=ri,n=n)
def apply(K,S,G,e,ri,n,pole):
    """world brim: edge point e, inward direction ri, crown-side normal n"""
    sg=1 if S=='L' else -1; n=np.asarray(n,float); n=n/np.linalg.norm(n); ri=np.asarray(ri,float); ri=ri-n*(ri@n); ri/=np.linalg.norm(ri); A=np.stack([G['n'],G['ri'],np.cross(G['n'],G['ri'])],1); B=np.stack([n,ri,np.cross(n,ri)],1); R=B@A.T; wr=np.asarray(e,float)-R@G['e']; K.arm(S,wr,R,pole); x=G['x']; R0=K.P[K.ix['wrist.'+S]][:3,:3]@K.rest[K.ix['wrist.'+S]][:3,:3].T
    h=lambda b:K.rest[K.ix[b+'.'+S]][:3,3]; pn=K.flex['palm.'+S]; fd=h('finger3-1')-h('wrist'); fd/=np.linalg.norm(fd); pn=pn-fd*(pn@fd); pn/=np.linalg.norm(pn)
    for i,f in enumerate(FG): K.curl(S,f,x[i*4:i*4+3],x[i*4+3]*sg)
    t=x[16:21]; K.turn('finger1-1.'+S,R0@fd,t[0]*sg); K.turn('finger1-1.'+S,R0@pn,t[1]*sg)
    for j in(1,2,3): b=f'finger1-{j}.{S}'; K.turn(b,K.P[K.ix[b]][:3,:3]@K.flex[b],t[1+j])
    f=K.h('wrist.'+S)-K.h('lowerarm01.'+S); f/=np.linalg.norm(f); print(S,'wrist bend',round(math.degrees(math.acos(np.clip(f@(R0@fd),-1,1)))),'twist',round(K.tw[S]),'reach',round(np.linalg.norm(wr-K.h('wrist.'+S)),4)); return R
def frame(hat,M,a0,wa=.22):
    """local plane of the real (wavy) brim at angle a0: edge point, inward direction, crown-side normal (world)"""
    v=co(hat).astype(float); x,y=v[:,0]/.94,v[:,1]/1.08; r=np.hypot(x,y); a=np.arctan2(y,x); rm=r.max(); m=(r>rm-.055)&(np.abs((a-a0+math.pi)%(2*math.pi)-math.pi)<wa); q=v[m]; c=q.mean(0); n=np.linalg.svd(q-c,full_matrices=False)[2][2]; n*=np.sign(n[2]); e=np.array([rm*.94*math.cos(a0),rm*1.08*math.sin(a0),0]); e[2]=c[2]-((e-c)[:2]@n[:2])/n[2]; ri=-np.array([math.cos(a0)/.94,math.sin(a0)/1.08,0]); print('brim flatness mm',round(float(np.abs((q-c)@n).max())*1000,1)); M=np.asarray(M,float); R=M[:3,:3]; return R@e+M[:3,3],R@ri,R@n
def hatmat(c,ax):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); sx=np.array([1.,0,0]); sx=sx-ax*(sx@ax); sx/=np.linalg.norm(sx); M=np.eye(4); M[:3,:3]=np.stack([sx,np.cross(ax,sx),ax],1); M[:3,3]=c; return M
def hold(K,hat,c,ax,an=(58.,122.),phi=(0.,0.),poles=((.75,.55,-.6),(-.75,.55,-.6)),roll=(0.,0.),G=None):
    """both hands on the upper brim, backs of the hands to the viewer"""
    M=hatmat(c,ax); hat.matrix_world=Matrix(M.tolist()); out={}
    for S,a,p,ro,po in zip('LR',an,phi,roll,poles):
        g=(G or {}).get(S) or solve(K,S,phi0=p); e,ri,n=frame(hat,M,math.radians(a)); ri=skel.rotm(n,math.radians(ro))@ri; apply(K,S,g,e,ri,n,po); out[S]=g
    return out
