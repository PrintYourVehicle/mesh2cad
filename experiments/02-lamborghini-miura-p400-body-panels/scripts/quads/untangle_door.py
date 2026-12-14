# Local untangle of the door's crossing quads: move only the vertices of crossing quads (+1 ring),
# Laplacian toward neighbours then back onto the design skin, cap 3 mm, keep mirror symmetry, keep best state.
import numpy as np, trimesh, itertools
from scipy.spatial import cKDTree
d = dict(np.load('cage_door_L.npz')); P = d['P0'].copy(); Q = d['Q']
skin = trimesh.load('skin_door_L.obj', process=False)
tri = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); fq = np.r_[np.arange(len(Q)), np.arange(len(Q))]
def crossing(P):
    m = trimesh.Trimesh(P, tri, process=False)
    import bpy  # noqa
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(map(float, p)) for p in P], [tuple(map(int, q)) for q in Q], all_triangles=False)
    bad = set()
    for a, b in t.overlap(t):
        if a != b and not (set(Q[a]) & set(Q[b])): bad |= {a, b}
    return bad
nb = [set() for _ in P]
for q in Q:
    for i in range(4): nb[q[i]] |= {q[(i + 1) % 4], q[(i + 3) % 4]}
bset = set(d['bnd'].ravel())
P0 = P.copy(); bad = crossing(P); print('start crossing quads', len(bad), sorted(bad))
best = (len(bad), P.copy())
for it in range(60):
    vs = set(Q[list(bad)].ravel())
    vs |= set(j for v in list(vs) for j in nb[v])
    vs = [v for v in vs if v not in bset]
    for v in vs:
        P[v] = 0.5 * P[v] + 0.5 * np.mean(P[list(nb[v])], axis=0)
    cp = skin.nearest.on_surface(P[vs])[0]; P[vs] = cp
    sh = P - P0; n = np.linalg.norm(sh, axis=1); over = n > 3.0; P[over] = P0[over] + sh[over] / n[over, None] * 3.0
    # keep symmetry: mirrored twin gets the reflected position
    mi = d['mirror']; pos = P[:, 0] >= 0; tw = P[mi].copy(); tw[:, 0] *= -1; P[~pos] = tw[~pos]
    bad = crossing(P)
    if len(bad) < best[0]: best = (len(bad), P.copy())
    if not bad: break
print('end crossing quads', best[0], 'max move %.2f mm' % np.linalg.norm(best[1] - P0, axis=1).max())
if best[0] < len(crossing(P0)):
    d['P0'] = best[1]; np.savez('cage_door_L_untangled.npz', **d)
