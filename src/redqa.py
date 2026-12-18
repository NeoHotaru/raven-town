import os
import sys,glob,numpy as np; from PIL import Image
for f in sorted(glob.glob((os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + '/qa/check/S*.png'))):
    a=np.asarray(Image.open(f)).astype(int); sat=a.max(2)-a.min(2); m=sat>3; red=a[m]
    bad=m&~((a[...,0]>=a[...,1])&(a[...,0]>=a[...,2])); lum=a[...,0]*.3+a[...,1]*.43+a[...,2]*.27
    print(f[-12:-4],'colour px %.3f%%'%(m.mean()*100),'non-red colour px',int(bad.sum()),'mean red',red.mean(0).round().tolist() if len(red) else '-','| black<8 %.1f%%'%((lum<8).mean()*100),'p5/50/95',np.percentile(lum,[5,50,95]).round().tolist(),'clip>250 %.2f%%'%((lum>250).mean()*100))
