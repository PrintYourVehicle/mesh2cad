# Polychord (quad-strip) collapse, symmetric, feature-protected: removes whole strips so every remaining edge
# loop still runs boundary-to-boundary (or closes), giving bigger patches with long, clean patch lines.
import json, sys, numpy as np, collections, trimesh
sys.path.insert(0, '.'); from strips import strips, key
C = 0.206359
c = json.load(open(sys.argv[1])); P = np.array(c['P']); F = [list(f) for f in c['F']]
crease = set(key(*e) for e in c['crease']); corners = set(c['corners'])
TARGET = int(sys.argv[2]); TOL = float(sys.argv[3]); OUT = sys.argv[4]
SNAPS = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else []
mesh = trimesh.load('target_quads_nobadge.obj', process=False)
from scipy.spatial import cKDTree
def mirror_map(P):
    M = P.copy(); M[:, 0] = 2 * C - M[:, 0]; d, j = cKDTree(P).query(M); return j, d.max()
def boundary_verts(F):
    ec = collections.Counter(key(f[k], f[(k + 1) % 4]) for f in F for k in range(4))
    return set(v for e, n in ec.items() if n == 1 for v in e), ec
def dissolve_doublets(F):
    # an interior vertex shared by exactly two quads (a "doublet"): merge the two quads into one
    while True:
        und = collections.Counter(key(f[k], f[(k + 1) % 4]) for f in F for k in range(4))
        vf = collections.defaultdict(list)
        for i, f in enumerate(F):
            for v in f: vf[v].append(i)
        bv = set(v for e, n in und.items() if n == 1 for v in e)
        dbl = [v for v, fs in vf.items() if len(fs) == 2 and v not in bv]
        if not dbl: return F
        v = dbl[0]; i, j = vf[v]; q1, q2 = F[i], F[j]
        k = q1.index(v); r1 = q1[k:] + q1[:k]          # v, a, x, b
        k = q2.index(v); r2 = q2[k:] + q2[:k]          # v, b, y, a
        if r2[1] != r1[3] or r2[3] != r1[1]: return F
        new = [r1[1], r1[2], r1[3], r2[2]]
        F = [f for t, f in enumerate(F) if t not in (i, j)] + [new]
def valid(F, nv):
    ec = collections.Counter(); und = collections.Counter()
    seen = set()
    for f in F:
        if len(set(f)) != 4: return False
        s = frozenset(f)
        if s in seen: return False
        seen.add(s)
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]; ec[(a, b)] += 1; und[key(a, b)] += 1
    if any(n > 1 for n in ec.values()) or any(n > 2 for n in und.values()): return False
    # boundary vertices: exactly 2 boundary edges; no valence-2 interior vertices
    bc = collections.Counter(); val = collections.Counter()
    for e, n in und.items():
        for v in e:
            val[v] += 1
            if n == 1: bc[v] += 1
    if any(n not in (0, 2) for n in bc.values()): return False
    if any(val[v] <= 2 and bc[v] == 0 for v in val): return False
    return True
def vnormals(P, F):
    N = np.zeros_like(P)
    for f in F:
        Q = P[f]; n = np.cross(Q[2] - Q[0], Q[3] - Q[1]); N[f] += n
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def strip_cost(s, P, F, feat, nbrs):
    cost = 0.0
    sv = set(v for f in s['faces'] for v in F[f])
    for a, b in s['rungs']:
        on_line = key(a, b) in LINE_EDGES                             # rung lies along a boundary or crease line
        if a in feat and b in feat and not on_line: return None       # would merge two different feature lines
        if a in CORN and b in CORN: return None
        m = (P[a] + P[b]) / 2 if (on_line or (a not in feat and b not in feat)) else (P[a] if a in feat else P[b])
        if a in CORN: m = P[a]
        if b in CORN: m = P[b]
        for x, y in ((a, b), (b, a)):
            out = [n for n in nbrs[x] if n not in sv and n != y]
            if not out: continue
            d = P[x] - P[y]; o = max(out, key=lambda n: (P[n] - P[x]) @ d / (np.linalg.norm(P[n] - P[x]) + 1e-9))
            # how far the removed vertex x sits from the new span o -> m (the bend we lose)
            u = m - P[o]; t = np.clip((P[x] - P[o]) @ u / (u @ u + 1e-12), 0, 1)
            cost = max(cost, np.linalg.norm(P[o] + t * u - P[x]))
    return cost
def collapse(P, F, crease, corners, strip, feat):
    vm = {}
    newP = P.copy()
    for a, b in strip['rungs']:
        on_line = key(a, b) in LINE_EDGES
        if a in CORN: keep, drop = a, b
        elif b in CORN: keep, drop = b, a
        elif on_line or (a not in feat and b not in feat): keep, drop = a, b; newP[a] = (P[a] + P[b]) / 2
        elif a in feat: keep, drop = a, b
        else: keep, drop = b, a
        vm[drop] = keep
    if len(vm) != len(strip['rungs']): return None
    if any(v in vm for v in vm.values()): return None
    gone = set(strip['faces'])
    F2 = [[vm.get(v, v) for v in f] for i, f in enumerate(F) if i not in gone]
    cr2 = set()
    for a, b in crease:
        a2, b2 = vm.get(a, a), vm.get(b, b)
        if a2 != b2: cr2.add(key(a2, b2))
    co2 = set(vm.get(v, v) for v in corners)
    return newP, F2, cr2, co2
F = dissolve_doublets(F)
print('after doublet removal', len(F), 'quads, valid', valid(F, len(P)))
snaps = {}
it = 0
while True:
    nf = len(F)
    if nf <= TARGET: break
    bverts, ec = boundary_verts(F)
    feat = set(v for e in crease for v in e) | bverts | corners
    LINE_EDGES = set(crease) | set(e for e, n in ec.items() if n == 1); CORN = corners
    nbrs = collections.defaultdict(set)
    for e in ec: nbrs[e[0]].add(e[1]); nbrs[e[1]].add(e[0])
    mv, md = mirror_map(P)
    S = strips(F)
    cand = []
    for i, s in enumerate(S):
        if s['closed'] or len(set(s['faces'])) < len(s['faces']): continue
        rv = [v for r in s['rungs'] for v in r]
        if len(rv) != len(set(rv)): continue
        cst = strip_cost(s, P, F, feat, nbrs)
        if cst is None: continue
        cand.append((cst, i))
    cand.sort()
    done = False
    for cst, i in cand:
        if cst > TOL: break
        s = S[i]
        fset = set(frozenset(F[f]) for f in s['faces'])
        mfaces = set(frozenset(mv[F[f]]) for f in s['faces'])
        selfsym = mfaces == fset
        res = collapse(P, F, crease, corners, s, feat)
        if res is None: continue
        P2, F2, cr2, co2 = res
        if not selfsym:
            # find the mirror strip in the new mesh: faces whose vertex sets are the mirror of the removed ones
            fidx = {frozenset(f): k for k, f in enumerate(F2)}
            S2 = strips(F2)
            ms = [t for t in S2 if set(frozenset(F2[f]) for f in t['faces']) == mfaces]
            if not ms: continue
            # mirrored positions for the mirror strip's merged vertices
            bverts2, ec2 = boundary_verts(F2)
            feat2 = set(v for e in cr2 for v in e) | bverts2 | co2
            LINE_EDGES = set(cr2) | set(e for e, n in ec2.items() if n == 1); CORN = co2
            res2 = collapse(P2, F2, cr2, co2, ms[0], feat2)
            if res2 is None: continue
            P2, F2, cr2, co2 = res2
        F2 = dissolve_doublets(F2)
        if not valid(F2, len(P2)): continue
        # re-symmetrise positions: mirror the left half onto the right
        used = sorted(set(v for f in F2 for v in f))
        remap = {v: k for k, v in enumerate(used)}
        P3 = P2[used]; F3 = [[remap[v] for v in f] for f in F2]
        cr3 = set(key(remap[a], remap[b]) for a, b in cr2 if a in remap and b in remap)
        co3 = set(remap[v] for v in co2 if v in remap)
        j, dmax = mirror_map(P3)
        if dmax > 2.0:      # merged positions should be mirror images; tolerate small numeric drift
            continue
        left = P3[:, 0] <= C
        P3[~left] = P3[j[~left]] * [-1, 1, 1] + [2 * C, 0, 0]
        P, F, crease, corners = P3, F3, cr3, co3
        it += 1; done = True
        print(f'step {it}: removed strip of {len(s["faces"])} quads{" (+mirror)" if not selfsym else ""}, cost {cst:.2f} mm -> {len(F)} quads', flush=True)
        break
    if not done: print('no more strips under tolerance'); break
    for sn in SNAPS:
        if len(F) <= sn and sn not in snaps:
            snaps[sn] = True
            json.dump(dict(P=P.tolist(), F=F, crease=[list(e) for e in crease], corners=sorted(corners)), open(f'cage_{sn}.json', 'w'))
json.dump(dict(P=P.tolist(), F=F, crease=[list(e) for e in crease], corners=sorted(corners)), open(OUT, 'w'))
print('final', len(F), 'quads', len(P), 'points', len(crease), 'creases')
