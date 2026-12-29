"""Shared tools for the Miura exterior detail parts (mm; x across, +x = car's left; y front(-) to rear(+); z up).

Source  : the ORIGINAL game model, dumped to cache/src.pkl  {"object material": (V, F)}, scaled x1001.378 like experiment 06.
Panels  : experiment 06 NURBS panels, tessellated (panels()).
Part    : one named CAD body. A group script returns a list of Parts; run_group() writes STEP, reads it back, and checks THAT.
"""
import os, sys, json, pickle, time, numpy as np
from dataclasses import dataclass, field
ROOT = os.path.dirname(os.path.abspath(__file__)); CACHE = f'{ROOT}/cache'; OUT = f'{ROOT}/out'
PANEL_DIR = os.environ.get('PANEL_DIR', os.path.abspath(f'{ROOT}/../../../06-lamborghini-miura-p400-full-body/output'))

MATS = {  # name: (rgb, roughness, metallic, alpha)
 'paint': ((.80,.28,.03),.25,0,1), 'chrome': ((.80,.80,.82),.12,1,1), 'satin': ((.55,.55,.57),.35,1,1),
 'black': ((.03,.03,.03),.45,0,1), 'rubber': ((.015,.015,.015),.8,0,1), 'steel': ((.4,.4,.42),.35,1,1),
 'glass': ((.75,.85,.85),.03,0,.22), 'lens_clear': ((.9,.93,.95),.05,0,.35), 'lens_red': ((.65,.02,.02),.1,0,.9),
 'lens_amber': ((.95,.38,.02),.1,0,.9), 'reflector': ((.9,.9,.9),.08,1,1), 'white': ((.85,.85,.85),.4,0,1), 'gold': ((.85,.6,.15),.25,1,1)}

@dataclass
class Part:
    name: str                       # snake_case, ends in _left/_right when handed
    shape: object                   # build123d Shape: closed solid(s) unless sheet=True
    mat: str                        # key of MATS
    src: object = None              # (V,F) of the game-mesh piece it replaces (None = not in the source)
    note: str = ''                  # what was measured / assumed
    reconstructed: bool = False     # True when the source has no such part
    sheet: bool = False

# ---------- source mesh ----------
_S = None
def src(name):
    """(V, F) of one source object; name is '<object> <material>', see names()"""
    global _S
    if _S is None: _S = pickle.load(open(f'{CACHE}/src.pkl','rb'))
    return _S[name]
def names():
    src('body_a chrome'); return sorted(_S)
def tris(F): return np.array([(f[0],f[i],f[i+1]) for f in F for i in range(1,len(f)-1)])
def islands(V, F, tol=.05):
    """split into connected pieces (vertices welded at tol mm); list of (V,F), biggest first"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k = np.round(V/tol).astype(np.int64); u,first,inv = np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
    F = [tuple(inv[list(f)]) for f in F]; e = np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))])
    n,l = connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(u),)*2),directed=False); W=V[first]; out=[]
    g={}
    for f in F: g.setdefault(l[f[0]],[]).append(f)
    for fs in g.values():
        ids=np.unique(np.concatenate([np.array(f) for f in fs])); m={a:i for i,a in enumerate(ids)}
        out.append((W[ids],[tuple(m[a] for a in f) for f in fs]))
    return sorted(out,key=lambda t:-len(t[1]))
def select(VF, fn):
    """keep the faces whose centroid satisfies fn(xyz)->bool"""
    V,F=VF; F=[f for f in F if fn(V[list(f)].mean(0))]; ids=np.unique(np.concatenate([np.array(f) for f in F])); m={a:i for i,a in enumerate(ids)}
    return V[ids],[tuple(m[a] for a in f) for f in F]
def join(*VFs):
    Vs,Fs,n=[],[],0
    for V,F in VFs: Vs.append(V); Fs+=[tuple(a+n for a in f) for f in F]; n+=len(V)
    return np.vstack(Vs),Fs
def mirror_vf(VF): V,F=VF; return V*[-1,1,1],[f[::-1] for f in F]
def boundary_loops(V,F,tol=.05):
    """ordered open-edge loops as point arrays (vertices welded first)"""
    k=np.round(V/tol).astype(np.int64); u,first,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); W=V[first]
    E={}
    for f in F:
        f=[inv[a] for a in f]
        for a,b in zip(f,f[1:]+f[:1]): 
            if a!=b: E[(a,b)]=E.get((a,b),0)+1
    nx={}
    for (a,b) in E:
        if (b,a) not in E: nx.setdefault(a,[]).append(b)
    L=[]
    while nx:
        s=next(iter(nx)); l=[s]; c=s
        while c in nx:
            n=nx[c].pop(); 
            if not nx[c]: del nx[c]
            if n==s: break
            l.append(n); c=n
        L.append(W[l])
    return sorted(L,key=lambda p:-len(p))

# ---------- CAD helpers ----------
def mirror(p, name=None):
    """mirrored Part across x = 0"""
    import build123d as b
    sh=B(p.shape)
    return Part(name or p.name.replace('_left','_right'), sh.mirror(b.Plane.YZ), p.mat, None if p.src is None else mirror_vf(p.src), p.note, p.reconstructed, p.sheet)
def smooth_resample(P, n, s=0., closed=False):
    """fit a cubic spline through points P (rms slack s mm) and return n even points: removes game-mesh facets from a guide curve"""
    from scipy.interpolate import splprep, splev
    P=np.asarray(P,float)
    if closed: P=np.vstack([P,P[:1]])
    tck,_=splprep(P.T,s=len(P)*s*s,per=closed,k=min(3,len(P)-1)); t=np.linspace(0,1,2000); Q=np.array(splev(t,tck)).T
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; return np.array(splev(np.interp(np.linspace(0,d[-1],n,endpoint=not closed),d,t),tck)).T
def B(shape):
    """as a build123d Shape"""
    import build123d as b
    return shape if hasattr(shape,'wrapped') else b.Shape.cast(shape)
def tess(shape, tol=.08, ang=.12):
    """welded (V, T) with outward winding. tol is ABSOLUTE mm: build123d's own tessellate() passes a part-size-relative
    tolerance, which left a 1.4 m curved edge as two flat triangles, 9 mm off."""
    from nanocct.BRepMesh import BRepMesh_IncrementalMesh; from nanocct.BRepTools import BRepTools
    q=B(shape); (getattr(BRepTools,'Clean_s',None) or BRepTools.Clean)(q.wrapped); BRepMesh_IncrementalMesh(q.wrapped,tol,False,ang,True)
    v,t=q.tessellate(tol,ang); V=np.array([[p.X,p.Y,p.Z] for p in v]); T=np.array(t)
    k=np.round(V/1e-3).astype(np.int64); u,fi,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); T=inv.ravel()[T]
    return V[fi],T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
def own(s):
    """deep copy with its own geometry: two bodies that share one TShape (a moved copy) come out of the STEP writer with the same name"""
    from nanocct.BRepBuilderAPI import BRepBuilderAPI_Copy; import build123d as b
    return b.Shape.cast(BRepBuilderAPI_Copy(s.wrapped,True,False).Shape())
def write_step(parts, path):
    """named, coloured STEP; one product per part"""
    import build123d as b, copy
    ch=[]
    for p in parts:
        s=own(B(p.shape)); s.label=p.name; s.color=b.Color(*MATS[p.mat][0]); ch.append(s)
    c=b.Compound(children=ch) if len(ch)>1 else ch[0]
    if len(ch)>1: c.label=os.path.basename(path)[:-5]
    assert b.export_step(c,path)
def read_step(path):
    import build123d as b
    return b.import_step(path)
def panels():
    """{panel: (V,T)} experiment 06 outer panels (or PANEL_DIR's), tessellated from the NURBS STEP; cached"""
    import glob,hashlib
    fs=sorted(glob.glob(f'{PANEL_DIR}/*/*_NURBS_surface.step')); key=hashlib.md5(PANEL_DIR.encode()).hexdigest()[:6]; c=f'{CACHE}/panels_{key}_v2.pkl'
    if not os.path.exists(c):
        pickle.dump({os.path.basename(f).replace('miura_p400_','').replace('_NURBS_surface.step',''):tess(read_step(f),.3,.2) for f in fs},open(c,'wb'))
    return pickle.load(open(c,'rb'))

# ---------- checks ----------
def sample(V,T,n,seed=0):
    r=np.random.default_rng(seed); a=V[T]; w=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1); i=r.choice(len(T),n,p=w/w.sum()); u=r.random((n,2)); f=u.sum(1)>1; u[f]=1-u[f]
    return a[i,0]+u[:,:1]*(a[i,1]-a[i,0])+u[:,1:]*(a[i,2]-a[i,0])
def dist(P,V,T):
    """exact distance of points to a triangle mesh"""
    import bpy; from mathutils.bvhtree import BVHTree; b=BVHTree.FromPolygons([tuple(v) for v in V],[tuple(int(a) for a in t) for t in T]); return np.array([b.find_nearest(tuple(p))[3] for p in P])
def stat(d): return [round(float(x),2) for x in (np.percentile(d,50),np.percentile(d,99),d.max())]
def bop_faults(shape):
    """number of self-interference faults OpenCASCADE's argument analyser reports (0 = clean)"""
    from nanocct.BOPAlgo import BOPAlgo_ArgumentAnalyzer
    a=BOPAlgo_ArgumentAnalyzer(); a.SetShape1(B(shape).wrapped); a.SetRunParallel(True)
    a.SetArgumentTypeMode(True); a.SetSelfInterMode(True); a.SetSmallEdgeMode(True)
    a.Perform(); return sum(1 for _ in a.GetCheckResult()) if a.HasFaulty() else 0
def check(p, sh=None, n=3000, bop=True):
    q=B(sh if sh is not None else p.shape); r={'part':p.name,'valid':bool(q.is_valid),'solids':len(q.solids()),'faces':len(q.faces()),'cm3':round(q.volume/1000,3)}
    if bop: r['bop_faults']=bop_faults(q)
    V,T=tess(q); e=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1); u,c=np.unique(e,axis=0,return_counts=True); r['open_edges']=int((c==1).sum())
    if p.src is not None:
        sv,sf=p.src; st=tris(sf); r['cad_to_mesh_p50_p99_max']=stat(dist(sample(V,T,n),sv,st)); r['mesh_to_cad_p50_p99_max']=stat(dist(sample(sv,st,n),V,T))
    r['reconstructed']=p.reconstructed; r['note']=p.note; return r
def run_group(group, parts, bop=True):
    """write out/<group>.step, read it back part by part, check, save out/<group>.json and the tessellation the renders use"""
    import build123d as b
    os.makedirs(OUT,exist_ok=True); path=f'{OUT}/{group}.step'; write_step(parts,path); R=read_step(path); assert R is not None
    q=B(R); a=len(q.solids()); e=sum(len(B(p.shape).solids()) for p in parts); print(group,'solids written',e,'read back',a,'valid read-back',q.is_valid)
    # read back each part on its own so what is checked and rendered is what the STEP file holds
    res,tz=[],{}
    for p in parts:
        t=f'{CACHE}/_{group}_{p.name}.step'; write_step([p],t); s=read_step(t); os.remove(t); r=check(p,s,bop=bop); res.append(r); tz[p.name]=(*tess(s),p.mat)
        print({k:v for k,v in r.items() if k!='note'},flush=True)
    json.dump(res,open(f'{OUT}/{group}.json','w'),indent=1); pickle.dump(tz,open(f'{OUT}/{group}.tess.pkl','wb')); return res

# ---------- pictures ----------
def picture(out, cams, groups=(), source=None, show_panels=True, res=(1100,750), samples=12, zebra=False, hide=(), edges=False):
    """cams: {label: (direction from target to camera, target xyz, width mm)} -> img/<out>_<label>.png
    groups: CAD groups to show from their STEP read-back. source: list of source object names to show instead/as well (with source body paint).
    zebra: stripes on the CAD parts. edges: draw the tessellation wire."""
    import rnd, bpy
    rnd.reset(); rnd.setup(res=res,samples=samples,bg=(.62,.65,.7)); ms={k:rnd.mat(k,*v) for k,v in MATS.items()}; ms['body']=rnd.mat('body',(.55,.56,.6),.45)
    if zebra:
        z=bpy.data.materials.new('z'); z.use_nodes=True; nt=z.node_tree; nt.nodes.clear(); g=nt.nodes.new('ShaderNodeNewGeometry'); lw=nt.nodes.new('ShaderNodeVectorMath'); lw.operation='REFLECT'; tc=nt.nodes.new('ShaderNodeVectorMath'); tc.operation='SCALE'; tc.inputs['Scale'].default_value=-1
        sp=nt.nodes.new('ShaderNodeSeparateXYZ'); m=nt.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=45; si=nt.nodes.new('ShaderNodeMath'); si.operation='SINE'; gt=nt.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=0; em=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); L=nt.links.new
        L(g.outputs['Incoming'],tc.inputs[0]);L(tc.outputs[0],lw.inputs[0]);L(g.outputs['Normal'],lw.inputs[1]);L(lw.outputs[0],sp.inputs[0]);L(sp.outputs['Z'],m.inputs[0]);L(m.outputs[0],si.inputs[0]);L(si.outputs[0],gt.inputs[0]);L(gt.outputs[0],em.inputs['Color']);L(em.outputs[0],o.inputs[0])
    def put(n,V,T,m,ang=.5):
        o=rnd.add(n,V,T,m,True); o.data.set_sharp_from_angle(angle=ang); return o
    if show_panels and not source:
        for k,(V,T) in panels().items():
            if k not in hide: put(k,V,T,ms['body'])
    for g in groups:
        for k,(V,T,m) in pickle.load(open(f'{OUT}/{g}.tess.pkl','rb')).items():
            if k in hide: continue
            o=put(k,V,T,z if zebra else ms[m])
            if edges: rnd.wire(o,.3)
    if source:
        for k in names():
            if 'carpaint' in k and k not in hide: put(k,*src(k),ms['body'],.35)
        for k in source: put(k+'_s',*src(k),rnd.mat(k,(.75,.5,.1),.4),.35)
    os.makedirs(f'{ROOT}/img',exist_ok=True)
    for l,(d,t,w) in cams.items(): rnd.shot(f'{ROOT}/img/{out}_{l}.png',d,t,w)
def compare(out, group, cams, source, **k):
    """source on the left, CAD (read back from STEP) on the right, one sheet per camera"""
    from PIL import Image
    picture(out+'_src',cams,source=source,**k); picture(out+'_cad',cams,groups=[group] if isinstance(group,str) else group,**k)
    for l in cams:
        a,b_=[Image.open(f'{ROOT}/img/{out}_{x}_{l}.png').convert('RGB') for x in ('src','cad')]; W=Image.new('RGB',(a.width*2+8,a.height)); W.paste(a,(0,0)); W.paste(b_,(a.width+8,0)); W.save(f'{ROOT}/img/{out}_{l}.png')
        for x in ('src','cad'): os.remove(f'{ROOT}/img/{out}_{x}_{l}.png')
