#!/usr/bin/env python3
"""Check a thickened solid against its design surface: closed (watertight), consistent winding, volume, design vertices
reproduced exactly, self-intersecting triangle pairs (needs Blender's bpy for the BVH test), back-side depth.
usage: verify_solid.py solid.stl design_surface.stl"""
import sys, json, numpy as np, trimesh
from scipy.spatial import cKDTree
s = trimesh.load(sys.argv[1], process=False); s.merge_vertices(); d = trimesh.load(sys.argv[2], process=False)
exact = float((cKDTree(s.vertices).query(np.asarray(d.vertices, np.float32).astype(float))[0] < 1e-6).mean())
r = dict(triangles=len(s.faces), watertight=bool(s.is_watertight), winding_ok=bool(s.is_winding_consistent),
         volume_cm3=round(float(abs(s.volume)) / 1e3, 1), design_vertices_exact_pct=round(100 * exact, 2))
try:
    import bpy  # noqa
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(s.vertices.tolist(), s.faces.tolist(), all_triangles=True, epsilon=0.0)
    r['intersecting_triangle_pairs'] = sum(1 for x, y in t.overlap(t) if not set(s.faces[x]) & set(s.faces[y]))
except ImportError:
    r['intersecting_triangle_pairs'] = 'skipped (no bpy)'
smp = s.sample(40000); dd = trimesh.proximity.closest_point(d, smp)[1]; back = dd > 0.05
r.update(back_depth_median=round(float(np.median(dd[back])), 2), back_depth_p99=round(float(np.percentile(dd[back], 99)), 2), back_depth_max=round(float(dd[back].max()), 2))
print(json.dumps(r))
