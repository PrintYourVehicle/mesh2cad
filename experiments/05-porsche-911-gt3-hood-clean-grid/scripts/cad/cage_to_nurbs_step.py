#!/usr/bin/env python3
"""SubD cage -> sewn NURBS sheet (STEP + BREP): one bicubic B-spline face per cage quad (n-gons: one per corner).

Each face interpolates a grid of exact Catmull-Clark limit points with UNIFORM parameters, so neighbouring faces,
which share their boundary points, get identical edge curves and sew at a tight tolerance. (Chord-length
parameters leave gaps of ~0.1 mm between neighbours.)

usage: cage_to_nurbs_step.py cage.json out.step [--level 5] [--stride 2] [--sew 0.01]
Grid per cage quad = 2 * 2**(level-1) / stride + 1 points per side (level 5, stride 2 -> 17 x 17).
The points skipped by --stride are used to report the interpolation error.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'fit'))
import argparse, json, os, sys, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cc, ccpoly
from OCP.collections import Array2_gp_Pnt
from OCP.gp import gp_Pnt
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
from OCP.Approx import Approx_IsoParametric
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.BRepTools import BRepTools

class _All:
    def __contains__(self, v): return True

def limit_grids(c, level):
    P = np.array(c['P'], float); F = c['F']; crease = c.get('crease', []); corners = c.get('corners', [])
    cc.FORCE_SMOOTH_BND = _All(); cc.FORCE_CORNERS = set(corners)
    cs = c.get('crease_s'); cs = None if cs is None else [np.inf if x >= 10 else float(x) for x in cs]
    S0, Q1, C1, _ = ccpoly.step(len(P), F, crease, vcorner=corners, csharp=cs)
    M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, level - 1, csharp=ccpoly.OUT[0], corig=ccpoly.OUT[1])
    X = cc.limit_matrix(M.shape[0], Qk, Ck) @ (M @ (S0 @ P))
    n1 = 2 ** (level - 1); NS = n1 + 1
    G = -np.ones((len(Q1), NS, NS), int)
    for f in range(len(Qk)):
        for k in range(4):
            s, t = grid[f, k]; G[root[f], int(round(s * n1)), int(round(t * n1))] = Qk[f, k]
    assert (G >= 0).all()
    patches = []; start = 0
    corner = np.array([[0, 0], [1, 0], [1, 1], [0, 1]])
    for f in F:
        kids = list(range(start, start + len(f))); start += len(f)
        if len(f) == 4:                       # the 4 children of a quad form one (2*n1+1)^2 grid in the parent's (u,v)
            N2 = 2 * n1 + 1; Gp = -np.ones((N2, N2), int)
            for i, ch in enumerate(kids):
                o = corner[i]; sd = corner[(i + 1) % 4] - o; td = corner[i - 1] - o
                for a in range(NS):
                    for b in range(NS):
                        uv = o * 2 * n1 + sd * a + td * b; Gp[uv[0], uv[1]] = G[ch, a, b]
            patches.append(Gp)
        else:
            patches += [G[ch] for ch in kids]
    return X, patches

def build_sheet(X, patches, stride=2, sew_tol=0.01):
    sew = BRepBuilderAPI_Sewing(sew_tol); devs = []
    for Gf in patches:
        Gp = Gf[::stride, ::stride]
        A = Array2_gp_Pnt(1, Gp.shape[0], 1, Gp.shape[1])
        for i in range(Gp.shape[0]):
            for j in range(Gp.shape[1]): A.SetValue(i + 1, j + 1, gp_Pnt(*map(float, X[Gp[i, j]])))
        api = GeomAPI_PointsToBSplineSurface(); api.Interpolate(A, Approx_IsoParametric); srf = api.Surface()
        sew.Add(BRepBuilderAPI_MakeFace(srf, 1e-6).Face())
        if stride > 1:
            n = Gf.shape[0] - 1; u0, u1, v0, v1 = srf.Bounds()
            for i in range(1, n, stride):
                for j in range(0, n + 1, 3):
                    p = srf.Value(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * j / n)
                    devs.append(np.linalg.norm(np.array([p.X(), p.Y(), p.Z()]) - X[Gf[i, j]]))
    sew.Perform(); sh = sew.SewedShape()
    return sh, sew.NbFreeEdges(), sew.NbMultipleEdges(), (max(devs) if devs else 0.0)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cage'); ap.add_argument('out'); ap.add_argument('--level', type=int, default=5)
    ap.add_argument('--stride', type=int, default=2); ap.add_argument('--sew', type=float, default=0.01)
    ap.add_argument('--solid', action='store_true', help='closed cage: make a solid from the sewn shell')
    a = ap.parse_args()
    c = json.load(open(a.cage)); t0 = time.time()
    X, patches = limit_grids(c, a.level)
    sh, free, multi, dev = build_sheet(X, patches, a.stride, a.sew)
    from collections import Counter
    ec = Counter(tuple(sorted((q[t], q[(t + 1) % len(q)]))) for q in c['F'] for t in range(len(q)))
    print(f'{len(patches)} B-spline faces, sewn at {a.sew} mm in {time.time() - t0:.0f}s: free edges {free} '
          f'(open cage edges: {sum(1 for n in ec.values() if n == 1)} quad sides), multiple edges {multi}, '
          f'valid {BRepCheck_Analyzer(sh).IsValid()}, interpolation error max {dev:.3f} mm')
    if a.solid:
        from OCP.TopExp import TopExp_Explorer
        from OCP.TopAbs import TopAbs_SHELL
        from OCP.TopoDS import TopoDS
        from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid
        from OCP.ShapeFix import ShapeFix_Solid
        from OCP.GProp import GProp_GProps
        from OCP.BRepGProp import BRepGProp
        if free: raise SystemExit('shell is not closed; cannot make a solid')
        so = BRepBuilderAPI_MakeSolid(TopoDS.Shell(TopExp_Explorer(sh, TopAbs_SHELL).Current())).Solid()
        fx = ShapeFix_Solid(so); fx.Perform(); sh = fx.Solid()
        g = GProp_GProps(); BRepGProp.VolumeProperties_s(sh, g)
        print(f'solid: valid {BRepCheck_Analyzer(sh).IsValid()}, volume {g.Mass() / 1e3:.1f} cm3')
    BRepTools.Write_s(sh, os.path.splitext(a.out)[0] + '.brep')
    w = STEPControl_Writer(); w.Transfer(sh, STEPControl_AsIs); w.Write(a.out)
