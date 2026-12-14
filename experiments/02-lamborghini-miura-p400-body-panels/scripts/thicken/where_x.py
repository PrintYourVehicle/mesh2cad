import sys, numpy as np, trimesh
import bpy
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
key = sys.argv[1]
s = trimesh.load(f'solid_{key}.stl', process=False); s.merge_vertices(); d = trimesh.load(f'in_{key}.stl', process=False)
dv = cKDTree(np.asarray(d.vertices, np.float32).astype(float))
isd = dv.query(s.vertices)[0] < 1e-6; fd = isd[s.faces].all(1)
t = BVHTree.FromPolygons(s.vertices.tolist(), s.faces.tolist(), all_triangles=True, epsilon=0.0); F = s.faces
pr = [(a, b) for a, b in t.overlap(t) if not set(F[a]) & set(F[b])]
cls = {'dd': 0, 'dg': 0, 'gg': 0}
for a, b in pr: cls['dd' if fd[a] and fd[b] else ('gg' if not fd[a] and not fd[b] else 'dg')] += 1
print(key, len(pr), cls)
C = s.triangles_center[np.unique(np.array(pr).ravel())]
# cluster at 30 mm
lab = -np.ones(len(C), int); tr = cKDTree(C); k = 0
for i in range(len(C)):
    if lab[i] >= 0: continue
    st = [i]; lab[i] = k
    while st:
        j = st.pop()
        for n in tr.query_ball_point(C[j], 30):
            if lab[n] < 0: lab[n] = k; st.append(n)
    k += 1
sz = np.bincount(lab); o = np.argsort(-sz)
for c in o[:12]: print('  cluster', sz[c], np.round(C[lab == c].mean(0)).tolist(), 'extent', np.round(np.ptp(C[lab == c], 0)).tolist())
