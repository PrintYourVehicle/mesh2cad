# Remove the last self-intersections in each quad panel: around each crossing spot, smooth only the quads within a
# small radius (patch border fixed) until nothing crosses; report how far vertices had to move.
import sys, json, numpy as np, bpy
import scipy.sparse as sp
from mathutils.bvhtree import BVHTree
def crossing_quads(P, Q):
    T = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); own = np.r_[np.arange(len(Q)), np.arange(len(Q))]
    t = BVHTree.FromPolygons(P.tolist(), T.tolist(), all_triangles=True, epsilon=0.0); bad = set()
    for a, b in t.overlap(t):
        if own[a] != own[b] and not set(T[a]) & set(T[b]): bad.update((int(own[a]), int(own[b])))
    return np.array(sorted(bad), int)
rep = {}
for n in sys.argv[1:]:
    d = dict(np.load(f'cage_{n}.npz')); P = d['P0'].copy(); P0 = P.copy(); Q = d['Q']; sym = 'mirror' in d and n in ('front_clam', 'cabin', 'rear_clam', 'tail_panel')
    E = np.unique(np.sort(np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0)
    A = sp.csr_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(len(P),) * 2)
    from collections import Counter
    cnt = Counter(tuple(sorted((q[k], q[(k + 1) % 4]))) for q in Q for k in range(4))
    onb = np.zeros(len(P), bool); onb[[v for e, c in cnt.items() if c == 1 for v in e]] = True
    bq0 = crossing_quads(P, Q); radius = 20.0
    for rnd in range(8):
        bq = crossing_quads(P, Q)
        if not len(bq): break
        centres = P[Q[bq]].mean(1)
        from scipy.spatial import cKDTree
        near = cKDTree(centres).query(P)[0] < radius
        mov = near & ~onb
        if sym: mov &= P[:, 0] >= -1e-9
        for _ in range(30):
            L = np.asarray(A @ P) / np.asarray(A.sum(1)) - P
            P[mov] += 0.5 * L[mov]
            if sym:
                mir = d['mirror']; neg = P[:, 0] < -1e-9; P[neg] = P[mir[neg]] * [-1, 1, 1]; P[np.abs(P0[:, 0]) < 1e-9, 0] = 0.0
        radius *= 1.3
    bq1 = crossing_quads(P, Q); mv = np.linalg.norm(P - P0, axis=1)
    rep[n] = dict(crossing_quads_before=len(bq0), after=len(bq1), moved_vertices=int((mv > 0.01).sum()), max_move_mm=round(float(mv.max()), 2))
    print(n, rep[n], flush=True)
    d['P0'] = P; np.savez(f'cage_{n}.npz', **d)
json.dump(rep, open('qa_fixlocal.json', 'w'), indent=1)
