"""own embroidery pattern (scrolling vine, rosettes, acanthus leaves), drawn stitch by stitch -> assets/tex/scroll.png (tile .42 x .078 m)"""
import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFilter
R=(os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + '/assets/tex'); os.makedirs(R,exist_ok=True)
W,H=4096,768; rng=np.random.default_rng(12); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); mm=W/420.
def wrap(p,q,w,c):
    for o in(-W,0,W):
        if max(p[0],q[0])+o>-60 and min(p[0],q[0])+o<W+60: d.line([(p[0]+o,p[1]),(q[0]+o,q[1])],fill=int(c),width=int(round(w)))
def stitch(path,w0,w1=None,gap=.42,ang=.62,thread=.36,skip=.015):
    """rope of slanted stitches along a path (px)"""
    path=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; n=int(L[-1]/(gap*mm)); w1=w0 if w1 is None else w1
    for s in np.linspace(0,L[-1],max(n,2)):
        if rng.random()<skip: continue
        p=np.array([np.interp(s,L,path[:,0]),np.interp(s,L,path[:,1])]); e=3.; q=np.array([np.interp(min(s+e,L[-1]),L,path[:,0]),np.interp(min(s+e,L[-1]),L,path[:,1])])-np.array([np.interp(max(s-e,0),L,path[:,0]),np.interp(max(s-e,0),L,path[:,1])]); a=math.atan2(q[1],q[0])+ang+rng.normal(0,.07); w=(w0+(w1-w0)*s/L[-1])*mm; v=np.array([math.cos(a),math.sin(a)])*w/2/max(math.sin(ang),.3); wrap(p-v,p+v,thread*mm,rng.uniform(165,255))
def leaf(p,a,L,w,bend=.35,lobes=4):
    """satin stitched acanthus leaf"""
    L*=mm; w*=mm; n=int(L/(.40*mm)); mid=[]
    for i in range(n+1): t=i/n; aa=a+bend*t; mid.append((p[0]+L*t*math.cos(a+bend*t*.5),p[1]+L*t*math.sin(a+bend*t*.5),aa,t))
    for x,y,aa,t in mid:
        prof=math.sin(math.pi*min(1,.06+t*.94))**.75*(.72+.28*abs(math.sin(math.pi*lobes*t)))
        for s in(-1,1):
            if rng.random()<.02: continue
            b=aa+s*(.85-.25*t)+rng.normal(0,.05); l=w/2*prof*rng.uniform(.9,1.06)/math.sin(.8); wrap((x+math.cos(aa)*1.,y+s*.18*mm),(x+math.cos(b)*l,y+math.sin(b)*l),.34*mm,rng.uniform(130,245))
    stitch([(x,y) for x,y,_,_ in mid],.55,.3,gap=.5)
def rosette(c,r,k=6):
    r*=mm
    for q in range(k):
        a=q/k*2*math.pi+.3; pc=(c[0]+math.cos(a)*r*.58,c[1]+math.sin(a)*r*.58); th=np.linspace(0,2*math.pi,34); stitch(np.c_[pc[0]+np.cos(th)*r*.40,pc[1]+np.sin(th)*r*.40],.85,gap=.40)
        for i in range(7): t=(i+.5)/7; b=a+rng.normal(0,.1); wrap((c[0]+math.cos(b)*r*(.30+.0*t)+math.cos(a+1.57)*(t-.5)*r*.40,c[1]+math.sin(b)*r*.30+math.sin(a+1.57)*(t-.5)*r*.40),(c[0]+math.cos(b)*r*.88+math.cos(a+1.57)*(t-.5)*r*.40,c[1]+math.sin(b)*r*.88+math.sin(a+1.57)*(t-.5)*r*.40),.26*mm,rng.uniform(110,200))
    for i in range(26): t=rng.random()**.5*r*.27; a=rng.uniform(0,6.28); x,y=c[0]+math.cos(a)*t,c[1]+math.sin(a)*t; [d.ellipse([x+o-.42*mm,y-.42*mm,x+o+.42*mm,y+.42*mm],fill=int(rng.uniform(190,255))) for o in(-W,0,W)]
def spiral(p,a0,s,r0,turn=2.1,n=90):
    """curl starting at p with heading a0, turning s"""
    P=[np.array(p,float)]; a=a0;
    for i in range(n): t=i/n; rad=r0*mm*(1-.80*t)**1.1; st=turn*2*math.pi*r0*mm*.62/n; a+=s*st/rad; P.append(P[-1]+st*np.array([math.cos(a),math.sin(a)]))
    return np.array(P)
lam=W/3; A=15.5*mm; yc=H*.5; X=np.arange(0,W+1,3.); Y=lambda x:yc+A*np.sin(2*math.pi*x/lam)
stitch(np.c_[X,Y(X)],1.9,gap=.40)
for k in range(6):
    xt=lam*(k*.5+.25); top=1 if k%2==0 else -1; c0=np.array([xt+3*mm,yc-top*7.5*mm]); th=np.linspace(0,1,130); a_=top*(math.pi/2+.75)-top*th*2*math.pi*1.22*-1; rr=(20.5-11.5*th**.8)*mm; S=np.c_[c0[0]+np.cos(a_)*rr*1.12,c0[1]+np.sin(a_)*rr]; stitch(S,1.7,.9); rosette(c0,8.6,6 if k%3 else 5)
    for j,(q,side) in enumerate(((.12,-1),(.24,-1),(.36,-1),(.47,-1),(.58,-1),(.70,-1),(.82,1))): i=int(q*(len(S)-2)); t=S[i+1]-S[i]; a=math.atan2(t[1],t[0]); leaf(S[i],a+top*side*-1*.95,9.0-.5*j,4.4,bend=top*side*.5)
    for q,side in((-.17,1),(-.06,-1),(.07,1),(.18,-1)):
        x=xt+lam*q; a=math.atan2(Y(x+4)-Y(x-4),8); leaf((x,Y(x)),a+side*.85,11.5,5.2,bend=-side*.55)
    xb=xt; yb=Y(xt)+top*13*mm; leaf((xb,Y(xb)+top*2*mm),top*1.2,12,5.5,bend=top*.5); leaf((xb,Y(xb)+top*2*mm),math.pi-top*1.2 if top>0 else math.pi+1.2,12,5.5,bend=-top*.5)
    for i in range(5): b=xb+rng.normal(0,9)*mm; yy=(6+rng.uniform(0,4))*mm if top<0 else H-(6+rng.uniform(0,4))*mm; [d.ellipse([b+o-.7*mm,yy-.7*mm,b+o+.7*mm,yy+.7*mm],fill=210) for o in(-W,0,W)]
xs=np.arange(0,W+1,6.)
for y,w in((2.4,1.5),(4.8,.8),(75.4,1.5),(73.0,.8)): stitch(np.c_[xs,np.full(len(xs),y*mm)],w,gap=.45)
im=im.filter(ImageFilter.GaussianBlur(.9)); im.save(R+'/scroll.png'); im.resize((W//3,H//3)).save((os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + '/preview/scroll.png')); print(np.asarray(im).mean())
