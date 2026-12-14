# Cross-section plots: python3 sections.py out.png axis(x|y|z) v1,v2,... file1[:label] file2 ...
import sys, numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out, ax_, vals, files = sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3].split(',')], sys.argv[4:]
ai = 'xyz'.index(ax_); other = [i for i in range(3) if i != ai]
cols = ['#222222', '#e8453c', '#2f7de1', '#2aa84a']
meshes = []
for f in files:
    p, _, lab = f.partition(':')
    if p.endswith('.npz'):
        X = np.load(p.replace('.npz', '_X.npy')); T = np.load(p.replace('.npz', '_T.npy')); m = trimesh.Trimesh(X, T, process=False)
    else: m = trimesh.load(p, process=False)
    meshes.append((m, lab or p))
fig, axs = plt.subplots(1, len(vals), figsize=(5 * len(vals), 5.5))
axs = np.atleast_1d(axs)
for a, v in zip(axs, vals):
    for k, (m, lab) in enumerate(meshes):
        n = np.zeros(3); n[ai] = 1; o = np.zeros(3); o[ai] = v
        try: segs = trimesh.intersections.mesh_plane(m, n, o)
        except Exception: segs = []
        if len(segs): a.plot(segs[:, :, other[0]].T, segs[:, :, other[1]].T, color=cols[k], lw=1.6 if k == 0 else 1.1)
        a.plot([], [], color=cols[k], label=lab)
    a.set_aspect('equal'); a.set_title(f'{ax_} = {v:.0f} mm'); a.grid(alpha=.3); a.set_xlabel('xyz'[other[0]]); a.set_ylabel('xyz'[other[1]])
axs[0].legend(fontsize=8)
plt.tight_layout(); plt.savefig(out, dpi=80)
