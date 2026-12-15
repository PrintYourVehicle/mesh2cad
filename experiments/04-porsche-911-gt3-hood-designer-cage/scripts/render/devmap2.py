import numpy as np, trimesh, sys, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
d = np.load(sys.argv[1]); X = d['X']; m = trimesh.load('target_quads_nobadge.obj', process=False)
c = json.load(open(sys.argv[1].replace('.npz', '.json'))); P = np.array(c['P']); F = c['F']
dd = trimesh.proximity.closest_point(m, X)[1]
fig, ax = plt.subplots(1, 2, figsize=(22, 12))
for a, (xl, zl) in zip(ax, [((-720, 720), (680, 2180)), ((-480, 0), (1650, 2170))]):
    o = np.argsort(dd); sc = a.scatter(X[o, 0], X[o, 2], c=dd[o], s=2 if a is ax[0] else 8, cmap='turbo', vmin=0, vmax=float(sys.argv[3]) if len(sys.argv) > 3 else 2)
    a.add_collection(LineCollection([P[[q[t], q[(t + 1) % 4]]][:, [0, 2]] for q in F for t in range(4)], colors='k', linewidths=0.6))
    a.add_collection(LineCollection([P[e][:, [0, 2]] for e in c['crease']], colors='m', linewidths=2))
    a.set_xlim(*xl); a.set_ylim(*zl); a.set_aspect('equal')
plt.colorbar(sc, ax=ax[1], label='mm'); ax[0].set_title(f"{sys.argv[1]}: {len(F)} quads; p50 {np.median(dd):.2f} p99 {np.percentile(dd, 99):.2f} max {dd.max():.2f} mm")
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=50)
