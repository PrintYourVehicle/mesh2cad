# Verify a thickened solid: watertight, consistent, design surface reproduced exactly, self-intersections, thickness.
import sys, json, numpy as np, trimesh, bpy
from mathutils.bvhtree import BVHTree
out = {}
for key in sys.argv[1:]:
    s = trimesh.load(f'solid_{key}.stl', process=False); s.merge_vertices()
    d = trimesh.load(f'in_{key}.stl', process=False)
    # design surface: every input vertex must exist in the solid (float32 exact)
    dv = np.asarray(d.vertices, np.float32).astype(np.float64)
    from scipy.spatial import cKDTree
    dist, _ = cKDTree(s.vertices).query(dv); exact = float((dist < 1e-6).mean())
    t = BVHTree.FromPolygons(s.vertices.tolist(), s.faces.tolist(), all_triangles=True, epsilon=0.0)
    F = s.faces; sx = 0
    for a, b in t.overlap(t):
        if len(set(F[a]) & set(F[b])) == 0: sx += 1
    # thickness: sample the back side (faces not in the design) and measure distance to the design surface
    smp = s.sample(40000); dd = trimesh.proximity.closest_point(d, smp)[1]; back = dd > 0.05
    r = dict(triangles=len(F), watertight=bool(s.is_watertight), winding_ok=bool(s.is_winding_consistent), volume_cm3=round(float(s.volume) / 1e3, 1),
             design_vertices_exact_pct=round(100 * exact, 2), intersecting_triangle_pairs=sx,
             back_depth_median=round(float(np.median(dd[back])), 2), back_depth_p99=round(float(np.percentile(dd[back], 99)), 2), back_depth_max=round(float(dd[back].max()), 2))
    out[key] = r; print(key, r, flush=True)
json.dump(out, open('verify_' + '_'.join(sys.argv[1:]) + '.json', 'w'), indent=1)
