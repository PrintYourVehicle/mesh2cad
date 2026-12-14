# Remove fold-back flanges from a design surface before thickening.
# A face is "pinched" if the surface comes back within PINCH mm behind it (along -normal). In each pinched pair
# the face closer to the free edge (geodesic distance over the mesh) is the folded-back flange -> removed.
import sys, numpy as np, trimesh, collections, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
PINCH = float(sys.argv[2]) if len(sys.argv) > 2 else 3.6
key = sys.argv[1]
m = trimesh.load(f'in0_{key}.stl', process=False); m.merge_vertices()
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
if key in ('cabin', 'rear_clam', 'tail_panel', 'front_clam'):     # panels symmetric about x=0: keep decisions symmetric
    from scipy.spatial import cKDTree
    dc = c[drop].copy(); dc[:, 0] *= -1
    if len(dc): drop |= (cKDTree(dc).query(c)[0] < 4.0) & (np.abs(c[:, 0]) > 1.0)
mm = trimesh.Trimesh(m.vertices, m.faces[~drop], process=False); mm.remove_unreferenced_vertices()
parts = mm.split(only_watertight=False); A = sum(q.area for q in parts)
mm = trimesh.util.concatenate([q for q in parts if q.area > 0.003 * A])
print(key, 'pinched faces', len(p), 'removed', int(drop.sum()), 'area kept %.1f%%' % (100 * mm.area / m.area))
mm.export(f'in_{key}.stl')
