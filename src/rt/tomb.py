from rt.core import *
from rt.sdf import Sculpt
from scipy import ndimage
FONT=ROOT+'/assets/fonts/IMFeENsc28P.ttf'
def text_mask(txt,capw,res=.0008,font=FONT,space=1.0):
    """signed distance (m) to the outline of txt, total width capw. returns (sdf[z,x], res, w, h)"""
    c=D.curves.new('t','FONT'); c.body=txt; c.font=D.fonts.load(font); c.align_x='CENTER'; c.space_character=space; c.resolution_u=8; o=link(D.objects.new('t',c)); bpy.context.view_layer.update(); me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); v=np.array([x.co[:2] for x in me.vertices]); t=np.array([x.vertices[:] for x in me.loop_triangles]); D.objects.remove(o)
    k=capw/np.ptp(v[:,0]); v=(v-[(v[:,0].max()+v[:,0].min())/2,0])*k; pad=.03; x0,x1=v[:,0].min()-pad,v[:,0].max()+pad; z0,z1=v[:,1].min()-pad,v[:,1].max()+pad; nx,nz=int((x1-x0)/res),int((z1-z0)/res); m=np.zeros((nz,nx),bool)
    for a,b,c_ in v[t]:
        lo=np.floor((np.minimum(np.minimum(a,b),c_)-[x0,z0])/res).astype(int)-1; hi=np.ceil((np.maximum(np.maximum(a,b),c_)-[x0,z0])/res).astype(int)+1; X,Z=np.meshgrid(x0+np.arange(lo[0],hi[0])*res,z0+np.arange(lo[1],hi[1])*res); f=lambda p,q:(q[0]-p[0])*(Z-p[1])-(q[1]-p[1])*(X-p[0]); e1,e2,e3=f(a,b),f(b,c_),f(c_,a); ins=((e1>=0)&(e2>=0)&(e3>=0))|((e1<=0)&(e2<=0)&(e3<=0)); m[max(lo[1],0):hi[1],max(lo[0],0):hi[0]]|=ins[max(-lo[1],0):,max(-lo[0],0):][:max(0,nz-max(lo[1],0)),:max(0,nx-max(lo[0],0))]
    sd=(ndimage.distance_transform_edt(~m)-ndimage.distance_transform_edt(m))*res; return sd,res,x0,z0,x1,z1
def build(mat,vox=.0034,detail=True):
    """front face at y=-.075, foot buried, wheel cross centre at z=1.40"""
    CZ=1.40; S=Sculpt((-.56,-.20,-.35),(.56,.20,1.80),vox); w=.465; d=.078
    S.box((0,0,.36),(w,d,.71),.012); S.ell((0,0,1.02),(.30,d*.97,.135),.05,p=5)                                   # slab + shouldered top
    S.box((-w,0,1.13),(.17,.3,.085),.07,.0,'cut'); S.box((w,0,1.13),(.17,.3,.085),.07,.0,'cut')                   # cusped shoulders
    S.box((0,0,.02),(w+.06,d+.055,.11),.015,.0)                                                                     # plinth
    R0=.225;rb=.036
    S.field(lambda X,Y,Z:np.maximum(np.abs(np.hypot(X,Z-CZ)-R0)-rb,np.abs(Y)-.050)-.004,k=.012)                  # wheel
    def arm(X,Y,Z): # flared arms
        x=np.abs(X); z=np.abs(Z-CZ); ax=np.maximum(x-.305,z-(.040+.026*(x/.3)**2)); az=np.maximum(z-np.where(Z>CZ,.315,.40),x-(.042+.026*(z/.3)**2)); return np.maximum(np.minimum(ax,az),np.abs(Y)-.066)-.006
    S.field(arm,k=.008)
    S.field(lambda X,Y,Z:np.sqrt(X**2+(Z-CZ)**2+((np.abs(Y)-.052)*1.2)**2)-.047,k=.010)                           # boss
    if detail:
        # incised line following the arms and the slab border
        S.field(lambda X,Y,Z:np.maximum(np.abs(np.minimum(np.maximum(np.abs(X)-.268,np.abs(Z-CZ)-(.021+.026*(np.abs(X)/.3)**2)),np.maximum(np.abs(Z-CZ)-.278,np.abs(X)-(.023+.026*((Z-CZ)/.3)**2))))-.0042,Y+.0605),'cut',.004)
        S.field(lambda X,Y,Z:np.maximum(np.abs(np.maximum(np.abs(X)-(w-.045),np.abs(Z-.50)-.385))-.0055,Y+d-.0065),'cut',.004)
        # V-cut lettering
        for (txt,wd,z) in (('MRS. ANDERSON',.79,.575),):
            sd,res,x0,z0,x1,z1=text_mask(txt,wd); sl,X=S._sub((x0,-d-.03,z+z0),(x1,-d+.03,z+z1),0); px=(X[0]-x0)/res; pz=(X[2]-z-z0)/res; q=ndimage.map_coordinates(sd,[pz,px],order=1,mode='nearest')
            wob=.0011*fbm(np.stack([X[0][:,0,:]*38,X[2][:,0,:]*38,0*X[0][:,0,:]],-1),3,4)[:,None,:]; q=q+wob-.0013; dp=X[1]+d; cut=np.maximum((q*1.25+dp)/1.6,dp-.0150)    # dp>0 = below the face
            S._comb(sl,np.maximum(cut,-(dp+.03)).astype(np.float32),.0012,'cut')
    r=np.random.default_rng(6)  # chips on the arrises
    for k in range(30):
        side=r.integers(0,3); s=r.choice([-1,1])
        if side==0: c=(s*(w+.004),-d+r.uniform(-.004,.004),r.uniform(.12,1.0))
        elif side==1: a=r.uniform(0,6.28); c=((R0+rb)*np.cos(a),-.054,CZ+(R0+rb)*np.sin(a))
        else: c=(s*r.uniform(.08,.30),-.070,CZ+r.choice([-1,1])*.058) if r.uniform()<.5 else (s*.058,-.070,CZ+r.uniform(-.3,.3))
        S.ell(c,(r.uniform(.010,.034),r.uniform(.005,.012),r.uniform(.012,.030)),.008,'cut',rot=(r.uniform(0,3),r.uniform(0,3),0))
    S.ell((.33,-.07,1.425),(.05,.035,.03),.004,'cut',rot=(0,.5,0)); S.chain([(-.47,-.085,.31),(-.36,-.082,.34),(-.30,-.083,.30),(-.21,-.081,.325)],[.006,.004,.0035,.001],.003,'cut')  # broken arm corner, crack
    S.warp(lambda p:.0032*fbm(p*7,3,3)+.0016*fbm(p*26,3,5)+.0010*np.maximum(0,fbm(p*70,2,9)),.03); o=S.mesh('Anderson',mat)
    v=co(o); e=np.zeros(len(v))
    if detail:
        sd,res,x0,z0,x1,z1=text_mask('MRS. ANDERSON',.79); q=ndimage.map_coordinates(sd,[(v[:,2]-.575-z0)/res,(v[:,0]-x0)/res],order=1,mode='constant',cval=.05); e=smooth(.0030,-.0002,q)*(v[:,1]<-.05)
    attr(o,'eng',e); return o
def stonemat(fog=True):
    def b(N):
        p=N.obj(); z=N.sep(p)[2]; n=N.noise(p,3.2,7,.62); n2=N.noise(p,26,6,.7); n3=N.noise(p,120,3,.6); st=N.noise(N.mapping(p,scale=(9,9,.8)),1.6,5,.62); pt=N.geo('Pointiness'); cav=N.mr(pt,.470,.50,0,1); ed=N.mr(pt,.505,.55,0,1)
        c=N.mixf(N.mr(N.add(N.mul(n,.6),N.mul(n2,.4)),.33,.66,0,1),.105,.30); c=N.mul(c,N.mr(st,.35,.62,.45,1.)); c=N.mul(c,N.mixf(cav,.30,1.)); c=N.add(c,N.mul(ed,.07)); c=N.mul(c,N.mixf(N.attr('eng'),1.,.16)); li=N.mr(N.noise(p,7,6,.75,.6),.595,.66,0,.75); c=N.mixf(N.mul(li,N.sub(1,N.attr('eng'))),c,.42); dk=N.mr(N.noise(N.vm('ADD',p,(5,3,1)),4.5,6,.7),.58,.72,0,.75); c=N.mixf(dk,c,.035); c=N.mul(c,N.mr(z,.02,.35,.45,1.)); pit=N.voro(p,75,'F1'); h=N.add(N.add(N.mul(n2,.8),N.mul(n3,.35)),N.mul(N.mr(pit,0,.3,0,1),.22)); return N.prin(c,.80,.3,normal=N.bump(h,.55,.006))
    return material('TombStone',b,fog=fog)
if __name__=='__main__':
    from rt.clay import clay
    reset(); o=build(stonemat(False)); print(len(o.data.polygons)); clay(ROOT+'/qa/tomb',views=((-75,5),(-100,0)),own=True,res=(900,1100),zoom=1.1,samples=48,key=3)
