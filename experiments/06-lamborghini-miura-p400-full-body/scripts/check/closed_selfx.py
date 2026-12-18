# Self-intersections of a closed SubD cage's limit surface, classified by part (outer skin / inner skin / rim)
import sys, json, numpy as np, collections
sys.path.insert(0, '/home/claude/v8'); import cc, ccpoly
import bpy
from mathutils.bvhtree import BVHTree
c = json.load(open(sys.argv[1])); nq = int(sys.argv[2]); P = np.array(c['P']); F = c['F']
class _All:
    def __contains__(self, x): return True
cc.FORCE_SMOOTH_BND = _All(); cc.FORCE_CORNERS = set(c['corners'])
cs = [np.inf if x >= 10 else x for x in c['crease_s']]
S0, Q1, C1, r1 = ccpoly.step(len(P), F, c['crease'], vcorner=c['corners'], csharp=cs)
M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, 3, csharp=ccpoly.OUT[0], corig=ccpoly.OUT[1])
X = (cc.limit_matrix(M.shape[0], Qk, Ck) @ M @ S0) @ P; f0 = np.array(r1)[root]
T = np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]]); ff = np.r_[f0, f0]
part = np.where(ff < nq, 'outer', np.where(ff < 2 * nq, 'inner', 'rim'))
t = BVHTree.FromPolygons(X.tolist(), T.tolist(), all_triangles=True, epsilon=0.0)
pairs = [(a, b) for a, b in t.overlap(t) if a < b and not set(T[a]) & set(T[b])]
cnt = collections.Counter(tuple(sorted((part[a], part[b]))) for a, b in pairs)
print('self-intersecting triangle pairs:', len(pairs), dict(cnt))
for a, b in pairs[:: max(1, len(pairs) // 12)]:
    print('  ', part[a], int(ff[a]), X[T[a]].mean(0).round(0), '<->', part[b], int(ff[b]), X[T[b]].mean(0).round(0))
