# Fit the untessellated cage so its Catmull-Clark limit surface passes through the game mesh's own vertices.
import json, sys, numpy as np, trimesh, scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from collections import defaultdict
sys.path.insert(0, '.'); import cc, ccpoly
CREASE_DEG = float(sys.argv[1]) if len(sys.argv) > 1 else 35.0
LAM = float(sys.argv[2]) if len(sys.argv) > 2 else 0.02
K = 3
import os
CAGE = os.environ.get('CAGE', 'quads_match.json')
d = json.load(open(CAGE)); V = np.array(d['P']); F = d['F']; nv = len(V)
# polygon normals (Newell) and edge -> faces
def pn(f):
    P = V[f]; n = np.cross(P - P.mean(0), np.roll(P, -1, 0) - P.mean(0)).sum(0); return n / np.linalg.norm(n)
FN = np.array([pn(f) for f in F])
ef = defaultdict(list)
for fi, f in enumerate(F):
    for i in range(len(f)): ef[tuple(sorted((f[i], f[(i + 1) % len(f)])))].append(fi)
crease = [list(e) for e, fs in ef.items() if len(fs) == 2 and np.degrees(np.arccos(np.clip(FN[fs[0]] @ FN[fs[1]], -1, 1))) > CREASE_DEG]
if os.environ.get('CREASEFILE'):
    cf = set(tuple(x) for x in json.load(open(os.environ['CREASEFILE'])))
    crease = sorted(set(tuple(sorted(e)) for e in crease) | cf); crease = [list(e) for e in crease]
# keep only creases that form chains (a lone creased edge makes a tooth); drop isolated ones
from collections import Counter as _C
for _ in range(3):
    deg = _C(v for e in crease for v in e)
    crease = [e for e in crease if deg[e[0]] >= 2 or deg[e[1]] >= 2]
# boundary corners: outline turns sharply there
bnd = [e for e, fs in ef.items() if len(fs) == 1]
bn = defaultdict(list)
for a, b in bnd: bn[a].append(b); bn[b].append(a)
corners = []
for v, (a, b) in ((v, nb) for v, nb in bn.items() if len(nb) == 2):
    u, w = V[a] - V[v], V[b] - V[v]
    if np.degrees(np.arccos(np.clip(u @ w / np.linalg.norm(u) / np.linalg.norm(w), -1, 1))) < 120: corners.append(v)
bverts = set(bn)
cc.FORCE_SMOOTH_BND = set(range(10 ** 7)); cc.FORCE_CORNERS = set(corners)   # smooth-all boundary, vertex-creased corners
S0, Q1, C1, root1 = ccpoly.step(nv, F, crease, vcorner=corners)
n1 = S0.shape[0]
M, Qk, Ck, root, grid = cc.build(n1, Q1, C1, K - 1)
L = cc.limit_matrix(M.shape[0], Qk, Ck)
T = (L @ M @ S0).tocsr()                              # limit points of the level-K mesh from cage points
A = T[:nv]                                             # limit position of each original vertex
# regulariser: cage Laplacian should look like the mesh's (keeps the cage tidy where the fit is free)
rows, cols = [], []
for e in ef: rows += [e[0], e[1]]; cols += [e[1], e[0]]
W = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)); deg = np.asarray(W.sum(1)).ravel()
Lap = sp.diags(deg) - W
# dense targets: every level-K point's own spot on the original mesh (linear subdivision = the same
# parametric location on the flat triangles), projected onto the mesh -> damps ringing between vertices
def linear_ops(nv, F, levels):
    import ccpoly as _c
    S0l, Q1l, _, _ = _c.step(nv, F, [], vcorner=list(range(nv)))
    # rebuild S0 as pure linear: face=centroid, edge=midpoint, vertex=itself
    E = {}; el = []
    for f in F:
        for i in range(len(f)):
            k = tuple(sorted((f[i], f[(i + 1) % len(f)])))
            if k not in E: E[k] = len(el); el.append(k)
    R, C, D = list(range(nv)), list(range(nv)), [1.0] * nv
    for e, (a, b) in enumerate(el): R += [nv + e] * 2; C += [a, b]; D += [.5, .5]
    for fi, f in enumerate(F):
        for v in f: R.append(nv + len(el) + fi); C.append(v); D.append(1 / len(f))
    Ml = sp.csr_matrix((D, (R, C)), shape=(nv + len(el) + len(F), nv))
    Q = Q1l; n = Ml.shape[0]
    for _ in range(levels - 1):
        Eq, fe = cc.edges_of(Q); nf = len(Q)
        R = list(range(n)); C = list(range(n)); D = [1.0] * n
        for e, (a, b) in enumerate(Eq): R += [n + e] * 2; C += [a, b]; D += [.5, .5]
        for f, q in enumerate(Q):
            for v in q: R.append(n + len(Eq) + f); C.append(v); D.append(.25)
        St = sp.csr_matrix((D, (R, C)), shape=(n + len(Eq) + nf, n)); Ml = (St @ Ml).tocsr()
        eidx = {}
        for e, (a, b) in enumerate(Eq): eidx[(a, b)] = e; eidx[(b, a)] = e
        Qn = []
        for f, q in enumerate(Q):
            em = [n + eidx[(q[i], q[(i + 1) % 4])] for i in range(4)]
            for i in range(4): Qn.append([q[i], em[i], n + len(Eq) + f, em[i - 1]])
        Q = np.array(Qn); n = Ml.shape[0]
    return Ml
Ml = linear_ops(nv, F, K)
tris = [[f[0], f[i], f[i + 1]] for f in F for i in range(1, len(f) - 1)]
mesh0 = trimesh.Trimesh(V, tris, process=False); mesh0.export('target_' + os.path.basename(CAGE).replace('.json', '.obj'))
Y = trimesh.proximity.closest_point(mesh0, Ml @ V)[0]
W2 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.05
H = (A.T @ A + W2 * T.T @ T + LAM * Lap.T @ Lap).tocsc()
P = np.column_stack([spsolve(H, A.T @ V[:, k] + W2 * T.T @ Y[:, k] + LAM * Lap.T @ (Lap @ V[:, k])) for k in range(3)])
if os.environ.get('NOFIT'): P = V.copy()
if os.environ.get('PUSH'):            # gentle shrink compensation: move each cage point by its own limit offset
    P = V.copy(); a = float(os.environ['PUSH'])
    for _ in range(int(os.environ.get('ITERS', '1'))): P = P + a * (V - A @ P)
X = T @ P
err = np.linalg.norm(A @ P - V, axis=1)
Tk = np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]])
S = trimesh.Trimesh(X, Tk, process=False); m = mesh0
dsm = trimesh.proximity.closest_point(m, X[::3])[1]
print(f'W2 {W2} crease>{CREASE_DEG} edges {len(crease)}, corners {len(corners)}, lam {LAM}: vertex fit p50 {np.median(err):.3f} max {err.max():.3f} | '
      f'surface->mesh p50 {np.median(dsm):.2f} p99 {np.percentile(dsm, 99):.2f} max {dsm.max():.2f} mm | cage move max {np.linalg.norm(P - V, axis=1).max():.1f}')
TAG = os.environ.get('TAG', f'{int(CREASE_DEG)}_{LAM}_{W2}')
np.savez(f'fit_{TAG}.npz', P=P, X=X, Tk=Tk, crease=np.array(crease).reshape(-1, 2), corners=np.array(corners, int))
json.dump(dict(P=P.tolist(), F=F, crease=crease, corners=corners), open(f'cage_{TAG}.json', 'w'))
