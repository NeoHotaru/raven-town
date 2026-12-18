import os
"""vo2.py: slower, heavier readings of the narration with the same Kokoro voice. Pauses at sense groups are lengthened with pure silence; no other processing."""
import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R=(os.environ.get('KOKORO_DIR', './kokoro').rstrip('/\\') + '/'); k=Kokoro(R+'kokoro-v1.0.onnx',R+'voices-v1.0.bin'); O=(os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + '/audio/vo2/')
# '|' = long breath, '/' = short breath. both are spoken as commas, then the pause is set to an exact length
V=dict(
A=dict(sp=.70,long=.85,short=.0,one=.56,L=["When first I came unto this place,| all things were quickened with life.","There prevailed a spirit of concord,| and in serene repose they abided.","Therefore did I resolve to dwell in this place,| to preach,| and to scatter abroad the truth.","Yet I was mistaken.","For when a certain thing came to pass,| all began swiftly to turn downward.","Hypocrisy.","Death.","Crisis.","Yet despair came not.","For the final hour is not yet appointed."]),
B=dict(sp=.67,long=1.30,short=.50,one=.52,L=["When first I came,/ unto this place,| all things,/ were quickened with life.","There prevailed,/ a spirit of concord,| and in serene repose,/ they abided.","Therefore did I resolve,/ to dwell in this place,| to preach,| and to scatter abroad,/ the truth.","Yet,/ I was mistaken.","For when a certain thing came to pass,| all began swiftly,/ to turn downward.","Hypocrisy.","Death.","Crisis.","Yet despair,/ came not.","For the final hour,| is not yet appointed."]))
def say(t,s,voice='bm_lewis'):
    a,sr=k.create(t,voice=voice,speed=s,lang='en-gb'); return a.astype(np.float64),sr
def trim(a,sr,th=.010,pre=.03,post=.14):
    w=int(sr*.01); e=np.array([np.abs(a[j:j+w]).max() for j in range(0,len(a),w)]); on=np.where(e>th)[0]; a=a[max(0,on[0]*w-int(pre*sr)):min(len(a),on[-1]*w+int(post*sr))].copy(); f=int(.008*sr); g=int(.07*sr); a[:f]*=np.linspace(0,1,f); a[-g:]*=np.cos(np.linspace(0,np.pi/2,g))**2; return a
def lead(txt,sp):
    """Kokoro opens every utterance with a vague voiced 'uh'. Speak a throw-away opening first and cut it off at its silence"""
    a,sr=say('And thus, '+txt[0].lower()+txt[1:] if txt[:2]!='I ' else 'And thus, '+txt,sp); a=trim(a,sr); w=int(.01*sr); e=np.array([np.sqrt((a[j:j+w]**2).mean()) for j in range(0,len(a)-w+1,w)]); q=e<.004; i=20
    while not q[i:i+8].all(): i+=1
    return trim(a[(i+2)*w:],sr,th=.006,pre=.02),sr
def line(src,c):
    """speak the whole sentence at once (one intonation arc), find the breaths, set their length"""
    marks=[x for x in src if x in'|/']; txt=src.replace('|','').replace('/',''); sp=c['one'] if len(txt.split())==1 else c['sp']
    a,sr=lead(txt,sp)
    if not marks: return a,sr,[]
    w=int(.01*sr); e=np.array([np.sqrt((a[j:j+w]**2).mean()) for j in range(0,len(a),w)]); q=e<.0075; runs=[]; i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            runs.append((j-i,i,j)); i=j
        else: i+=1
    runs=[r for r in runs if r[1]>8 and r[2]<len(q)-12]; best=sorted(sorted(runs,reverse=True)[:len(marks)],key=lambda r:r[1])
    out=[]; p=0; info=[]
    for m,(n,i,j) in zip(marks,best):
        want=c['long'] if m=='|' else c['short']; mid=(i+j)//2*w; add=int(max(0,want-n*.01)*sr); out+=[a[p:mid],np.zeros(add)]; p=mid; info.append((m,round(i*.01,2),round(n*.01,2),round(max(want,n*.01),2)))
    out.append(a[p:]); return np.concatenate(out),sr,info
if __name__=='__main__':
    for v,c in V.items():
        tot=[]; meta=[]
        for n,t in enumerate(c['L'],1):
            a,sr,info=line(t,c); sf.write(f'{O}{v}_{n:02d}.wav',a.astype(np.float32),sr); w=len(t.replace('/','').replace('|','').split()); print(v,n,round(len(a)/sr,2),'s',round(w/(len(a)/sr)*60),'wpm',info); tot+=[a,np.zeros(int(1.6*sr))]; meta.append(len(a)/sr)
        x=np.concatenate(tot); sf.write(f'{O}audition_{v}.wav',(x/np.abs(x).max()*.8).astype(np.float32),sr); json.dump(meta,open(f'{O}{v}.json','w')); print(v,'speech',round(sum(meta),1))
