"""cage json -> STEP, one B-spline face per quad, sewn; each closed piece becomes a solid.
A Catmull-Clark patch away from poles and creases IS one bicubic, so it is written as one (4 x 4 poles); only patches that
aren't are interpolated on a 9 x 9 or 17 x 17 grid of exact limit points. Files are several times smaller than with grids
everywhere. The file is read back and checked. Prints JSON.  usage: cage_to_step.py cage.json out.step [out.bin.brep]"""
import sys,json,collections,numpy as np,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cage_to_nurbs_step as N
from OCP.collections import Array2_gp_Pnt
from OCP.gp import gp_Pnt
from OCP.Geom import Geom_BezierSurface
from OCP.GeomConvert import GeomConvert
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
from OCP.Approx import Approx_IsoParametric
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SHELL,TopAbs_FACE,TopAbs_SOLID
from OCP.TopoDS import TopoDS,TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid,BRepBuilderAPI_MakeFace,BRepBuilderAPI_Sewing
from OCP.ShapeFix import ShapeFix_Solid
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs,STEPControl_Reader
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Interface import Interface_Static
from OCP.BinTools import BinTools
t=np.linspace(0,1,17);B=np.stack([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3],1);Bi=np.linalg.pinv(B[:,1:3])
def bez(G):
    """bicubic through the 4 corners; edges fitted from edge points only, so that neighbours get the same edge."""
    C=np.zeros((4,4,3));edge=lambda e:Bi@(e-np.outer(B[:,0],e[0])-np.outer(B[:,3],e[-1]))
    for a,i in((0,0),(3,16)):
        C[a,0],C[a,3]=G[i,0],G[i,16];C[a,1:3]=edge(G[i]);C[1:3,a]=edge(G[:,i])
    R=G-np.einsum('ia,jb,abk->ijk',B,B,C);C[1:3,1:3]=np.einsum('ai,bj,ijk->abk',Bi,Bi,R)
    return C,np.linalg.norm(G-np.einsum('ia,jb,abk->ijk',B,B,C),axis=2).max()
def arr(G):
    A=Array2_gp_Pnt(1,G.shape[0],1,G.shape[1])
    for i in range(G.shape[0]):
        for j in range(G.shape[1]):A.SetValue(i+1,j+1,gp_Pnt(*map(float,G[i,j])))
    return A
def face(G,grid=False):
    C,e=bez(G)
    if e<.002 and not grid:return BRepBuilderAPI_MakeFace(GeomConvert.SurfaceToBSplineSurface_s(Geom_BezierSurface(arr(C))),1e-6).Face(),e,0
    for k,st in((1,2),(2,1)):
        api=GeomAPI_PointsToBSplineSurface();api.Interpolate(arr(G[::st,::st]),Approx_IsoParametric);s=api.Surface();e=0
        if st==2:
            u0,u1,v0,v1=s.Bounds()
            for i in range(17):
                for j in range(17):
                    if i%2 or j%2:p=s.Value(u0+(u1-u0)*i/16,v0+(v1-v0)*j/16);e=max(e,np.linalg.norm(G[i,j]-(p.X(),p.Y(),p.Z())))
            if e>.004:last=e;continue
        else:e=last/10
        return BRepBuilderAPI_MakeFace(s,1e-6).Face(),e,k
def main(c,out,brep=None):
    F=c['F'];par=list(range(len(c['P'])))
    def find(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for q in F:
        for v in q[1:]:par[find(v)]=find(q[0])
    comp={}
    for i,q in enumerate(F):comp.setdefault(find(q[0]),[]).append(i)
    X,pat=N.limit_grids(c,4);BB=BRep_Builder();K=TopoDS_Compound();BB.MakeCompound(K);free=0;err=0;ns=0;vol=0;kinds=[0,0,0]
    for fs in comp.values():
        opened=sum(n==1 for n in collections.Counter(tuple(sorted(e)) for i in fs for e in zip(F[i],F[i][1:]+F[i][:1])).values());fc=[face(X[pat[i]]) for i in fs]
        for f,e,k in fc:err=max(err,e);kinds[k]+=1
        for tol,mode in((.01,0),(.01,1),(.01,2),(.02,0),(.04,0)):      # sewing sometimes misses a pair of equal edges: other order, then grids
            if mode==2:fc=[face(X[pat[i]],True) for i in fs]
            sew=BRepBuilderAPI_Sewing(tol)
            for f,e,k in (fc[::-1] if mode==1 else fc):sew.Add(f)
            sew.Perform();sh=sew.SewedShape();fr=sew.NbFreeEdges()
            if fr==opened:break
        free+=fr
        if fr==0:
            f=ShapeFix_Solid(BRepBuilderAPI_MakeSolid(TopoDS.Shell(TopExp_Explorer(sh,TopAbs_SHELL).Current())).Solid());f.Perform();sh=f.Solid();ns+=1;g=GProp_GProps();BRepGProp.VolumeProperties_s(sh,g);vol+=g.Mass()/1e3
        BB.Add(K,sh)
    sh=sh if len(comp)==1 else K
    Interface_Static.SetCVal_s('write.step.unit','MM');Interface_Static.SetCVal_s('write.step.product.name',c['name'])
    Interface_Static.SetIVal_s('write.surfacecurve.mode',0)   # no 2D copies of the edges: half the size, readers rebuild them
    w=STEPControl_Writer();w.Transfer(sh,STEPControl_AsIs);w.Write(out)
    if brep:BinTools.Write_s(sh,brep)
    r=STEPControl_Reader();r.ReadFile(out);r.TransferRoots();s=r.OneShape()
    def cnt(s,t):
        e=TopExp_Explorer(s,t);n=0
        while e.More():n+=1;e.Next()
        return n
    return dict(faces=cnt(s,TopAbs_FACE),quads=len(F),solids=cnt(s,TopAbs_SOLID),pieces=len(comp),closed_pieces=ns,valid=bool(BRepCheck_Analyzer(s).IsValid()),free_edges=free,open_cage_edges=sum(n==1 for n in collections.Counter(tuple(sorted(e)) for q in F for e in zip(q,q[1:]+q[:1])).values()),volume_cm3=round(vol,2),max_error=round(float(err),4),sew_tol=tol,bicubic_faces=kinds[0],kb=os.path.getsize(out)//1024)
if __name__=='__main__':print(json.dumps(main(json.load(open(sys.argv[1])),*sys.argv[2:4])))
