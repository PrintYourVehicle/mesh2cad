import sys, numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID, TopAbs_SHELL
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
for f in sys.argv[1:]:
    r = STEPControl_Reader(); st = r.ReadFile(f); r.TransferRoots(); s = r.OneShape()
    def cnt(t):
        e = TopExp_Explorer(s, t); n = 0
        while e.More(): n += 1; e.Next()
        return n
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); a = GProp_GProps(); BRepGProp.SurfaceProperties_s(s, a)
    b = Bnd_Box(); BRepBndLib.Add_s(s, b); x0, y0, z0, x1, y1, z1 = b.CornerMin().X(), b.CornerMin().Y(), b.CornerMin().Z(), b.CornerMax().X(), b.CornerMax().Y(), b.CornerMax().Z()
    print(f'{f}: read {st}, solids {cnt(TopAbs_SOLID)}, shells {cnt(TopAbs_SHELL)}, faces {cnt(TopAbs_FACE)}, valid {BRepCheck_Analyzer(s).IsValid()}, '
          f'volume {abs(g.Mass())/1e3:.1f} cm3, area {a.Mass()/1e6:.3f} m2, size {x1-x0:.0f} x {y1-y0:.0f} x {z1-z0:.0f} mm')
