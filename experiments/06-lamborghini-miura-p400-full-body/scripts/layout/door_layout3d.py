# Door variant of the layout tool (door_ prefix; layout.py itself is unchanged).
#
# Why: layout.Panel flattens the panel with LSCM, which needs a disc. The Miura door is NOT a disc: its window-frame bar is a
# closed flat tube (about 30 x 3.5 mm) that joins the door top at its root and the frame header at its top, so the door
# surface has genus 1 (Euler characteristic -1 with one boundary loop). LSCM then fails ("Triangulation is invalid").
# This tool keeps the same idea (named nodes on the panel's design lines, quads between them, crease tags pulled onto
# feature curves) but works directly in 3D: every cage point is an explicit node (snapped to the target mesh), and every
# quad is listed explicitly. Output: the same cage JSON / lines JSON as layout.Panel.write(..., mirror=False).
import json, heapq, collections, numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt


def boundary_loop(F):
    nxt = {}
    E = collections.Counter(tuple(sorted((f[i], f[(i + 1) % 3]))) for f in F for i in range(3))
    for f in F:
        for i in range(3):
            a, b = f[i], f[(i + 1) % 3]
            if E[tuple(sorted((a, b)))] == 1: nxt[a] = b
    s = next(iter(nxt)); l = [s]; v = nxt[s]
    while v != s: l.append(v); v = nxt[v]
    return np.array(l)


class Door:
    def __init__(self, name, mesh_file):
        self.name = name
        m = trimesh.load(mesh_file, process=False, force='mesh'); m.merge_vertices(); self.m = m
        self.V = np.asarray(m.vertices, float)
        self.loop = boundary_loop(np.asarray(m.faces))
        ang = np.degrees(m.face_adjacency_angles)
        self.eang = {tuple(sorted(e)): a for e, a in zip(m.face_adjacency_edges, ang)}
        g = collections.defaultdict(list)
        for (a, b) in m.edges_unique:
            g[a].append(b); g[b].append(a)
        self.g = g
        self.nodes, self.quads, self.creases, self.lines = {}, [], [], collections.defaultdict(list)

    # ---------- geometry helpers
    def vid(self, xyz):                          # nearest mesh vertex
        return int(np.argmin(np.linalg.norm(self.V - np.asarray(xyz, float), axis=1)))
    def snap(self, xyz):                         # nearest point on the mesh surface
        return trimesh.proximity.closest_point(self.m, [xyz])[0][0]
    def snap_many(self, X):
        return trimesh.proximity.closest_point(self.m, np.asarray(X, float))[0]
    def ray(self, y, z, x0=2000.0):              # outermost skin point at (y, z) seen from +x
        loc, _, _ = self.m.ray.intersects_location([[x0, y, z]], [[-1.0, 0, 0]])
        return loc[np.argmax(loc[:, 0])]
    def sharp_path(self, a, b, k=6.0, avoid=()):
        """Shortest mesh-edge path from vertex a to b, cheap along sharp edges (follows feature lines)."""
        V = self.V; dist = {a: 0.0}; prev = {}; pq = [(0.0, a)]; avoid = set(avoid)
        while pq:
            d, u = heapq.heappop(pq)
            if u == b: break
            if d > dist.get(u, 1e18): continue
            for w in self.g[u]:
                if w in avoid: continue
                L = np.linalg.norm(V[u] - V[w]); an = self.eang.get(tuple(sorted((u, w))), 0.0)
                c = L * (1.0 + k * max(0.0, 1.0 - an / 30.0))
                if d + c < dist.get(w, 1e18): dist[w] = d + c; prev[w] = u; heapq.heappush(pq, (d + c, w))
        p = [b]
        while p[-1] != a: p.append(prev[p[-1]])
        return np.array(p[::-1])
    def bnd_path(self, a, b, long=False):
        """Boundary-loop vertices from vertex a to vertex b (short way round unless long)."""
        L = list(self.loop); i, j = L.index(a), L.index(b); n = len(L)
        f = [L[(i + t) % n] for t in range(((j - i) % n) + 1)]; r = [L[(i - t) % n] for t in range(((i - j) % n) + 1)]
        lf = np.linalg.norm(np.diff(self.V[f], axis=0), axis=1).sum(); lr = np.linalg.norm(np.diff(self.V[r], axis=0), axis=1).sum()
        return np.array(f if (lf <= lr) != long else r)
    @staticmethod
    def at(poly, key, val):                      # point on a polyline where coordinate `key` (0,1,2) = val (first crossing)
        P = np.asarray(poly, float)
        for p, q in zip(P[:-1], P[1:]):
            if (p[key] - val) * (q[key] - val) <= 0 and p[key] != q[key]:
                t = (val - p[key]) / (q[key] - p[key]); return p + t * (q - p)
        return P[np.argmin(np.abs(P[:, key] - val))]
    @staticmethod
    def frac(poly, t):                           # point at arc-length fraction t of a polyline
        P = np.asarray(poly, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        q = t * s[-1]; return np.array([np.interp(q, s, P[:, j]) for j in range(3)])

    # ---------- layout definition
    def node(self, name, xyz, corner=False):
        self.nodes[name] = dict(xyz=np.asarray(xyz, float), corner=corner)
    def quad(self, a, b, c, d): self.quads.append([a, b, c, d])
    def crease(self, a, b, tag, s=10.0): self.creases.append((a, b, tag, s))
    def line(self, tag, poly): self.lines[tag].append(np.asarray(poly, float).tolist())

    def build(self):
        names = list(self.nodes); idx = {n: i for i, n in enumerate(names)}
        used = set(v for q in self.quads for v in q)
        missing = [n for n in used if n not in idx]; assert not missing, f'undefined nodes {missing}'
        P = np.array([self.nodes[n]['xyz'] for n in names]); F = [[idx[v] for v in q] for q in self.quads]
        # orientation: make all quads consistent (BFS over shared edges), then point the majority outward
        ef = collections.defaultdict(list)
        for fi, q in enumerate(F):
            for t in range(4): ef[tuple(sorted((q[t], q[(t + 1) % 4])))].append(fi)
        bad = [e for e, fs in ef.items() if len(fs) > 2]; assert not bad, f'non-manifold edges {[(names[a], names[b]) for a, b in bad]}'
        flip = [None] * len(F); flip[0] = False; dq = collections.deque([0])
        def dirs(q):
            return {(q[t], q[(t + 1) % 4]) for t in range(4)}
        while dq:
            f = dq.popleft(); qf = F[f][::-1] if flip[f] else F[f]
            for t in range(4):
                e = tuple(sorted((qf[t], qf[(t + 1) % 4])))
                for g2 in ef[e]:
                    if flip[g2] is not None: continue
                    # neighbour must traverse the shared edge the other way
                    flip[g2] = (qf[t], qf[(t + 1) % 4]) in dirs(F[g2]); dq.append(g2)
        assert all(f is not None for f in flip), 'cage not connected'
        F = [q[::-1] if fl else q for q, fl in zip(F, flip)]
        cen = P[np.array(F)].mean(1); _, _, tid = trimesh.proximity.closest_point(self.m, cen)
        fn = np.array([np.cross(P[q[2]] - P[q[0]], P[q[3]] - P[q[1]]) for q in F])
        if np.mean(np.einsum('ij,ij->i', fn, self.m.face_normals[tid]) < 0) > 0.5: F = [q[::-1] for q in F]
        edges = set(tuple(sorted((q[t], q[(t + 1) % 4]))) for q in F for t in range(4))
        cr, tags, sh = [], [], []
        for a, b, tag, s in self.creases:
            e = tuple(sorted((idx[a], idx[b]))); assert e in edges, f'crease {a}-{b} is not a cage edge'
            cr.append([idx[a], idx[b]]); tags.append(tag); sh.append(s)
        corners = [idx[n] for n in names if self.nodes[n]['corner']]
        self.cage = dict(P=P, F=F, crease=cr, tag=tags, sharp=sh, corners=corners, names=names, idx=idx)
        return self.cage

    def write(self, out_json, out_lines, name=None):
        c = self.cage; P = c['P']
        d = dict(name=name or self.name, P=P.tolist(), F=[list(map(int, q)) for q in c['F']], crease=c['crease'],
                 crease_tag=c['tag'], crease_s=c['sharp'], corners=c['corners'], pins=c['corners'],
                 pin_xyz=P[c['corners']].tolist() if c['corners'] else [], node_names=c['names'])
        json.dump(d, open(out_json, 'w')); json.dump(dict(self.lines), open(out_lines, 'w'))
        return d

    # ---------- pictures: projections of mesh + cage (side, top, rear-frame close-ups)
    def plot(self, out, views=None, dpi=60):
        c = self.cage; P = c['P']; names = c['names']
        views = views or [('side (+x)', (1, 2), None), ('top (+z)', (1, 0), None),
                          ('frame, side', (1, 2), ((520, 760), (580, 900))), ('frame, looking along -y', (0, 2), ((560, 830), (580, 900)))]
        fig, axs = plt.subplots(1, len(views), figsize=(13 * len(views), 11))
        crs = set(tuple(sorted(e)) for e in c['crease'])
        for ax, (title, (i, j), lim) in zip(axs, views):
            T = self.m.triangles
            for t in T[:: 1]: ax.fill(t[:, i], t[:, j], color='0.88', lw=0)
            for a_, b_ in zip(self.loop, np.roll(self.loop, -1)): ax.plot(self.V[[a_, b_], i], self.V[[a_, b_], j], 'k-', lw=0.6)
            for q in c['F']:
                for t in range(4):
                    a_, b_ = q[t], q[(t + 1) % 4]; cr = tuple(sorted((a_, b_))) in crs
                    ax.plot(P[[a_, b_], i], P[[a_, b_], j], '-', color='m' if cr else 'b', lw=2.2 if cr else 1.0)
            for k_, n in enumerate(names):
                if c['corners'] and k_ in c['corners']: ax.plot(P[k_, i], P[k_, j], 's', color='m', ms=6)
                if lim: ax.text(P[k_, i], P[k_, j], n, fontsize=8, color='navy', clip_on=True)
            if lim: ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1])
            ax.set_aspect('equal'); ax.grid(alpha=.25); ax.set_title(f'{self.name}: {title} (blue cage, magenta creases)')
        plt.tight_layout(); plt.savefig(out, dpi=dpi); plt.close(fig)
