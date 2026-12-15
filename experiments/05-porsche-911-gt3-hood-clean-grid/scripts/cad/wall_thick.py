# Wall thickness of a closed-cage SubD solid: from outer-skin limit points (>= 6 mm from any open edge of the outer skin)
# cast a ray inward along -normal and measure the distance to the inner skin.
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'fit'))
import sys, json, numpy as np, trimesh
sys.path.insert(0, '.'); import cc, ccpoly
def limit(c):
    P = np.array(c['P']); F = c['F']
    class _All:
        def __contains__(self, x): return True
    cc.FORCE_SMOOTH_BND = _All(); cc.FORCE_CORNERS = set(c['corners'])
    cs = None if 'crease_s' not in c else [np.inf if x >= 10 else x for x in c['crease_s']]
    S0, Q1, C1, r1 = ccpoly.step(len(P), F, c['crease'], vcorner=c['corners'], csharp=cs)
    o = ccpoly.OUT if cs is not None else (None, None)
    M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, 3, csharp=o[0], corig=o[1])
    X = (cc.limit_matrix(M.shape[0], Qk, Ck) @ M @ S0) @ P
    return X, np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]]), np.array(r1)[root]
for f, nf_outer in [(a.split('=')[0], int(a.split('=')[1])) for a in sys.argv[1:]]:
    c = json.load(open(f)); X, T, face0 = limit(c)
    tri_face = np.r_[face0, face0]
    S = trimesh.Trimesh(X, T, process=False)
    outer = tri_face < nf_outer; inner = (tri_face >= nf_outer) & (tri_face < 2 * nf_outer)
    So = trimesh.Trimesh(X, T[outer]); Si = trimesh.Trimesh(X, T[inner])
    edges = So.edges_sorted; u, cnt = np.unique(edges, axis=0, return_counts=True); bv = np.unique(u[cnt == 1])
    pts, fi = trimesh.sample.sample_surface_even(So, 30000, seed=2); n = So.face_normals[fi]
    if n[:, 1].mean() < 0: n = -n
    from scipy.spatial import cKDTree
    far = cKDTree(X[bv]).query(pts)[0] > 6.0
    loc, ri, _ = Si.ray.intersects_location(pts[far] - n[far] * 0.01, -n[far], multiple_hits=False)
    d = np.linalg.norm(loc - pts[far][ri], axis=1)
    print(f, 'samples', len(d), 'wall thickness p1 %.2f p5 %.2f p50 %.2f p95 %.2f max %.2f mm; under 2.5 mm: %.2f %%' % (*np.percentile(d, [1, 5, 50, 95]), d.max(), 100 * (d < 2.5).mean()))
    th = d < 2.5; P_ = pts[far][ri]
    if th.any():
        from sklearn.cluster import DBSCAN
        lab = DBSCAN(eps=25, min_samples=5).fit(P_[th]).labels_
        for l in sorted(set(lab) - {-1}):
            q = P_[th][lab == l]; print('   thin zone at', q.mean(0).round(0), 'n', len(q), 'min %.2f' % d[th][lab == l].min())
