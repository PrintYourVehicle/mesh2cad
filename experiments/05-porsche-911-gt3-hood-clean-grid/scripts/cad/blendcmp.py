# Compare Blender's own subdivision (limit surface, level 4) of a cage .blend with our evaluator's limit points
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'fit'))
import bpy, sys, json, numpy as np
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]; md = ob.modifiers[0]; md.levels = 4; md.quality = int(__import__("os").environ.get("Q", "3"))
dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh()
B = np.array([v.co for v in me.vertices]); X = np.load(sys.argv[2])['X']
d1 = cKDTree(X).query(B)[0]; d2 = cKDTree(B).query(X)[0]
print(json.dumps(dict(blender_points=len(B), ours=len(X), blender_to_ours_max=round(float(d1.max()), 3), ours_to_blender_max=round(float(d2.max()), 3),
                      p99=round(float(np.percentile(np.r_[d1, d2], 99)), 3))))
bad = B[d1 > 0.05]
if len(bad):
    from sklearn.cluster import DBSCAN
    lab = DBSCAN(eps=15, min_samples=1).fit(bad).labels_
    for l in sorted(set(lab)):
        q = bad[lab == l]; i = np.argmax(d1[d1 > 0.05][lab == l]); print('cluster at', q.mean(0).round(0), 'n', len(q), 'max', round(float(d1[d1 > 0.05][lab == l].max()), 3))
