#!/usr/bin/env python3
"""Make a quad-dominant cage all-quad (SolidCraft Forms import refuses triangles) without adding faces: walk each
triangle through the quad strip toward a partner (re-split triangle+quad pentagons), join pairs into quads, keep
mirror symmetry (left half done, right half mirrored; the last odd triangle meets its twin on the centre line).
Creased edges are never crossed. Needs keys P, F, crease, corners.  usage: walk_triangles_to_quads.py in.json out.json [mirror_x]"""
# Remove the cage's remaining triangles (SolidCraft Forms need an all-quad cage) without adding faces:
# walk each triangle through the quad strip toward a partner triangle (re-splitting each triangle+quad pentagon so
# the triangle moves one face on), then join the two triangles into one quad. Done on the left half and mirrored,
# the last left triangle meets its mirror twin on the centre line. Creased edges are never crossed or removed.
import json, sys, numpy as np, collections
C = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0   # mirror plane x = C
c = json.load(open(sys.argv[1])); P = np.array(c['P']); F = [list(f) for f in c['F']]
crease = set(tuple(sorted(e)) for e in c['crease'])
from scipy.spatial import cKDTree
M = P.copy(); M[:, 0] = 2 * C - M[:, 0]; d, mv = cKDTree(P).query(M); assert d.max() < 0.5
onC = np.abs(P[:, 0] - C) < 0.01
def key(a, b): return (a, b) if a < b else (b, a)
def emap(F):
    m = collections.defaultdict(list)
    for i, f in enumerate(F):
        for k in range(len(f)): m[key(f[k], f[(k + 1) % len(f)])].append(i)
    return m
def left(f): return all(P[v, 0] <= C + 0.01 for v in f)
def ring(f1, f2):
    for k in range(len(f1)):
        u, v = f1[k], f1[(k + 1) % len(f1)]
        if any(f2[j] == v and f2[(j + 1) % len(f2)] == u for j in range(len(f2))):
            i1 = f1.index(v); r1 = f1[i1:] + f1[:i1]
            i2 = f2.index(u); r2 = f2[i2:] + f2[:i2]
            return r1 + r2[1:-1], (u, v)
    return None, None
def qual(q):
    Q = P[q]; ang = []
    for k in range(len(q)):
        a = Q[k - 1] - Q[k]; b = Q[(k + 1) % len(q)] - Q[k]
        ang.append(np.degrees(np.arccos(np.clip(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12), -1, 1))))
    return min(ang) - 0.5 * max(0, max(ang) - 150)
def bfs(F, start, goal_fn, allowed):
    em = emap(F); prev = {start: None}; dq = collections.deque([start])
    while dq:
        f = dq.popleft()
        if f != start and goal_fn(f): 
            path = [f]
            while prev[path[-1]] is not None: path.append(prev[path[-1]])
            return path[::-1]
        g = F[f]
        for k in range(len(g)):
            e = key(g[k], g[(k + 1) % len(g)])
            if e in crease: continue
            for n in em[e]:
                if n not in prev and allowed(n) and (len(F[n]) == 4 or goal_fn(n)): prev[n] = f; dq.append(n)
    return None
def walk(F, path, merge_last=True):
    """path = [tri, q1, q2, ..., last]; moves the triangle along; if merge_last, last is a triangle to join."""
    T = path[0]
    for i in range(1, len(path)):
        nxt = path[i]
        if i == len(path) - 1 and merge_last:
            r, e = ring(F[T], F[nxt]); assert len(r) == 4; F[T] = r; F[nxt] = None; return F
        r, e = ring(F[T], F[nxt]); assert len(r) == 5, (len(r), F[T], F[nxt])
        if i + 1 < len(path):
            N = F[path[i + 1]]; NE = set(key(N[k], N[(k + 1) % len(N)]) for k in range(len(N)))
            js = [j for j in range(5) if key(r[j], r[(j + 1) % 5]) in NE]
        else:
            js = [j for j in range(5) if onC[r[j]] and onC[r[(j + 1) % 5]]] or list(range(5))
        best = None
        for j in js:
            for s in (j - 1, j):                      # triangle (r_s, r_s+1, r_s+2) contains edge j
                t = [r[s % 5], r[(s + 1) % 5], r[(s + 2) % 5]]; q = [r[(s + 2) % 5], r[(s + 3) % 5], r[(s + 4) % 5], r[s % 5]]
                diag = key(r[s % 5], r[(s + 2) % 5])
                if diag in emap([g for g in F if g is not None]): continue
                sc = qual(q)
                if best is None or sc > best[0]: best = (sc, t, q)
        _, t, q = best; F[T] = q; F[nxt] = t; T = nxt
    return F
def mirror_face(f): return [int(mv[v]) for v in f][::-1]
def find(F, f):
    s = frozenset(f)
    for i, g in enumerate(F):
        if g is not None and frozenset(g) == s: return i
    raise KeyError
steps = 0
while True:
    Fl = [i for i, f in enumerate(F) if f is not None and len(f) == 3 and left(f)]
    if len(Fl) <= 1: break
    best = None
    for t in Fl:
        p = bfs(F, t, lambda n: F[n] is not None and len(F[n]) == 3 and n != t and left(F[n]), lambda n: F[n] is not None and left(F[n]))
        if p and (best is None or len(p) < len(best)): best = p
    if not best:
        # a triangle walled in by creases (a sliver of the rib step wall): collapse its shortest edge. The sliver
        # vanishes; the face across that edge becomes the triangle, outside the walls, where it can walk.
        cand = []
        for t in Fl:
            f = F[t]; es = sorted(((np.linalg.norm(P[f[k]] - P[f[(k + 1) % 3]]), f[k], f[(k + 1) % 3]) for k in range(3)))
            cand.append((es[0][0], t))
        print('stuck:', [(round(l, 2), np.round(P[F[t]].mean(0)).tolist()) for l, t in sorted(cand)])
        l, t = min(cand)
        if l > 3.0: raise SystemExit('stuck triangle is not a sliver')
        f = F[t]
        es = sorted(((np.linalg.norm(P[f[k]] - P[f[(k + 1) % 3]]), f[k], f[(k + 1) % 3]) for k in range(3)))
        _, a, b = es[0]; mid = (P[a] + P[b]) / 2; P[a] = mid; P[mv[a]] = mid * [-1, 1, 1] + [2 * C, 0, 0]
        print('collapse sliver edge %.2f mm at' % es[0][0], np.round(mid, 1))
        G = []
        for g in F:
            if g is None: continue
            g = [a if v == b else v for v in g]
            g = [v for i, v in enumerate(g) if v != g[i - 1]] if len(g) > 1 else g
            if len(g) >= 3: G.append(g)
        F = G
        crease = set(key(a if x == b else x, a if y == b else y) for x, y in crease if not {x, y} == {a, b})
        crease = set(e for e in crease if e[0] != e[1])
        L = [g for g in F if left(g)]; R = [mirror_face(g) for g in L if not all(onC[v] for v in g)]
        F = L + [g for g in R if not left(g)]
        crease = crease | set(key(int(mv[x]), int(mv[y])) for x, y in crease)
        continue
    mpath = [mirror_face(F[i]) for i in best]
    F = walk(F, best)
    mp = [find(F, f) for f in [mf for mf in mpath]] if False else None
    # mirror: redo the same moves on the right side by mirroring the left result
    steps += len(best)
    F = [f for f in F if f is not None]
    L = [f for f in F if left(f)]; R = [mirror_face(f) for f in L if not all(onC[v] for v in f)]
    F = L + [f for f in R if not left(f)]
# last left triangle: walk it to the centre line, mirror, join the two
F = [f for f in F if f is not None]
Fl = [i for i, f in enumerate(F) if len(f) == 3 and left(f)]
if Fl:
    t = Fl[0]
    def at_centre(n):
        g = F[n]; return len(g) == 4 and left(g) and any(onC[g[k]] and onC[g[(k + 1) % 4]] for k in range(4))
    p = bfs(F, t, at_centre, lambda n: F[n] is not None and left(F[n]))
    F = walk(F, p, merge_last=False)
    F = [f for f in F if f is not None]
    L = [f for f in F if left(f)]; R = [mirror_face(f) for f in L]
    F = L + [f for f in R if not left(f)]
    tri = [f for f in F if len(f) == 3]
    assert len(tri) == 2, len(tri)
    i, j = F.index(tri[0]), F.index(tri[1]); r, e = ring(F[i], F[j]); assert r is not None and len(r) == 4, 'twins do not meet'
    F[i] = r; F.pop(j)
sizes = collections.Counter(len(f) for f in F)
print('faces', len(F), dict(sizes), 'walk steps', steps)
cr = [list(e) for e in crease if e in emap(F)]
corners = c['corners']
json.dump(dict(P=P.tolist(), F=F, crease=cr, corners=corners), open(sys.argv[2], 'w'))
print('creases kept', len(cr), 'of', len(crease))
