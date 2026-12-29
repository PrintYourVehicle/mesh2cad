#!/usr/bin/env python3
"""Cage -> STEP with FEW, LARGE, EXACT B-spline faces.

usage: large_faces.py cage.json out.step [--tol 0.03] [--sew 0.05] [--nets nets.npz]

Where a cage is regular (4 quads round every point, no crease) its own points are the control net of one uniform bicubic B-spline. So a whole door side
can be one exact face, with nothing interpolated and no seams for zebra to break at. The script covers the cage with the largest rectangles it can grow,
compares every cell with the true Catmull-Clark limit, and falls back to one interpolated patch per quad where a plain net is not exact (beside poles, and
where a fading crease ends). Creases are always face borders.
--nets saves the control nets (net_0, net_1 ... with one ghost row all round; patch_0 ... for single patches) for trimming panels out of them."""
import argparse, collections, json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.interpolate import BSpline, make_interp_spline
from cage_to_nurbs_step import limit_grids


class Cage:
    def __init__(s, c):
        s.F = [list(map(int, q)) for q in c['F']]; s.P = np.array(c['P'], float); s.e = {}
        for f, q in enumerate(s.F):
            assert len(q) == 4, 'the cage must be all quads'
            for k in range(4):
                h = (q[k], q[(k + 1) % 4]); assert h not in s.e, 'the quads do not all face the same way'; s.e[h] = (f, k)
        s.cr = {frozenset(map(int, e)) for e in c.get('crease', [])}

    def v(s, o): f, k = o; q = s.F[f]; return [q[(k + i) % 4] for i in range(4)]          # corners (i,j) (i+1,j) (i+1,j+1) (i,j+1) of an oriented cell

    def go(s, o, d):
        """the neighbour of an oriented cell in direction +u +v -u -v (0..3), oriented the same way; None at an open edge or a crease"""
        q = s.v(o); a, b = [(q[1], q[2]), (q[2], q[3]), (q[3], q[0]), (q[0], q[1])][d]
        if frozenset((a, b)) in s.cr or (b, a) not in s.e: return None
        f, m = s.e[(b, a)]; return f, (m + [1, 0, -1, -2][d]) % 4

    def grow(s, seed, free):
        cell = {(0, 0): (seed, 0)}; lo = [0, 0]; hi = [0, 0]; used = {seed}; alive = [0, 1, 2, 3]
        while alive:
            for d in list(alive):
                ax = d % 2; sg = 1 if d < 2 else -1; line = [((hi if sg > 0 else lo)[ax], t) if ax == 0 else (t, (hi if sg > 0 else lo)[ax]) for t in range(lo[1 - ax], hi[1 - ax] + 1)]
                new = [s.go(cell[q], d) for q in line]
                if None in new or any(f not in free or f in used for f, _ in new) or len({f for f, _ in new}) < len(new) or any(s.go(a, 1 - ax) != b for a, b in zip(new, new[1:])): alive.remove(d); continue
                for q, o in zip(line, new): r = list(q); r[ax] += sg; cell[tuple(r)] = o; used.add(o[0])
                (hi if sg > 0 else lo)[ax] += sg
        return {(i - lo[0], j - lo[1]): o for (i, j), o in cell.items()}, hi[0] - lo[0] + 1, hi[1] - lo[1] + 1

    def net(s, cell, n, m):
        W = np.full((n + 3, m + 3, 3), np.nan)

        def put(i, j, o):
            for (a, b), v in zip(((0, 0), (1, 0), (1, 1), (0, 1)), s.v(o)):
                if np.isnan(W[i + a + 1, j + b + 1, 0]): W[i + a + 1, j + b + 1] = s.P[v]
        for (i, j), o in cell.items(): put(i, j, o)
        for (i, j), o in cell.items():                    # ghost row: the neighbours' points
            for d, (di, dj) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
                if (i + di, j + dj) in cell: continue
                g = s.go(o, d)
                if g is None: continue
                put(i + di, j + dj, g)
                for d2 in ((d + 1) % 4, (d + 3) % 4):
                    ei, ej = ((1, 0), (0, 1), (-1, 0), (0, -1))[d2]
                    if 0 <= i + ei < n and 0 <= j + ej < m: continue
                    h = s.go(g, d2)
                    if h is not None: put(i + di + ei, j + dj + ej, h)
        for A in (W, W.transpose(1, 0, 2)):               # past an open edge or a crease the row is extrapolated
            for a, b, c in ((0, 1, 2), (-1, -2, -3)): k = np.isnan(A[a, :, 0]); A[a, k] = 2 * A[b, k] - A[c, k]
        return W


def ev(W, u, v):
    n, m = W.shape[:2]; return np.einsum('qi,qj,ijk->qk', BSpline(np.arange(n + 4) - 3., np.eye(n), 3)(u), BSpline(np.arange(m + 4) - 3., np.eye(m), 3)(v), W, optimize=True)


def split(c, tol=.03, tries=60):
    C = Cage(c); X, G = limit_grids(c, 4); h = len(G[0]) // 2; free = set(range(len(C.F))); single = []; out = []; rng = np.random.default_rng(0); worst = 0
    uv = np.array([[.5, .5], [0, 0], [1, 0], [1, 1], [0, 1], [.5, 0], [1, .5], [.5, 1], [0, .5]])
    lim = np.array([X[[g[h, h], g[0, 0], g[-1, 0], g[-1, -1], g[0, -1], g[h, 0], g[-1, h], g[h, -1], g[0, h]]] for g in G])

    def bad(cell, n, m):
        W = C.net(cell, n, m); K = list(cell); q = np.array(K, float); p = ev(W, (q[:, None, 0] + uv[None, :, 0]).ravel(), (q[:, None, 1] + uv[None, :, 1]).ravel()).reshape(len(K), 9, 3); e = []
        for x, k in zip(p, K):
            f, r = cell[k]; L = lim[f]; o = [0] + [1 + (r + i) % 4 for i in range(4)] + [5 + (r + i) % 4 for i in range(4)]; e.append(np.linalg.norm(x - L[o], axis=1).max())
        return W, np.array(e), K
    # cells no plain net can reproduce, even inside the largest possible net
    for f in list(free):
        W, e, _ = bad({(0, 0): (f, 0)}, 1, 1)
        if e[0] > tol: free.discard(f); single.append(f)
    while free:
        best = None
        for f in rng.permutation(sorted(free))[:tries]:
            g = C.grow(int(f), free)
            if best is None or g[1] * g[2] > best[1] * best[2]: best = g
        W, e, K = bad(*best)
        if e.max() > tol:
            for k in np.array(K)[e > tol]: f = best[0][tuple(k)][0]; free.discard(f); single.append(f)
            continue
        worst = max(worst, e.max()); out.append(W); free -= {o[0] for o in best[0].values()}
    return out, [X[G[f][::2, ::2]] for f in single], worst


def write(nets, patches, path, sew=.05):
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.collections import Array1_double, Array1_int, Array2_gp_Pnt
    from OCP.Geom import Geom_BSplineSurface
    from OCP.gp import gp_Pnt
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer

    def surf(C, tu, tv):
        n, m = C.shape[:2]; A = Array2_gp_Pnt(1, n, 1, m); [A.SetValue(i + 1, j + 1, gp_Pnt(*map(float, C[i, j]))) for i in range(n) for j in range(m)]

        def kn(t):
            k, r = np.unique(t, return_counts=True); K = Array1_double(1, len(k)); M = Array1_int(1, len(k)); [(K.SetValue(i + 1, float(a)), M.SetValue(i + 1, int(b))) for i, (a, b) in enumerate(zip(k, r))]; return K, M
        (a, b), (d, e) = kn(tu), kn(tv); return Geom_BSplineSurface(A, a, d, b, e, 3, 3)
    sw = BRepBuilderAPI_Sewing(sew)
    for W in nets: n, m = W.shape[:2]; s = surf(W, np.arange(n + 4) - 3., np.arange(m + 4) - 3.); s.Segment(0., float(n - 3), 0., float(m - 3)); sw.Add(BRepBuilderAPI_MakeFace(s, 1e-6).Face())
    for g in patches:
        t = np.linspace(0, 1, len(g)); a = make_interp_spline(t, g, 3); b = make_interp_spline(t, a.c.transpose(1, 0, 2), 3); sw.Add(BRepBuilderAPI_MakeFace(surf(b.c.transpose(1, 0, 2), a.t, b.t), 1e-6).Face())
    sw.Perform(); sh = sw.SewedShape(); w = STEPControl_Writer(); w.Transfer(sh, STEPControl_AsIs); w.Write(path); return sw.NbFreeEdges(), sw.NbMultipleEdges(), BRepCheck_Analyzer(sh).IsValid()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('cage'); ap.add_argument('out'); ap.add_argument('--tol', type=float, default=.03); ap.add_argument('--sew', type=float, default=.05); ap.add_argument('--nets'); a = ap.parse_args()
    c = json.load(open(a.cage)); N, S, w = split(c, a.tol); fr, mu, ok = write(N, S, a.out, a.sew)
    if a.nets: np.savez(a.nets, **{f'net_{i}': W for i, W in enumerate(N)}, **{f'patch_{i}': g for i, g in enumerate(S)})
    print(f"{len(c['F'])} quads -> {len(N)} exact faces + {len(S)} single patches = {len(N) + len(S)}; exact faces off the limit surface by at most {w:.4f} mm; open edges {fr}, edges shared by 3+ {mu}, valid {ok}"); print('now run open_edges.py on', a.out)
