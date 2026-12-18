import soundfile as sf,numpy as np,sys,glob
for f in [g for a in sys.argv[1:] for g in sorted(glob.glob(a))]:
    a,sr=sf.read(f); w=int(.04*sr); print(f.split('/')[-1].split('\\')[-1],' '.join(f'{20*np.log10(np.sqrt((a[i:i+w]**2).mean())+1e-6):.0f}' for i in range(0,len(a)-w,w)))
