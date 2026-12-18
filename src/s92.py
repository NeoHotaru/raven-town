"""acceptance still: one mourner in the light of shot 6. --clay for a fast shape check"""
import time; from rt.core import *
from rt import mp
import mourner
clay='--clay' in sys.argv; t=time.time(); sc=reset(); gpu(); setup_render(sc,1,samples=256); SUN=Vector((-.55,.75,.30)).normalized()
if not clay: make_fog(start=2.6,a=.02,b=.06,H=2.6,z0=0,col=.20,glow=.26,sun=SUN,gpow=3,namp=.45,nscale=.25,wind=(.4,.05,0),reach=30,far=60)
s=mourner.old_farmer(fog=not clay); print('built',round(time.time()-t))
if clay:
    cl=material('Cl',lambda N:N.prin(.42,.65),fog=False)
    for x in s.out:
        if x.type=='MESH' and x.data.materials and not any(q in x.name for q in('Eye','Cornea','Tear')): x.data.materials[0]=cl
e=Vector((s.V[mp.groups(s.o,'helper-l-eye')].mean(0)+s.V[mp.groups(s.o,'helper-r-eye')].mean(0))/2); f=Vector(s.X[:3,:3]@np.array([0,-1.,0])); print('eye',e,'face',f); s.root()
if clay:
    world(lambda N,d:.12,lambda N,d:.14,1.); area((-1.6,-1.6,2.6),(0,0,1.2),.6,60); area((1.4,1.4,2.2),(0,0,1.2),.6,40); sc.view_settings.view_transform='Standard'; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'; sc.cycles.samples=40; sc.render.resolution_x=760; sc.render.resolution_y=1000; mesh('G',[(-4,-4,0),(4,-4,0),(4,4,0),(-4,4,0)],[(0,1,2,3)],material('Gr',lambda N:N.prin(.2,.9),fog=False))
    for k,(l,tt,le) in enumerate((((-1.0,-4.4,1.3),(0,-.05,.88),44),((3.2,-3.0,1.4),(0,-.05,.88),44),((-.5,-1.9,1.3),(0,-.12,1.06),50),(tuple(e+f*.9+Vector((-.1,0,.12))),tuple(e-Vector((0,0,.04))),60))): sc.camera=camera(l,tt,le,fstop=16,focus=(Vector(l)-Vector(tt)).length); sc.render.filepath=f'{ROOT}/qa/mp/farm{k}.png'; bpy.ops.render.render(write_still=True)

else:   # lit: the overcast, smoky light of shot 6
    def sky(N,d): z=N.sep(d)[2]; g_=N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(SUN)),0),4); n=N.noise(N.vm('ADD',d,(3,1,2)),2.2,7,.57,.5); return N.mul(N.add(.15,N.mul(g_,.34)),N.mr(n,.34,.66,.45,1.5))
    world(sky,lambda N,d:N.add(N.mr(N.sep(d)[2],-.15,1,.05,.34),N.mul(N.math('POWER',N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(SUN)),0),3),.7)),1.); sun(SUN,1.5,.25)
    from rt import yard,nature as nt
    rng=np.random.default_rng(5); hf=lambda x,y:.05*fbm(P3(x,y)*.6,3,1)*smooth(.3,1.2,np.hypot(x,y))-.012
    yard.ground(hf,lambda x,y:.25+.5*smooth(.2,-.3,fbm(P3(x*1.5,y*1.5),3,8)),(-6,7,-5,12),.05); yard.graves(rng,hf,60,(-5,6),(2.2,11),lambda x,y:abs(x+.2)>.75 or y>4,mind=1.5,vox=.018)
    c=Vector((e.x-.02,e.y,e.z)); area(c+Vector((-1.1,-1.5,.75)),c,.9,19); area((-1.9,-2.6,1.9),(0,-.1,1.05),1.8,34); EY=D.collections.new('EyesOnly'); [EY.objects.link(x) for x in sc.objects if x.type=='MESH' and x.name.split('.')[0] in('EyeBall','Cornea','Tear','Caruncle')]
    H1=camera((-.66,-2.36,1.42),(.01,-.15,1.240),43,fstop=4.,focus=2.); H1.data.dof.focus_distance=(H1.location-e).length-.03; l=H1.location; v_=(l-e).normalized(); n_=(v_+Vector((-.16,0,-.10))).normalized(); E=area(e+(2*v_.dot(n_)*n_-v_).normalized()*.9,e,.07,.16); E.light_linking.receiver_collection=EY
    H2=camera((-1.55,-5.4,1.30),(.02,-.05,.86),50,fstop=5.6,focus=5.5); H2.data.dof.focus_distance=(H2.location-e).length; H3=camera(tuple(e+Vector((-.42,-1.02,.06))),tuple(e+Vector((0,0,-.045))),80,fstop=5.6,focus=1.); H3.data.dof.focus_distance=(H3.location-e).length-.015; H4=camera((-.42,-1.50,1.12),(.035,-.30,.915),68,fstop=6.3,focus=1.24)
    for i,(k,cm) in enumerate((('half',H1),('full',H2),('face',H3),('hands',H4))): m=sc.timeline_markers.new(k,frame=i+1); m.camera=cm
    sc.camera=H1; sc.frame_end=4; save(92)
