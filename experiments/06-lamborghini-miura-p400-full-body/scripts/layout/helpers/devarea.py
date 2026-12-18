# Where are a fitted surface's largest deviations from the target mesh? (clusters of the worst samples, both directions)
import sys, numpy as np, trimesh
from sklearn.cluster import DBSCAN
d = np.load(sys.argv[1]); S = trimesh.Trimesh(d['X'], d['Tk'] if 'Tk' in d else d['Tri'], process=False)
m = trimesh.load(sys.argv[2], process=False, force='mesh')
thr = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
for nm, A, B in (('surface->mesh', S, m), ('mesh->surface', m, S)):
    p, _ = trimesh.sample.sample_surface_even(A, 40000, seed=1); dd = trimesh.proximity.closest_point(B, p)[1]
    bad = dd > thr; print(f'{nm}: p50 {np.median(dd):.2f} p99 {np.percentile(dd, 99):.2f} max {dd.max():.2f}; above {thr} mm: {100*bad.mean():.1f}%')
    if bad.sum() > 3:
        lab = DBSCAN(eps=20, min_samples=3).fit(p[bad]).labels_
        cl = sorted([((lab == l).sum(), l) for l in set(lab) - {-1}], reverse=True)[:14]
        for mx, l in cl: q = p[bad][lab == l]; print(f"   at {q.mean(0).round(0)} n={len(q)} max {dd[bad][lab == l].max():.2f} ext {(q.max(0)-q.min(0)).round(0)}")
