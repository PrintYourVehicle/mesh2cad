# Fit a Catmull-Clark cage to a cleaned panel skin: skin vertices + boundary samples, limit-surface fairing, weak anchor.
import sys, os, time, numpy as np, trimesh
from scipy.sparse import csr_matrix, diags
from scipy.sparse.linalg import spsolve
sys.path.insert(0, '/home/claude/miura'); import cc
sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops
name = sys.argv[1]; LAM = float(os.environ.get('LAM', '0.3')); ITERS = int(os.environ.get('ITERS', '10'))
WV, WB, WF = float(os.environ.get('WV', '10')), float(os.environ.get('WB', '3')), float(os.environ.get('WF', '0'))
d = np.load(f'cage_{name}.npz'); P0, Q = d['P0'], d['Q']; crease = d['crease'].reshape(-1, 2)
cc.FORCE_CORNERS = set(d['corners'].tolist()); cc.FORCE_SMOOTH_BND = set(d['smooth_bnd'].tolist())
skin = trimesh.load(f'skin_{name}.obj', process=False)
if os.environ.get('SIDE') == '+':   # one-sided part: fit only the +x piece
    parts = skin.split(only_watertight=False); skin = max([p for p in parts if p.centroid[0] > 0], key=lambda p: p.area)
V = np.asarray(skin.vertices); F = np.asarray(skin.faces)
bp = []
for l in boundary_loops(skin):
    for a, b in zip(l, np.roll(l, -1)):
        k = max(1, int(np.linalg.norm(V[b] - V[a]) / 2.0)); t = np.linspace(0, 1, k, endpoint=False)[:, None]; bp.append(V[a] + t * (V[b] - V[a]))
bp = np.vstack(bp)
rng = np.random.default_rng(0)
ns = np.maximum(1, (skin.area_faces / 40.0).astype(int)); fi = np.repeat(np.arange(len(F)), ns)
r = rng.random((len(fi), 2)); fl = r.sum(1) > 1; r[fl] = 1 - r[fl]; samp = np.einsum('ni,nij->nj', np.c_[1 - r.sum(1), r], V[F[fi]])
T3 = np.vstack([V, bp] + ([samp] if WF > 0 else [])); w = np.r_[np.full(len(V), WV), np.full(len(bp), WB)] if WF == 0 else np.r_[np.full(len(V), WV), np.full(len(bp), WB), np.full(len(samp), WF)]
nV = len(V)
TN = skin.vertex_normals.copy()
# only fit to skin detail the quad layout actually covers (rolled lips into panel gaps are dropped)
init = trimesh.Trimesh(P0, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False)
d_init = trimesh.proximity.closest_point(init, T3)[1]
cover = d_init < float(os.environ.get('DROP', '3'))
print(f'{name}: fitting to {cover.sum()} of {len(T3)} skin points (others lie on detail the layout does not cover)')
K = 2
M, Qk, Ck, _, _ = cc.build(len(P0), Q, crease, K)
LM = (cc.limit_matrix(M.shape[0], Qk, Ck) @ M).tocsr(); nL, nP = LM.shape
Tk = np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]])
Ek, fek, sharpk, typk, nbsk, nbak = cc.classify(nL, Qk, Ck)
rr, c_, dd = [], [], []
for v in range(nL):
    nbs = nbak[v] if typk[v] == 0 else (nbsk[v] if typk[v] == 1 else [])
    if not nbs: continue
    rr.append(v); c_.append(v); dd.append(1.0)
    for u in nbs: rr.append(v); c_.append(u); dd.append(-1.0 / len(nbs))
R = (csr_matrix((dd, (rr, c_)), shape=(nL, nL)) @ LM).tocsr()
P = P0.copy(); t0 = time.time()
for it in range(ITERS + 1):
    X = LM @ P
    lim = trimesh.Trimesh(X, Tk, process=False)
    cp, dist, tid = trimesh.proximity.closest_point(lim, T3)
    B = trimesh.triangles.points_to_barycentric(lim.triangles[tid], cp); B = np.clip(B, 0, 1); B /= B.sum(1, keepdims=True)
    A = (csr_matrix((B.ravel(), (np.repeat(np.arange(len(T3)), 3), Tk[tid].ravel())), shape=(len(T3), nL)) @ LM).tocsr()
    if it == ITERS: break
    # robust correspondences: a skin point may only pull on a part of the surface that faces the same way
    ok = np.ones(len(T3), bool)
    sn = TN[:len(V)]; ok[:len(V)] = (lim.face_normals[tid[:len(V)]] * sn).sum(1) > 0.3
    ww = w * ok * cover
    AtA = (A.T @ diags(ww) @ A).tocsc(); s = AtA.diagonal().mean()
    H = AtA + LAM * s * (R.T @ R) + 1e-4 * s * diags(np.ones(nP))
    P = np.column_stack([spsolve(H, A.T @ (ww * T3[:, k]) + 1e-4 * s * P0[:, k]) for k in range(3)])
print(f'{name}: fit rms at skin vertices {np.sqrt((dist[:nV]**2).mean()):.3f} mm, max {dist[:nV].max():.2f}  ({time.time()-t0:.0f}s)')
np.save(f'cage_{name}_P.npy', P)
