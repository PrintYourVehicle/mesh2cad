# Sections through the 3 mm SubD solid (limit surface of the closed cage) with the game mesh's outer surface
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'fit'))
import sys, json, numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, '.'); import cc, ccpoly
c = json.load(open(sys.argv[1])); P = np.array(c['P']); F = c['F']
class _All:
    def __contains__(self, x): return True
cc.FORCE_SMOOTH_BND = _All(); cc.FORCE_CORNERS = set(c['corners'])
cs = [np.inf if x >= 10 else x for x in c['crease_s']]
S0, Q1, C1, _ = ccpoly.step(len(P), F, c['crease'], vcorner=c['corners'], csharp=cs)
M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, 3, csharp=ccpoly.OUT[0], corig=ccpoly.OUT[1])
X = (cc.limit_matrix(M.shape[0], Qk, Ck) @ M @ S0) @ P
S = trimesh.Trimesh(X, np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]]), process=False)
t = trimesh.load('target_quads_nobadge.obj', process=False, force='mesh')
cuts = [('z', 1200, (-200, -90)), ('z', 1700, (-200, -60)), ('z', 1950, (-450, -60)), ('x', -250, (1960, 2160)), ('x', -112, (1960, 2160))]
fig, axs = plt.subplots(1, len(cuts), figsize=(7 * len(cuts), 6))
for a, (ax_, v, lim) in zip(axs, cuts):
    n = [0, 0, 1] if ax_ == 'z' else [1, 0, 0]; o = [0, 0, v] if ax_ == 'z' else [v, 0, 0]; k = 0 if ax_ == 'z' else 2
    for m, col, w, lab in ((t, '0.6', 4, 'game mesh (outer)'), (S, 'tab:blue', 1.4, '3 mm SubD solid')):
        for i, e in enumerate(trimesh.intersections.mesh_plane(m, n, o)):
            a.plot(e[:, k], e[:, 1], color=col, lw=w, label=lab if i == 0 else None)
    seg = trimesh.intersections.mesh_plane(S, n, o).reshape(-1, 3); seg = seg[(seg[:, k] > lim[0]) & (seg[:, k] < lim[1])]
    a.set_xlim(*lim); a.set_ylim(seg[:, 1].min() - 3, seg[:, 1].max() + 3); a.set_aspect('equal'); a.grid(alpha=.3)
    a.set_title(f'{ax_} = {v}  ' + {1200: '(rib)', 1700: '(flip zone)', 1950: '(scoop walls)', -250: '(vent front lip)', -112: '(vent inner corner)'}[v])
axs[0].legend(loc='lower left')
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=55)
