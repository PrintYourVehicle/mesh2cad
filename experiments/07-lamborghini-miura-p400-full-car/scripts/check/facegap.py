import sys,numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAPI import GeomAPI_ProjectPointOnSurf
g=lambda c,n:getattr(c,n+'_s',None) or getattr(c,n)
n,k=sys.argv[1],int(sys.argv[2])
r=STEPControl_Reader();r.ReadFile(f'out/panels/{n}.step');r.TransferRoots();s=r.OneShape();fx=TopExp_Explorer(s,TopAbs_FACE)
for i in range(k):fx.Next()
f=g(TopoDS,'Face')(fx.Current());S=g(BRep_Tool,'Surface')(f);print(S.Bounds(),S.UDegree(),S.VDegree(),S.NbUKnots(),S.IsUPeriodic() if hasattr(S,'IsUPeriodic') else '')
ex=TopExp_Explorer(f,TopAbs_EDGE)
while ex.More():
    e=g(TopoDS,'Edge')(ex.Current());c=BRepAdaptor_Curve(e);T=np.linspace(c.FirstParameter(),c.LastParameter(),400);P=np.array([[c.Value(t).X(),c.Value(t).Y(),c.Value(t).Z()] for t in T]);D=[]
    for t in T[::2]:
        q=GeomAPI_ProjectPointOnSurf(c.Value(t),S);D.append(q.LowerDistance() if q.NbPoints() else 9)
    D=np.array(D);j=D.argmax();print('len',np.linalg.norm(np.diff(P,axis=0),axis=1).sum().round(1),'bbox',P.min(0).round(),P.max(0).round(),'tol',g(BRep_Tool,'Tolerance')(e),'gap',D.max().round(3),'at',P[2*j].round(1),'med',np.median(D).round(4));ex.Next()
