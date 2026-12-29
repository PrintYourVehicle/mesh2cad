"""Interior toolkit (experiment 07): build quad cages, fit them, check them, look at them, export them. See GUIDE.md."""
import os,sys,json,subprocess,collections,numpy as np,trimesh,igl
from scipy.spatial import cKDTree
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
ROOT=os.path.dirname(HERE);SRC=f'{ROOT}/src'
def _cp(mesh,pts):
    d,i,c=igl.point_mesh_squared_distance(np.asarray(pts,float),np.asarray(mesh.vertices,float),np.asarray(mesh.faces,np.int64))[:3]
    return c,np.sqrt(np.maximum(d,0)),np.asarray(i).ravel().astype(int)
trimesh.proximity.closest_point=_cp            # libigl instead of rtree: ~100x faster, same answer
import cc,ccpoly,fit_subd_cage as FS,ras
unit=lambda v:np.asarray(v,float)/np.linalg.norm(v)

# ---------- source meshes ----------
def load(*names,pieces=None,box=None):
    """Source mesh(es) from src/ (already mm, experiment 06 scale). pieces=[i,...]: connected pieces, largest area first.
    box=((x0,y0,z0),(x1,y1,z1)): keep triangles whose centre is inside."""
    m=trimesh.util.concatenate([trimesh.load(f'{SRC}/{n}.obj',process=False,force='mesh') for n in names]);m.merge_vertices(digits_vertex=2,merge_tex=True,merge_norm=True)
    if pieces is not None:
        s=sorted(m.split(only_watertight=False),key=lambda q:-q.area);m=trimesh.util.concatenate([s[i] for i in pieces])
    if box is not None:
        c=m.triangles_center;m.update_faces(((c>=box[0])&(c<=box[1])).all(1));m.remove_unreferenced_vertices()
    return m
def describe(m):
    for i,q in enumerate(sorted(m.split(only_watertight=False),key=lambda q:-q.area)):print(i,'tris',len(q.faces),'area',round(q.area),'closed',q.is_watertight,q.bounds.round(1).tolist())
def loops(m):
    """Boundary loops of a mesh as closed polylines, longest first."""
    e,c=np.unique(m.edges_sorted,axis=0,return_counts=True);import networkx as nx;g=nx.Graph(e[c==1].tolist());out=[]
    for cc_ in nx.connected_components(g):
        s=g.subgraph(cc_)
        try:cyc=[a for a,b in nx.find_cycle(s)]
        except Exception:cyc=list(nx.dfs_preorder_nodes(s))
        out.append(m.vertices[cyc+[cyc[0]]])
    return sorted(out,key=lambda p:-np.linalg.norm(np.diff(p,axis=0),axis=1).sum())
def section(m,origin,normal):
    """Plane section as a list of polylines (3D)."""
    s=m.section(plane_origin=origin,plane_normal=normal);return [] if s is None else [np.asarray(p) for p in s.discrete]
def resample(P,n=None,at=None,closed=False):
    """Points along a polyline: n equal-arc points, or at=[fractions 0..1]."""
    P=np.asarray(P,float)
    if closed and np.linalg.norm(P[0]-P[-1])>1e-9:P=np.vstack([P,P[:1]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=(np.linspace(0,1,n+1)[:-1] if closed else np.linspace(0,1,n)) if at is None else np.asarray(at)
    return np.stack([np.interp(t*s[-1],s,P[:,k]) for k in range(P.shape[1])],1)
def fit_circle(P):
    """Best plane + circle of points: center, unit axis, radius, max radial error."""
    P=np.asarray(P,float);c=P.mean(0);U,S,Vt=np.linalg.svd(P-c);x=(P-c)@Vt[0];y=(P-c)@Vt[1]
    a=np.linalg.lstsq(np.c_[2*x,2*y,np.ones(len(x))],x*x+y*y,rcond=None)[0];R=np.sqrt(a[2]+a[0]**2+a[1]**2);r=np.hypot(x-a[0],y-a[1])
    return c+a[0]*Vt[0]+a[1]*Vt[1],Vt[2],R,abs(r-R).max()

# ---------- cage ----------
def circle_scale(n):return 6/(4+2*np.cos(2*np.pi/n))    # control radius / true radius for a creased or lofted ring of n points
class Cage:
    """Quad cage. Points are CONTROL points; edges in .cr are creased (sharpness 10 = sharp, 2/3 = semi-sharp)."""
    def __init__(s,name):s.name=name;s.P=[];s.F=[];s.cr={};s.tag={};s.co=set();s.pin={}
    def pts(s,X):
        a=len(s.P);X=np.asarray(X,float).reshape(-1,3);s.P+=X.tolist();return list(range(a,a+len(X)))
    def faces(s,ids,wrap_u=False,wrap_v=False,skip=(),flip=False):
        """Quads over an id grid [rows][cols]. skip: {(i,j)} cells left open."""
        I=np.asarray(ids);m,n=I.shape;out=[]
        for i in range(m if wrap_u else m-1):
            for j in range(n if wrap_v else n-1):
                if (i,j) in skip:continue
                q=[I[i,j],I[(i+1)%m,j],I[(i+1)%m,(j+1)%n],I[i,(j+1)%n]];q=[int(v) for v in(q[::-1] if flip else q)];out.append(len(s.F));s.F.append(q)
        return out
    def grid(s,X,**k):
        X=np.asarray(X,float);I=np.array(s.pts(X)).reshape(X.shape[:2]);s.faces(I,**k);return I
    def crease(s,ids,sharp=10,closed=False,tag=None):
        ids=[int(i) for i in ids]
        for a,b in zip(ids,ids[1:]+(ids[:1] if closed else [])):
            if a!=b:
                e=(min(a,b),max(a,b));s.cr[e]=sharp
                if tag:s.tag[e]=tag
    def corner(s,ids):s.co|={int(i) for i in np.atleast_1d(ids)}
    def cap(s,ring,dome=0.0,flip=False):
        """Close a ring of n=4k points with a k x k quad grid (its 4 poles lie inside, in the flat). dome: mm pushed out along the
        cap normal at the centre. Returns the (k+1)x(k+1) id grid. Crease the ring yourself."""
        r=[int(i) for i in ring];n=len(r);k=n//4;assert n%4==0 and k>=1;P=np.array(s.P)[r];c=P.mean(0)
        G=-np.ones((k+1,k+1),int)
        for t in range(k):G[0,t]=r[t];G[t,k]=r[k+t];G[k,k-t]=r[2*k+t];G[k-t,0]=r[3*k+t]
        A=np.array(s.P);nrm=unit(np.cross(P[k]-P[0],P[2*k]-P[0]))
        for i in range(1,k):
            for j in range(1,k):
                u,v=i/k,j/k;g=lambda a,b:A[G[a,b]]
                p=(1-u)*g(0,j)+u*g(k,j)+(1-v)*g(i,0)+v*g(i,k)-((1-u)*(1-v)*g(0,0)+(1-u)*v*g(0,k)+u*(1-v)*g(k,0)+u*v*g(k,k))
                G[i,j]=s.pts([p+nrm*dome*(1-max(abs(2*u-1),abs(2*v-1))**2)])[0]
        s.faces(G,flip=flip);return G
    def revolve(s,profile,origin,axis,n=16,sharp={},ref=(0,0,1),**k):
        """Surface of revolution. profile: [(radius, height along axis)...]; rows are rings of n points, radii are TRUE radii
        (control radius is corrected so circles are round). sharp: {row: sharpness} creases that ring. Returns ids [row][n]."""
        a=unit(axis);x=np.cross(ref,a);x=np.cross((1,0,0),a) if np.linalg.norm(x)<1e-3 else x;x=unit(x);y=np.cross(a,x);t=2*np.pi*np.arange(n)/n;f=circle_scale(n)
        X=[[np.asarray(origin)+a*h+f*r*(np.cos(q)*x+np.sin(q)*y) for q in t] for r,h in profile];I=s.grid(X,wrap_v=True,**k)
        for i,z in sharp.items():s.crease(I[i],z,closed=True)
        return I
    def tube(s,path,radius,n=8,closed=False,up=(0,0,1),section=None,twist=0):
        """Sweep a round (or custom: section=[(a,b)...] in side/up mm, control points) section along a path (control points)."""
        C=np.asarray(path,float);m=len(C);T=(np.roll(C,-1,0)-np.roll(C,1,0)) if closed else np.gradient(C,axis=0);R=np.broadcast_to(np.asarray(radius,float),(m,));f=circle_scale(n);t=2*np.pi*np.arange(n)/n+twist
        X=[]
        side=None
        for c,d,r in zip(C,T,R):
            d=unit(d);z=np.cross(up,d);z=(side if side is not None else np.cross((1,0,0),d)) if np.linalg.norm(z)<.05 else z;z=unit(z-d*(z@d));side=z;w=np.cross(d,z)
            X.append([c+f*r*(np.cos(q)*z+np.sin(q)*w) for q in t] if section is None else [c+a*z+b*w for a,b in section])
        return s.grid(X,wrap_u=closed,wrap_v=True)
    def add(s,o):
        """Merge another cage in (as a separate piece)."""
        k=len(s.P);s.P+=list(o.P);s.F+=[[v+k for v in q] for q in o.F];s.cr.update({(a+k,b+k):z for (a,b),z in o.cr.items()});s.tag.update({(a+k,b+k):z for (a,b),z in o.tag.items()});s.co|={v+k for v in o.co};s.pin.update({v+k:p for v,p in o.pin.items()});return s
    def weld(s,tol=.01):
        P=np.array(s.P);t=cKDTree(P);rep=np.arange(len(P))
        for a,b in sorted(t.query_pairs(tol)):
            rep[rep==rep[b]]=rep[a]
        used=sorted({int(rep[v]) for q in s.F for v in q});new={v:i for i,v in enumerate(used)};f=lambda v:new[int(rep[v])]
        s.P=P[used].tolist();s.F=[[f(v) for v in q] for q in s.F];s.F=[q for q in s.F if len(set(q))==4]
        g=lambda d:{tuple(sorted((f(a),f(b)))):z for (a,b),z in d.items() if rep[a] in new and rep[b] in new and f(a)!=f(b)}
        s.cr=g(s.cr);s.tag=g(s.tag);s.co={f(v) for v in s.co if rep[v] in new};s.pin={f(v):p for v,p in s.pin.items() if rep[v] in new};return s
    def mirror(s,x0=0.,tol=.01):
        """Mirror about x=x0 and weld the centre line (put centre points exactly on x0)."""
        o=Cage(s.name);o.P=[[2*x0-p[0],p[1],p[2]] for p in s.P];o.F=[q[::-1] for q in s.F];o.cr=dict(s.cr);o.tag=dict(s.tag);o.co=set(s.co);o.pin={v:[2*x0-p[0],p[1],p[2]] for v,p in s.pin.items()};s.add(o);return s.weld(tol)
    def orient(s,outward=None):
        """Make winding consistent per piece; then outward: 'out' (closed pieces: positive volume) or a function face_centre->direction."""
        e=collections.defaultdict(list)
        for i,q in enumerate(s.F):
            for a,b in zip(q,q[1:]+q[:1]):e[(min(a,b),max(a,b))].append((i,a<b))
        seen=[None]*len(s.F)
        adj=collections.defaultdict(list)
        for l in e.values():
            assert len(l)<=2,'non-manifold edge: 3+ faces share an edge'
            if len(l)==2:(i,a),(j,b)=l;adj[i].append((j,a==b));adj[j].append((i,a==b))
        for i0 in range(len(s.F)):
            if seen[i0] is not None:continue
            seen[i0]=False;st=[i0];comp=[i0]
            while st:
                i=st.pop()
                for j,fl in adj[i]:
                    if seen[j] is None:seen[j]=seen[i]^fl;st.append(j);comp.append(j)
                    elif seen[j]!=seen[i]^fl:raise ValueError('not orientable (a strip is twisted)')
            for i in comp:
                if seen[i]:s.F[i]=s.F[i][::-1]
            if outward is not None:
                P=np.array(s.P);tot=0
                for i in comp:
                    q=P[s.F[i]];n=np.cross(q[2]-q[0],q[3]-q[1])/2;tot+=(q.mean(0)@n) if outward=='out' else n@np.asarray(outward(q.mean(0)))
                if tot<0:
                    for i in comp:s.F[i]=s.F[i][::-1]
        return s
    def json(s):
        k=list(s.cr);pn=sorted(s.pin) ;co=sorted(s.co);P=np.asarray(s.P,float)
        d=dict(name=s.name,P=P.tolist(),F=[[int(v) for v in q] for q in s.F],crease=[list(e) for e in k],crease_s=[float(s.cr[e]) for e in k],crease_tag=[s.tag.get(e,'') for e in k],corners=co)
        d['pins']=pn if pn else co;d['pin_xyz']=[list(map(float,s.pin[v])) for v in pn] if pn else P[co].tolist();return d
    @staticmethod
    def of(d):
        s=Cage(d.get('name','cage'));s.P=[list(p) for p in d['P']];s.F=[list(q) for q in d['F']];s.cr={tuple(sorted(e)):z for e,z in zip(d['crease'],d['crease_s'])};s.tag={tuple(sorted(e)):t for e,t in zip(d['crease'],d.get('crease_tag',[])) if t};s.co=set(d['corners']);return s

# ---------- surface ----------
_LC={}
def limit(c,level=4):
    """Limit surface of a cage: X points, Tri triangles, Tm (matrix cage->X), creases, face_of_quad. c: Cage or its json dict."""
    d=c.json() if isinstance(c,Cage) else c
    k=hash((len(d['P']),level,json.dumps([d['F'],d['crease'],d['crease_s'],d['corners']])))
    if k not in _LC:
        if len(_LC)>6:_LC.pop(next(iter(_LC)))
        _LC[k]=FS.limit_operator(len(d['P']),d['F'],d['crease'],d['corners'],level,FS._cs(d))
    T,Q,C,root=_LC[k];X=T@np.array(d['P'],float)
    return X,np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]),T,C,Q,root
def fit(c,target,lines=None,mirror=False,iters=10,hold=3.0,fair=.02,level=3,line_w=1.5,verbose=False):
    """Fit control points to a target mesh with the experiment 05/06 fitter. lines={tag:[polylines]} for tagged creases.
    mirror=True: cage is symmetric about x=0. Prints deviation. Returns a new Cage."""
    d=c.json();o,X,Tri,st=FS.fit(d,target,lines,0. if mirror else None,iters,level,fair,line_w,verbose,hold);print(c.name,'fit',json.dumps({k:{a:round(b,3) for a,b in v.items()} for k,v in st.items()}));r=Cage.of(o);r.pin=c.pin;return r
def interpolate(c,fixed=()):
    """Move control points so the LIMIT surface passes through the current point positions (use for grids sampled ON the part)."""
    d=c.json();X=np.array(d['P'],float);T=FS.limit_operator(len(X),d['F'],d['crease'],d['corners'],2,FS._cs(d))[0][:len(X)]
    s=Cage.of(d);s.P=spsolve(T.tocsc(),X).tolist();s.pin=c.pin;return s
def deviation(c,target,n=20000):
    X,Tri,*_=limit(c);S=trimesh.Trimesh(X,Tri,process=False);r={}
    for k,(A,B) in dict(surface_to_mesh=(S,target),mesh_to_surface=(target,S)).items():
        p,_=trimesh.sample.sample_surface(A,n,seed=1);q=_cp(B,p)[1];w=p[q.argmax()];r[k]=dict(zip(('p50','p95','p99','max'),np.percentile(q,[50,95,99,100]).round(2).tolist()));r[k]['worst_at']=w.round(0).tolist()
    return r
def selfx(X,Tri):
    """Self-intersecting triangle pairs (no shared corner)."""
    import bpy;from mathutils.bvhtree import BVHTree
    t=BVHTree.FromPolygons(X.tolist(),Tri.tolist());P=[(a,b) for a,b in t.overlap(t) if a<b and not set(Tri[a])&set(Tri[b])];return len(P),([] if not P else X[Tri[[a for a,b in P]]].mean((0,1)).round(0).tolist())
def quality(c):
    P=np.array(c.P);E=collections.Counter(tuple(sorted(e)) for q in c.F for e in zip(q,q[1:]+q[:1]));val=collections.Counter(v for e in E for v in e);b={v for e,n in E.items() if n==1 for v in e};pol=[v for v in val if v not in b and val[v]!=4];crv={v for e in c.cr for v in e};a=[]
    for q in c.F:
        Q=P[q];x=np.roll(Q,1,0)-Q;y=np.roll(Q,-1,0)-Q;a.append(np.degrees(np.arccos(np.clip((x*y).sum(1)/(np.linalg.norm(x,axis=1)*np.linalg.norm(y,axis=1)+1e-12),-1,1))).min())
    return dict(points=len(P),quads=len(c.F),creases=len(c.cr),poles=len(pol),poles_on_creases=len(set(pol)&crv),open_edges=sum(n==1 for n in E.values()),nonmanifold=sum(n>2 for n in E.values()),min_corner_deg=round(min(a),1))
def cage_lines(c,level=4):
    """Cage edges and creases drawn on the limit surface."""
    d=c.json() if isinstance(c,Cage) else c;X,Tri,T,C,Q,root=limit(d,level);nb=collections.defaultdict(set);cn={}
    for q,r in zip(Q,root):
        for a,b in zip(q,np.roll(q,-1)):cn.setdefault((min(a,b),max(a,b)),[]).append(r)
    fe=collections.defaultdict(list)
    for i,q in enumerate(d['F']):
        for a,b in zip(q,q[1:]+q[:1]):fe[(min(a,b),max(a,b))].append(i)
    semi={tuple(sorted(fe[tuple(sorted(e))])) for e,z in zip(d['crease'],d['crease_s']) if z<10}
    L=[(X[[a,b]],(.95,.5,.05) if len(r)==2 and tuple(sorted(r)) in semi else (.1,.35,.85),1.5 if len(r)==2 and tuple(sorted(r)) in semi else 1) for (a,b),r in cn.items() if len(r)==1 or r[0]!=r[1]];return X,Tri,L+[(X[list(e)],(.9,.05,.5),2) for e in C]
VIEWS=dict(front34=(-.7,-.9,.6),rear34=(.7,.9,.6),driver=(-.3,1,.45),front=(0,-1,.02),rear=(0,1,.02),top=(0,0,1),bottom=(0,0,-1),left=(1,0,0),right=(-1,0,0))
def sheet(cages,target,out,views=('front34','rear34','top'),size=(640,500),crop=None,color=(.72,.72,.75)):
    """Picture: row 1 the game mesh, row 2 our surface, row 3 with cage (blue) and creases (pink), row 4 zebra. cages: one or a list.
    views: names from VIEWS or direction vectors TO the camera. crop=(centre xyz, width mm) for a close-up."""
    cages=cages if isinstance(cages,(list,tuple)) else [cages];S=[cage_lines(c) for c in cages];M=[(X,T,color) for X,T,_ in S];L=[l for _,_,q in S for l in q];tg=[(target.vertices,target.faces,(.82,.66,.45))] if target is not None else [];rows=[]
    A=np.vstack([m[0] for m in M]);ctr=(A.min(0)+A.max(0))/2
    for mode in((['src'] if tg else [])+['shade','cage','zebra']):
        r=[]
        for v in views:
            d=VIEWS[v] if isinstance(v,str) else v;cr=crop or (ctr,np.linalg.norm(np.ptp(A,0))*1.02)
            r.append(ras.render(tg if mode=='src' else M,d,size,crop=cr,mode='zebra' if mode=='zebra' else 'shade',lines=L if mode=='cage' else (),two_sided_tint=True))
        rows.append(r)
    im=ras.tile(rows,((['game mesh'] if tg else [])+['ours (blue tint = back of the sheet)','cage blue, creases pink, semi-sharp orange','zebra']));im.save(out);return im
def section_png(c,target,planes,out):
    """planes: [(origin, normal)]: game mesh grey, ours blue."""
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    X,Tri,*_=limit(c);S=trimesh.Trimesh(X,Tri,process=False);f,ax=plt.subplots(1,len(planes),figsize=(6*len(planes),5),squeeze=False)
    for a,(o,n) in zip(ax[0],planes):
        n=unit(n);u=unit(np.cross((0,0,1),n)) if abs(n[2])<.9 else np.array([1.,0,0]);w=np.cross(n,u)
        for m,col,lw in((target,'0.6',4),(S,'C0',1.2)):
            for p in section(m,o,n):a.plot(p@u,p@w,color=col,lw=lw)
        a.set_aspect('equal');a.set_title(f'{np.round(o)} n{np.round(n,2)}',fontsize=8)
    f.tight_layout();f.savefig(out,dpi=80);plt.close(f)
def thicken(c,t=3.0):
    """Open cage -> closed cage t mm thick, wall added on the BACK of the faces (against the normals); rims are sharp.
    Exact at the cage points: solves for the inner cage whose limit points sit t behind the outer skin (mitred at creases)."""
    d=c.json();n=len(d['P']);X,Tri,T,C,Q,root=limit(d,3);Xt=X[Tri];fn=np.cross(Xt[:,1]-Xt[:,0],Xt[:,2]-Xt[:,0]);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-30
    inc=[[] for _ in range(n)]
    for f,tr in enumerate(Tri):
        for v in tr:
            if v<n:inc[v].append(fn[f])
    off=np.zeros((n,3))
    for v in range(n):
        N=np.array(inc[v]);x=np.linalg.lstsq(np.vstack([N,1e-3*np.eye(3)]),np.r_[-t*np.ones(len(N)),0,0,0],rcond=None)[0];l=np.linalg.norm(x);off[v]=x*min(1,2.2*t/l)
    L=T[:n];Pi=spsolve(L.tocsc(),X[:n]+off);s=Cage.of(d);s.name=c.name+f' {t:g} mm solid';o=Cage('i');o.P=Pi.tolist();o.F=[q[::-1] for q in d['F']];o.cr=dict(s.cr);o.co=set(s.co);s.add(o)
    E=collections.Counter(tuple(sorted(e)) for q in d['F'] for e in zip(q,q[1:]+q[:1]))
    for q in d['F']:
        for a,b in zip(q,q[1:]+q[:1]):
            if E[(min(a,b),max(a,b))]==1:s.F.append([b,a,a+n,b+n]);s.crease([a,b]);s.crease([a+n,b+n])
    # rim: a sharp upright edge at outline corners and wherever a crease runs out to the rim (else the 3 mm strip overshoots at the kink)
    bv={v for e,k in E.items() if k==1 for v in e};run={v for e in c.cr if E[e]==2 for v in e}&bv
    for v in (set(c.co)&bv)|run:s.crease([v,v+n])
    return s
def save(c,group,mirror_copy=False,target=None,solid=None,views=('front34','rear34','top'),notes='',material='plastic'):
    """Write a finished part to parts/<group>/<part>/: cage json, limit npz, NURBS STEP, Blender/SolidCraft .blend, qa.json, sheet.png.
    material: leather|leather2|carpet|fabric|chrome|metal|plastic|wood|rubber|dial|needle|belt|mirror (display colour only).
    Closed cages become STEP solids. solid=3.0: open sheets also get a <t> mm closed cage + STEP solid. mirror_copy: also the -x twin."""
    import re
    todo=[(c,target)]
    if mirror_copy:
        o=Cage(re.sub(r'\bleft\b','right',c.name));assert o.name!=c.name,"a mirrored part needs 'left' in its name";o.P=[[-p[0],p[1],p[2]] for p in c.P];o.F=[q[::-1] for q in c.F];o.cr=dict(c.cr);o.co=set(c.co);tm=None
        if target is not None:tm=target.copy();tm.vertices[:,0]*=-1;tm.faces=tm.faces[:,::-1]
        todo.append((o,tm))
    env=dict(os.environ,OMP_NUM_THREADS='1');run=lambda *a:subprocess.run([sys.executable,*a],capture_output=True,text=True,env=env)
    for c,tg in todo:
        k=re.sub(r'[^a-z0-9]+','_',c.name.lower()).strip('_');D=f'{ROOT}/parts/{group}/{k}';os.makedirs(D,exist_ok=True);qa=dict(name=c.name,group=group,material=material,notes=notes,**quality(c));assert qa['nonmanifold']==0
        def out(c,stem):
            r={};json.dump(c.json(),open(f'{D}/{stem}.json','w'));X,Tri,*_=limit(c,4);r['self_intersections']=selfx(X,Tri);closed=quality(c)['open_edges']==0
            if closed:r['volume_cm3']=round(trimesh.Trimesh(X,Tri,process=False).volume/1e3,2)
            p=run(f'{HERE}/cage_to_step.py',f'{D}/{stem}.json',f'{D}/{stem}.step');r['step']=(json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode==0 else p.stderr[-600:])
            p=run(f'{HERE}/cage_to_blend.py',f'{D}/{stem}.json',f'{D}/{stem}.blend');b=subprocess.run([os.path.expanduser('~/blendcheck/target/release/blendcheck'),f'{D}/{stem}.blend'],capture_output=True,text=True);r['solidcraft_reader']=([l for l in(b.stdout+b.stderr).splitlines() if 'FORM' in l] or [(p.stderr+b.stdout+b.stderr)[-400:]])[0][:200]
            return r
        qa['surface']=out(c,k)
        if tg is not None:qa['deviation_mm']=deviation(c,tg);tg.export(f'{D}/target.obj',include_normals=False)
        if solid:qa[f'solid_{solid:g}mm']=out(thicken(c,solid),f'{k}_{solid:g}mm_solid')
        json.dump(qa,open(f'{D}/qa.json','w'),indent=1);sheet(c,tg,f'{D}/sheet.png',views)
        f=lambda r:f"selfx {r['self_intersections'][0]} step {r['step'] if isinstance(r['step'],str) else {a:r['step'][a] for a in('faces','solids','valid','free_edges','max_error')}} reader {'ok' if 'FORM' in r['solidcraft_reader'] else r['solidcraft_reader']}"
        print(f"[{group}/{k}] quads {qa['quads']} poles {qa['poles']} (on creases {qa['poles_on_creases']}) open {qa['open_edges']} | {f(qa['surface'])}"+(f" | SOLID {f(qa[f'solid_{solid:g}mm'])}" if solid else '')+(f" | dev {qa['deviation_mm']}" if tg is not None else ''),flush=True)
