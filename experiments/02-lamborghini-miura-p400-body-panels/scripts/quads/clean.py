# Clean one panel: keep only faces visible from outside, drop crumbs, peel the turned-down "fake thickness" strips.
import sys, json, numpy as np, trimesh, collections
sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops
def clean(name, verbose=True):
    m = trimesh.load(f'raw_{name}.obj', process=False)
    esc = np.load(f'visp_{name}.npy'); inv = esc < 2
    import networkx as nx                     # drop only sizeable hidden regions (covered by another panel), not specks
    g = nx.Graph(); g.add_nodes_from(np.where(inv)[0]); adj = m.face_adjacency
    g.add_edges_from(map(tuple, adj[inv[adj[:, 0]] & inv[adj[:, 1]]]))
    drop = np.zeros(len(m.faces), bool)
    for c in nx.connected_components(g):
        c = list(c)
        if m.area_faces[c].sum() >= 3000: drop[c] = True
    m.update_faces(~drop); m.remove_unreferenced_vertices()
    parts = m.split(only_watertight=False); A = sum(p.area for p in parts)
    parts = [p for p in parts if p.area > 0.004 * A]
    m = trimesh.util.concatenate(parts); m.merge_vertices(); 
    V, F = m.vertices, m.faces
    keep = np.ones(len(F), bool); log = []
    for it in range(3):
        cur = trimesh.Trimesh(V, F[keep], process=False); fid = np.where(keep)[0]
        loops = boundary_loops(cur); fn = cur.face_normals
        adj = cur.face_adjacency
        onb = np.zeros(len(V), bool)
        for l in loops: onb[l] = True
        bf = onb[cur.faces].any(1)
        peel = np.zeros(len(V), bool); npeel = 0
        for l in loops:
            lm = np.zeros(len(V), bool); lm[l] = True
            ring = lm[cur.faces].any(1)
            pairs = adj[ring[adj[:, 0]] ^ ring[adj[:, 1]]]          # ring face next to an inner face
            if len(pairs) == 0: continue
            ang = np.degrees(np.arccos(np.clip((fn[pairs[:, 0]] * fn[pairs[:, 1]]).sum(1), -1, 1)))
            inner_v = np.setdiff1d(cur.faces[ring].ravel(), l)
            width = np.median(cKD(V[inner_v]).query(V[l])[0]) if len(inner_v) else 99
            if np.median(ang) > 45 and width < 8:
                peel[l] = True; npeel += 1
            log.append((it, len(l), round(float(np.median(ang)), 1), round(float(width), 1)))
        if not npeel: break
        keep[fid[peel[cur.faces].any(1)]] = False
    s = trimesh.Trimesh(V, F[keep], process=False); s.remove_unreferenced_vertices()
    parts = s.split(only_watertight=False); A = sum(p.area for p in parts)
    s = trimesh.util.concatenate([p for p in parts if p.area > 0.004 * A])
    s.export(f'skin_{name}.obj')
    if verbose:
        print(name, 'skin faces', len(s.faces), 'loops', sorted([len(l) for l in boundary_loops(s)])[::-1][:12])
        print('   ring checks (pass, loop size, median fold angle, strip width mm):', [x for x in log if x[2] > 45][:12])
    return s
from scipy.spatial import cKDTree as cKD
for n in sys.argv[1:]: clean(n)
