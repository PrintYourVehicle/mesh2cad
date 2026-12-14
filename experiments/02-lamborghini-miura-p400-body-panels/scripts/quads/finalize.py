# Final per-part QA + snap: project quad vertices onto the panel skin, keep the centre seam on x=0, report all gates.
import sys, json, numpy as np, trimesh
from collections import Counter
sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops
PARTS = {'front_clam': 'sym', 'cabin': 'sym', 'rear_clam': 'sym', 'tail_panel': 'sym', 'door_L': 'one', 'sill_covers': 'one'}
rep = {}
for n, kind in PARTS.items():
    d = dict(np.load(f'cage_{n}.npz')); P = d['P0'].copy(); Q = d['Q']
    skin = trimesh.load(f'skin_{n}.obj', process=False)
    if kind == 'one':
        parts = skin.split(only_watertight=False); skin = max([p for p in parts if p.centroid[0] > 0], key=lambda p: p.area)
    seam = np.abs(P[:, 0]) < 1e-9 if kind == 'sym' else np.zeros(len(P), bool)
    cp, dist, _ = trimesh.proximity.closest_point(skin, P)
    mv = dist < 3.0; P[mv] = cp[mv]; P[seam, 0] = 0.0
    if kind == 'sym':     # the +x half is the master; the -x half is its exact mirror image
        mir = d['mirror']; assert (mir[mir] == np.arange(len(P))).all(), 'mirror map broken'
        neg = P[:, 0] < 0; P[neg] = P[mir[neg]] * [-1, 1, 1]; P[seam, 0] = 0.0
    d['P0'] = P; np.savez(f'cage_{n}.npz', **d)
    qm = trimesh.Trimesh(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False)
    smp = trimesh.sample.sample_surface_even(skin, 30000)[0]
    d1 = trimesh.proximity.closest_point(qm, smp)[1]; d2 = trimesh.proximity.closest_point(skin, qm.sample(30000))[1]
    ec = Counter(map(tuple, np.sort(np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1)))
    bv = set(v for e, k in ec.items() if k == 1 for v in e); val = Counter(Q.ravel())
    irr = sum(1 for v in val if v not in bv and val[v] != 4)
    ang = []
    for k in range(4):
        a = P[Q[:, (k - 1) % 4]] - P[Q[:, k]]; b = P[Q[:, (k + 1) % 4]] - P[Q[:, k]]
        ang.append(np.degrees(np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-9), -1, 1))))
    ang = np.array(ang).min(0)
    fn = qm.face_normals; ad = qm.face_adjacency; flip = int(((fn[ad[:, 0]] * fn[ad[:, 1]]).sum(1) < -0.5).sum())
    E = np.array(list(ec.keys())); L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
    sym = None
    if kind == 'sym':
        Pm = P.copy(); Pm[:, 0] *= -1; from scipy.spatial import cKDTree; sym = float(cKDTree(P).query(Pm)[0].max())
    r = dict(quads=len(Q), irregular=irr, nonmanifold_edges=int(sum(1 for k in ec.values() if k > 2)), holes_in_quads=len(boundary_loops(qm)),
             holes_in_skin=len(boundary_loops(skin)), edge_median_mm=round(float(np.median(L)), 1),
             min_quad_angle=round(float(ang.min()), 1), quads_below_20deg=int((ang < 20).sum()), folded_pairs=flip,
             skin_to_quads_p95=round(float(np.percentile(d1, 95)), 2), skin_to_quads_p99=round(float(np.percentile(d1, 99)), 2), skin_to_quads_max=round(float(d1.max()), 1),
             uncovered_pct=round(float((d1 > 3).mean() * 100), 2), quads_to_skin_p99=round(float(np.percentile(d2, 99)), 2), quads_to_skin_max=round(float(d2.max()), 1),
             mirror_error_max_mm=sym)
    rep[n] = r; print(n.ljust(12), r)
json.dump(rep, open('qa_quads.json', 'w'), indent=1)
