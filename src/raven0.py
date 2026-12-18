from rt.core import *
from rt import mp
from rt.clay import clay
reset(); o,a=mp.human('Laven',gender=0.,age=.37,muscle=.42,weight=.33,prop=.72,height=.52)
v=co(o); print('verts',len(v),'faces',len(o.data.polygons)); B=mp.groups(o,'body'); print('height',v[B][:,2].max()-v[B][:,2].min(),'body verts',len(B))
print([g.name for g in o.vertex_groups if not g.name.startswith('joint')])
for g in('helper-l-eye','helper-r-eye','scalp','lips','helper-l-eyelashes-1'):
    if o.vertex_groups.get(g): i=mp.groups(o,g); q=v[i]; print(g,len(i),q.min(0).round(4),q.max(0).round(4),'c',((q.max(0)+q.min(0))/2).round(4))
hb=v[B]; top=hb[:,2].max(); 
print('bones',[ (b.name,tuple(round(x,3) for x in b.head_local)) for b in a.data.bones if b.name in('head','jaw','neck01','wrist.L','shoulder01.L','clavicle.L','eye.L','upperarm01.L')])
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/blends/laven0.blend')
