# Sections of a target mesh vs a fitted limit surface: secs.py fit_limit.npz target.obj out.png "x:0:y1:y2:z1:z2" ...
import sys, numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = np.load(sys.argv[1]); S = trimesh.Trimesh(d['X'], d['Tk'] if 'Tk' in d else d['Tri'], process=False)
m = trimesh.load(sys.argv[2], process=False, force='mesh'); specs = sys.argv[4:]
fig, axs = plt.subplots(1, len(specs), figsize=(7 * len(specs), 6)); axs = np.atleast_1d(axs)
for a, sp in zip(axs, specs):
    ax_, v, a0, a1, b0, b1 = sp.split(':'); v = float(v)
    n = {'x': [1, 0, 0], 'y': [0, 1, 0], 'z': [0, 0, 1]}[ax_]; ij = {'x': (1, 2), 'y': (0, 2), 'z': (0, 1)}[ax_]
    for mm, col, w in ((m, '0.6', 5), (S, 'tab:blue', 1.4)):
        for e in trimesh.intersections.mesh_plane(mm, n, np.array(n) * v): a.plot(e[:, ij[0]], e[:, ij[1]], color=col, lw=w)
    a.set_xlim(float(a0), float(a1)); a.set_ylim(float(b0), float(b1)); a.set_aspect('equal'); a.grid(alpha=.3); a.set_title(sp + '  (grey mesh, blue fit)')
plt.tight_layout(); plt.savefig(sys.argv[3], dpi=55)
