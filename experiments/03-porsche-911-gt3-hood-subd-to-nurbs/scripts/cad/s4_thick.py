import sys, time
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape, TopoDS
from OCP.BRep import BRep_Builder
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakeThickSolid
from OCP.BRepOffset import BRepOffset_Skin
from OCP.GeomAbs import GeomAbs_Arc, GeomAbs_Intersection
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SHELL
src, t = sys.argv[1], float(sys.argv[2])
sh = TopoDS_Shape(); BRepTools.Read_s(sh, src, BRep_Builder())
ex = TopExp_Explorer(sh, TopAbs_SHELL); shell = ex.Current()
t0 = time.time()
mk = BRepOffsetAPI_MakeThickSolid()
mk.MakeThickSolidBySimple(shell, t)
mk.Build(); ok = mk.IsDone(); print('simple thick done', ok, '%.0fs' % (time.time() - t0))
if ok:
    s = mk.Shape(); valid = BRepCheck_Analyzer(s).IsValid(); g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g)
    print('valid', valid, 'volume cm3 %.1f' % (abs(g.Mass()) / 1e3))
    BRepTools.Write_s(s, sys.argv[3] + '.brep')
    w = STEPControl_Writer(); w.Transfer(s, STEPControl_AsIs); print(w.Write(sys.argv[3] + '.step'))
