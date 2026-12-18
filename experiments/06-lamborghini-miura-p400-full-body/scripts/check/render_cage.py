#!/usr/bin/env python3
"""Shaded limit surface with the fitted cage's edges (blue) and creases (magenta) drawn over it, from several views.
Only edges of cage faces turned toward the camera are drawn, so the back of the panel does not clutter the picture.
usage: render_cage.py fit.json fit_limit.npz out.png "dx,dy,dz;..." [title]"""
import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, '/home/claude/v9/cabin_work'); import view3d
c = json.load(open(sys.argv[1])); P = np.array(c['P']); F = c['F']; d = np.load(sys.argv[2]); X, T = d['X'], d['Tri']
views = [np.array(v.split(','), float) for v in sys.argv[4].split(';')]; title = sys.argv[5] if len(sys.argv) > 5 else ''
cr = set(tuple(sorted(e)) for e in c['crease'])
def fnorm(q):
    q = P[q]; n = np.cross(q[2] - q[0], q[3 % len(q)] - q[1]); return n / (np.linalg.norm(n) + 1e-12)
fig, axs = plt.subplots(1, len(views), figsize=(9 * len(views), 8)); axs = np.atleast_1d(axs)
for ax, v in zip(axs, views):
    dd = v / np.linalg.norm(v); blue, mag = [], []
    for q in F:
        if fnorm(q) @ dd > 0.05: continue           # the camera looks along +dd; keep faces whose normal points back at it
        for a, b in zip(q, q[1:] + q[:1]):
            (mag if tuple(sorted((a, b))) in cr else blue).append(P[[a, b]])
    view3d.draw(ax, X, T, dd, lines=[(np.array(blue), (0.1, 0.25, 0.85, 0.8), 0.7), (np.array(mag), (0.85, 0.1, 0.6, 1), 1.6)] if blue else [],
                center=X.mean(0), title=f'{title}  view {v.tolist()}')
plt.tight_layout(); plt.savefig(sys.argv[3], dpi=60)
