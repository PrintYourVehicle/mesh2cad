"""Cut every part into pieces that fit a 200 x 200 mm bed (and 200 mm height), add 1.75 mm filament pin holes across the seams,
engrave the piece number on the hidden side, lay each piece on its best flat side, and check every piece again from the saved file.
args: part names (or nothing = all)."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from clash import *
import shapely,csv
from shapely.geometry import Polygon,MultiPolygon,Point
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from scipy.spatial import cKDTree
LIM=196.;Z=OUT+'/print';SHORT={}
def tm(m):
    q=m.to_mesh();return trimesh.Trimesh(np.asarray(q.vert_properties,float)[:,:3],np.asarray(q.tri_verts),process=False)
def cells(P,n,off):
    b=np.array(P.bounding_box());lo,hi=b[:3],b[3:];cuts=[]
    for k in range(3):
        L=hi[k]-lo[k]
        if L<=LIM:cuts.append([]);continue
        p=L/n[k];c=lo[k]+p*np.arange(1,n[k])+off[k]*(LIM-p)*.5;cuts.append([v for v in c])
    return cuts
def chop(P,cuts):
    ps=[P]
    for k in range(3):
        for c in cuts[k]:
            o=[]
            nrm=[0,0,0];nrm[k]=1
            for q in ps:
                b=q.bounding_box()
                if b[k]>=c-1e-6 or b[k+3]<=c+1e-6:o.append(q);continue
                o+=[r for r in q.split_by_plane(nrm,c) if not r.is_empty()]
            ps=o
    out=[]
    for q in ps:out+=[c for c in q.decompose() if c.volume()>1.]
    return out
def face(q,k,c,side):
    """cross-section of piece q just on its own side of the plane"""
    e=.02*side;R=[[0,1,0],[0,0,1],[1,0,0]] if k==0 else [[0,0,1],[1,0,0],[0,1,0]] if k==1 else [[1,0,0],[0,1,0],[0,0,1]]
    m=np.zeros((3,4));m[:,:3]=R;s=q.transform(m.tolist()).slice(c+e);g=None
    for p in s.to_polygons():
        if len(p)<3:continue
        a=Polygon(p).buffer(0);g=a if g is None else g.symmetric_difference(a)
    return g if g is not None else Polygon()
def adj(ps,cuts):
    """pairs that share a cut face: (i,j,axis,plane,shared polygon)"""
    B=np.array([p.bounding_box() for p in ps]);out=[]
    for k in range(3):
        for c in cuts[k]:
            L=[i for i in range(len(ps)) if abs(B[i][k+3]-c)<.01];H=[i for i in range(len(ps)) if abs(B[i][k]-c)<.01]
            FL={i:face(ps[i],k,c,-1) for i in L};FH={i:face(ps[i],k,c,1) for i in H}
            for i in L:
                for j in H:
                    g=FL[i].intersection(FH[j])
                    if g.area>4:out.append((i,j,k,c,g))
    return out
def merge(ps,A,small):
    own=list(range(len(ps)));B={i:np.array(p.bounding_box()) for i,p in enumerate(ps)};V={i:p.volume() for i,p in enumerate(ps)};N={}
    for i,j,k,c,g in A:N.setdefault(i,{});N.setdefault(j,{});N[i][j]=N[i].get(j,0)+g.area;N[j][i]=N[j].get(i,0)+g.area
    live=set(B);done=set()
    while 1:
        cand=[i for i in live if V[i]<small and i not in done]
        if not cand:break
        i=min(cand,key=lambda q:V[q]);best=None
        for j,a in N.get(i,{}).items():
            b=np.r_[np.minimum(B[i][:3],B[j][:3]),np.maximum(B[i][3:],B[j][3:])]
            if (b[3:]-b[:3]).max()<=LIM and (best is None or a>best[0]):best=(a,j,b)
        if best is None:done.add(i);continue
        _,j,b=best;B[j]=b;V[j]+=V[i];live.discard(i);done.discard(j)
        for t,a in N.pop(i).items():
            N[t].pop(i,None)
            if t!=j:N[j][t]=N[j].get(t,0)+a;N[t][j]=N[t].get(j,0)+a
        own=[j if o==i else o for o in own]
    return own,V
def uv(k,p,c):return {0:(c,p[0],p[1]),1:(p[1],c,p[0]),2:(p[0],p[1],c)}[k]
def pins(P,A,own,R,gap,dep):
    """filament (or rod) pin holes: R radius, dep depth each way"""
    out=[];ax=np.eye(3)
    G={}
    for i,j,k,c,g in A:
        if own[i]!=own[j]:G.setdefault((min(own[i],own[j]),max(own[i],own[j]),k,c),[]).append(g)
    for (i,j,k,c),gs in G.items():
        g=unary_union(gs).buffer(-(R+.8));got=[]
        if g.is_empty:continue
        cand=[]
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.is_empty:continue
            x0,y0,x1,y1=q.bounds;L=q.exterior;n=max(1,int(L.length/6));cand+=[L.interpolate(t/n,normalized=True).coords[0] for t in range(n)];cand.append(q.representative_point().coords[0])
        cand=np.array(cand);cc=cand.mean(0);todo=list(np.argsort(-np.linalg.norm(cand-cc,axis=1)))
        for t,gp in [(t,gap) for t in todo]+[(t,gap/2.5) for t in todo]:
            p=cand[t]
            if gp<gap and len(got)>=2:break
            if any(np.hypot(*(p-q))<gp for q in got):continue
            o=np.array(uv(k,p,c),float)
            r=M.Manifold.cylinder(2*dep+2,R+.55,R+.55,12,True);T=np.zeros((3,4));T[:,:3]=np.array([[0,0,1],[0,1,0],[-1,0,0]]) if k==0 else np.array([[1,0,0],[0,0,1],[0,-1,0]]) if k==1 else np.eye(3);T[:,3]=o
            w=r.transform(T.tolist());v=w.volume()
            if (w-P).volume()>.004*v:continue
            got.append(p);out.append(M.Manifold.cylinder(2*dep,R,R,20,True).transform(T.tolist()))
    return out
def text(t,h=8.):
    tp=TextPath((0,0),t,size=h,prop=dict(family='DejaVu Sans',weight='bold'));g=None
    for p in tp.to_polygons():
        if len(p)>3:a=Polygon(p).buffer(0);g=a if g is None else g.symmetric_difference(a)
    x0,y0,x1,y1=g.bounds;g=shapely.affinity.translate(g,-(x0+x1)/2,-(y0+y1)/2);cs=[]
    for q in [shapely.geometry.polygon.orient(z_) for z_ in (g.geoms if hasattr(g,'geoms') else [g])]:cs.append(np.array(q.exterior.coords)[:-1]);cs+=[np.array(i.coords)[:-1] for i in q.interiors]
    return M.Manifold.extrude(M.CrossSection([c.tolist() for c in cs]),3.),x1-x0,y1-y0
import shapely.affinity
def label(q,t,hide,rng):
    """engrave 0.6 mm deep on a flat enough hidden spot"""
    m=tm(q)
    for h in(9.,6.5,4.5):
        T,w,hh=text(t,h);r=np.hypot(w,hh)/2+1.2;pts,fi=trimesh.sample.sample_surface(m,900,seed=1);n=m.face_normals[fi];sc=(n*(hide-pts)).sum(1)/np.linalg.norm(hide-pts,axis=1);tr=cKDTree(pts);dense,df=trimesh.sample.sample_surface(m,9000,seed=2);dt=cKDTree(dense);dn=m.face_normals[df]
        for i in np.argsort(-sc)[:260]:
            k=dt.query_ball_point(pts[i],r)
            k=[a for a in k if dn[a]@n[i]>.6]
            if len(k)<6:continue
            d=(dense[k]-pts[i])@n[i]
            if np.abs(d).max()>.45:continue
            z=n[i];x=np.cross([0,0,1.],z);x=x/np.linalg.norm(x) if np.linalg.norm(x)>.05 else np.array([1.,0,0]);y=np.cross(z,x);u=(dense[k]-pts[i])@np.c_[x,y]
            box=max(4.,r*.9);cover=len({(int((a+r)//(r/2)),int((b+r)//(r/2))) for a,b in u})
            if cover<10:continue
            F=np.c_[x,y,z,pts[i]-z*.6];res=q-T.transform(F.tolist())
            if len(res.decompose())==1 and (tm(q).volume-tm(res).volume)>2:return res,True
    return q,False
RO=[np.eye(3),np.diag([1,-1,-1]),np.array([[1,0,0],[0,0,-1],[0,1,0]]),np.array([[1,0,0],[0,0,1],[0,-1,0]]),np.array([[0,0,1],[0,1,0],[-1,0,0]]),np.array([[0,0,-1],[0,1,0],[1,0,0]])]
def lay(m):
    """choose the side to print on: least unsupported area, then a big foot. Also tries the flattest free directions."""
    n,a=m.face_normals,m.area_faces;best=None;Rs=list(RO);t=np.linalg.eigh(np.cov(m.vertices.T))[1][:,::-1].T
    if np.linalg.det(t)<0:t[2]*=-1
    Rs+=[t,np.diag([1,-1,-1])@t]
    for R in Rs:
        v=m.vertices@R.T;e=np.ptp(v,axis=0)
        if e.max()>LIM+3.5:continue
        nz=n@R[2];zc=v[m.faces][:,:,2].max(1)-v[:,2].min();foot=a[(nz<-.98)&(zc<.3)].sum();over=a[(nz<-.72)&(zc>=.3)].sum();s=over+.10*e[2]*20-min(foot,1500)*1.5+(4000 if foot<40 else 0)
        if best is None or s<best[0]:best=(s,R,foot,over)
    if best is None:return np.eye(3),0,0
    return best[1:]
def do(name,folder,code,hidept=None,log=print):
    f=f'{W}/parts/{name}.stl';J=json.load(open(f[:-4]+'.json'));m=trimesh.load(f);m.merge_vertices(digits_vertex=5);q=[man(c) for c in m.split(only_watertight=False)];P=M.Manifold.batch_boolean(q,M.OpType.Add) if len(q)>1 else q[0]
    P=P.as_original().simplify(.01) if hasattr(P,'simplify') else P
    b=np.array(P.bounding_box());L=b[3:]-b[:3];n0=[int(np.ceil(x/LIM)) for x in L];thick=2*P.volume()/P.surface_area();best=None;opts=[]
    big_=max(n0)>=3
    for dn in ([(0,0,0),(1,0,0),(0,1,0),(0,0,1)] if big_ else [(0,0,0)]):
        for off in ([(0,0,0),(0,.8,0),(0,-.8,0),(0,0,.8),(0,0,-.8)] if big_ else [(0,0,0)]):
            n=[x+d if x>1 else x for x,d in zip(n0,dn)];cuts=cells(P,n,off);ps=chop(P,cuts);A=adj(ps,cuts);own,V=merge(ps,A,60e3 if P.volume()>5e5 else 12e3);k=len(set(own));sm=sum(sum(ps[i].volume() for i in range(len(ps)) if own[i]==o)<3e3 for o in set(own));sc=k+sm*1.5
            if best is None or sc<best[0]:best=(sc,cuts,ps,A,own)
    _,cuts,ps,A,own=best;holes=[]
    if len(set(own))>1:
        R,dep,gap=(1.0,8,42) if thick<8 else (2.1,12,30)
        holes=pins(P,A,own,R,gap,dep)
        if not holes and R>1:holes=pins(P,A,own,1.0,8,20)
        if not holes:holes=pins(P,A,own,1.0,5,10)
    H=M.Manifold.batch_boolean(holes,M.OpType.Add) if holes else None;hide=np.array(hidept if hidept is not None else [0,80,560.]);rows=[];rng=np.random.default_rng(0)
    gr=sorted(set(own),key=lambda o:tuple(np.round(np.array(ps[o].bounding_box())[[2,1,0]]/120)));os.makedirs(f'{Z}/{folder}',exist_ok=True)
    for i,o in enumerate(gr):
        k=[ps[a] for a in range(len(ps)) if own[a]==o]
        if len(k)>1:                       # glue the merged neighbours back together: take the original solid inside the union of their cells
            q=M.Manifold.batch_boolean(k,M.OpType.Add);q=max(q.decompose(),key=lambda c:c.volume()) if len(q.decompose())>1 and sum(c.volume()>5 for c in q.decompose())==1 else q
        else:q=k[0]
        if H is not None:q=q-H
        pid=f'{code}{i+1:02d}' if len(gr)>1 else code;q,lab=label(q,pid,hide,rng) if q.volume()>4e3 else (q,False);d=[c for c in q.decompose() if c.volume()>3]
        for s_,q in enumerate(d):
            p2=pid+('abcdefgh'[s_] if len(d)>1 else '');t=tm(q);RR,foot,over=lay(t);v=t.vertices@RR.T;lo,hi=v.min(0),v.max(0);sh=-np.r_[(lo[:2]+hi[:2])/2,lo[2]];t.vertices=v+sh;fn=f'{Z}/{folder}/{p2}.stl';t.export(fn);T=np.eye(4);T[:3,:3]=RR;T[:3,3]=sh
            rows.append(dict(id=p2,part=name,file=f'{folder}/{p2}.stl',x=round(hi[0]-lo[0],1),y=round(hi[1]-lo[1],1),z=round(hi[2]-lo[2],1),cm3=round(t.volume/1e3,1),supports_cm2=round(over/100,1),foot_cm2=round(foot/100,1),engraved=lab,material=J['mat'],T=T.tolist()))
    vol=sum(r['cm3'] for r in rows);json.dump(dict(rows=rows,pins=len(holes),cuts=[list(map(float,c)) for c in cuts]),open(f'{W}/slice/{name}.json','w'))
    log(f"{name:32s} {code:4s} pieces {len(rows):3d} pins {len(holes):3d} volume {vol:8.1f} of {P.volume()/1e3:8.1f} biggest {max(max(r['x'],r['y'],r['z']) for r in rows)} labelled {sum(r['engraved'] for r in rows)}",flush=True);return rows
if __name__=='__main__':
    os.makedirs(W+'/slice',exist_ok=True);t=time.time() if 'time' in globals() else 0
    for a in sys.argv[1:]:
        n,f,c=a.split(',');do(n,f,c)
