# Two-sided deviation between the fitted limit surface and the cleaned skin; also writes the cage as OBJ.
import sys, os, numpy as np, trimesh
sys.path.insert(0, '/home/claude/miura'); import cc
name = sys.argv[1]
d = np.load(f'cage_{name}.npz'); P = np.load(f'cage_{name}_P.npy'); Q = d['Q']
cc.FORCE_CORNERS = set(d['corners'].tolist()); cc.FORCE_SMOOTH_BND = set(d['smooth_bnd'].tolist())
M, Qk, Ck, _, _ = cc.build(len(P), Q, d['crease'].reshape(-1, 2), 3)
X = cc.limit_matrix(M.shape[0], Qk, Ck) @ (M @ P); T = np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]])
np.save(f'X_{name}.npy', X); np.save(f'T_{name}.npy', T); np.save(f'Qk_{name}.npy', Qk)
skin = trimesh.load(f'skin_{name}.obj', process=False)
if os.environ.get('SIDE') == '+':
    parts = skin.split(only_watertight=False); skin = max([p for p in parts if p.centroid[0] > 0], key=lambda p: p.area)
lim = trimesh.Trimesh(X, T, process=False)
init = trimesh.Trimesh(d['P0'], np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False)
cov = trimesh.proximity.closest_point(init, skin.vertices)[1] < 3
print(f'   skin vertices covered by the layout: {100*cov.mean():.1f}%')
skin = trimesh.Trimesh(skin.vertices, skin.faces[cov[skin.faces].all(1)], process=False)
d1 = trimesh.proximity.closest_point(lim, skin.vertices)[1]
d2 = trimesh.proximity.closest_point(skin, X[::3])[1]
nrm = lim.face_normals; ad = lim.face_adjacency; fold = (np.einsum('ij,ij->i', nrm[ad[:, 0]], nrm[ad[:, 1]]) < np.cos(np.radians(60))).sum()
from collections import Counter
cnt = Counter(map(tuple, np.sort(np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1)))
bv = set(v for e, k in cnt.items() if k == 1 for v in e); val = Counter(Q.ravel()); irr = sum(1 for v in val if v not in bv and val[v] != 4)
print(f'{name}: {len(Q)} quads, {irr} irregular | skin->surface rms {np.sqrt((d1**2).mean()):.2f} p99 {np.percentile(d1,99):.2f} max {d1.max():.2f} | surface->skin p99 {np.percentile(d2,99):.2f} max {d2.max():.2f} mm | sharp folds {fold}')
with open(f'cage_{name}.obj', 'w') as f:
    for p in P: f.write('v %.4f %.4f %.4f\n' % tuple(p))
    for q in Q: f.write('f %d %d %d %d\n' % tuple(q + 1))
