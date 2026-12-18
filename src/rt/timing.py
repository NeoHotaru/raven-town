FPS=24
W,H=1440,1080
# shot: (frames, vo start offset seconds or None)
SHOTS={1:(187,.90),2:(199,.60),3:(235,.70),4:(96,1.20),5:(200,.80),6:(92,1.10),7:(70,.90),8:(92,1.30),9:(97,.80),10:(181,2.80),11:(96,None)}
def start(n): return sum(SHOTS[i][0] for i in range(1,n))
TOTAL=sum(v[0] for v in SHOTS.values())
if __name__=='__main__':
    for n,(f,v) in SHOTS.items(): print(n,f,round(f/FPS,2),'start',round(start(n)/FPS,3))
    print(TOTAL,TOTAL/FPS)
