# First Catmull-Clark step on a mixed polygon cage (triangles, quads, n-gons) -> all-quad level-1 mesh,
# with the same sharp/boundary rules as cc.py (boundary = "smooth all", corners only where vertex-creased).
import numpy as np
from scipy.sparse import csr_matrix
from collections import defaultdict
OUT = None   # (sharpness, origin) of the returned crease children
def step(nv, F, crease, vcorner=(), csharp=None):
    # csharp: sharpness per crease edge (None = infinitely sharp). Uniform rule: an edge with sharpness s is sharp for
    # s levels, its children get s-1; children at 0 are smooth (dropped).
    global OUT
    E = {}; elist = []
    for f in F:
        for i in range(len(f)):
            k = tuple(sorted((f[i], f[(i + 1) % len(f)])))
            if k not in E: E[k] = len(elist); elist.append(k)
    ef = defaultdict(list)
    for fi, f in enumerate(F):
        for i in range(len(f)): ef[E[tuple(sorted((f[i], f[(i + 1) % len(f)])))]].append(fi)
    cset = set(tuple(sorted(c)) for c in crease)
    sharp = np.array([len(ef[e]) == 1 or elist[e] in cset for e in range(len(elist))])
    bnd = np.array([len(ef[e]) == 1 for e in range(len(elist))])
    nbs = defaultdict(list); nba = defaultdict(list); vf = defaultdict(list)
    for e, (a, b) in enumerate(elist):
        nba[a].append(b); nba[b].append(a)
        if sharp[e]: nbs[a].append(b); nbs[b].append(a)
    for fi, f in enumerate(F):
        for v in f: vf[v].append(fi)
    onb = set(v for e, (a, b) in enumerate(elist) if bnd[e] for v in (a, b))
    vc = set(vcorner)
    typ = np.zeros(nv, int)
    for v in range(nv):
        s = len(nbs[v])
        typ[v] = 0 if s < 2 else (1 if s == 2 else 2)
        if v in vc: typ[v] = 2
    ne, nf = len(elist), len(F); fp0 = nv + ne
    R, C, D = [], [], []
    add = lambda r, c, d: (R.append(r), C.append(c), D.append(d))
    for fi, f in enumerate(F):
        for v in f: add(fp0 + fi, v, 1 / len(f))
    for e, (a, b) in enumerate(elist):
        r = nv + e
        if sharp[e]: add(r, a, .5); add(r, b, .5)
        else:
            add(r, a, .25); add(r, b, .25)
            for fi in ef[e]:
                for v in F[fi]: add(r, v, .25 / len(F[fi]))
    for v in range(nv):
        if typ[v] == 2: add(v, v, 1.0)
        elif typ[v] == 1:
            a, b = nbs[v]; add(v, v, .75); add(v, a, .125); add(v, b, .125)
        else:
            k = len(nba[v])           # = number of faces for interior vertex
            add(v, v, (k - 3) / k)
            for fi in vf[v]:
                for w in F[fi]: add(v, w, 1 / len(F[fi]) / len(vf[v]) / k)
            for w in nba[v]: add(v, v, 1 / k / k); add(v, w, 1 / k / k)
    S = csr_matrix((D, (R, C)), shape=(nv + ne + nf, nv)); S.sum_duplicates()
    Q = []; root = []
    for fi, f in enumerate(F):
        n = len(f); em = [nv + E[tuple(sorted((f[i], f[(i + 1) % n])))] for i in range(n)]
        for i in range(n):
            Q.append([f[i], em[i], fp0 + fi, em[i - 1]]); root.append(fi)
    newC = []; newS = []; newO = []
    cs = [np.inf] * len(crease) if csharp is None else list(csharp)
    for i, (a, b) in enumerate(crease):
        e = E[tuple(sorted((a, b)))]
        if cs[i] - 1 >= 1: newC += [[a, nv + e], [nv + e, b]]; newS += [cs[i] - 1] * 2; newO += [i, i]
    OUT = (np.array(newS, float), np.array(newO, int))
    return S, np.array(Q), np.array(newC, int).reshape(-1, 2), np.array(root)
