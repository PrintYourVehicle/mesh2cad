"""Small CAD helpers on top of build123d / OpenCASCADE."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
from build123d import *
import networkx as nx,functools
from shapely.geometry import Polygon as SP
@functools.lru_cache(None)
def skin(t):
    """closed solid of the body skin moved t mm inwards"""
    r=import_brep(f'{W}/outer.brep' if t==0 else f'{W}/inner{t:g}.brep');r=r if isinstance(r,Solid) else r.solids()[0]
    assert r.volume>1e8,(t,r.volume);return r
def layer(a,b):return skin(a)-skin(b)
def loop(name,lo,hi,tol=6,src='full'):
    """ordered open-edge loop of a mesh whose box matches lo..hi"""
    m=obj(name,src=src);u,c=np.unique(m.edges_sorted,axis=0,return_counts=True);g=nx.Graph();g.add_edges_from(u[c==1].tolist())
    for cc in nx.connected_components(g):
        v=m.vertices[list(cc)]
        if np.abs(v.min(0)-lo).max()<tol and np.abs(v.max(0)-hi).max()<tol:
            o=[a for a,_ in nx.find_cycle(g.subgraph(cc))];return m.vertices[o]
    raise KeyError(name)
def fair(p,n=48,sm=.4):
    """closed smooth curve through a rough polygon: periodic smoothing spline, n points, denser in the corners"""
    from scipy.interpolate import splprep,splev
    p=np.asarray(p);p=p[np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>.5]];q=np.vstack([p,p[:1]]) if np.linalg.norm(p[0]-p[-1])>.01 else p
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.linspace(0,s[-1],600);d=np.column_stack([np.interp(t,s,q[:,k]) for k in range(2)]);d[-1]=d[0]
    tck,_=splprep(d.T,s=600*sm**2,per=1);uu=np.linspace(0,1,2001);e=np.array(splev(uu,tck)).T;d1=np.gradient(e,axis=0);d2=np.gradient(d1,axis=0);k=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/np.linalg.norm(d1,axis=1)**3
    w=np.linalg.norm(d1,axis=1)*(1+np.minimum(k*60,3));w=np.convolve(np.r_[w[-60:],w,w[:60]],np.ones(61)/61,'same')[60:-60];cw=np.r_[0,np.cumsum((w[1:]+w[:-1])/2)];return e[np.searchsorted(cw,np.linspace(0,cw[-1],n,endpoint=False))]
def grow(p,d,n=None):
    g=SP(p).buffer(d,quad_segs=24);q=np.array(g.exterior.coords)[:-1];return fair(q,n or len(p),.15)
def prism(p2,pl,a,b):
    """extrude the closed smooth curve p2 (plane coordinates) from a to b along the plane normal"""
    e=Edge.make_spline([Vector(*map(float,x)) for x in p2],periodic=True);f=Face(Wire([e]));q=pl.offset(a).location*f;return extrude(q,amount=b-a,dir=pl.z_dir)
def poly(p2,pl,a,b):
    f=Face(Wire.make_polygon([Vector(*map(float,x)) for x in p2],close=True));return extrude(pl.offset(a).location*f,amount=b-a,dir=pl.z_dir)
def to2(p,pl):return np.array([[ (Vector(*map(float,x))-pl.origin).dot(pl.x_dir),(Vector(*map(float,x))-pl.origin).dot(pl.y_dir)] for x in p])
SIDE=Plane((0,0,0),x_dir=(0,1,0),z_dir=(1,0,0))       # plane coordinates (y,z), normal +x
REAR=Plane((0,0,0),x_dir=(-1,0,0),z_dir=(0,1,0))      # plane coordinates (-x,z), normal +y
TOP=Plane.XY
def box(x0,x1,y0,y1,z0,z1):return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)
def beltz(y):return 365+(y+635)/1330*47.
BELT=Plane((0,30,beltz(30)),x_dir=(1,0,0),z_dir=Vector(0,-47/1330.,1).normalized())
def tube(pts,r,ri=0,bend=None):
    """round tube through points; corners rounded with bend radius"""
    pts=[Vector(*map(float,p)) for p in pts]
    if len(pts)==2:w=Wire([Edge.make_line(*pts)])
    else:w=FilletPolyline(*pts,radius=bend or r*3)
    w=w if isinstance(w,Wire) else Wire(w.edges());st=w.edges()[0];pl=Plane(origin=w@0,z_dir=w%0)
    s=sweep(pl*Circle(r),path=w)
    if ri:s=s-sweep(pl*Circle(ri),path=w)
    return s
def cyl(a,b,r,ri=0):
    a,b=Vector(*map(float,a)),Vector(*map(float,b));pl=Plane(origin=a,z_dir=(b-a).normalized());c=Circle(r)
    if ri:c=c-Circle(ri)
    return extrude(pl*c,amount=(b-a).length)
def bodies(s):
    r=s.solids() if hasattr(s,'solids') else [s];return sorted(r,key=lambda q:-q.bounding_box().diagonal)
def big(s,frac=.02):
    """drop crumbs left by a boolean"""
    b=bodies(s);k=[q for q in b if q.bounding_box().diagonal>frac*b[0].bounding_box().diagonal*3];return k[0] if len(k)==1 else Compound(children=k)
def mesh(shape,tol=.05,ang=.12):
    """tessellation with ABSOLUTE chord error. build123d's export_stl is relative to the part and misses the curvature of big B-spline faces."""
    try:
        from nanocct.BRepTools import BRepTools;(BRepTools.Clean_s if hasattr(BRepTools,'Clean_s') else BRepTools.Clean)(shape.wrapped)
    except Exception:pass
    V=[];F=[];n=0
    for b in bodies(shape):
        v,f=b.tessellate(tol,ang);v=np.array([tuple(x) for x in v]);V.append(v);F.append(np.array(f)+n);n+=len(v)
    m=trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False);m.merge_vertices(digits_vertex=5);m.update_faces(m.nondegenerate_faces(height=1e-9));m.remove_unreferenced_vertices();return m
# ---------- part register ----------
import json,time
PARTS=W+'/parts'
def msave(shape):
    d=shape.bounding_box().diagonal;return mesh(shape,.02,.03) if d>330 else mesh(shape,.05,.12)
def save(name,shape,group,mat,how='print',note='',qty=1,buy='',mirror=None,tol=.05):
    """how: print | metal | buy | sheet | soft. One .brep, one .stl (0.15 mm chord) and one line of data per part."""
    os.makedirs(PARTS,exist_ok=True);b=bodies(shape);shape=b[0] if len(b)==1 else Compound(children=b)
    export_brep(shape,f'{PARTS}/{name}.brep');m=msave(shape);m.export(f'{PARTS}/{name}.stl');bb=m.bounds
    d=dict(name=name,group=group,mat=mat,how=how,note=note,qty=qty,buy=buy,bodies=len(b),valid=bool(shape.is_valid),watertight=all(bool(mesh(q,tol).is_watertight) for q in b) if len(b)>1 else bool(m.is_watertight),vol_cm3=round(float(m.volume)/1e3,2),bbox=np.round(bb,2).tolist())
    json.dump(d,open(f'{PARTS}/{name}.json','w'));print(f"{name:34s} {group:10s} bodies {len(b)} valid {d['valid']} tight {d['watertight']} {d['vol_cm3']:9.1f} cm3  size {np.round(bb[1]-bb[0],1)}",flush=True);return shape
def load(name):
    s=import_brep(f'{PARTS}/{name}.brep');return s
def rev(prof,o,d,ang=360):
    """turned part: prof = [(radius, distance along the axis), ...] closed; o = origin, d = axis direction"""
    d=Vector(*map(float,d)).normalized();h=Vector(1,0,0) if abs(d.X)<.9 else Vector(0,1,0);xd=(h-d*h.dot(d)).normalized()
    f=Face(Wire.make_polygon([Vector(float(r),0,float(z)) for r,z in prof],close=True));s=revolve(f,Axis.Z,ang)
    return Plane(origin=Vector(*map(float,o)),x_dir=xd,z_dir=d).location*s
def mirx(s):return s.mirror(Plane.YZ)
def ball(p,r):return Pos(*map(float,p))*Sphere(r)
def fil(s,edges,r):
    try:return fillet(edges,r)
    except Exception:
        try:return fillet(edges,r*.5)
        except Exception:return s
