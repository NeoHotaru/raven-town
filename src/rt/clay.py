"""quick clay contact sheet"""
from rt.core import *
import rt.core as core
def clay(path,objs=None,views=((35,10),(90,5),(180,5),(300,25)),res=(560,560),lens=70,samples=24,own=False,zoom=1.,center=None,size=None,key=3.,bg=.25):
    sc=bpy.context.scene; gpu(); bb=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for o in (objs or [o for o in sc.objects if o.type in('MESH','CURVES')]):
        for c in o.bound_box: bb.append(o.matrix_world@Vector(c))
    bb=np.array(bb); c=(bb.min(0)+bb.max(0))/2 if center is None else np.array(center); s=np.linalg.norm(bb.max(0)-bb.min(0))/2 if size is None else size
    if not own:
        m=D.materials.new('clay'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.4,.4,.4,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45; bpy.context.view_layer.material_override=m
    w=D.worlds.new('cw'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(bg,bg,bg,1); sc.world=w
    k=sun((.5,-.6,.9),key,.15)
    r=sc.render; r.engine='CYCLES'; sc.cycles.device='GPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; r.resolution_x,r.resolution_y=res; r.image_settings.file_format='PNG'; sc.view_settings.view_transform='Standard'
    cam=camera((0,0,0),(1,0,0),lens,sensor=36); fs=[]; cam.data.clip_end=1000
    for i,(az,el) in enumerate(views):
        a,e=math.radians(az),math.radians(el); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); aim(cam,tuple(c+d*s*lens/36*2.15/zoom),tuple(c)); k.rotation_quaternion=(-(Vector(d)+Vector((-d[1],d[0],0))*.9+Vector((0,0,.8)))).to_track_quat('-Z','Y')
        f=f'{path}_{i}.png'; r.filepath=f; bpy.ops.render.render(write_still=True); fs.append(f)
    D.objects.remove(cam); D.objects.remove(k); print('CLAY',path)
