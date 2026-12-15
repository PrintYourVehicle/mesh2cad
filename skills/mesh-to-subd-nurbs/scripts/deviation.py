#!/usr/bin/env python3
"""Two-way deviation between a surface (mesh or limit triangulation) and the target mesh, plus fold checks.

usage: deviation.py surface.(obj|stl|npz) target.obj [--png map.png --axes 0,2]
  npz: arrays X (points) and Tri (triangles), as written by fit_subd_cage.py (*_limit.npz)
Reports surface->mesh and mesh->surface (median/p95/p99/max), % of surface normals facing against the target,
and self-intersecting triangle pairs (needs Blender's bpy module for the BVH test; skipped otherwise).
"""
import argparse, json, numpy as np, trimesh
ap = argparse.ArgumentParser(); ap.add_argument('surface'); ap.add_argument('target'); ap.add_argument('--png'); ap.add_argument('--axes', default='0,2')
a = ap.parse_args()
if a.surface.endswith('.npz'):
    d = np.load(a.surface); S = trimesh.Trimesh(d['X'], d['Tri'] if 'Tri' in d else d['Tk'], process=False)
else:
    S = trimesh.load(a.surface, process=False, force='mesh')
T = trimesh.load(a.target, process=False, force='mesh')
cp, d1, tid = trimesh.proximity.closest_point(T, S.vertices)
d2 = trimesh.proximity.closest_point(S, T.sample(40000))[1]
N = S.vertex_normals; flip = float((np.einsum('ij,ij->i', N, T.face_normals[tid]) < 0).mean() * 100)
r = dict(surface_to_mesh=dict(zip(['p50', 'p95', 'p99', 'max'], np.round(np.percentile(d1, [50, 95, 99, 100]), 3).tolist())),
         mesh_to_surface=dict(zip(['p50', 'p95', 'p99', 'max'], np.round(np.percentile(d2, [50, 95, 99, 100]), 3).tolist())),
         normals_against_target_pct=round(flip, 3))
try:
    import bpy  # noqa: F401
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(S.vertices.tolist(), S.faces.tolist(), all_triangles=True, epsilon=0.0)
    r['self_intersecting_triangle_pairs'] = sum(1 for x, y in t.overlap(t) if not set(S.faces[x]) & set(S.faces[y]))
except ImportError:
    r['self_intersecting_triangle_pairs'] = 'skipped (no bpy)'
print(json.dumps(r))
if a.png:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    i, j = map(int, a.axes.split(',')); X = S.vertices; o = np.argsort(d1)
    plt.figure(figsize=(10, 10)); sc = plt.scatter(X[o, i], X[o, j], c=d1[o], s=1, cmap='turbo', vmin=0, vmax=max(1.0, float(np.percentile(d1, 99))))
    plt.colorbar(sc, label='surface -> target (mm)'); plt.gca().set_aspect('equal'); plt.savefig(a.png, dpi=80)
