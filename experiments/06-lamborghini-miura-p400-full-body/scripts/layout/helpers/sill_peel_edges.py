#!/usr/bin/env python3
"""Sill copy of peel_edges.py (experiment 06, sill cover): peel only the faces of the edge strip that are TURNED AWAY from the
panel's own surface. peel_edges.py drops every triangle whose three corners lie within W mm of the edge; on the coarse sill
mesh that also drops flat, in-plane triangles (a 3 mm strip of the bottom flange all along, and a 1480 mm^2 triangle of the
top return flange at the front end), which moves the outline. Here a strip triangle is dropped only if its normal differs by
more than A degrees from the mean normal of the non-strip surface within R mm of it (the rolled-down/turned-in faces).
Repeats a few times (a roll can be two strips wide).  usage: sill_peel_edges.py in.obj out.obj W [A=15] [R=45]"""
import sys, numpy as np, trimesh
from scipy.spatial import cKDTree
m = trimesh.load(sys.argv[1], process=False, force='mesh'); m.merge_vertices(); W = float(sys.argv[3])
A = float(sys.argv[4]) if len(sys.argv) > 4 else 15.0; R = float(sys.argv[5]) if len(sys.argv) > 5 else 45.0; a0 = m.area
E = m.edges_sorted; u, cnt = np.unique(E, axis=0, return_counts=True); be = u[cnt == 1]
B0 = cKDTree(np.vstack([np.linspace(m.vertices[x], m.vertices[y], 12) for x, y in be]))   # the ORIGINAL edge
dropped = []
for it in range(4):
    d = B0.query(m.vertices)[0]; strip = np.all(d[m.faces] < W, axis=1)
    if not strip.any(): break
    C = m.triangles_center; N = m.face_normals; Ar = m.area_faces
    inner = np.where(~strip)[0]; t = cKDTree(C[inner]); drop = np.zeros(len(m.faces), bool)
    for f in np.where(strip)[0]:
        nb = inner[t.query_ball_point(C[f], R)]
        if len(nb) == 0: continue
        n = (N[nb] * Ar[nb, None]).sum(0); n /= np.linalg.norm(n)
        if np.degrees(np.arccos(np.clip(N[f] @ n, -1, 1))) > A: drop[f] = True
    if not drop.any(): break
    dropped += [(C[f].round(0).tolist(), round(float(Ar[f]), 1)) for f in np.where(drop)[0]]
    m.update_faces(~drop); m.remove_unreferenced_vertices()
parts = m.split(only_watertight=False)
if len(parts) > 1:                                  # slivers cut loose by the peel (a few mm^2): keep the panel
    m = max(parts, key=lambda q: q.area)
print(f'{sys.argv[1]}: peeled {100 * (1 - m.area / a0):.2f} % of the area ({len(dropped)} triangles); {len(m.faces)} left; pieces {len(m.split(only_watertight=False))}')
for c, a in sorted(dropped, key=lambda q: -q[1])[:25]: print('   dropped', c, a)
m.export(sys.argv[2])
