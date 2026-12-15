# Variant of a closed cage: soften (drop) the INNER skin's copies of selected creases. A 3 mm offset of a sharp convex
# edge is rounded, so an inner crease there makes the inner skin fold where the outer feature is tighter than the wall.
import json, sys, numpy as np
c = json.load(open(sys.argv[1])); o = json.load(open(sys.argv[2])); mode = sys.argv[4]
nv = len(o['P']); n0 = len(o['crease']); rows = o['rows']; vL, vR = np.array(o['vidL']), np.array(o['vidR'])
rowof = {}
for vid in (vL, vR):
    for i in range(vid.shape[0]):
        for j in range(vid.shape[1]):
            if vid[i, j] >= 0: rowof[int(vid[i, j])] = rows[i]
keep_cr, keep_s = [], []
for k, (e, s) in enumerate(zip(c['crease'], c['crease_s'])):
    inner = n0 <= k < 2 * n0
    if inner:
        tag = o['crease_tag'][k - n0]; a, b = e[0] - nv, e[1] - nv
        front = rowof.get(a) in ('R8', 'R9') or rowof.get(b) in ('R8', 'R9')
        drop = (mode == 'lipfront' and tag == 'lip' and front) or (mode == 'lip' and tag == 'lip') or (mode == 'all') or (mode == 'rib' and tag.startswith('rib')) or (mode == 'ribrear' and tag.startswith('rib') and (rowof.get(a) == 'R0' or rowof.get(b) == 'R0'))
        if drop: continue
    keep_cr.append(e); keep_s.append(s)
c['crease'], c['crease_s'] = keep_cr, keep_s
json.dump(c, open(sys.argv[3], 'w')); print(mode, 'creases', n0 * 2, '->', len(keep_cr) - (len(c['crease']) - len(keep_cr)))
