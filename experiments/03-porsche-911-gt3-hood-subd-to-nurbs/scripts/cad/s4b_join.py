import sys, time
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakeThickSolid
from OCP.BRepOffset import BRepOffset_Skin
from OCP.GeomAbs import GeomAbs_Arc, GeomAbs_Intersection
from OCP.collections import List_TopoDS_Shape
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SHELL
from OCP.BRepCheck import BRepCheck_Analyzer
sh = TopoDS_Shape(); BRepTools.Read_s(sh, sys.argv[1], BRep_Builder())
shell = TopExp_Explorer(sh, TopAbs_SHELL).Current()
t0 = time.time(); mk = BRepOffsetAPI_MakeThickSolid()
mk.MakeThickSolidByJoin(shell, List_TopoDS_Shape(), -3.0, 1e-3, BRepOffset_Skin, True, False, GeomAbs_Intersection if 'int' in sys.argv else GeomAbs_Arc)
print('done', mk.IsDone(), '%.0fs' % (time.time() - t0), flush=True)
if mk.IsDone():
    s = mk.Shape(); print('valid', BRepCheck_Analyzer(s).IsValid(), flush=True); BRepTools.Write_s(s, sys.argv[2])
