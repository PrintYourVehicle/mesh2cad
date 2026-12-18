#!/usr/bin/env python3
"""Distance from the target mesh's VERTICES to the fitted limit surface. A low-poly game mesh's vertices lie on the shape
the artist meant; its flat facets cut the chord between them. Area-sampled deviation counts that chord sag as error
(a 120 mm facet on a 1 m radius sags 1.8 mm); vertex deviation does not. Both are reported in the write-up.
usage: vtx_dev.py fit_limit.npz target.obj [boundary_exclude_mm]"""
import sys, numpy as np, trimesh
from scipy.spatial import cKDTree
d = np.load(sys.argv[1]); S = trimesh.Trimesh(d['X'], d['Tri'], process=False)
m = trimesh.load(sys.argv[2], process=False, force='mesh'); m.merge_vertices()
V = m.vertices; _, dd, _ = trimesh.proximity.closest_point(S, V)
ex = float(sys.argv[3]) if len(sys.argv) > 3 else 0
if ex > 0:
    E = m.edges_sorted; u, c = np.unique(E, axis=0, return_counts=True); bv = np.unique(u[c == 1])
    keep = cKDTree(V[bv]).query(V)[0] > ex; dd = dd[keep]
print(f'mesh vertices -> surface: n {len(dd)} p50 {np.percentile(dd, 50):.2f} p95 {np.percentile(dd, 95):.2f} p99 {np.percentile(dd, 99):.2f} max {dd.max():.2f} mm')
