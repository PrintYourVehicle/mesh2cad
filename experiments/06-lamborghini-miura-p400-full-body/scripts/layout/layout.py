# Patch-layout builder for SubD cages on general panels (experiment 06).
#
# The hood (experiment 05) was close to a height field, so its grid was drawn in top view. Car panels wrap round (a front
# clam goes from bonnet to wing to nose), so here every panel half is flattened with LSCM (conformal: angles are kept), and the
# layout is designed on that flat map:
#   nodes   - named points on the map (optionally snapped to an edge of the panel or to a feature line)
#   edges   - between two nodes, following the panel's edge ('bnd'), a feature line ('chain'), or a straight / via-point
#             line ('line'); each edge has a number of cage segments and optionally a crease tag + sharpness
#   patches - four edges in a cycle; filled with a regular grid (Coons interpolation on the map), opposite edges have
#             equal segment counts, so patches meet without T-junctions
# Openings are simply left without a patch. The half is mapped back to 3D through the flat map (barycentric), mirrored about
# x = 0 if the panel crosses the centre, and written as a cage JSON + crease-target lines JSON for the fitter.
import json, collections, numpy as np, trimesh, igl
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.tri as mtri

def boundary_loops(F):
    """All boundary loops of a triangle mesh, as ordered vertex index arrays (oriented like the faces), longest first."""
    nxt = {}
    E = collections.Counter(tuple(sorted((f[i], f[(i + 1) % 3]))) for f in F for i in range(3))
    for f in F:
        for i in range(3):
            a, b = f[i], f[(i + 1) % 3]
            if E[tuple(sorted((a, b)))] == 1: nxt[a] = b
    loops, seen = [], set()
    for s in nxt:
        if s in seen: continue
        l = [s]; seen.add(s); v = nxt[s]
        while v != s and v not in seen: l.append(v); seen.add(v); v = nxt.get(v, s)
        loops.append(np.array(l))
    return sorted(loops, key=len, reverse=True)

class Panel:
    def __init__(self, name, mesh_file, half=True, keep_side=+1, sharp_deg=20.0, flip_uv=False, rot_deg=0.0):
        self.name = name
        m = trimesh.load(mesh_file, process=False, force='mesh'); m.merge_vertices()
        self.full = m.copy()
        if half: m = trimesh.intersections.slice_mesh_plane(m, [keep_side, 0, 0], [0, 0, 0], cap=False)
        m.merge_vertices(); m.remove_unreferenced_vertices()
        m = max(m.split(only_watertight=False), key=lambda p: p.area)
        self.m = m; self.half = half; self.side = keep_side
        V, F = np.asarray(m.vertices, float), np.asarray(m.faces)
        L = igl.boundary_loop(F); b = np.array([L[0], L[len(L) // 2]])
        UV, _ = igl.lscm(V, F, b, np.array([[0, 0], [1, 0]], float))
        UV *= np.linalg.norm(V[b[0]] - V[b[1]])
        U = UV - UV.mean(0); w, vv = np.linalg.eigh(U.T @ U); UV = U @ vv[:, ::-1]
        if flip_uv: UV[:, 1] *= -1
        if rot_deg:
            a = np.radians(rot_deg); UV = UV @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        # make the map's orientation match the mesh (so faces built on the map face outward after mapping)
        t = UV[F]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; area = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
        if np.median(area) < 0: UV[:, 1] *= -1
        self.V, self.F, self.UV = V, F, UV
        self.tri = mtri.Triangulation(UV[:, 0], UV[:, 1], F)
        t = UV[F]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; ar = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
        self.flipped = np.where(ar <= 0)[0]
        try: self.finder = self.tri.get_trifinder()
        except RuntimeError:                      # the map overlaps itself somewhere: brute-force point location instead
            from scipy.spatial import cKDTree
            cen = t.mean(1); kd = cKDTree(cen); A_, E1, E2 = t[:, 0], e1, e2
            def finder(x, y):
                out = np.full(len(np.atleast_1d(x)), -1)
                for i, q in enumerate(np.c_[np.atleast_1d(x), np.atleast_1d(y)]):
                    for ti in kd.query(q, k=min(24, len(cen)))[1]:
                        M_ = np.array([E1[ti], E2[ti]]).T
                        try: l = np.linalg.solve(M_, q - A_[ti])
                        except np.linalg.LinAlgError: continue
                        if l.min() >= -1e-9 and l.sum() <= 1 + 1e-9: out[i] = ti; break
                return out
            self.finder = finder
        self.loops = boundary_loops(F)
        # feature chains: mesh edges bending more than sharp_deg, chained through vertices of degree 2
        ang = np.degrees(m.face_adjacency_angles); ed = m.face_adjacency_edges
        self.edge_convex = {tuple(sorted(e)): bool(c) for e, c in zip(ed, m.face_adjacency_convex)}
        sel = ed[ang > sharp_deg]; self.edge_angle = {tuple(sorted(e)): a for e, a in zip(ed, ang)}
        adj = collections.defaultdict(list)
        for a, b2 in sel: adj[a].append(b2); adj[b2].append(a)
        seen = set(); chains = []
        def walk(s, n0):
            ch = [s, n0]; seen.add(tuple(sorted((s, n0))))
            while len(adj[ch[-1]]) == 2:
                nx = [q for q in adj[ch[-1]] if tuple(sorted((ch[-1], q))) not in seen]
                if not nx: break
                seen.add(tuple(sorted((ch[-1], nx[0])))); ch.append(nx[0])
            return ch
        for s in [v for v in adj if len(adj[v]) != 2] + list(adj):
            for n0 in adj[s]:
                if tuple(sorted((s, n0))) not in seen: chains.append(walk(s, n0))
        self.chains = [np.array(c) for c in chains if len(c) >= 3 or np.linalg.norm(V[c[0]] - V[c[-1]]) > 30]
        self.nodes, self.edges, self.patches = {}, {}, []

    # ---------- map <-> 3D
    def to3d(self, uv):
        uv = np.atleast_2d(np.asarray(uv, float)); t = self.finder(uv[:, 0], uv[:, 1]); out = np.zeros((len(uv), 3))
        for i, (p, ti) in enumerate(zip(uv, t)):
            if ti < 0:   # outside the map (e.g. a hair outside the edge): use the nearest map vertex's triangle
                ti = int(np.argmin(np.linalg.norm(self.UV[self.F].mean(1) - p, axis=1)))
            a, b, c = self.UV[self.F[ti]]; T = np.array([b - a, c - a]).T
            l = np.linalg.lstsq(T, p - a, rcond=None)[0]; w = np.array([1 - l.sum(), l[0], l[1]])
            out[i] = w @ self.V[self.F[ti]]
        return out
    exact_xyz = False                             # True: map position of the exact closest point on the surface (barycentric)
    def near_uv(self, xyz):
        if not self.exact_xyz: return self.UV[np.argmin(np.linalg.norm(self.V - np.asarray(xyz, float), axis=1))]
        cp, _, tid = trimesh.proximity.closest_point(self.m, [np.asarray(xyz, float)])
        a, b, c = self.V[self.F[tid[0]]]; T = np.array([b - a, c - a]).T
        l = np.linalg.lstsq(T, cp[0] - a, rcond=None)[0]; w = np.array([1 - l.sum(), l[0], l[1]])
        return w @ self.UV[self.F[tid[0]]]

    # ---------- layout definition
    def node(self, name, uv=None, xyz=None, snap=None, corner=False):
        if xyz is not None: uv = self.near_uv(xyz)
        uv = np.asarray(uv, float)
        if snap is not None:                      # 'bnd' or ('chain', i): move onto that polyline (nearest point)
            pts = self._snap_polys(snap); best = None
            for P_ in pts:
                for a, b in zip(P_[:-1], P_[1:]):
                    d = b - a; t = np.clip((uv - a) @ d / max(d @ d, 1e-12), 0, 1); q = a + t * d
                    dd = np.linalg.norm(q - uv)
                    if best is None or dd < best[0]: best = (dd, q)
            uv = best[1]
        self.nodes[name] = dict(uv=uv, corner=corner)
    def _snap_polys(self, snap):
        if snap == 'bnd': return [self.UV[np.r_[l, l[:1]]] for l in self.loops]
        if isinstance(snap, tuple) and snap[0] == 'chain': return [self.UV[self.chains[snap[1]]]]
        if isinstance(snap, tuple) and snap[0] == 'loop': l = self.loops[snap[1]]; return [self.UV[np.r_[l, l[:1]]]]
        if isinstance(snap, tuple) and snap[0] == 'poly': q = np.asarray(snap[1], float); return [np.vstack([q, q[:1]])]
        raise ValueError(snap)
    def edge(self, a, b, n, path='line', via=(), crease=None, sharp=10.0, long=False, loop=None, chain=None, poly=None):
        self.edges[(a, b)] = dict(a=a, b=b, n=n, path=path, via=[np.asarray(v, float) for v in via], crease=crease, sharp=sharp,
                                  long=long, loop=loop, chain=chain, poly=poly)
    def _sub_uv(self, poly, ua, ub):
        """Short way along a closed map polyline between the points nearest to ua and ub (dense, mapped to 3D)."""
        P_ = np.vstack([poly, poly[:1]]); seg = np.diff(P_, axis=0); s = np.r_[0, np.cumsum(np.linalg.norm(seg, axis=1))]; L = s[-1]
        def proj(u):
            best = (1e18, 0.0)
            for k, (a, d) in enumerate(zip(P_[:-1], seg)):
                t = np.clip((u - a) @ d / max(d @ d, 1e-12), 0, 1); dd = np.linalg.norm(a + t * d - u)
                if dd < best[0]: best = (dd, s[k] + t * (s[k + 1] - s[k]))
            return best[1]
        sa, sb = proj(ua), proj(ub); fwd = (sb - sa) % L; sg, span = (1, fwd) if fwd <= L - fwd else (-1, L - fwd)
        qs = np.linspace(0, span, max(8, int(span / 3)))
        uv = np.array([[np.interp((sa + sg * q) % L, s, P_[:, 0]), np.interp((sa + sg * q) % L, s, P_[:, 1])] for q in qs])
        return uv, self.to3d(uv)
    def patch(self, *corners):                   # four node names in cycle order
        self.patches.append(list(corners))

    # ---------- geometry of an edge: dense polyline (uv, xyz) from node a to node b
    def _sub(self, idx, ua, ub, closed, long=False):
        """Part of a polyline (mesh vertex indices idx) between the points nearest to ua and ub, by arc length.
        Closed loops go the short way round unless long=True. Returns (uv, xyz) arrays, ends included."""
        if closed: idx = np.r_[idx, idx[:1]]
        P_, X_ = self.UV[idx], self.V[idx]
        seg = np.diff(P_, axis=0); s = np.r_[0, np.cumsum(np.linalg.norm(seg, axis=1))]; L = s[-1]
        def proj(u):
            best = (1e18, 0.0)
            for k, (a, d) in enumerate(zip(P_[:-1], seg)):
                t = np.clip((u - a) @ d / max(d @ d, 1e-12), 0, 1); dd = np.linalg.norm(a + t * d - u)
                if dd < best[0]: best = (dd, s[k] + t * (s[k + 1] - s[k]))
            return best[1]
        def at(q):                                  # point at arc length q (uv, xyz)
            q = q % L if closed else np.clip(q, 0, L)
            return np.r_[np.interp(q, s, P_[:, 0]), np.interp(q, s, P_[:, 1])], np.array([np.interp(q, s, X_[:, j]) for j in range(3)])
        sa, sb = proj(ua), proj(ub)
        if closed:
            fwd = (sb - sa) % L; go = fwd <= L - fwd
            if long: go = not go
            span = fwd if go else L - fwd; sg = 1 if go else -1
            inner = sorted([((sg * (sk - sa)) % L) for sk in s[:-1] if 0 < (sg * (sk - sa)) % L < span])
            qs = [sa] + [sa + sg * r for r in inner] + [sa + sg * span]
        else:
            lo, hi = sorted((sa, sb)); inner = [sk for sk in s if lo < sk < hi]
            qs = [sa] + (inner if sb >= sa else inner[::-1]) + [sb]
        pts = [at(q) for q in qs]
        return np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
    def edge_poly(self, e):
        A, B = self.nodes[e['a']]['uv'], self.nodes[e['b']]['uv']
        if e['path'] == 'bnd':
            li = e['loop'] if e['loop'] is not None else int(np.argmin([min(np.linalg.norm(self.UV[l] - A, axis=1).min(), 1e9) + np.linalg.norm(self.UV[l] - B, axis=1).min() for l in self.loops]))
            return self._sub(self.loops[li], A, B, True, e['long'])
        if e['path'] == 'chain':
            return self._sub(self.chains[e['chain']], A, B, False)
        if e['path'] == 'poly':                   # along a given closed polyline on the map (e.g. an offset of an opening's edge)
            poly = np.asarray(e['poly'], float); return self._sub_uv(poly, A, B)
        if e['path'] == 'cloop':                  # a closed feature chain (first == last vertex), walked like a boundary loop
            ch = self.chains[e['chain']]; ch = ch[:-1] if ch[0] == ch[-1] else ch
            return self._sub(ch, A, B, True, e['long'])
        pts = [A] + e['via'] + [B]
        uv = np.vstack([np.linspace(p, q, 30, endpoint=False) for p, q in zip(pts[:-1], pts[1:])] + [B[None]])
        return uv, self.to3d(uv)

    # ---------- build the half cage
    def build(self):
        ES = {}                                   # edge key -> sampled (uv, xyz) n+1 points from a to b
        for k, e in self.edges.items():
            uv, xyz = self.edge_poly(e); e['uvpoly'], e['xyzpoly'] = uv, xyz
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xyz, axis=0), axis=1))]
            t = np.linspace(0, s[-1], e['n'] + 1)
            ES[k] = (np.c_[np.interp(t, s, uv[:, 0]), np.interp(t, s, uv[:, 1])], np.c_[[np.interp(t, s, xyz[:, j]) for j in range(3)]].T)
        pid = {}; P = []; F = []
        def vid(key, xyz):
            if key not in pid: pid[key] = len(P); P.append(xyz)
            return pid[key]
        def get(a, b):                            # sampled edge a->b, with stable vertex keys
            if (a, b) in ES: uv, xyz = ES[(a, b)]; keys = [('e', a, b, i) for i in range(len(uv))]
            elif (b, a) in ES: uv, xyz = ES[(b, a)]; uv, xyz = uv[::-1], xyz[::-1]; keys = [('e', b, a, i) for i in range(len(uv))][::-1]
            else: raise KeyError(f'no edge {a}-{b}')
            keys[0] = ('n', a); keys[-1] = ('n', b)
            return uv, xyz, keys
        for pc in self.patches:
            a, b, c, d = pc
            bu, bx, bk = get(a, b); ru, rx, rk = get(b, c); tu, tx, tk = get(d, c); lu, lx, lk = get(a, d)
            nu, nv = len(bu) - 1, len(lu) - 1
            assert len(tu) - 1 == nu and len(ru) - 1 == nv, f'patch {pc}: opposite edges differ ({nu} vs {len(tu)-1}, {nv} vs {len(ru)-1})'
            G = np.zeros((nu + 1, nv + 1), int)
            for i in range(nu + 1):
                for j in range(nv + 1):
                    if j == 0: G[i, j] = vid(bk[i], bx[i])
                    elif j == nv: G[i, j] = vid(tk[i], tx[i])
                    elif i == 0: G[i, j] = vid(lk[j], lx[j])
                    elif i == nu: G[i, j] = vid(rk[j], rx[j])
                    else:
                        s_, t_ = i / nu, j / nv          # Coons patch on the flat map
                        uv = ((1 - t_) * bu[i] + t_ * tu[i] + (1 - s_) * lu[j] + s_ * ru[j]
                              - ((1 - s_) * (1 - t_) * bu[0] + s_ * (1 - t_) * bu[-1] + (1 - s_) * t_ * tu[0] + s_ * t_ * tu[-1]))
                        G[i, j] = vid(('p', tuple(pc), i, j), self.to3d(uv)[0])
            for i in range(nu):
                for j in range(nv): F.append([G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]])
        P = np.array(P)
        cr, tags, sh, lines = [], [], [], collections.defaultdict(list)
        for k, e in self.edges.items():
            if not e['crease']: continue
            _, _, keys = get(*k)
            ids = [pid[q] for q in keys]
            for x, y in zip(ids[:-1], ids[1:]): cr.append([x, y]); tags.append(e['crease']); sh.append(e['sharp'])
            lines[e['crease']].append(e['xyzpoly'].tolist())
        corners = [pid[('n', n)] for n, d in self.nodes.items() if d['corner'] and ('n', n) in pid]
        self.half_cage = dict(P=P, F=F, crease=cr, tag=tags, sharp=sh, corners=corners, lines=dict(lines), pid=pid)
        return self.half_cage

    # ---------- mirror and write
    def write(self, out_json, out_lines, mirror=True, name=None):
        h = self.half_cage; P, F = h['P'].copy(), [list(q) for q in h['F']]
        # orient faces so normals point away from the panel's inside: compare with the mesh normal at the nearest point
        cp, _, tid = trimesh.proximity.closest_point(self.m, P[np.array(F)].mean(1))
        fn = np.array([np.cross(P[q[2]] - P[q[0]], P[q[3]] - P[q[1]]) for q in F])
        if np.mean(np.einsum('ij,ij->i', fn, self.m.face_normals[tid]) < 0) > 0.5: F = [q[::-1] for q in F]
        cr, tags, sh, corners = list(h['crease']), list(h['tag']), list(h['sharp']), list(h['corners'])
        lines = {k: list(v) for k, v in h['lines'].items()}
        mir = None
        if mirror:
            n = len(P); on = np.abs(P[:, 0]) < 0.75
            P[on, 0] = 0.0
            mp = np.arange(n); Q = []
            for i in range(n):
                if on[i]: continue
                mp[i] = n + len(Q); Q.append(P[i] * [-1, 1, 1])
            P = np.vstack([P, np.array(Q)]) if Q else P
            F = F + [[int(mp[v]) for v in q[::-1]] for q in F]
            cr2 = [[int(mp[a]), int(mp[b])] for a, b in cr]; keep = [i for i, e in enumerate(cr2) if tuple(sorted(e)) not in set(tuple(sorted(x)) for x in cr)]
            cr += [cr2[i] for i in keep]; tags += [tags[i] for i in keep]; sh += [sh[i] for i in keep]
            corners += [int(mp[v]) for v in corners if mp[v] != v]
            for k in lines: lines[k] = lines[k] + [(np.array(pl) * [-1, 1, 1]).tolist() for pl in lines[k]]
            mir = np.zeros(len(P), int)
            for i in range(len(mp)): mir[i] = mp[i]; mir[mp[i]] = i
        c = dict(name=name or self.name, P=P.tolist(), F=[list(map(int, q)) for q in F], crease=cr, crease_tag=tags, crease_s=sh,
                 corners=corners, pins=corners, pin_xyz=P[corners].tolist() if corners else [])
        if mir is not None: c['mir'] = mir.tolist()
        json.dump(c, open(out_json, 'w')); json.dump(lines, open(out_lines, 'w'))
        return c

    def chain_info(self, i):
        ch = self.chains[i]; es = [tuple(sorted((x, y))) for x, y in zip(ch[:-1], ch[1:])]
        a = np.array([self.edge_angle.get(e, 0) for e in es]); cv = np.mean([self.edge_convex.get(e, True) for e in es])
        L = np.linalg.norm(np.diff(self.V[ch], axis=0), axis=1).sum()
        return dict(i=i, n=len(ch), length=round(float(L)), mean_deg=round(float(a.mean()), 1), convex=round(float(cv), 2),
                    start=self.V[ch[0]].round(0).tolist(), end=self.V[ch[-1]].round(0).tolist(),
                    uv0=self.UV[ch[0]].round(0).tolist(), uv1=self.UV[ch[-1]].round(0).tolist())
    def report(self, min_len=40):
        for i in range(len(self.chains)):
            d = self.chain_info(i)
            if d['length'] >= min_len: print(d)

    # ---------- pictures
    def plot(self, out, cage=True, labels=True, xlim=None, ylim=None, dpi=55, coords=False):
        fig, ax = plt.subplots(figsize=(20, 14))
        ax.tripcolor(self.tri, self.V[:, 2], cmap='viridis', shading='gouraud', alpha=0.35)
        if coords:                                # contour lines of the real x (blue) and y (green) coordinates, every 100 mm
            for k, col in ((0, 'tab:blue'), (1, 'tab:green')):
                lv = np.arange(np.floor(self.V[:, k].min() / 100) * 100, self.V[:, k].max() + 1, 100)
                cs = ax.tricontour(self.tri, self.V[:, k], levels=lv, colors=col, linewidths=0.7, alpha=0.8)
                ax.clabel(cs, fmt=('x%d' if k == 0 else 'y%d'), fontsize=8)
        for i, l in enumerate(self.loops):
            q = self.UV[np.r_[l, l[:1]]]; ax.plot(q[:, 0], q[:, 1], 'k-', lw=1.6)
            if labels: ax.text(*q[len(q) // 3], f'L{i}', color='k', fontsize=12, weight='bold')
        for i, ch in enumerate(self.chains):
            q = self.UV[ch]; a = np.mean([self.edge_angle.get(tuple(sorted((x, y))), 0) for x, y in zip(ch[:-1], ch[1:])])
            ax.plot(q[:, 0], q[:, 1], '-', color='r' if a > 35 else 'orange', lw=1.4)
            if labels: ax.text(*q[len(q) // 2], f'c{i}', color='darkred', fontsize=9)
        if cage and self.edges:
            for k, e in self.edges.items():
                if 'uvpoly' not in e: e['uvpoly'], e['xyzpoly'] = self.edge_poly(e)
                q = e['uvpoly']; ax.plot(q[:, 0], q[:, 1], '-', color='m' if e['crease'] else 'b', lw=2.6 if e['crease'] else 1.6)
            if hasattr(self, 'half_cage'):
                h = self.half_cage; uvP = {}
                # draw the cage grid on the map: project cage points back to the map
                for q in h['F']:
                    pts = np.array([self.near_uv(h['P'][v]) for v in q + [q[0]]]); ax.plot(pts[:, 0], pts[:, 1], '-', color='0.35', lw=0.6)
        for nm, d in self.nodes.items():
            ax.plot(*d['uv'], 'o', color='m' if d['corner'] else 'k', ms=5)
            if labels: ax.text(d['uv'][0] + 4, d['uv'][1] + 4, nm, fontsize=10, color='navy')
        if xlim: ax.set_xlim(*xlim)
        if ylim: ax.set_ylim(*ylim)
        ax.set_aspect('equal'); ax.grid(alpha=0.25); ax.set_title(f'{self.name}: flat map (LSCM), loops L#, feature chains c#, layout edges blue / creased magenta')
        plt.tight_layout(); plt.savefig(out, dpi=dpi); plt.close(fig)
