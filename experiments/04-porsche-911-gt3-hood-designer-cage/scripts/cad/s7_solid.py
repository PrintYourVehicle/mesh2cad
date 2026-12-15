# 3 mm solid built only from B-spline faces (no offset surfaces): outer = the sheet's patches, inner = the same grids
# moved 3 mm along the surface normal (shared points -> shared normals, so neighbours still meet), walls = ruled
# B-spline strips along the open edges. Sewn and closed into one solid.
import json, sys, os, numpy as np, trimesh
sys.path.insert(0, '.'); import cc, ccpoly
from OCP.collections import Array2_gp_Pnt
from OCP.gp import gp_Pnt
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
from OCP.Approx import Approx_IsoParametric
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopoDS import TopoDS
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SHELL
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepTools import BRepTools
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.ShapeFix import ShapeFix_Solid
T_MM = float(sys.argv[1]); OUT = sys.argv[2]; ST = 2
c = json.load(open(os.environ.get('CAGEJSON', 'cage_aq.json'))); P = np.array(c['P']); F = c['F']
cc.FORCE_SMOOTH_BND = set(range(10 ** 7)); cc.FORCE_CORNERS = set(c['corners'])
S0, Q1, C1, _ = ccpoly.step(len(P), F, c['crease'], vcorner=c['corners'])
M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, int(os.environ.get('KN', '4')) - 1)
X = cc.limit_matrix(M.shape[0], Qk, Ck) @ (M @ (S0 @ P))
assert np.allclose(X, np.load('limit_X.npy'))
tm = trimesh.Trimesh(X, np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]]), process=False)
N = tm.vertex_normals.copy()
if (N[:, 1] > 0).mean() < 0.5: N = -N                  # outward = up
# inner skin = the exact 3 mm offset surface, taken from the SDF solid's back side (the SDF thickening of experiment 02: it already
# handles creases and curls tighter than the wall); each inner grid point is the back-side point under its outer point
import bpy
from mathutils.bvhtree import BVHTree
Fm = tm.faces
sol = trimesh.load(os.environ.get('SOLID', '/home/claude/thick/solid_gt3.stl'), process=False); sol.merge_vertices()
bo = BVHTree.FromPolygons(X.tolist(), Fm.tolist(), all_triangles=True)
dd = np.array([bo.find_nearest(v)[3] for v in sol.vertices.tolist()])
bf = sol.faces[(dd[sol.faces] > 1.5).all(1)]
bb = BVHTree.FromPolygons(sol.vertices.tolist(), bf.tolist(), all_triangles=True)
Y0 = X - T_MM * N
Y = np.array([tuple(bb.find_nearest(p)[0]) for p in Y0.tolist()])
t = np.einsum('ij,ij->i', X - Y, N)
import scipy.sparse as sp
E = tm.edges_unique; Aj = sp.csr_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(len(X),) * 2)
deg = np.asarray(Aj.sum(1)).ravel()
tr = np.clip(t, 0.3, T_MM)
for _ in range(int(os.environ.get('SMOOTH', '40'))): tr = np.minimum(tr, 0.5 * tr + 0.5 * (Aj @ tr) / deg)   # smooth, never thicker than the SDF says
for _ in range(10): tr = 0.5 * tr + 0.5 * (Aj @ tr) / deg
Yraw = Y; Y = X - tr[:, None] * N
np.save('thickness_map.npy', tr)
print('smoothed wall: min %.2f mm, <2.9 mm at %.1f %% of the surface' % (tr.min(), 100 * (tr < 2.9).mean()))
print('inner skin from SDF back side: wall thickness along normal p1 %.2f p50 %.2f max %.2f, moved from naive offset p99 %.2f max %.2f mm' %
      (np.percentile(t, 1), np.median(t), t.max(), np.percentile(np.linalg.norm(Y - Y0, axis=1), 99), np.linalg.norm(Y - Y0, axis=1).max()))
patches = [np.array(g)[::ST, ::ST] for g in json.load(open('patches.json'))]
def face(G, PTS, reverse=False):
    A = Array2_gp_Pnt(1, G.shape[0], 1, G.shape[1])
    for i in range(G.shape[0]):
        for j in range(G.shape[1]):
            A.SetValue(i + 1, j + 1, gp_Pnt(*map(float, PTS[G[i, j]] if G.ndim == 2 and PTS is not None else G[i, j])))
    api = GeomAPI_PointsToBSplineSurface(); api.Interpolate(A, Approx_IsoParametric)
    f = BRepBuilderAPI_MakeFace(api.Surface(), 1e-6).Face()
    return f.Reversed() if reverse else f
sew = BRepBuilderAPI_Sewing(0.02)
for G in patches:
    sew.Add(face(G, X)); sew.Add(face(G, Y, True))
# walls along open edges: a grid side that lies on the boundary (its consecutive points form boundary edges of the level mesh)
from collections import Counter
ec = Counter(tuple(sorted(e)) for q in Qk for e in zip(q, np.roll(q, -1)))
bnd = set(e for e, k in ec.items() if k == 1)
full = [np.array(g) for g in json.load(open('patches.json'))]
nw = 0
for G, Gf in zip(patches, full):
    for side, sf in ((G[0, :], Gf[0, :]), (G[-1, :], Gf[-1, :]), (G[:, 0], Gf[:, 0]), (G[:, -1], Gf[:, -1])):
        if all(tuple(sorted((int(a), int(b)))) in bnd for a, b in zip(sf[:-1], sf[1:])):
            W = np.stack([X[side], (X[side] + Y[side]) / 2, Y[side]])     # 3 x n grid of points
            sew.Add(face(W, None)); nw += 1
sew.Perform(); sh = sew.SewedShape()
print('walls', nw, 'free edges after sewing', sew.NbFreeEdges(), 'multiple', sew.NbMultipleEdges())
shell = TopoDS.Shell(TopExp_Explorer(sh, TopAbs_SHELL).Current())
so = BRepBuilderAPI_MakeSolid(shell).Solid(); fx = ShapeFix_Solid(so); fx.Perform(); so = fx.Solid()
g = GProp_GProps(); BRepGProp.VolumeProperties_s(so, g)
print('valid', BRepCheck_Analyzer(so).IsValid(), 'volume cm3 %.1f' % (g.Mass() / 1e3))
BRepTools.Write_s(so, OUT + '.brep')
w = STEPControl_Writer(); w.Transfer(so, STEPControl_AsIs); print(w.Write(OUT + '.step'))
# inner skin self-check on the dense grid
inner = trimesh.Trimesh(Y, tm.faces, process=False)
import bpy
from mathutils.bvhtree import BVHTree
t = BVHTree.FromPolygons(Y.tolist(), tm.faces.tolist(), all_triangles=True, epsilon=0.0)
pr = [(a, b) for a, b in t.overlap(t) if not set(tm.faces[a]) & set(tm.faces[b])]
outer_t = BVHTree.FromPolygons(X.tolist(), tm.faces.tolist(), all_triangles=True, epsilon=0.0)
cross = outer_t.overlap(t)
print('inner skin self-intersecting tri pairs', len(pr), '| inner skin crossing the outer skin', len(cross))
if pr: Cc = Y[tm.faces[np.unique(np.array(pr).ravel())]].mean(1); print('   at', np.round(Cc.mean(0)), 'spread', np.round(np.ptp(Cc, 0)))
if cross: Cc = Y[tm.faces[np.unique([b for a, b in cross])]].mean(1); print('   crossing at', np.round(Cc.mean(0)), 'spread', np.round(np.ptp(Cc, 0)))
if pr:
    from scipy.spatial import cKDTree
    Cc = Y[tm.faces[np.unique(np.array(pr).ravel())]].mean(1)
    lab = -np.ones(len(Cc), int); tq = cKDTree(Cc); k = 0
    for i in range(len(Cc)):
        if lab[i] >= 0: continue
        st = [i]; lab[i] = k
        while st:
            j = st.pop()
            for n in tq.query_ball_point(Cc[j], 8):
                if lab[n] < 0: lab[n] = k; st.append(n)
        k += 1
    sz = np.bincount(lab); print('clusters', k)
    for cidx in np.argsort(-sz)[:10]: print('  ', sz[cidx], np.round(Cc[lab == cidx].mean(0)).tolist(), np.round(np.ptp(Cc[lab == cidx], 0)).tolist())
