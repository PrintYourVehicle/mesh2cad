import json,sys,time,numpy as np,trimesh,skinlib as S,nurbs,viz
from scipy.spatial import cKDTree
from OCP.gp import gp_Pnt
from OCP.collections import HArray1_gp_Pnt,HArray1_double,Array2_gp_Pnt
from OCP.GeomAPI import GeomAPI_Interpolate,GeomAPI_PointsToBSplineSurface
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace,BRepBuilderAPI_MakeEdge,BRepBuilderAPI_Sewing
from OCP.BRepAlgoAPI import BRepAlgoAPI_Splitter
from OCP.BRepFill import BRepFill
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS,TopoDS_Compound
from OCP.BRep import BRep_Builder,BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepTools import BRepTools
import OCP.collections as OC
MX=np.array([-1,1,1.])
def faces(sh):
    e=TopExp_Explorer(sh,TopAbs_FACE);o=[]
    while e.More(): o.append(TopoDS.Face(e.Current()) if hasattr(TopoDS,'Face') else TopoDS.Face_s(e.Current()));e.Next()
    return o
def crv(P,closed=False,par=None):
    P=np.asarray(P,float);A=HArray1_gp_Pnt(1,len(P));[A.SetValue(i+1,gp_Pnt(*map(float,p))) for i,p in enumerate(P)]
    if par is not None:
        K=HArray1_double(1,len(par));[K.SetValue(i+1,float(x)) for i,x in enumerate(par)];g=GeomAPI_Interpolate(A,K,closed,1e-6)
    else: g=GeomAPI_Interpolate(A,closed,1e-6)
    g.Perform();return g.Curve()
def decim(P,step,closed):
    P=np.asarray(P,float);Q=np.vstack([P,P[:1]]) if closed and not np.allclose(P[0],P[-1]) else P;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];n=max(4,int(round(s[-1]/step)));q=np.linspace(0,s[-1],n+1);R=np.stack([np.interp(q,s,Q[:,k]) for k in range(3)],-1);return (R[:-1],q) if closed else (R,q)
def ribbon(A,B,par,closed):
    e=[BRepBuilderAPI_MakeEdge(crv(X,closed,par)).Edge() for X in (A,B)];return (BRepFill.Face_s if hasattr(BRepFill,'Face_s') else BRepFill.Face)(*e)
def cutter(P,closed=False,half=28.,ext=30.,step=14.,mirror=False):
    P=np.asarray(P,float)
    if not closed and ext:
        t0=P[0]-P[4];t1=P[-1]-P[-5];P=np.vstack([P[0]+t0/np.linalg.norm(t0)*np.linspace(ext,3,6)[:,None],P,P[-1]+t1/np.linalg.norm(t1)*np.linspace(3,ext,6)[:,None]])
    R,par=decim(P,step,closed);_,n,_=S.project(R*np.where(R[:,:1]<0,[[-1,1,1]],[[1,1,1]]));n=n*np.where(R[:,:1]<0,[[-1,1,1]],[[1,1,1]])
    if mirror: R=R*MX;n=n*MX
    return ribbon(R-half*n,R+half*n,par,closed)
def split(fs,cs):
    L=OC.List_TopoDS_Shape();[L.Append(f) for f in fs];T=OC.List_TopoDS_Shape();[T.Append(c) for c in cs]
    b=BRepAlgoAPI_Splitter();b.SetArguments(L);b.SetTools(T);b.SetFuzzyValue(1e-4);b.SetRunParallel(True);b.Build();return b.Shape()
def tess(sh,defl=.25,ang=.12,nrm=False):
    """triangles of a shape; nrm adds the exact surface normal at every vertex (vertices are not shared between faces)"""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.gp import gp_Vec
    NN=[]
    BRepMesh_IncrementalMesh(sh,defl,False,ang,True);V=[];T=[];o=0;K=[]
    for i,f in enumerate(faces(sh)):
        l=TopLoc_Location();t=(BRep_Tool.Triangulation_s if hasattr(BRep_Tool,'Triangulation_s') else BRep_Tool.Triangulation)(f,l)
        if t is None: print('  no mesh for face',i);continue
        v=np.array([[p.X(),p.Y(),p.Z()] for p in (t.Node(j) for j in range(1,t.NbNodes()+1))]);q=np.array([t.Triangle(j).Get() for j in range(1,t.NbTriangles()+1)])-1
        if str(f.Orientation()).endswith('REVERSED'): q=q[:,::-1]
        if nrm:
            sf=BRepAdaptor_Surface(f);nn=np.zeros_like(v)
            for j in range(len(v)):
                w=t.UVNode(j+1);p=gp_Pnt();a=gp_Vec();b=gp_Vec();sf.D1(w.X(),w.Y(),p,a,b);c=a.Crossed(b);nn[j]=(c.X(),c.Y(),c.Z())
            nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None];NN.append(-nn if str(f.Orientation()).endswith('REVERSED') else nn)
        V.append(v);T.append(q+o);o+=len(v);K.append(np.full(len(q),i))
    return (np.vstack(V),np.vstack(T),np.concatenate(K))+((np.vstack(NN),) if nrm else ())
def tess_welded(sh,defl=.12,ang=.09):
    """one mesh of a sewn shape, welded along the shared edges by topology (not by distance) -> vertices, triangles, face index"""
    from OCP.TopAbs import TopAbs_EDGE
    BRepMesh_IncrementalMesh(sh,defl,False,ang,True);V=[];T=[];K=[];o=0;par=[];ed={}
    from OCP.TopExp import TopExp
    from OCP.collections import IndexedMap_TopoDS_Shape_TopTools_ShapeMapHasher as M
    mp=M();(getattr(TopExp,'MapShapes_s',None) or TopExp.MapShapes)(sh,TopAbs_EDGE,mp);pot=getattr(BRep_Tool,'PolygonOnTriangulation_s',None) or BRep_Tool.PolygonOnTriangulation
    for i,f in enumerate(faces(sh)):
        l=TopLoc_Location();t=(getattr(BRep_Tool,'Triangulation_s',None) or BRep_Tool.Triangulation)(f,l)
        v=np.array([[p.X(),p.Y(),p.Z()] for p in (t.Node(j) for j in range(1,t.NbNodes()+1))]);q=np.array([t.Triangle(j).Get() for j in range(1,t.NbTriangles()+1)])-1
        if str(f.Orientation()).endswith('REVERSED'): q=q[:,::-1]
        e=TopExp_Explorer(f,TopAbs_EDGE)
        while e.More():
            E=TopoDS.Edge(e.Current()) if hasattr(TopoDS,'Edge') else TopoDS.Edge_s(e.Current());pg=pot(E,t,l)
            if pg is not None: ed.setdefault(mp.FindIndex(E),[]).append(np.array([pg.Node(j)-1 for j in range(1,pg.NbNodes()+1)])+o)
            e.Next()
        V.append(v);T.append(q+o);K.append(np.full(len(q),i));o+=len(v)
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    I=[];J=[]
    for L in ed.values():
        for x in L[1:]:
            assert len(x)==len(L[0]);I+=L[0].tolist();J+=x.tolist()
    # vertices shared by consecutive edges of one face are the same node already
    n,lab=connected_components(sp.coo_matrix((np.ones(len(I)),(I,J)),shape=(o,o)),directed=False);V=np.vstack(V);c=np.bincount(lab);X=np.stack([np.bincount(lab,V[:,k])/c for k in range(3)],-1);T=lab[np.vstack(T)];ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);return X,T[ok],np.concatenate(K)[ok]
def sew(fs,tol=.03):
    s=BRepBuilderAPI_Sewing(tol);[s.Add(f) for f in fs];s.Perform();return s.SewedShape(),s.NbFreeEdges(),s.NbMultipleEdges()
_sk=None
def skin_faces():
    global _sk
    if _sk is None:
        N,c=nurbs.skin_nets();_sk={k:BRepBuilderAPI_MakeFace(nurbs.surf(n),1e-6).Face() for k,n in N.items()}
        from cage_to_nurbs_step import limit_grids
        ii,_=nurbs.irregular(c);X,pt=limit_grids(c,4)
        for i in ii:
            G=pt[i][::2,::2];A=Array2_gp_Pnt(1,G.shape[0],1,G.shape[1]);[A.SetValue(a+1,b+1,gp_Pnt(*map(float,X[G[a,b]]))) for a in range(G.shape[0]) for b in range(G.shape[1])]
            g=GeomAPI_PointsToBSplineSurface();g.Interpolate(A);_sk[f'irr{i}']=BRepBuilderAPI_MakeFace(g.Surface(),1e-6).Face()
    return _sk
