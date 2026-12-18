import numpy as np, trimesh
m = trimesh.load('targets/rear_clam.obj', process=False, force='mesh'); s = trimesh.load('panels_clean/miura_p400_rear_clam.obj', process=False, force='mesh')
print('target faces', len(m.faces), 'area', m.area, 'source area', s.area, 'bounds', m.bounds.round(0))
mm = m.copy(); mm.vertices[:, 0] *= -1
p, _ = trimesh.sample.sample_surface_even(m, 40000, seed=2); d = trimesh.proximity.closest_point(mm, p)[1]
print('mirror dist p50 %.2f p99 %.2f max %.2f' % (np.median(d), np.percentile(d, 99), d.max()))
bad = p[d > 2]; print('far pts', len(bad)); 
if len(bad): print(bad[np.argsort(-d[d>2])[:15]].round(0))
# what peeling removed
from scipy.spatial import cKDTree
ps, _ = trimesh.sample.sample_surface_even(s, 60000, seed=3); ds = trimesh.proximity.closest_point(m, ps)[1]
rem = ps[ds > 1.0]; print('removed samples', len(rem))
# removed near the lower rear edge
sel = rem[(np.abs(rem[:, 0]) > 300) & (rem[:, 1] > 1850) & (rem[:, 2] < 260)]
print('removed lower rear', len(sel)); 
if len(sel): print(sel.min(0).round(), sel.max(0).round())
