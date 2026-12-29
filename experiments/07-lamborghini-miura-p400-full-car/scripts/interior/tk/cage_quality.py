# quad quality of a cage: corner angles, valence, poles on creases
import json, sys, numpy as np, collections
c = json.load(open(sys.argv[1])); P = np.array(c['P']); F = c['F']
ang = []
for q in F:
    Q = P[q]
    for k in range(4):
        a = Q[(k - 1) % 4] - Q[k]; b = Q[(k + 1) % 4] - Q[k]
        ang.append(np.degrees(np.arccos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1))))
ang = np.array(ang).reshape(-1, 4)
E = collections.Counter(tuple(sorted((q[t], q[(t + 1) % 4]))) for q in F for t in range(4))
val = collections.Counter(); bnd = set()
for (a, b), n in E.items():
    val[a] += 1; val[b] += 1
    if n == 1: bnd |= {a, b}
fv = collections.Counter(v for q in F for v in q)
irr_int = [v for v in val if v not in bnd and val[v] != 4]
irr_bnd = [v for v in bnd if fv[v] not in (1, 2)]   # boundary: regular = 2 faces (or a 1-face corner)
crv = set(v for e in c['crease'] for v in e)
print(f'{sys.argv[1]}: {len(F)} quads; corner angle min {ang.min():.0f} p5 {np.percentile(ang, 5):.0f} max {ang.max():.0f}; '
      f'quads with an angle < 40: {(ang.min(1) < 40).sum()}; interior poles {len(irr_int)} (on creases {len(set(irr_int) & crv)}); '
      f'irregular boundary vertices {len(irr_bnd)} (concave hole corners expected: 8)')
worst = np.argsort(ang.min(1))[:6]; print('worst quads', [(int(i), np.round(ang[i]).astype(int).tolist()) for i in worst])
