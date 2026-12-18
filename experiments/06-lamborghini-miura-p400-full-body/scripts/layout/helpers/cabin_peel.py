#!/usr/bin/env python3
"""Cabin copy of peel_edges.py: peel the rolled edges ONLY along boundary stretches that actually carry a roll.
A boundary vertex counts as rolled if a feature-edge (bend > 8 deg) vertex lies 1.5..6.5 mm from it (the roll's crease lines
sit at ~2.3 and ~4.7 mm from the edge). The original tool peels every edge; on the cabin that also ate the un-rolled windscreen
glass edge of the narrow cowl strip and cut the strip into pieces.  usage: cabin_peel.py in.obj out.obj W [mask.npy]"""
import sys, numpy as np, trimesh, collections
from scipy.spatial import cKDTree
m = trimesh.load(sys.argv[1], process=False, force='mesh'); m.merge_vertices(); W = float(sys.argv[3]); a0 = m.area
E = m.edges_sorted; u, cnt = np.unique(E, axis=0, return_counts=True); be = u[cnt == 1]
bv = np.unique(be)
ang = np.degrees(m.face_adjacency_angles); fe = m.face_adjacency_edges[ang > 8]
fv = np.setdiff1d(np.unique(fe), bv)
t = cKDTree(m.vertices[fv])
rolled = np.zeros(len(m.vertices), bool)
for v in bv:
    d = np.linalg.norm(m.vertices[fv[t.query_ball_point(m.vertices[v], 6.5)]] - m.vertices[v], axis=1)
    rolled[v] = np.any(d > 1.5)
# smooth flags along the boundary: fill single gaps
nb = collections.defaultdict(list)
for a, b in be: nb[a].append(b); nb[b].append(a)
for _ in range(2):
    r2 = rolled.copy()
    for v in bv:
        if not rolled[v] and sum(rolled[w] for w in nb[v]) == 2: r2[v] = True
    rolled = r2
rbe = be[rolled[be[:, 0]] & rolled[be[:, 1]]]
pts = np.vstack([np.linspace(m.vertices[x], m.vertices[y], 12) for x, y in rbe]); B0 = cKDTree(pts)
np.save('/tmp/cabin_rolled_be.npy', m.vertices[rbe])
V0 = m.vertices.copy()
for it in range(4):
    d = B0.query(m.vertices)[0]
    drop = np.all(d[m.faces] < W, axis=1)
    if not drop.any(): break
    m.update_faces(~drop); m.remove_unreferenced_vertices()
print(f'rolled boundary edges {len(rbe)} of {len(be)}; peeled {100 * (1 - m.area / a0):.2f} % of the area ({a0 - m.area:.0f} mm2); {len(m.faces)} triangles; pieces {len(m.split(only_watertight=False))}')
m.export(sys.argv[2])
