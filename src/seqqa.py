import numpy as np,glob,sys; from PIL import Image
for s in sys.argv[1:]:
    fs=sorted(glob.glob(f'frames/S{s}/*.png')); prev=None; j=[]; worst=0; cp=[]
    for f in fs:
        a=np.asarray(Image.open(f).convert('RGB')).astype(int); sat=a.max(2)-a.min(2); m=sat>3; bad=m&~((a[...,0]>=a[...,1])&(a[...,0]>=a[...,2])); worst=max(worst,int(bad.sum())); cp.append(int(m.sum())); l=a.mean(2)[::2,::2]; l=(l[::2,::2]+l[1::2,::2]+l[::2,1::2]+l[1::2,1::2])/4
        if prev is not None: j.append(np.abs(l-prev).mean())
        prev=l
    j=np.array(j); print(s,len(fs),'non-red',worst,'colour px',min(cp),max(cp),'diff min/med/max',np.round([j.min(),np.median(j),j.max()],2),'spikes at',[int(i)+2 for i in np.where(j>np.median(j)*1.8)[0]][:20])
