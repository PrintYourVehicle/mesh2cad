# SubD limit surface -> one bicubic B-spline face per cage quad (triangles: three faces), sewn into one sheet.
# Each face interpolates a 17x17 grid of exact limit points; neighbours share their boundary points, so the
# shared edges coincide and the sheet sews closed.
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'fit'))
import json, sys, time, numpy as np
sys.path.insert(0, '.'); import cc, ccpoly
from OCP.collections import Array2_gp_Pnt
from OCP.gp import gp_Pnt
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
from OCP.GeomAbs import GeomAbs_C2
from OCP.Approx import Approx_IsoParametric
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.TopAbs import TopAbs_FACE, TopAbs_SHELL
from OCP.TopExp import TopExp_Explorer
from OCP.ShapeAnalysis import ShapeAnalysis_FreeBounds
from OCP.BRepTools import BRepTools
c = json.load(open(__import__('os').environ.get('CAGEJSON', 'cage_final.json'))); P = np.array(c['P']); F = c['F']; crease = c['crease']; corners = c['corners']
cc.FORCE_SMOOTH_BND = set(range(10 ** 7)); cc.FORCE_CORNERS = set(corners)
nv = len(P); K = int(__import__("os").environ.get("KN", "4"))                                       # level-1 face -> 8x8 sub-faces
_cs = c.get('crease_s'); _cs = None if _cs is None else [np.inf if x >= 10 else x for x in _cs]
S0, Q1, C1, root1 = ccpoly.step(nv, F, crease, vcorner=corners, csharp=_cs)
M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, K - 1, csharp=ccpoly.OUT[0], corig=ccpoly.OUT[1])
X = cc.limit_matrix(M.shape[0], Qk, Ck) @ (M @ (S0 @ P))
n1 = 2 ** (K - 1); NS = n1 + 1
G = -np.ones((len(Q1), NS, NS), int)
for f in range(len(Qk)):
    for k in range(4):
        s, t = grid[f, k]; a, b = int(round(s * n1)), int(round(t * n1)); G[root[f], a, b] = Qk[f, k]
assert (G >= 0).all()
# level-1 children of a cage quad: child i = [q[i], em[i], fp, em[i-1]] -> grid (s,t) axes: s along q[i]->em[i], t along q[i]->em[i-1]
patches = []
start = 0
for fi, f in enumerate(F):
    n = len(f); kids = list(range(start, start + n)); start += n
    if n == 4 and not __import__('os').environ.get('SPLIT'):
        # assemble 2x2 children into one (2*n1+1)^2 grid in the parent's (u,v): corner i of parent at child i's (0,0)
        N2 = 2 * n1 + 1; Gp = -np.ones((N2, N2), int)
        # parent param: q0=(0,0) q1=(1,0) q2=(1,1) q3=(0,1); child i local (s,t) maps: origin at corner i, s toward corner i+1, t toward corner i-1
        corner = np.array([[0, 0], [1, 0], [1, 1], [0, 1]])
        for i, ch in enumerate(kids):
            o = corner[i]; sdir = corner[(i + 1) % 4] - o; tdir = corner[i - 1] - o
            for a in range(NS):
                for b in range(NS):
                    uv = o * 2 * n1 + sdir * a + tdir * b
                    Gp[uv[0], uv[1]] = G[ch, a, b]
        assert (Gp >= 0).all(); patches.append(Gp)
    else:
        for ch in kids: patches.append(G[ch])
print('cage faces', len(F), '-> B-spline faces', len(patches), '| limit points', len(X))
t0 = time.time(); sew = BRepBuilderAPI_Sewing(float(__import__("os").environ.get("SEWTOL","0.02"))); worst = 0
ST = int(__import__('os').environ.get('STRIDE', '1'))
devs = []
for Gp in patches:
    Gfull = Gp; Gp = Gp[::ST, ::ST]
    A = Array2_gp_Pnt(1, Gp.shape[0], 1, Gp.shape[1])
    for i in range(Gp.shape[0]):
        for j in range(Gp.shape[1]):
            p = X[Gp[i, j]]; A.SetValue(i + 1, j + 1, gp_Pnt(*map(float, p)))
    api = GeomAPI_PointsToBSplineSurface(); api.Interpolate(A, Approx_IsoParametric)
    srf = api.Surface(); sew.Add(BRepBuilderAPI_MakeFace(srf, 1e-6).Face())
    if ST > 1:   # check the skipped limit points against the surface (uniform params: point (i,j) is at (i/(n-1), j/(n-1)))
        n = Gfull.shape[0] - 1
        u0, u1, v0, v1 = srf.Bounds()
        for i in range(1, n, 2):
            for j in range(0, n + 1, 3):
                p = srf.Value(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * j / n); devs.append(np.linalg.norm(np.array([p.X(), p.Y(), p.Z()]) - X[Gfull[i, j]]))
sew.Perform(); sh = sew.SewedShape()
if devs: print('skipped limit points vs surface: p99 %.4f max %.4f mm' % (np.percentile(devs, 99), max(devs)))
print('sewn in %.0fs: free edges %d, multiple edges %d, valid %s' % (time.time() - t0, sew.NbFreeEdges(), sew.NbMultipleEdges(), BRepCheck_Analyzer(sh).IsValid()))
np.save('limit_X.npy', X); json.dump([g.tolist() for g in patches], open('patches.json', 'w'))
import os
SFX = os.environ.get('SFX', '')
BRepTools.Write_s(sh, f'hood_sheet{SFX}.brep')
w = STEPControl_Writer(); w.Transfer(sh, STEPControl_AsIs); print('step', w.Write(f'GT3_hood_surface{SFX}.step'))
