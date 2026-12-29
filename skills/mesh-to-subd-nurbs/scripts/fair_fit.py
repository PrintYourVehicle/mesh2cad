#!/usr/bin/env python3
"""Fit a cage for smooth highlights: the general form of experiment 07's skin fit. Use it for a whole outer skin, or any large visible panel.

usage: fair_fit.py cage.json out.json --target a.obj [b.obj ...] [--lam 1] [--iters 8] [--mirror-x 0]
                   [--edge-margin 25] [--zones zones.json] [--keep keep.json] [--level 3]

Differences from fit_subd_cage.py:
- targets are only the mesh's VERTICES. A flat facet between two vertices is an artefact of the game mesh, so nothing is pulled onto it;
- vertices that disagree with their neighbours lose weight (robust), and vertices whose normal does not fit are ignored;
- the smoothing term is the CHANGE of curvature along every grid line (third differences), not curvature itself. Round shapes stay round;
- points may move along the surface normal but hardly slide sideways, so the rows stay where you drew them.
Grid lines are found by walking straight through ordinary (4-edge) vertices; they stop at poles, at open edges, and where they cross a crease.

--lam          smoothing strength. Start at 1. Double it until zebra is calm, then look at the deviation and at line_sharpness.py. It costs fit.
--edge-margin  mm; mesh vertices closer than this to an open edge of a target are ignored (rolled edges, lips, flanges). 0 to use them all.
--zones        [{"min":[x,y,z],"max":[x,y,z],"lam":4}, ...] multiplies the smoothing inside a box. <1 keeps more shape (a crisp fold, a tight corner).
--keep         [vertex, vertex, ...] the points of the two or three close rows that carry each character line. Smoothing ACROSS those rows is almost
               switched off (x0.0004), along them it stays. Without this the line is rounded away.
--mirror-x     the car's centre plane; keeps left and right identical. Works on `mir` in the cage, or finds the pairs by position.

Writes out.json (same cage, new points) and out_limit.npz (X, Tri, the fitted surface). A line that must stay sharp needs its own close row
(two rows for a radius) or a crease: smoothing removes any fold that no row runs along."""
import argparse, collections, json, os, sys, numpy as np, trimesh, scipy.sparse as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from fit_subd_cage import limit_operator


def grid_lines(F, nv, crease=()):
    """every line that runs straight through 4-edge vertices, as lists of vertex indices"""
    ef = collections.defaultdict(list); vf = collections.defaultdict(list); ve = collections.defaultdict(set)
    for f, q in enumerate(F):
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]; ef[frozenset((a, b))].append(f); vf[a].append(f); ve[a].add(b); ve[b].add(a)
    bnd = {e for e, f in ef.items() if len(f) == 1}; hard = {frozenset(map(int, e)) for e in crease}

    def across(u, v):
        """walk edge u-v on through v"""
        e = frozenset((u, v)); nb = ve[v]; on_b = [w for w in nb if frozenset((v, w)) in bnd]
        if e in bnd: o = [w for w in on_b if w != u]; return o[0] if len(o) == 1 and len(vf[v]) == 2 and (e in hard) == (frozenset((v, o[0])) in hard) else None
        if on_b or len(nb) != 4: return None
        near = {w for f in ef[e] for w in F[f]}; o = [w for w in nb if w not in near]
        if len(o) != 1: return None
        side = [w for w in nb if w != u and w != o[0]]
        return None if any(frozenset((v, w)) in hard for w in side) else o[0]
    seen = set(); out = []
    for e in list(ef):
        if e in seen: continue
        u, v = tuple(e); L = [u, v]; seen.add(e)
        for _ in range(2):
            while True:
                w = across(L[-2], L[-1])
                if w is None or frozenset((L[-1], w)) in seen: break
                seen.add(frozenset((L[-1], w))); L.append(w)
            L.reverse()
        if len(L) >= 4: out.append(L)
    return out


def pairs(c, P, cx):
    q = P * [-1, 1, 1] + [2 * cx, 0, 0]
    if c.get('mir'):                                      # `mir` may list only one half
        m = np.full(len(P), -1); h = np.array(c['mir']); m[:len(h)] = h; m[h] = np.arange(len(h))
        if (m < 0).any(): raise SystemExit('`mir` does not name a partner for every point')
    else:
        d, m = cKDTree(P).query(q)
        if d.max() > 5: raise SystemExit(f'the cage is not symmetric about x={cx}: point {d.argmax()} is {d.max():.1f} mm from its mirror')
    if (m[m] != np.arange(len(P))).any(): raise SystemExit('the mirror pairs are not one to one')
    return m


def targets(files, margin):
    V, N, A = [], [], []
    for f in files:
        m = trimesh.load(f, process=False, force='mesh'); m.merge_vertices(); a = np.zeros(len(m.vertices)); np.add.at(a, m.faces.ravel(), np.repeat(m.area_faces / 3, 3)); ok = a > 0
        if margin:
            u, c = np.unique(m.edges_sorted, axis=0, return_counts=True); b = m.vertices[u[c == 1]]
            if len(b): ok &= cKDTree(np.vstack([np.linspace(p, q, max(2, int(np.linalg.norm(q - p) / 2) + 1)) for p, q in b])).query(m.vertices)[0] > margin
        V.append(m.vertices[ok]); N.append(np.array(m.vertex_normals)[ok]); A.append(np.clip(a[ok], 20, 9000))
    return np.vstack(V), np.vstack(N), np.concatenate(A)


def fit(c, files, lam=1., iters=8, level=3, mirror_x=None, margin=25., zones=(), keep=(), slide=9., log=print):
    P = np.array(c['P'], float); F = [list(map(int, q)) for q in c['F']]; n = len(P); cs = c.get('crease_s'); cs = None if cs is None else [np.inf if s >= 10 else float(s) for s in cs]
    T, Q, _, _ = limit_operator(n, F, c.get('crease', []), c.get('corners', []), level, cs); Q = np.array(Q); Tri = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    if mirror_x is None: S = sp.eye(3 * n, format='csr'); own = np.arange(n); off = np.zeros(3 * n)
    else:
        m = pairs(c, P, mirror_x); own = np.where((np.arange(n) == m) | (P[:, 0] > P[m, 0]))[0]; r, k, v = [], [], []; off = np.zeros(3 * n)
        for j, i in enumerate(own):                      # unknowns are x - mirror_x, y, z of one side
            for d in range(3):
                if d == 0 and m[i] == i: continue
                r.append(3 * i + d); k.append(3 * j + d); v.append(1.)
                if m[i] != i: r.append(3 * m[i] + d); k.append(3 * j + d); v.append(-1. if d == 0 else 1.)
        off[::3] = mirror_x; S = sp.csr_matrix((v, (r, k)), shape=(3 * n, 3 * len(own)))
    full = lambda p: (S @ p + off).reshape(-1, 3); p = (P - off.reshape(-1, 3))[own].ravel(); p0 = p.copy(); TS = (sp.kron(T, sp.eye(3), format='csr') @ S).tocsr(); To = np.repeat(np.asarray(T.sum(1)).ravel(), 3) * np.tile(off[:3], T.shape[0])
    K = np.zeros(n, bool); K[list(keep)] = True; V, N, A = targets(files, margin); lines = grid_lines(F, n, c.get('crease', [])); log(f'{n} cage points, {len(F)} quads, {len(lines)} grid lines, {len(V)} target vertices')
    for it in range(iters):
        X = (TS @ p + To).reshape(-1, 3); st = trimesh.Trimesh(X, Tri, process=False); cp, d, ti = trimesh.proximity.closest_point(st, V); fn = st.face_normals[ti]; sd = np.einsum('ij,ij->i', V - cp, fn)
        ok = (d < [40, 20, 12, 8][min(it, 3)]) & (np.abs(np.einsum('ij,ij->i', fn, N)) > .8); w = np.where(ok, 1 / (1 + (sd / [20, 8, 4, 2.5][min(it, 3)]) ** 2), 0) * np.sqrt(A)
        bc = trimesh.triangles.points_to_barycentric(st.triangles[ti], cp); tr = Tri[ti]; m_ = len(V)
        R = sp.csr_matrix((np.concatenate([bc[:, j] * fn[:, k] * w for j in range(3) for k in range(3)]), (np.tile(np.arange(m_), 9), np.concatenate([3 * tr[:, j] + k for j in range(3) for k in range(3)]))), shape=(m_, 3 * len(X)))
        rows = [R @ TS]; rhs = [w * np.einsum('ij,ij->i', V, fn) - R @ To]; Pf = full(p); I, J, W, ne = [], [], [], 0
        for L in lines:                                  # third divided difference over every 4 consecutive points
            L = np.array(L); s = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(Pf[L], axis=0), axis=1), 3))]
            for q in range(len(L) - 3):
                t = s[q:q + 4]; co = np.array([6 / np.prod([t[i] - t[j] for j in range(4) if j != i]) for i in range(4)]); x = Pf[L[q:q + 4]].mean(0); z = 1.
                for b in zones:
                    if (x >= b['min']).all() and (x <= b['max']).all(): z *= b['lam']
                if 2 <= K[L[q:q + 4]].sum() <= 3: z *= 4e-4
                I += [ne] * 4; J += L[q:q + 4].tolist(); W += (co * np.sqrt(3e8 * lam * z * (t[3] - t[0]) * 30)).tolist(); ne += 1
        G = sp.kron(sp.csr_matrix((W, (I, J)), shape=(ne, n)), sp.eye(3), format='csr'); rows.append(G @ S); rhs.append(-(G @ off))
        vn = trimesh.Trimesh(Pf, np.vstack([np.array(F)[:, [0, 1, 2]], np.array(F)[:, [0, 2, 3]]]), process=False).vertex_normals[own]; h = np.where(np.abs(vn[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); t1 = np.cross(vn, h); t1 /= np.linalg.norm(t1, axis=1)[:, None]; k = len(own)
        for t in (t1, np.cross(vn, t1)):
            D = sp.csr_matrix(((t * slide).T.ravel(), (np.tile(np.arange(k), 3), np.concatenate([3 * np.arange(k) + j for j in range(3)]))), shape=(k, 3 * k)); rows.append(D); rhs.append(D @ p0)
        rows.append(sp.eye(3 * k) * .05); rhs.append(.05 * p); M = sp.vstack(rows).tocsr(); p = spsolve((M.T @ M).tocsc(), M.T @ np.concatenate(rhs)); g = np.abs(sd[ok])
        log(f'round {it + 1}: {ok.sum()} vertices used, before this round p50 {np.median(g):.2f}  p90 {np.percentile(g, 90):.2f}  p99 {np.percentile(g, 99):.2f} mm')
    return full(p), (TS @ p + To).reshape(-1, 3), Tri, Q


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('cage'); ap.add_argument('out'); ap.add_argument('--target', nargs='+', required=True)
    ap.add_argument('--lam', type=float, default=1.); ap.add_argument('--iters', type=int, default=8); ap.add_argument('--level', type=int, default=3); ap.add_argument('--mirror-x', type=float); ap.add_argument('--edge-margin', type=float, default=25.); ap.add_argument('--zones'); ap.add_argument('--keep'); a = ap.parse_args()
    c = json.load(open(a.cage)); P, X, Tri, Q = fit(c, a.target, a.lam, a.iters, a.level, a.mirror_x, a.edge_margin, json.load(open(a.zones)) if a.zones else (), json.load(open(a.keep)) if a.keep else ())
    c['P'] = P.tolist(); json.dump(c, open(a.out, 'w')); np.savez(a.out.replace('.json', '') + '_limit.npz', X=X, Tri=Tri, Q=Q); print('wrote', a.out)
