import sys, numpy as np, trimesh
sys.path.insert(0, '/home/claude/v3'); from render import vnormals
import bpy
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
d = np.load(sys.argv[1]); X, T = d['X'], d['Tk']; m = trimesh.load(__import__('os').environ.get('TARGET','hood_skin.obj'), process=False)
t = BVHTree.FromPolygons(X.tolist(), T.tolist(), all_triangles=True, epsilon=0.0)
pr = np.array([(a, b) for a, b in t.overlap(t) if not set(T[a]) & set(T[b])])
cp, dsm, tri = trimesh.proximity.closest_point(m, X); dot = (vnormals(X, T) * m.face_normals[tri]).sum(1)
def clusters(C, r=20):
    lab = -np.ones(len(C), int); tr = cKDTree(C); k = 0
    for i in range(len(C)):
        if lab[i] >= 0: continue
        st = [i]; lab[i] = k
        while st:
            j = st.pop()
            for n in tr.query_ball_point(C[j], r):
                if lab[n] < 0: lab[n] = k; st.append(n)
        k += 1
    sz = np.bincount(lab)
    return [(sz[c], C[lab == c].mean(0).round().tolist(), np.ptp(C[lab == c], 0).round().tolist()) for c in np.argsort(-sz)[:8]]
if len(pr):
    print('intersections:'); [print('  ', c) for c in clusters(X[T[np.unique(pr.ravel())]].mean(1))]
print('flipped:'); [print('  ', c) for c in clusters(X[dot < 0])]
