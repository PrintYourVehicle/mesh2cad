#!/usr/bin/env python3
"""Remove hidden double layers and folded-back flanges from a design surface BEFORE thickening (they would poke through
the outside once thickened). A face is "pinched" if the surface comes back within --pinch mm behind it (along -normal).
Same-facing overlap: the layer behind is hidden -> removed. Fold-back: the side nearer the free edge (geodesic distance)
is the flange -> removed, and the removal grows out to the free edge. Tiny leftover pieces are dropped. With --mirror-x
the decisions are mirrored so the panel stays symmetric. ALWAYS inspect what was removed (sections, top view).
usage: remove_hidden_layers.py in.stl out.stl [--pinch 3.6] [--mirror-x C]"""
import argparse, numpy as np, trimesh, collections, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--pinch', type=float, default=3.6); ap.add_argument('--mirror-x', type=float)
A_ = ap.parse_args(); PINCH = A_.pinch
m = trimesh.load(A_.inp, process=False); m.merge_vertices()
c = m.triangles_center; n = m.face_normals
o = c - n * 0.02
loc, ir, it = m.ray.intersects_location(o, -n, multiple_hits=False)
hit = -np.ones(len(c), int); dist = np.full(len(c), np.inf)
d = np.linalg.norm(loc - o[ir], axis=1); ok = (d < PINCH) & (it != np.arange(len(c))[ir])
hit[ir[ok]] = it[ok]; dist[ir[ok]] = d[ok]
# geodesic distance (face graph) from the open boundary
adj = m.face_adjacency; w = np.linalg.norm(c[adj[:, 0]] - c[adj[:, 1]], axis=1)
G = sp.coo_matrix((np.r_[w, w], (np.r_[adj[:, 0], adj[:, 1]], np.r_[adj[:, 1], adj[:, 0]])), shape=(len(c),) * 2).tocsr()
ec = collections.Counter(map(tuple, np.sort(m.edges, 1))); be = set(e for e, k in ec.items() if k == 1)
fb = [i for i, f in enumerate(m.faces) if any(tuple(sorted((f[k], f[(k + 1) % 3]))) in be for k in range(3))]
gd = dijkstra(G, indices=fb, min_only=True)
p = np.where(hit >= 0)[0]
drop = np.zeros(len(c), bool)
g = hit[p]; same = (n[p] * n[g]).sum(1) > 0
drop[g[same]] = True                                   # same-facing overlap: the layer behind is hidden -> goes
fold = ~same; drop[p[fold & (gd[p] < gd[g])]] = True   # fold-back: the side nearer the free edge is the flange
drop[g[fold & (gd[g] < gd[p])]] = True
# grow the removal over the rest of each flange: faces between a dropped face and the free edge go too
for _ in range(200):
    nb = drop[adj[:, 0]] ^ drop[adj[:, 1]]
    if not nb.any(): break
    a, b = adj[nb, 0], adj[nb, 1]; cand = np.where(drop[a], b, a); src = np.where(drop[a], a, b)
    grow = cand[gd[cand] < gd[src]]
    if not len(grow) or drop[grow].all(): break
    drop[grow] = True
if A_.mirror_x is not None:                                          # symmetric panel: keep decisions symmetric
    from scipy.spatial import cKDTree
    dc = c[drop].copy(); dc[:, 0] = 2 * A_.mirror_x - dc[:, 0]
    if len(dc): drop |= (cKDTree(dc).query(c)[0] < 4.0) & (np.abs(c[:, 0] - A_.mirror_x) > 1.0)
mm = trimesh.Trimesh(m.vertices, m.faces[~drop], process=False); mm.remove_unreferenced_vertices()
parts = mm.split(only_watertight=False); A = sum(q.area for q in parts)
mm = trimesh.util.concatenate([q for q in parts if q.area > 0.003 * A])
print(A_.inp, 'pinched faces', len(p), 'removed', int(drop.sum()), 'area kept %.1f%%' % (100 * mm.area / m.area))
mm.export(A_.out)
