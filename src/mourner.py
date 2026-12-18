"""mourner no.1: an old farmer, bareheaded, hat held in both hands, weight on the left leg"""
from rt.core import *
from rt import folk,brim,garment as g,hair
from rt.folk import Folk
import laven
POSE=dict(shift=.040,roll=3.5,stoop=20.,side=-5.,twist=7.,head=(13.,14.,-6.),feet=((.03,12),(-.07,24)))
HOLD=dict(c=(.035,-.345,.825),ax=(.05,-.95,.26),an=(60.,120.))
def old_farmer(fog=True,lod=0,seed=11):
    s=Folk('Farmer',gender=1.,age=.80,muscle=.48,weight=.52,prop=.42,height=.50,seed=seed,fog=fog,lod=lod,targets=dict(folk.OLD,**{'head/head-square':.20,'chin/chin-prominent-incr':.12}))
    K=s.K; s.stand(**POSE); h=folk.hat(folk.felt(fog=fog),g.silk('HatBand',.010,fog),'wide',3); brim.hold(K,h,**HOLD)
    s.lids(9.,-2.); s.flesh(hands=.42,gaze=(0,0,-.30)); gm=hair.hairmat('FarmerHair',(.085,.080,.076),.34,.45,.06,.5,fog,grey=.62); s.brows(gm,n=420,thick=.00006,L=(.009,.016),drop=.001); s.hairs('recede',gm,L=(.035,.065)); s.beard(gm,L=(.026,.050))
    wo=g.wool('FarmerDoublet',(.050,.047,.044),.0014,fog=fog,worn=.7); ck=g.wool('FarmerCloak',(.030,.029,.028),.0019,slub=.7,fog=fog,worn=.8,bump=.75); cp=g.wool('FarmerCape',(.030,.029,.028),.0017,slub=.25,fog=fog,worn=.6,bump=.65); li=folk.linen(fog=fog)
    s.tunic(wo); s.buttons(folk.felt('ButtonCloth',.030,fog)); s.collar(li,skip=('neck',)); s.band(li); s.cloak(ck,L=1.02,gap=.50); s.cape(cp); s.legs(wo,g.wool('Hose',(.022,.021,.020),.0016,fog=fog),folk.leather(fog=fog))
    s.add(h)
    if lod==0: fz=hair.hairmat('WoolFuzzM',(.12,.118,.115),.5,.6,0,.4,fog); s.add(g.fuzzcloth(s.clkob,90000,s.rng,fz,L=(.001,.0034),r=.000010)); s.add(g.fuzzcloth(s.tunob,40000,s.rng,fz,L=(.001,.003),r=.000010))
    return s
