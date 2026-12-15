# inputs for render_pair.py: cage mesh + edge/crease polylines, limit surface, NURBS patch boundary polylines
import json, sys, numpy as np, trimesh
c = json.load(open(sys.argv[1])); P = np.array(c['P']); F = c['F']
trimesh.Trimesh(P, [[q[0], q[1], q[2]] for q in F] + [[q[0], q[2], q[3]] for q in F], process=False).export('/tmp/cage.obj')
E = set(tuple(sorted((q[t], q[(t + 1) % 4]))) for q in F for t in range(4)); cr = set(tuple(sorted(e)) for e in c['crease'])
json.dump([P[list(e)].tolist() for e in E if e not in cr], open('/tmp/cage_lines.json', 'w'))
json.dump([P[list(e)].tolist() for e in cr], open('/tmp/cage_creases.json', 'w'))
X = np.load('limit_X.npy'); G = [np.array(g) for g in json.load(open('patches.json'))]
tris = []
for g in G:
    n = g.shape[0]
    for i in range(n - 1):
        for j in range(n - 1): tris += [[g[i, j], g[i + 1, j], g[i + 1, j + 1]], [g[i, j], g[i + 1, j + 1], g[i, j + 1]]]
trimesh.Trimesh(X, tris, process=False).export('/tmp/limit.obj')
json.dump([X[s].tolist() for g in G for s in (g[0, :], g[-1, :], g[:, 0], g[:, -1])], open('/tmp/patch_lines.json', 'w'))
print('patches', len(G))
