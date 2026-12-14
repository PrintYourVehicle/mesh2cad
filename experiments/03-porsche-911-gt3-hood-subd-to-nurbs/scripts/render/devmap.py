import numpy as np, trimesh, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = np.load(sys.argv[1]); X = d['X']; m = trimesh.load(__import__('os').environ.get('TARGET','hood_skin.obj'), process=False)
dd = trimesh.proximity.closest_point(m, X)[1]
fig, ax = plt.subplots(1, 2, figsize=(20, 11))
for a, (xl, zl) in zip(ax, [((-720, 720), (420, 2180)), ((-480, -60), (1700, 2160))]):
    o = np.argsort(dd); sc = a.scatter(X[o, 0], X[o, 2], c=dd[o], s=2 if a is ax[0] else 6, cmap='turbo', vmin=0, vmax=2)
    a.set_xlim(*xl); a.set_ylim(*zl); a.set_aspect('equal')
plt.colorbar(sc, ax=ax[1], label='limit surface to mesh (mm)'); ax[0].set_title(sys.argv[1])
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=55)
print('p50 %.2f p95 %.2f p99 %.2f max %.2f' % tuple(np.percentile(dd, [50, 95, 99, 100])))
