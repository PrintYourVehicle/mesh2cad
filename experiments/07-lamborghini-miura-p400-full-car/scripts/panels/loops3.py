"""free-edge loops of a sewn shape: length, box, so a crack shows up as a small extra loop"""
import sys,numpy as np
from OCP.ShapeAnalysis import ShapeAnalysis_FreeBounds
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape,TopoDS
def loops(sh):
    ce=ShapeAnalysis_FreeBounds(sh,.05,False,False);o=[]
    for closed,c in((1,ce.GetClosedWires()),(0,ce.GetOpenWires())):
        from OCP.TopAbs import TopAbs_WIRE
        w=TopExp_Explorer(c,TopAbs_WIRE)
        while w.More():
            e=TopExp_Explorer(w.Current(),TopAbs_EDGE);P=[]
            L=0
            while e.More():
                E=e.Current();E=TopoDS.Edge(E) if hasattr(TopoDS,'Edge') else TopoDS.Edge_s(E);a=BRepAdaptor_Curve(E);p=np.array([(lambda q:(q.X(),q.Y(),q.Z()))(a.Value(t)) for t in np.linspace(a.FirstParameter(),a.LastParameter(),20)]);P.append(p);L+=np.linalg.norm(np.diff(p,axis=0),axis=1).sum();e.Next()
            P=np.vstack(P);o.append((closed,round(L,1),P.min(0).round(0).tolist(),P.max(0).round(0).tolist()));w.Next()
    return o
def read(f): s=TopoDS_Shape();(getattr(BRepTools,'Read_s',None) or BRepTools.Read)(s,f,BRep_Builder());return s
if __name__=='__main__':
    for f in sys.argv[1:]:
        print(f);[print('  ',*l) for l in sorted(loops(read(f)),key=lambda l:-l[1])]
