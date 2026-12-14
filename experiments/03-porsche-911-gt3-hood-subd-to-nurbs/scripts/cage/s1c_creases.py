# Creases for the cage: (1) the sharp/crease character lines found by the curve extractor, mapped onto cage
# edges; (2) every edge of the rib step walls (held sharp top and bottom). The filled badge area gets none.
import json, numpy as np
from scipy.spatial import cKDTree
d = json.load(open('quads_nobadge.json')); V = np.array(d['P']); F = d['F']
E = set(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in F for i in range(len(f)))
cv = json.load(open('/home/claude/curves/hood_curves.json')); t = cKDTree(V); cr = set()
for c in cv:
    if c['kind'] not in ('sharp', 'crease'): continue
    R = np.array(c['raw']); dd, ids = t.query(R)
    for a, b, da, db in zip(ids[:-1], ids[1:], dd[:-1], dd[1:]):
        if da < 0.05 and db < 0.05 and tuple(sorted((a, b))) in E: cr.add(tuple(sorted((int(a), int(b)))))
rib = np.vstack([np.array(c['raw']) for c in cv if c['kind'] in ('sharp', 'crease') and np.abs(np.array(c['raw'])[:, 0]).mean() < 170 and np.array(c['raw'])[:, 2].mean() < 1990])
def pn(f):
    P = V[f]; n = np.cross(P - P.mean(0), np.roll(P, -1, 0) - P.mean(0)).sum(0); return n / np.linalg.norm(n)
FN = np.array([pn(f) for f in F]); FC = np.array([V[f].mean(0) for f in F]); A = np.array([np.linalg.norm(np.cross(V[f][1] - V[f][0], V[f][-1] - V[f][0])) for f in F])
tf = cKDTree(FC); tr = cKDTree(rib); wall = []
for i, f in enumerate(F):
    if np.min(tr.query(V[f])[0]) > 1.0: continue
    nb = tf.query_ball_point(FC[i], 60); ref = (FN[nb] * A[nb, None]).sum(0); ref /= np.linalg.norm(ref)
    if np.degrees(np.arccos(np.clip(FN[i] @ ref, -1, 1))) > 8: wall.append(i)
# crease only the wall's outline (top and bottom of the step), not the edges inside the wall strip
from collections import defaultdict
ef = defaultdict(list)
for i, f in enumerate(F):
    for k in range(len(f)): ef[tuple(sorted((int(f[k]), int(f[(k + 1) % len(f)]))))].append(i)
ws = set(wall)
for e, fs in ef.items():
    if len(fs) == 2 and ((fs[0] in ws) != (fs[1] in ws)):
        if abs(V[e[0]][2] - V[e[1]][2]) > 2 * abs(V[e[0]][0] - V[e[1]][0]) or np.linalg.norm(V[e[0]] - V[e[1]]) > 15: cr.add(e)
cr = [list(e) for e in sorted(cr) if not (np.abs(V[list(e)][:, 0]).max() < 45 and V[list(e)][:, 2].min() > 2005)]
print('creases', len(cr), 'rib wall faces', len(wall)); json.dump(cr, open('creases_final.json', 'w'))
