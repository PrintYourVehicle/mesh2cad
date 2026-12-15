import numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m = trimesh.load('target_quads_nobadge.obj', process=False, force='mesh')
fig, ax = plt.subplots(2, 1, figsize=(16, 12))
zs = [1050, 1200, 1400, 1600, 1750, 1850, 1950, 2050, 2120]
for i, z in enumerate(zs):
    L = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z])
    for j, e in enumerate(L): ax[0].plot(e[:, 0], e[:, 1], lw=1.2, color=plt.cm.viridis(i / len(zs)), label=f'z={z}' if j == 0 else None)
ax[0].legend(); ax[0].set_aspect(2); ax[0].set_title('cross sections (y vs x), vertical x2'); ax[0].grid()
for i, x in enumerate([0, 60, 110, 135, 160, 250, 350, 450, 550]):
    L = trimesh.intersections.mesh_plane(m, [1, 0, 0], [x, 0, 0])
    for j, e in enumerate(L): ax[1].plot(e[:, 2], e[:, 1], lw=1.2, color=plt.cm.plasma(i / 9), label=f'x={x}' if j == 0 else None)
ax[1].legend(); ax[1].set_aspect(2); ax[1].set_title('long sections (y vs z), vertical x2'); ax[1].grid()
plt.tight_layout(); plt.savefig('v8_sec.png', dpi=65)
print(m.bounds)
