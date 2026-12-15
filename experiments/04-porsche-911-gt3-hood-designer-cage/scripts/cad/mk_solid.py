import sys
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape, TopoDS
from OCP.BRep import BRep_Builder
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SHELL
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid
from OCP.ShapeFix import ShapeFix_Solid
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
sh = TopoDS_Shape(); BRepTools.Read_s(sh, sys.argv[1], BRep_Builder())
shell = TopoDS.Shell(TopExp_Explorer(sh, TopAbs_SHELL).Current())
so = BRepBuilderAPI_MakeSolid(shell).Solid(); fx = ShapeFix_Solid(so); fx.Perform(); so = fx.Solid()
g = GProp_GProps(); BRepGProp.VolumeProperties_s(so, g)
print('solid valid', BRepCheck_Analyzer(so).IsValid(), 'volume cm3 %.1f' % (g.Mass() / 1e3))
BRepTools.Write_s(so, sys.argv[2] + '.brep')
w = STEPControl_Writer(); w.Transfer(so, STEPControl_AsIs); w.Write(sys.argv[2] + '.step')
