import json, sys, numpy as np
from collections import Counter
d = json.load(open(sys.argv[1])); F = d['F']; V = np.array(d['P'])
ov = Counter()
fs = [frozenset(f) for f in F]
from itertools import combinations
idx = {}
for i, f in enumerate(F):
    for c in combinations(sorted(f), 3): idx.setdefault(c, []).append(i)
dup = [v for v in idx.values() if len(v) > 1]
ec = Counter(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in F for i in range(len(f)))
print(sys.argv[1], 'faces', len(F), {k: sum(len(f) == k for f in F) for k in (3, 4, 5, 6)}, 'faces sharing 3 verts', len(dup), 'nonmanifold edges', sum(1 for k in ec.values() if k > 2))
