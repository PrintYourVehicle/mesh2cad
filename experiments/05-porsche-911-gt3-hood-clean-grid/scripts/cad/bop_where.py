import sys
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Check
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
sh = TopoDS_Shape(); BRepTools.Read_s(sh, sys.argv[1], BRep_Builder())
chk = BRepAlgoAPI_Check(sh, True, True)
for r in chk.Result():
    for s in (r.GetFaultyShapes1(), r.GetFaultyShapes2()):
        for f in s:
            g = GProp_GProps(); BRepGProp.SurfaceProperties_s(f, g); p = g.CentreOfMass()
            print(str(r.GetCheckStatus()).split('.')[-1], round(p.X()), round(p.Y()), round(p.Z()), 'area %.0f' % g.Mass())
