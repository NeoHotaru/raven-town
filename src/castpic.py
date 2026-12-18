"""castpic.py -- who[,who] frames : neutral light review sheets -> qa/cast/<who>_<view>_<f>.png"""
from rt.core import *
a=sys.argv[sys.argv.index('--')+1:]; os.makedirs(ROOT+'/qa/cast',exist_ok=True); FR=[int(x) for x in (a[1] if len(a)>1 else '1,40').split(',')]; VW=(a[2] if len(a)>2 else 'front,side,shot').split(',')
for who in a[0].split(','):
    bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/assets/cast/{who}.blend'); sc=bpy.context.scene; gpu(); r=next(o for o in D.objects if 'yaw' in o); p=r['pos']; yaw=r['yaw']
    for g in D.node_groups:      # fog off
        if g.name.startswith('FogShade'):
            for n in g.nodes:
                if n.type=='MIX_SHADER': [g.links.remove(l) for l in list(n.inputs[0].links)]; n.inputs[0].default_value=0.
    setup_render(sc,72,samples=20); sc.render.resolution_x=420; sc.render.resolution_y=620; w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.16,.16,1); sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=1.0; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'; m=D.materials.new('G'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.2,.2,.2,1); mesh('G',[(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[(0,1,2,3)],m); area((-2.5,-2.5,3.5),(0,0,1),1.2,120); area((2.5,2.,3.),(0,0,1),1.,90)
    d=np.array([1.-p[0],-12.-p[1]]); d/=np.linalg.norm(d); c,s=math.cos(-yaw),math.sin(-yaw); dv=np.array([d[0]*c-d[1]*s,d[0]*s+d[1]*c]); V=dict(front=(-.35,-1.),side=(1.,-.25),shot=tuple(dv),back=(.3,1.))
    for v in VW:
        q=np.array(V[v]); q=q/np.linalg.norm(q)*6.; sc.camera=camera((q[0],q[1],1.5),(0,-.06,.90),62)
        for f in FR: sc.frame_set(f); sc.render.filepath=f'{ROOT}/qa/cast/{who}_{v}_{f:02d}.png'; bpy.ops.render.render(write_still=True)
    print('pic',who)
