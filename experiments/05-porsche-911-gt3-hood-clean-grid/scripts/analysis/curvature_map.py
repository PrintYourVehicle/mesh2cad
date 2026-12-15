import numpy as np, trimesh, igl, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.tri as mtri
m = trimesh.load('target_quads_nobadge.obj', process=False)
if not isinstance(m, trimesh.Trimesh): m = m.dump(concatenate=True)
m = trimesh.Trimesh(m.vertices, m.faces, process=True)
# denser: subdivide for smoother curvature
V, F = m.vertices, m.faces
for _ in range(2): V, F = trimesh.remesh.subdivide(V, F)
mm = trimesh.Trimesh(V, F); mm = trimesh.smoothing.filter_taubin(mm, iterations=10)
V, F = np.asarray(mm.vertices), np.asarray(mm.faces)
pd1, pd2, k1, k2 = igl.principal_curvature(V, F, radius=8)[:4]
N = mm.vertex_normals
# normal curvature along a direction d (projected onto the tangent plane): k = k1 cos^2 + k2 sin^2
def kdir(d):
    d = d - (N @ d)[:, None] * N; d /= np.linalg.norm(d, axis=1)[:, None]
    c = np.sum(d * pd1, 1); return k1 * c**2 + k2 * (1 - c**2)
up = np.sign(N[:, 1])[:, None]   # sign so convex (bulging up) is positive
kx = -kdir(np.array([1., 0, 0])) * up[:, 0]; kz = -kdir(np.array([0., 0, 1])) * up[:, 0]
np.savez('curv.npz', V=V, F=F, kx=kx, kz=kz, K=k1 * k2)
fig, ax = plt.subplots(1, 3, figsize=(18, 9))
T = mtri.Triangulation(V[:, 0], V[:, 2], F)
for a, k, t in ((ax[0], kx, 'across (x) curvature'), (ax[1], kz, 'along (z) curvature'), (ax[2], np.sign(k1 * k2) * np.sqrt(np.abs(k1 * k2)), 'Gaussian (sign·sqrt)')):
    s = np.percentile(np.abs(k), 90)
    im = a.tripcolor(T, np.clip(k, -s, s), cmap='RdBu_r', vmin=-s, vmax=s, shading='gouraud'); a.set_aspect('equal'); a.set_title(t + '  red=convex, blue=concave')
    a.tricontour(T, k, levels=[0], colors='k', linewidths=0.6)
plt.tight_layout(); plt.savefig('curv.png', dpi=70)
