#!/usr/bin/env python3
"""Recover a game/CAD mesh's quads: undo the triangulation by removing each quad's diagonal ("bisect" line).

Every interior edge between two triangles is a candidate diagonal, scored by how much the pair looks like one quad
cut along it (the edge is the longest of both triangles, the pair is flat, corners near square, quad convex).
A maximum-weight matching pairs triangles globally (much better than Blender's greedy Tris-to-Quads).
Leftover triangles stay; see SKILL.md for how to walk them away when an all-quad cage is required.

usage: untessellate.py mesh.obj out.json [--max-dihedral 50]
out.json: {"P": points, "F": faces (quads + leftover triangles)}
"""
import argparse, json, numpy as np, trimesh, networkx as nx
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('mesh'); ap.add_argument('out'); ap.add_argument('--max-dihedral', type=float, default=50.0)
a = ap.parse_args()
m = trimesh.load(a.mesh, process=False, force='mesh'); V = m.vertices; F = m.faces
adj = m.face_adjacency; edges = m.face_adjacency_edges; dih = np.degrees(m.face_adjacency_angles)
G = nx.Graph()
def quad(fa, fb, e):
    a_, b_ = e; ca = [v for v in F[fa] if v not in e][0]; cb = [v for v in F[fb] if v not in e][0]
    fl = list(F[fa]); i = fl.index(a_)
    return [a_, cb, b_, ca] if fl[(i + 1) % 3] == b_ else [a_, ca, b_, cb]
for (fa, fb), e, d in zip(adj, edges, dih):
    if d > a.max_dihedral: continue
    q = quad(fa, fb, e); Q = V[q]
    diag = np.linalg.norm(V[e[0]] - V[e[1]]); sides = np.linalg.norm(Q - np.roll(Q, -1, 0), axis=1); other = np.linalg.norm(Q[1] - Q[3])
    ang = []
    for k in range(4):
        u, w = Q[k - 1] - Q[k], Q[(k + 1) % 4] - Q[k]
        ang.append(np.degrees(np.arccos(np.clip(u @ w / (np.linalg.norm(u) * np.linalg.norm(w) + 1e-12), -1, 1))))
    ang = np.array(ang)
    if ang.max() > 170 or abs(ang.sum() - 360) > 25: continue
    score = 2.0 * min(diag / max(sides.max(), 1e-9), 1.4) + 1.5 * (1 - np.mean(np.abs(ang - 90)) / 90) - d / 30 - 0.3 * abs(diag / other - 1)
    G.add_edge(int(fa), int(fb), weight=10.0 + score, q=[int(x) for x in q])
used = set(); faces = []
for fa, fb in nx.max_weight_matching(G):
    faces.append(G[fa][fb]['q']); used |= {fa, fb}
faces += [[int(x) for x in F[i]] for i in range(len(F)) if i not in used]
print('quads', sum(len(f) == 4 for f in faces), 'triangles', sum(len(f) == 3 for f in faces), 'from', len(F), 'triangles')
json.dump(dict(P=V.tolist(), F=faces), open(a.out, 'w'))
