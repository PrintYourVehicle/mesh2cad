# Map of the gap between the inner and outer skins of a closed SubD cage: for points of the inner skin, the signed distance
# to the outer skin (negative = behind it, as it should be; near 0 or positive = the skins touch or cross)
import sys, json, numpy as np, trimesh
sys.path.insert(0, '/home/claude/v8'); import cc, ccpoly
c = json.load(open(sys.argv[1])); nq_outer = int(sys.argv[2]); P = np.array(c['P']); F = c['F']
class _All:
    def __contains__(self, x): return True
cc.FORCE_SMOOTH_BND = _All(); cc.FORCE_CORNERS = set(c['corners'])
cs = [np.inf if x >= 10 else x for x in c['crease_s']]
S0, Q1, C1, r1 = ccpoly.step(len(P), F, c['crease'], vcorner=c['corners'], csharp=cs)
M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, 3, csharp=ccpoly.OUT[0], corig=ccpoly.OUT[1])
X = (cc.limit_matrix(M.shape[0], Qk, Ck) @ M @ S0) @ P; f0 = np.array(r1)[root]
T = np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]]); ff = np.r_[f0, f0]
So = trimesh.Trimesh(X, T[ff < nq_outer], process=False); Si = trimesh.Trimesh(X, T[(ff >= nq_outer) & (ff < 2 * nq_outer)], process=False)
p, fi = trimesh.sample.sample_surface_even(Si, 30000, seed=3)
cp, d, tid = trimesh.proximity.closest_point(So, p); sgn = np.sign(np.einsum('ij,ij->i', p - cp, So.face_normals[tid])); sd = sgn * d
bad = sd > -1.0
print(f'inner-skin samples {len(p)}: signed distance to outer p1 {np.percentile(sd,1):.2f} p50 {np.median(sd):.2f}; closer than 1 mm or crossing: {bad.sum()}')
if bad.any():
    from sklearn.cluster import DBSCAN
    lab = DBSCAN(eps=15, min_samples=2).fit(p[bad]).labels_
    for l in sorted(set(lab) - {-1}): q = p[bad][lab == l]; print('   at', q.mean(0).round(0), 'n', len(q), 'max signed', sd[bad][lab == l].max().round(2))
