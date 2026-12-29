#!/usr/bin/env python3
"""Where is a sewn CAD sheet open? Lists every loop of open edges, and every SLIT: two stretches of open edge that run side by side.

usage: open_edges.py panel.step [more.step ...] [--slit 3] [--json out.json]

Every loop must be the outline or an opening you meant to make; a short extra loop is a crack. A slit that starts at the outline is
part of the outline's loop, so counting loops misses it, and so does a CAD validity check. Real narrow notches are listed too: look at them.
Exit code 1 if a slit was found."""
import argparse, json, sys, os, numpy as np, networkx as nx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.spatial import cKDTree
import cadio


def check(path, width=3., far=25., step=2.):
    X, T, _ = cadio.mesh(cadio.read(path)); e = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True); b = u[c == 1]; g = nx.Graph(); node = {}; nxt = len(X); P = []; ids = []; W = []
    for a, d in b.tolist():                              # cut long edges into short ones, so that distance along the edge is known everywhere
        L = float(np.linalg.norm(X[a] - X[d])); n = max(1, int(np.ceil(L / step))); chain = [a] + list(range(nxt, nxt + n - 1)) + [d]; nxt += n - 1
        for i in range(n): g.add_edge(chain[i], chain[i + 1], L=L / n); P.append(X[a] + (X[d] - X[a]) * (i + .5) / n); ids.append((chain[i], chain[i + 1])); W.append(L / n)
    r = dict(file=path, faces=len(cadio.faces(cadio.read(path))), edges_shared_by_3_or_more=int((c > 2).sum()), loops=[], slits=[])
    if not len(b): return r
    P = np.array(P); W = np.array(W); comp = {v: i for i, s in enumerate(nx.connected_components(g)) for v in s}; lab = np.array([comp[a] for a, _ in ids])
    for i in np.unique(lab): k = lab == i; r['loops'].append(dict(length=round(float(W[k].sum()), 1), min=P[k].min(0).round(1).tolist(), max=P[k].max(0).round(1).tolist()))
    r['loops'].sort(key=lambda l: -l['length']); hit = {}
    for i, nb in enumerate(cKDTree(P).query_ball_point(P, width)):
        nb = [j for j in nb if abs(j - i) > 1]
        if not nb: continue
        near = nx.single_source_dijkstra_path_length(g, ids[i][0], cutoff=far, weight='L'); z = [j for j in nb if ids[j][0] not in near and ids[j][1] not in near]
        if z: hit[i] = float(np.linalg.norm(P[z] - P[i], axis=1).min())
    i = np.array(sorted(hit), int)
    if len(i):
        h = nx.Graph(); h.add_nodes_from(range(len(i))); h.add_edges_from(cKDTree(P[i]).query_pairs(15))
        for q in nx.connected_components(h):
            q = i[list(q)]; L = W[q].sum() / 2
            if L >= 3: r['slits'].append(dict(length=round(float(L), 1), width_max=round(max(hit[j] for j in q), 2), min=P[q].min(0).round(1).tolist(), max=P[q].max(0).round(1).tolist()))
        r['slits'].sort(key=lambda s: -s['length'])
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('files', nargs='+'); ap.add_argument('--slit', type=float, default=3.); ap.add_argument('--json'); a = ap.parse_args(); R = []
    for f in a.files:
        r = check(f, a.slit); R.append(r); print(f"{f}: {r['faces']} faces, {len(r['loops'])} loops of open edges, {len(r['slits'])} slits, {r['edges_shared_by_3_or_more']} edges shared by 3+ faces")
        for l in r['loops']: print('   loop %9.1f mm  %s .. %s' % (l['length'], l['min'], l['max']))
        for s in r['slits']: print('   SLIT %9.1f mm long, up to %.2f mm wide  %s .. %s' % (s['length'], s['width_max'], s['min'], s['max']))
    if a.json: json.dump(R, open(a.json, 'w'), indent=1)
    sys.exit(any(r['slits'] for r in R))
