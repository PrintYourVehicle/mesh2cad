#!/usr/bin/env python3
"""Feature (character) curves from a mesh: edge chains by bend angle with hysteresis, contrast and multi-scale tests,
duplicate merging, end snapping; B-spline fit; written as STEP curves + JSON (kind: boundary/sharp/crease/soft, raw vertex chain).
usage: feature_curves.py skin.obj name [mirror_x]   -> name_curves.stp, name_curves.json"""
# Feature-curve extraction from a game / scan triangle mesh (first version, built on the GT3 hood).
#
# Idea (from how car surfaces are reverse-engineered by hand): the designer's curve network is what matters; once the
# curves are right, the surfaces between them are easy. Game meshes are modelled with edge loops that run along the
# design lines, so the curves are hiding in the mesh as chains of edges where the surface bends.
#
#  1. boundary curves   : the outline and every opening, taken from the cleaned skin (turned-down strips peeled)
#  2. feature curves    : chains of mesh edges whose dihedral angle is above a low threshold, grown with hysteresis
#                         (start >= T_HI, continue >= T_LO) and always continuing in the straightest direction, so a
#                         soft blend boundary (6-15 deg per edge) is followed as well as a sharp crease
#  3. classification    : 'sharp' (mean dihedral >= 30), 'soft' (blend / tangency boundary), 'boundary'
#  4. clean-up          : short chains, chains that run along a boundary, and zig-zags are dropped; chains that meet
#                         end to end with a small turn are joined; ends are snapped to the curve they touch
#  5. fitting           : every polyline becomes a cubic B-spline (closed where the chain is closed), smoothed so the
#                         fit stays within a set tolerance of the mesh points
#  6. output            : STEP file of B-spline curves (opens in Rhino, SolidCraft, any CAD), JSON, Blender preview
import sys, os, json, numpy as np, collections, trimesh
from scipy.interpolate import splprep, splev
def boundary_loops(m):
    """Boundary loops of a triangle mesh as vertex index arrays (edges used by one face, chained)."""
    import collections
    b = trimesh.grouping.group_rows(m.edges_sorted, require_count=1); E = m.edges_sorted[b]
    adj = collections.defaultdict(list)
    for a, c in E: adj[a].append(c); adj[c].append(a)
    seen, loops = set(), []
    for s0 in adj:
        if s0 in seen: continue
        loop = [s0]; seen.add(s0); prev, cur = None, s0
        while True:
            nx = [n for n in adj[cur] if n != prev and (n not in seen or (n == s0 and len(loop) > 2))]
            if not nx or nx[0] == s0: break
            loop.append(nx[0]); seen.add(nx[0]); prev, cur = cur, nx[0]
        loops.append(np.array(loop))
    return loops

T_HI, T_LO, MIN_LEN, TURN_MAX, TOL = 3.5, 2.5, 60.0, 40.0, 0.4
CONTRAST, SHARP_KEEP, DUP_MM, SNAP_MM, COARSE_MM = 2.0, 10.0, 4.0, 10.0, 8.0

def chains_from_edges(V, E, ang):
    adj = collections.defaultdict(list)
    for (a, b), t in zip(E, ang): adj[a].append((b, t)); adj[b].append((a, t))
    used = set()
    def key(a, b): return (a, b) if a < b else (b, a)
    strong = set(v for (a, b), t in zip(E, ang) if t >= 10.0 for v in (a, b))
    def step(prev, cur, ref):
        if ref < 10.0 and cur in strong: return None
        d0 = V[cur] - V[prev]; d0 /= np.linalg.norm(d0)
        best, bt = None, -1
        for nb, t in adj[cur]:
            if key(cur, nb) in used or t < max(T_LO, 0.6 * ref): continue
            d1 = V[nb] - V[cur]; d1 /= np.linalg.norm(d1)
            turn = np.degrees(np.arccos(np.clip(d0 @ d1, -1, 1)))
            if turn < TURN_MAX and d0 @ d1 > bt: best, bt = nb, d0 @ d1
        return best
    order = np.argsort(-ang); chains = []
    for i in order:
        a, b = E[i]
        if ang[i] < T_HI or key(a, b) in used: continue
        used.add(key(a, b)); fwd = [a, b]; ref = ang[i]; angs = [ang[i]]
        while True:
            n = step(fwd[-2], fwd[-1], np.median(angs))
            if n is None: break
            angs.append(next(t for nb, t in adj[fwd[-1]] if nb == n)); used.add(key(fwd[-1], n)); fwd.append(n)
            if n == fwd[0]: break
        bwd = [b, a]
        if fwd[-1] != fwd[0]:
            while True:
                n = step(bwd[-2], bwd[-1], np.median(angs))
                if n is None: break
                angs.append(next(t for nb, t in adj[bwd[-1]] if nb == n)); used.add(key(bwd[-1], n)); bwd.append(n)
        chains.append(bwd[::-1][:-2] + fwd if len(bwd) > 2 else fwd)
    return chains

def fit_bspline(P, closed):
    P = np.asarray(P, float)
    if closed and np.linalg.norm(P[0] - P[-1]) < 1e-6: P = P[:-1]
    # resample densely along the polyline so knots are spread by arc length
    seg = np.linalg.norm(np.diff(np.vstack([P, P[:1]]) if closed else P, axis=0), axis=1)
    L = seg.sum(); n = max(8, int(L / 4))
    s = np.r_[0, np.cumsum(seg)]; Pc = np.vstack([P, P[:1]]) if closed else P
    t = np.linspace(0, L, n, endpoint=not closed); R = np.column_stack([np.interp(t, s, Pc[:, k]) for k in range(3)])
    for smooth in [len(R) * (TOL * 0.5) ** 2, len(R) * (TOL * 0.25) ** 2, 0.0]:
        try:
            tck, u = splprep(R.T, s=smooth, per=1 if closed else 0, k=3)
        except Exception:
            continue
        Q = np.array(splev(np.linspace(0, 1, max(2000, int(L * 4))), tck)).T   # 0.25 mm sampling
        from scipy.spatial import cKDTree as _K
        dev = _K(Q).query(R)[0]          # every chain point -> fitted curve
        if dev.max() < 1.0: return tck, float(dev.max())
    return tck, float(dev.max())
    return tck, float(dev.max())

def run(skin, out_prefix, mirror_x=None):
    V = np.asarray(skin.vertices); E = skin.face_adjacency_edges; ang = np.degrees(skin.face_adjacency_angles)
    loops = boundary_loops(skin); bset = set(np.concatenate(loops))
    curves = []
    for l in loops:
        curves.append(dict(kind='boundary', pts=V[l].tolist(), closed=True))
    ea = {(min(a, b), max(a, b)): t for (a, b), t in zip(E, ang)}
    # scale test for weak lines: a real soft line still bends when the surface normal is averaged over a
    # ~R mm patch, and it bends MORE across the line than the surface does further out on either side.
    # A facet edge of a low-poly mesh disappears under averaging, and a uniformly curved panel bends the same
    # everywhere, so both fail.
    FC = skin.triangles_center; FN = skin.face_normals; FA = skin.area_faces
    from scipy.spatial import cKDTree as _K; tf = _K(FC)
    def nrm(X, R):
        out = []; bad = ~np.isfinite(X).all(1); X = np.where(bad[:, None], 0.0, X)
        X = skin.nearest.on_surface(X)[0]; X[bad] = 1e9      # walk onto the surface before averaging
        for x, idx in zip(X, tf.query_ball_point(X, R)):
            if len(idx) < 6:
                if not np.isfinite(x).all() or x[0] > 1e8: out.append(np.full(3, np.nan)); continue
                idx = list(tf.query(x, 6)[1])        # coarse region: use the 6 nearest faces instead
            v = (FN[idx] * FA[idx, None]).sum(0); out.append(v / (np.linalg.norm(v) + 1e-12))
        return np.array(out)
    def angd(a, b): return np.degrees(np.arccos(np.clip((a * b).sum(1), -1, 1)))
    def scale_test(P, R):
        P = np.asarray(P); L = np.linalg.norm(np.diff(P, axis=0), axis=1); s_ = np.r_[0, np.cumsum(L)]
        t = np.linspace(0, s_[-1], max(8, int(s_[-1] / 10)))[1:-1]
        X = np.column_stack([np.interp(t, s_, P[:, k]) for k in range(3)])
        if len(X) < 2: return False
        T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
        N = nrm(X, R); N = np.nan_to_num(N); S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-12
        n1, n2, f1, f2 = nrm(X + 1.5 * R * S, R), nrm(X - 1.5 * R * S, R), nrm(X + 4.5 * R * S, R), nrm(X - 4.5 * R * S, R)
        near = angd(n1, n2); far = np.fmin(angd(n1, f1), angd(n2, f2))   # one calm side is enough (blend start)
        ok = np.isfinite(near) & np.isfinite(far)
        if ok.sum() < 2:
            if os.environ.get('DBG'): print('DBGX len %.0f mid %s nsamp %d ok %d' % (s_[-1], np.round(P[len(P)//2]).tolist(), len(X), ok.sum()))
            return False
        near, far = np.median(near[ok]), np.median(far[ok])
        if os.environ.get('DBG'): print('DBG R %.0f len %.0f mid %s near %.2f far %.2f' % (R, s_[-1], np.round(P[len(P)//2]).tolist(), near, far))
        return near > 1.8 and near > 1.6 * far
    mids = V[E].mean(1); from scipy.spatial import cKDTree; tm = cKDTree(mids)
    bpts = np.vstack([np.linspace(V[a], V[b], 6) for l in loops for a, b in zip(l, np.roll(l, -1))]); tb = cKDTree(bpts)
    cand = []
    for c in chains_from_edges(V, E, ang):
        P = V[c]; L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
        if L < MIN_LEN or np.mean([v in bset for v in c]) > 0.5: continue
        a_ = np.array([ea.get((min(x, y), max(x, y)), 0) for x, y in zip(c[:-1], c[1:])])
        if np.mean(a_) < SHARP_KEEP and np.median(tb.query(P)[0]) < 15.0: continue
        a_ = np.array([ea.get((min(x, y), max(x, y)), 0) for x, y in zip(c[:-1], c[1:])])
        # contrast: a real design line bends much more than the surface around it (a uniformly curved panel
        # also has bent edges, but every parallel edge loop bends about the same)
        own = set((min(x, y), max(x, y)) for x, y in zip(c[:-1], c[1:]))
        nb = tm.query_ball_point(P, 40.0); nb = set(j for l in nb for j in l)
        around = [ang[j] for j in nb if (min(E[j]), max(E[j])) not in own]
        bg = np.median(around) if around else 0.0
        ratio = np.mean(a_) / max(bg, 0.3)
        if np.mean(a_) < SHARP_KEEP and ratio < CONTRAST: continue
        seg_med = np.median(np.linalg.norm(np.diff(P, axis=0), axis=1))
        # coarse mesh (long edges) -> a weak bend may just be a facet row; require it to survive averaging
        if np.mean(a_) < SHARP_KEEP and not (scale_test(P, 12.0) or scale_test(P, 25.0)): continue
        cand.append(dict(kind='sharp' if np.mean(a_) >= 30 else ('crease' if np.mean(a_) >= SHARP_KEEP else 'soft'), pts=P.tolist(), closed=bool(c[0] == c[-1]),
                         mean_angle=float(np.mean(a_)), contrast=float(ratio), length=float(L)))
    # duplicates: a chain lying within DUP_MM of a stronger one (parallel edge loops of one rounded feature)
    cand.sort(key=lambda d: -d['mean_angle'] * d['length'])
    kept = []
    for cv in cand:
        P = np.array(cv['pts'])
        dup = any(np.median(cKDTree(np.array(k['pts'])).query(P)[0]) < DUP_MM for k in kept)
        if not dup: kept.append(cv)
    # snap open ends onto the curve they nearly touch, so the network is connected
    allc = [np.array(c['pts']) for c in curves] + [np.array(k['pts']) for k in kept]
    for i, cv in enumerate(kept):
        if cv['closed']: continue
        P = np.array(cv['pts'])
        for end in (0, -1):
            best = None
            for j, Q in enumerate(allc):
                if j == len(curves) + i: continue
                d, k = cKDTree(Q).query(P[end])
                if d < SNAP_MM and (best is None or d < best[0]): best = (d, Q[k])
            if best is not None: P[end] = best[1]
        cv['pts'] = P.tolist()
    curves += kept
    if mirror_x is not None:   # keep the left half, mirror it: curves stay exactly symmetric
        keep = []
        for cv in curves:
            P = np.array(cv['pts'])
            if cv['kind'] == 'boundary' or P[:, 0].mean() <= mirror_x: keep.append(cv)
            if cv['kind'] != 'boundary' and P[:, 0].mean() <= mirror_x and P[:, 0].max() < mirror_x - 5:
                Pm = P.copy(); Pm[:, 0] = 2 * mirror_x - Pm[:, 0]; keep.append(dict(cv, pts=Pm.tolist()))
        curves = keep
    for cv in curves:
        tck, dev = fit_bspline(cv['pts'], cv['closed']); cv['tck'] = tck; cv['fit_dev_max'] = dev
    return curves

def export_step(curves, path):
    from OCP.Geom import Geom_BSplineCurve
    from OCP.collections import Array1_gp_Pnt as TColgp_Array1OfPnt, Array1_double as TColStd_Array1OfReal, Array1_int as TColStd_Array1OfInteger
    from OCP.gp import gp_Pnt
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
    from OCP.BRep import BRep_Builder
    from OCP.TopoDS import TopoDS_Compound
    from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
    b = BRep_Builder(); comp = TopoDS_Compound(); b.MakeCompound(comp); n = 0
    for cv in curves:
        (t, c, k), per = cv['tck'], cv['closed']
        c = np.array(c).T
        if per:   # scipy periodic spline: clamp it by sampling and refitting as an open spline through a closed polyline
            Q = np.array(splev(np.linspace(0, 1, 200), cv['tck'])).T; Q[-1] = Q[0]
            tck, _ = splprep(Q.T, s=0, k=3); t, c, k = tck; c = np.array(c).T
        nc = len(t) - k - 1; c = c[:nc]
        ut, mult = np.unique(np.round(t, 12), return_counts=True)
        poles = TColgp_Array1OfPnt(1, nc)
        for i, p in enumerate(c): poles.SetValue(i + 1, gp_Pnt(*map(float, p)))
        kn = TColStd_Array1OfReal(1, len(ut)); mu = TColStd_Array1OfInteger(1, len(ut))
        for i, (u_, m_) in enumerate(zip(ut, mult)): kn.SetValue(i + 1, float(u_)); mu.SetValue(i + 1, int(m_))
        crv = Geom_BSplineCurve(poles, kn, mu, k)
        b.Add(comp, BRepBuilderAPI_MakeEdge(crv).Edge()); n += 1
    w = STEPControl_Writer(); w.Transfer(comp, STEPControl_AsIs); w.Write(path); return n

if __name__ == '__main__':
    # usage: extract_curves.py                      -> GT3 hood (default)
    #        extract_curves.py skin.obj name [mirror_x]
    if len(sys.argv) < 3:
        raise SystemExit('usage: feature_curves.py skin.obj name [mirror_x]   (env SKIP_SOFT=1 drops soft lines on coarse meshes)')
    skin = trimesh.load(sys.argv[1], process=False, force='mesh'); name = sys.argv[2]
    mx = float(sys.argv[3]) if len(sys.argv) > 3 else None
    curves = run(skin, name, mirror_x=mx)
    if os.environ.get('SKIP_SOFT'): curves = [c for c in curves if c['kind'] != 'soft']   # low-poly source: soft = facet noise
    n = export_step(curves, f'{name}_curves.stp')
    summ = collections.Counter(c['kind'] for c in curves)
    print(name, 'curves:', dict(summ), 'written to STEP:', n, '| max fit deviation %.2f mm' % max(c['fit_dev_max'] for c in curves))
    json.dump([dict(kind=c['kind'], closed=c['closed'], pts=np.array(splev(np.linspace(0, 1, 300), c['tck'])).T.tolist(),
                    raw=c['pts'], length=c.get('length'), mean_angle=c.get('mean_angle')) for c in curves], open(f'{name}_curves.json', 'w'))
