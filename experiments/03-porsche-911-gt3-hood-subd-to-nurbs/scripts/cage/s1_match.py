# Untessellation by global matching: every interior edge between two triangles is a candidate "bisect" diagonal.
# Score = how much the two triangles look like one quad cut along this edge (diagonal is the longest edge of both,
# the pair is flat, the quad's corners are near square). Maximum-weight matching pairs as many as possible, best first.
import numpy as np, trimesh, networkx as nx, json, sys
MAXDIH = float(sys.argv[1]) if len(sys.argv) > 1 else 50.0
m = trimesh.load('hood_skin.obj', process=False); V = m.vertices; F = m.faces
adj = m.face_adjacency; edges = m.face_adjacency_edges; dih = np.degrees(m.face_adjacency_angles)
G = nx.Graph()
def quad(fa, fb, e):
    a, b = e; ca = [v for v in F[fa] if v not in e][0]; cb = [v for v in F[fb] if v not in e][0]
    # order: a, cb?, b, ca  -> quad a-ca-b-cb with diagonal a-b; keep winding of fa
    fa_l = list(F[fa]); i = fa_l.index(a)
    if fa_l[(i + 1) % 3] == b: return [a, cb, b, ca]
    return [a, ca, b, cb]
for (fa, fb), e, d in zip(adj, edges, dih):
    if d > MAXDIH: continue
    q = quad(fa, fb, e); Pq = V[q]
    diag = np.linalg.norm(V[e[0]] - V[e[1]])
    la = np.linalg.norm(Pq - np.roll(Pq, -1, 0), axis=1)
    other_diag = np.linalg.norm(Pq[1] - Pq[3])
    # corner angles
    ang = []
    for k in range(4):
        u = Pq[k - 1] - Pq[k]; w = Pq[(k + 1) % 4] - Pq[k]
        ang.append(np.degrees(np.arccos(np.clip(u @ w / (np.linalg.norm(u) * np.linalg.norm(w) + 1e-12), -1, 1))))
    ang = np.array(ang)
    if ang.max() > 170 or np.abs(np.sum(ang) - 360) > 25: continue        # non-convex / folded
    diagness = diag / max(la.max(), 1e-9)                                  # > 1 when it is the long diagonal
    sq = 1 - np.mean(np.abs(ang - 90)) / 90
    score = 2.0 * min(diagness, 1.4) + 1.5 * sq - d / 30 - 0.3 * abs(diag / other_diag - 1)
    G.add_edge(int(fa), int(fb), weight=10.0 + score, q=q)
M = nx.max_weight_matching(G, maxcardinality=False)
used = set(); faces = []
for fa, fb in M:
    faces.append(G[fa][fb]['q']); used |= {fa, fb}
faces += [list(map(int, F[i])) for i in range(len(F)) if i not in used]
faces = [[int(x) for x in f] for f in faces]
nq = sum(len(f) == 4 for f in faces); nt = sum(len(f) == 3 for f in faces)
print('quads', nq, 'triangles', nt)
json.dump(dict(P=V.tolist(), F=faces), open('quads_match.json', 'w'))
