import json, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
d = json.load(open(sys.argv[1])); P = np.array(d['P']); F = d['F']; out = sys.argv[2]
fig, ax = plt.subplots(1, 2, figsize=(20, 11))
for a, (xl, zl) in zip(ax, [((-720, 720), (420, 2180)), ((-480, -60), (1700, 2160))]):
    polys = [P[f][:, [0, 2]] for f in F]
    col = ['#f4a3a3' if len(f) == 3 else ('#cfe3f7' if len(f) == 4 else '#f7e08a') for f in F]
    a.add_collection(PolyCollection(polys, facecolors=col, edgecolors='k', linewidths=0.4))
    a.set_xlim(*xl); a.set_ylim(*zl); a.set_aspect('equal')
ax[0].set_title(f'{sys.argv[1]}: blue quads, red triangles, yellow n-gons (top view)'); ax[1].set_title('left vent close-up')
plt.tight_layout(); plt.savefig(out, dpi=60)
