from rt.core import *
import rt.core as C_
sc=reset(); F=SHOTS[11][0]; setup_render(sc,F,samples=32,bounces=1); C_.FOG=None
w=D.worlds.new('W'); sc.world=w; w.use_nodes=True; [setattr(n.inputs[0],'default_value',(0,0,0,1)) for n in w.node_tree.nodes if n.type=='BACKGROUND']
M=D.materials.new('Title'); M.use_nodes=True; nt_=M.node_tree; nt_.nodes.clear(); e=nt_.nodes.new('ShaderNodeEmission'); o=nt_.nodes.new('ShaderNodeOutputMaterial'); nt_.links.new(e.outputs[0],o.inputs[0]); e.inputs[0].default_value=(1,1,1,1)
t=D.curves.new('T','FONT'); t.body='Raven Town'; t.font=D.fonts.load(ROOT+'/assets/fonts/IMFeENrm28P.ttf'); t.size=.30; t.space_character=1.14; t.space_word=1.15; t.align_x='CENTER'; t.align_y='CENTER'; t.resolution_u=24; t.materials.append(M); ob=link(D.objects.new('Title',t)); ob.rotation_euler=(math.pi/2,0,0)
s=e.inputs[1]
for f in range(0,F+2): s.default_value=.62*float(smooth(6,21,f)*(1-smooth(81,94,f))); s.keyframe_insert('default_value',frame=f)
c=camera((0,-5,0),(0,0,0),50,fstop=64,focus=5); c.data.type='ORTHO'; c.data.ortho_scale=3.6; c.data.dof.use_dof=False
save(11)
