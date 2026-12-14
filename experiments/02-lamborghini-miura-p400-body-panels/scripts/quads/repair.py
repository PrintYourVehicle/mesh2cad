# Repair pass on the quad panels: untangle folded/twisted/collapsed quads and remove self-intersections by local
# smoothing of only the offending vertices (and their 1-ring), each step re-projected onto the panel skin.
import sys, json, numpy as np, trimesh
import scipy.sparse as sp
from collections import Counter
import bpy
from mathutils.bvhtree import BVHTree
def metrics(P, Q):
    a, b, c, d = (P[Q[:, k]] for k in range(4))
    def un(v): return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)
    n1 = un(np.cross(b - a, c - a)); n2 = un(np.cross(c - a, d - a)); n3 = un(np.cross(c - b, d - b)); n4 = un(np.cross(d - b, a - b))
    twist = np.degrees(np.arccos(np.clip(np.maximum(-1, np.minimum((n1 * n2).sum(1), (n3 * n4).sum(1))), -1, 1)))
    ang = []
    for k in range(4):
        u = P[Q[:, (k - 1) % 4]] - P[Q[:, k]]; v = P[Q[:, (k + 1) % 4]] - P[Q[:, k]]
        ang.append(np.degrees(np.arccos(np.clip((u * v).sum(1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-12), -1, 1))))
    ang = np.array(ang).T
    el = np.stack([np.linalg.norm(P[Q[:, k]] - P[Q[:, (k + 1) % 4]], axis=1) for k in range(4)], 1)
    return twist, ang, el
def selfx(P, Q):
    T = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); own = np.r_[np.arange(len(Q)), np.arange(len(Q))]
    t = BVHTree.FromPolygons(P.tolist(), T.tolist(), all_triangles=True, epsilon=0.0)
    bad = set()
    for a, b in t.overlap(t):
        if own[a] == own[b] or set(T[a]) & set(T[b]): continue
        bad.add(own[a]); bad.add(own[b])
    return np.array(sorted(bad), int)
def badfaces(P, Q):
    tw, ang, el = metrics(P, Q)
    b = (tw > 60) | (ang.min(1) < 12) | (ang.max(1) > 168) | (el.min(1) < 1.0)
    sx = selfx(P, Q); b[sx] = True
    return b, dict(twisted=int((tw > 60).sum()), angle_lt12=int((ang.min(1) < 12).sum()), angle_gt168=int((ang.max(1) > 168).sum()), short_edges=int((el.min(1) < 1.0).sum()), self_intersecting=len(sx))
PARTS = {'front_clam': 'sym', 'cabin': 'sym', 'rear_clam': 'sym', 'tail_panel': 'sym', 'door_L': 'one', 'sill_covers': 'one'}
rep = {}
for n in (sys.argv[1:] or PARTS):
    kind = PARTS[n]; d = dict(np.load(f'cage_{n}.npz')); P = d['P0'].copy(); Q = d['Q']
    skin = trimesh.load(f'skin_{n}.obj', process=False)
    if kind == 'one':
        parts = skin.split(only_watertight=False); skin = max([p for p in parts if p.centroid[0] > 0], key=lambda p: p.area)
    E = np.unique(np.sort(np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0)
    A = sp.csr_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(len(P),) * 2)
    ec = Counter(map(tuple, E)); cnt = Counter(tuple(sorted((q[k], q[(k + 1) % 4]))) for q in Q for k in range(4))
    bE = np.array([e for e, k in cnt.items() if k == 1]); onb = np.zeros(len(P), bool); onb[bE.ravel()] = True
    Ab = sp.csr_matrix((np.ones(2 * len(bE)), (np.r_[bE[:, 0], bE[:, 1]], np.r_[bE[:, 1], bE[:, 0]])), shape=(len(P),) * 2)
    seam = (np.abs(P[:, 0]) < 1e-9) if kind == 'sym' else np.zeros(len(P), bool)
    b0, m0 = badfaces(P, Q)
    score = lambda m: m['twisted'] * 3 + m['self_intersecting'] * 3 + m['angle_lt12'] + m['angle_gt168'] + m['short_edges']
    best = (score(m0), P.copy(), -1)
    for it in range(80):
        bad, m = badfaces(P, Q)
        if score(m) < best[0]: best = (score(m), P.copy(), it)
        if not bad.any(): break
        v = np.unique(Q[bad]); v = np.unique(np.r_[v, A[v].indices])
        N = trimesh.Trimesh(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False).vertex_normals
        inner = v[~onb[v]]; bnd = v[onb[v]]
        L = np.asarray((A[inner] @ P)) / np.asarray(A[inner].sum(1)) - P[inner]
        if it < 30: L -= (L * N[inner]).sum(1, keepdims=True) * N[inner]   # later: full smoothing (lets tiny lips relax)
        P[inner] += 0.6 * L
        if len(bnd):
            Lb = np.asarray((Ab[bnd] @ P)) / np.maximum(np.asarray(Ab[bnd].sum(1)), 1) - P[bnd]; P[bnd] += 0.5 * Lb
        cp, dist, _ = trimesh.proximity.closest_point(skin, P[v])
        if it < 30:
            ok = dist < 6; P[v[ok]] = cp[ok]
        else:                                  # free smoothing, but never more than 2 mm off the panel surface
            over = dist > 2.0
            P[v[over]] = cp[over] + (P[v[over]] - cp[over]) * (2.0 / dist[over])[:, None]
        if kind == 'sym':
            P[seam, 0] = 0.0; mir = d['mirror']; neg = P[:, 0] < 0; P[neg] = P[mir[neg]] * [-1, 1, 1]
    P = best[1]; b1, m1 = badfaces(P, Q); it = best[2]
    half = P[:, 0] >= -1e-9 if kind == 'sym' else np.ones(len(P), bool)
    dev = trimesh.proximity.closest_point(skin, P[half])[1]
    rep[n] = dict(before=m0, after=m1, iterations=it, vertex_to_skin_max=round(float(dev.max()), 2), vertex_to_skin_p99=round(float(np.percentile(dev, 99)), 2))
    print(n.ljust(12), 'before', m0, '\n             after ', m1, 'iters', it, 'vertex->skin p99 %.2f max %.2f' % (np.percentile(dev, 99), dev.max()), flush=True)
    d['P0'] = P; np.savez(f'cage_{n}.npz', **d)
json.dump(rep, open('qa_repair.json', 'w'), indent=1)
