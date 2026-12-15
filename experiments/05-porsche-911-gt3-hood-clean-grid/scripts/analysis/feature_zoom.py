import json, numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m = trimesh.load('target_quads_nobadge.obj', process=False, force='mesh')
cv = json.load(open('hood_curves.json'))
fig, a = plt.subplots(figsize=(16, 13))
E = m.edges_unique; V = m.vertices
seg = V[E][:, :, [0, 2]]; keep = (seg[:, :, 0].max(1) < 0) & (seg[:, :, 1].min(1) > 1650)
from matplotlib.collections import LineCollection
a.add_collection(LineCollection(seg[keep], colors='0.75', lw=0.5))
for i, x in enumerate(cv):
    r = np.array(x['raw'])
    if r[:, 0].max() > 30 or r[:, 2].max() < 1650: continue
    a.plot(r[:, 0], r[:, 2], '.-', lw=1.5, ms=3, color={'boundary': 'k', 'sharp': 'm', 'crease': 'g', 'soft': 'orange'}[x['kind']])
    mm = r[len(r) // 3]; a.text(mm[0] + 3, mm[2], str(i), fontsize=13, weight='bold')
a.set_xlim(-520, 10); a.set_ylim(1650, 2160); a.set_aspect('equal'); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig('v8_zoom.png', dpi=55)
