from rt.core import *
import sys; from rt import mp
a=sys.argv[sys.argv.index('--')+1:]; n=int(a[0]); bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/blends/S{n:02d}.blend'); sc=bpy.context.scene; gpu(); fr=[int(x) for x in a[1].split(',')]
# neutral close-up of each eye: lashes, lid margin and eyeball
eb=[o for o in sc.objects if o.name.startswith('EyeRoot')]; sc.cycles.samples=48; sc.render.resolution_x=900; sc.render.resolution_y=620; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'; sc.render.use_motion_blur=False
hid=[o for o in sc.objects if o.type=='CURVES' and o.name.split('.')[0] in('HairMain','HairBaby','HairCurls','Fuzz')]
for o in hid: o.hide_render=True
for l in [o for o in sc.objects if o.type=='LIGHT']: l.hide_render=True
w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.35,.35,1)
for g in D.node_groups:
    if g.name.startswith('FogShade'):
        for q in g.nodes:
            if q.type=='MIX_SHADER': [g.links.remove(l) for l in list(q.inputs[0].links)]; q.inputs[0].default_value=0.
for f in fr:
    sc.frame_set(f); bpy.context.view_layer.update()
    for k,e in enumerate(eb[:2]):
        c0=e.matrix_world.translation.copy(); 
        for v,d in(('f',Vector(a[2].split(',') and [float(x) for x in a[2].split(',')]).normalized()),):
            c=camera(c0+d*.40,c0+Vector((0,0,.002)),170,fstop=32); sc.camera=c; L=area(c0+d*.5+Vector((.15,0,.25)),c0,.10,1.2); sc.render.filepath=f'{ROOT}/qa/_e{n}_{f}_{k}.png'; bpy.ops.render.render(write_still=True); D.objects.remove(L); D.objects.remove(c)
