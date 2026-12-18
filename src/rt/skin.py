"""living skin: MPFB2 enhanced_skin (sss.png weighted subsurface) + zone albedo, zone roughness, pores, fine lines"""
from rt.core import *
import rt.core as core
from rt import mp
def landmarks(o,v):
    B=mp.groups(o,'body'); L={}
    for S in'lr': i=mp.groups(o,f'helper-{S}-eye'); q=v[i]; L['eye'+S]=(q.max(0)+q.min(0))/2; L['R']=float(np.ptp(q[:,0])/2)
    e=(L['eyel']+L['eyer'])/2; lp=v[mp.groups(o,'lips')]; L['lip']=lp.mean(0); L['lipw']=float(np.ptp(lp[:,0])/2); b=v[B]; m=b[(np.abs(b[:,0]-e[0])<.012)&(b[:,2]<e[2]-.012)&(b[:,2]>L['lip'][2]+.012)]; L['nose']=m[np.argmin(m[:,1])]; c=b[(np.abs(b[:,0]-e[0])<.010)&(b[:,2]<L['lip'][2]-.018)&(b[:,2]>L['lip'][2]-.065)]; L['chin']=c[np.argmin(c[:,1])]; L['top']=b[:,2].max(); L['e']=e; return L
def maps(o,v,L):
    g=lambda c,r:np.exp(-(((v-np.asarray(c))/np.asarray(r))**2).sum(1)); R={}; e=L['e']; fw=smooth(e[1]+.055,e[1]+.02,v[:,1])
    R['mlip']=np.zeros(len(v)); R['mlip'][mp.groups(o,'lips',.3)]=1.; R['mnail']=np.zeros(len(v)); R['mnail'][mp.groups(o,'fingernails',.3)]=1.; R['mear']=np.zeros(len(v)); R['mear'][mp.groups(o,'ears',.3)]=1.
    ue=0; lid=0
    for S in'lr': c=L['eye'+S]; sg=np.sign(c[0]-e[0]); ue=ue+g(c+[-sg*.003,-.012,-.0150],(.0175,.03,.0075))+.55*g(c+[-sg*.0135,-.010,-.004],(.0065,.03,.009)); lid=lid+g(c+[0,-.012,.0085],(.019,.03,.0075))
    R['mue']=np.clip(ue,0,1)*fw; R['mlid']=np.clip(lid,0,1)*fw; n=L['nose']
    R['mt']=np.clip(g(n+[0,0,.002],(.011,.02,.011))+.75*g(n+[0,.01,.026],(.009,.02,.025))+.9*g(e+[0,-.01,.050],(.036,.04,.022))+.6*g(L['chin'],(.014,.02,.012)),0,1)*fw
    R['mch']=np.clip(sum(g([e[0]+s*.043,n[1]+.028,n[2]+.004],(.022,.035,.019)) for s in(1,-1)),0,1); R['mnw']=np.clip(sum(g([e[0]+s*.0155,n[1]+.016,n[2]-.005],(.0055,.012,.008)) for s in(1,-1)),0,1)
    R['wf']=v[:,2]-e[2]-.030+1.6*(v[:,0]-e[0])**2; R['wm']=g(e+[0,-.005,.052],(.040,.05,.020))*fw; cr=0; R['wa']=np.zeros(len(v))
    for S in'lr': c=L['eye'+S]; sg=np.sign(c[0]-e[0]); q=c+[sg*.0165,0,-.001]; dx=(v[:,0]-q[0])*sg; dz=v[:,2]-q[2]; cr=cr+np.exp(-((np.hypot(dx,dz)-.014)/.010)**2)*smooth(0,.008,dx)*smooth(e[1]+.06,e[1]+.03,v[:,1]); R['wa']=np.where((v[:,0]-e[0])*sg>0,np.arctan2(dz,np.maximum(dx,.0015)),R['wa'])
    R['wc']=np.clip(cr,0,1)
    k=0
    for i in range(2,6):
        for S in'LR':
            b=f'finger{i}-1.{S}'
            if b in o.vertex_groups: 
                pass
    return R
def handmaps(K):
    """finger joint coordinates, dorsal masks and tendon lines (rest pose)"""
    v=K.v; n=len(v); N_=vnor(K.o); R={k:np.full(n,-1.) for k in('kp','kq')}; R['kd']=np.zeros(n); R['dz']=np.zeros(n); T=[]; h=lambda b:K.rest[K.ix[b]][:3,3]; d=lambda b:K.rest[K.ix[b]][:3,1]
    for S in'LR':
        pn=K.flex['palm.'+S]; nl=K.flex['nail.'+S]; hw=K.W[:,[i for i,q in enumerate(K.names) if q.endswith('.'+S) and any(x in q for x in('wrist','finger','metacarpal'))]].sum(1); R['dz']=np.maximum(R['dz'],smooth(.3,.8,hw)*smooth(.15,.6,-(N_@pn)))
        for f in range(1,6):
            w=K.W[:,[K.ix[f'finger{f}-{j}.{S}'] for j in(1,2,3)]].sum(1); m=w>.5; b2,b3=f'finger{f}-2.{S}',f'finger{f}-3.{S}'; R['kp'][m]=(v[m]-h(b2))@d(b2); R['kq'][m]=(v[m]-h(b3))@d(b3); R['kd'][m]=smooth(-.1,.5,N_[m]@(nl if f==1 else -pn))
            if S=='L' and f>1: a=h('wrist.L')-pn*.016; b=h(f'finger{f}-1.L')-pn*.009; T.append((a+(b-a)*.18,b,-pn))
    return R,T
def skin(name='Skin',tone=(.50,.338,.265),age=0.,dark=1.,pore=1.,fog=True,oily=1.,hand=None,hands=1.,scalp=.72):
    mp.enable(); import importlib; E=importlib.import_module(mp.MOD+'.entities.material.enhancedskinmaterial').EnhancedSkinMaterial
    m=D.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); x=E(dict(skin_material_type='ENHANCED_SSS',scale_factor='METER')); x.apply_node_tree(m)
    gn=next(n for n in m.node_tree.nodes if n.type=='GROUP'); g=gn.node_tree; N=NT(g); P=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED'); BC=P.inputs['Base Color'].links[0].from_node; MX=next(n for n in g.nodes if n.type=='MIX_RGB' or n.name=='Mix')
    for k,v in dict(colorMixInStrength=0.,Clearcoat=.07,Roughness=.46).items():
        if k in gn.inputs: gn.inputs[k].default_value=v
    for k,v in {'Clearcoat Roughness':.28,'SSS strength':.42,'SSS radius scale':.0062,'SSS radius R':1.,'SSS radius G':.36,'SSS radius B':.20,'Pore scale':2200.,'Pore detail':3.,'Pore strength':.10}.items():
        if k in gn.inputs: gn.inputs[k].default_value=v
    at=N.new('ShaderNodeAttribute',attribute_name='rest',attribute_type='GEOMETRY'); p=at.outputs['Vector']; A=lambda q:N.attr(q)
    big=N.noise(p,17,5,.6); mid=N.noise(p,75,5,.62); fine=N.noise(p,380,4,.6); ven=N.noise(p,34,6,.7,.6)
    t=np.array(tone); c=N.mix(N.mr(big,.32,.68,0,1),tuple(t*[.93,.86,.85]),tuple(t*[1.05,1.08,1.08])); c=N.mix(N.mul(N.mr(mid,.42,.70,0,1),.30),c,tuple(t*[.97,.74,.72])); c=N.mix(N.mul(N.mr(ven,.55,.72,0,1),.22),c,tuple(t*[.90,.66,.66]))
    fr=N.voro(p,430,'F1'); fk=N.mul(N.mr(fr,.10,.22,1,0),N.mr(N.noise(p,60,3),.48,.62,0,1)); c=N.mix(N.mul(fk,N.add(.16+.35*age,N.mul(A('mch'),.22))),c,tuple(t*[.62,.46,.42]))   # freckles and pigment
    mo=N.voro(N.mapping(p,loc=(.37,.11,.05)),19,'F1'); c=N.mix(N.mul(N.mul(N.mr(N.add(mo,N.mul(N.sub(fine,.5),.012)),.010,.026,1,0,True),.62),N.mr(N.attr('mt'),.1,.4,1,0)),c,tuple(t*[.42,.26,.22]))                                                                                   # a few moles
    c=N.mix(N.mul(A('mch'),.34),c,tuple(t*[1.0,.70,.70])); c=N.mix(N.mul(A('mt'),.14),c,tuple(t*[1.0,.80,.80])); c=N.mix(N.mul(A('mnw'),.45),c,tuple(t*[.86,.55,.55])); c=N.mix(N.mul(A('mear'),.35),c,tuple(t*[1.,.64,.62]))
    ub=N.mul(A('mue'),N.mr(mid,.30,.62,.65,1.05)); c=N.mix(N.math('MULTIPLY',ub,.72*dark,clamp=True),c,tuple(t*[.44,.30,.36])); c=N.mix(N.math('MULTIPLY',A('mlid'),.55*dark,clamp=True),c,tuple(t*[.50,.34,.38]))
    c=N.mix(N.mul(N.mr(A('mscalp'),.15,.8,0,1,True),scalp),c,tuple(t*[.20,.18,.18]))
    H0=None
    if hand is not None:
        kp,kq,kd,dz=A('kp'),A('kq'),A('kd'),A('dz'); gs=lambda x,w:N.math('EXPONENT',N.mul(N.math('POWER',N.div(x,w),2.),-1)); nj=N.mul(N.sub(N.noise(p,260,3),.5),.0016); cr=None
        for k_,w_,pr in((kp,.0062,.0021),(kq,.0036,.0015)): q=N.add(k_,nj); l=N.mul(N.math('POWER',N.math('ABSOLUTE',N.math('SINE',N.mul(q,math.pi/pr))),.6),gs(q,w_)); g_=N.mul(gs(q,w_*1.1),1.); cr=(l,g_) if cr is None else (N.math('MAXIMUM',cr[0],l),N.math('MAXIMUM',cr[1],g_))
        env=cr[1]; c=N.mix(N.mul(N.mul(env,kd),.42*min(1,hands+.4)),c,tuple(t*[.80,.50,.47])); tip=N.mr(kq,.004,.018,0,1,True); c=N.mix(N.mul(tip,.30),c,tuple(t*[.95,.66,.62]))
        ab=N.sep(p); pa=N.comb(N.math('ABSOLUTE',ab[0]),ab[1],ab[2]); tn=None
        for a_,b_,nn in hand: d_=(b_-a_); L_=float(np.linalg.norm(d_)); d_=d_/L_; e_=np.cross(d_,nn); e_/=np.linalg.norm(e_); q=N.vm('SUBTRACT',pa,tuple(a_)); lat=N.vm('DOT_PRODUCT',q,tuple(e_)); al=N.vm('DOT_PRODUCT',q,tuple(d_)); z=N.mul(gs(lat,.0030),N.mul(N.mr(al,0,.020,0,1,True),N.mr(al,L_-.004,L_+.010,1,0,True))); tn=z if tn is None else N.math('MAXIMUM',tn,z)
        vv=N.noise(N.mapping(pa,loc=(.3,.1,.7)),30,2,.5,.5); vn=N.mul(N.mr(N.math('ABSOLUTE',N.sub(vv,.5)),.0,.030,1,0,True),N.mr(N.noise(p,22,2),.42,.56,0,1,True)); c=N.mix(N.mul(N.mul(vn,dz),.26*min(1,hands+.1)),c,tuple(t*[.62,.62,.70]))
        H0=N.add(N.mul(N.add(N.mul(N.mul(tn,dz),.00075),N.mul(N.mul(vn,dz),.00042)),hands),N.mul(N.mul(N.mul(N.sub(N.mul(cr[0],.5),N.mul(env,.15)),kd),.00042),min(1,hands+.45)))
        ti=N.new('ShaderNodeTexImage'); ti.image=D.images.load(mp.DATA+'/textures/mpfb_fingernails.jpg',check_existing=True); ti.image.colorspace_settings.name='Non-Color'; uvn=N.new('ShaderNodeUVMap'); uvn.uv_map='UVMap'; N.l.new(uvn.outputs[0],ti.inputs[0]); nail=N.math('MAXIMUM',N.mr(ti.outputs[0],.25,.6,0,1,True),N.mr(A('mnail'),.55,.8,0,1,True))
    else: nail=A('mnail')
    lp=A('mlip'); ll=N.noise(N.mapping(p,scale=(1.,.25,.25)),900,3,.6); lc=N.mix(N.mr(ll,.35,.7,0,1),(.235,.066,.060),(.33,.112,.098)); c=N.mix(N.mul(N.mr(lp,.25,.85,0,1,True),.88),c,lc); c=N.mix(N.mul(nail,.65),c,tuple(t*[1.15,1.08,1.05]))
    N.l.new(c,BC.inputs[0]) if BC.type in('BRIGHTCONTRAST',) else N.l.new(c,P.inputs['Base Color'])
    ro=N.add(.50,N.mul(N.sub(mid,.5),.22)); ro=N.mixf(A('mt'),ro,N.add(.295+.06*(1-oily),N.mul(N.sub(fine,.5),.20))); ro=N.mixf(N.mul(A('mch'),.8),ro,.56); ro=N.mixf(A('mlip'),ro,N.add(.30,N.mul(N.sub(ll,.5),.25))); ro=N.mixf(nail,ro,.20); ro=N.mixf(N.mul(A('mlid'),.6),ro,.36); N.l.new(ro,P.inputs['Roughness'])
    # pores: round pits (denser on nose / cheeks), polygonal skin lines, lip furrows, age lines
    pv=N.voro(N.vm('ADD',p,N.vm('SCALE',N.noise(p,900,2,color=True),scale=.0006)),1900,'F1'); pit=N.mr(pv,.04,.50,0,1,True); pd=N.add(.35,N.add(N.mul(A('mch'),.75),N.mul(A('mt'),.65))); ln=N.mr(N.voro(p,1700,'DISTANCE_TO_EDGE'),.0,.10,0,1); un=N.noise(p,210,4,.6)
    h=N.add(N.add(N.mul(pit,N.mul(pd,.62)),N.mul(N.mul(ln,N.mr(un,.35,.65,.3,1)),.15)),N.add(N.mul(un,.80),N.mul(fine,.35))); h=N.mixf(A('mlip'),h,N.mul(ll,2.4)); h=N.mixf(nail,h,.5)
    if age>0: wr=N.noise(N.mapping(p,scale=(.35,1.,1.5)),140,4,.62,.8); h=N.add(h,N.mul(N.mr(wr,.35,.6,0,1),1.5*age)); wn=N.noise(p,42,3); w1=N.math('POWER',N.math('ABSOLUTE',N.math('SINE',N.mul(N.add(A('wf'),N.mul(N.sub(wn,.5),.010)),math.pi/.0075))),.35); w2=N.math('POWER',N.math('ABSOLUTE',N.math('SINE',N.add(N.mul(A('wa'),5.2),N.mul(N.sub(wn,.5),2.2)))),.35); ww=N.add(N.mul(N.mul(N.sub(w1,1),A('wm')),.00040*age),N.mul(N.mul(N.sub(w2,1),A('wc')),.00034*age)); H0=ww if H0 is None else N.add(H0,ww)
    ob=next(n for n in g.nodes if n.type=='BUMP'); b0=N.bump(H0,1.,1.) if H0 is not None else None; b=N.bump(h,.75*pore,.00024,b0); N.l.new(b,ob.inputs['Normal']); ob.inputs['Distance'].default_value=.00010
    P.inputs['Specular IOR Level'].default_value=.46; P.inputs['IOR'].default_value=1.40
    try: P.subsurface_method='RANDOM_WALK'
    except Exception: pass
    if 'Subsurface Scale' in P.inputs: P.inputs['Subsurface Scale'].default_value=1.
    M=NT(m.node_tree); out=next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
    if fog and core.FOG: f=M.new('ShaderNodeGroup'); f.node_tree=core.FOG['shade']; M.l.new(gn.outputs[0],f.inputs[0]); M.l.new(f.outputs[0],out.inputs[0]); m.cycles.emission_sampling='NONE'
    return m
