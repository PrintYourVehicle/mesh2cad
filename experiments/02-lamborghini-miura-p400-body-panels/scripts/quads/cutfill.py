# Iterate: delete crossing quads (+ mirror twins); any small hole this opens (<=12 boundary verts) is refilled with
# quads around a centre vertex placed at the hole's mean (no projection), winding matched to the neighbours.
import sys, numpy as np, trimesh, bpy
from collections import Counter
sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops
exec(open('/home/claude/miura/fix_local.py').read().split("rep = {}")[0])
n = sys.argv[1]; d = dict(np.load(f'cage_{n}.npz')); P = d['P0'].copy(); Q = d['Q'].copy(); mir = d['mirror'].copy()
sym = n in ('front_clam', 'cabin', 'rear_clam', 'tail_panel')
loops0 = len(boundary_loops(trimesh.Trimesh(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False)))
for rnd in range(6):
    bq = crossing_quads(P, Q)
    print('round', rnd, 'crossing quads', len(bq))
    if not len(bq): break
    kill = np.zeros(len(Q), bool); kill[bq] = True
    if sym:
        key = {tuple(sorted(q)): i for i, q in enumerate(Q)}
        for i in bq:
            j = key.get(tuple(sorted(mir[Q[i]])))
            if j is not None: kill[j] = True
    Q = Q[~kill]
    m = trimesh.Trimesh(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False)
    de = set((q[k], q[(k + 1) % 4]) for q in Q for k in range(4))
    for l in boundary_loops(m):
        if len(l) > 12 or len(l) % 2: continue
        c = len(P); P = np.vstack([P, P[l].mean(0)]); mir = np.r_[mir, c]
        k = len(l) // 2
        new = np.array([[l[2 * i], l[2 * i + 1], l[(2 * i + 2) % len(l)], c] for i in range(k)])
        if any((q[j], q[(j + 1) % 4]) in de for q in new for j in range(4)): new = new[:, ::-1]
        Q = np.vstack([Q, new])
    if sym:   # re-pair new centre vertices with their mirror twins
        new_ids = np.where(mir == np.arange(len(mir)))[0]; new_ids = new_ids[np.abs(P[new_ids, 0]) > 1e-6]
        for i in new_ids:
            j = new_ids[np.argmin(np.linalg.norm(P[new_ids] - P[i] * [-1, 1, 1], axis=1))]; mir[i] = j
used = np.unique(Q); r = -np.ones(len(P), int); r[used] = np.arange(len(used))
P, Q, mir = P[used], r[Q], r[mir[used]]
m = trimesh.Trimesh(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False)
ec = Counter(tuple(sorted((q[k], q[(k + 1) % 4]))) for q in Q for k in range(4))
print(n, 'final crossing', len(crossing_quads(P, Q)), 'loops', loops0, '->', len(boundary_loops(m)), 'winding ok', m.is_winding_consistent,
      'nonmanifold', sum(c > 2 for c in ec.values()), 'mirror ok', bool((mir[mir] == np.arange(len(P))).all()) if sym else '-')
d['P0'], d['Q'], d['mirror'] = P, Q, mir
d['smooth_bnd'] = np.zeros(0, int)
np.savez(f'cage_{n}.npz', **d)
