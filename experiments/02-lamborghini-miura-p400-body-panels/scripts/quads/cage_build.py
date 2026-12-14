# QuadWild half -> full cage: snap the centre seam to x=0, mirror, weld, dissolve valence-2 vertices; mark real outline corners.
import sys, numpy as np, trimesh
from collections import Counter, defaultdict
sys.path.insert(0, '/home/claude/v3/qw')
def readobj(fn):
    V, F = [], []
    for l in open(fn):
        if l.startswith('v '): V.append(list(map(float, l.split()[1:4])))
        elif l.startswith('f '): F.append([int(t.split('/')[0]) - 1 for t in l.split()[1:]])
    return np.array(V), F
def loops_of(F, nV):
    ec = Counter(tuple(sorted((f[k], f[(k + 1) % len(f)]))) for f in F for k in range(len(f)))
    adj = defaultdict(list)
    for (a, b), n in ec.items():
        if n == 1: adj[a].append(b); adj[b].append(a)
    seen = set(); out = []
    for s in adj:
        if s in seen: continue
        L = [s]; seen.add(s); prev = None; cur = s
        while True:
            nx = [v for v in adj[cur] if v != prev and v not in seen]
            if not nx: break
            prev, cur = cur, nx[0]; L.append(cur); seen.add(cur)
        out.append(L)
    return out, ec
name, sym, src = sys.argv[1], sys.argv[2] == 'sym', sys.argv[3]
V, F = readobj(src); F = np.array(F)
assert F.shape[1] == 4, 'not all quads'
if sym:
    loops, ec = loops_of(F, len(V))
    # seam = boundary vertices that sit on the centre plane in the input skin (within 3 mm) and whose boundary edges run along it
    near = np.zeros(len(V), bool)
    for L in loops:
        for a, b in zip(L, L[1:] + L[:1]):
            if abs(V[a, 0]) < 4 and abs(V[b, 0]) < 4: near[a] = near[b] = True
    print('seam vertices snapped to x=0:', int(near.sum()), 'max drift %.2f mm' % np.abs(V[near, 0]).max() if near.any() else 0)
    V[near, 0] = 0.0
    n = len(V); Vm = V.copy(); Vm[:, 0] *= -1
    idx = np.arange(n) + n; idx[near] = np.where(near)[0]
    Vf = np.vstack([V, Vm]); Ff = np.vstack([F, idx[F][:, ::-1]])
    mir = np.r_[idx, np.arange(n)]; mir[np.where(near)[0]] = np.where(near)[0]   # vertex -> its mirror twin
else:
    Vf, Ff = V, F; mir = np.arange(len(V))
used = np.unique(Ff); r = -np.ones(len(Vf), int); r[used] = np.arange(len(used)); Vf = Vf[used]; Ff = r[Ff]; mir = r[mir[used]]
while True:   # dissolve interior valence-2 vertices
    efc = Counter(tuple(sorted((f[k], f[(k + 1) % 4]))) for f in Ff for k in range(4))
    bvs = set(v for e, k in efc.items() if k == 1 for v in e); vl = Counter(Ff.ravel())
    v2 = [v for v in vl if vl[v] == 2 and v not in bvs]
    if not v2: break
    v = v2[0]; fi = np.where((Ff == v).any(1))[0]; f1 = list(Ff[fi[0]]); k = f1.index(v)
    a, x, b = f1[(k + 1) % 4], f1[(k + 2) % 4], f1[(k + 3) % 4]; f2 = list(Ff[fi[1]]); y = f2[(f2.index(v) + 2) % 4]
    Ff = np.vstack([np.delete(Ff, fi, 0), [[a, x, b, y]]])
    used = np.unique(Ff); r = -np.ones(len(Vf), int); r[used] = np.arange(len(used)); Vf = Vf[used]; Ff = r[Ff]; mir = r[mir[used]]
# non-manifold / orientation checks
ec = Counter(tuple(sorted((f[k], f[(k + 1) % 4]))) for f in Ff for k in range(4))
assert max(ec.values()) <= 2, 'non-manifold edge'
de = Counter((f[k], f[(k + 1) % 4]) for f in Ff for k in range(4)); flips = sum(1 for e, c in de.items() if c > 1)
loops, _ = loops_of(Ff, len(Vf)); bv = set(v for L in loops for v in L); val = Counter(Ff.ravel())
# single-face boundary vertices are corners in Catmull-Clark; keep only those where the outline really turns
skin = trimesh.load(f'skin_{name}.obj', process=False)
sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops
turn = []
for L in boundary_loops(skin):
    P = skin.vertices[L]
    for k in range(len(P)):
        u = P[k] - P[k - 1]; w = P[(k + 1) % len(P)] - P[k]
        if np.degrees(np.arccos(np.clip(u @ w / np.linalg.norm(u) / np.linalg.norm(w), -1, 1))) > 40: turn.append(P[k])
turn = np.array(turn).reshape(-1, 3)
one = [v for v in bv if val[v] == 1]
real = [v for v in one if len(turn) and np.linalg.norm(turn - Vf[v], axis=1).min() < 8]
smooth = [v for v in one if v not in real]
irr = [v for v in val if v not in bv and val[v] != 4]
np.savez(f'cage_{name}.npz', P0=Vf, Q=Ff, mirror=mir, crease=np.zeros((0, 2), int), corners=np.zeros(0, int), smooth_bnd=np.array(smooth, int),
         bnd=np.array([e for e, k in ec.items() if k == 1]))
print(f'{name}: cage {len(Vf)} pts {len(Ff)} quads, irregular {len(irr)}, loops {[len(L) for L in loops]}, corners {len(real)} sharp / {len(smooth)} rounded, orientation conflicts {flips}')
