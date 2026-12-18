"""Eastman Double-X 5222 look, built in the Blender compositor. usage: blender -b -P comp.py -- jobs.json
jobs: [{exr, out, frame, ev, contrast..}]  or sequence jobs {seq, first, last, outdir, params}"""
import sys,json,os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from rt.core import *
P0=dict(ev=0.,toe=1.,pivot=0.18,contrast=1.1,hal=.055,bloom=.05,vig=.42,grain=.021,up=1.,red_gain=1.0,red=0,sheen=1.,soft=.55,flick=.012,weave=.8,fade0=0,fade1=0,black=.012,white=.965)
CURVE=[(0,.0),(.12,.006),(.25,.03),(.36,.092),(.46,.2),(.55,.345),(.63,.5),(.71,.655),(.79,.79),(.87,.89),(.94,.95),(1,.985)]
def build(sc,p,exr,seq=None):
    g=D.node_groups.new('DoubleX','CompositorNodeTree'); sc.compositing_node_group=g; N=NT(g)
    g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    img=D.images.load(exr)
    im=N.new('CompositorNodeImage'); im.image=img
    if seq: img.source='SEQUENCE'; im.frame_duration=seq[1]-seq[0]+1; im.frame_start=1; im.frame_offset=seq[0]-1
    outs={o.name:o for o in im.outputs}
    C=outs.get('Combined') or outs.get('Image'); RED=outs.get('RED')
    if p['up']!=1.:
        def up(s_):
            x=N.new('CompositorNodeScale'); N.put(x.inputs['Image'],s_); x.inputs['X'].default_value=p['up']; x.inputs['Y'].default_value=p['up']
            q=x.inputs.get('Interpolation')
            if q is not None: q.default_value='Bicubic'
            return x.outputs[0]
        C=up(C); RED=up(RED) if RED else None
    fr=N.new('CompositorNodeSceneTime').outputs['Frame']
    ic=N.new('CompositorNodeImageCoordinates'); N.l.new(C,ic.inputs[0]); uni=ic.outputs['Uniform']; nrm=ic.outputs['Normalized']; pix=ic.outputs['Pixel']
    # flicker + exposure + vignette (optical, before the tone curve)
    wn=N.new('ShaderNodeTexWhiteNoise',noise_dimensions='1D'); N.l.new(fr,wn.inputs['W'])
    ev=N.math('POWER',2.,N.add(p['ev'],N.mul(N.sub(wn.outputs[0],.5),2*p['flick'])))
    c=N.vm('SUBTRACT',nrm,(.5,.5,0)); s=N.sep(c); r2=N.add(N.mul(N.mul(s[0],s[0]),1.6),N.mul(N.mul(s[1],s[1]),1.15)); vg=N.math('POWER',N.math('MAXIMUM',N.sub(1,N.mul(r2,p['vig'])),0.),2.)
    ex=N.mul(ev,vg); col=N.vm('SCALE',C,scale=ex)
    sp=N.new('CompositorNodeSeparateColor'); N.put(sp.inputs[0],col)
    R,G,B=sp.outputs[0],sp.outputs[1],sp.outputs[2]
    # 5222 panchromatic weighting
    L=N.add(N.add(N.mul(R,.30),N.mul(G,.43)),N.mul(B,.27))
    def blur(x,s_,typ='GAUSS'):
        b=N.new('CompositorNodeBlur'); N.put(b.inputs['Image'],x)
        b.inputs['Size'].default_value=(s_,s_)
        t=b.inputs.get('Type')
        if t is not None:
            try: t.default_value='Fast Gaussian' if s_>14 else 'Gaussian'
            except Exception as e: print(e)
        return b.outputs[0]
    def optics(x):
        hi=N.math('MAXIMUM',N.sub(x,.75),0.); hi=N.math('MINIMUM',hi,6.)
        h1=blur(hi,7); h2=blur(hi,26); h3=blur(N.math('MINIMUM',x,3.),95)
        y=N.add(x,N.mul(N.add(N.mul(h1,1.2),N.mul(h2,1.6)),p['hal']*2)); return N.add(N.mul(y,1-p['bloom']),N.mul(h3,p['bloom']))
    def tone(x):
        l=N.div(N.math('LOGARITHM',N.math('MAXIMUM',N.div(x,p['pivot']),1e-5),2.),1.); l=N.mul(l,p['contrast'])
        t=N.mr(l,-7.,4.2,0.,1.)
        fc=N.new('ShaderNodeFloatCurve'); cv=fc.mapping.curves[0]; pts=CURVE
        while len(cv.points)<len(pts): cv.points.new(.5,.5)
        for q,(a,b) in zip(cv.points,pts): q.location=(a,b)
        fc.mapping.update(); N.put(fc.inputs['Value'],t)
        return N.add(N.mul(fc.outputs[0],p['white']-p['black']),p['black'])
    Lt=tone(optics(L))
    grey=N.new('CompositorNodeCombineColor'); [N.l.new(Lt,grey.inputs[i]) for i in range(3)]; out=grey.outputs[0]
    # ---- selective red through its own AOV pass
    if p['red'] and RED:
        rr=N.mul(N.math('MAXIMUM',R,0.),p['red_gain']); gb=N.mul(N.add(G,B),.5)
        tr=tone(rr); tg=tone(gb)
        cc=N.new('CompositorNodeCombineColor'); N.put(cc.inputs[0],N.mul(tr,N.sub(1,N.mul(tg,(1-p['sheen'])*.36)))); N.put(cc.inputs[1],N.mul(tg,.62*p['sheen'])); N.put(cc.inputs[2],N.mul(tg,.68*p['sheen']))
        m=N.math('MINIMUM',N.math('MAXIMUM',RED,0.),1.); out=N.mix(m,out,cc.outputs[0])
    if p['soft']>0: 
        b=blur(out,1.2); out=N.mix(p['soft'],out,b)
    # ---- silver grain: two sizes, strongest in the mid greys, new pattern per frame
    sv=N.vm('ADD',pix,N.comb(N.mul(fr,17.31),N.mul(fr,9.73),0)); 
    def wnoise(vec,w):
        x=N.new('ShaderNodeTexWhiteNoise',noise_dimensions='4D'); N.put(x.inputs['Vector'],vec); N.put(x.inputs['W'],w); return x.outputs[0]
    g1=blur(wnoise(pix,N.add(fr,.5)),1.5); g2=blur(wnoise(pix,N.add(fr,71.5)),3.2)
    gr=N.add(N.mul(N.sub(g1,.5),2.6),N.mul(N.sub(g2,.5),4.2))
    sg=N.new('CompositorNodeSeparateColor'); N.put(sg.inputs[0],out); lum=N.math('MAXIMUM',N.math('MAXIMUM',sg.outputs[0],sg.outputs[1]),sg.outputs[2])
    amp=N.add(.22,N.mul(N.mul(lum,N.sub(1.06,lum)),3.1)); dg=N.mul(N.mul(gr,amp),p['grain']*2)
    gain=N.math('MAXIMUM',N.add(1,N.div(dg,N.math('MAXIMUM',lum,.02))),0.)
    out=N.vm('SCALE',out,scale=gain)
    # gate weave
    wx=N.new('ShaderNodeTexNoise',noise_dimensions='1D'); N.put(wx.inputs['W'],N.mul(fr,.31)); wx.inputs['Scale'].default_value=1; wx.inputs['Detail'].default_value=2
    tr=N.new('CompositorNodeTransform'); N.put(tr.inputs['Image'],out)
    sx=N.sep(wx.outputs[1]); tr.inputs['X'].default_value=0
    N.put(tr.inputs['X'],N.mul(N.sub(sx[0],.5),p['weave']*2)); N.put(tr.inputs['Y'],N.mul(N.sub(sx[1],.5),p['weave']*2)); tr.inputs['Scale'].default_value=1.004
    O=N.new('NodeGroupOutput'); N.l.new(tr.outputs[0],O.inputs[0])
    return g
def run(job):
    sc=reset(); p=dict(P0); p.update(job.get('p',{}))
    r=sc.render; r.resolution_x=W; r.resolution_y=H; r.resolution_percentage=100; r.use_compositing=True; r.use_sequencer=False
    sc.view_settings.view_transform='Raw'; sc.display_settings.display_device='sRGB'
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.image_settings.color_depth='8'; r.dither_intensity=.6
    sc.render.engine='BLENDER_WORKBENCH'
    r.compositor_device='CPU'
    if 'seq' in job:
        a,b=job['first'],job['last']; build(sc,p,f"{job['seq']}/{a:04d}.exr",(a,b)); sc.frame_start=a; sc.frame_end=b
        r.filepath=job['outdir']+'/'; r.use_file_extension=True; bpy.ops.render.render(animation=True)
    else:
        build(sc,p,job['exr']); sc.frame_set(job.get('frame',1)); r.filepath=job['out']; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1]; J=json.load(open(a)) if os.path.exists(a) else json.loads(a)
    for j in J: run(j); print('COMP',j.get('out') or j.get('outdir'),flush=True)
