# Character lines as something SolidCraft can open: each curve becomes a thin round tube solid (r = 1 mm) along
import faulthandler; faulthandler.enable()
# its B-spline, written together with the hood's NURBS surface. A second file keeps the bare curves (wires).
import json, sys, numpy as np
from OCP.collections import Array1_gp_Pnt
from OCP.gp import gp_Pnt, gp_Ax2, gp_Dir, gp_Circ
from OCP.GeomAPI import GeomAPI_PointsToBSpline, GeomAPI_Interpolate
from OCP.GeomAbs import GeomAbs_C2
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipe
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound, TopoDS_Shape
from OCP.BRepTools import BRepTools
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
R = 1.0
cv = json.load(open('/home/claude/curves/hood_curves.json'))
B = BRep_Builder(); comp = TopoDS_Compound(); B.MakeCompound(comp); wires = TopoDS_Compound(); B.MakeCompound(wires)
ok = fail = 0
for ci, c in enumerate(cv):
    print('curve', ci, c['kind'], c['closed'], len(c['pts']), flush=True)
    P = np.array(c['pts'])
    if np.abs(P[:, 0]).max() < 45 and P[:, 2].min() > 2005: continue          # badge outline: badge removed
    keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 0.05]; P = P[keep]
    if c['closed'] and np.linalg.norm(P[0] - P[-1]) < 0.05: P = P[:-1]
    if len(P) < 4: continue
    A = Array1_gp_Pnt(1, len(P))
    for i, p in enumerate(P): A.SetValue(i + 1, gp_Pnt(*map(float, p)))
    api = GeomAPI_PointsToBSpline(A, 3, 8, GeomAbs_C2, 0.05) if not c['closed'] else None
    if c['closed']:
        from OCP.collections import HArray1_gp_Pnt
        H = HArray1_gp_Pnt(1, len(P))
        for i, p in enumerate(P): H.SetValue(i + 1, gp_Pnt(*map(float, p)))
        ip = GeomAPI_Interpolate(H, True, 1e-6); ip.Perform(); crv = ip.Curve()
    else:
        from OCP.collections import HArray1_gp_Pnt
        Q = P[::2] if len(P) > 40 else P
        if np.linalg.norm(Q[-1] - P[-1]) > 1e-6: Q = np.vstack([Q, P[-1:]])
        H = HArray1_gp_Pnt(1, len(Q))
        for i, p in enumerate(Q): H.SetValue(i + 1, gp_Pnt(*map(float, p)))
        ip = GeomAPI_Interpolate(H, False, 1e-6); ip.Perform(); crv = ip.Curve()
    edge = BRepBuilderAPI_MakeEdge(crv).Edge(); wire = BRepBuilderAPI_MakeWire(edge).Wire(); B.Add(wires, wire)
    p0 = gp_Pnt(); v0 = __import__('OCP.gp', fromlist=['gp_Vec']).gp_Vec(); crv.D1(crv.FirstParameter(), p0, v0)
    if c['kind'] == 'boundary': continue            # the outline and vent openings are the surface's own edges
    done = False
    for r in (R, 0.6, 0.35):
        try:
            from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
            circ = gp_Circ(gp_Ax2(p0, gp_Dir(v0)), r)
            pw = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circ).Edge()).Wire()
            pipe = BRepOffsetAPI_MakePipeShell(wire); pipe.SetMode(False); pipe.Add(pw); pipe.Build()
            if pipe.IsDone() and pipe.MakeSolid() and BRepCheck_Analyzer(pipe.Shape()).IsValid():
                B.Add(comp, pipe.Shape()); ok += 1; done = True
                if r != R: print('curve', ci, 'tube radius', r)
                break
        except Exception:
            pass
    if not done: fail += 1; print('FAILED', ci, c['kind'])
print('tubes', ok, 'failed', fail)
sheet = TopoDS_Shape(); BRepTools.Read_s(sheet, 'hood_sheet_aq9.brep', BRep_Builder())
both = TopoDS_Compound(); B.MakeCompound(both); B.Add(both, sheet); B.Add(both, comp)
w = STEPControl_Writer(); w.Transfer(both, STEPControl_AsIs); print(w.Write(sys.argv[1]))
w = STEPControl_Writer(); w.Transfer(wires, STEPControl_AsIs); print(w.Write(sys.argv[2]))
