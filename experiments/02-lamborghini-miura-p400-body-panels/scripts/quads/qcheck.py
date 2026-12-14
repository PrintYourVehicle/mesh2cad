# How well does a quad mesh represent the skin? (both directions, plus where the misses are)
import sys, numpy as np, trimesh
exec(open('/home/claude/miura/cage_build.py').read().split("name, sym, src")[0])
name, f = sys.argv[1], sys.argv[2]
skin = trimesh.load(f'skin_{name}.obj', process=False)
V, F = readobj(f); F = np.array(F); q = trimesh.Trimesh(V, np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]), process=False)
if len(sys.argv) > 3:   # one-sided: compare against the +x half of the skin only
    skin = trimesh.Trimesh(skin.vertices, skin.faces[(skin.vertices[skin.faces][:, :, 0] > 0).all(1)], process=False)
else:
    skin = trimesh.Trimesh(skin.vertices, skin.faces[(skin.vertices[skin.faces][:, :, 0] > -1).all(1)], process=False)
smp, fi = trimesh.sample.sample_surface_even(skin, 20000)
d1 = trimesh.proximity.closest_point(q, smp)[1]; d2 = trimesh.proximity.closest_point(skin, q.sample(20000))[1]
print(f'{f.split("/")[-1]}: {len(F)} quads | skin->quads p50 {np.median(d1):.2f} p95 {np.percentile(d1,95):.2f} p99 {np.percentile(d1,99):.2f} max {d1.max():.1f} | uncovered area (>3mm) {100*(d1>3).mean():.1f}% | quads->skin p99 {np.percentile(d2,99):.2f} max {d2.max():.1f}')
