# Fit the experiment 05 cage: the experiment 04 fitter, with each crease tied to the curve that really is that edge
import json, sys, os, numpy as np
sys.path.insert(0, '.'); import fit_cage as fc
import trimesh
_m = trimesh.load('target_quads_nobadge.obj', process=False, force='mesh')
def _foot():
    pts = []
    for i in (10, 7):
        R = np.array(fc.cv[i]['raw'], float)
        L = np.linalg.norm(np.diff(R, axis=0), axis=1)
        R = np.vstack([np.linspace(a, b, max(2, int(l) + 1)) for a, b, l in zip(R[:-1], R[1:], L)])
        if i == 7:
            R[:, 0] += 2.5
            loc, ri, _ = _m.ray.intersects_location(R + [0, 50, 0], np.tile([0, -1.0, 0], (len(R), 1)), multiple_hits=False)
            R[ri, 1] = loc[:, 1]
        pts.append(R)
    R = np.vstack(pts); M_ = R.copy(); M_[:, 0] = 2 * fc.C - M_[:, 0]
    from scipy.spatial import cKDTree
    return cKDTree(np.vstack([R, M_]))
fc.TAGLINES = {'rib_peak': fc._curve([5, 7]), 'rib_foot': _foot(), 'lip': fc._curve([3]),
               'iw_bot': fc._curve([15, 21]), 'ow_bot': fc._curve([13])}
c, X, Tri, ferr, st = fc.fit(json.load(open(sys.argv[1])), int(os.environ.get('ITERS', '12')))
print(json.dumps({k: round(v, 3) for k, v in st.items()}))
json.dump(c, open(sys.argv[2], 'w')); np.savez(sys.argv[2].replace('.json', '.npz'), X=X, Tk=Tri, ferr=ferr)
