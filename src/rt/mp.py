"""MPFB2 humans: anatomical base mesh + targets + 163-bone rig. Everything downstream reads numpy from here."""
from rt.core import *
import gzip,json,os,sys
EXT=os.environ.get('MPFB_EXT_DIR', os.path.expanduser('~/.config/blender/5.1/extensions/user_default')).replace('\\','/'); DATA=EXT+'/mpfb/data'
MOD=os.environ.get('MPFB_MODULE', 'bl_ext.blender_org.mpfb')
_on=False
def enable():
    global _on, MOD
    if _on: return
    import addon_utils; P=bpy.context.preferences
    if os.path.isdir(EXT):
        repo_name = MOD.split('.')[1] if MOD.startswith('bl_ext.') else 'user_default'
        r=P.extensions.repos.get(repo_name) or P.extensions.repos.new(name=repo_name,module=repo_name,custom_directory=EXT); r.enabled=True
    addon_utils.extensions_refresh(ensure_wheels=False) if hasattr(addon_utils,'extensions_refresh') else None
    m=None
    for cand in (MOD, 'bl_ext.blender_org.mpfb', 'bl_ext.user_default.mpfb', 'bl_ext.neohotaru.mpfb'):
        m=addon_utils.enable(cand,default_set=True,persistent=True)
        if m: MOD=cand; break
    assert m, f'MPFB2 extension not found (tried {MOD}; set MPFB_EXT_DIR / MPFB_MODULE)'
    try: P.addons[MOD].preferences.mpfb_user_data=ROOT+'/mpfb-home'
    except Exception as e: print('pref',e)
    _on=True
def svc(n): import importlib; return importlib.import_module(MOD+'.services.'+n)
def human(name,gender=0.,age=.5,muscle=.5,weight=.5,prop=.5,height=.5,cup=.4,firm=.6,targets={},rig=True):
    enable(); HS=svc('humanservice').HumanService; TS=svc('targetservice').TargetService
    d=dict(gender=gender,age=age,muscle=muscle,weight=weight,proportions=prop,height=height,cupsize=cup,firmness=firm,race=dict(asian=0.,caucasian=1.,african=0.))
    o=HS.create_human(mask_helpers=False,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=.1,macro_detail_dict=d)
    o.name=name
    for k,w in targets.items():
        for q in ([k] if '*' not in k else [k.replace('*','l',1),k.replace('*','r',1)]):
            p=f'{DATA}/targets/{q}.target.gz'; assert os.path.exists(p),p; TS.load_target(o,p,weight=float(w),name=q.split('/')[-1])
    TS.bake_targets(o); v=co(o); z0=v[groups(o,'body')][:,2].min(); v[:,2]-=z0; setco(o,v)
    a=None
    if rig: a=HS.add_builtin_rig(o,'default'); a.name=name+'Rig'
    return o,a
def groups(o,name,th=.5):
    g=o.vertex_groups.get(name); assert g,(name,[x.name for x in o.vertex_groups][:400]); i=g.index; return np.array([v.index for v in o.data.vertices if any(x.group==i and x.weight>th for x in v.groups)],int)
def weights(o):
    """dense dict bone->array"""
    n=len(o.data.vertices); W={}; nm=[g.name for g in o.vertex_groups]
    for v in o.data.vertices:
        for x in v.groups:
            W.setdefault(nm[x.group],np.zeros(n,np.float32))[v.index]=x.weight
    return W
def faces(o):
    m=o.data; L=np.zeros(len(m.loops),np.int32); m.loops.foreach_get('vertex_index',L); s=np.zeros(len(m.polygons),np.int32); m.polygons.foreach_get('loop_start',s); t=np.zeros(len(m.polygons),np.int32); m.polygons.foreach_get('loop_total',t); assert (t==4).all(),np.unique(t); return L[s[0]:].reshape(-1,4)
def extract(o,V,keep,name,mat=None,rest=None,levels=2,extra={}):
    """new mesh object from the posed vertices V of human o, faces whose verts all lie in keep (bool mask or indices); carries MPFB UVs"""
    n=len(V); k=np.zeros(n,bool); k[keep]=True; F=faces(o); ok=k[F].all(1); Fk=F[ok]; used=np.unique(Fk); r=np.full(n,-1); r[used]=np.arange(len(used)); uvl=o.data.uv_layers.active; uv=None
    q=mesh(name,V[used],r[Fk],mat)
    if uvl:
        a=np.zeros(len(o.data.loops)*2,np.float32); uvl.data.foreach_get('uv',a); a=a.reshape(-1,4,2)[ok].reshape(-1,2); l=q.data.uv_layers.get('UVMap') or q.data.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',a.ravel())
    R=(o_rest(o) if rest is None else rest)[used]; at=q.data.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',R.astype(np.float32).ravel())
    for kx,va in extra.items(): attr(q,kx,np.asarray(va)[used])
    q.data.polygons.foreach_set('use_smooth',[True]*len(q.data.polygons))
    if levels: m=q.modifiers.new('sub','SUBSURF'); m.levels=min(levels,1); m.render_levels=levels
    return q,used
def o_rest(o): return co(o)
