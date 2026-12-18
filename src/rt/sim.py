from rt.core import *
def play(o,arr,f0=1):
    """bake per-frame coords (F,N,3) as absolute shape keys"""
    k=o.shape_key_add(name='f0'); ks=o.data.shape_keys; ks.use_relative=False
    k.data.foreach_set('co',arr[0].astype(np.float32).ravel()); k.interpolation='KEY_LINEAR'; pos=[k.frame]
    for i in range(1,len(arr)):
        ks.eval_time=0; q=o.shape_key_add(name=f'f{i}',from_mix=False); q.data.foreach_set('co',arr[i].astype(np.float32).ravel()); q.interpolation='KEY_LINEAR'; pos.append(q.frame)
    for i in range(len(arr)):
        ks.eval_time=pos[i]; ks.keyframe_insert('eval_time',frame=f0+i)
    for fc in _fc(ks):
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
def _fc(idb):
    a=idb.animation_data.action
    try: return list(a.fcurves)
    except Exception: pass
    out=[]
    for l in a.layers:
        for s in l.strips:
            for b in s.channelbags: out+=list(b.fcurves)
    return out
def linear(idb):
    for fc in _fc(idb):
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
def cloth(o,frames,pin=None,colliders=(),quality=8,mass=.3,tension=15,shear=5,bend=.5,air=1.,damp=5,selfc=False,dist=.006,wind=None,gravity=1.,animate=None,coldist=.006,friction=8,collq=3,shrink=0,press=None,sub=None,vg_shrink=None):
    """run a cloth sim in this scene and return coords (frames,N,3) (world = local; object must sit at identity)"""
    sc=bpy.context.scene; m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=quality; s.mass=mass; s.tension_stiffness=s.compression_stiffness=tension; s.shear_stiffness=shear; s.bending_stiffness=bend; s.air_damping=air; s.tension_damping=s.compression_damping=damp; s.shear_damping=damp; s.bending_damping=.5
    s.effector_weights.gravity=gravity; s.shrink_min=shrink
    if pin is not None:
        g=o.vertex_groups.new(name='pin')
        for i,w in (pin.items() if isinstance(pin,dict) else [(int(i),1.) for i in pin]): g.add([int(i)],w,'REPLACE')
        s.vertex_group_mass='pin'
    if press is not None: s.use_pressure=True; s.uniform_pressure_force=press
    c=m.collision_settings; c.use_collision=bool(colliders); c.distance_min=dist; c.collision_quality=collq; c.use_self_collision=selfc; c.self_distance_min=dist*.8
    for q in colliders:
        if not any(x.type=='COLLISION' for x in q.modifiers): q.modifiers.new('col','COLLISION')
        q.collision.thickness_outer=coldist; q.collision.cloth_friction=friction; q.collision.thickness_inner=.05; q.collision.use_culling=False
    f=None
    if wind:
        fl=[]
        for (typ,st,ns,loc,rot) in wind:
            e=empty('wind',loc); e.rotation_euler=rot; bpy.context.view_layer.objects.active=e; e.select_set(True); bpy.ops.object.forcefield_toggle() if not (e.field and e.field.type!='NONE') else None
            e.field.type=typ; e.field.strength=st; e.field.noise=ns
            if typ=='TURBULENCE': e.field.size=1.5; e.field.flow=0
            fl.append(e)
    oe=sc.frame_end; m.point_cache.frame_start=1; m.point_cache.frame_end=frames; sc.frame_end=max(frames,oe); out=[]
    for fr in range(1,frames+1):
        sc.frame_set(fr)
        dg=bpy.context.evaluated_depsgraph_get(); me=o.evaluated_get(dg).data; a=np.zeros(len(me.vertices)*3,dtype=np.float32); me.vertices.foreach_get('co',a); out.append(a.reshape(-1,3).copy())
    o.modifiers.remove(m); sc.frame_end=oe; sc.frame_set(1)
    if wind:
        for e in fl: D.objects.remove(e)
    return np.stack(out)
