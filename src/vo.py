import os
import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R=(os.environ.get('KOKORO_DIR', './kokoro').rstrip('/\\') + '/')
k=Kokoro(R+'kokoro-v1.0.onnx',R+'voices-v1.0.bin')
# (text, speed) — text tweaks are punctuation only, for breath
L=[
(1,"When first I came unto this place, all things were quickened with life.",0.82),
(2,"There prevailed a spirit of concord, and in serene repose they abided.",0.83),
(3,"Therefore did I resolve to dwell in this place, to preach, and to scatter abroad the truth.",0.83),
(4,"Yet I was mistaken.",0.78),
(5,"For when a certain thing came to pass, all began swiftly to turn downward.",0.83),
(6,"Hypocrisy.",0.78),
(7,"Death.",0.78),
(8,"Crisis.",0.78),
(9,"Yet despair came not.",0.79),
(10,"For the final hour is not yet appointed.",0.80)]
out={}
for i,t,s in L:
    a,sr=k.create(t,voice='bm_lewis',speed=s,lang='en-gb')
    e=np.abs(a)
    win=int(sr*.01); env=np.array([e[j:j+win].max() for j in range(0,len(e),win)])
    on=np.where(env>0.012)[0]; st=max(0,on[0]*win-int(.03*sr)); en=min(len(a),on[-1]*win+int(.12*sr))
    a=a[st:en].astype(np.float32)
    f=int(.008*sr); a[:f]*=np.linspace(0,1,f); g=int(.06*sr); a[-g:]*=np.linspace(1,0,g)
    sf.write(f'audio/vo/raw_{i:02d}.wav',a,sr)
    out[i]=dict(text=t,speed=s,dur=len(a)/sr,sr=sr,ph=k.tokenizer.phonemize(t,'en-gb')); print(i,s,round(len(a)/sr,3),out[i]['ph'])
json.dump(out,open('audio/vo/raw.json','w',encoding='utf-8'),indent=1,ensure_ascii=False); print(sum(v['dur'] for v in out.values()))
