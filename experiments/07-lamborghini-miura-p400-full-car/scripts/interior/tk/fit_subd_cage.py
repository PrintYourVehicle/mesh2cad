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

def _cs(c):
    s = c.get('crease_s'); return None if s is None else [np.inf if x >= 10 else float(x) for x in s]

def limit_operator(nv, F, crease, corners, level, csharp=None):
    class _All:                                      # every boundary vertex is smooth ("smooth all" boundary rule)
        def __contains__(self, v): return True
    cc.FORCE_SMOOTH_BND = _All(); cc.FORCE_CORNERS = set(corners)
    S0, Q1, C1, r1 = ccpoly.step(nv, F, crease, vcorner=corners, csharp=csharp)
    M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, level - 1, csharp=ccpoly.OUT[0], corig=ccpoly.OUT[1])
    T = (cc.limit_matrix(M.shape[0], Qk, Ck) @ M @ S0).tocsr()
    limit_operator.origin = cc.OUT_O                 # which cage crease each level-K crease edge comes from
    return T, Qk, Ck, np.array(r1)[root]

def densify(polys, step=1.0):
    out = []
    for Q in polys:
        Q = np.asarray(Q, float)
        for a, b in zip(Q[:-1], Q[1:]):
            out.append(np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / step) + 1)))
    return np.vstack(out)

def hold_rows(P0, F, crease, target, nv):
    """Rows that keep the LAYOUT while fitting: a point on a crease or boundary line may not slide ALONG its line; the
    end of a crease line and a concave corner of an opening are held along the surface in both directions; other points
    are held lightly along the surface. Movement along the surface normal stays free. Without this, fitting slides points
    along their lines and squeezes cells to slivers (exp 05: 5 deg quads; thickening: the inner skin folded)."""
    from collections import defaultdict
    ec = defaultdict(int)
    for q in F:
        for t in range(len(q)): ec[tuple(sorted((q[t], q[(t + 1) % len(q)])))] += 1
    nb = defaultdict(list)
    for e in [tuple(sorted(e)) for e in crease] + [e for e, k in ec.items() if k == 1]:
        nb[e[0]].append(e[1]); nb[e[1]].append(e[0])
    nrm = target.face_normals[trimesh.proximity.closest_point(target, P0)[2]]
    fcount = np.bincount(np.array([v for q in F for v in q]), minlength=nv)
    R_, C_, V_, W_ = [], [], [], []; r = 0
    for v in range(nv):
        ns = sorted(set(nb[v]))
        t1 = np.cross(nrm[v], [0, 0, 1.0]); t1 = t1 / np.linalg.norm(t1) if np.linalg.norm(t1) > 1e-6 else np.array([1.0, 0, 0])
        surf = [t1, np.cross(nrm[v], t1)]
        if ns and (len(ns) == 1 or (fcount[v] == 3 and len(ns) == 2)): dirs, w = surf, 1.0
        elif ns:
            d = P0[ns[0]] - P0[ns[-1]]; dirs, w = [d / np.linalg.norm(d)], 1.0
        else: dirs, w = surf, 0.3
        for d in dirs:
            R_ += [r] * 3; C_ += [3 * v, 3 * v + 1, 3 * v + 2]; V_ += list(d * w); r += 1
    A = sp.csr_matrix((V_, (R_, C_)), shape=(r, 3 * nv)); return A, A @ P0.ravel()

def fit(c, target, lines=None, mirror_x=None, iters=12, level=4, lam=0.02, line_w=1.5, verbose=True, hold=3.0):
    P = np.array(c['P'], float); P0 = P.copy(); F = c['F']; crease = c.get('crease', []); corners = c.get('corners', []); nv = len(P)
    T, Qk, Ck, face_of = limit_operator(nv, F, crease, corners, level, _cs(c))
    Tri = np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]])
    from collections import Counter
    ek = Counter(tuple(sorted(e)) for q in Qk for e in zip(q, np.roll(q, -1)))
    lbnd = np.array(sorted(set(v for e, n in ek.items() if n == 1 for v in e)))
    tags = {}
    if lines and 'crease_tag' in c and len(c['crease_tag']) == len(crease) and len(crease):
        for j, o in enumerate(limit_operator.origin):
            tg = c['crease_tag'][o]
            if tg in lines: tags.setdefault(tg, set()).update(np.asarray(Ck[j]).ravel().tolist())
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
    if hold > 0: Ah, bh = hold_rows(P.copy(), F, crease, target, nv)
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
        if hold > 0: blocks.append((Ah * hold, bh * hold))
        lm = lam * 0.5 ** (it / 4); blocks.append((L3 * np.sqrt(lm * len(sel) / nv), np.zeros(3 * nv)))
        A = sp.vstack([b[0] for b in blocks]).tocsr(); b = np.concatenate([b[1] for b in blocks])
        p = spsolve((A.T @ A).tocsc(), A.T @ b)
        if mirror_x is not None:
            Pn = p.reshape(-1, 3); Pm = Pn[mir].copy(); Pm[:, 0] = 2 * mirror_x - Pm[:, 0]; Pn = (Pn + Pm) / 2
            # no point may slide across the mirror plane: its mirror twin would cross it and the surface folds over itself
            # there (thin centre bars, slots near x = 0). Keep each point on its side, at least half its start distance.
            s0 = np.sign(P0[:, 0] - mirror_x); off = s0 != 0
            lim_ = np.abs(P0[:, 0] - mirror_x) / 2; dx = (Pn[:, 0] - mirror_x) * s0
            bad = off & (dx < lim_); Pn[bad, 0] = mirror_x + s0[bad] * lim_[bad]; p = Pn.ravel()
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
    ap.add_argument('--hold', type=float, default=3.0, help='keep the layout: weight against sliding along lines (0 = off)')
    a = ap.parse_args()
    c = json.load(open(a.cage)); tgt = trimesh.load(a.target, process=False, force='mesh')
    lines = json.load(open(a.lines)) if a.lines else None
    out, X, Tri, st = fit(c, tgt, lines, a.mirror_x, a.iters, a.level, a.fairness, hold=a.hold)
    json.dump(out, open(a.out, 'w')); np.savez(os.path.splitext(a.out)[0] + '_limit.npz', X=X, Tri=Tri)
    print(json.dumps(st))
