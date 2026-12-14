# 3 mm shell per panel, all quads: outer skin = the clean quad panel, inner skin grown inward by 3 mm (even thickness
# at folds, relaxed where the offset would fold over), plus quad side walls on every open edge.
import sys, numpy as np, trimesh, json
from collections import Counter
import scipy.sparse as sp
T_MM = 3.0
def vertex_normals(P, Q):
    m = trimesh.Trimesh(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False); return m.vertex_normals.copy(), m
rep = {}
for n in ['front_clam', 'cabin', 'rear_clam', 'tail_panel', 'door_L', 'sill_covers']:
    d = np.load(f'cage_{n}.npz'); P = d['P0']; Q = d['Q'].copy()
    skin = trimesh.load(f'skin_{n}.obj', process=False)
    N, m = vertex_normals(P, Q)
    _, _, tid = trimesh.proximity.closest_point(skin, P[::5])
    agree = ((skin.face_normals[tid] * N[::5]).sum(1) > 0).mean()
    if agree < 0.5: Q = Q[:, ::-1]; N, m = vertex_normals(P, Q)
    # even thickness: divide by the cosine between the vertex normal and its faces' normals (capped)
    fn = m.face_normals; vf = m.vertex_faces
    cosmin = np.ones(len(P))
    for i in range(len(P)):
        f = vf[i][vf[i] >= 0]
        if len(f): cosmin[i] = max(0.5, (fn[f] @ N[i]).min())
    # never grow into the panel's own opposite sheet (thin lips / fins): cap at 45% of the gap behind each vertex
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    R = RayMeshIntersector(m); loc, ri, _ = R.intersects_location(P - 0.05 * N, -N, multiple_hits=False)
    gap = np.full(len(P), np.inf); gap[ri] = np.linalg.norm(loc - P[ri], axis=1)
    tloc = np.minimum(T_MM / cosmin, 0.45 * gap)
    D = -tloc[:, None] * N
    E = np.unique(np.sort(np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0)
    A = sp.csr_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(len(P),) * 2)
    Avg = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    T = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    def cr(X): return np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])
    co = cr(P); ok = np.linalg.norm(co, axis=1) > 1e-6; fo = co / np.maximum(np.linalg.norm(co, axis=1, keepdims=True), 1e-12)
    for it in range(300):
        Y = P + D; ci = cr(Y); bad = ok & ((ci * fo).sum(1) < 0.2 * np.linalg.norm(ci, axis=1))
        if not bad.any(): break
        v = np.unique(T[bad]); v = np.unique(np.r_[v, A[v].indices])
        Ds = np.asarray(Avg @ D); D[v] = Ds[v]
        dn = -(D[v] * N[v]).sum(1); D[v] += np.maximum(0, np.minimum(T_MM, tloc[v]) - dn)[:, None] * (-N[v])
    Y = P + D
    if 'mirror' in d.files and n in ('front_clam', 'cabin', 'rear_clam', 'tail_panel'):
        mir = d['mirror']; neg = P[:, 0] < -1e-9; Y[neg] = Y[mir[neg]] * [-1, 1, 1]
        seam = np.abs(P[:, 0]) < 1e-9; Y[seam, 0] = 0.0
    nP = len(P)
    ec = Counter(tuple(sorted((q[k], q[(k + 1) % 4]))) for q in Q for k in range(4))
    walls = [[q[(k + 1) % 4], q[k], q[k] + nP, q[(k + 1) % 4] + nP] for q in Q for k in range(4) if ec[tuple(sorted((q[k], q[(k + 1) % 4])))] == 1]
    PS = np.vstack([P, Y]); QS = np.vstack([Q, Q[:, ::-1] + nP, np.array(walls)])
    sm = trimesh.Trimesh(PS, np.vstack([QS[:, [0, 1, 2]], QS[:, [0, 2, 3]]]), process=False)
    wall = trimesh.proximity.closest_point(m, Y[::3])[1]
    r = dict(quads=len(QS), watertight=bool(sm.is_watertight), winding_ok=bool(sm.is_winding_consistent), volume_cm3=round(float(abs(sm.volume)) / 1e3, 1),
             expected_cm3=round(float(m.area * T_MM) / 1e3, 1), wall_p1=round(float(np.percentile(wall, 1)), 2), wall_median=round(float(np.median(wall)), 2),
             still_folded_faces=int(bad.sum()), relax_iterations=it, thinner_than_3mm_pct=round(float((tloc < 2.9).mean() * 100), 2), thinnest_mm=round(float(tloc.min()), 2))
    rep[n] = r; print(n.ljust(12), r)
    np.savez(f'shell_{n}.npz', P0=PS, Q=QS)
json.dump(rep, open('qa_shell.json', 'w'), indent=1)
