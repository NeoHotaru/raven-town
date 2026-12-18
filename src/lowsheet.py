import os
import sys,json,math; from rt.core import *
import numpy as np
a=sys.argv[sys.argv.index('--')+1:]; n=int(a[0]); fr=list(map(int,a[1].split(','))); cols=int(a[2]); L=json.load(open(ROOT+'/src/look.json')).get(f'{n:02d}',{}); ev=2**L.get('ev',0); ims=[]
for f in fr:
    im=bpy.data.images.load(f'{ROOT}/preview/{os.environ.get('LD','low')}/S{n:02d}_{f:04d}.exr'); 
    ims.append(im)
# multilayer exr cannot be read through pixels: use the compositor-free path via OpenImageIO
import OpenImageIO as oiio
T=[]
for f in fr:
    b=oiio.ImageBuf(f'{ROOT}/preview/{os.environ.get('LD','low')}/S{n:02d}_{f:04d}.exr'); sp=b.spec(); ch=list(sp.channelnames); p=b.get_pixels(oiio.FLOAT); g=lambda k:p[:,:,[i for i,c in enumerate(ch) if k in c][0]]
    R,G,B=[g('Combined.'+c) for c in 'RGB']; l=.3*R+.43*G+.27*B; l=np.clip(l*ev,0,None); t=lambda x:np.clip((x/(x+.22))*1.22,0,1)**(1/1.6); o=np.repeat(t(l)[:,:,None],3,2)
    rk=[i for i,c in enumerate(ch) if c.startswith('ViewLayer.RED') or 'RED.' in c]
    if rk and L.get('red'): m=np.clip(p[:,:,rk[0]],0,1)[:,:,None]; o=o*(1-m)+m*np.stack([t(R*ev),t(G*ev)*.5,t(B*ev)*.5],2)
    T.append(o)
h,w=T[0].shape[:2]; rows=math.ceil(len(T)/cols); S=np.zeros((rows*h,cols*w,3)); 
for i,o in enumerate(T): r,c=divmod(i,cols); S[r*h:r*h+h,c*w:c*w+w]=o
oiio.ImageBuf; out=oiio.ImageOutput.create('x.png'); out.open(f'{ROOT}/preview/low_S{n:02d}.png',oiio.ImageSpec(S.shape[1],S.shape[0],3,'uint8')); out.write_image(S.astype(np.float32)); out.close(); print('SHEET',n,w,h,rows)
