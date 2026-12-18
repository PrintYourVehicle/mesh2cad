import json, sys, collections, numpy as np
c = json.load(open(sys.argv[1])); P = np.array(c['P']); F = c['F']; names = c.get('node_names', [str(i) for i in range(len(P))])
ec = collections.Counter(tuple(sorted((q[t], q[(t+1)%4]))) for q in F for t in range(4))
nb = collections.defaultdict(set); fc = collections.Counter(v for q in F for v in q)
for (a, b) in ec: nb[a].add(b); nb[b].add(a)
bnd = set(v for e, k in ec.items() if k == 1 for v in e)
crs = set(tuple(sorted(e)) for e in c['crease'])
for v in range(len(P)):
    val = len(nb[v]); onb = v in bnd; ncr = sum(1 for w in nb[v] if tuple(sorted((v, w))) in crs)
    if (not onb and val != 4) or (onb and val != 3):
        print(f'{names[v]:8s} {"bnd" if onb else "int"} valence {val} faces {fc[v]} creased edges {ncr} {P[v].round(0)}')
