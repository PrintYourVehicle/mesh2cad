import numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m = trimesh.load('target_quads_nobadge.obj', process=False, force='mesh')
zs = [1050, 1250, 1450, 1550, 1620, 1680, 1740, 1800, 1850, 1900, 1950, 2000]
fig, axs = plt.subplots(3, 4, figsize=(20, 12)); axs = axs.ravel()
for a, z in zip(axs, zs):
    L = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z])
    seg = L.reshape(-1, 3)
    s = seg[(seg[:, 0] < -40) & (seg[:, 0] > -480)]
    # remove the global crown with a line fit at x in [-260,-200] and [-100,-60]
    a.plot(L[:, :, 0].T, L[:, :, 1].T, 'b-', lw=1.5)
    sel = seg[(seg[:, 0] > -480) & (seg[:, 0] < -40)]
    if len(sel): a.set_ylim(sel[:, 1].min() - 5, sel[:, 1].max() + 5)
    a.set_xlim(-480, -40); a.set_title(f'z={z}'); a.grid(alpha=.4)
plt.tight_layout(); plt.savefig('v8_step.png', dpi=55)
