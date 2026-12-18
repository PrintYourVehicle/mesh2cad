# Sections of one mesh only: meshsecs.py mesh.obj out.png "x:VAL:a0:a1:b0:b1" ...  (a/b ranges; equal aspect)
import sys, numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m = trimesh.load(sys.argv[1], process=False, force='mesh'); specs = sys.argv[3:]
n_ = len(specs); cols = min(n_, 4); rows = (n_ + cols - 1) // cols
fig, axs = plt.subplots(rows, cols, figsize=(7 * cols, 5.5 * rows)); axs = np.atleast_1d(axs).ravel()
for a, sp in zip(axs, specs):
    ax_, v, a0, a1, b0, b1 = sp.split(':'); v = float(v)
    n = {'x': [1, 0, 0], 'y': [0, 1, 0], 'z': [0, 0, 1]}[ax_]; ij = {'x': (1, 2), 'y': (0, 2), 'z': (0, 1)}[ax_]
    for e in trimesh.intersections.mesh_plane(m, n, np.array(n) * v): a.plot(e[:, ij[0]], e[:, ij[1]], 'k.-', lw=1.2, ms=3)
    a.set_xlim(float(a0), float(a1)); a.set_ylim(float(b0), float(b1)); a.set_aspect('equal'); a.grid(alpha=.3); a.set_title(sp)
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=50)
