#!/usr/bin/env python3
"""Door variant of peel_edges.py (copied, door_ prefix): peel the rolled edges (fake sheet thickness) only where the door
HAS a roll: front edge, bottom edge, rear edge below the window-frame root, and the ledge's inner edge in front of the
sail. The window-frame region (sail front lip ~11-17 mm flange, top cap, sail rear edge, ledge rear edge, fin root) has
no 2-6 mm roll and is kept. Distances are measured to the selected ORIGINAL boundary edges only.
usage: door_peel.py in.obj out.obj W"""
import sys, numpy as np, trimesh
from scipy.spatial import cKDTree
m = trimesh.load(sys.argv[1], process=False, force='mesh'); m.merge_vertices(); W = float(sys.argv[3]); a0 = m.area
E = m.edges_sorted; u, cnt = np.unique(E, axis=0, return_counts=True); be = u[cnt == 1]
V = m.vertices; mid = V[be].mean(1)
# selected boundary: everything except the window frame (y > 400 and z > 612) region
sel = ~((mid[:, 1] > 400) & (mid[:, 2] > 612))
protect = (m.triangles_center[:, 1] > 540) & (m.triangles_center[:, 2] > 612)   # window-frame root: never peeled
pts = np.vstack([np.linspace(V[x], V[y], 12) for x, y in be[sel]]); B0 = cKDTree(pts)
for it in range(4):
    d = B0.query(m.vertices)[0]
    drop = np.all(d[m.faces] < W, axis=1) & ~protect
    if not drop.any(): break
    m.update_faces(~drop); protect = protect[~drop]; m.remove_unreferenced_vertices()
print(f'{sys.argv[1]}: peeled {100 * (1 - m.area / a0):.2f} % of the area; {len(m.faces)} triangles left; pieces {len(m.split(only_watertight=False))}; euler {m.euler_number}')
m.export(sys.argv[2])
