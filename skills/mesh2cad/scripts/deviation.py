"""mesh2cad / deviation.py: how far the CAD is from the source mesh, both ways.

Usage:
    python deviation.py SOURCE_MESH CAD_TESSELLATION.stl [--align-bbox | --shift dx dy dz] [--samples 200000] [--png map.png]

The CAD tessellation is an STL exported from the CAD (SolidCraft file.export_stl with chord 0.01-0.02 mm, or your own tessellation).
Reports:
  * source vertices -> CAD   : the honest accuracy number (vertices are the only true data in a game mesh)
  * dense source samples -> CAD : also includes the mesh's own facet (chord) error, so it reads a little high on curved panels
  * CAD samples -> source     : catches CAD that bulges away from, or overshoots, the mesh (for example past the outline)
Needs: numpy, trimesh, open3d (fast exact point-to-triangle distance).
"""
import argparse, json
import numpy as np, trimesh, open3d as o3d

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('cad')
ap.add_argument('--samples', type=int, default=200000); ap.add_argument('--png')
ap.add_argument('--align-bbox', action='store_true', help='translate the source so its bounding-box centre matches the CAD (CAD importers often re-place an OBJ)')
ap.add_argument('--shift', type=float, nargs=3, help='explicit translation added to the source')
a = ap.parse_args()
def scene(m):
    t = o3d.t.geometry.TriangleMesh(); t.vertex.positions = o3d.core.Tensor(np.asarray(m.vertices, np.float32))
    t.triangle.indices = o3d.core.Tensor(np.asarray(m.faces, np.int32)); s = o3d.t.geometry.RaycastingScene(); s.add_triangles(t); return s
def stats(d):
    return dict(n=int(len(d)), rms=round(float(np.sqrt((d ** 2).mean())), 4), mean=round(float(d.mean()), 4), p95=round(float(np.percentile(d, 95)), 4),
                p99=round(float(np.percentile(d, 99)), 4), max=round(float(d.max()), 4),
                within_0p1=round(float((d < 0.1).mean()), 4), within_0p5=round(float((d < 0.5).mean()), 4), within_1=round(float((d < 1).mean()), 4))
src = trimesh.load(a.src, force='mesh', process=True); src.merge_vertices(merge_tex=True, merge_norm=True)   # weld UV/normal seams
cad = trimesh.load(a.cad, force='mesh')
if a.shift: src.apply_translation(a.shift)
if a.align_bbox:
    t = cad.bounds.mean(0) - src.bounds.mean(0); src.apply_translation(t); print('aligned source by', t.round(4).tolist())
S_cad, S_src = scene(cad), scene(src)
dist = lambda s, P: s.compute_distance(o3d.core.Tensor(np.asarray(P, np.float32))).numpy()
R = {}
R['src_vertices_to_cad'] = stats(dist(S_cad, src.vertices))
ps, _ = trimesh.sample.sample_surface_even(src, a.samples); R['src_samples_to_cad'] = stats(dist(S_cad, ps))
pc, _ = trimesh.sample.sample_surface_even(cad, a.samples); R['cad_samples_to_src'] = stats(dist(S_src, pc))
print(json.dumps(R, indent=1))
if a.png:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    d = dist(S_cad, ps); n = np.abs(src.face_normals.mean(0)); k = np.argsort(n)[:2]   # plot in the two least-normal axes
    fig, ax = plt.subplots(figsize=(12, 7)); sc = ax.scatter(ps[:, k[0]], ps[:, k[1]], c=d, s=1, cmap='magma_r', vmin=0, vmax=0.5)
    plt.colorbar(sc, label='|deviation| mm (clipped 0.5)'); ax.set_aspect('equal')
    ax.set_title('source samples -> CAD: RMS %.3f, p99 %.3f, max %.3f mm' % (R['src_samples_to_cad']['rms'], R['src_samples_to_cad']['p99'], R['src_samples_to_cad']['max']))
    plt.tight_layout(); plt.savefig(a.png, dpi=110)
