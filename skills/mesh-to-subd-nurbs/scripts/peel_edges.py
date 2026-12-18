#!/usr/bin/env python3
"""Peel the rolled edges (fake sheet thickness) off a game-mesh panel: drop every triangle whose three corners all lie within
W mm of a boundary of the panel. Game models roll each panel's edge down over 2-6 mm to look like sheet metal; we add our own
3 mm wall, so the roll has to go (exp 03 did the same for the hood). Repeats while new boundary strips qualify (a roll can be
two or three triangle strips wide). usage: peel_edges.py in.obj out.obj W"""
import sys, numpy as np, trimesh
from scipy.spatial import cKDTree
m = trimesh.load(sys.argv[1], process=False, force='mesh'); m.merge_vertices(); W = float(sys.argv[3]); a0 = m.area
B0 = None
for it in range(4):
    E = m.edges_sorted; u, cnt = np.unique(E, axis=0, return_counts=True); be = u[cnt == 1]
    pts = np.vstack([np.linspace(m.vertices[x], m.vertices[y], 12) for x, y in be])
    if B0 is None: B0 = cKDTree(pts)                         # distances are measured to the ORIGINAL edge
    d = B0.query(m.vertices)[0]
    drop = np.all(d[m.faces] < W, axis=1)
    if not drop.any(): break
    m.update_faces(~drop); m.remove_unreferenced_vertices()
print(f'{sys.argv[1]}: peeled {100 * (1 - m.area / a0):.2f} % of the area; {len(m.faces)} triangles left; pieces {len(m.split(only_watertight=False))}')
m.export(sys.argv[2])
