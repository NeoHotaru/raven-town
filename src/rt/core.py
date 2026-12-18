import bpy, sys, os, math, numpy as np
ROOT=os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/'))
for p in (ROOT+'/lib/bpy313',ROOT+'/src'):
    if p not in sys.path: sys.path.insert(0,p)
from mathutils import Vector, Matrix, Euler, Quaternion
from rt.timing import *
D=bpy.data
# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=FPS; sc.frame_start=1
    return sc
def setup_render(sc,frames,samples=128,mblur=False,adapt=.02,bounces=6,res=(W,H)):
    sc.frame_start=1; sc.frame_end=frames
    r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=res; r.resolution_percentage=100
    r.use_persistent_data=True
    c=sc.cycles; c.device='GPU'
    c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=adapt; c.adaptive_min_samples=24
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True
    c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'
    c.max_bounces=bounces; c.diffuse_bounces=min(3,bounces); c.glossy_bounces=min(4,bounces); c.transmission_bounces=bounces; c.transparent_max_bounces=24
    c.volume_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False
    c.sample_clamp_indirect=4.0; c.sample_clamp_direct=0
    c.use_animated_seed=True; c.blur_glossy=.5
    r.use_motion_blur=mblur; r.motion_blur_shutter=.5
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=False
    vl=sc.view_layers[0]
    a=vl.aovs.add(); a.name='RED'; a.type='VALUE'
    r.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(r.image_settings,'media_type') else r.image_settings.file_format
    r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='DWAA'
    c.texture_limit_render='OFF' if hasattr(c,'texture_limit_render') else None
def gpu():
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'; p.get_devices()
    for d in p.devices: d.use=(d.type=='OPTIX')
def link(o,col=None):
    (col or bpy.context.scene.collection).objects.link(o); return o
def coll(name,hide=False):
    c=D.collections.new(name); bpy.context.scene.collection.children.link(c)
    if hide: c.hide_render=True; c.hide_viewport=True
    return c
def mesh(name,v,f,mat=None,smooth=True,col=None,uv=None,linkit=True):
    me=D.meshes.new(name); v=np.asarray(v,dtype=np.float32)
    if isinstance(f,np.ndarray):
        k=f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
        me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel())
        me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32))
        me.update(calc_edges=True); me.validate()
    else:
        me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); idx=np.zeros(len(me.loops),dtype=np.int32); me.loops.foreach_get('vertex_index',idx)
        l.data.foreach_set('uv',np.asarray(uv,dtype=np.float32)[idx].ravel())
    o=D.objects.new(name,me)
    if mat:
        for m in (mat if isinstance(mat,(list,tuple)) else [mat]): me.materials.append(m)
    if linkit: link(o,col)
    return o
def attr(o,name,data,typ='FLOAT',dom='POINT'):
    a=o.data.attributes.new(name,typ,dom)
    a.data.foreach_set('vector' if typ=='FLOAT_VECTOR' else 'value',np.asarray(data,dtype=np.int32 if typ=='INT' else np.float32).ravel()); return a
def co(o):
    a=np.zeros(len(o.data.vertices)*3,dtype=np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def vnor(o):
    a=np.zeros(len(o.data.vertices)*3,dtype=np.float32); o.data.vertex_normals.foreach_get('vector',a); return a.reshape(-1,3)
def setco(o,v): o.data.vertices.foreach_set('co',np.asarray(v,dtype=np.float32).ravel()); o.data.update()
def grid_faces(nu,nv,wrapu=False,wrapv=False):
    """verts indexed [u*nv+v]"""
    U=nu if wrapu else nu-1; V=nv if wrapv else nv-1
    u,v=np.meshgrid(np.arange(U),np.arange(V),indexing='ij'); u=u.ravel(); v=v.ravel()
    a=u*nv+v; b=((u+1)%nu)*nv+v; c=((u+1)%nu)*nv+(v+1)%nv; d=u*nv+(v+1)%nv
    return np.stack([a,b,c,d],1)
def empty(name,loc=(0,0,0)):
    e=D.objects.new(name,None); e.location=loc; return link(e)
def parent(o,p,keep=False): o.parent=p; return o
def dup(o,loc=None,rot=None,scale=None,col=None):
    n=D.objects.new(o.name+'_i',o.data); n.matrix_world=o.matrix_world.copy()
    if loc is not None: n.location=loc
    if rot is not None: n.rotation_euler=rot
    if scale is not None: n.scale=(scale,)*3 if np.isscalar(scale) else scale
    for m in o.modifiers:
        pass
    return link(n,col)
# ---------------------------------------------------------------- node DSL
class NT:
    def __init__(s,tree): s.t=tree; s.n=tree.nodes; s.l=tree.links
    def new(s,typ,**kw):
        x=s.n.new(typ)
        for k,v in kw.items(): setattr(x,k,v)
        return x
    def put(s,sock,val):
        if val is None: return
        if isinstance(val,bpy.types.NodeSocket): s.l.new(val,sock)
        elif isinstance(val,bpy.types.Node): s.l.new(val.outputs[0],sock)
        else:
            if sock.type=='RGBA' and np.isscalar(val): val=(val,val,val,1)
            elif sock.type=='RGBA' and len(val)==3: val=(*val,1)
            elif sock.type=='VECTOR' and np.isscalar(val): val=(val,)*3
            sock.default_value=val
    def math(s,op,a,b=None,c=None,clamp=False):
        x=s.new('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)): s.put(x.inputs[i],v)
        return x.outputs[0]
    def add(s,a,b): return s.math('ADD',a,b)
    def sub(s,a,b): return s.math('SUBTRACT',a,b)
    def mul(s,a,b): return s.math('MULTIPLY',a,b)
    def div(s,a,b): return s.math('DIVIDE',a,b)
    def vm(s,op,a,b=None,scale=None,out=0):
        x=s.new('ShaderNodeVectorMath',operation=op); s.put(x.inputs[0],a)
        if b is not None: s.put(x.inputs[1],b)
        if scale is not None: s.put(x.inputs['Scale'],scale)
        return x.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else x.outputs[0]
    def sep(s,v): x=s.new('ShaderNodeSeparateXYZ'); s.put(x.inputs[0],v); return x.outputs
    def comb(s,a=0,b=0,c=0):
        x=s.new('ShaderNodeCombineXYZ')
        for i,v in enumerate((a,b,c)): s.put(x.inputs[i],v)
        return x.outputs[0]
    def noise(s,vec,scale=1,detail=4,rough=.5,dist=0,w=None,typ='FBM',color=False,lac=2):
        x=s.new('ShaderNodeTexNoise',noise_dimensions='4D' if w is not None else '3D',noise_type=typ)
        s.put(x.inputs['Vector'],vec); s.put(x.inputs['Scale'],scale); s.put(x.inputs['Detail'],detail); s.put(x.inputs['Roughness'],rough); s.put(x.inputs['Distortion'],dist); s.put(x.inputs['Lacunarity'],lac)
        if w is not None: s.put(x.inputs['W'],w)
        if typ!='FBM': x.normalize=True if hasattr(x,'normalize') else None
        return x.outputs[1] if color else x.outputs[0]
    def voro(s,vec,scale=1,feature='F1',rand=1,out='Distance',smooth=None,metric='EUCLIDEAN'):
        x=s.new('ShaderNodeTexVoronoi',feature=feature); 
        if feature in('F1','F2','SMOOTH_F1'): x.distance=metric
        s.put(x.inputs['Vector'],vec); s.put(x.inputs['Scale'],scale); s.put(x.inputs['Randomness'],rand)
        if smooth is not None: s.put(x.inputs['Smoothness'],smooth)
        return x.outputs[out]
    def ramp(s,fac,stops,interp='LINEAR'):
        x=s.new('ShaderNodeValToRGB'); s.put(x.inputs[0],fac); e=x.color_ramp.elements; x.color_ramp.interpolation=interp
        while len(e)<len(stops): e.new(.5)
        for el,(p,v) in zip(e,stops): el.position=p; el.color=(v,v,v,1) if np.isscalar(v) else (*v,1)
        return x.outputs[0]
    def mr(s,v,a,b,c,d,smooth=False,clamp=True):
        x=s.new('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR',clamp=clamp) 
        for i,q in enumerate((v,a,b,c,d)): s.put(x.inputs[i],q)
        return x.outputs[0]
    def mix(s,f,a,b,blend='MIX'):
        x=s.new('ShaderNodeMix',data_type='RGBA',blend_type=blend)
        s.put(x.inputs[0],f); s.put(x.inputs[6],a); s.put(x.inputs[7],b); return x.outputs[2]
    def mixf(s,f,a,b):
        x=s.new('ShaderNodeMix',data_type='FLOAT'); s.put(x.inputs[0],f); s.put(x.inputs[2],a); s.put(x.inputs[3],b); return x.outputs[0]
    def mixsh(s,f,a,b): x=s.new('ShaderNodeMixShader'); s.put(x.inputs[0],f); s.put(x.inputs[1],a); s.put(x.inputs[2],b); return x.outputs[0]
    def addsh(s,a,b): x=s.new('ShaderNodeAddShader'); s.put(x.inputs[0],a); s.put(x.inputs[1],b); return x.outputs[0]
    def emit(s,col,st=1): x=s.new('ShaderNodeEmission'); s.put(x.inputs[0],col); s.put(x.inputs[1],st); return x.outputs[0]
    def bump(s,h,strength=.5,dist=.01,nrm=None):
        x=s.new('ShaderNodeBump'); s.put(x.inputs['Height'],h); s.put(x.inputs['Strength'],strength); s.put(x.inputs['Distance'],dist); s.put(x.inputs['Normal'],nrm); return x.outputs[0]
    def attr(s,name,out='Fac',typ='GEOMETRY'): x=s.new('ShaderNodeAttribute',attribute_name=name,attribute_type=typ); return x.outputs[out]
    def obj(s): return s.new('ShaderNodeTexCoord').outputs['Object']
    def uv(s): return s.new('ShaderNodeTexCoord').outputs['UV']
    def pos(s): return s.new('ShaderNodeNewGeometry').outputs['Position']
    def geo(s,o): return s.new('ShaderNodeNewGeometry').outputs[o]
    def mapping(s,v,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1)):
        x=s.new('ShaderNodeMapping'); s.put(x.inputs[0],v); x.inputs[1].default_value=loc; x.inputs[2].default_value=rot; s.put(x.inputs[3],scale); return x.outputs[0]
    def rnd(s): return s.new('ShaderNodeObjectInfo').outputs['Random']
    def time(s,k=1.0):
        x=s.new('ShaderNodeValue'); d=x.outputs[0].driver_add('default_value').driver; d.type='SCRIPTED'; d.expression=f'frame/24*{k}'; return x.outputs[0]
    def prin(s,base=.5,rough=.6,spec=.5,normal=None,metal=0,sss=0,sssr=(.01,.01,.01),sssc=1,trans=0,ior=1.5,sheen=0,sheenr=.5,coat=0,coatr=.1,alpha=None,aniso=0,emit=None,emitc=1):
        x=s.new('ShaderNodeBsdfPrincipled'); i=x.inputs
        s.put(i['Base Color'],base); s.put(i['Roughness'],rough); s.put(i['Specular IOR Level'],spec); s.put(i['Normal'],normal); s.put(i['Metallic'],metal); s.put(i['IOR'],ior)
        s.put(i['Subsurface Weight'],sss); i['Subsurface Radius'].default_value=sssr; i['Subsurface Scale'].default_value=sssc
        s.put(i['Transmission Weight'],trans); s.put(i['Sheen Weight'],sheen); s.put(i['Sheen Roughness'],sheenr); s.put(i['Coat Weight'],coat); s.put(i['Coat Roughness'],coatr); s.put(i['Alpha'],alpha); s.put(i['Anisotropic'],aniso)
        if emit is not None: s.put(i['Emission Strength'],emit); s.put(i['Emission Color'],emitc)
        return x.outputs[0]
# ---------------------------------------------------------------- atmosphere
class Fog: pass
FOG=None
def make_fog(a=.0,b=.03,H=3.,z0=0.,col=.5,glow=.0,sun=(0,1,.1),gpow=6,namp=.0,nscale=.12,wind=(.3,0,0),reach=60,far=600,vgrad=0.,start=0.):
    """group: in Position -> Fac, Color (grey radiance). Analytic exponential height fog + 3 noise taps along the view ray"""
    global FOG
    g=D.node_groups.new('FogField','ShaderNodeTree')
    g.interface.new_socket('P',in_out='INPUT',socket_type='NodeSocketVector')
    g.interface.new_socket('Fac',in_out='OUTPUT',socket_type='NodeSocketFloat'); g.interface.new_socket('Rad',in_out='OUTPUT',socket_type='NodeSocketFloat')
    N=NT(g); I=N.new('NodeGroupInput'); O=N.new('NodeGroupOutput')
    vt=N.new('ShaderNodeVectorTransform',vector_type='POINT',convert_from='CAMERA',convert_to='WORLD'); vt.inputs[0].default_value=(0,0,0)
    C=vt.outputs[0]; V=N.vm('SUBTRACT',I.outputs[0],C); L=N.vm('LENGTH',V); d=N.vm('NORMALIZE',V)
    cz=N.sep(C)[2]; pz=N.sep(I.outputs[0])[2]
    ex=lambda z: N.math('EXPONENT',N.math('MINIMUM',N.div(N.sub(z0,z),H),4.))
    dz=N.sub(pz,cz); near=N.math('LESS_THAN',N.math('ABSOLUTE',dz),.03*H); x=N.div(dz,H)   # series where the closed form is 0/0 (level rays), or the horizon shows as a line
    q0=N.div(N.sub(ex(cz),ex(pz)),N.add(dz,N.mul(near,H))); q1=N.mul(N.div(ex(cz),H),N.sub(1,N.mul(x,N.sub(.5,N.div(x,6)))))
    hb=N.mul(N.mul(b*H,L),N.mixf(near,q0,q1))
    tau=N.add(N.mul(a,L),hb)
    if start: tau=N.mul(tau,N.div(N.math('MAXIMUM',N.sub(L,start),0.),N.math('MAXIMUM',L,.01)))
    if namp>0:
        t=N.time(1.); w=N.vm('SCALE',wind,scale=t); R=N.math('MINIMUM',L,reach); acc=None
        for k in (.3,.6,.92):
            p=N.vm('ADD',N.vm('ADD',C,N.vm('SCALE',d,scale=N.mul(R,k))),w)
            p=N.mapping(p,scale=(1,1,1.9))
            n=N.noise(p,nscale,4,.55,.35,w=N.mul(t,.06)); acc=n if acc is None else N.add(acc,n)
        n=N.add(N.mul(N.sub(N.div(acc,3),.5),namp*4),1.); n=N.math('MAXIMUM',n,.12); tau=N.mul(tau,n)
    fac=N.sub(1,N.math('EXPONENT',N.mul(tau,-1)))
    N.l.new(fac,O.inputs[0])
    s=Vector(sun).normalized(); dt=N.math('MAXIMUM',N.vm('DOT_PRODUCT',d,tuple(s)),0.)
    rad=N.add(col,N.mul(glow,N.math('POWER',dt,gpow)))
    if vgrad: rad=N.mul(rad,N.math('MAXIMUM',N.add(1,N.mul(N.sep(d)[2],vgrad)),.05))
    N.l.new(rad,O.inputs[1])
    w=D.node_groups.new('FogShade','ShaderNodeTree')
    w.interface.new_socket('Shader',in_out='INPUT',socket_type='NodeSocketShader'); w.interface.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader')
    N=NT(w); I=N.new('NodeGroupInput'); O=N.new('NodeGroupOutput'); f=N.new('ShaderNodeGroup'); f.node_tree=g
    N.l.new(N.pos(),f.inputs[0]); lp=N.new('ShaderNodeLightPath').outputs['Is Camera Ray']
    N.l.new(N.mixsh(N.mul(f.outputs[0],lp),I.outputs[0],N.emit(f.outputs[1],1)),O.inputs[0])
    FOG=dict(field=g,shade=w,far=far); return FOG
def world(camsky,light,lightstr=1.):
    """camsky(N,dir)->grey radiance for camera rays, light(N,dir)-> radiance for lighting rays"""
    w=D.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); N=NT(w.node_tree)
    d=N.new('ShaderNodeTexCoord').outputs['Generated']; sky=camsky(N,d)
    if FOG:
        vt=N.new('ShaderNodeVectorTransform',vector_type='POINT',convert_from='CAMERA',convert_to='WORLD'); vt.inputs[0].default_value=(0,0,0)
        P=N.vm('ADD',vt.outputs[0],N.vm('SCALE',d,scale=FOG['far'])); f=N.new('ShaderNodeGroup'); f.node_tree=FOG['field']; N.l.new(P,f.inputs[0])
        sky=N.mixf(f.outputs[0],sky,f.outputs[1])
    li=N.mul(light(N,d),lightstr); lp=N.new('ShaderNodeLightPath').outputs['Is Camera Ray']
    b=N.new('ShaderNodeBackground'); N.l.new(N.mixf(lp,li,sky),b.inputs[0]); o=N.new('ShaderNodeOutputWorld'); N.l.new(b.outputs[0],o.inputs[0])
    w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=512
    return w
def material(name,build,red=False,fog=True,disp=None,fogk=1.):
    """build(N)-> shader socket (or (shader, displacement_socket))"""
    m=D.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); N=NT(m.node_tree)
    r=build(N); dsp=None
    if isinstance(r,tuple): r,dsp=r
    o=N.new('ShaderNodeOutputMaterial')
    if red:
        a=N.new('ShaderNodeOutputAOV'); a.aov_name='RED'; a.inputs['Value'].default_value=1.0 if red is True else 0
        if red is not True: N.put(a.inputs['Value'],red(N))
    if fog and FOG:
        f=N.new('ShaderNodeGroup'); f.node_tree=FOG['shade']; N.l.new(r,f.inputs[0]); r=f.outputs[0] if fogk>=1 else N.mixsh(fogk,r,f.outputs[0])
    N.l.new(r,o.inputs[0])
    if dsp is not None: N.l.new(dsp,o.inputs[2]); m.displacement_method='BOTH'
    m.cycles.emission_sampling='NONE' if fog and FOG else 'AUTO'
    return m
# ---------------------------------------------------------------- camera & lights
def camera(loc,target,lens=32,fstop=None,focus=None,sensor=22.0,roll=0):
    c=D.cameras.new('Cam'); o=link(D.objects.new('Cam',c)); c.sensor_width=sensor; c.lens=lens; c.clip_start=.01; c.clip_end=5000
    aim(o,loc,target,roll)
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus if focus else (Vector(target)-Vector(loc)).length; c.dof.aperture_blades=9; c.dof.aperture_rotation=.2
    bpy.context.scene.camera=o; return o
def aim(o,loc,target,roll=0):
    o.location=loc; q=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'
    o.rotation_quaternion=q@Quaternion((0,0,1),roll)
def key_cam(o,fn,frames):
    """fn(f)->(loc,target,roll)"""
    last=None
    for f in range(0,frames+2):
        aim(o,*fn(f)); q=o.rotation_quaternion.copy()
        if last is not None and q.dot(last)<0: q.negate(); o.rotation_quaternion=q
        last=q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
def sun(dir,st,angle=.1):
    l=D.lights.new('Sun','SUN'); l.energy=st; l.angle=angle; o=link(D.objects.new('Sun',l)); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(-Vector(dir)).to_track_quat('-Z','Y'); return o
def area(loc,target,size,power,shape='RECTANGLE',sizey=None,spread=math.pi):
    l=D.lights.new('Area','AREA'); l.energy=power; l.shape=shape; l.size=size; l.size_y=sizey or size; l.spread=spread
    o=link(D.objects.new('Area',l)); aim(o,loc,target); o.visible_camera=False; return o
def point(loc,power,r=.02):
    l=D.lights.new('Pt','POINT'); l.energy=power; l.shadow_soft_size=r; o=link(D.objects.new('Pt',l)); o.location=loc; return o
# ---------------------------------------------------------------- scatter (instances from numpy)
_scat=None
def scatter(name,variants,pos,rot,scale,idx,mat=None,sway=None,col=None):
    """variants: list of objects (moved into hidden collection). rot Nx3 euler, scale N or Nx3. sway=(amp,freq,spatial)"""
    vc=D.collections.new(name+'_v')
    for i,o in enumerate(variants):
        for c in list(o.users_collection): c.objects.unlink(o)
        o.name=f'{name}_{i:03d}'; vc.objects.link(o); o.location=(0,0,0)
    me=D.meshes.new(name); pos=np.asarray(pos,dtype=np.float32); me.vertices.add(len(pos)); me.vertices.foreach_set('co',pos.ravel())
    o=link(D.objects.new(name,me),col); n=len(pos)
    scale=np.asarray(scale,dtype=np.float32); scale=np.repeat(scale[:,None],3,1) if scale.ndim==1 else scale
    attr(o,'rot',rot,'FLOAT_VECTOR'); attr(o,'scl',scale,'FLOAT_VECTOR'); attr(o,'idx',idx,'INT')
    g=D.node_groups.new(name,'GeometryNodeTree'); g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=NT(g); I=N.new('NodeGroupInput'); O=N.new('NodeGroupOutput')
    ci=N.new('GeometryNodeCollectionInfo'); ci.inputs[0].default_value=vc; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    ip=N.new('GeometryNodeInstanceOnPoints')
    def na(nm,t): x=N.new('GeometryNodeInputNamedAttribute',data_type=t); x.inputs[0].default_value=nm; return x.outputs[0]
    N.l.new(I.outputs[0],ip.inputs['Points']); N.l.new(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True
    N.l.new(na('idx','INT'),ip.inputs['Instance Index']); N.l.new(na('scl','FLOAT_VECTOR'),ip.inputs['Scale'])
    r=na('rot','FLOAT_VECTOR')
    e2r=N.new('FunctionNodeEulerToRotation'); N.l.new(r,e2r.inputs[0]); N.l.new(e2r.outputs[0],ip.inputs['Rotation']); last=ip.outputs[0]
    if sway:
        amp,freq,sp=sway[:3]; p=N.new('GeometryNodeInputPosition').outputs[0]; t=N.new('GeometryNodeInputSceneTime').outputs['Seconds']
        nz=N.new('ShaderNodeTexNoise',noise_dimensions='4D'); N.put(nz.inputs['Vector'],N.vm('ADD',p,N.vm('SCALE',(sway[3] if len(sway)>3 else (-1.6,.2,0)),scale=t))); nz.inputs['Scale'].default_value=sp; nz.inputs['Detail'].default_value=2; N.put(nz.inputs['W'],N.mul(t,freq))
        v=N.vm('SCALE',N.vm('SUBTRACT',nz.outputs[1],(.5,.5,.5)),scale=amp*2); v=N.vm('MULTIPLY',v,(1,1,0))
        ri=N.new('GeometryNodeRotateInstances'); ri.inputs['Local Space'].default_value=False; N.l.new(last,ri.inputs[0]); e=N.new('FunctionNodeEulerToRotation'); N.l.new(v,e.inputs[0]); N.l.new(e.outputs[0],ri.inputs['Rotation']); N.l.new(N.new('GeometryNodeInputPosition').outputs[0],ri.inputs['Pivot Point']); last=ri.outputs[0]
    N.l.new(last,O.inputs[0])
    m=o.modifiers.new('scatter','NODES'); m.node_group=g
    return o
def hair(name,P,r0,r1=None,mat=None,col=None,shape=.6,rad=None):
    """P: (N,K,3) array; hair curves object"""
    P=np.asarray(P,dtype=np.float32); n,k,_=P.shape
    h=D.hair_curves.new(name); h.add_curves([k]*n); h.attributes['position'].data.foreach_set('vector',P.ravel())
    if rad is None:
        t=np.linspace(0,1,k)[None,:]; r0=np.broadcast_to(np.asarray(r0,dtype=np.float32).reshape(-1,1),(n,1)); r1=r0*.15 if r1 is None else r1
        rad=r0+(r1-r0)*t**(1/shape)
    ra=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.asarray(rad,dtype=np.float32).ravel())
    o=D.objects.new(name,h)
    if mat: h.materials.append(mat)
    return link(o,col)
def save(n): bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/blends/S{n:02d}.blend',compress=True)
# ---------------------------------------------------------------- numpy noise
def _h(ix,iy,iz,s):
    n=(ix*374761393+iy*668265263+iz*2147483647+s*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
def vnoise(p,seed=0):
    p=np.asarray(p,dtype=np.float64); i=np.floor(p).astype(np.int64); f=p-i; f=f*f*f*(f*(f*6-15)+10); r=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                r=r+_h(i[...,0]+a,i[...,1]+b,i[...,2]+c,seed)*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return r*2-1
def fbm(p,oct=4,seed=0,gain=.5,lac=2.03):
    p=np.asarray(p,dtype=np.float64); a=1;s=0;t=0
    for o in range(oct): s=s+a*vnoise(p,seed+o*17); t+=a; a*=gain; p=p*lac+11.3
    return s/t
def P3(x,y,z=0): x,y=np.broadcast_arrays(x,y); return np.stack([x,y,np.broadcast_to(z,x.shape)],-1)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rotm(ax,ang):
    return np.array(Matrix.Rotation(ang,3,ax))
def catmull(pts,n):
    """resample control points (K,D) to n samples with centripetal-ish catmull-rom"""
    p=np.asarray(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); K=len(p)-3
    t=np.linspace(0,K-1e-6,n); i=t.astype(int); u=(t-i)[:,None]; a,b,c,d=p[i],p[i+1],p[i+2],p[i+3]
    return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u**2+(-a+3*b-3*c+d)*u**3)
