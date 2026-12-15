# Catmull-Clark subdivision with boundaries and sharp creases, as sparse linear operators.
# subdivide(...) returns S (new_verts x old_verts), the new faces, new crease edges, and per-face
# bookkeeping (root cage face, grid coordinates) so each cage face can later be read out as a grid.
import numpy as np
FORCE_CORNERS = set()
FORCE_SMOOTH_BND = set()
from scipy.sparse import csr_matrix, identity
from collections import defaultdict


def edges_of(Q):
    E = np.sort(np.stack([Q, np.roll(Q, -1, 1)], 2).reshape(-1, 2), 1)
    U, inv = np.unique(E, axis=0, return_inverse=True)
    return U, inv.reshape(-1, 4)


def classify(n, Q, crease):
    """vertex type: 0 smooth, 1 crease/boundary (2 sharp edges), 2 corner; and sharp neighbours."""
    E, fe = edges_of(Q)
    cnt = np.bincount(fe.ravel(), minlength=len(E))
    bnd = cnt == 1
    cset = set(map(tuple, np.sort(crease, 1))) if len(crease) else set()
    sharp = bnd | np.array([tuple(e) in cset for e in E])
    nb_sharp = defaultdict(list)
    nb_all = defaultdict(list)
    for (a, b), s in zip(E, sharp):
        nb_all[a].append(b); nb_all[b].append(a)
        if s: nb_sharp[a].append(b); nb_sharp[b].append(a)
    on_bnd = np.zeros(n, bool); on_bnd[E[bnd].ravel()] = True
    nbnd = defaultdict(int)
    for a, b in E[bnd]: nbnd[a] += 1; nbnd[b] += 1
    val_f = np.bincount(Q.ravel(), minlength=n)
    typ = np.zeros(n, int)
    for v in range(n):
        s = len(nb_sharp[v])
        if on_bnd[v]:
            # boundary: regular only if exactly the two boundary edges are sharp and it's not a quad corner
            typ[v] = 1 if (s == 2 and nbnd[v] == 2 and (val_f[v] >= 2 or v in FORCE_SMOOTH_BND)) else 2
        else:
            typ[v] = 0 if s < 2 else (1 if s == 2 else 2)
            if typ[v] == 1 and v in FORCE_CORNERS: typ[v] = 2
        if v in FORCE_CORNERS: typ[v] = 2
    return E, fe, sharp, typ, nb_sharp, nb_all


OUT_S = None; OUT_O = None
def subdivide(V_n, Q, crease, root=None, grid=None, csharp=None, corig=None):
    n = V_n
    E, fe, sharp, typ, nb_sharp, nb_all = classify(n, Q, crease)
    nf, ne = len(Q), len(E)
    R, C, D = [], [], []
    def add(r, c, d): R.append(r); C.append(c); D.append(d)
    # face points
    fp0 = n + ne
    for f, q in enumerate(Q):
        for v in q: add(fp0 + f, v, 0.25)
    # edge points
    ef = defaultdict(list)
    for f in range(nf):
        for k in range(4): ef[fe[f, k]].append(f)
    for e, (a, b) in enumerate(E):
        r = n + e
        if sharp[e]:
            add(r, a, .5); add(r, b, .5)
        else:
            add(r, a, .25); add(r, b, .25)
            for f in ef[e]:
                for v in Q[f]: add(r, v, 1 / 16)
    # vertex points
    vf = defaultdict(list)
    for f, q in enumerate(Q):
        for v in q: vf[v].append(f)
    for v in range(n):
        t = typ[v]
        if t == 2:
            add(v, v, 1.0)
        elif t == 1:
            a, b = nb_sharp[v]
            add(v, v, .75); add(v, a, .125); add(v, b, .125)
        else:
            k = len(nb_all[v])
            add(v, v, (k - 3) / k)
            for f in vf[v]:                      # avg face points * 1/k
                for w in Q[f]: add(v, w, 0.25 / len(vf[v]) / k)
            for w in nb_all[v]:                  # avg edge midpoints * 2/k
                add(v, v, 1.0 / k / k); add(v, w, 1.0 / k / k)
    S = csr_matrix((D, (R, C)), shape=(n + ne + nf, n)); S.sum_duplicates()
    # new faces (consistent quadrant ordering) + bookkeeping
    newQ = np.zeros((4 * nf, 4), int)
    eidx = {}
    for e, (a, b) in enumerate(E): eidx[(a, b)] = e; eidx[(b, a)] = e
    nroot = np.zeros(4 * nf, int); ngrid = np.zeros((4 * nf, 4, 2), float)
    unit = np.array([[0., 0.], [1., 0.], [1., 1.], [0., 1.]])
    for f, q in enumerate(Q):
        fp = fp0 + f
        em = [n + eidx[(q[i], q[(i + 1) % 4])] for i in range(4)]
        Pc = grid[f] if grid is not None else unit
        cen = Pc.mean(0)
        for i in range(4):
            newQ[4 * f + i] = [q[i], em[i], fp, em[i - 1]]
            nroot[4 * f + i] = root[f] if root is not None else f
            ngrid[4 * f + i] = [Pc[i], (Pc[i] + Pc[(i + 1) % 4]) / 2, cen, (Pc[i] + Pc[i - 1]) / 2]
    # crease children
    newC = []; newS = []; newO = []
    cs = np.full(len(crease), np.inf) if csharp is None else csharp
    co = np.arange(len(crease)) if corig is None else corig
    for i, (a, b) in enumerate(crease if len(crease) else []):
        e = eidx[(a, b)]
        if cs[i] - 1 >= 1: newC += [[a, n + e], [n + e, b]]; newS += [cs[i] - 1] * 2; newO += [co[i], co[i]]
    global OUT_S, OUT_O
    OUT_S, OUT_O = np.array(newS, float), np.array(newO, int)
    return S, newQ, np.array(newC, int).reshape(-1, 2), nroot, ngrid


def limit_matrix(n, Q, crease):
    """limit-position masks for the (already subdivided) mesh."""
    E, fe, sharp, typ, nb_sharp, nb_all = classify(n, Q, crease)
    R, C, D = [], [], []
    vf = defaultdict(list)
    for f, q in enumerate(Q):
        for i, v in enumerate(q): vf[v].append((f, i))
    for v in range(n):
        t = typ[v]
        if t == 2:
            R.append(v); C.append(v); D.append(1.0)
        elif t == 1:
            a, b = nb_sharp[v]
            R += [v, v, v]; C += [v, a, b]; D += [4 / 6, 1 / 6, 1 / 6]
        else:
            k = len(nb_all[v]); den = k * (k + 5)
            R.append(v); C.append(v); D.append(k * k / den)
            for w in nb_all[v]: R.append(v); C.append(w); D.append(4 / den)
            for f, i in vf[v]:
                R.append(v); C.append(Q[f][(i + 2) % 4]); D.append(1 / den)
    L = csr_matrix((D, (R, C)), shape=(n, n)); L.sum_duplicates()
    return L


def build(nv, Q, crease, levels, csharp=None, corig=None):
    """compose `levels` subdivision steps; returns M (final verts x cage verts), final faces/creases, root & grid."""
    M = identity(nv, format='csr')
    root = np.arange(len(Q)); grid = np.tile(np.array([[0., 0.], [1., 0.], [1., 1.], [0., 1.]]), (len(Q), 1, 1))
    n = nv
    global OUT_S, OUT_O
    cs = np.full(len(crease), np.inf) if csharp is None else np.asarray(csharp, float)
    co = np.arange(len(crease)) if corig is None else np.asarray(corig, int)
    for _ in range(levels):
        S, Q, crease, root, grid = subdivide(n, Q, crease, root, grid, cs, co)
        cs, co = OUT_S, OUT_O
        M = (S @ M).tocsr(); n = S.shape[0]
    OUT_S, OUT_O = cs, co
    return M, Q, crease, root, grid
