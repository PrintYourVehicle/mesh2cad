import sys, json, numpy as np, trimesh
sys.path.insert(0, '/home/claude/v3'); from render import vnormals
d = np.load(sys.argv[1]); X, T = d['X'], d['Tk']; m = trimesh.load(__import__('os').environ.get('TARGET','hood_skin.obj'), process=False)
S = trimesh.Trimesh(X, T, process=False)
cp, dsm, tri = trimesh.proximity.closest_point(m, X)
N = vnormals(X, T); dot = (N * m.face_normals[tri]).sum(1)
dms = trimesh.proximity.closest_point(S, m.sample(30000, return_index=False))[1]
import bpy
from mathutils.bvhtree import BVHTree
t = BVHTree.FromPolygons(X.tolist(), T.tolist(), all_triangles=True, epsilon=0.0)
sx = sum(1 for a, b in t.overlap(t) if not set(T[a]) & set(T[b]))
r = dict(surface_to_mesh=dict(p50=round(float(np.median(dsm)), 3), p95=round(float(np.percentile(dsm, 95)), 3), p99=round(float(np.percentile(dsm, 99)), 3), max=round(float(dsm.max()), 2)),
         mesh_to_surface=dict(p50=round(float(np.median(dms)), 3), p95=round(float(np.percentile(dms, 95)), 3), p99=round(float(np.percentile(dms, 99)), 3), max=round(float(dms.max()), 2)),
         normals_flipped_pct=round(100 * float((dot < 0).mean()), 3), self_intersecting_tri_pairs=sx)
print(json.dumps(r)); json.dump(r, open(sys.argv[1].replace('.npz', '_check.json'), 'w'))
