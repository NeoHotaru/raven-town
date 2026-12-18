from rt.core import *
from rt import mp
reset(); sc=bpy.context.scene
import laven
o,a=laven.base(); v=co(o); B=mp.groups(o,'body'); H=v[B][:,2].max()-v[B][:,2].min(); 
e=v[mp.groups(o,'helper-l-eye')]; c=(e.max(0)+e.min(0))/2; ch=v[mp.groups(o,'lips')].mean(0)
face=v[B]; chin=face[(np.abs(face[:,0])<.006)&(face[:,1]<ch[1]+.02)&(face[:,2]<ch[2]-.02)&(face[:,2]>ch[2]-.07)]; cz=chin[np.argmin(chin[:,1]+0*chin[:,2])][2]; chz=chin[:,2].min()
W=mp.weights(o); sh=[b for b in a.data.bones if b.name=='upperarm01.L'][0].head_local
print('height',H,'eye',c,'shoulder half',sh[0])
for g in('HelperGeometry',): 
    i=set(mp.groups(o,'body').tolist()); import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[x for x in bm.verts if x.index not in i],context='VERTS'); bm.to_mesh(o.data); bm.free()
q=co(o); fr=q[(np.abs(q[:,0])<.02)]; m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=2; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
o.data.materials.clear(); o.data.materials.append(material('C',lambda N:N.prin(.42,.45,.4),fog=False)); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
for s in(1,-1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=(e.max(0)-e.min(0))[0]/2*.985,location=(s*c[0],c[1],c[2])); b=bpy.context.object; bpy.ops.object.shade_smooth(); b.data.materials.append(material('E',lambda N:N.prin(.5,.1,.5),fog=False))
setup_render(sc,1,samples=48); sc.render.resolution_x=700; sc.render.resolution_y=900; world(lambda N,d:.12,lambda N,d:.22,1.)
ct=Vector((0,c[1]+.05,c[2]-.03)); area(ct+Vector((-.8,-.9,.6)),ct,.4,9); area(ct+Vector((.9,.5,.5)),ct,.3,10); sc.view_settings.view_transform='Standard' 
for k,ang in enumerate((0,40,90)):
    cam=camera(tuple(ct+Vector((math.sin(math.radians(-ang))*1.1,-math.cos(math.radians(-ang))*1.1,0))),tuple(ct),62,fstop=32,focus=1.1); sc.camera=cam; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'; sc.render.filepath=f'{ROOT}/qa/mp/face{k}.png'; bpy.ops.render.render(write_still=True)
ct=Vector((0,0,H/2)); cam=camera(tuple(ct+Vector((0,-5.2,0))),tuple(ct),50,fstop=32,focus=5); sc.camera=cam; area((-3,-3,3),(0,0,1),1.5,220); sc.render.filepath=f'{ROOT}/qa/mp/face3.png'; bpy.ops.render.render(write_still=True)
