# Experiment 04's cage (top view, left half) with its layout mistakes marked, next to experiment 05's cage
import json, collections, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
fig, axs = plt.subplots(1, 2, figsize=(24, 15))
for a, f, title in ((axs[0], __import__('os').environ.get('EXP04_CAGE', 'exp04_fit_gt.json'), 'experiment 04 (126 quads)'), (axs[1], 'fit5_final.json', 'experiment 05 (164 quads)')):
    c = json.load(open(f)); P = np.array(c['P']); F = c['F']
    E = collections.Counter(tuple(sorted((q[t], q[(t + 1) % 4]))) for q in F for t in range(4))
    val = collections.Counter(); bnd = set()
    for (x, y), n in E.items():
        val[x] += 1; val[y] += 1
        if n == 1: bnd |= {x, y}
    crv = set(v for e in c['crease'] for v in e); crs = set(tuple(sorted(e)) for e in c['crease'])
    nbad = 0
    for q in F:
        Q = P[q]
        if Q[:, 0].max() > 5: continue
        ang = []
        for k in range(4):
            u = Q[(k - 1) % 4] - Q[k]; w = Q[(k + 1) % 4] - Q[k]; ang.append(np.degrees(np.arccos(np.clip(u @ w / np.linalg.norm(u) / np.linalg.norm(w), -1, 1))))
        if min(ang) < 30: a.add_patch(Polygon(Q[:, [0, 2]], color='orange', alpha=0.6)); nbad += 1
    for e in E:
        s = P[list(e)]
        if s[:, 0].max() > 5: continue
        a.plot(s[:, 0], s[:, 2], '-', color='m' if e in crs else 'k', lw=2.4 if e in crs else 0.8)
    poles = [v for v in val if v not in bnd and val[v] != 4 and P[v, 0] < 5]
    a.plot(P[poles, 0], P[poles, 2], 'o', ms=16, mfc='none', mec='red', mew=3)
    a.set_title(f'{title}: poles (red circles) {len(poles)} on this half, all on creases: {all(v in crv for v in poles)} | quads with an angle under 30 deg (orange): {nbad}', fontsize=13)
    a.set_xlim(-560, 20); a.set_ylim(1500, 2170); a.set_aspect('equal'); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig('07_layout_exp04_vs_exp05.png', dpi=45)
