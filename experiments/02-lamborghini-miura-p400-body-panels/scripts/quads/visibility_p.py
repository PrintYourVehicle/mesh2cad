# Which triangles of a panel can be seen from outside the car? (rays over the front hemisphere of each face)
import sys, numpy as np, trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
occ = trimesh.load('occluders_panels.ply', process=False); R = RayMeshIntersector(occ)
rng = np.random.default_rng(0)
def hemi(n, k):
    d = rng.normal(size=(len(n), k, 3)); d /= np.linalg.norm(d, axis=2, keepdims=True)
    dp = (d * n[:, None, :]).sum(2); d[dp < 0] *= -1
    return d
for name in sys.argv[1:]:
    m = trimesh.load(f'raw_{name}.obj', process=False)
    c = m.triangles_center; n = m.face_normals; K = 48
    D = hemi(n, K); O = np.repeat(c + 1.0 * n, K, axis=0); D = D.reshape(-1, 3)
    hit = R.intersects_any(O, D).reshape(-1, K)
    esc = (~hit).sum(1)
    vis = esc >= 2
    np.save(f'visp_{name}.npy', esc)
    a = m.area_faces
    print(f'{name:12s} faces {len(m.faces):6d}  visible {vis.sum():6d} ({100*a[vis].sum()/a.sum():.0f}% of area)')
