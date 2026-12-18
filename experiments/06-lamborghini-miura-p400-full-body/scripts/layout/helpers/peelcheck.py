# what did peeling remove? clusters of source area > 1 mm from the target, with area and orientation
import numpy as np, trimesh
from sklearn.cluster import DBSCAN
s = trimesh.load('/home/claude/v9/panels_clean/miura_p400_rear_clam.obj', process=False, force='mesh')
m = trimesh.load('/home/claude/v9/targets/rear_clam.obj', process=False, force='mesh')
pts, fid = trimesh.sample.sample_surface_even(s, 200000, seed=5); area_per = s.area / len(pts)
d = trimesh.proximity.closest_point(m, pts)[1]; rem = d > 1.0
print('removed area %.0f mm2 (%.2f %%)' % (rem.sum() * area_per, 100 * rem.mean()))
P = pts[rem]; N = s.face_normals[fid[rem]]; lab = DBSCAN(eps=12, min_samples=5).fit(P).labels_
rows = []
for l in set(lab) - {-1}:
    q = P[lab == l]; n = N[lab == l]
    rows.append((len(q) * area_per, q.mean(0).round(0), (q.max(0) - q.min(0)).round(0), n.mean(0).round(2), np.percentile(d[rem][lab == l], 90).round(1)))
for r in sorted(rows, key=lambda r: -r[0])[:16]: print('area %6.0f at %s ext %s normal %s width~d90 %s' % r)
sel = (np.abs(P[:, 0]) > 300) & (np.abs(P[:, 0]) < 600) & (P[:, 1] > 1880) & (P[:, 2] < 200)
print('lower rear (|x| 300..600, y>1880, z<200): area %.0f mm2' % (sel.sum() * area_per))
if sel.any(): print('  normals mean', N[sel].mean(0).round(2), 'bbox', P[sel].min(0).round(0), P[sel].max(0).round(0))
