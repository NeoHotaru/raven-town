"""rough.py: timing sketch of the slower film from the finished frames (shots stretched or held), narration only"""
import subprocess,json,numpy as np,soundfile as sf,os
R=(os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + ''); FF=os.environ.get('FFMPEG_BIN', 'ffmpeg'); V='B'
N=[138,144,160,72,138,72,56,80,80,156,96]; d=[sf.info(f'{R}/audio/vo2/{V}_{i:02d}.wav').duration for i in range(1,11)]
LEAD=[.9,.7,.8,1.4,.9,1.3,1.1,1.5,.9,2.95]; TAIL=[1.1,1.1,1.0,.9,1.2,1.3,1.3,1.5,1.4,1.3]
D=[round((a+b+c)*24) for a,b,c in zip(LEAD,d,TAIL)]+[96]; st=np.cumsum([0]+D); print('frames',D,'total',st[-1],round(st[-1]/24,2),'s'); seq=f'{R}/frames/_rough'; os.makedirs(seq,exist_ok=True)
L=[]
for s,(n,m) in enumerate(zip(N,D),1):
    for k in range(m): f=min(k,n-1) if s in(4,10,11) else int(k*(n-1)/(m-1)+.5); L.append(f"file '{R}/frames/S{s:02d}/{f+1:04d}.png'\nduration 0.041666667")
open(f'{seq}/list.txt','w').write('\n'.join(L)+'\n')
x=np.zeros(int(st[-1]/24*24000)); 
for i in range(10): a,sr=sf.read(f'{R}/audio/vo2/{V}_{i+1:02d}.wav'); p=int((st[i]/24+LEAD[i])*sr); x[p:p+len(a)]+=a
sf.write(f'{R}/audio/vo2/rough.wav',x,24000)
subprocess.run([FF,'-v','error','-y','-f','concat','-safe','0','-i',f'{seq}/list.txt','-i',f'{R}/audio/vo2/rough.wav','-vf','scale=960:720,format=yuv420p','-af','loudnorm=I=-19:TP=-3:LRA=11','-ar','48000','-r','24','-c:v','libx264','-preset','fast','-crf','24','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{R}/out/audition_rough_B.mp4'],check=True)
