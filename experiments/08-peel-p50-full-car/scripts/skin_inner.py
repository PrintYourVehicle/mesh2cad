"""Inner skins: the same cage, solved so its limit surface lies T mm inside the outer skin. Writes both closed solids as .brep."""
import sys;sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../../skills/mesh-to-subd-nurbs/scripts'));sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import json,large_faces as LF,fair_fit,io,contextlib
from scipy.sparse.linalg import spsolve
import scipy.sparse as sp
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid
from OCP.TopoDS import TopoDS
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SHELL
from OCP.BRepTools import BRepTools
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepLib import BRepLib
def solid(step,out):
    r=STEPControl_Reader();r.ReadFile(step);r.TransferRoots();s=r.OneShape();e=TopExp_Explorer(s,TopAbs_SHELL);sh=e.Current()
    try: sh=TopoDS.Shell(sh)
    except Exception: sh=TopoDS.Shell_s(sh)
    so=BRepBuilderAPI_MakeSolid(sh).Solid();BRepLib.OrientClosedSolid_s(so) if hasattr(BRepLib,'OrientClosedSolid_s') else BRepLib.OrientClosedSolid(so)
    (BRepTools.Write_s if hasattr(BRepTools,'Write_s') else BRepTools.Write)(so,out);return so
c=json.load(open(W+'/skin2.json'));P=np.array(c['P']);n=len(P);T,Q,_,_=fair_fit.limit_operator(n,c['F'],[],[],3,None);Q=np.array(Q)
X=T@P;tri=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]);m=trimesh.Trimesh(X,tri,process=False);N=m.vertex_normals
def inner(t):
    G=X-N*t;A=(T.T@T+sp.eye(n)*1e-6).tocsc();q=np.column_stack([spsolve(A,T.T@G[:,k]+1e-6*P[:,k]) for k in range(3)]);Y=T@q
    m2=trimesh.Trimesh(Y,tri,process=False);d=trimesh.proximity.closest_point(m,Y[::7])[1];print('t',t,'wall min %.2f p1 %.2f p50 %.2f p99 %.2f max %.2f'%(d.min(),*np.percentile(d,[1,50,99]),d.max()));return q
def out(q,name):
    c2=dict(c);c2['P']=q.tolist();a,b,w=LF.split(c2,.03);f=f'{W}/{name}.step'
    with contextlib.redirect_stdout(io.StringIO()):r=LF.write(a,b,f,.05)
    print(name,len(a)+len(b),'faces',r);solid(f,f'{W}/{name}.brep')
if __name__=='__main__':
    out(P,'outer')
    for t in [float(a) for a in sys.argv[1:]]:out(inner(t),f'inner{t:g}')
