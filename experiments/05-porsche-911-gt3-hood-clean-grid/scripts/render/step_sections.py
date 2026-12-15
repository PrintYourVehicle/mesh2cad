# Cross sections through the step (rib at the rear, flat middle, inner wall at the front): game mesh vs exp 04 vs exp 05
import numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m = trimesh.load('target_quads_nobadge.obj', process=False, force='mesh')
S = {}
import os
for k, f in (('exp04', __import__('os').environ.get('EXP04_FIT', 'exp04_fit_gt.npz')), ('exp05', os.environ.get('FIT', 'fit5_final.npz'))):
    d = np.load(f); S[k] = trimesh.Trimesh(d['X'], d['Tk'], process=False)
zs = [1050, 1300, 1550, 1620, 1700, 1780, 1850, 1900, 1950, 2000]
fig, axs = plt.subplots(2, 5, figsize=(26, 9)); axs = axs.ravel()
for a, z in zip(axs, zs):
    for name, mm, st in (('game mesh', m, dict(color='0.6', lw=5)), ('exp04', S['exp04'], dict(color='tab:red', lw=1.3, ls='--')), ('exp05', S['exp05'], dict(color='tab:blue', lw=1.5))):
        L = trimesh.intersections.mesh_plane(mm, [0, 0, 1], [0, 0, z])
        for i, e in enumerate(L): a.plot(e[:, 0], e[:, 1], label=name if i == 0 else None, **st)
    sel = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z]).reshape(-1, 3); sel = sel[(sel[:, 0] > -200) & (sel[:, 0] < -70)]
    a.set_xlim(-200, -70); a.set_ylim(sel[:, 1].min() - 4, sel[:, 1].max() + 4); a.set_title(f'z = {z}'); a.grid(alpha=.4)
axs[0].legend()
plt.suptitle('Step along the hood: higher on the OUTER side at the rear (rib), level in the middle, higher on the INNER side at the front (scoop wall)')
plt.tight_layout(); plt.savefig(os.environ.get('OUT', 'step_sections.png'), dpi=55)
