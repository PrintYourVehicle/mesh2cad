import json, sys, numpy as np, collections
c = json.load(open(sys.argv[1])); R, NC = c['grid_rows'], c['grid_cols']; F = c['F']
vid = np.arange(R * NC).reshape(R, NC)
def key(a, b): return [int(min(a, b)), int(max(a, b))]
def mir(k): return NC - 1 - k
cr = []; tag = {}
def add(e, t):
    e = tuple(e)
    if e not in tag: cr.append(e); tag[e] = t
for col, top in ((6, True), (5, False)):  # rib / scoop inner wall: top (V2) and bottom (V3)
    for k in (col, mir(col)):
        for i in (0, 1, 2): add(key(vid[i, k], vid[i + 1, k]), 'ribtop' if top else 'ribbot')
        add(key(vid[4, k], vid[5, k]), 'walltop' if top else 'wallbot')
for col, t in ((1, 'owtop'), (2, 'owbot')):   # scoop outer wall: top (V5) and bottom (V5b)
    for k in (col, mir(col)): add(key(vid[4, k], vid[5, k]), t)
for (o, inn) in c['rings']:               # vent lip top: front edge and the two sides of the hole outline
    n = len(o); half = n // 2
    for t in range(n):
        if t < half - 1: continue          # rear edge of the hole (scoop floor runs into the vent): smooth
        add(key(o[t], o[(t + 1) % n]), 'lip')
E = set(tuple(sorted((q[t], q[(t + 1) % 4]))) for q in F for t in range(4))
cr = [e for e in cr if e in E]
c['crease'] = [list(e) for e in cr]; c['crease_tag'] = [tag[e] for e in cr]
c['corners'] = [int(vid[0, 0]), int(vid[0, NC - 1])]
json.dump(c, open(sys.argv[2], 'w')); print('creases', len(c['crease']), 'corners', c['corners'])
