# Sample every face of the solid; for each point: distance to the design sheet and which side it is on.
import sys, numpy as np, trimesh
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape, TopoDS
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
sys.path.insert(0, '/home/claude/v3'); from render import vnormals
d = np.load(__import__('os').environ.get('FIT','fit_final.npz')); X, T = d['X'], d['Tk']; S = trimesh.Trimesh(X, T, process=False); N = vnormals(X, T)
sh = TopoDS_Shape(); BRepTools.Read_s(sh, sys.argv[1], BRep_Builder())
pts = []; fid = []; ex = TopExp_Explorer(sh, TopAbs_FACE); k = 0
while ex.More():
    s = BRep_Tool.Surface_s(TopoDS.Face(ex.Current())); u0, u1, v0, v1 = s.Bounds()
    for u in np.linspace(u0, u1, 5):
        for v in np.linspace(v0, v1, 5):
            p = s.Value(u, v); pts.append([p.X(), p.Y(), p.Z()]); fid.append(k)
    k += 1; ex.Next()
pts = np.array(pts); fid = np.array(fid)
cp, dist, tri = trimesh.proximity.closest_point(S, pts)
side = np.einsum('ij,ij->i', pts - cp, N[T[tri]].mean(1))
outer = dist < 0.05; inner = (~outer) & (side < 0)
print('faces', k, 'samples', len(pts))
print('outer-side samples', outer.sum(), '| inner skin depth p1 %.2f p50 %.2f p99 %.2f' % tuple(np.percentile(dist[inner & (dist > 0.5)], [1, 50, 99])))
above = (~outer) & (side > 0.05)
print('samples ABOVE the design surface (poke-through / wrong side):', above.sum())
if above.sum(): print('  around', np.round(pts[above].mean(0)), 'max height %.2f' % side[above].max())
thin = inner & (dist > 0.05) & (dist < 2.5)
print('inner samples closer than 2.5 mm (walls or folds):', thin.sum())
if above.sum():
    for f in np.unique(fid[above]):
        sel = fid == f; print('  face', f, 'pts', np.round(pts[sel].mean(0), 1), 'dist range %.2f-%.2f side max %.2f' % (dist[sel].min(), dist[sel].max(), side[sel].max()))
