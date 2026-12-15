# Downstream-use test: split the solid in half with a Boolean cut, and check the result is a valid solid
import sys
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.gp import gp_Pnt
sh = TopoDS_Shape(); BRepTools.Read_s(sh, sys.argv[1], BRep_Builder())
box = BRepPrimAPI_MakeBox(gp_Pnt(0.206359, 0, 0), gp_Pnt(2000, 2000, 3000)).Shape()
cut = BRepAlgoAPI_Cut(sh, box); cut.Build()
r = cut.Shape(); g = GProp_GProps(); BRepGProp.VolumeProperties_s(r, g)
g0 = GProp_GProps(); BRepGProp.VolumeProperties_s(sh, g0)
print(sys.argv[1], 'cut done', cut.IsDone(), 'valid', BRepCheck_Analyzer(r).IsValid(), 'half volume %.1f of %.1f cm3' % (g.Mass() / 1e3, g0.Mass() / 1e3))
