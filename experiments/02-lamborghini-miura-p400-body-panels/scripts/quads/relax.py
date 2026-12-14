# Quad quality pass: tangential relaxation of interior vertices (not on sharp feature lines or boundaries),
# re-projected onto the panel skin every step. Improves near-degenerate quads without moving off the surface.
import sys, numpy as np, trimesh
from collections import Counter
import scipy.sparse as sp
def quality(P, Q):
    ang = []
    for k in range(4):
        a = P[Q[:, (k - 1) % 4]] - P[Q[:, k]]; b = P[Q[:, (k + 1) % 4]] - P[Q[:, k]]
        ang.append(np.degrees(np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-9), -1, 1))))
    return np.array(ang).min(0)
for n, kind in [('front_clam', 'sym'), ('cabin', 'sym'), ('rear_clam', 'sym'), ('tail_panel', 'sym'), ('door_L', 'one'), ('sill_covers', 'one')]:
    d = dict(np.load(f'cage_{n}.npz')); P = d['P0'].copy(); Q = d['Q']
    skin = trimesh.load(f'skin_{n}.obj', process=False)
    if kind == 'one':
        parts = skin.split(only_watertight=False); skin = max([p for p in parts if p.centroid[0] > 0], key=lambda p: p.area)
    q0 = quality(P, Q)
    m = trimesh.Trimesh(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False)
    # edges on sharp features: dihedral between the two quads > 35 deg
    qn = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]]); qn /= np.maximum(np.linalg.norm(qn, axis=1, keepdims=True), 1e-12)
    ef = {}
    for f, q in enumerate(Q):
        for k in range(4): ef.setdefault(tuple(sorted((q[k], q[(k + 1) % 4]))), []).append(f)
    fixed = np.zeros(len(P), bool)
    for e, fs in ef.items():
        if len(fs) == 1 or (qn[fs[0]] @ qn[fs[1]]) < np.cos(np.radians(35)): fixed[list(e)] = True
    if kind == 'sym': seam = np.abs(P[:, 0]) < 1e-9
    E = np.array(list(ef.keys()))
    A = sp.csr_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(len(P),) * 2)
    Avg = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for it in range(15):
        N = trimesh.Trimesh(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False).vertex_normals
        L = np.asarray(Avg @ P) - P; L -= (L * N).sum(1, keepdims=True) * N
        mv = ~fixed; P[mv] += 0.5 * L[mv]
        cp = trimesh.proximity.closest_point(skin, P[mv])[0]; P[mv] = cp
        if kind == 'sym': P[seam, 0] = 0.0
    q1 = quality(P, Q)
    d['P0'] = P; np.savez(f'cage_{n}.npz', **d)
    print(f'{n:12s} min angle {q0.min():.1f} -> {q1.min():.1f}; quads under 20 deg {(q0 < 20).sum()} -> {(q1 < 20).sum()}; under 45 deg {(q0 < 45).sum()} -> {(q1 < 45).sum()}  (fixed verts {fixed.sum()})')
