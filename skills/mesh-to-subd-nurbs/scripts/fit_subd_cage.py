#!/usr/bin/env python3
"""Fit a SubD (Catmull-Clark) cage to a target mesh. The layout stays; only control points move.

cage.json: {"P": [[x,y,z]...], "F": [[a,b,c,d]...] (quads; n-gons allowed), "crease": [[a,b]...],
            "corners": [v...], optional "crease_tag": [tag per crease], "pins": [v...], "pin_xyz": [[x,y,z]...]}
lines.json (optional): {tag: [polyline, ...]}  -- each creased line is pulled onto the polylines of its tag.

Terms (least squares, 12 rounds of closest points): surface->mesh and mesh->surface point-to-plane, boundary of the
surface onto the mesh outline, tagged crease lines onto their curves, pinned corners, a little umbrella fairness,
optional exact mirror symmetry about x = --mirror-x.

usage: fit_subd_cage.py cage.json target.obj out.json [--lines lines.json] [--mirror-x C] [--iters 12] [--level 4]
"""
import argparse, json, os, sys, numpy as np, trimesh, scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cc, ccpoly

def limit_operator(nv, F, crease, corners, level):
    class _All:                                      # every boundary vertex is smooth ("smooth all" boundary rule)
        def __contains__(self, v): return True
    cc.FORCE_SMOOTH_BND = _All(); cc.FORCE_CORNERS = set(corners)
    S0, Q1, C1, r1 = ccpoly.step(nv, F, crease, vcorner=corners)
    M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, level - 1)
    T = (cc.limit_matrix(M.shape[0], Qk, Ck) @ M @ S0).tocsr()
    return T, Qk, Ck, np.array(r1)[root]

def densify(polys, step=1.0):
    out = []
    for Q in polys:
        Q = np.asarray(Q, float)
        for a, b in zip(Q[:-1], Q[1:]):
            out.append(np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / step) + 1)))
    return np.vstack(out)

def fit(c, target, lines=None, mirror_x=None, iters=12, level=4, lam=0.02, line_w=1.5, verbose=True):
    P = np.array(c['P'], float); F = c['F']; crease = c.get('crease', []); corners = c.get('corners', []); nv = len(P)
    T, Qk, Ck, face_of = limit_operator(nv, F, crease, corners, level)
    Tri = np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]])
    from collections import Counter
    ek = Counter(tuple(sorted(e)) for q in Qk for e in zip(q, np.roll(q, -1)))
    lbnd = np.array(sorted(set(v for e, n in ek.items() if n == 1 for v in e)))
    tags = {}
    if lines and 'crease_tag' in c and len(c['crease_tag']) == len(crease) and len(crease):
        per = len(Ck) // len(crease)
        for i, tg in enumerate(c['crease_tag']):
            if tg in lines: tags.setdefault(tg, set()).update(np.asarray(Ck[i * per:(i + 1) * per]).ravel().tolist())
    tag_ids = {k: np.array(sorted(v)) for k, v in tags.items()}
    tag_tree = {k: cKDTree(densify(lines[k])) for k in tag_ids}
    ms, mf = trimesh.sample.sample_surface_even(target, 40000, seed=1); mn = target.face_normals[mf]
    E = target.edges_sorted; u, cnt = np.unique(E, axis=0, return_counts=True); be = u[cnt == 1]
    tb = cKDTree(np.vstack([np.linspace(target.vertices[a], target.vertices[b], 8) for a, b in be])) if len(be) else None
    if mirror_x is not None:
        if 'mir' in c: mir = np.array(c['mir'])
        else:
            Mx = P.copy(); Mx[:, 0] = 2 * mirror_x - Mx[:, 0]; d, mir = cKDTree(P).query(Mx)
            if d.max() > 1.0: raise SystemExit(f'cage is not symmetric about x={mirror_x} (max {d.max():.2f})')
    ce = set(tuple(sorted((q[t], q[(t + 1) % len(q)]))) for q in F for t in range(len(q)))
    rows = [a for a, b in ce] + [b for a, b in ce]; cols = [b for a, b in ce] + [a for a, b in ce]
    W = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)); deg = np.asarray(W.sum(1)).ravel()
    Lap = sp.eye(nv) - sp.diags(1 / deg) @ W
    k3 = lambda A: sp.kron(A, sp.eye(3), format='csr')
    T3, L3 = k3(T), k3(Lap)
    def plane(R, N, X, w):
        Rc = R.tocoo(); m = R.shape[0]
        A = sp.csr_matrix((np.concatenate([Rc.data * N[Rc.row, k] for k in range(3)]) * w,
                           (np.concatenate([Rc.row] * 3), np.concatenate([Rc.col * 3 + k for k in range(3)]))), shape=(m, 3 * nv))
        return A, w * np.einsum('ij,ij->i', N, X)
    point = lambda R, X, w: (k3(R) * w, (X * w).ravel())
    pins = np.array(c.get('pins', corners), int); pin_xyz = np.array(c.get('pin_xyz', P[pins].tolist())) if len(pins) else None
    p = P.ravel().copy()
    for it in range(iters):
        X = (T3 @ p).reshape(-1, 3); st = trimesh.Trimesh(X, Tri, process=False)
        sel = np.arange(0, len(X), 2)
        cp, dd, tid = trimesh.proximity.closest_point(target, X[sel])
        blocks = [plane(T[sel], target.face_normals[tid], cp, 1.0), point(T[sel], cp, 0.1)]
        cps, dds, tri = trimesh.proximity.closest_point(st, ms)
        bc = trimesh.triangles.points_to_barycentric(st.triangles[tri], cps)
        rr = np.repeat(np.arange(len(ms)), 3)
        Rm = sp.csr_matrix((bc.ravel(), (rr, np.arange(len(rr)))), shape=(len(ms), len(rr))) @ T[Tri[tri].ravel()]
        blocks.append(plane(Rm, mn, ms, 1.0))
        if tb is not None and len(lbnd):
            _, bj = tb.query(X[lbnd]); blocks.append(point(T[lbnd], tb.data[bj], 2.0))
        for tg, ids in tag_ids.items():
            dl, lj = tag_tree[tg].query(X[ids]); ok = dl < 6.0
            if ok.any(): blocks.append(point(T[ids[ok]], tag_tree[tg].data[lj[ok]], line_w))
        if len(pins): blocks.append(point(T[pins], pin_xyz, 20.0))
        lm = lam * 0.5 ** (it / 4); blocks.append((L3 * np.sqrt(lm * len(sel) / nv), np.zeros(3 * nv)))
        A = sp.vstack([b[0] for b in blocks]).tocsr(); b = np.concatenate([b[1] for b in blocks])
        p = spsolve((A.T @ A).tocsc(), A.T @ b)
        if mirror_x is not None:
            Pn = p.reshape(-1, 3); Pm = Pn[mir].copy(); Pm[:, 0] = 2 * mirror_x - Pm[:, 0]; p = ((Pn + Pm) / 2).ravel()
        if verbose: print(f'round {it}: surface->mesh p50 {np.median(dd):.3f} p99 {np.percentile(dd, 99):.2f} max {dd.max():.2f} | mesh->surface p99 {np.percentile(dds, 99):.2f} max {dds.max():.2f} mm', flush=True)
    P = p.reshape(-1, 3); X = T @ P
    d = trimesh.proximity.closest_point(target, X)[1]; dm = trimesh.proximity.closest_point(trimesh.Trimesh(X, Tri, process=False), ms)[1]
    stats = dict(surface_to_mesh=dict(p50=float(np.median(d)), p99=float(np.percentile(d, 99)), max=float(d.max())),
                 mesh_to_surface=dict(p99=float(np.percentile(dm, 99)), max=float(dm.max())))
    out = dict(c); out['P'] = P.tolist()
    if mirror_x is not None: out['mir'] = [int(x) for x in mir]
    return out, X, Tri, stats

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cage'); ap.add_argument('target'); ap.add_argument('out')
    ap.add_argument('--lines'); ap.add_argument('--mirror-x', type=float); ap.add_argument('--iters', type=int, default=12)
    ap.add_argument('--level', type=int, default=4); ap.add_argument('--fairness', type=float, default=0.02)
    a = ap.parse_args()
    c = json.load(open(a.cage)); tgt = trimesh.load(a.target, process=False, force='mesh')
    lines = json.load(open(a.lines)) if a.lines else None
    out, X, Tri, st = fit(c, tgt, lines, a.mirror_x, a.iters, a.level, a.fairness)
    json.dump(out, open(a.out, 'w')); np.savez(os.path.splitext(a.out)[0] + '_limit.npz', X=X, Tri=Tri)
    print(json.dumps(st))
