"""mix.py: the whole soundtrack from real recordings. Narration stays dry and centred (loudness normalisation only). python -I src/mix.py"""
import numpy as np, subprocess, json, os, sys, re
from scipy.signal import butter, sosfiltfilt, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d, gaussian_filter1d
from scipy.io import wavfile
R=(os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + ''); FF=os.environ.get('FFMPEG_BIN', 'ffmpeg'); SR=48000; sys.path.insert(0,R+'/src/rt'); import timing as TM; T_END=TM.TOTAL/24; N=int(round(T_END*SR)); A=R+'/audio/assets/'; W=R+'/audio/mix/'; os.makedirs(W,exist_ok=True)
S={n:TM.start(n)/24 for n in TM.SHOTS}
HIT=S[4]+8/24; SPLAT=S[10]+54/24
VO=[S[n]+TM.SHOTS[n][1] for n in range(1,11)]
db=lambda x:10**(x/20.)
_c={}
def load(cat,i):
    k=f'{cat}/fs-{i}.ogg'
    if k not in _c: _c[k]=np.frombuffer(subprocess.run([FF,'-v','error','-i',A+k,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
    return _c[k]
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfiltfilt(butter(o,lo,'high',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfiltfilt(butter(o,hi,'low',fs=SR,output='sos'),x,axis=0)
    return x
def rms(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-12)
BUS={k:np.zeros((N,2)) for k in('bed','foley','hit','drone')}; LOG=[]
def put(bus,x,t0):
    i=int(round(t0*SR)); a=max(0,-i); n=min(len(x)-a,N-max(i,0))
    if n>0: BUS[bus][max(i,0):max(i,0)+n]+=x[a:a+n]
def fade(x,a,b):
    n=len(x); e=np.ones(n); na,nb=int(a*SR),int(b*SR)
    if na: e[:na]*=np.sin(np.linspace(0,np.pi/2,na))**2
    if nb: e[-nb:]*=np.cos(np.linspace(0,np.pi/2,nb))**2
    return x*e[:,None]
def pan(x,p,width=1.):
    m=x.mean(1); s=(x[:,0]-x[:,1])/2*width; th=(p+1)*np.pi/4; return np.stack([m*np.cos(th)*1.414+s,m*np.sin(th)*1.414-s],1)
def bed(cat,i,t0,t1,lvl,segs=None,fi=.25,fo=.25,lo=None,hi=None,p=0.,width=1.,curve=None,bus='bed'):
    """continuous recording between two times at a wanted RMS (dBFS). segs: list of (start,end) joined by crossfades"""
    x=load(cat,i); L=int((t1-t0)*SR); segs=segs or [(0,len(x)/SR)]; out=None; xf=int(.6*SR); k=0
    while out is None or len(out)<L:
        a,b=segs[k%len(segs)]; q=x[int(a*SR):int(b*SR)].copy(); k+=1
        if out is None: out=q
        else:
            n=min(xf,len(q)//3,len(out)//3); w=np.linspace(0,np.pi/2,n)[:,None]; out=np.vstack([out[:-n],out[-n:]*np.cos(w)+q[:n]*np.sin(w),q[n:]])
    q=filt(out[:L],lo,hi); q=pan(q,p,width); q=q*db(lvl-rms(q))
    if curve: t=np.linspace(t0,t1,L); q=q*db(np.interp(t,[c[0] for c in curve],[c[1] for c in curve]))[:,None]
    put(bus,fade(q,fi,fo),t0); LOG.append((round(t0,2),bus,f'{cat}/{i}',lvl))
def shot(cat,i,a,b,t,pk,p=0.,lo=None,hi=None,fi=.004,fo=.03,align='onset',rate=1.,width=.6,bus='foley'):
    """one event at time t with a wanted peak (dBFS). align: onset or peak"""
    x=load(cat,i)[int(a*SR):int(b*SR)].copy()
    if rate!=1.: x=resample_poly(x,int(round(100/rate)),100,axis=0)
    x=pan(filt(x,lo,hi),p,width); x*=db(pk)/np.abs(x).max(); e=np.abs(x).max(1); j=int(np.argmax(e)) if align=='peak' else int(np.argmax(e>e.max()*.12)); put(bus,fade(x,fi,fo),t-j/SR); LOG.append((round(t,3),bus,f'{cat}/{i}',pk))
# ---------------------------------------------------------------- 1 the cart
bed('cart','437078',0,S[2]+.02,-26,[(37.5,42.5),(15.2,19.6)],fi=.5,fo=.03,lo=60,hi=7500,width=.8)
bed('mud','543775',0,S[2]+.02,-33,[(37.5,42.5),(42.5,47.5)],fi=.5,fo=.03,lo=80,hi=6000)
bed('wind','785818',0,S[2]+.02,-40,[(4,20)],fi=.6,fo=.03,lo=70,hi=3000); bed('meadow','855953',0,S[2]+.02,-45,[(4,16)],fi=.8,fo=.03,lo=900,hi=8000,p=-.2)
bed('horse','752136',3.2,S[2]+.02,-37,[(25.2,29.8)],fi=1.2,fo=.03,lo=120,hi=6000,p=.25); shot('horse','475483',.0,.53,S[2]-.33,-21,p=.12,lo=100,hi=7000,fo=.12)
# ---------------------------------------------------------------- 2 the house
bed('wind','785818',S[2],S[3]+.02,-43,[(26,44)],fi=.05,fo=.03,lo=70,hi=2200); bed('cloth','330639',S[2],S[3]+.02,-40,[(4,16)],fi=.06,fo=.05,lo=120,hi=5000,p=-.25)
bed('laugh','503620',S[2]+.05,S[3]+.02,-30.5,[(4.6,13.3)],fi=.35,fo=.10,lo=110,hi=850,p=.18,width=.2); bed('laugh','72848',S[2]+.05,S[3]+.02,-35.5,[(7.6,12.4),(20.2,24.6)],fi=.35,fo=.10,lo=150,hi=1100,p=.22,width=.2)
bed('fire','717579',S[2]+.05,S[3]+.02,-41.5,[(5,20)],fi=.3,fo=.05,lo=200,hi=4000,p=.2,width=.3)
# ---------------------------------------------------------------- 3 the church
bed('wind','620100',S[3],HIT+.2,-31.5,[(8,26)],fi=.10,fo=.25,lo=60,hi=3500,curve=[(S[3],0),(S[4]-1.42,0),(S[4]-.02,3)])
for t,pk in((S[3]+.11,-20),(S[3]+3.75,-23.5),(S[3]+7.4,-25)): shot('bell','569356',0.,5.2,t,pk,p=-.08,lo=90,hi=2200,fo=1.6,width=.4)
shot('raven','651186',9.89,11.25,S[3]+5.62,-33,p=.45,lo=250,hi=3200,fo=.2)
# ---------------------------------------------------------------- 4 the raven and the window
shot('wing','655322',.26,1.16,HIT-.62,-13,p=0.,lo=70,hi=7000,fi=.12,fo=.03)
shot('thud','276600',0.,.84,HIT,-7,lo=35,hi=1800,align='peak',bus='hit'); shot('glass','221528',0.,1.91,HIT,-6,align='onset',lo=120,bus='hit',fo=.4); shot('glass','583065',0.,2.2,HIT+.004,-8,lo=150,bus='hit',fo=.6,p=-.2); shot('glass','758207',0.,1.92,HIT+.012,-9,lo=180,bus='hit',fo=.5,p=.25); shot('glass','487138',3.92,5.67,HIT+.02,-12,lo=150,bus='hit',fo=.5)
shot('glass','341070',0.,2.4,HIT+.02,-24,rate=.5,lo=80,hi=3500,fi=.02,fo=1.6,bus='hit')          # the overcranked instant
for t,a,b,pk,p in((HIT+.71,11.56,12.89,-25,.3),(HIT+1.20,3.63,4.35,-27,-.35),(HIT+1.80,13.7,14.4,-30,.2),(HIT+2.27,8.59,9.35,-33,-.1),(HIT+2.95,3.63,4.35,-35,.25)): shot('glass','675854',a,b,t,pk,p=p,lo=600,fo=.15)
bed('wind','215853',HIT+.1,S[5]+.02,-38,[(40,60)],fi=.5,fo=.05,lo=60,hi=2000)
# ---------------------------------------------------------------- 5 the stone cross
bed('wind','215853',S[5],S[6]+.02,-33,[(40,60)],fi=.06,fo=.05,lo=70,hi=3200,curve=[(S[5],0),(S[5]+2.6,1),(S[6]-.07,3)]); bed('wind','620100',S[5],S[6]+.02,-37,[(10,30)],fi=.3,fo=.05,lo=250,hi=7000,p=.2); bed('drone','473725',S[5]+.2,S[6]+.4,-40,[(20,40)],fi=2.2,fo=.4,lo=30,hi=160,bus='drone')
# ---------------------------------------------------------------- 6 the funeral
bed('wind','620100',S[6],S[7]+.02,-39,[(34,44)],fi=.05,fo=.04,lo=60,hi=2500); bed('murmur','634880',S[6],S[7]+.02,-43,[(6,12)],fi=.08,fo=.04,lo=160,hi=1400,width=.7)
shot('sob','790618',4.48,6.72,S[6]+.22,-25,p=-.35,lo=160,hi=5000,fo=.15); shot('sob','790620',4.7,6.05,S[6]+1.75,-29,p=.22,lo=160,hi=5000,fo=.15)
CW=json.load(open(R+'/audio/caws.json')); TR=[('651186',4.62,5.04),('651186',17.59,18.43),('519591',3.85,4.45),('651186',22.73,23.13),('519591',6.56,7.14),('651186',23.42,24.02),('651186',32.64,33.27),('519591',7.33,7.89),('651186',45.29,46.1),('519591',8.46,9.05),('651186',29.22,29.7),('651186',13.75,14.45),('519591',7.93,8.28),('651186',20.69,21.28),('346318',2.1,2.53),('651186',14.89,15.76)]
PX=(.10,.20,.28,.02,.33,.40); k=0
for r,ts in enumerate(CW):
    for c in ts: i,a,b=TR[k%len(TR)]; k+=1; shot('raven',i,a,b,S[6]+c+.02,(-15,-17,-18,-16,-19,-17)[r],p=PX[r]*1.4,lo=180,hi=8000,fo=.06)
# ---------------------------------------------------------------- 7 the dead river
bed('water','318064',S[7],S[8]+.02,-33,[(12,20)],fi=.05,fo=.04,lo=70,hi=3200); bed('water','827295',S[7],S[8]+.02,-38,[(10,20)],fi=.05,fo=.04,lo=50,hi=900); bed('flies','528060',S[7],S[8]+.02,-40,[(4,10)],fi=.15,fo=.05,lo=180,hi=5000,p=.3)
# ---------------------------------------------------------------- 8 the red figure
bed('wind','620100',S[8],S[9]+.02,-31,[(48,62)],fi=.05,fo=.05,lo=70,hi=5000); bed('drone','473725',S[8]+.1,S[9]+1.6,-35,[(6,20)],fi=1.6,fo=1.7,lo=30,hi=300,bus='drone',curve=[(S[8],-4),(S[9]-.1,4),(S[9]+1.6,-8)])
# ---------------------------------------------------------------- 9 the girl: almost nothing
bed('wind','215853',S[9],S[10]+.02,-50,[(120,130)],fi=.4,fo=1.2,lo=60,hi=700); shot('cloth','330638',16.0,16.9,S[9]+1.22,-42,lo=200,hi=3000,fi=.1,fo=.4)
# ---------------------------------------------------------------- 10 silence, the drop, the blood
bed('wind','215853',S[10],S[11],-62,[(140,150)],fi=.3,fo=.01,lo=80,hi=600,curve=[(S[10],0),(SPLAT,0),(S[11]-.67,10)])
shot('splat','406582',0.,.97,SPLAT,-11,align='peak',lo=45,hi=6500,fo=.2,bus='hit'); shot('splat','55234',0.,1.25,SPLAT+.01,-15,align='peak',lo=40,hi=3500,fo=.3,bus='hit'); shot('drip','533146',0.,.63,SPLAT+.015,-17,align='peak',lo=80,bus='hit',p=.1)
for t,i,pk,p in((SPLAT+.463,'68328',-31,-.2),(SPLAT+.933,'533146',-34,.25)): shot('drip',i,0.,.6,t,pk,p=p,lo=120,fo=.1,align='peak')
bed('drone','266413',SPLAT+.35,S[11],-31,[(46,60)],fi=1.2,fo=.004,lo=28,hi=520,bus='drone',curve=[(SPLAT,-12),(SPLAT+1.78,-4),(S[11]-.67,3),(S[11],6)]); bed('bow','465558',SPLAT+1.18,S[11],-40,[(20,30)],fi=1.5,fo=.004,lo=60,hi=1400,bus='drone',curve=[(SPLAT+1.18,-8),(S[11],5)])
# ---------------------------------------------------------------- narration
v=np.zeros(N)
for i,t in enumerate(VO):
    x=np.frombuffer(subprocess.run([FF,'-v','error','-i',f'{R}/audio/vo2/A_{i+1:02d}.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(np.float64); a=int(t*SR); v[a:a+len(x)]+=x; print('VO',i+1,round(t,3),'->',round(t+len(x)/SR,3))
wavfile.write(W+'vo_raw.wav',SR,v.astype(np.float32))
m=subprocess.run([FF,'-hide_banner','-i',W+'vo_raw.wav','-af','loudnorm=I=-19:TP=-3.2:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(m[m.rindex('{'):m.rindex('}')+1]); print('VO loudness in',j['input_i'],'TP',j['input_tp'])
subprocess.run([FF,'-v','error','-y','-i',W+'vo_raw.wav','-af',f"loudnorm=I=-19:TP=-3.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar',str(SR),'-c:a','pcm_f32le',W+'vo.wav'],check=True)
v=wavfile.read(W+'vo.wav')[1].astype(np.float64); v=v if v.ndim==1 else v[:,0]; v=np.pad(v,(0,max(0,N-len(v))))[:N]
# ---------------------------------------------------------------- duck the beds under the voice
e=np.sqrt(np.maximum(uniform_filter1d(v**2,int(.05*SR)),0.)); on=(maximum_filter1d(e,int(.30*SR))>db(-42)).astype(float); g=gaussian_filter1d(on,.09*SR); DK=dict(bed=-5.,foley=-5.,hit=-3.,drone=-3.); fx=np.zeros((N,2))
for k,x in BUS.items(): fx+=x*db(DK[k]*g)[:,None]
# limiter on the effects only, look-ahead 3 ms
ce=db(-4.2); pk=maximum_filter1d(np.abs(fx).max(1),int(.006*SR)); gr=np.minimum(1.,ce/np.maximum(pk,1e-9)); gr=uniform_filter1d(gr,int(.003*SR)); fx*=gr[:,None]; print('limiter max reduction dB',round(20*np.log10(gr.min()),1))
end=int(round(S[11]*SR)); n=int(.006*SR); w=np.ones(N); w[end-n:end]=np.linspace(1,0,n); w[end:]=0; fx*=w[:,None]
mix=fx+v[:,None]; 
for k,x in dict(mix=mix,fx=fx,vo=np.stack([v,v],1)).items(): wavfile.write(W+k+'.wav',SR,x.astype(np.float32))
def meter(p):
    o=subprocess.run([FF,'-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; s=o[o.rindex('Summary'):]; return {k:float(re.search(r,s).group(1)) for k,r in dict(I=r'I:\s+(-?[\d.]+) LUFS',LRA=r'LRA:\s+(-?[\d.]+) LU',TP=r'Peak:\s+(-?[\d.]+) dBFS').items()}
for k in('mix','fx','vo'): print(k,meter(W+k+'.wav'))
# how far the effects sit under each line
for i,t in enumerate(VO): a=int(t*SR); x=v[a:]; L=int(np.where(np.abs(x[:int(7*SR)])>1e-4)[0].max()) if i==9 else int(min(VO[i+1]-t,7)*SR); L=min(L,np.where(np.abs(x[:L])>1e-4)[0].max()); print('line',i+1,'voice',round(rms(v[a:a+L]),1),'effects',round(rms(fx[a:a+L]),1))
