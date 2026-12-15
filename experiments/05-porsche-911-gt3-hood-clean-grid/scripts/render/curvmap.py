# Top-view map of the limit surface's curvature (mean curvature sign, clipped) with the cage drawn on top
import sys, os, json, numpy as np, igl, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.tri as mtri
items = [x.split('=') for x in sys.argv[2:]]
fig, ax = plt.subplots(1, len(items), figsize=(9 * len(items), 13))
for a, (nm, npz, cj) in zip(np.atleast_1d(ax), items):
    d = np.load(npz); V, F = d['X'], d['Tk']
    F3 = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F
    H = igl.principal_curvature(V, F3, radius=5)[2:4]; Hm = (H[0] + H[1]) / 2
    n = trimesh.Trimesh(V, F3, process=False).vertex_normals; Hm = Hm * np.sign(n[:, 1])
    sel = V[:, 0] < 5
    T = mtri.Triangulation(V[:, 0], V[:, 2], F3[np.all(sel[F3], 1)])
    s = 0.004
    a.tripcolor(T, np.clip(Hm, -s, s), cmap='RdBu_r', vmin=-s, vmax=s, shading='gouraud')
    c = json.load(open(cj)); P = np.array(c['P'])
    for q in c['F']:
        Q = P[q + [q[0]]]
        if Q[:, 0].max() < 5: a.plot(Q[:, 0], Q[:, 2], 'k-', lw=0.6)
    a.set_xlim(-560, 10); a.set_ylim(1350, 2160); a.set_aspect('equal'); a.set_title(nm + ': mean curvature (red/blue = opposite signs), cage in black')
plt.tight_layout(); plt.savefig('curvmap.png', dpi=45)
