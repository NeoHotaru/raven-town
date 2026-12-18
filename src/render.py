import os
"""blender -b -P render.py -- shot frames(e.g. 1,50 or a-b) [samples] [outdir] [pct]"""
import sys; from rt.core import *
a=sys.argv[sys.argv.index('--')+1:]; n=int(a[0]); bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/blends/S{n:02d}.blend'); sc=bpy.context.scene; gpu(); import time
fr=[]
for p in a[1].split(','):
    if '-' in p: x,y=map(int,p.split('-')); fr+=list(range(x,y+1))
    else: fr.append(int(p))
if len(a)>2 and a[2]!='0': sc.cycles.samples=int(a[2])
out=a[3] if len(a)>3 else f'{ROOT}/preview/exr'
if len(a)>4: sc.render.resolution_percentage=int(a[4])
if os.environ.get('BORDER'):
    b=[float(x) for x in os.environ['BORDER'].split(',')]; r=sc.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=b
if os.environ.get('ADAPT'): sc.cycles.adaptive_threshold=float(os.environ['ADAPT'])
for f in fr:
    p=f'{out}/S{n:02d}/{f:04d}.exr' if 'renders' in out else f'{out}/S{n:02d}_{f:04d}.exr'
    if 'renders' in out and os.path.exists(p) and os.path.getsize(p)>10000: continue
    t=time.time(); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print('FRAME',n,f,round(time.time()-t,1),'s',flush=True)
