import sys,glob,numpy as np,soundfile as sf
from scipy.signal import resample_poly
def f0(a,sr):
    a=resample_poly(a,1,3) if sr==24000 else a; sr=8000; n=int(.04*sr); r=[]
    for i in range(0,len(a)-n,int(.01*sr)):
        x=a[i:i+n]-a[i:i+n].mean()
        if np.sqrt((x**2).mean())<.015: r.append(0); continue
        c=np.correlate(x,x,'full')[n-1:]; c/=c[0]+1e-9; lo,hi=int(sr/220),int(sr/55); k=lo+np.argmax(c[lo:hi]); r.append(sr/k if c[k]>.5 else 0)
    return np.array(r)
for p in (sys.argv[1:] if __name__=="__main__" else []):
    al=[]; ends=[]
    for f in sorted(glob.glob(p)):
        a,sr=sf.read(f); z=f0(a,sr); v=z[z>0]; al.append(v); ends.append((round(np.median(v[:25])),round(np.median(v[-12:]))))
    v=np.concatenate(al); print(p[-12:],'F0 median',round(np.median(v),1),'p10-p90',np.percentile(v,[10,90]).round(),'start/end per line',ends)
